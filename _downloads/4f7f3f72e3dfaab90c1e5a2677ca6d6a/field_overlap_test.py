"""Test whether the dendritic fields of two RC1 cell classes overlap more, or less, than chance.

Reads the tables ``morphometrics.py --label <class>`` writes for each class (``rc1_<class>_morphometrics.csv`` and
``rc1_<class>_hulls.csv``: each cell's root and its field outline, the convex hull of its skeleton seen en face), and
uses the helpers of ``field_coverage.py``. No network access.

Each class's fields are counted on a 1 µm grid: how many fields of ``--a`` and how many of ``--b`` cover each point.
Inside the window where both classes were sampled (each class's *inner region*, the convex hull of its roots shrunk
by its median field radius, as in ``field_coverage.py``), the **overlap ratio** is

    mean(count_a * count_b) / (mean(count_a) * mean(count_b))

1 means the two classes' fields ignore each other: a point under an ``--a`` field is as likely to be under a
``--b`` field as any other point. Above 1 the fields gather together; below 1 they avoid each other. Two types that
each tile are expected near 1; two random halves of one tiling type are expected well below 1, because cells of one
type keep their fields apart.

The null hypothesis keeps each class's own pattern and breaks only the relation between them: the ``--b`` fields are
shifted as a whole by a random vector 20 to 80 µm long (rounded to the grid), as in ``class_independence.py``, and
the window becomes ``--a``'s inner region intersected with ``--b``'s shifted inner region. The p-value is two-sided.

Usage::

    python field_overlap_test.py --a CBb3 --b CBb3n --min-cable 100 --out . --figure

prints the ratio against the shifts and the cross pairs that overlap most, and writes ``rc1_<a>_x_<b>_fields.csv``
(one row per touching pair of an ``--a`` and a ``--b`` field) and with ``--figure`` ``rc1_<a>_x_<b>_fields.png``.
Needs ``numpy`` and ``pandas`` (``matplotlib`` too for ``--figure``) and ``field_coverage.py`` and
``morphometrics.py`` (with the scripts it imports) in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import label_stem
from field_coverage import GRID_UM, MIN_CABLE_UM, inside, intersection, load, shrink
from morphometrics import convex_hull, polygon_area
from stats_common import CI_HIGH_PCT, CI_LOW_PCT, PERM_TOLERANCE, SEED

#: Random shifts of the second class; the smallest possible p-value is 2 / (RUNS + 1).
RUNS = 1000
#: Length of the random shifts (µm), as in class_independence.py.
SHIFT_MIN_UM = 20.0
SHIFT_MAX_UM = 80.0
#: A shifted window smaller than this share of the unshifted one is not used.
MIN_WINDOW_SHARE = 0.25


def inner_region(cells: pd.DataFrame) -> np.ndarray:
    """The convex hull of the cells' roots, shrunk by their median field radius (as in field_coverage.coverage)."""
    region = convex_hull(cells[["RootX_um", "RootY_um"]].to_numpy(float))
    return shrink(region, float(np.median(np.sqrt(cells["FieldArea_um2"] / np.pi))))


# [rasters]
def rasters(a: tuple[pd.DataFrame, dict], b: tuple[pd.DataFrame, dict]) -> dict:
    """Field counts and inner regions of both classes on one grid, padded so that every shift stays on it."""
    regions = [inner_region(cells) for cells, _ in (a, b)]
    corners = np.vstack([*a[1].values(), *b[1].values()])
    low, high = corners.min(axis=0) - SHIFT_MAX_UM, corners.max(axis=0) + SHIFT_MAX_UM
    xs, ys = np.arange(low[0], high[0], GRID_UM), np.arange(low[1], high[1], GRID_UM)
    grid = np.column_stack([g.ravel() for g in np.meshgrid(xs, ys)])
    shape = (len(ys), len(xs))
    counts = []
    for _, hulls in (a, b):
        count = np.zeros(len(grid), dtype=np.int16)
        for hull in hulls.values():
            count += inside(grid, hull)
        counts.append(count.reshape(shape))
    windows = [inside(grid, region).reshape(shape) for region in regions]
    return {"xs": xs, "ys": ys, "count_a": counts[0], "count_b": counts[1],
            "window_a": windows[0], "window_b": windows[1], "regions": regions}


