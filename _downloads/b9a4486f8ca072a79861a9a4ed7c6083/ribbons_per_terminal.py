"""Count the ribbon synapses on each cell's axon terminal, and how they group along the cable, for one or more classes.

Reads Viking's public, read-only OData service for RC1; no account is needed. For each cell of each label it builds
the skeleton and places every contact on it the way ``synapse_density.py`` does (in volume space), keeps the cable
and contacts between two IPL depths (the axon terminal; default the whole IPL, 0 to 1.2), and then:

* counts the ribbon synapses on that cable, with the controls ``synapse_density.py`` uses: a ribbon on an unlinked
  piece of the cell, or more than 1 µm outside the process, is not counted (``RibbonsLeftOut``);
* counts the postsynaptic sites on the same cable (``Postsynapses``): evidence that someone marked the terminal's
  synapses, independent of the ribbon count;
* counts release sites (``RibbonSites``): two ribbon synapses whose lines lie within ``TWIN_UM`` (0.3 µm) of each
  other on a shared section are counted as one site, as in "Find and clean up duplicate synapse halves". A pair can
  be one ribbon drawn twice (one half per partner) or two ribbons side by side; only the image decides;
* groups the ribbons along the cable: two ribbons are in one group when the path along the skeleton between them is
  at most ``GAPS`` µm (1, 2 and 3 µm; single linkage). A group stands for one varicosity of the terminal. RC1 has no
  varicosity annotation, so this is a definition from ribbon spacing, not a traced boundary.

Every number comes from the service when the script runs; the counts grow as annotators trace.

Usage::

    python ribbons_per_terminal.py --label CBb3 --label CBb3n --out .

writes ``rc1_<label>_ribbons.csv`` (one row per cell) and ``rc1_<label>_ribbon_groups.csv`` (one row per group at
2 µm) for each label; with ``--figure`` also ``rc1_ribbons_per_terminal.png``, one dot per cell that passes the
inclusion rule (``MIN_CABLE_UM``, ``MIN_POSTSYNAPSES``) for release sites per terminal and per group, labels in the
order given. Needs ``requests``, ``numpy`` and ``pandas``, and ``synapse_density.py``,
``compare_cell_class.py``, ``cell_skeleton.py`` and ``ipl_depth.py`` in the same folder (``matplotlib`` too for ``--figure``). Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import heapq
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import class_cells, get_all, label_stem
from ipl_depth import load_ipl
from synapse_density import MAX_GAP_UM, TRIM_UM, CellSkeleton, load_skeleton, on_skeleton, place_contacts

#: Path distances (µm along the cable) at which ribbons are grouped; 2 µm is the one reported per group.
GAPS = (1.0, 2.0, 3.0)
#: Ribbon lines this close (µm) on one section are counted as one release site.
TWIN_UM = 0.3
#: The figure's inclusion rule: enough terminal cable, and postsynaptic sites marked on it (synapses annotated).
MIN_CABLE_UM = 100
MIN_POSTSYNAPSES = 10
#: Cells fetched at once.
WORKERS = 8


# [groups]
def ribbon_groups(skeleton: CellSkeleton, ribbons: pd.DataFrame, scale: tuple[float, float],
                  gap: float) -> np.ndarray:
    """A group number for each ribbon: ribbons joined, in a chain, by paths along the cable of at most ``gap`` µm.

    Each ribbon sits on its nearest skeleton segment (``Segment`` from ``place_contacts``) at the point closest to
    it; the path runs along the segments, so ribbons on neighbouring branches are far apart unless their branches
    meet close by.
    """
    if ribbons.empty:
        return np.zeros(0, dtype=int)
    xy_nm, z_nm = scale
    p = np.column_stack([ribbons["VolumeX"] * xy_nm, ribbons["VolumeY"] * xy_nm, ribbons["Z"] * z_nm]) / 1000
    seg = ribbons["Segment"].to_numpy()
    a, b = skeleton.a[seg], skeleton.b[seg]
    ab = b - a
    t = np.clip(((p - a) * ab).sum(axis=1) / np.maximum((ab**2).sum(axis=1), 1e-12), 0, 1)
    length = skeleton.length[seg]

    neighbours: dict[object, list[tuple[object, float]]] = {}
    for (child, up), d in zip(skeleton.edges, skeleton.length):
        neighbours.setdefault(child, []).append((up, float(d)))
        neighbours.setdefault(up, []).append((child, float(d)))
    for k in range(len(ribbons)):  # each ribbon is a node on its segment
        child, up = skeleton.edges[seg[k]]
        node = ("ribbon", k)
        neighbours[node] = [(child, t[k] * length[k]), (up, (1 - t[k]) * length[k])]
        neighbours[child].append((node, t[k] * length[k]))
        neighbours[up].append((node, (1 - t[k]) * length[k]))

    group = np.arange(len(ribbons))

    def find(i: int) -> int:
        while group[i] != i:
            group[i] = group[group[i]]
            i = group[i]
        return i

    for k in range(len(ribbons)):  # explore the cable within `gap` of each ribbon
        best = {("ribbon", k): 0.0}
        queue = [(0.0, 0, ("ribbon", k))]
        counter = 1
        while queue:
            d, _, node = heapq.heappop(queue)
            if d > best.get(node, np.inf):
                continue
            if isinstance(node, tuple) and node[0] == "ribbon" and node[1] != k:
                group[find(node[1])] = find(k)
            for nxt, step in neighbours[node]:
                if d + step <= gap and d + step < best.get(nxt, np.inf):
                    best[nxt] = d + step
                    heapq.heappush(queue, (d + step, counter, nxt))
                    counter += 1
    roots = np.array([find(i) for i in range(len(ribbons))])
    return np.unique(roots, return_inverse=True)[1]
# [/groups]


# [sites]
def release_sites(cell: int, ribbon_ids: list[int], xy_nm: float, ribbon_type: int) -> int:
    """Ribbon synapses after merging those whose lines lie within ``TWIN_UM`` of each other on a shared section."""
    if not ribbon_ids:
        return 0
    rows = get_all("Locations", {"$filter": f"Parent/ParentID eq {cell} and Parent/TypeID eq {ribbon_type}",
                                 "$select": "ParentID,Z,VolumeX,VolumeY"})
    lines = pd.DataFrame(rows, columns=["ParentID", "Z", "VolumeX", "VolumeY"])
    lines = lines[lines["ParentID"].isin(ribbon_ids)]
    site = {i: i for i in ribbon_ids}

    def find(i: int) -> int:
        while site[i] != i:
            site[i] = site[site[i]]
            i = site[i]
        return i

    for _, section in lines.groupby("Z"):
        xy = section[["VolumeX", "VolumeY"]].to_numpy(float) * xy_nm / 1000
        ids = section["ParentID"].to_numpy()
        close = np.hypot(*(xy[:, None] - xy[None]).transpose(2, 0, 1)) < TWIN_UM
        for i, j in zip(*np.nonzero(close)):
            if ids[i] != ids[j]:
                site[find(ids[i])] = find(ids[j])
    return len({find(i) for i in ribbon_ids})
# [/sites]


def measure_cell(cell: int, label: str, ipl, scale, types, depth_range) -> tuple[dict, pd.DataFrame]:
    linked = set()
    for link in get_all(f"NetworkLinks(IDs=[{cell}],Hops=0)", {"$select": "SourceID,TargetID"}):
        linked |= {link["SourceID"], link["TargetID"]}
    skeleton = load_skeleton(cell, scale, TRIM_UM)
    contacts = place_contacts(skeleton, scale, types, linked)
    row = {"Cell": cell, "Label": label}
    if len(skeleton.a) == 0:
        return row | {"Cable_um": 0.0, "Ribbons": 0, "RibbonSites": 0}, pd.DataFrame()
    depth = ipl.depth(skeleton.mid_volume)["IPLDepth"].to_numpy()
    region = (depth >= depth_range[0]) & (depth < depth_range[1])
    on = contacts[on_skeleton(contacts, MAX_GAP_UM)] if len(contacts) else contacts
    on = on[region[on["Segment"].to_numpy()]] if len(on) else on
    ribbons = on[on["Contact"] == "Ribbon Synapse"]
    all_ribbons = int((contacts["Contact"] == "Ribbon Synapse").sum()) if len(contacts) else 0
    cable = float(skeleton.length[region].sum())
    row |= {"Cable_um": round(cable, 1), "Ribbons": len(ribbons), "RibbonsLeftOut": all_ribbons - len(ribbons),
            "Postsynapses": int((on["Contact"] == "Postsynapse").sum()) if len(on) else 0,
            "RibbonSites": release_sites(cell, [int(i) for i in ribbons.index], scale[0],
                                         next(i for i, name in types.items() if name == "Ribbon Synapse")),
            "Ribbons /um": round(len(ribbons) / cable, 4) if cable else np.nan,
            "LinkedRibbons %": round(100 * ribbons["Linked"].mean()) if len(ribbons) else np.nan}
    groups = pd.DataFrame()
    for gap in GAPS:
        g = ribbon_groups(skeleton, ribbons, scale, gap)
        n = int(g.max()) + 1 if len(g) else 0
        row[f"Groups_{gap:g}um"] = n
        row[f"RibbonsPerGroup_{gap:g}um"] = round(len(ribbons) / n, 2) if n else np.nan
        row[f"SitesPerGroup_{gap:g}um"] = round(row["RibbonSites"] / n, 2) if n else np.nan
        if gap == 2.0 and n:
            groups = (pd.DataFrame({"Group": g, "Ribbon": ribbons.index, "Linked": ribbons["Linked"].to_numpy()})
                      .groupby("Group").agg(Ribbons=("Ribbon", "size"), Linked=("Linked", "sum"),
                                            RibbonIDs=("Ribbon", lambda ids: " ".join(map(str, sorted(ids)))))
                      .reset_index().assign(Cell=cell, Label=label))
    return row, groups


def run(label: str, depth_range: tuple[float, float] = (0.0, 1.2)) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Per-cell table and per-group table (2 µm) for every cell carrying ``label``."""
    scale_row = get_all("Scale()")[0]
    scale = (scale_row["X"]["Value"], scale_row["Z"]["Value"])
    types = {row["ID"]: row["Name"].strip() for row in get_all("StructureTypes", {"$select": "ID,Name"})}
    ipl = load_ipl()
    cells = list(class_cells(label).index)
    with ThreadPoolExecutor(WORKERS) as pool:
        results = list(pool.map(lambda c: measure_cell(c, label, ipl, scale, types, depth_range), cells))
    table = pd.DataFrame([r for r, _ in results])
    groups = [g for _, g in results if len(g)]
    groups = pd.concat(groups, ignore_index=True) if groups else pd.DataFrame()
    print(f"{label}: {len(table)} cells, {int(table['Ribbons'].sum())} ribbon synapses on "
          f"{table['Cable_um'].sum():.0f} um of terminal cable", flush=True)
    return table, groups


