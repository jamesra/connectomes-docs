"""Compare the partner distributions of two RC1 cell classes, with each cell as one sample.

Reads Viking's public, read-only OData service for RC1; no account is needed. For every cell labelled ``--a`` or
``--b`` with at least ``--min-links`` linked contacts onto labelled cells, the script builds its partner profile as
``class_split_test.py`` does: the share of those contacts in each kind and partner class (``out > B``, ``in < B``,
``gj = B``), with partners labelled ``--a`` or ``--b`` merged into one partner class.

The statistic is the total variation distance between the two classes' mean profiles (each cell counts once): the
share of contacts that would have to move to another partner to make the two means the same. It splits exactly
into a part from outputs, one from inputs and one from gap junctions, and into one part per partner. Each part's
p-value is the share of random relabellings of the same cells, keeping the class sizes, that give a part at least
as large. Two checks come with it: the same test with contacts as samples (pooled, as a chi-squared test on the
matrix would treat them), which is too confident, and the spread of each class's cells around its own mean.

Usage::

    python partner_profile_test.py --a CBb5 --b CBb6 --out . --figure

writes ``rc1_<a>_vs_<b>_profile_test.csv`` (one row per part), ``rc1_<a>_vs_<b>_profile_partners.csv`` (one row per
partner) and with ``--figure`` ``rc1_<a>_vs_<b>_profiles.png``. Needs ``requests``, ``numpy`` and ``pandas``
(``matplotlib`` too for ``--figure``) and ``class_split_test.py``, ``partner_outliers.py``, ``class_pair_tests.py``,
``connectivity_matrix.py``, ``partner_classes.py`` and ``compare_cell_class.py`` in the same folder.
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from class_split_test import split_profiles
from compare_cell_class import label_stem
from connectivity_matrix import matrix_links
from partner_outliers import MIN_LINKS, partner_profiles

#: Random relabellings; the smallest possible p-value is 1 / (PERMUTATIONS + 1).
PERMUTATIONS = 10_000
SEED = 1
#: The parts of the distance, by the first word of a partner feature.
KINDS = {"outputs": "out", "inputs": "in", "gap junctions": "gj"}


# [parts]
def parts(values: np.ndarray, is_b: np.ndarray, kind: np.ndarray) -> np.ndarray:
    """Total variation distance between the two classes' mean profiles: the whole, then one part per kind."""
    half = 0.5 * np.abs(values[is_b].mean(axis=0) - values[~is_b].mean(axis=0))
    return np.array([half.sum()] + [half[kind == k].sum() for k in KINDS.values()])


def profile_test(shares: pd.DataFrame, is_b: np.ndarray, permutations: int = PERMUTATIONS,
                 seed: int = SEED) -> tuple[np.ndarray, np.ndarray]:
    """The observed parts and their values under random relabellings of the cells (one row per relabelling)."""
    values = shares.to_numpy()
    kind = np.array([name.split(" ")[0] for name in shares.columns])
    rng = np.random.default_rng(seed)
    null = np.array([parts(values, rng.permutation(is_b), kind) for _ in range(permutations)])
    return parts(values, is_b, kind), null
# [/parts]


# [pooled]
def pooled_test(counts: pd.DataFrame, is_b: np.ndarray, permutations: int = PERMUTATIONS,
                seed: int = SEED) -> tuple[np.ndarray, np.ndarray]:
    """The same parts from pooled contacts, the null from shuffling contacts between the classes.

    This treats every contact as independent, as a chi-squared test on the matrix does. Shown for comparison only.
    """
    values = counts.to_numpy()
    kind = np.array([name.split(" ")[0] for name in counts.columns])
    feature = np.repeat(np.tile(np.arange(values.shape[1]), len(values)), values.ravel())
    label = np.repeat(np.repeat(is_b, values.shape[1]), values.ravel())

    def pooled_parts(fake: np.ndarray) -> np.ndarray:
        a = np.bincount(feature[~fake], minlength=values.shape[1])
        b = np.bincount(feature[fake], minlength=values.shape[1])
        half = 0.5 * np.abs(b / b.sum() - a / a.sum())
        return np.array([half.sum()] + [half[kind == k].sum() for k in KINDS.values()])

    rng = np.random.default_rng(seed)
    null = np.array([pooled_parts(rng.permutation(label)) for _ in range(permutations)])
    return pooled_parts(label), null
# [/pooled]


# [spread]
def spread_test(shares: pd.DataFrame, is_b: np.ndarray, permutations: int = PERMUTATIONS,
                seed: int = SEED) -> tuple[float, float, float]:
    """Mean distance of each class's cells from their own class's mean profile, and a relabelling p-value for the
    difference between the two."""
    values = shares.to_numpy()

    def spreads(fake: np.ndarray) -> tuple[float, float]:
        a, b = values[~fake], values[fake]
        return (float(0.5 * np.abs(a - a.mean(axis=0)).sum(axis=1).mean()),
                float(0.5 * np.abs(b - b.mean(axis=0)).sum(axis=1).mean()))

    a, b = spreads(is_b)
    rng = np.random.default_rng(seed)
    null = np.array([np.subtract(*spreads(rng.permutation(is_b))) for _ in range(permutations)])
    p = float((np.sum(np.abs(null) >= abs(a - b) - 1e-12) + 1) / (permutations + 1))
    return a, b, p
# [/spread]


def p_values(observed: np.ndarray, null: np.ndarray) -> np.ndarray:
    """Share of the null rows at least as large as the observed value, column by column."""
    return (np.sum(null >= observed - 1e-12, axis=0) + 1) / (len(null) + 1)


