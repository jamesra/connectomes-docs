"""Test whether an RC1 cell class spaces its somata as a mosaic, and whether two labels form two mosaics or one.

Reads Viking's public, read-only OData service for RC1; no account is needed. Somata, the region (the volume's
lateral edge) and the edge-corrected nearest-neighbour regularity index come from ``mosaic_regularity.py``. This
script adds two things:

* **Voronoi domains.** Each soma's domain is the part of the plane nearer to it than to any other soma of the class.
  The Voronoi domain regularity index is the mean domain area divided by its standard deviation. A domain that
  reaches beyond the volume's edge is shaped by somata nobody can see, so only domains wholly inside the region
  count. Both indices are compared with random patterns of the same number of somata in the same region, kept at
  least one median soma diameter apart.
* **Two labels, one mosaic or two** (``--b``). If two labels are one type split at random, each label is a random
  half of one mosaic and is less regular than the whole. If they are two types, each label is a mosaic of its own.
  The test compares the mean of the two labels' regularity indices with random splits of the same somata into
  groups of the same sizes.

Usage::

    python class_tiling.py --a CBb3 --b CBb3n --out . --figure
    python class_tiling.py --a "GAC Aii" --out .

prints the measures and writes ``rc1_<a>[_vs_<b>]_tiling.csv`` (one row per soma) and with ``--figure``
``rc1_<a>[_vs_<b>]_tiling.png``. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too for
``--figure``) and ``mosaic_regularity.py`` with the scripts it reads (``edge_effects.py``, ``compare_cell_class.py``,
``partner_classes.py``, ``morphometrics.py``, ``cable_distance.py``, ``synapse_density.py``, ``cell_skeleton.py``)
in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import label_stem
from edge_effects import distance_inside, nm_per_px, volume_edge
from morphometrics import polygon_area
from mosaic_regularity import MIN_SOMA_UM, random_inside, regularity, somata
from stats_common import PERM_TOLERANCE, SEED

#: Random patterns per baseline and random splits for the two-label test.
RUNS = 1000
#: Fewer whole domains than this inside the region give no Voronoi index.
MIN_DOMAINS = 5
#: The "large square" that bounds every Voronoi domain is this many times the region's longest side, so no domain
#: is cut by it. Provisional: any value well above 2 gives the same domains.
SPAN_FACTOR = 10


# [voronoi]
def clip(polygon: np.ndarray, normal: np.ndarray, limit: float) -> np.ndarray:
    """The part of a convex polygon where ``normal . x <= limit`` (one Sutherland-Hodgman step)."""
    out = []
    for start, end in zip(polygon, np.roll(polygon, -1, axis=0)):
        start_in, end_in = normal @ start <= limit, normal @ end <= limit
        if start_in:
            out.append(start)
        if start_in != end_in:
            t = (limit - normal @ start) / (normal @ (end - start))
            out.append(start + t * (end - start))
    return np.array(out)


def voronoi_domains(points: np.ndarray, edge: np.ndarray) -> tuple[np.ndarray, np.ndarray, list[np.ndarray]]:
    """Each point's Voronoi domain: its area (µm²), whether it lies wholly inside the region, and its polygon.

    A domain is cut from a large square by the perpendicular bisector with every other point, nearest first. A
    domain that is unbounded, or that reaches beyond the region's edge, is marked as not inside.
    """
    span = SPAN_FACTOR * float(np.ptp(edge, axis=0).max())
    centre = edge.mean(axis=0)
    square = centre + span * np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], dtype=float)
    areas, inside, polygons = [], [], []
    for i, p in enumerate(points):
        others = np.delete(points, i, axis=0)
        order = np.argsort(np.linalg.norm(others - p, axis=1))
        cell = square.copy()
        for q in others[order]:
            if np.linalg.norm(q - p) > 2 * np.linalg.norm(cell - p, axis=1).max():
                break  # no further bisector can cut the domain
            cell = clip(cell, q - p, float((q - p) @ (p + q) / 2))
        polygons.append(cell)
        areas.append(polygon_area(cell))
        inside.append(bool((distance_inside(cell, edge) >= 0).all()))
    return np.array(areas), np.array(inside), polygons


def voronoi_index(points: np.ndarray, edge: np.ndarray) -> tuple[float, int]:
    """Mean / SD of the areas of the domains wholly inside the region, and how many there are."""
    areas, inside, _ = voronoi_domains(points, edge)
    kept = areas[inside]
    if len(kept) < MIN_DOMAINS:
        return float("nan"), len(kept)
    return float(kept.mean() / kept.std(ddof=1)), len(kept)
# [/voronoi]


def baselines(n: int, edge: np.ndarray, spacing: float, runs: int, rng: np.random.Generator) -> np.ndarray:
    """Both indices of ``runs`` random patterns of ``n`` somata at least ``spacing`` apart: one row per pattern."""
    rows = []
    for _ in range(runs):
        points = random_inside(n, edge, rng, spacing)
        rows.append((regularity(points, edge)[0], voronoi_index(points, edge)[0]))
    return np.array(rows)


# [split]
def split_test(a: np.ndarray, b: np.ndarray, edge: np.ndarray, runs: int = RUNS,
               seed: int = SEED) -> tuple[float, np.ndarray]:
    """Mean of the two labels' regularity indices, and the same for random splits of their somata.

    Each random split keeps the two labels' sizes. Two independent mosaics score above the random splits; two
    random halves of one mosaic score like them.
    """
    points = np.vstack([a, b])
    is_b = np.r_[np.zeros(len(a), bool), np.ones(len(b), bool)]

    def score(labels: np.ndarray) -> float:
        return (regularity(points[~labels], edge)[0] + regularity(points[labels], edge)[0]) / 2

    rng = np.random.default_rng(seed)
    return score(is_b), np.array([score(rng.permutation(is_b)) for _ in range(runs)])
# [/split]


def label_table(label: str, edge: np.ndarray, min_soma_um: float) -> tuple[pd.DataFrame, int]:
    """One row per soma of ``label`` with the edge, nearest-neighbour and Voronoi columns; and the cells left out."""
    table, left_out = somata(label, min_soma_um)
    if len(table) < 3:
        raise ValueError(f"{len(table)} somata of {label!r} with a radius of {min_soma_um} um or more; need 3")
    points = table[["X_um", "Y_um"]].to_numpy(float)
    _, nnd, reference = regularity(points, edge)
    areas, inside, _ = voronoi_domains(points, edge)
    table = table.assign(Label=label, Edge_um=distance_inside(points, edge).round(1), NND_um=nnd.round(1),
                         Reference=reference, Domain_um2=np.round(areas, 0), DomainInside=inside)
    return table, len(left_out)


def describe(label: str, table: pd.DataFrame, left_out: int, edge: np.ndarray, runs: int,
             rng: np.random.Generator) -> tuple[list[str], np.ndarray, float]:
    """Printed lines for one label, its random-pattern baselines, and its regularity index."""
    points = table[["X_um", "Y_um"]].to_numpy(float)
    index = regularity(points, edge)[0]
    vdri, domains = voronoi_index(points, edge)
    diameter = float(2 * table["Radius_um"].median())
    random = baselines(len(points), edge, diameter, runs, rng)
    lines = [f"{label}: {len(points)} somata ({left_out} cells of the label have no soma and are left out)",
             f"  nearest-neighbour index {index:.2f} over {int(table['Reference'].sum())} reference somata; "
             f"random somata {diameter:.1f} um apart: median {np.nanmedian(random[:, 0]):.2f}, "
             f"{np.mean(random[:, 0] >= index):.3f} as regular or more"]
    if np.isnan(vdri):
        lines.append(f"  Voronoi index: only {domains} domains lie wholly inside the volume; need {MIN_DOMAINS}")
    else:
        lines.append(f"  Voronoi index {vdri:.2f} over {domains} domains wholly inside the volume; random: median "
                     f"{np.nanmedian(random[:, 1]):.2f}, {np.nanmean(random[:, 1] >= vdri):.3f} as regular or more")
    return lines, random, index


def draw(tables: list[pd.DataFrame], edge: np.ndarray, bottom: tuple[np.ndarray, float, str], path: Path) -> None:
    """Each label's somata and Voronoi domains (top), and the test against random splits or patterns (bottom)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig = plt.figure(figsize=(7.5, 9 if len(tables) == 2 else 11))
    grid = fig.add_gridspec(2, len(tables), height_ratios=[1.25 if len(tables) == 2 else 2, 1])
    ring = np.vstack([edge, edge[:1]])
    styles = [("o", "#1b4f72", "#cfe0ef"), ("^", "#c45a00", "#f6dcc4")]
    for k, table in enumerate(tables):
        ax = fig.add_subplot(grid[0, k])
        points = table[["X_um", "Y_um"]].to_numpy(float)
        _, inside, polygons = voronoi_domains(points, edge)
        marker, colour, fill = styles[k]
        for polygon, whole in zip(polygons, inside):
            closed = np.vstack([polygon, polygon[:1]])
            if whole:
                ax.fill(closed[:, 0], closed[:, 1], color=fill, lw=0)
            ax.plot(closed[:, 0], closed[:, 1], color="0.55", lw=0.6)
        ax.plot(ring[:, 0], ring[:, 1], color="black", lw=1.2, ls="--")
        ax.scatter(points[:, 0], points[:, 1], marker=marker, s=22, color=colour, zorder=3)
        ax.set_xlim(edge[:, 0].min() - 10, edge[:, 0].max() + 10)
        ax.set_ylim(edge[:, 1].max() + 10, edge[:, 1].min() - 10)
        ax.set_aspect("equal")
        ax.set_xlabel("X (µm)")
        if k == 0:
            ax.set_ylabel("Y (µm)")
        ax.set_title(f"{table['Label'].iloc[0]}: {len(points)} somata, {int(inside.sum())} whole domains",
                     fontsize=10)
    ax = fig.add_subplot(grid[1, :])
    null, observed, what = bottom
    null = null[~np.isnan(null)]
    ax.hist(null, bins=40, color="0.65", label=what)
    ax.axvline(observed, color="#c45a00", lw=2, label=f"the labels: {observed:.2f}")
    ax.set_xlabel("nearest-neighbour regularity index (mean / SD)")
    ax.set_ylabel("count")
    ax.legend(fontsize=8, frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--a", required=True, help='cell class label, exactly as in RC1, e.g. "GAC Aii"')
    parser.add_argument("--b", help="a second label: test whether the two form two mosaics or one")
    parser.add_argument("--min-soma-um", type=float, default=MIN_SOMA_UM,
                        help=f"smallest radius of a soma's widest circle, µm (default {MIN_SOMA_UM})")
    parser.add_argument("--runs", type=int, default=RUNS,
                        help=f"random patterns per baseline and random splits (default {RUNS})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the maps and the test (needs matplotlib)")
    args = parser.parse_args()
    edge = volume_edge() * nm_per_px() / 1000
    rng = np.random.default_rng(SEED)
    tables, indices, random = [], [], None
    for label in [args.a] + ([args.b] if args.b else []):
        try:
            table, left_out = label_table(label, edge, args.min_soma_um)
        except ValueError as error:
            parser.error(str(error))
        lines, random, index = describe(label, table, left_out, edge, args.runs, rng)
        print("\n".join(lines))
        tables.append(table)
        indices.append(index)
    stem = f"rc1_{label_stem(args.a)}" + (f"_vs_{label_stem(args.b)}" if args.b else "")
    if args.b:
        a, b = (t[["X_um", "Y_um"]].to_numpy(float) for t in tables)
        union = regularity(np.vstack([a, b]), edge)[0]
        observed, null = split_test(a, b, edge, args.runs)
        p = (np.sum(null >= observed - PERM_TOLERANCE) + 1) / (len(null) + 1)
        print(f"both labels as one class: nearest-neighbour index {union:.2f}")
        print(f"mean of the two labels' indices {observed:.2f}; random splits of the same somata: median "
              f"{np.median(null):.2f}, 95th percentile {np.percentile(null, 95):.2f}; p = {p:.4f} "
              f"({len(null)} splits)")
        bottom = (null, observed, "random splits of the same somata (mean of the two indices)")
    else:
        bottom = (random[:, 0], indices[0], "random somata, one soma diameter apart")
    args.out.mkdir(parents=True, exist_ok=True)
    pd.concat(tables).to_csv(args.out / f"{stem}_tiling.csv")
    print(f"wrote {args.out / f'{stem}_tiling.csv'}")
    if args.figure:
        draw(tables, edge, bottom, args.out / f"{stem}_tiling.png")
        print(f"wrote {args.out / f'{stem}_tiling.png'}")


if __name__ == "__main__":
    main()
