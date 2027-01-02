"""Compare two classes' median counts within bands of tracing extent with a permutation test, e.g. AII against AI amacrine cells.

Reads Viking's public, read-only OData service for RC1; no account is needed. For each of two classes it counts,
per whole cell, the cells of a partner class it is linked to (``convergence.pathway``; only linked synapses count):

* ``--side post`` (default): **convergence**, partner-class cells with a linked synapse onto the cell; extent is the
  locations drawn on the cell (``compare_cell_class.tracing_extent``);
* ``--side pre``: **divergence**, partner-class cells the cell makes a linked synapse onto; extent is the output
  structures of the pathway's type drawn on it (e.g. ribbon synapses).

Only whole cells (spanning ``--min-sections`` sections or more, nothing off the edge) are kept. The two classes'
cells are pooled and cut into ``--bands`` bands of extent with equal numbers of cells, so a band can hold more cells
of one class than of the other. In each band the script takes the difference of the two classes' medians, and
combines the bands two ways:

* ``cells``: each band weighted by its number of cells;
* ``balance``: each band weighted by n_A x n_B / (n_A + n_B), which is largest when a band holds both classes
  equally and small when one class has only a cell or two there (the weight of a difference between two group
  means, as in stratified tests such as van Elteren's).

A band with no cell of one class is skipped. The two-sided p-value comes from shuffling the class labels only within
each band (``--permutations`` times, fixed seed), so every shuffled data set has the same number of cells of each
class in each band as the real one. ``--bands 1`` gives the unmatched test, for comparison.

Usage::

    python band_median_perm.py --a "GAC Aii" --b "yAC Ai" --partner RodBC --out . --figure

writes ``rc1_band_median_perm_<a>_<b>_<partner>_<side>.csv`` (one row per band), ``..._test.csv`` (one row per
number of bands and weighting) and ``..._cells.csv`` (one row per whole cell), and with ``--figure`` ``....png``.
Takes about a minute. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too for ``--figure``) and
``convergence.py``, ``compare_cell_class.py``, ``partner_classes.py``, ``connectivity_matrix.py`` and ``motifs.py``
in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import get_all, tracing_extent
from convergence import MIN_SECTIONS, pathway
from stats_common import PERM_TOLERANCE, SEED

BANDS = 3
PERMUTATIONS = 10_000
#: A band with fewer cells than this of either class is flagged: its median difference rests on one or two cells.
MIN_PER_CLASS = 3
SIDES = {"post": ("Convergence", "Locations"), "pre": ("Divergence", "Outputs")}


@lru_cache(maxsize=None)
def _cached(path: str, params: tuple) -> list:
    return get_all(path, dict(params))


def cached_get_all(path: str, params: dict[str, str] | None = None) -> list:
    """``get_all`` that reads each query once, so the second class reuses the first class's structures and links."""
    return _cached(path, tuple(sorted((params or {}).items())))


def class_cells(a: str, b: str, partner: str, side: str = "post", min_sections: int = MIN_SECTIONS) -> pd.DataFrame:
    """One row per whole cell of classes ``a`` and ``b``: ``Class``, the count, its extent and ``Linked %``."""
    measure, extent = SIDES[side]
    frames = []
    for name in (a, b):
        pre, post = (partner, name) if side == "post" else (name, partner)
        cells = pathway(pre, post, min_sections, fetch=cached_get_all)[side]
        cells.index = cells.index.astype(int)
        cells.index.name = "Cell"
        if side == "post":
            cells["Locations"] = tracing_extent(cells.index.tolist(), fetch=cached_get_all)["Locations"].reindex(cells.index)
        whole = cells[(cells["Sections"] >= min_sections) & (cells["OffEdge"] == 0)]
        frames.append(whole[[measure, extent, "Linked %"]].assign(Class=name))
    return pd.concat(frames)


