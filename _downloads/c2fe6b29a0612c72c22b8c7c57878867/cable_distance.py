"""Measure how far each synapse sits from the soma along a cell's cable, and at what branch order.

Reads Viking's public, read-only OData service for RC1; no account is needed. For each cell it builds the skeleton
the way ``cell_skeleton.py`` does (locations joined by location links, in volume space), places every contact on it
the way ``synapse_density.py`` does, and then measures, for every contact and every location:

* **path distance**: µm along the skeleton from the root (the widest location, in the soma) to the point;
* **straight-line distance**: µm from the root to the point, through the tissue;
* **branch order**: how many branch points lie between the soma and the point (0 on a process that leaves the soma).

A branch point counts only outside the soma (more than the root's radius from the root) and only where at least two
of its branches carry ``--min-branch`` µm of cable or more, so a short spur an annotator drew does not raise the order
of everything beyond it.

Usage::

    python cable_distance.py --cell 6617 --out . --figure

writes ``rc1_cell<ID>_cable_distance.csv`` (one row per contact), ``rc1_cell<ID>_cable_nodes.csv`` (one row per
location of the skeleton, to normalise by the cable at each distance or order) and with ``--figure``
``rc1_cell<ID>_cable_distance.png``. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too for
``--figure``) and ``synapse_density.py``, ``compare_cell_class.py`` and ``cell_skeleton.py`` in the same folder.
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import CONTACTS, get_all
from synapse_density import MAX_GAP_UM, TRIM_UM, CellSkeleton, load_skeleton, on_skeleton, place_contacts

#: A branch shorter than this (µm of cable, including everything beyond it) does not make a branch point.
MIN_BRANCH_UM = 2.0
#: Width of a path-distance bin in the printed table and the figure (µm).
DISTANCE_BIN_UM = 5.0


# [walk]
def walk_from_soma(skeleton: CellSkeleton, min_branch: float, root: int | None = None) -> pd.DataFrame:
    """One row per location of the skeleton: position, path distance and branch order from the root.

    ``root`` is a location ID in the soma; by default the skeleton's own root, its widest location. Locations within
    the root's radius of it are the soma: a branch there is a process leaving the soma, not a branch point.
    """
    position, radius = {}, {}
    neighbours: dict[int, list[tuple[int, int]]] = {}
    for i, (a, b) in enumerate(skeleton.edges):
        position[a], position[b] = skeleton.a[i], skeleton.b[i]
        radius[a], radius[b] = skeleton.radius_a[i], skeleton.radius_b[i]
        neighbours.setdefault(a, []).append((b, i))
        neighbours.setdefault(b, []).append((a, i))
    if root is None:
        root = next(iter({up for _, up in skeleton.edges} - {child for child, _ in skeleton.edges}))
    elif root not in position:
        raise ValueError(f"location {root} is not on the cell's linked skeleton")

    child_of: dict[int, tuple[int, int]] = {}  # location -> (parent, segment), walking out from the root
    children: dict[int, list[int]] = {loc: [] for loc in position}
    order, queue = [root], deque([root])  # parents before children
    while queue:
        up = queue.popleft()
        for child, i in sorted(neighbours[up]):
            if child != root and child not in child_of:
                child_of[child] = (up, i)
                children[up].append(child)
                order.append(child)
                queue.append(child)
    root_radius = radius[root]
    step = {child: float(skeleton.length[i]) for child, (_, i) in child_of.items()}
    below = {loc: 0.0 for loc in position}  # cable beyond each location
    for loc in reversed(order[1:]):
        below[child_of[loc][0]] += below[loc] + step[loc]

    in_soma = {loc: bool(np.linalg.norm(position[loc] - position[root]) <= root_radius) for loc in position}
    branch_point = {loc: not in_soma[loc] and sum(below[c] + step[c] >= min_branch for c in children[loc]) >= 2
                    for loc in position}
    path, branch = {root: 0.0}, {root: 0}
    for loc in order[1:]:
        up = child_of[loc][0]
        path[loc] = path[up] + step[loc]
        branch[loc] = branch[up] + int(branch_point[up])
    return pd.DataFrame({
        "LocationID": order,
        "Radius_um": [round(float(radius[loc]), 2) for loc in order],
        "Soma": [in_soma[loc] for loc in order],
        "PathFromSoma_um": [round(path[loc], 2) for loc in order],
        "StraightFromSoma_um": [round(float(np.linalg.norm(position[loc] - position[root])), 2) for loc in order],
        "BranchOrder": [branch[loc] for loc in order],
        "BranchPoint": [branch_point[loc] for loc in order],
        "SegmentToParent_um": [round(step.get(loc, 0.0), 3) for loc in order],
    }).set_index("LocationID")
# [/walk]


# [contacts]
def contact_distances(skeleton: CellSkeleton, contacts: pd.DataFrame, nodes: pd.DataFrame,
                      scale: tuple[float, float], max_gap: float) -> pd.DataFrame:
    """Path distance, straight-line distance and branch order of every contact counted on the skeleton.

    A contact sits on the segment ``place_contacts`` found for it, at the point of that segment nearest its centre;
    its path distance is the path distance of the segment's end nearer the soma plus the way along the segment, and
    its branch order is that of the segment's far end. Contacts not counted (on an unlinked piece, or further than
    ``max_gap`` µm outside the process) get no distance and branch order -1.
    """
    xy_nm, z_nm = scale
    table = contacts.copy()
    counted = on_skeleton(table, max_gap).to_numpy()
    p = np.column_stack([table["VolumeX"] * xy_nm, table["VolumeY"] * xy_nm, table["Z"] * z_nm]) / 1000
    segment = np.maximum(table["Segment"].to_numpy(), 0)
    a, b = skeleton.a[segment], skeleton.b[segment]
    t = np.clip(((p - a) * (b - a)).sum(axis=1) / np.maximum(((b - a) ** 2).sum(axis=1), 1e-12), 0, 1)
    length = skeleton.length[segment]
    ends = np.array([skeleton.edges[s] for s in segment]).reshape(-1, 2)
    path_a = nodes.loc[ends[:, 0], "PathFromSoma_um"].to_numpy()
    path_b = nodes.loc[ends[:, 1], "PathFromSoma_um"].to_numpy()
    path = np.minimum(path_a + t * length, path_b + (1 - t) * length)
    far = np.where(path_a > path_b, ends[:, 0], ends[:, 1])
    root = nodes.index[0]
    i = next(i for i, edge in enumerate(skeleton.edges) if root in edge)
    root_um = skeleton.a[i] if skeleton.edges[i][0] == root else skeleton.b[i]
    table["PathFromSoma_um"] = np.where(counted, np.round(path, 2), np.nan)
    table["StraightFromSoma_um"] = np.where(counted, np.round(np.linalg.norm(p - root_um, axis=1), 2), np.nan)
    table["BranchOrder"] = np.where(counted, nodes.loc[far, "BranchOrder"].to_numpy(), -1)
    table["Counted"] = counted
    return table
# [/contacts]


def run(cell: int, min_branch: float = MIN_BRANCH_UM, max_gap: float = MAX_GAP_UM, root: int | None = None):
    """(skeleton, nodes, contacts) for one cell, every number from the live service."""
    scale_row = get_all("Scale()")[0]
    scale = (scale_row["X"]["Value"], scale_row["Z"]["Value"])
    types = {row["ID"]: row["Name"].strip() for row in get_all("StructureTypes", {"$select": "ID,Name"})}
    linked = set()
    for link in get_all(f"NetworkLinks(IDs=[{cell}],Hops=0)", {"$select": "SourceID,TargetID"}):
        linked |= {link["SourceID"], link["TargetID"]}
    skeleton = load_skeleton(cell, scale, TRIM_UM)
    if not skeleton.edges:
        raise ValueError(f"structure {cell} has no linked locations; use the cell's ID")
    nodes = walk_from_soma(skeleton, min_branch, root)
    contacts = contact_distances(skeleton, place_contacts(skeleton, scale, types, linked), nodes, scale, max_gap)
    return skeleton, nodes, contacts


def summary(nodes: pd.DataFrame, contacts: pd.DataFrame, by: str, bins: np.ndarray | None = None) -> pd.DataFrame:
    """Cable and contacts of each type per path-distance bin (``by`` = PathFromSoma_um) or per branch order."""
    def key(frame: pd.DataFrame) -> pd.Series:
        return pd.cut(frame[by], bins, right=False) if bins is not None else frame[by]

    cable = nodes.groupby(key(nodes), observed=False)["SegmentToParent_um"].sum().round(1).rename("Cable_um")
    on = contacts[contacts["Counted"]]
    counts = on.pivot_table(index=key(on), columns="Contact", values="Cell", aggfunc="count", observed=False)
    table = pd.concat([cable, counts.reindex(columns=[c for c in CONTACTS if c in on["Contact"].values])], axis=1)
    return table.fillna(0).astype({c: int for c in table.columns if c != "Cable_um"})


def draw(nodes: pd.DataFrame, contacts: pd.DataFrame, label: str, cell: int, path: Path) -> None:
    """Two panels sharing the path-distance axis: cable per bin, and contacts of the three commonest types per bin."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    on = contacts[contacts["Counted"]]
    top = on["Contact"].value_counts().index[:3].tolist()
    edges = np.arange(0, nodes["PathFromSoma_um"].max() + DISTANCE_BIN_UM, DISTANCE_BIN_UM)
    fig, (upper, lower) = plt.subplots(2, 1, figsize=(7.5, 6), sharex=True, gridspec_kw={"height_ratios": [1, 1.3]})
    cable = nodes.groupby(pd.cut(nodes["PathFromSoma_um"], edges, right=False), observed=False)["SegmentToParent_um"].sum()
    upper.bar(edges[:-1], cable.to_numpy(), width=DISTANCE_BIN_UM, align="edge", color="#bbbbbb", edgecolor="#555555")
    upper.set_ylabel("cable (µm)")
    upper.set_title(f"RC1 cell {cell} ({label}): {DISTANCE_BIN_UM:g} µm bins along the cable", fontsize=13, loc="left")
    styles = [dict(color="#0072B2", hatch=""), dict(color="#E69F00", hatch="//"), dict(color="#009E73", hatch="..")]
    width = DISTANCE_BIN_UM / (len(top) + 1)
    for k, (name, style) in enumerate(zip(top, styles)):
        counts, _ = np.histogram(on.loc[on["Contact"] == name, "PathFromSoma_um"], edges)
        lower.bar(edges[:-1] + (k + 0.5) * width, counts, width=width, align="edge", color=style["color"],
                  hatch=style["hatch"], edgecolor="black", linewidth=0.5, label=f"{name} ({counts.sum()})")
    lower.set_ylabel("contacts")
    lower.set_xlabel("path distance from the soma (µm)")
    lower.legend(frameon=False, loc="upper left")
    for ax in (upper, lower):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cell", type=int, required=True, help="cell ID, e.g. 6617")
    parser.add_argument("--root", type=int, help="location ID in the soma to measure from (default: the widest location)")
    parser.add_argument("--min-branch", type=float, default=MIN_BRANCH_UM,
                        help=f"µm of cable a branch needs to make a branch point (default {MIN_BRANCH_UM})")
    parser.add_argument("--max-gap", type=float, default=MAX_GAP_UM,
                        help=f"µm outside the process beyond which a contact is not counted (default {MAX_GAP_UM})")
    parser.add_argument("--figure", action="store_true", help="also draw cable and contacts by path distance")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    skeleton, nodes, contacts = run(args.cell, args.min_branch, args.max_gap, args.root)
    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.out / f"rc1_cell{args.cell}"
    contacts.to_csv(f"{stem}_cable_distance.csv")
    nodes.to_csv(f"{stem}_cable_nodes.csv")
    counted = contacts[contacts["Counted"]]
    root = nodes.iloc[0]
    print(f"root: location {nodes.index[0]}, radius {root['Radius_um']:.1f} um, "
          f"{int(nodes['Soma'].sum())} locations within that radius count as soma; check it is in the soma in Viking")
    print(f"cell {args.cell} ({skeleton.label}): {skeleton.length.sum():.0f} um of cable, "
          f"longest path from the soma {nodes['PathFromSoma_um'].max():.0f} um, "
          f"{int(nodes['BranchPoint'].sum())} branch points, highest order {nodes['BranchOrder'].max()}")
    print(f"  contacts: {len(counted)} counted, {len(contacts) - len(counted)} not on the skeleton "
          "(unlinked piece or off the process)")
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print("\nPer contact type (path and straight-line distance from the soma, um):")
        print(counted.groupby("Contact")[["PathFromSoma_um", "StraightFromSoma_um"]]
              .describe(percentiles=[0.5])[[("PathFromSoma_um", "count"), ("PathFromSoma_um", "min"),
                                           ("PathFromSoma_um", "50%"), ("PathFromSoma_um", "max"),
                                           ("StraightFromSoma_um", "50%")]].round(1).to_string())
        print("\nCable and contacts per branch order:")
        print(summary(nodes, contacts, "BranchOrder").to_string())
        edges = np.arange(0, nodes["PathFromSoma_um"].max() + DISTANCE_BIN_UM, DISTANCE_BIN_UM)
        print(f"\nCable and contacts per {DISTANCE_BIN_UM:g} um of path distance:")
        print(summary(nodes, contacts, "PathFromSoma_um", edges).to_string())
    print(f"wrote {stem.name}_cable_distance.csv and {stem.name}_cable_nodes.csv in {args.out}")
    if args.figure:
        draw(nodes, contacts, skeleton.label, args.cell, Path(f"{stem}_cable_distance.png"))
        print(f"wrote {stem}_cable_distance.png")


if __name__ == "__main__":
    main()
