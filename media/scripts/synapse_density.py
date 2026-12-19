"""Measure synapse density along RC1 cells: contacts per µm of traced process, with tracing-extent controls.

Reads Viking's public, read-only OData service for RC1; no account is needed. For each cell it builds the skeleton
the way ``cell_skeleton.py`` does (locations joined by location links, in volume space), places every contact (a
child structure of a type in ``CONTACTS``) on the nearest point of that skeleton, and divides the contacts of each
type by the cable length. Every number comes from the service when the script runs.

Three controls say how far the density can be trusted:

* **Off the skeleton.** A contact nearer to an unlinked piece of the cell than to the skeleton
  (``OnUnlinkedPiece``), or more than ``--max-gap`` µm outside the process it is nearest to (``OffSkeleton``), is
  not counted, and neither is the cable of unlinked pieces.
* **Unfinished tips.** A tip with no end mark may be where tracing stopped. ``--trim`` µm of cable next to each such
  tip, and the contacts on it, are counted separately (scope ``trimmed``), so you can see whether the density changes
  when the least certain cable is left out.
* **Contacts not annotated.** A process traced for its shape but whose synapses nobody marked has cable and no
  contacts. Compare cells of a class, or depths within a cell (``--depth``), before you pool them.

Usage::

    python synapse_density.py --cell 518 --depth --out .
    python synapse_density.py --label RodBC --depth-range 0.6 1.2 --out . --figure

writes ``rc1_<cell or label>_density.csv`` (per cell, scopes ``all`` and ``trimmed``), ``rc1_<...>_contacts.csv``
(one row per contact), with ``--depth`` ``rc1_<...>_density_by_depth.csv`` (per cell and IPL depth bin), and with
``--figure`` ``rc1_<...>_density.png``. ``--depth-range`` counts only the cable and contacts between two IPL
depths. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too for ``--figure``) and
``compare_cell_class.py``, ``cell_skeleton.py`` and ``ipl_depth.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import heapq
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from cell_skeleton import build_tree, end_mark, volume_radius_px
from corrected_positions import apply_to_locations
from compare_cell_class import CONTACTS, ODATA, chunks, class_cells, get_all, label_stem

#: Contacts further than this outside the process surface (µm) are reported as off the skeleton, not counted.
MAX_GAP_UM = 1.0
#: Cable next to an unmarked tip (µm along the process) counted separately in the ``trimmed`` scope.
TRIM_UM = 2.0
#: Width of an IPL depth bin (0 = INL/IPL border, 1 = IPL/GCL border).
DEPTH_BIN = 0.1


@dataclass
class CellSkeleton:
    """One cell's skeleton as segments in µm, with what each segment needs for the controls."""

    cell: int
    label: str
    a: np.ndarray  # segment starts (n, 3), µm
    b: np.ndarray  # segment ends (n, 3), µm
    radius_a: np.ndarray  # process radius at each start, µm
    radius_b: np.ndarray
    near_tip: np.ndarray  # segment midpoint within the trim distance of an unmarked tip
    mid_volume: pd.DataFrame  # segment midpoints as VolumeX, VolumeY, Z (for IPL depth)
    locations: int
    left_out: int  # locations on unlinked pieces
    tips: int
    unmarked_tips: int
    pieces: np.ndarray  # centres (k, 3, µm) of the locations on unlinked pieces
    pieces_radius: np.ndarray  # their radii, µm
    edges: list[tuple[int, int]] = field(default_factory=list)  # (child, parent) location IDs, one per segment
    z: dict[int, int] = field(default_factory=dict)  # location ID: section number, every location of the cell
    type_code: dict[int, int] = field(default_factory=dict)  # location ID: TypeCode (shape; LocationType.cs)
    off_edge: dict[int, bool] = field(default_factory=dict)  # location ID: OffEdge mark

    @property
    def length(self) -> np.ndarray:
        return np.linalg.norm(self.b - self.a, axis=1)


