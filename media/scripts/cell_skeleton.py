"""Write one cell's skeleton as an SWC file, from a volume's public OData service.

The skeleton is the cell's locations (one shape per section) joined by its location links, in volume space, in
nanometres. Every row is one Viking annotation; nothing is smoothed, resampled or added.

Writes two files into the output folder:

``<volume>_cell<ID>.swc``
    Columns ``n T x y z R P``: row number, SWC type, position and radius in nm, parent row (-1 for the root).
    The header lines (``#``) record the source, the scale and what was left out. The line
    ``# scale_nm: xy=<nm per pixel> z=<nm per section>`` gives the scale to programs (``swc_scale``).
``<volume>_cell<ID>_nodes.csv``
    One row per SWC row: the Viking location ID, section, shape type and end marks, so a row can be found in
    Viking again.

Usage::

    python cell_skeleton.py --cell 180 --out .

Needs ``requests`` (``pip install requests``). Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import csv
import math
import re
from collections import deque
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import requests

from corrected_positions import apply_to_locations
from export_rc1_example import TIMEOUT_SECONDS

SERVICE = "https://websvc.codepharm.net"

#: Location TypeCode values (Viking AnnotationInterfaces/LocationType.cs).
POINT, CIRCLE, POLYLINE, POLYGON, OPENCURVE, CURVEPOLYGON, CLOSEDCURVE = 0, 1, 3, 4, 5, 6, 7
#: Tags an annotator sets to say a process ends here (besides the Terminal and OffEdge fields).
END_TAGS = ("Untraceable", "Varicosity Cap")

#: SWC types written: Viking does not record which processes are axon or dendrite.
SWC_SOMA, SWC_UNDEFINED = 1, 0


def get_all(url: str, params: dict[str, str] | None = None) -> list[dict[str, Any]]:
    """Every row of an OData query, following @odata.nextLink across pages."""
    rows: list[dict[str, Any]] = []
    next_url: str | None = url
    while next_url:
        reply = requests.get(next_url, params=params, timeout=TIMEOUT_SECONDS)
        reply.raise_for_status()
        body = reply.json()
        rows += body.get("value", [body])
        next_url, params = body.get("@odata.nextLink"), None
    return rows


# [scale]
def volume_scale(odata: str) -> tuple[float, float]:
    """(nm per pixel in X and Y, nm per section in Z) from the volume's Scale() function."""
    scale = get_all(f"{odata}/Scale()")[0]
    for axis in ("X", "Y", "Z"):
        if scale[axis]["Units"].strip() != "nm":
            raise ValueError(f"Scale() {axis} is in {scale[axis]['Units']!r}, not nm")
    if scale["X"]["Value"] != scale["Y"]["Value"]:
        raise ValueError("X and Y scales differ; this script assumes square pixels")
    return scale["X"]["Value"], scale["Z"]["Value"]
# [/scale]


def rings(wkt: str) -> list[list[tuple[float, float]]]:
    """The coordinate lists of a WKT shape, outer ring first."""
    return [[tuple(map(float, pair.split()[:2])) for pair in inner.split(",")]
            for inner in re.findall(r"\(([^()]+)\)", wkt)]


def ring_area(ring: list[tuple[float, float]]) -> float:
    """Area enclosed by a ring of points (shoelace formula), in pixels squared."""
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]))) / 2


# [radius]
def volume_radius_px(loc: dict[str, Any]) -> float:
    """The location's radius in volume pixels.

    Circle: the distance from the centre to the rim of VolumeShape (the stored Radius is in mosaic pixels and
    differs by the registration's local stretch, about 1 %). Outline: the radius of a circle of the same area as
    VolumeShape, holes subtracted, which is how Viking defines Radius for an outline. Line or ring drawn with a
    width: half the width; Viking stores the width in mosaic pixels only.
    """
    wkt = loc["VolumeShape"]["Geometry"]["WellKnownText"]
    if loc["TypeCode"] == CIRCLE:
        rim = rings(wkt)[0]
        return sum(math.dist((loc["VolumeX"], loc["VolumeY"]), p) for p in rim) / len(rim)
    if loc["TypeCode"] in (POLYGON, CURVEPOLYGON):
        outer, *holes = rings(wkt)
        return math.sqrt(max(ring_area(outer) - sum(map(ring_area, holes)), 0) / math.pi)
    if loc["TypeCode"] in (POLYLINE, OPENCURVE, CLOSEDCURVE):
        return (loc["Width"] or 0) / 2
    return loc["Radius"] or 0.0