def draw(partners: pd.DataFrame, table: pd.DataFrame, null: np.ndarray, a: str, b: str, n_a: int, n_b: int,
         path: Path, top: int = 10) -> None:
    """Top: the two classes' mean shares for the partners that differ most. Bottom: each part against relabellings."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 1, figsize=(7.5, 10), gridspec_kw={"height_ratios": [1.6, 1]})
    ax = axes[0]
    rows = partners.head(top).iloc[::-1]
    y = np.arange(len(rows))
    ax.barh(y + 0.2, rows["A_pct"], height=0.4, color="#1b4f72", label=f"{a} ({n_a} cells)")
    ax.barh(y - 0.2, rows["B_pct"], height=0.4, color="#e8a33d", hatch="//", edgecolor="#8a5a00", lw=0,
            label=f"{b} ({n_b} cells)")
    ax.set_yticks(y, rows.index)
    ax.set_xlabel("mean share of a cell's linked contacts onto labelled cells (%)")
    ax.set_title(f"The {top} partners that differ most", fontsize=11)
    ax.legend(fontsize=9, frameon=False, loc="lower right")

    ax = axes[1]
    names = list(table.index)[::-1]
    for i, name in enumerate(names):
        column = list(table.index).index(name)
        low, mid, high = np.percentile(null[:, column], [2.5, 50, 97.5])
        ax.plot([low, high], [i, i], color="0.6", lw=6, solid_capstyle="butt")
        ax.plot([mid], [i], marker="|", color="0.25", ms=14)
        ax.plot([table.loc[name, "Distance"]], [i], marker="D", color="#c45a00", ms=8)
        ax.text(table.loc[name, "Distance"] + 0.01, i + 0.22, f"p = {table.loc[name, 'p']:.4f}", fontsize=8)
    ax.set_yticks(range(len(names)), names)
    ax.set_ylim(-0.6, len(names) - 0.4)
    ax.set_xlim(0, max(0.05, float(table["Distance"].max()) * 1.25))
    ax.set_xlabel("distance between the two mean profiles (0 = the same, 1 = nothing in common)")
    ax.set_title("Orange: the two classes. Grey: 95 % of random relabellings, with their median", fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--a", required=True, help="first class, spelled as in the matrix (e.g. CBb5)")
    parser.add_argument("--b", required=True, help="second class (e.g. CBb6)")
    parser.add_argument("--min-cells", type=int, default=15,
                        help="a label needs this many cells to be a partner class of its own (default 15)")
    parser.add_argument("--min-links", type=int, default=MIN_LINKS,
                        help=f"linked contacts onto labelled cells a cell needs to be tested (default {MIN_LINKS})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the result (needs matplotlib)")
    args = parser.parse_args()
    a, b = args.a, args.b
    links, _ = matrix_links(args.min_cells)
    shares, is_b = split_profiles(links, a, b, args.min_links)
    n_a, n_b = int((~is_b).sum()), int(is_b.sum())
    if min(n_a, n_b) < 3:
        raise SystemExit(f"{n_a} {a} and {n_b} {b} cells have {args.min_links} linked contacts onto labelled cells; "
                         f"each class needs at least 3 (check the spelling, or lower --min-links)")
    totals, _ = partner_profiles(links, args.min_links)
    counts = shares.mul(totals.loc[shares.index].sum(axis=1), axis=0).round().astype(int)

    observed, null = profile_test(shares, is_b)
    pooled, pooled_null = pooled_test(counts, is_b)
    names = ["whole profile"] + list(KINDS)
    table = pd.DataFrame({"Distance": observed, "NullMedian": np.median(null, axis=0),
                          "Null95": np.percentile(null, 95, axis=0), "p": p_values(observed, null),
                          "PooledDistance": pooled, "Pooled_p": p_values(pooled, pooled_null)},
                         index=pd.Index(names, name="Part")).round(4)
    mean_a, mean_b = shares[~is_b].mean(), shares[is_b].mean()
    partners = pd.DataFrame({"A_pct": 100 * mean_a, "B_pct": 100 * mean_b,
                             "Part": 0.5 * (mean_b - mean_a).abs()}).rename_axis("Partner")
    partners["ShareOfDistance_pct"] = 100 * partners["Part"] / observed[0]
    partners = partners.sort_values("Part", ascending=False).round(
        {"A_pct": 1, "B_pct": 1, "Part": 3, "ShareOfDistance_pct": 1})
    spread_a, spread_b, spread_p = spread_test(shares, is_b)

    print(f"{n_a} {a} and {n_b} {b} cells with at least {args.min_links} linked contacts onto labelled cells "
          f"({int(counts.to_numpy().sum())} contacts)")
    with pd.option_context("display.width", 200):
        print(table.to_string())
        print(f"\nPartners that differ most (A = {a}, B = {b}):")
        print(partners.head(10).to_string())
    print(f"\nSpread of the cells around their own class's mean: {a} {spread_a:.3f}, {b} {spread_b:.3f} "
          f"(difference p = {spread_p:.4f})")
    args.out.mkdir(parents=True, exist_ok=True)
    stem = f"rc1_{label_stem(a)}_vs_{label_stem(b)}"
    table.to_csv(args.out / f"{stem}_profile_test.csv")
    partners.to_csv(args.out / f"{stem}_profile_partners.csv")
    print(f"wrote {args.out / f'{stem}_profile_test.csv'} and {args.out / f'{stem}_profile_partners.csv'}")
    if args.figure:
        draw(partners, table, null, a, b, n_a, n_b, args.out / f"{stem}_profiles.png")
        print(f"wrote {args.out / f'{stem}_profiles.png'}")


if __name__ == "__main__":
    main()