# [skeleton]
def load_skeleton(cell: int, scale: tuple[float, float], trim_um: float) -> CellSkeleton:
    """The cell's largest linked piece as segments, with the segments near an unmarked tip flagged."""
    xy_nm, z_nm = scale
    label = get_all(f"Structures({cell})", {"$select": "ID,Label"})[0]["Label"] or ""
    locations = {loc["ID"]: loc for loc in get_all(
        f"Structures({cell})/Locations",
        {"$select": "ID,Z,TypeCode,VolumeX,VolumeY,Radius,Width,Terminal,OffEdge,Tags,VolumeShape"})}
    links = [(link["A"], link["B"]) for link in get_all(f"Structures({cell})/LocationLinks")]
    radius_px = {loc_id: volume_radius_px(loc) for loc_id, loc in locations.items()}
    apply_to_locations(locations, [cell], xy_nm)  # cable length uses corrected positions; radii come from the stored rim
    tree = build_tree(locations, links, radius_px)

    um = {i: np.array([locations[i]["VolumeX"] * xy_nm, locations[i]["VolumeY"] * xy_nm, locations[i]["Z"] * z_nm])
          / 1000 for i in tree.order}
    edges = [(child, up) for child, up in tree.parent.items() if up is not None]
    children = {i: 0 for i in tree.order}
    for _, up in edges:
        children[up] += 1
    left_out = [i for piece in tree.fragments for i in piece]
    tips = [i for i in tree.order if children[i] == 0 and tree.parent[i] is not None]
    unmarked = [i for i in tips if not end_mark(locations[i])]

    # Distance along the cable from every location to the nearest unmarked tip (Dijkstra from all of them at once).
    neighbours: dict[int, list[tuple[int, float]]] = {i: [] for i in tree.order}
    for child, up in edges:
        d = float(np.linalg.norm(um[child] - um[up]))
        neighbours[child].append((up, d))
        neighbours[up].append((child, d))
    to_tip = {i: np.inf for i in tree.order}
    queue = [(0.0, i) for i in unmarked]
    for _, i in queue:
        to_tip[i] = 0.0
    heapq.heapify(queue)
    while queue:
        d, i = heapq.heappop(queue)
        if d > to_tip[i]:
            continue
        for j, step in neighbours[i]:
            if d + step < to_tip[j]:
                to_tip[j] = d + step
                heapq.heappush(queue, (d + step, j))

    def column(key: str) -> np.ndarray:
        return np.array([(locations[c][key] + locations[u][key]) / 2 for c, u in edges], dtype=float)

    return CellSkeleton(
        cell=cell, label=label.strip(),
        a=np.array([um[c] for c, _ in edges]).reshape(-1, 3), b=np.array([um[u] for _, u in edges]).reshape(-1, 3),
        radius_a=np.array([radius_px[c] * xy_nm / 1000 for c, _ in edges]),
        radius_b=np.array([radius_px[u] * xy_nm / 1000 for _, u in edges]),
        near_tip=np.array([(to_tip[c] + to_tip[u]) / 2 < trim_um for c, u in edges], dtype=bool),
        mid_volume=pd.DataFrame({"VolumeX": column("VolumeX"), "VolumeY": column("VolumeY"), "Z": column("Z")}),
        locations=len(locations), left_out=len(left_out), tips=len(tips), unmarked_tips=len(unmarked),
        pieces=np.array([[locations[i]["VolumeX"] * xy_nm, locations[i]["VolumeY"] * xy_nm, locations[i]["Z"] * z_nm]
                         for i in left_out]).reshape(-1, 3) / 1000,
        pieces_radius=np.array([radius_px[i] * xy_nm / 1000 for i in left_out]), edges=edges,
        z={i: loc["Z"] for i, loc in locations.items()}, type_code={i: loc["TypeCode"] for i, loc in locations.items()},
        off_edge={i: bool(loc["OffEdge"]) for i, loc in locations.items()})
# [/skeleton]