# [/radius]


def end_mark(loc: dict[str, Any]) -> str:
    """How an annotator marked this location as the end of a process, or ''."""
    marks = [name for name in ("Terminal", "OffEdge") if loc[name]]
    marks += [tag for tag in END_TAGS if f'"{tag}"' in (loc["Tags"] or "")]
    return ";".join(marks)


@dataclass
class Skeleton:
    """The rows of one SWC tree and what was left out of it."""

    order: list[int]  # location IDs, parents before children
    parent: dict[int, int | None]
    fragments: list[list[int]]  # other connected groups of locations, not written
    cycle_links: list[tuple[int, int]]  # links a tree cannot hold (the graph had a loop)
    foreign_links: list[tuple[int, int]]  # links to a location of another structure


# [tree]
def build_tree(locations: dict[int, dict[str, Any]], links: list[tuple[int, int]], radius: dict[int, float]) -> Skeleton:
    """A tree over the largest connected group of locations, rooted at its widest location (usually the soma).

    Each location's parent is its neighbour on the fewest links to the root (breadth first). Rows are listed depth
    first, so every parent comes before its children and each unbranched run of rows is consecutive (NEURON makes one
    section of such a run). Links that would close a loop are reported, not written; other connected groups (pieces
    of the cell not linked to the main one) are reported too.
    """
    neighbours: dict[int, set[int]] = {loc_id: set() for loc_id in locations}
    foreign = []
    for a, b in links:
        if a in neighbours and b in neighbours:
            neighbours[a].add(b)
            neighbours[b].add(a)
        else:
            foreign.append((a, b))

    groups, seen = [], set()
    for start in sorted(locations):
        if start in seen:
            continue
        group, queue = [], deque([start])
        seen.add(start)
        while queue:
            node = queue.popleft()
            group.append(node)
            for nxt in neighbours[node] - seen:
                seen.add(nxt)
                queue.append(nxt)
        groups.append(group)
    groups.sort(key=len, reverse=True)
    main, fragments = groups[0], groups[1:]

    root = max(main, key=lambda loc_id: (radius[loc_id], -loc_id))
    parent, children, queue = {root: None}, {root: []}, deque([root])
    while queue:
        node = queue.popleft()
        for nxt in sorted(neighbours[node]):
            if nxt not in parent:
                parent[nxt], children[nxt] = node, []
                children[node].append(nxt)
                queue.append(nxt)
    order, stack = [], [root]
    while stack:
        node = stack.pop()
        order.append(node)
        stack.extend(reversed(children[node]))
    tree_edges = {frozenset((child, up)) for child, up in parent.items() if up is not None}
    cycles = sorted({tuple(sorted((a, b))) for a in main for b in neighbours[a]} - {tuple(sorted(e)) for e in tree_edges})
    return Skeleton(order, parent, fragments, cycles, foreign)
# [/tree]


def fill_point_radii(tree: Skeleton, radius: dict[int, float]) -> int:
    """Give each location with no drawn size (a point, radius 0) the mean radius of its nearest sized neighbours.

    SWC tools (NEURON, navis) need a positive radius on every row. Works outward along the tree's links, so a run of
    points takes the size of the process on either side. Changes ``radius`` in place; returns how many were filled.
    """
    neighbours: dict[int, list[int]] = {loc_id: [] for loc_id in tree.order}
    for child, up in tree.parent.items():
        if up is not None:
            neighbours[child].append(up)
            neighbours[up].append(child)
    empty = {loc_id for loc_id in tree.order if radius[loc_id] <= 0}
    filled = 0
    while empty:
        found = {loc_id: [radius[n] for n in neighbours[loc_id] if n not in empty] for loc_id in empty}
        found = {loc_id: sizes for loc_id, sizes in found.items() if sizes}
        if not found:
            break  # no location of the tree has a size; check_swc reports it
        for loc_id, sizes in found.items():
            radius[loc_id] = sum(sizes) / len(sizes)
        empty -= found.keys()
        filled += len(found)
    return filled