def overlap_ratio(count_a: np.ndarray, count_b: np.ndarray, window: np.ndarray) -> tuple[float, float, float]:
    """(overlap ratio, mean --a count, mean --b count) over the window; NaN if either class is absent there."""
    ca, cb = count_a[window].astype(float), count_b[window].astype(float)
    if not len(ca) or ca.mean() == 0 or cb.mean() == 0:
        return float("nan"), float("nan"), float("nan")
    return float((ca * cb).mean() / (ca.mean() * cb.mean())), float(ca.mean()), float(cb.mean())


def shift_test(r: dict, runs: int = RUNS, seed: int = SEED) -> tuple[tuple[float, float, float], np.ndarray]:
    """The observed (ratio, mean a, mean b), and the ratio for ``runs`` random shifts of the ``--b`` fields."""
    window = r["window_a"] & r["window_b"]
    observed = overlap_ratio(r["count_a"], r["count_b"], window)
    rng = np.random.default_rng(seed)
    length = np.sqrt(rng.uniform(SHIFT_MIN_UM ** 2, SHIFT_MAX_UM ** 2, runs))  # uniform over the annulus' area
    angle = rng.uniform(0, 2 * np.pi, runs)
    steps = np.rint(np.column_stack([length * np.sin(angle), length * np.cos(angle)]) / GRID_UM).astype(int)
    null = np.full(runs, np.nan)
    for k, (dy, dx) in enumerate(steps):
        moved_b = np.roll(r["count_b"], (dy, dx), axis=(0, 1))  # the padding is empty, so nothing wraps in
        moved_window = r["window_a"] & np.roll(r["window_b"], (dy, dx), axis=(0, 1))
        if moved_window.sum() >= MIN_WINDOW_SHARE * window.sum():
            null[k] = overlap_ratio(r["count_a"], moved_b, moved_window)[0]
    return observed, null


def two_sided(observed: float, null: np.ndarray) -> float:
    """Twice the smaller share of shifts at or beyond the observed value on either side, at most 1."""
    values = null[~np.isnan(null)]
    low = (np.sum(values <= observed + PERM_TOLERANCE) + 1) / (len(values) + 1)
    high = (np.sum(values >= observed - PERM_TOLERANCE) + 1) / (len(values) + 1)
    return float(min(1.0, 2 * min(low, high)))
# [/rasters]


def cross_pairs(a: tuple[pd.DataFrame, dict], b: tuple[pd.DataFrame, dict]) -> pd.DataFrame:
    """Every touching pair of an --a and a --b field: shared area, its share of the smaller field, root distance."""
    rows = []
    for cell_a, hull_a in a[1].items():
        for cell_b, hull_b in b[1].items():
            shared = polygon_area(intersection(hull_a, hull_b))
            if shared > 0:
                smaller = min(polygon_area(hull_a), polygon_area(hull_b))
                gap = a[0].loc[cell_a, ["RootX_um", "RootY_um"]].to_numpy(float) \
                    - b[0].loc[cell_b, ["RootX_um", "RootY_um"]].to_numpy(float)
                rows.append({"CellA": cell_a, "CellB": cell_b, "Overlap_um2": round(shared, 1),
                             "Share of smaller %": round(100 * shared / smaller, 1),
                             "RootDistance_um": round(float(np.linalg.norm(gap)), 1)})
    return pd.DataFrame(rows, columns=["CellA", "CellB", "Overlap_um2", "Share of smaller %", "RootDistance_um"])


