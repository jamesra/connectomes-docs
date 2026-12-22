"""Put a confidence interval on one square of RC1's synapse matrix by resampling the presynaptic cells.

Reads Viking's public, read-only OData service for RC1; no account is needed. For one presynaptic class (``--pre``)
it takes each cell's share of its linked output synapses onto labelled cells that go to each postsynaptic class, as
``class_pair_tests.py`` does, and gives every square of that row two estimates with 95 % confidence intervals:

* the **mean share**: the average over the class's cells, each cell counting once;
* the **pooled share**: all of the class's synapses onto the column class divided by all its labelled outputs, the
  number a row-normalised matrix shows.

Both intervals come from the bootstrap: draw as many cells as the class has, with replacement, recompute, and repeat
``--boot`` times; the interval is the 2.5th to 97.5th percentile of the draws. A cell's synapses stay together in
every draw, so the interval reflects how much cells differ, not how many synapses were counted. For comparison the
script also gives the interval a binomial test would give if every synapse were an independent sample (Wilson's
interval on the pooled share), which is too narrow whenever cells differ.

Usage::

    python matrix_square_ci.py --pre RodBC --post "GAC Aii" --out . --figure

writes ``rc1_<pre>_row_ci.csv`` (one row per postsynaptic class) and with ``--figure`` ``rc1_<pre>_row_ci.png``.
Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too for ``--figure``) and ``class_pair_tests.py``,
``connectivity_matrix.py``, ``partner_classes.py`` and ``compare_cell_class.py`` in the same folder.
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from class_pair_tests import MIN_LINKS, output_shares
from compare_cell_class import label_stem
from connectivity_matrix import NO_LABEL, OTHER, matrix_links

#: Bootstrap draws; more draws make the interval's ends more repeatable, not narrower.
BOOT = 10_000
#: The interval's coverage.
LEVEL = 0.95
#: Standard-normal 97.5th percentile, the z of a two-sided 95 % Wilson interval (``scipy.stats.norm.ppf(0.975)`` =
#: 1.959964); it matches ``LEVEL``.
WILSON_Z = 1.959964
#: Fewer cells than this and the bootstrap interval is too narrow to trust; the script warns.
FEW_CELLS = 10
SEED = 1


# [counts]
def row_counts(links: pd.DataFrame, pre: str, min_links: int = MIN_LINKS) -> pd.DataFrame:
    """One row per cell of class ``pre`` that ``class_pair_tests.output_shares`` keeps: its links to each class."""
    shares, cell_class = output_shares(links, min_links)
    cells = cell_class.index[cell_class == pre]
    chemical = links[(links["Kind"] == "chemical") & links["PreCell"].isin(cells)
                     & ~links["PostClass"].isin([NO_LABEL, OTHER])]
    counts = chemical.groupby(["PreCell", "PostClass"]).size().unstack(fill_value=0)
    return counts.reindex(index=cells, columns=shares.columns, fill_value=0)
# [/counts]


# [bootstrap]
def bootstrap(counts: pd.DataFrame, boot: int = BOOT, seed: int = SEED) -> pd.DataFrame:
    """Mean and pooled share of each column with percentile bootstrap intervals, resampling cells (rows)."""
    values = counts.to_numpy(dtype=float)
    totals = values.sum(axis=1)
    shares = values / totals[:, None]
    rng = np.random.default_rng(seed)
    draw = rng.integers(0, len(values), size=(boot, len(values)))  # each row: one resample of the cells
    mean_draws = shares[draw].mean(axis=1)                         # boot x columns
    pooled_draws = values[draw].sum(axis=1) / totals[draw].sum(axis=1)[:, None]
    tail = 100 * (1 - LEVEL) / 2
    table = pd.DataFrame({
        "Mean_pct": 100 * shares.mean(axis=0),
        "MeanLow_pct": 100 * np.percentile(mean_draws, tail, axis=0),
        "MeanHigh_pct": 100 * np.percentile(mean_draws, 100 - tail, axis=0),
        "Pooled_pct": 100 * values.sum(axis=0) / totals.sum(),
        "PooledLow_pct": 100 * np.percentile(pooled_draws, tail, axis=0),
        "PooledHigh_pct": 100 * np.percentile(pooled_draws, 100 - tail, axis=0),
    }, index=counts.columns)
    return table
# [/bootstrap]


# [wilson]
def wilson(successes: np.ndarray, n: float, z: float = WILSON_Z) -> tuple[np.ndarray, np.ndarray]:
    """Wilson's 95 % interval for a proportion, treating each of the ``n`` synapses as an independent sample."""
    p = successes / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half
# [/wilson]


def row_table(counts: pd.DataFrame, boot: int = BOOT, seed: int = SEED) -> pd.DataFrame:
    """The whole row: cells, links, both estimates with bootstrap intervals, and the synapse-level interval."""
    table = bootstrap(counts, boot, seed)
    links = counts.sum(axis=0)
    low, high = wilson(links.to_numpy(dtype=float), float(counts.to_numpy().sum()))
    table.insert(0, "CellsWithAny", (counts > 0).sum(axis=0))
    table.insert(1, "Links", links)
    table["SynapseLow_pct"], table["SynapseHigh_pct"] = 100 * low, 100 * high
    table = table[links > 0].sort_values("Mean_pct", ascending=False)
    return table.round(1).rename_axis("PostClass")