def check_swc(rows: list[tuple[int, int, float, float, float, float, int]]) -> None:
    """Raise ValueError unless the rows are one valid SWC tree: rows 1..N, one root, parents earlier, radii > 0."""
    if [r[0] for r in rows] != list(range(1, len(rows) + 1)):
        raise ValueError("row numbers are not 1..N in order")
    roots = [r[0] for r in rows if r[6] == -1]
    if len(roots) != 1:
        raise ValueError(f"{len(roots)} roots; expected 1")
    for n, _, x, y, z, radius, p in rows:
        if p != -1 and not 1 <= p < n:
            raise ValueError(f"row {n}: parent {p} is not an earlier row")
        if not all(math.isfinite(v) for v in (x, y, z, radius)) or radius <= 0:
            raise ValueError(f"row {n}: position or radius is not a positive finite number")


# [simulator]
def soma_merged(rows: list[tuple], root: int = 1,
                soma: bool = True) -> tuple[list[tuple], list[int], float, dict[int, int]]:
    """SWC rows for a simulator: rooted at row ``root``, the soma merged into it, rows depth first.

    The soma is the rows within the root's radius of the root, reached from it through such rows (the rule of
    ``cable_distance.py``). NEURON's Import3d makes a sphere of the root's radius from a lone type-1 root and cable from
    every other row, so soma rows left in would count the soma's membrane twice. Merged, a process that left a soma
    row starts at the root. Depth first, each unbranched run of rows is consecutive, which NEURON makes one section.
    With ``soma=False`` (the soma is not in the volume) nothing is merged and the root is type 0.

    Returns (rows, the numbers of the input rows merged, the root sphere's area 4 pi R^2 in the rows' units squared,
    the new row number of each input row that was not merged). Other rows keep their position, radius and type; a
    type-1 row that is not the new root becomes type 0.
    """
    by_n = {row[0]: row for row in rows}
    neighbours: dict[int, list[int]] = {n: [] for n in by_n}
    for n, *_, p in rows:
        if p != -1:
            neighbours[n].append(p)
            neighbours[p].append(n)
    centre, radius = by_n[root][2:5], by_n[root][5]
    merged, stack = set(), [root]
    while soma and stack:
        for m in neighbours[stack.pop()]:
            if m != root and m not in merged and math.dist(by_n[m][2:5], centre) <= radius:
                merged.add(m)
                stack.append(m)
    soma_rows = [root, *merged]

    out: list[tuple] = []
    number: dict[int, int] = {}
    stack = [(root, -1)]
    while stack:
        n, up = stack.pop()
        number[n] = len(out) + 1
        _, t, x, y, z, r, _ = by_n[n]
        t = (SWC_SOMA if soma else SWC_UNDEFINED) if n == root else (SWC_UNDEFINED if t == SWC_SOMA else t)
        out.append((number[n], t, x, y, z, r, up))
        nxt = sorted({m for g in (soma_rows if n == root else [n]) for m in neighbours[g]} - merged - number.keys())
        stack.extend((m, number[n]) for m in reversed(nxt))
    return out, sorted(merged), 4 * math.pi * radius ** 2, number
# [/simulator]


def swc_scale(swc: str | Path) -> tuple[float, float]:
    """(nm per pixel in X and Y, nm per section in Z) from the ``# scale_nm:`` line of an SWC file this script wrote."""
    for line in Path(swc).read_text().splitlines():
        if line.startswith("# scale_nm: "):
            xy, z = (part.split("=", 1)[1] for part in line[len("# scale_nm: "):].split())
            return float(xy), float(z)
    raise ValueError(f"{swc} has no '# scale_nm:' line; export it again with cell_skeleton.py")


