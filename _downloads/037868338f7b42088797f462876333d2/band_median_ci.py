"""Put a 95 % confidence interval on each band's median count, e.g. rod bipolar to AII convergence by tracing extent.

Reads Viking's public, read-only OData service for RC1; no account is needed. Takes the per-cell counts and bands of
``convergence_by_extent.per_cell`` (only whole cells are in a band) and gives each band's median two intervals:

* a **percentile bootstrap** over cells: draw as many cells as the band holds, with replacement, from that band,
  take the median, repeat ``--boot`` times; the interval is the 2.5th to 97.5th percentile of the draws. Each cell
  is drawn with all its partners, so the interval reflects how much cells differ, not how many synapses there are;
* a **distribution-free interval** from the band's sorted counts (order statistics): the k-th smallest to the k-th
  largest count, with k the largest for which a Binomial(n, 1/2) gives at least 95 % coverage. It needs no
  resampling, holds for any distribution, and does not exist with fewer than ``MIN_ORDER_CELLS`` cells.

It also gives the difference between the top and bottom band medians with a bootstrap interval (each band drawn
on its own), and, with ``--coverage``, simulates how often each interval covers the true median at smaller band
sizes, using the side's whole cells as the population. The bands are taken as given: their edges come from the
same cells, and the interval does not include the uncertainty of where the edges fall.

Usage::

    python band_median_ci.py --pre RodBC --post "GAC Aii" --out . --coverage --figure

writes ``rc1_band_median_ci_<pre>_<post>.csv`` (one row per side and band), ``..._difference.csv`` and, with
``--coverage``, ``..._coverage.csv``; with ``--figure`` also ``..._<side>.png``. Takes under a minute. Needs
``requests``, ``numpy`` and ``pandas`` (``scipy`` for the order-statistic interval, ``matplotlib`` for ``--figure``)
and ``convergence_by_extent.py``, ``convergence.py``, ``compare_cell_class.py``, ``partner_classes.py``,
``connectivity_matrix.py`` and ``motifs.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binom

from convergence_by_extent import BANDS, per_cell
from stats_common import SEED

#: Bootstrap draws; more draws make the interval's ends more repeatable, not narrower.
BOOT = 10_000
LEVEL = 0.95
#: Below this many cells no order-statistic interval reaches 95 % (2 x 0.5**n > 0.05 for n < 6).
MIN_ORDER_CELLS = 6
#: Bootstrap medians that take this few distinct values give an interval whose ends jump from one count to the
#: next; the script flags the band.
FEW_DISTINCT = 3
#: Band sizes for the coverage simulation, and simulated studies per size.
SIZES = (5, 6, 8, 10, 12, 15, 20, 30)
STUDIES = 2_000
MEASURES = {"post": ("Convergence", "Locations"), "pre": ("Divergence", "Outputs")}


# [bootstrap]
def bootstrap_median(values: np.ndarray, boot: int = BOOT, rng: np.random.Generator | None = None) -> np.ndarray:
    """``boot`` medians of resamples of ``values`` (one value per cell), each the size of ``values``."""
    rng = rng or np.random.default_rng(SEED)
    draw = rng.integers(0, len(values), size=(boot, len(values)))  # each row: one resample of the band's cells
    return np.median(values[draw], axis=1)


def order_interval(values: np.ndarray, level: float = LEVEL) -> tuple[float, float, float]:
    """Distribution-free interval for the median: (low, high, coverage), or NaNs with fewer than 6 values."""
    x, n = np.sort(values), len(values)
    k = int(binom.ppf((1 - level) / 2, n, 0.5))  # P(fewer than k of n below the median) <= 2.5 %
    while k >= 1 and 1 - 2 * binom.cdf(k - 1, n, 0.5) < level:
        k -= 1
    if k < 1:
        return np.nan, np.nan, np.nan
    return float(x[k - 1]), float(x[n - k]), float(1 - 2 * binom.cdf(k - 1, n, 0.5))


def band_table(cells: dict[str, pd.DataFrame], boot: int = BOOT, seed: int = SEED) -> pd.DataFrame:
    """One row per side and band: cells, median, bootstrap interval, order-statistic interval and a flag."""
    rng = np.random.default_rng(seed)
    tail = 100 * (1 - LEVEL) / 2
    rows = []
    for side, (measure, extent) in MEASURES.items():
        whole = cells[side][cells[side]["Whole"]]
        for band, kept in whole.groupby("Band"):
            values = kept[measure].to_numpy(float)
            draws = bootstrap_median(values, boot, rng)
            low, high, coverage = order_interval(values)
            n = len(values)
            distinct = len(np.unique(draws))
            flag = ("too few cells for a 95 % interval" if n < MIN_ORDER_CELLS else
                    "few distinct medians: coarse ends" if distinct <= FEW_DISTINCT else "")
            rows.append({"Side": side, "Measure": measure, "Band": int(band), "Cells": n,
                         "Extent from": int(kept[extent].min()), "Extent to": int(kept[extent].max()),
                         "Median": float(np.median(values)),
                         "Boot low": np.percentile(draws, tail), "Boot high": np.percentile(draws, 100 - tail),
                         "Distinct medians drawn": distinct,
                         "Order low": low, "Order high": high, "Order coverage": round(coverage, 3),
                         "Flag": flag})
    return pd.DataFrame(rows)


def difference(cells: dict[str, pd.DataFrame], boot: int = BOOT, seed: int = SEED) -> pd.DataFrame:
    """Top band median minus bottom band median per side, with a bootstrap interval (each band resampled alone)."""
    rng = np.random.default_rng(seed)
    tail = 100 * (1 - LEVEL) / 2
    rows = []
    for side, (measure, _) in MEASURES.items():
        whole = cells[side][cells[side]["Whole"]]
        top = whole[whole["Band"] == whole["Band"].max()][measure].to_numpy(float)
        bottom = whole[whole["Band"] == whole["Band"].min()][measure].to_numpy(float)
        draws = bootstrap_median(top, boot, rng) - bootstrap_median(bottom, boot, rng)
        rows.append({"Side": side, "Measure": measure, "Top cells": len(top), "Bottom cells": len(bottom),
                     "Difference": float(np.median(top) - np.median(bottom)),
                     "Boot low": np.percentile(draws, tail), "Boot high": np.percentile(draws, 100 - tail),
                     "Share of draws <= 0": float(np.mean(draws <= 0))})
    return pd.DataFrame(rows)
# [/bootstrap]


# [coverage]
def coverage(population: np.ndarray, sizes=SIZES, studies: int = STUDIES, boot: int = 2_000,
             seed: int = SEED) -> pd.DataFrame:
    """How often each interval holds the population median, for bands of each size drawn from ``population``."""
    rng = np.random.default_rng(seed)
    truth = float(np.median(population))
    tail = 100 * (1 - LEVEL) / 2
    rows = []
    for n in sizes:
        boot_hits = order_hits = order_made = 0
        widths = []
        for _ in range(studies):
            sample = rng.choice(population, n, replace=True)
            draws = bootstrap_median(sample, boot, rng)
            low, high = np.percentile(draws, [tail, 100 - tail])
            boot_hits += low <= truth <= high
            widths.append(high - low)
            o_low, o_high, _ = order_interval(sample)
            if not np.isnan(o_low):
                order_made += 1
                order_hits += o_low <= truth <= o_high
        rows.append({"Cells": n, "Bootstrap coverage": boot_hits / studies,
                     "Order coverage": order_hits / order_made if order_made else np.nan,
                     "Median bootstrap width": float(np.median(widths))})
    return pd.DataFrame(rows)
# [/coverage]


def draw(cells: pd.DataFrame, bands: pd.DataFrame, cover: pd.DataFrame | None, side: str, names: tuple[str, str],
         path: Path) -> None:
    """Top: each band's cells with the median and both intervals. Bottom: simulated coverage by band size."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator

    measure, extent = MEASURES[side]
    pre, post = names
    ylabel = (f"{pre} cells onto one {post} cell" if side == "post" else f"{post} cells reached by one {pre} cell")
    rows = 2 if cover is not None else 1
    fig, axes = plt.subplots(rows, 1, figsize=(8, 5.2 * rows), squeeze=False)
    ax = axes[0, 0]
    rng = np.random.default_rng(SEED)
    whole = cells[cells["Whole"]]
    for _, band in bands[bands["Side"] == side].iterrows():
        b = band["Band"]
        values = whole.loc[whole["Band"] == b, measure].to_numpy(float)
        ax.scatter(b - 0.25 + rng.uniform(-0.08, 0.08, len(values)), values + rng.uniform(-0.12, 0.12, len(values)),
                   s=30, facecolors="none", edgecolors="#555555", label="one cell" if b == 1 else None)
        ax.errorbar(b, band["Median"], yerr=[[band["Median"] - band["Boot low"]], [band["Boot high"] - band["Median"]]],
                    fmt="o", color="#D55E00", capsize=5, lw=2, label="median, bootstrap 95 %" if b == 1 else None)
        if not np.isnan(band["Order low"]):
            ax.errorbar(b + 0.2, band["Median"], yerr=[[band["Median"] - band["Order low"]],
                                                       [band["Order high"] - band["Median"]]],
                        fmt="s", color="#0072B2", capsize=5, lw=2, ls="none",
                        label="median, order-statistic 95 %" if b == 1 else None)
    labels = [f"band {int(r['Band'])}\n{int(r['Extent from'])}-{int(r['Extent to'])}\n({int(r['Cells'])} cells)"
              for _, r in bands[bands["Side"] == side].iterrows()]
    ax.set_xticks(bands.loc[bands["Side"] == side, "Band"].tolist())
    ax.set_xticklabels(labels, fontsize=11)
    ax.set_xlabel(f"band of {extent.lower()} drawn")
    ax.set_ylabel(ylabel)
    ax.set_ylim(bottom=-0.5)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.legend(frameon=False, fontsize=11, loc="upper left")
    if cover is not None:
        ax = axes[1, 0]
        ax.plot(cover["Cells"], cover["Bootstrap coverage"], "o-", color="#D55E00", lw=2, label="bootstrap")
        ax.plot(cover["Cells"], cover["Order coverage"], "s--", color="#0072B2", lw=2, label="order statistic")
        ax.axhline(LEVEL, color="black", ls=":", lw=1.2)
        ax.set_ylim(0.85, 1.01)
        ax.set_xlabel("cells in the band")
        ax.set_ylabel("share of intervals that hold\nthe true median")
        ax.legend(frameon=False, fontsize=11, loc="lower right")
    for ax in axes[:, 0]:
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--pre", default="RodBC", help="presynaptic class label (default RodBC)")
    parser.add_argument("--post", default="GAC Aii", help='postsynaptic class label (default "GAC Aii")')
    parser.add_argument("--bands", type=int, default=BANDS, help=f"bands of extent per side (default {BANDS})")
    parser.add_argument("--boot", type=int, default=BOOT, help=f"bootstrap draws (default {BOOT})")
    parser.add_argument("--coverage", action="store_true",
                        help="also simulate coverage at smaller band sizes (about half a minute per side)")
    parser.add_argument("--side", choices=("post", "pre"), default="post",
                        help="side drawn in the figure and simulated: post = convergence, pre = divergence")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the bands and intervals")
    args = parser.parse_args()
    try:
        cells = per_cell(args.pre, args.post, bands=args.bands)
    except ValueError as error:
        parser.error(str(error))
    bands = band_table(cells, args.boot)
    diff = difference(cells, args.boot)
    stem = "rc1_band_median_ci_" + "_".join(re.sub(r"[^A-Za-z0-9]+", "", n) for n in (args.pre, args.post))
    args.out.mkdir(parents=True, exist_ok=True)
    bands.to_csv(args.out / f"{stem}.csv", index=False)
    diff.to_csv(args.out / f"{stem}_difference.csv", index=False)
    with pd.option_context("display.width", 220, "display.max_columns", 20):
        print(bands.drop(columns=["Side"]).to_string(index=False))
        print(diff.to_string(index=False))
    cover = None
    if args.coverage:
        measure = MEASURES[args.side][0]
        side_cells = cells[args.side]
        cover = coverage(side_cells.loc[side_cells["Whole"], measure].to_numpy(float))
        cover.to_csv(args.out / f"{stem}_coverage.csv", index=False)
        print(cover.to_string(index=False))
    print(f"wrote {stem}.csv and {stem}_difference.csv" + (f" and {stem}_coverage.csv" if args.coverage else "")
          + f" in {args.out}")
    if args.figure:
        draw(cells[args.side], bands, cover, args.side, (args.pre, args.post), args.out / f"{stem}_{args.side}.png")
        print(f"wrote {stem}_{args.side}.png")


if __name__ == "__main__":
    main()