# [test]
def assign_bands(cells: pd.DataFrame, extent: str, bands: int) -> np.ndarray:
    """Band 1 to ``bands`` per cell: equal numbers of the pooled cells per band, ties broken by row order."""
    return pd.qcut(cells[extent].rank(method="first"), bands, labels=False).to_numpy() + 1


def weighted_difference(values: np.ndarray, is_a: np.ndarray, band: np.ndarray, weighting: str) -> float:
    """Median of A minus median of B in each band, averaged over the bands that hold both classes."""
    total = weights = 0.0
    for b in np.unique(band):
        x, y = values[(band == b) & is_a], values[(band == b) & ~is_a]
        if len(x) == 0 or len(y) == 0:
            continue  # nothing to compare in this band
        w = len(x) + len(y) if weighting == "cells" else len(x) * len(y) / (len(x) + len(y))
        total += w * (np.median(x) - np.median(y))
        weights += w
    return total / weights if weights else np.nan


def banded_test(cells: pd.DataFrame, measure: str, extent: str, a_name: str, bands: int, weighting: str = "cells",
                n: int = PERMUTATIONS, seed: int = SEED) -> tuple[float, float]:
    """Weighted within-band median difference (A minus B) and its two-sided p-value from shuffling the class labels
    within each band. The observed labelling counts as one of the shuffles."""
    rng = np.random.default_rng(seed)
    values, band = cells[measure].to_numpy(float), assign_bands(cells, extent, bands)
    is_a = (cells["Class"] == a_name).to_numpy()
    observed = weighted_difference(values, is_a, band, weighting)
    members = [np.flatnonzero(band == b) for b in np.unique(band)]
    hits = 0
    for _ in range(n):
        shuffled = is_a.copy()
        for m in members:
            shuffled[m] = rng.permutation(shuffled[m])  # labels move only between cells of the same band
        hits += abs(weighted_difference(values, shuffled, band, weighting)) >= abs(observed) - PERM_TOLERANCE
    return float(observed), float((hits + 1) / (n + 1))
# [/test]


def band_table(cells: pd.DataFrame, measure: str, extent: str, names: tuple[str, str], bands: int) -> pd.DataFrame:
    """One row per band: extent range, cells and median of each class, their difference, both weights, a flag."""
    cells = cells.assign(Band=assign_bands(cells, extent, bands))
    rows = []
    for band, kept in cells.groupby("Band"):
        x = kept.loc[kept["Class"] == names[0], measure]
        y = kept.loc[kept["Class"] == names[1], measure]
        both = len(x) > 0 and len(y) > 0
        flag = ("one class only: skipped" if not both else
                f"under {MIN_PER_CLASS} cells of one class" if min(len(x), len(y)) < MIN_PER_CLASS else "")
        rows.append({"Band": band, "Extent from": int(kept[extent].min()), "Extent to": int(kept[extent].max()),
                     f"{names[0]} cells": len(x), f"{names[1]} cells": len(y),
                     f"{names[0]} median": x.median(), f"{names[1]} median": y.median(),
                     "Difference": x.median() - y.median() if both else np.nan,
                     "Weight (cells)": len(x) + len(y) if both else 0,
                     "Weight (balance)": round(len(x) * len(y) / (len(x) + len(y)), 2) if both else 0,
                     "Flag": flag})
    return pd.DataFrame(rows)