# [skeleton]
def cell_skeleton(cell: int, out_dir: Path, volume: str = "RC1") -> Path:
    """Download one cell's locations and links, write its SWC and node table, and return the SWC's path."""
    odata = f"{SERVICE}/{volume}/OData"
    xy_nm, z_nm = volume_scale(odata)
    structure = get_all(f"{odata}/Structures({cell})", {"$select": "ID,TypeID,Label"})[0]
    locations = {loc["ID"]: loc for loc in get_all(
        f"{odata}/Structures({cell})/Locations",
        {"$select": "ID,Z,TypeCode,VolumeX,VolumeY,Radius,Width,Terminal,OffEdge,Tags,VolumeShape"})}
    if not locations:
        raise ValueError(f"structure {cell} has no locations")
    links = [(link["A"], link["B"]) for link in get_all(f"{odata}/Structures({cell})/LocationLinks")]

    radius_px = {loc_id: volume_radius_px(loc) for loc_id, loc in locations.items()}  # from the stored rim, before the move
    stamp = apply_to_locations(locations, [cell], xy_nm)  # measurements use corrected positions
    tree = build_tree(locations, links, radius_px)
    sized_from_neighbours = fill_point_radii(tree, radius_px)

    row_of = {loc_id: n for n, loc_id in enumerate(tree.order, start=1)}
    rows = []
    for loc_id in tree.order:
        loc, up = locations[loc_id], tree.parent[loc_id]
        rows.append((row_of[loc_id], SWC_SOMA if up is None else SWC_UNDEFINED,
                     round(loc["VolumeX"] * xy_nm, 1), round(loc["VolumeY"] * xy_nm, 1), round(loc["Z"] * z_nm, 1),
                     round(radius_px[loc_id] * xy_nm, 1), -1 if up is None else row_of[up]))
    check_swc(rows)

    left_out = sum(map(len, tree.fragments))
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = out_dir / f"{volume.lower()}_cell{cell}"
    header = [
        f"Cell {cell} ({structure['Label'] or 'no label'}) of volume {volume}, from {odata}/ on {date.today()}",
        f"Positions are the section-correction service's corrected positions (volume space, nm) and section number Z x {z_nm} nm (Scale()).",
        f"Correction answer: service {stamp.get('service_version')}, map built {stamp.get('field_built_utc')}.",
        f"scale_nm: xy={xy_nm} z={z_nm}",
        "Units: nanometres. Divide x, y, z and R by 1000 for micrometres (NEURON expects micrometres).",
        "One row per Viking location; parents are linked by location links; R is the volume-space radius.",
        f"Points with no drawn size: {sized_from_neighbours}; each takes the mean R of its nearest sized neighbours.",
        f"Type {SWC_SOMA} marks the root, the widest location; type {SWC_UNDEFINED} is every other row "
        "(Viking does not record axon or dendrite).",
        f"Left out: {len(tree.fragments)} unlinked pieces with {left_out} locations, "
        f"{len(tree.cycle_links)} links that close a loop, {len(tree.foreign_links)} links to other structures.",
        *[f"Unlinked piece: {len(piece)} locations, sections {min(locations[i]['Z'] for i in piece)}-"
          f"{max(locations[i]['Z'] for i in piece)}, e.g. location {min(piece)}" for piece in tree.fragments],
        *[f"Loop link not written: locations {a} and {b}" for a, b in tree.cycle_links],
        f"Rows map to Viking location IDs in {stem.name}_nodes.csv.",
        "n T x y z R P",
    ]
    swc = stem.with_suffix(".swc")
    with swc.open("w", newline="\n") as f:
        f.writelines(f"# {line}\n" for line in header)
        f.writelines(f"{n} {t} {x} {y} {z} {r} {p}\n" for n, t, x, y, z, r, p in rows)

    with open(f"{stem}_nodes.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["n", "LocationID", "Z", "TypeCode", "Children", "EndMark"])
        children = {loc_id: 0 for loc_id in tree.order}
        for up in tree.parent.values():
            if up is not None:
                children[up] += 1
        for loc_id in tree.order:
            loc = locations[loc_id]
            writer.writerow([row_of[loc_id], loc_id, loc["Z"], loc["TypeCode"], children[loc_id], end_mark(loc)])

    tips = [loc_id for loc_id in tree.order if children[loc_id] == 0]
    unmarked = [loc_id for loc_id in tips if not end_mark(locations[loc_id])]
    length_um = sum(math.dist(rows[n - 1][2:5], rows[p - 1][2:5]) for n, *_, p in rows if p != -1) / 1000
    print(f"cell {cell} ({structure['Label']}): {len(rows)} rows from {len(locations)} locations, "
          f"cable length {length_um:.1f} um")
    print(f"  tips: {len(tips)}, of which {len(unmarked)} have no end mark (tracing may be unfinished there)")
    print(f"  left out: {len(tree.fragments)} unlinked pieces ({left_out} locations), "
          f"{len(tree.cycle_links)} loop links, {len(tree.foreign_links)} links to other structures")
    print(f"  wrote {swc} and {stem}_nodes.csv")
    return swc
# [/skeleton]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cell", type=int, required=True, help="structure ID of the cell, e.g. 180")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    cell_skeleton(args.cell, args.out)


if __name__ == "__main__":
    main()