def draw(tables: list[pd.DataFrame], path: Path) -> None:
    """Two panels: release sites per terminal and per 2 µm group, one dot per included cell, median bars."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    colours = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9", "#D55E00"]
    markers = ["o", "s", "^", "D", "v", "P"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.8))
    rng = np.random.default_rng(1)
    for ax, (column, title) in zip(axes, (("RibbonSites", "Ribbon release sites per terminal"),
                                          ("SitesPerGroup_2um", "Release sites per group (2 µm)"))):
        for i, table in enumerate(tables):
            kept = table[(table["Cable_um"] >= MIN_CABLE_UM) & (table["Postsynapses"] >= MIN_POSTSYNAPSES)]
            values = kept[column].dropna().to_numpy(float)
            x = i + rng.uniform(-0.15, 0.15, len(values))
            ax.scatter(x, values, s=30, marker=markers[i % 6], facecolors="none",
                       edgecolors=colours[i % 6], linewidths=1.3)
            if len(values):
                ax.hlines(np.median(values), i - 0.3, i + 0.3, colors="black", linewidth=2.5)
        ax.set_xticks(range(len(tables)))
        ax.set_xticklabels([f"{t['Label'].iloc[0]}" for t in tables])
        ax.set_ylim(bottom=0)
        ax.set_title(title, fontsize=13, loc="left")
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", action="append", required=True, help="class label, e.g. CBb3; repeat for more")
    parser.add_argument("--depth-range", type=float, nargs=2, default=(0.0, 1.2), metavar=("LOW", "HIGH"),
                        help="IPL depths of the axon terminal (default 0 1.2: the whole IPL)")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw rc1_ribbons_per_terminal.png")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    tables = []
    for label in args.label:
        table, groups = run(label, tuple(args.depth_range))
        tables.append(table)
        stem = f"rc1_{label_stem(label)}"
        table.to_csv(args.out / f"{stem}_ribbons.csv", index=False)
        groups.to_csv(args.out / f"{stem}_ribbon_groups.csv", index=False)
        print(f"wrote {stem}_ribbons.csv and {stem}_ribbon_groups.csv", flush=True)
    if args.figure:
        draw(tables, args.out / "rc1_ribbons_per_terminal.png")
        print("wrote rc1_ribbons_per_terminal.png")


if __name__ == "__main__":
    main()
