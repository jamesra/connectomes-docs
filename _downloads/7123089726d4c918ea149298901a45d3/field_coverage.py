"""Measure how the dendritic fields of one RC1 cell class cover the retina: overlap between cells and coverage factor.

Reads the two tables ``morphometrics.py --label <class>`` writes: ``rc1_<class>_morphometrics.csv`` (one row per
cell, with its root position) and ``rc1_<class>_hulls.csv`` (each cell's field outline, the convex hull of its
skeleton seen en face). No network access. It reports:

* **overlap** for every pair of cells whose fields touch: the shared area, as a share of the smaller field;
* **coverage factor**: how many fields cover an average point of the retina. It is measured on a 1 µm grid inside a
  *sampled region*, the convex hull of the cells' roots (where cells of the class were found), and again inside the
  *inner region*, that hull shrunk by the median field radius, where a point's covering cells are unlikely to lie
  outside the region. The inner value is the one to report. The shares of points covered by no field and by two or
  more are given too, and for comparison the classic estimate, cell density times mean field area.

Cells with less than ``--min-cable`` µm of cable are fragments and are left out; their fields would be too small.

Usage::

    python field_coverage.py --label CBb5 --min-cable 100 --figure

prints the coverage and the most overlapping pairs, and writes ``rc1_<class>_overlap.csv`` (one row per touching
pair) and with ``--figure`` ``rc1_<class>_coverage.png``. Needs ``numpy`` and ``pandas`` (``matplotlib`` too for
``--figure``) and ``morphometrics.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import label_stem
from morphometrics import convex_hull, polygon_area

#: Cells with less traced cable than this (µm, in the measured part) are fragments, left out.
MIN_CABLE_UM = 100.0
#: Spacing of the grid on which coverage is counted (µm).
GRID_UM = 1.0


# [clip]
def clip(subject: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """The part of a convex polygon to the left of the directed line a -> b (one Sutherland-Hodgman step)."""
    def side(p: np.ndarray) -> float:
        return float((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]))

    out = []
    for p, q in zip(subject, np.roll(subject, -1, axis=0)):
        sp, sq = side(p), side(q)
        if sp >= 0:
            out.append(p)
        if sp * sq < 0:
            out.append(p + (q - p) * sp / (sp - sq))
    return np.array(out).reshape(-1, 2)


def intersection(p: np.ndarray, q: np.ndarray) -> np.ndarray:
    """The intersection of two convex polygons given counter-clockwise."""
    out = p
    for a, b in zip(q, np.roll(q, -1, axis=0)):
        if len(out) == 0:
            break
        out = clip(out, a, b)
    return out


def shrink(polygon: np.ndarray, distance: float) -> np.ndarray:
    """A convex polygon (counter-clockwise) with every edge moved ``distance`` inward; empty if nothing is left."""
    out = polygon
    for a, b in zip(polygon, np.roll(polygon, -1, axis=0)):
        edge = b - a
        inward = np.array([-edge[1], edge[0]]) / np.linalg.norm(edge) * distance
        out = clip(out, a + inward, b + inward)
        if len(out) == 0:
            break
    return out
# [/clip]


def inside(points: np.ndarray, polygon: np.ndarray) -> np.ndarray:
    """True for each point inside (or on) a convex polygon given counter-clockwise."""
    if len(polygon) < 3:
        return np.zeros(len(points), dtype=bool)
    result = np.ones(len(points), dtype=bool)
    for a, b in zip(polygon, np.roll(polygon, -1, axis=0)):
        result &= (b[0] - a[0]) * (points[:, 1] - a[1]) - (b[1] - a[1]) * (points[:, 0] - a[0]) >= -1e-9
    return result


# [coverage]
def coverage(cells: pd.DataFrame, hulls: dict[int, np.ndarray]) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """(coverage per region, overlap per touching pair, the grids and regions for drawing)."""
    roots = cells[["RootX_um", "RootY_um"]].to_numpy()
    region = convex_hull(roots)
    field_radius = float(np.median(np.sqrt(cells["FieldArea_um2"] / np.pi)))
    inner = shrink(region, field_radius)
    corners = np.vstack([region, *hulls.values()])
    low, high = corners.min(axis=0), corners.max(axis=0)
    xs, ys = np.arange(low[0], high[0], GRID_UM), np.arange(low[1], high[1], GRID_UM)
    grid = np.column_stack([g.ravel() for g in np.meshgrid(xs, ys)])
    count = np.zeros(len(grid), dtype=int)
    for hull in hulls.values():
        count += inside(grid, hull)
    rows = []
    for name, polygon in (("sampled region", region), ("inner region", inner)):
        keep = inside(grid, polygon)
        n_roots = int(inside(roots, polygon).sum())
        area = polygon_area(polygon)
        rows.append({
            "Region": name, "Area_um2": round(area), "Cells with root inside": n_roots,
            "Coverage factor": round(float(count[keep].mean()), 2) if keep.any() else np.nan,
            "Uncovered %": round(100 * float((count[keep] == 0).mean()), 1) if keep.any() else np.nan,
            "Covered by 2+ %": round(100 * float((count[keep] >= 2).mean()), 1) if keep.any() else np.nan,
            "Density x mean area": round(n_roots / area * float(cells["FieldArea_um2"].mean()), 2) if area else np.nan,
        })
    pairs = []
    ids = list(hulls)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            shared = polygon_area(intersection(hulls[a], hulls[b]))
            if shared > 0:
                smaller = min(polygon_area(hulls[a]), polygon_area(hulls[b]))
                pairs.append({"CellA": a, "CellB": b, "Overlap_um2": round(shared, 1),
                              "Share of smaller %": round(100 * shared / smaller, 1),
                              "RootDistance_um": round(float(np.linalg.norm(
                                  cells.loc[a, ["RootX_um", "RootY_um"]].to_numpy(float)
                                  - cells.loc[b, ["RootX_um", "RootY_um"]].to_numpy(float))), 1)})
    pairs = pd.DataFrame(pairs, columns=["CellA", "CellB", "Overlap_um2", "Share of smaller %", "RootDistance_um"])
    drawing = {"grid": grid, "count": count, "xs": xs, "ys": ys, "region": region, "inner": inner}
    return pd.DataFrame(rows).set_index("Region"), pairs, drawing
# [/coverage]


def load(label: str, folder: Path, min_cable: float) -> tuple[pd.DataFrame, dict[int, np.ndarray], int]:
    """The cells kept, their field outlines, and how many cells were left out as fragments."""
    stem = folder / f"rc1_{label_stem(label)}"
    cells = pd.read_csv(f"{stem}_morphometrics.csv", index_col="Cell")
    outlines = pd.read_csv(f"{stem}_hulls.csv")
    kept = cells[cells["Cable_um"] >= min_cable]
    hulls = {cell: outline.sort_values("Vertex")[["X_um", "Y_um"]].to_numpy(float)
             for cell, outline in outlines.groupby("Cell") if cell in kept.index}
    hulls = {cell: hull for cell, hull in hulls.items() if len(hull) >= 3}
    return kept.loc[list(hulls)], hulls, len(cells) - len(hulls)


def draw(cells: pd.DataFrame, hulls: dict[int, np.ndarray], drawing: dict, title: str, path: Path) -> None:
    """Left: every field outline en face, roots as dots, the two regions dashed. Right: fields covering each point."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt
    from matplotlib.colors import BoundaryNorm, ListedColormap

    fig, (left, right) = plt.subplots(1, 2, figsize=(11.5, 5.6))
    colours = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9", "#D55E00"]
    for k, hull in enumerate(hulls.values()):
        ring = np.vstack([hull, hull[:1]])
        left.fill(ring[:, 0], ring[:, 1], color=colours[k % len(colours)], alpha=0.12)
        left.plot(ring[:, 0], ring[:, 1], color=colours[k % len(colours)], linewidth=1.3)
    left.scatter(cells["RootX_um"], cells["RootY_um"], s=14, color="black", zorder=3)
    for ax in (left, right):
        for polygon, style, name in ((drawing["region"], "--", "sampled region"), (drawing["inner"], ":", "inner region")):
            if len(polygon) >= 3:
                ring = np.vstack([polygon, polygon[:1]])
                ax.plot(ring[:, 0], ring[:, 1], style, color="black", linewidth=1.4, label=name)
        ax.set_xlim(drawing["xs"][0], drawing["xs"][-1] + GRID_UM)
        ax.set_ylim(drawing["ys"][0], drawing["ys"][-1] + GRID_UM)
        ax.set_aspect("equal")
        ax.set_xlabel("x (µm)")
    left.set_ylabel("y (µm)")
    left.legend(handles=left.get_lines()[-2:], frameon=True, framealpha=0.9, loc="lower left", fontsize=11)
    left.set_title(f"{title}: {len(hulls)} fields", fontsize=13, loc="left")
    count = drawing["count"].reshape(len(drawing["ys"]), len(drawing["xs"]))
    top = max(4, int(count.max()))
    cmap = ListedColormap(["#ffffff", *plt.get_cmap("Blues")(np.linspace(0.3, 1.0, top))])
    image = right.imshow(count, origin="lower", cmap=cmap, norm=BoundaryNorm(np.arange(-0.5, top + 1.5), cmap.N),
                         extent=(drawing["xs"][0], drawing["xs"][-1] + GRID_UM,
                                 drawing["ys"][0], drawing["ys"][-1] + GRID_UM), interpolation="nearest")
    right.set_title("fields covering each point", fontsize=13, loc="left")
    bar = fig.colorbar(image, ax=right, ticks=range(0, top + 1), shrink=0.8)
    bar.set_label("fields")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", required=True, help="the class label given to morphometrics.py, e.g. CBb5")
    parser.add_argument("--min-cable", type=float, default=MIN_CABLE_UM,
                        help=f"leave out cells with less cable than this, in um (default {MIN_CABLE_UM:g})")
    parser.add_argument("--figure", action="store_true", help="also draw the fields and the coverage map")
    parser.add_argument("--out", type=Path, default=Path("."), help="folder with the morphometrics tables, and for output")
    args = parser.parse_args()
    cells, hulls, left_out = load(args.label, args.out, args.min_cable)
    if len(cells) < 3:
        parser.error(f"{len(cells)} cells with at least {args.min_cable:g} um of cable; need 3 or more")
    table, pairs, drawing = coverage(cells, hulls)
    stem = f"rc1_{label_stem(args.label)}"
    pairs.to_csv(args.out / f"{stem}_overlap.csv", index=False)
    print(f"{len(cells)} cells kept, {left_out} left out (under {args.min_cable:g} um of cable or no field)")
    print(f"median field diameter {cells['FieldDiameter_um'].median():.1f} um; "
          f"inner region = sampled region shrunk by the median field radius")
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(table.to_string())
        print(f"\n{len(pairs)} touching pairs; median share of the smaller field "
              f"{pairs['Share of smaller %'].median() if len(pairs) else 0:.1f} %. Largest overlaps:")
        print(pairs.sort_values("Share of smaller %", ascending=False).head(10).to_string(index=False))
    print(f"wrote {stem}_overlap.csv in {args.out}")
    if args.figure:
        draw(cells, hulls, drawing, args.label, args.out / f"{stem}_coverage.png")
        print(f"wrote {args.out / (stem + '_coverage.png')}")


if __name__ == "__main__":
    main()