def draw(counts: pd.DataFrame, table: pd.DataFrame, pre: str, post: str | None, path: Path) -> None:
    """Top: each cell's share to ``post`` with the mean and its interval. Bottom: every square of the row."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    post = post or str(table.index[0])
    shares = counts.div(counts.sum(axis=1), axis=0)
    fig, axes = plt.subplots(2, 1, figsize=(8, 8.5), gridspec_kw={"height_ratios": [1.3, 3]})
    ax = axes[0]
    rng = np.random.default_rng(SEED)
    size = 12 + 3 * np.sqrt(counts.sum(axis=1).to_numpy())
    ax.scatter(100 * shares[post], rng.uniform(-0.3, 0.3, len(shares)), s=size, facecolors="none",
               edgecolors="#1b4f72", linewidths=0.8, label="one cell (area: its linked outputs)")
    row = table.loc[post]
    ax.errorbar(row["Mean_pct"], -0.6, xerr=[[row["Mean_pct"] - row["MeanLow_pct"]],
                                              [row["MeanHigh_pct"] - row["Mean_pct"]]],
                fmt="o", color="#c45a00", capsize=4, label="mean share, bootstrap 95 % interval")
    ax.set_ylim(-0.9, 0.5)
    ax.set_yticks([])
    ax.set_xlim(-3, 103)
    ax.set_xlabel(f"share of the cell's labelled outputs onto {post} (%)")
    ax.set_title(f"{pre} → {post}: {len(shares)} cells", fontsize=10)
    ax.legend(fontsize=8, frameon=False, loc="lower left", bbox_to_anchor=(0, 1.08), ncol=2)

    ax = axes[1]
    names = list(table.index)[::-1]
    y = np.arange(len(names))
    t = table.loc[names]
    ax.errorbar(t["Mean_pct"], y + 0.2, xerr=[t["Mean_pct"] - t["MeanLow_pct"], t["MeanHigh_pct"] - t["Mean_pct"]],
                fmt="o", ms=4, color="#c45a00", capsize=3, label="mean share, bootstrap over cells")
    ax.errorbar(t["Pooled_pct"], y - 0.05, xerr=[t["Pooled_pct"] - t["PooledLow_pct"],
                                                  t["PooledHigh_pct"] - t["Pooled_pct"]],
                fmt="s", ms=4, color="#1b4f72", capsize=3, label="pooled share, bootstrap over cells")
    ax.errorbar(t["Pooled_pct"], y - 0.3, xerr=[t["Pooled_pct"] - t["SynapseLow_pct"],
                                                 t["SynapseHigh_pct"] - t["Pooled_pct"]],
                fmt="|", ms=8, color="0.45", capsize=3, label="pooled share, synapses as independent (too narrow)")
    ax.set_yticks(y, names, fontsize=8)
    ax.set_xlim(-3, 103)
    ax.set_xlabel(f"share of {pre}'s labelled outputs onto the class (%)")
    ax.set_ylabel("postsynaptic class")
    ax.grid(axis="x", color="0.9")
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--pre", default="RodBC", help="presynaptic class, the row (default RodBC)")
    parser.add_argument("--post", help="postsynaptic class, the square to print in detail (default: the largest)")
    parser.add_argument("--boot", type=int, default=BOOT, help=f"bootstrap draws (default {BOOT})")
    parser.add_argument("--min-cells", type=int, default=15,
                        help="a label needs this many cells to be a class of its own (default 15)")
    parser.add_argument("--min-links", type=int, default=MIN_LINKS,
                        help=f"linked outputs a presynaptic cell needs to be counted (default {MIN_LINKS})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the result (needs matplotlib)")
    args = parser.parse_args()
    links, _ = matrix_links(args.min_cells)
    counts = row_counts(links, args.pre, args.min_links)
    if counts.empty:
        raise SystemExit(f"no {args.pre} cell has {args.min_links} linked outputs onto labelled cells; check the "
                         f"label's spelling, or lower --min-links or --min-cells")
    table = row_table(counts, args.boot)
    post = args.post or str(table.index[0])
    if post not in table.index:
        raise SystemExit(f"{args.pre} has no linked synapse onto {post}; the row's classes are: "
                         + ", ".join(table.index))
    print(f"{args.pre}: {len(counts)} cells with at least {args.min_links} linked outputs onto labelled cells, "
          f"{int(counts.to_numpy().sum())} such outputs")
    if len(counts) < FEW_CELLS:
        print(f"warning: fewer than {FEW_CELLS} cells; a bootstrap interval from so few cells is too narrow")
    row = table.loc[post]
    print(f"\n{args.pre} -> {post}, 95 % intervals:")
    print(f"  mean share over cells:   {row['Mean_pct']:5.1f} %  ({row['MeanLow_pct']:.1f} to {row['MeanHigh_pct']:.1f}),"
          f" bootstrap over {len(counts)} cells")
    print(f"  pooled share:            {row['Pooled_pct']:5.1f} %  ({row['PooledLow_pct']:.1f} to "
          f"{row['PooledHigh_pct']:.1f}), bootstrap over cells")
    print(f"  synapses as independent: {row['Pooled_pct']:5.1f} %  ({row['SynapseLow_pct']:.1f} to "
          f"{row['SynapseHigh_pct']:.1f}), too narrow")
    with pd.option_context("display.width", 200, "display.max_rows", 100):
        print(f"\nThe whole {args.pre} row:")
        print(table.to_string())
    args.out.mkdir(parents=True, exist_ok=True)
    stem = f"rc1_{label_stem(args.pre)}_row_ci"
    table.to_csv(args.out / f"{stem}.csv")
    print(f"wrote {args.out / f'{stem}.csv'}")
    if args.figure:
        draw(counts, table, args.pre, post, args.out / f"{stem}.png")
        print(f"wrote {args.out / f'{stem}.png'}")


if __name__ == "__main__":
    main()