def draw(cells: pd.DataFrame, table: pd.DataFrame, measure: str, extent: str, names: tuple[str, str],
         partner: str, side: str, path: Path) -> None:
    """One point per cell against its extent, class by colour and marker, with each band's two medians."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter, MaxNLocator

    rng = np.random.default_rng(SEED)
    fig, ax = plt.subplots(figsize=(8, 6.5))
    styles = ((names[0], dict(marker="o", color="#0072B2", ls="-")), (names[1], dict(marker="s", color="#D55E00",
                                                                                     ls="--")))
    for name, style in styles:
        kept = cells[cells["Class"] == name]
        jitter = rng.uniform(-0.15, 0.15, len(kept))  # counts are whole numbers; spread ties apart
        ax.scatter(kept[extent], kept[measure] + jitter, s=42, alpha=0.8, marker=style["marker"],
                   color=style["color"], edgecolors="black", linewidths=0.4, label=f"{name} cells")
        for _, band in table.iterrows():
            if not np.isnan(band[f"{name} median"]):
                ax.hlines(band[f"{name} median"], band["Extent from"], band["Extent to"], color=style["color"],
                          ls=style["ls"], lw=3)
    for i, band in table.iterrows():
        if i > 0:
            ax.axvline(band["Extent from"], color="#999999", lw=0.8, ls=":")
        middle = (band["Extent from"] * band["Extent to"]) ** 0.5  # the band's centre on a log axis
        ax.text(middle, 1.0, f"{band[f'{names[0]} cells']} : {band[f'{names[1]} cells']}", ha="center", va="bottom",
                transform=ax.get_xaxis_transform(), fontsize=12)
    ax.set_xscale("log")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
    ax.xaxis.set_minor_formatter(FuncFormatter(lambda value, _: f"{value:g}" if str(int(value))[0] in "25" else ""))
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    what = "locations drawn on the cell" if side == "post" else "output synapses drawn on the cell"
    ax.set_xlabel(f"{what} (log scale)")
    ax.set_ylabel(f"{partner} cells onto one cell" if side == "post" else f"{partner} cells reached by one cell")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper left", fontsize=11, title="bars: band medians\nabove: cells per band",
              title_fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--a", default="GAC Aii", help='first class label (default "GAC Aii")')
    parser.add_argument("--b", default="yAC Ai", help='second class label (default "yAC Ai")')
    parser.add_argument("--partner", default="RodBC", help="partner class label (default RodBC)")
    parser.add_argument("--side", choices=sorted(SIDES), default="post",
                        help="post: count partners onto each cell (default); pre: partners each cell reaches")
    parser.add_argument("--bands", type=int, default=BANDS, help=f"bands of extent (default {BANDS})")
    parser.add_argument("--min-sections", type=int, default=MIN_SECTIONS,
                        help=f"fewest sections a whole cell spans (default {MIN_SECTIONS})")
    parser.add_argument("--permutations", type=int, default=PERMUTATIONS,
                        help=f"shuffles for the p-value (default {PERMUTATIONS})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the cells and band medians")
    args = parser.parse_args()
    names, (measure, extent) = (args.a, args.b), SIDES[args.side]
    try:
        cells = class_cells(args.a, args.b, args.partner, args.side, args.min_sections)
    except ValueError as error:
        parser.error(str(error))
    if not 1 <= args.bands <= len(cells):
        parser.error(f"{len(cells)} whole cells in the two classes; --bands must be 1 to {len(cells)}")
    table = band_table(cells, measure, extent, names, args.bands)
    tests = []
    for bands in sorted({1, args.bands}):
        for weighting in (("cells",) if bands == 1 else ("cells", "balance")):
            d, p = banded_test(cells, measure, extent, args.a, bands, weighting, args.permutations)
            tests.append({"Bands": bands, "Weighting": weighting, "Difference": round(d, 2), "p": round(p, 4)})
    tests = pd.DataFrame(tests)
    args.out.mkdir(parents=True, exist_ok=True)
    stem = "rc1_band_median_perm_" + "_".join(re.sub(r"[^A-Za-z0-9]+", "", n)
                                              for n in (args.a, args.b, args.partner, args.side))
    table.to_csv(args.out / f"{stem}.csv", index=False)
    tests.to_csv(args.out / f"{stem}_test.csv", index=False)
    cells.to_csv(args.out / f"{stem}_cells.csv")
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(table.to_string(index=False))
        print(tests.to_string(index=False))
    print(f"wrote {stem}.csv, {stem}_test.csv and {stem}_cells.csv in {args.out}")
    if args.figure:
        draw(cells, table, measure, extent, names, args.partner, args.side, args.out / f"{stem}.png")
        print(f"wrote {stem}.png")


if __name__ == "__main__":
    main()
