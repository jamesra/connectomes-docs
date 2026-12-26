"""Measure the shape of every cell of an RC1 class: cable, branch points, Sholl crossings and dendritic field.

Reads Viking's public, read-only OData service for RC1; no account is needed. For each cell it builds the skeleton
the way ``cell_skeleton.py`` does (locations joined by location links, in volume space, the largest linked piece) and
walks it from the root the way ``cable_distance.py`` does. Per cell it measures:

* **cable**: µm of traced process (sum of the link lengths);
* **branch points**: outside the soma, and only where at least two branches carry ``--min-branch`` µm of cable, so a
  stub an annotator drew is not a branch; **tips** are counted the same way (ends of branches that long);
* **Sholl crossings**: how many times the cable crosses spheres centred on the root, every ``SHOLL_STEP_UM`` µm;
* **dendritic field**: the convex hull of the skeleton seen en face (X and Y; RC1's sections are cut parallel to
  the retinal layers, so Z is depth), as an area and as the diameter of a circle of that area.

The root is the cell's widest location, which is in the soma when the soma was traced inside the volume. It is not
always: a cell whose soma lies outside the volume roots at its widest process. ``RootRadius_um`` and ``RootZ`` show
it; check the root of every cell you keep in Viking, and give the soma with ``--root CELL:LOCATION`` if needed.

``--depth-range LOW HIGH`` limits the cable, branch points, tips and field to the part of each cell between two IPL
depths (0 = INL/IPL border, 1 = IPL/GCL border), e.g. a bipolar cell's axon terminal. Sholl crossings stay whole-cell.

Usage::

    python morphometrics.py --label "GAC Aii" --out . --figure

writes ``rc1_<label>_morphometrics.csv`` (one row per cell), ``rc1_<label>_sholl.csv`` (one row per cell and radius),
``rc1_<label>_hulls.csv`` (the field outline of each cell, for ``field_coverage.py``) and with ``--figure``
``rc1_<label>_morphometrics.png``. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too for ``--figure``)
and ``compare_cell_class.py``, ``cell_skeleton.py``, ``synapse_density.py``, ``cable_distance.py`` and
``ipl_depth.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from cable_distance import MIN_BRANCH_UM, walk_from_soma
from compare_cell_class import class_cells, get_all, label_stem, tracing_extent
from synapse_density import TRIM_UM, CellSkeleton, load_skeleton

#: Spacing of the Sholl spheres (µm).
SHOLL_STEP_UM = 5.0


# [hull]
def convex_hull(points: np.ndarray) -> np.ndarray:
    """The convex hull of 2-D points, counter-clockwise, without repeating the first vertex (monotone chain)."""
    pts = np.unique(points.round(3), axis=0)
    if len(pts) < 3:
        return pts

    def turn(o: np.ndarray, a: np.ndarray, b: np.ndarray) -> float:
        return float((a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]))

    def half(rows: np.ndarray) -> list[np.ndarray]:
        chain: list[np.ndarray] = []
        for p in rows:
            while len(chain) >= 2 and turn(chain[-2], chain[-1], p) <= 0:
                chain.pop()
            chain.append(p)
        return chain

    lower, upper = half(pts), half(pts[::-1])
    return np.array(lower[:-1] + upper[:-1])


def polygon_area(ring: np.ndarray) -> float:
    """Area of a simple polygon (shoelace formula), in the square of its units."""
    if len(ring) < 3:
        return 0.0
    x, y = ring[:, 0], ring[:, 1]
    return float(abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2)
# [/hull]


# [sholl]
def sholl(skeleton: CellSkeleton, centre: np.ndarray, step: float = SHOLL_STEP_UM) -> pd.DataFrame:
    """Crossings of the cable with spheres of radius step, 2*step, ... around ``centre`` (µm, 3-D)."""
    da = np.linalg.norm(skeleton.a - centre, axis=1)
    db = np.linalg.norm(skeleton.b - centre, axis=1)
    near, far = np.minimum(da, db), np.maximum(da, db)
    radii = np.arange(step, far.max() + step, step) if len(far) else np.array([])
    crossings = [int(((near < r) & (far >= r)).sum()) for r in radii]
    return pd.DataFrame({"Radius_um": radii, "Crossings": crossings})
# [/sholl]


# [cell]
def measure_cell(skeleton: CellSkeleton, min_branch: float, root: int | None = None,
                 in_range: np.ndarray | None = None) -> tuple[dict, pd.DataFrame, np.ndarray]:
    """(one row of measures, Sholl table, field outline) for one cell.

    ``in_range`` (one flag per segment) limits cable, branch points, tips and field to part of the cell.
    """
    nodes = walk_from_soma(skeleton, min_branch, root)
    root_id = nodes.index[0]
    i = next(i for i, edge in enumerate(skeleton.edges) if root_id in edge)
    centre = skeleton.a[i] if skeleton.edges[i][0] == root_id else skeleton.b[i]
    keep = np.ones(len(skeleton.a), dtype=bool) if in_range is None else in_range
    kept_nodes = {loc for (child, up), k in zip(skeleton.edges, keep) if k for loc in (child, up)}

    # Tips use the same rule as branch points: drop every side branch with less than min_branch µm of cable (the
    # longest child of a location is always kept), and count the ends of what is left.
    neighbours: dict[int, list[tuple[int, float]]] = {}
    for (a, b), length in zip(skeleton.edges, skeleton.length):
        neighbours.setdefault(a, []).append((b, float(length)))
        neighbours.setdefault(b, []).append((a, float(length)))
    parent, step, order = {}, {}, [root_id]  # as seen from this root, parents before children
    for up in order:
        for child, length in neighbours[up]:
            if child != root_id and child not in parent:
                parent[child], step[child] = up, length
                order.append(child)
    below = {loc: 0.0 for loc in order}  # cable beyond each location
    for loc in reversed(order[1:]):
        below[parent[loc]] += below[loc] + step[loc]
    longest: dict[int, int] = {}
    for loc in order[1:]:
        up = parent[loc]
        if up not in longest or below[loc] + step[loc] > below[longest[up]] + step[longest[up]]:
            longest[up] = loc
    pruned = {root_id}
    for loc in order[1:]:
        if parent[loc] in pruned and (below[loc] + step[loc] >= min_branch or longest[parent[loc]] == loc):
            pruned.add(loc)
    has_child = {parent[loc] for loc in pruned if loc != root_id}
    tips = [loc for loc in pruned if loc not in has_child and loc in kept_nodes]

    ends = np.vstack([skeleton.a[keep], skeleton.b[keep]])
    hull = convex_hull(ends[:, :2]) if len(ends) else np.empty((0, 2))
    area = polygon_area(hull)
    row = {
        "Cell": skeleton.cell, "Label": skeleton.label,
        "RootLocation": int(root_id), "RootRadius_um": round(float(nodes.iloc[0]["Radius_um"]), 2),
        "RootX_um": round(float(centre[0]), 2), "RootY_um": round(float(centre[1]), 2),
        "RootZ": int(round(centre[2] * 1000)),  # nm for now; converted to a section number by the caller
        "Locations": skeleton.locations, "LeftOutLocations": skeleton.left_out,
        "Cable_um": round(float(skeleton.length[keep].sum()), 1),
        "BranchPoints": int(nodes.loc[nodes.index.isin(kept_nodes), "BranchPoint"].sum()),
        "Tips": len(tips),
        "UnmarkedEnds": skeleton.unmarked_tips,
        "MaxPath_um": round(float(nodes["PathFromSoma_um"].max()), 1),
        "FieldArea_um2": round(area, 1),
        "FieldDiameter_um": round(float(2 * np.sqrt(area / np.pi)), 1),
    }
    table = sholl(skeleton, centre)
    row["ShollMax"] = int(table["Crossings"].max()) if len(table) else 0
    row["ShollMaxRadius_um"] = float(table.loc[table["Crossings"].idxmax(), "Radius_um"]) if len(table) else np.nan
    return row, table.assign(Cell=skeleton.cell), hull
# [/cell]


def run(cells: list[int], min_branch: float = MIN_BRANCH_UM, depth_range: tuple[float, float] | None = None,
        roots: dict[int, int] | None = None) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """(per-cell measures, Sholl table, field outlines) for the cells, every number from the live service."""
    scale_row = get_all("Scale()")[0]
    scale = (scale_row["X"]["Value"], scale_row["Z"]["Value"])
    ipl = None
    if depth_range:
        from ipl_depth import load_ipl
        ipl = load_ipl()
    rows, sholls, hulls = [], [], []
    for n, cell in enumerate(cells, start=1):
        skeleton = load_skeleton(cell, scale, TRIM_UM)
        if not skeleton.edges:
            print(f"  {n}/{len(cells)} cell {cell}: no linked locations, left out", flush=True)
            continue
        in_range = None
        if ipl is not None:
            depth = ipl.depth(skeleton.mid_volume)["IPLDepth"].to_numpy()
            in_range = (depth >= depth_range[0]) & (depth < depth_range[1])
        row, table, hull = measure_cell(skeleton, min_branch, (roots or {}).get(cell), in_range)
        row["RootZ"] = int(round(row["RootZ"] / scale[1]))
        rows.append(row)
        sholls.append(table)
        hulls.append(pd.DataFrame({"Cell": cell, "Vertex": range(len(hull)),
                                   "X_um": hull[:, 0].round(3), "Y_um": hull[:, 1].round(3)}))
        print(f"  {n}/{len(cells)} cell {cell}: {row['Cable_um']:.0f} um of cable, {row['BranchPoints']} branch "
              f"points, field {row['FieldDiameter_um']:.0f} um across", flush=True)
    table = pd.DataFrame(rows).set_index("Cell")
    return table, pd.concat(sholls)[["Cell", "Radius_um", "Crossings"]], pd.concat(hulls)


def draw(table: pd.DataFrame, sholls: pd.DataFrame, title: str, path: Path, min_cable: float) -> None:
    """Left: each cell's Sholl curve. Right: field diameter against cable, one point per cell."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    big = table[table["Cable_um"] >= min_cable]
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.6))
    for cell in big.index:
        curve = sholls[sholls["Cell"] == cell]
        left.plot(curve["Radius_um"], curve["Crossings"], color="#0072B2", alpha=0.45, linewidth=1.2)
    grid = sholls[sholls["Cell"].isin(big.index)].pivot_table(index="Radius_um", columns="Cell",
                                                               values="Crossings").fillna(0)
    left.plot(grid.index, grid.median(axis=1), color="black", linewidth=2.5, label="median")
    left.set_xlabel("distance from the root (µm)")
    left.set_ylabel("Sholl crossings")
    left.set_title(f"one line per cell ({len(big)} cells)", fontsize=13, loc="left")
    left.legend(frameon=False)
    small = table[table["Cable_um"] < min_cable]
    right.scatter(small["Cable_um"], small["FieldDiameter_um"], s=26, facecolors="none", edgecolors="#888888",
                  label=f"under {min_cable:g} µm of cable ({len(small)})")
    right.scatter(big["Cable_um"], big["FieldDiameter_um"], s=30, marker="s", color="#E69F00", edgecolors="black",
                  linewidths=0.5, label=f"{min_cable:g} µm or more ({len(big)})")
    right.set_xlabel("traced cable (µm)")
    right.set_ylabel("field diameter (µm)")
    right.set_title(title, fontsize=13, loc="left")
    right.legend(frameon=False, loc="lower right")
    for ax in (left, right):
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_xlim(left=0)
        ax.set_ylim(bottom=0)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--cell", type=int, action="append", help="cell ID; repeat for more cells")
    which.add_argument("--label", help="every cell with this class label, e.g. 'GAC Aii'")
    parser.add_argument("--min-branch", type=float, default=MIN_BRANCH_UM,
                        help=f"µm of cable a branch needs to count as a branch (default {MIN_BRANCH_UM})")
    parser.add_argument("--depth-range", type=float, nargs=2, metavar=("LOW", "HIGH"),
                        help="measure cable, branches and field only between these IPL depths, e.g. 0.6 1.2")
    parser.add_argument("--root", action="append", default=[], metavar="CELL:LOCATION",
                        help="measure this cell from this soma location instead of its widest; repeat per cell")
    parser.add_argument("--figure", action="store_true", help="also draw Sholl curves and field sizes")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    cells = args.cell or class_cells(args.label).index.tolist()
    if not cells:
        parser.error(f"no cell is labelled {args.label!r}; labels must match exactly, including case and spaces")
    roots = {int(c): int(loc) for c, loc in (item.split(":") for item in args.root)}
    name = f"rc1_{label_stem(args.label)}" if args.label else f"rc1_cell{'_'.join(map(str, args.cell))}"
    print(f"{len(cells)} cells, branch threshold {args.min_branch:g} um"
          + (f", IPL depth {args.depth_range[0]:g} to {args.depth_range[1]:g}" if args.depth_range else ""))
    table, sholls, hulls = run(cells, args.min_branch, args.depth_range, roots)
    extent = tracing_extent(table.index.tolist())
    table = table.join(extent[["MinZ", "MaxZ", "OffEdge"]])
    args.out.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.out / f"{name}_morphometrics.csv")
    sholls.to_csv(args.out / f"{name}_sholl.csv", index=False)
    hulls.to_csv(args.out / f"{name}_hulls.csv", index=False)
    shown = ["RootLocation", "RootRadius_um", "RootZ", "Cable_um", "BranchPoints", "Tips", "UnmarkedEnds",
             "ShollMax", "FieldDiameter_um", "OffEdge"]
    with pd.option_context("display.width", 200, "display.max_columns", 20, "display.max_rows", 400):
        print(table[shown].sort_values("Cable_um", ascending=False).to_string())
    print(f"wrote {name}_morphometrics.csv, {name}_sholl.csv and {name}_hulls.csv in {args.out}")
    if args.figure:
        draw(table, sholls, f"{args.label or 'cells'}: one point per cell", args.out / f"{name}_morphometrics.png",
             min_cable=100.0)
        print(f"wrote {args.out / (name + '_morphometrics.png')}")


if __name__ == "__main__":
    main()
