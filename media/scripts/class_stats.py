"""Compare two cell classes on per-cell measures: a permutation test and effect sizes, with cells as the samples.

Reads two per-cell tables, one row per cell (for example ``rc1_<label>_morphometrics.csv`` from ``morphometrics.py``,
or ``rc1_<label>_density.csv`` from ``synapse_density.py`` with one scope kept). For each measure it reports the
number of cells, the median and interquartile range per class, the difference in medians with a bootstrap 95 %
interval, Cliff's delta (how often a cell of one class exceeds a cell of the other, from -1 to 1) with its bootstrap
interval, and a two-sided permutation p-value for the difference in medians. With several measures the p-values are
also given Holm-adjusted.

Every cell counts once, whatever its size: the test asks whether the cells of one class differ from the cells of the
other, not whether their synapses or branches do.

Usage::

    python class_stats.py rc1_CBb5_morphometrics.csv rc1_CBb6_morphometrics.csv --measure FieldDiameter_um \\
        --measure BranchPoints --min-cable 100 --figure

prints the table and writes ``rc1_<A>_vs_<B>_stats.csv`` (and with ``--figure`` ``rc1_<A>_vs_<B>_stats.png``, one dot
per cell for the first measure). Needs ``numpy`` and ``pandas`` (``matplotlib`` too for ``--figure``).
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from stats_common import CI_HIGH_PCT, CI_LOW_PCT, PERM_TOLERANCE, SEED

#: Random relabellings for the permutation test, and resamples for the bootstrap intervals.
PERMUTATIONS = 10_000
BOOTSTRAPS = 5_000


# [effect]
def cliffs_delta(a: np.ndarray, b: np.ndarray) -> float:
    """P(a cell of A > a cell of B) - P(a cell of A < a cell of B), over every pair of cells: -1 to 1."""
    diff = a[:, None] - b[None, :]
    return float((np.sign(diff)).mean())


def permutation_p(a: np.ndarray, b: np.ndarray, rng: np.random.Generator, n: int = PERMUTATIONS) -> float:
    """Two-sided p-value for the difference in medians: the share of random relabellings of the cells into two groups
    of the same sizes whose difference is at least as large as the one observed (the observed labelling counts too)."""
    observed = abs(np.median(a) - np.median(b))
    pooled = np.concatenate([a, b])
    hits = 0
    for _ in range(n):
        shuffled = rng.permutation(pooled)
        hits += abs(np.median(shuffled[:len(a)]) - np.median(shuffled[len(a):])) >= observed - PERM_TOLERANCE
    return (hits + 1) / (n + 1)


def bootstrap_interval(a: np.ndarray, b: np.ndarray, statistic, rng: np.random.Generator,
                       n: int = BOOTSTRAPS) -> tuple[float, float]:
    """95 % percentile interval of ``statistic(a, b)``, resampling the cells of each class with replacement."""
    values = [statistic(rng.choice(a, len(a)), rng.choice(b, len(b))) for _ in range(n)]
    low, high = np.percentile(values, [CI_LOW_PCT, CI_HIGH_PCT])
    return float(low), float(high)
# [/effect]


def holm(p: list[float]) -> list[float]:
    """Holm-adjusted p-values (step-down, family-wise error)."""
    order = np.argsort(p)
    adjusted, running = np.empty(len(p)), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(p) - rank) * p[i]))
        adjusted[i] = running
    return adjusted.tolist()


# [stratified]
def stratified_test(cells: pd.DataFrame, measure: str, extent: str, a_name: str, strata: int = 3,
                    rng: np.random.Generator | None = None, n: int = PERMUTATIONS) -> tuple[float, float]:
    """Difference in the mean of ``measure`` (class ``a_name`` minus the other class in ``cells["Class"]``) within
    bands of ``extent`` with equal numbers of cells, weighted by band size, and a two-sided p-value from permuting
    the class labels within each band (cells as samples). ``strata=1`` is the ordinary, unmatched permutation test.
    A band holding cells of one class only is skipped."""
    rng = np.random.default_rng(SEED) if rng is None else rng
    stratum = pd.qcut(cells[extent], strata, labels=False, duplicates="drop").to_numpy()
    is_a, v = (cells["Class"] == a_name).to_numpy(), cells[measure].to_numpy(float)
    groups = [np.flatnonzero(stratum == s) for s in np.unique(stratum)]

    def difference(labels: np.ndarray) -> float:
        both = [g for g in groups if labels[g].any() and (~labels[g]).any()]  # bands with both classes
        return sum(len(g) * (v[g][labels[g]].mean() - v[g][~labels[g]].mean()) for g in both) / sum(map(len, both))

    observed, hits = difference(is_a), 0
    for _ in range(n):
        labels = is_a.copy()
        for g in groups:
            labels[g] = rng.permutation(labels[g])
        hits += abs(difference(labels)) >= abs(observed) - PERM_TOLERANCE
    return float(observed), float((hits + 1) / (n + 1))
# [/stratified]


# [compare]
def compare(a: pd.DataFrame, b: pd.DataFrame, measures: list[str], names: tuple[str, str]) -> pd.DataFrame:
    """One row per measure: cells, medians and IQRs, difference in medians and Cliff's delta with 95 % intervals,
    and the permutation p-value. Cells with no value for a measure are left out of that measure only."""
    rng = np.random.default_rng(SEED)
    rows = []
    for measure in measures:
        x, y = a[measure].dropna().to_numpy(float), b[measure].dropna().to_numpy(float)
        if len(x) < 2 or len(y) < 2:
            raise ValueError(f"{measure}: {len(x)} and {len(y)} cells; need at least 2 per class")
        diff_low, diff_high = bootstrap_interval(x, y, lambda p, q: np.median(p) - np.median(q), rng)
        delta_low, delta_high = bootstrap_interval(x, y, cliffs_delta, rng)
        rows.append({
            "Measure": measure,
            f"{names[0]} cells": len(x), f"{names[1]} cells": len(y),
            f"{names[0]} median": np.median(x), f"{names[0]} IQR": f"{np.percentile(x, 25):.3g}-{np.percentile(x, 75):.3g}",
            f"{names[1]} median": np.median(y), f"{names[1]} IQR": f"{np.percentile(y, 25):.3g}-{np.percentile(y, 75):.3g}",
            "Median difference": np.median(x) - np.median(y),
            "Difference 95% CI": f"{diff_low:.3g} to {diff_high:.3g}",
            "Cliff's delta": round(cliffs_delta(x, y), 2),
            "Delta 95% CI": f"{delta_low:.2f} to {delta_high:.2f}",
            "p (permutation)": permutation_p(x, y, rng),
        })
    table = pd.DataFrame(rows).set_index("Measure")
    table["p (Holm)"] = holm(table["p (permutation)"].tolist())
    return table.round({f"{names[0]} median": 3, f"{names[1]} median": 3, "Median difference": 3,
                        "p (permutation)": 4, "p (Holm)": 4})
# [/compare]


def draw(a: pd.DataFrame, b: pd.DataFrame, measure: str, names: tuple[str, str], row: pd.Series, path: Path) -> None:
    """One dot per cell for one measure, each class in its own column, with the class medians as bars."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    rng = np.random.default_rng(SEED)
    fig, ax = plt.subplots(figsize=(6.5, 4.8))
    styles = [dict(marker="o", color="#0072B2"), dict(marker="s", color="#E69F00")]
    for k, (table, name, style) in enumerate(zip((a, b), names, styles)):
        values = table[measure].dropna().to_numpy(float)
        ax.scatter(k + rng.uniform(-0.15, 0.15, len(values)), values, s=36, marker=style["marker"],
                   facecolors="none", edgecolors=style["color"], linewidths=1.4)
        ax.hlines(np.median(values), k - 0.3, k + 0.3, color="black", linewidth=2.5)
    ax.set_xticks([0, 1], [f"{name}\n({len(t[measure].dropna())} cells)" for name, t in zip(names, (a, b))])
    ax.set_xlim(-0.6, 1.6)
    ax.set_ylim(bottom=0)
    ax.set_ylabel(measure.replace("_um2", " (µm²)").replace("_um", " (µm)"))
    delta, interval, p = row["Cliff's delta"], row["Delta 95% CI"], row["p (permutation)"]
    ax.set_title(f"Cliff's delta {delta:.2f} ({interval}), p = {p:.2g}", fontsize=13, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("table_a", type=Path, help="per-cell CSV of the first class (one row per cell)")
    parser.add_argument("table_b", type=Path, help="per-cell CSV of the second class")
    parser.add_argument("--measure", action="append", required=True, help="column to compare; repeat for more")
    parser.add_argument("--min-cable", type=float, default=0.0,
                        help="keep only cells with at least this Cable_um in both tables (default: keep all)")
    parser.add_argument("--figure", action="store_true", help="also draw one dot per cell for the first measure")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    a, b = pd.read_csv(args.table_a), pd.read_csv(args.table_b)
    names = (str(a["Label"].iloc[0]), str(b["Label"].iloc[0]))
    if args.min_cable:
        before = len(a), len(b)
        a, b = a[a["Cable_um"] >= args.min_cable], b[b["Cable_um"] >= args.min_cable]
        print(f"kept cells with at least {args.min_cable:g} um of cable: {names[0]} {len(a)} of {before[0]}, "
              f"{names[1]} {len(b)} of {before[1]}")
    table = compare(a, b, args.measure, names)
    from compare_cell_class import label_stem  # here, so importing compare() needs no compare_cell_class

    stem = f"rc1_{label_stem(names[0])}_vs_{label_stem(names[1])}_stats"
    args.out.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.out / f"{stem}.csv")
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(table.T.to_string())
    print(f"wrote {stem}.csv in {args.out}")
    if args.figure:
        draw(a, b, args.measure[0], names, table.iloc[0], args.out / f"{stem}.png")
        print(f"wrote {args.out / (stem + '.png')}")


if __name__ == "__main__":
    main()