def draw(a: tuple[pd.DataFrame, dict], b: tuple[pd.DataFrame, dict], r: dict, observed: float, null: np.ndarray,
         names: tuple[str, str], path: Path) -> None:
    """Top: both classes' fields en face and the window. Bottom: the overlap ratio against random shifts."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(7.5, 11), gridspec_kw={"height_ratios": [1.6, 0.8]})
    styles = [("#0072B2", "-", "o"), ("#D55E00", "--", "^")]
    for (cells, hulls), (colour, line, marker), name in zip((a, b), styles, names):
        for k, hull in enumerate(hulls.values()):
            ring = np.vstack([hull, hull[:1]])
            top.fill(ring[:, 0], ring[:, 1], color=colour, alpha=0.10)
            top.plot(ring[:, 0], ring[:, 1], line, color=colour, linewidth=1.2,
                     label=f"{name} ({len(hulls)} fields)" if k == 0 else None)
        top.scatter(cells["RootX_um"], cells["RootY_um"], s=18, marker=marker, color=colour, edgecolors="black",
                    linewidths=0.4, zorder=3)
    window = intersection(*r["regions"]) if all(len(x) >= 3 for x in r["regions"]) else np.empty((0, 2))
    if len(window) >= 3:
        ring = np.vstack([window, window[:1]])
        top.plot(ring[:, 0], ring[:, 1], ":", color="black", linewidth=2, label="window (both inner regions)")
    corners = np.vstack([*a[1].values(), *b[1].values()])
    top.set_xlim(corners[:, 0].min() - 5, corners[:, 0].max() + 5)
    top.set_ylim(corners[:, 1].min() - 5, corners[:, 1].max() + 5)
    top.set_aspect("equal")
    top.set_xlabel("x (µm)")
    top.set_ylabel("y (µm)")
    top.legend(frameon=True, framealpha=0.9, fontsize=11, loc="upper left", bbox_to_anchor=(0, -0.12), ncol=1)
    top.set_title("fields en face", fontsize=13, loc="left")

    values = null[~np.isnan(null)]
    bottom.hist(values, bins=40, color="0.7", edgecolor="white", label=f"{len(values)} random shifts of {names[1]}")
    bottom.axvline(1, color="black", linestyle="--", linewidth=1, label="no relation (1)")
    bottom.axvline(observed, color="#D55E00", linewidth=3, label=f"{names[0]} and {names[1]}: {observed:.2f}")
    bottom.set_xlabel("overlap ratio")
    bottom.set_ylabel("shifts")
    bottom.legend(frameon=False, fontsize=11, loc="upper left")
    bottom.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--a", required=True, help="first class label given to morphometrics.py, e.g. CBb3")
    parser.add_argument("--b", required=True, help="second class label, e.g. CBb3n")
    parser.add_argument("--min-cable", type=float, default=MIN_CABLE_UM,
                        help=f"leave out cells with less cable than this, in um (default {MIN_CABLE_UM:g})")
    parser.add_argument("--runs", type=int, default=RUNS, help=f"random shifts (default {RUNS})")
    parser.add_argument("--figure", action="store_true", help="also draw the fields and the shifts")
    parser.add_argument("--out", type=Path, default=Path("."), help="folder with the morphometrics tables, and for output")
    args = parser.parse_args()
    if args.a == args.b:
        parser.error("give two different labels")
    a, b = (load(label, args.out, args.min_cable)[:2] for label in (args.a, args.b))
    for label, (cells, _) in zip((args.a, args.b), (a, b)):
        if len(cells) < 3:
            parser.error(f"{len(cells)} {label} cells with at least {args.min_cable:g} um of cable; need 3 or more")
    both = a[0].index.intersection(b[0].index)
    if len(both):
        parser.error(f"{len(both)} cells are in both tables: {', '.join(map(str, both[:5]))}")
    r = rasters(a, b)
    if not (r["window_a"] & r["window_b"]).any():
        parser.error("the two classes' inner regions do not overlap; there is no window to compare them in")
    (ratio, mean_a, mean_b), null = shift_test(r, args.runs)
    values = null[~np.isnan(null)]
    pairs = cross_pairs(a, b)
    window_um2 = (r["window_a"] & r["window_b"]).sum() * GRID_UM ** 2
    print(f"{args.a}: {len(a[1])} fields; {args.b}: {len(b[1])} fields (at least {args.min_cable:g} um of cable)")
    print(f"window (both inner regions): {window_um2:.0f} um2; mean fields over a point there: "
          f"{args.a} {mean_a:.2f}, {args.b} {mean_b:.2f}")
    print(f"overlap ratio: {ratio:.2f}; random shifts ({len(values)} used): median {np.median(values):.2f}, "
          f"95 % {np.percentile(values, CI_LOW_PCT):.2f} to {np.percentile(values, CI_HIGH_PCT):.2f}; "
          f"p = {two_sided(ratio, null):.4f}")
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(f"\n{len(pairs)} touching {args.a}-{args.b} pairs; median share of the smaller field "
              f"{pairs['Share of smaller %'].median() if len(pairs) else 0:.1f} %. Largest overlaps:")
        print(pairs.sort_values("Share of smaller %", ascending=False).head(10).to_string(index=False))
    stem = f"rc1_{label_stem(args.a)}_x_{label_stem(args.b)}"
    pairs.to_csv(args.out / f"{stem}_fields.csv", index=False)
    print(f"wrote {stem}_fields.csv in {args.out}")
    if args.figure:
        draw(a, b, r, ratio, null, (args.a, args.b), args.out / f"{stem}_fields.png")
        print(f"wrote {args.out / (stem + '_fields.png')}")


if __name__ == "__main__":
    main()