def surface_nearest(points: np.ndarray, a: np.ndarray, b: np.ndarray, radius_a: np.ndarray,
                    radius_b: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """For each point, the segment whose surface is nearest, where on it, and how far outside its surface.

    Segments run from ``a`` to ``b`` (n, 3); the radius changes linearly from ``radius_a`` to ``radius_b``. Returns
    (segment index, t from 0 at ``a`` to 1 at ``b`` of the point's foot on that segment's axis, distance from that
    foot minus the radius there), one each per point. All in the units of the inputs.
    """
    ab = b - a
    t = np.clip(((points[:, None, :] - a[None]) * ab[None]).sum(axis=2) / np.maximum((ab**2).sum(axis=1), 1e-12), 0, 1)
    distance = np.linalg.norm(points[:, None, :] - (a[None] + t[..., None] * ab[None]), axis=2)
    gap = distance - ((1 - t) * radius_a[None] + t * radius_b[None])
    nearest = gap.argmin(axis=1)
    rows = np.arange(len(points))
    return nearest, t[rows, nearest], gap[rows, nearest]


# [place]
def place_contacts(skeleton: CellSkeleton, scale: tuple[float, float], types: dict[int, str],
                   linked: set[int]) -> pd.DataFrame:
    """One row per contact of the cell: its type, whether it is linked, and where it sits on the skeleton.

    A contact's position is the mean of its locations. ``Gap_um`` is its distance from the skeleton minus the
    process radius there: about 0 for a contact on the membrane, large for one on a piece the skeleton left out.
    """
    xy_nm, z_nm = scale
    wanted = {type_id for type_id, name in types.items() if name in CONTACTS}
    kids = [row for row in get_all("Structures", {"$filter": f"ParentID eq {skeleton.cell}",
                                                  "$select": "ID,TypeID"}) if row["TypeID"] in wanted]
    columns = ["ParentID", "VolumeX", "VolumeY", "Z"]
    rows = []
    for chunk in chunks(row["ID"] for row in kids):
        rows += get_all("Locations", {"$filter": f"ParentID in ({chunk})", "$select": ",".join(columns)})
    where = pd.DataFrame(rows, columns=columns).groupby("ParentID").mean()
    table = pd.DataFrame({"Cell": skeleton.cell, "Contact": [types[row["TypeID"]] for row in kids]},
                         index=pd.Index([row["ID"] for row in kids], name="ID"))
    table = table.join(where)
    table["Linked"] = table.index.isin(linked)
    if table.empty or len(skeleton.a) == 0:
        return table.assign(Gap_um=np.nan, Segment=-1, NearUnmarkedTip=False, OnUnlinkedPiece=False)

    p = np.column_stack([table["VolumeX"] * xy_nm, table["VolumeY"] * xy_nm, table["Z"] * z_nm]) / 1000
    ab = skeleton.b - skeleton.a
    t = np.clip(((p[:, None, :] - skeleton.a[None]) * ab[None]).sum(axis=2) / np.maximum((ab**2).sum(axis=1), 1e-12),
                0, 1)
    closest = skeleton.a[None] + t[..., None] * ab[None]
    distance = np.linalg.norm(p[:, None, :] - closest, axis=2)
    segment = distance.argmin(axis=1)
    rows_index = np.arange(len(p))
    radius = (1 - t[rows_index, segment]) * skeleton.radius_a[segment] + t[rows_index, segment] * skeleton.radius_b[segment]
    table["Gap_um"] = (distance[rows_index, segment] - radius).round(2)
    table["Segment"] = segment
    table["NearUnmarkedTip"] = skeleton.near_tip[segment]
    # Closer to a location of an unlinked piece than to the skeleton: the contact belongs to that piece.
    piece_gap = np.full(len(p), np.inf)
    if len(skeleton.pieces):
        piece_gap = (np.linalg.norm(p[:, None, :] - skeleton.pieces[None], axis=2) - skeleton.pieces_radius[None]).min(axis=1)
    table["OnUnlinkedPiece"] = piece_gap < table["Gap_um"].to_numpy()
    return table
# [/place]


def on_skeleton(contacts: pd.DataFrame, max_gap: float) -> pd.Series:
    """True for the contacts counted: within ``max_gap`` of the skeleton and not on an unlinked piece."""
    return (contacts["Gap_um"] <= max_gap) & ~contacts["OnUnlinkedPiece"].astype(bool)


# [density]
def density_rows(skeleton: CellSkeleton, contacts: pd.DataFrame, max_gap: float,
                 region: np.ndarray | None = None) -> list[dict]:
    """Two rows for the cell: scope ``all`` (the whole linked skeleton) and
    ``trimmed`` (without the cable near unmarked tips).

    ``region`` (one flag per segment) limits both to part of the cell, e.g. an
    IPL depth range; a contact belongs to the segment it sits on.
    """
    on = contacts[on_skeleton(contacts, max_gap)]
    pieces = contacts["OnUnlinkedPiece"].astype(bool)
    region = np.ones(len(skeleton.a), dtype=bool) if region is None else region
    rows = []
    for scope, keep in (("all", region), ("trimmed", region & ~skeleton.near_tip)):
        cable = float(skeleton.length[keep].sum())
        counted = on[keep[on["Segment"]]] if len(on) else on
        row = {"Cell": skeleton.cell, "Label": skeleton.label, "Scope": scope, "Cable_um": round(cable, 1),
               "Locations": skeleton.locations, "LeftOutLocations": skeleton.left_out, "Tips": skeleton.tips,
               "UnmarkedTips": skeleton.unmarked_tips, "OnUnlinkedPiece": int(pieces.sum()),
               "OffSkeleton": int(((contacts["Gap_um"] > max_gap) & ~pieces).sum())}
        for name in CONTACTS:
            n = int((counted["Contact"] == name).sum())
            row[name] = n
            row[f"{name} /um"] = round(n / cable, 4) if cable else np.nan
        row["Linked %"] = round(100 * counted["Linked"].mean()) if len(counted) else np.nan
        rows.append(row)
    return rows
# [/density]


# [depth]
def density_by_depth(skeleton: CellSkeleton, contacts: pd.DataFrame, depth: np.ndarray, max_gap: float) -> pd.DataFrame:
    """Cable and contacts per IPL depth bin, by the depth of each segment's midpoint (``depth``, one per segment); a
    contact is counted in the bin of the segment it sits on."""
    segment_bin = (np.floor(depth / DEPTH_BIN) * DEPTH_BIN).round(2)
    cable = pd.DataFrame({"Bin": segment_bin, "Cable_um": skeleton.length}).groupby("Bin")["Cable_um"].sum()
    on = contacts[on_skeleton(contacts, max_gap)]
    table = pd.DataFrame({"Cable_um": cable.round(1)})
    if len(on):
        on = on.assign(Bin=segment_bin[on["Segment"].to_numpy()])
        counts = on.pivot_table(index="Bin", columns="Contact", values="Cell", aggfunc="count")
        table = table.join(counts.reindex(columns=CONTACTS), how="outer")
    table = table.reindex(columns=["Cable_um", *CONTACTS]).fillna(0)
    for name in CONTACTS:
        table[name] = table[name].astype(int)
        table[f"{name} /um"] = (table[name] / table["Cable_um"]).where(table["Cable_um"] > 0).round(4)
    return table.reset_index().rename(columns={"index": "Bin"}).assign(Cell=skeleton.cell)
# [/depth]


def run(cells: list[int], trim_um: float = TRIM_UM, max_gap: float = MAX_GAP_UM, with_depth: bool = False,
        depth_range: tuple[float, float] | None = None):
    """Density rows, contact rows and (with ``with_depth``) depth rows for the cells, in that order.

    ``depth_range`` (low, high IPL depth) limits the density rows to the cable between those depths.
    """
    scale_row = get_all("Scale()")[0]
    scale = (scale_row["X"]["Value"], scale_row["Z"]["Value"])
    types = {row["ID"]: row["Name"].strip() for row in get_all("StructureTypes", {"$select": "ID,Name"})}
    ipl = None
    if with_depth or depth_range:
        from ipl_depth import load_ipl
        ipl = load_ipl()
    density, contacts, depth = [], [], []
    for n, cell in enumerate(cells, start=1):
        linked = set()
        for link in get_all(f"NetworkLinks(IDs=[{cell}],Hops=0)", {"$select": "SourceID,TargetID"}):
            linked |= {link["SourceID"], link["TargetID"]}
        skeleton = load_skeleton(cell, scale, trim_um)
        placed = place_contacts(skeleton, scale, types, linked)
        region = None
        if ipl is not None:
            segment_depth = ipl.depth(skeleton.mid_volume)["IPLDepth"].to_numpy()
            if depth_range:
                region = (segment_depth >= depth_range[0]) & (segment_depth < depth_range[1])
            if with_depth:
                depth.append(density_by_depth(skeleton, placed, segment_depth, max_gap))
        density += density_rows(skeleton, placed, max_gap, region)
        contacts.append(placed)
        print(f"  {n}/{len(cells)} cell {cell}: {skeleton.length.sum():.0f} um of cable, {len(placed)} contacts",
              flush=True)
    return (pd.DataFrame(density), pd.concat(contacts),
            pd.concat(depth)[["Cell", "Bin", "Cable_um", *[c for c in depth[0].columns if c not in
                                                             ("Cell", "Bin", "Cable_um")]]] if depth else None)


def draw(density: pd.DataFrame, contact: str, title: str, path: Path) -> None:
    """One point per cell: cable length against the number of contacts of one type (scope ``all``)."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    cells = density[density["Scope"] == "all"]
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(cells["Cable_um"], cells[contact], s=28, facecolors="none", edgecolors="#0072B2", linewidths=1.2)
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=-1)
    ax.set_xlabel("traced cable (µm)")
    ax.set_ylabel(f"{contact.lower()}s on that cable")
    ax.set_title(f"{title}: one circle per cell ({len(cells)} cells)", fontsize=13, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--cell", type=int, action="append", help="cell ID; repeat for more cells")
    which.add_argument("--label", help="every cell with this class label, e.g. RodBC")
    parser.add_argument("--trim", type=float, default=TRIM_UM,
                        help=f"µm of cable next to each unmarked tip left out of the 'trimmed' scope (default {TRIM_UM})")
    parser.add_argument("--max-gap", type=float, default=MAX_GAP_UM,
                        help=f"µm outside the process beyond which a contact is not counted (default {MAX_GAP_UM})")
    parser.add_argument("--depth", action="store_true", help="also give density per IPL depth bin (fits the IPL)")
    parser.add_argument("--depth-range", type=float, nargs=2, metavar=("LOW", "HIGH"),
                        help="count only cable and contacts between these IPL depths, e.g. 0.6 1.2")
    parser.add_argument("--figure", action="store_true",
                        help="also draw each cell's cable against its contacts of --figure-type (needs matplotlib)")
    parser.add_argument("--figure-type", default="Ribbon Synapse", help="contact type for --figure")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    cells = args.cell or class_cells(args.label).index.tolist()
    if not cells:
        parser.error(f"no cell is labelled {args.label!r}; labels must match exactly, including case and spaces")
    name = f"rc1_{label_stem(args.label)}" if args.label else f"rc1_cell{'_'.join(map(str, args.cell))}"
    print(f"{len(cells)} cells from {ODATA}")
    density, contacts, depth = run(cells, args.trim, args.max_gap, args.depth, args.depth_range)
    args.out.mkdir(parents=True, exist_ok=True)
    density.to_csv(args.out / f"{name}_density.csv", index=False)
    contacts.to_csv(args.out / f"{name}_contacts.csv")
    shown = ["Cell", "Scope", "Cable_um", "UnmarkedTips", "OffSkeleton", "OnUnlinkedPiece", "Ribbon Synapse", "Ribbon Synapse /um",
             "Postsynapse", "Postsynapse /um", "Linked %"]
    with pd.option_context("display.width", 220, "display.max_columns", 30, "display.max_rows", 400):
        print(density[shown].to_string(index=False))
        if depth is not None:
            depth.to_csv(args.out / f"{name}_density_by_depth.csv", index=False)
            print("\nPer IPL depth bin (0 = INL/IPL border, 1 = IPL/GCL border):")
            print(depth[["Cell", "Bin", "Cable_um", "Ribbon Synapse", "Ribbon Synapse /um", "Postsynapse",
                         "Postsynapse /um"]].to_string(index=False))
    print(f"wrote {name}_density.csv and {name}_contacts.csv"
          + (f" and {name}_density_by_depth.csv" if depth is not None else "") + f" in {args.out}")
    if args.figure:
        where = f", IPL depth {args.depth_range[0]:g} to {args.depth_range[1]:g}" if args.depth_range else ""
        draw(density, args.figure_type, f"{args.label or 'cells'}{where}", args.out / f"{name}_density.png")
        print(f"wrote {args.out / (name + '_density.png')}")


if __name__ == "__main__":
    main()
