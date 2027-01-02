"""Check whether RC1's partner data support splitting a cell class in two, such as CBb3 against CBb3n.

Reads Viking's public, read-only OData service for RC1; no account is needed. Two labels name a split: cells an
annotator called ``--a`` and cells called ``--b``. For every cell of either label with at least ``--min-links``
linked contacts onto labelled cells, the script builds its partner profile as ``partner_outliers.py`` does (``out >
B``, ``in < B``, ``gj = B``), with one change: partners labelled ``--a`` or ``--b`` are merged into one partner class,
so the split being tested never describes its own evidence.

The test asks whether a cell's partners say which side of the split it is on. Each cell in turn is held out: the
mean profile of each label is computed without it, and the cell is assigned to the label whose mean is nearer (total
variation distance). The score is the balanced accuracy, the mean of the two labels' shares of cells assigned to
their own label, so 0.5 is chance whatever the labels' sizes. Its p-value is the share of random relabellings of the
same cells, with the same label sizes, that score at least as high. The script also gives, for every partner, the
two labels' mean shares and a Benjamini-Hochberg q-value from the same relabellings.

A supported split is evidence that two groups of cells differ in their partners. It does not decide a
classification: the labels may have been drawn from partners in the first place, partners are themselves labels, and
a type needs evidence of other kinds (stratification, tiling, molecular signature).

Usage::

    python class_split_test.py --a CBb3 --b CBb3n --out . --figure

writes ``rc1_<a>_vs_<b>_cells.csv`` (one row per cell), ``rc1_<a>_vs_<b>_partners.csv`` (one row per partner) and
with ``--figure`` ``rc1_<a>_vs_<b>_split.png``. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too for
``--figure``) and ``partner_outliers.py``, ``class_pair_tests.py``, ``connectivity_matrix.py``,
``partner_classes.py`` and ``compare_cell_class.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from class_pair_tests import ALPHA, benjamini_hochberg
from compare_cell_class import label_stem
from connectivity_matrix import matrix_links
from partner_outliers import MIN_LINKS, partner_profiles
from stats_common import PERM_TOLERANCE, SEED

#: Random relabellings; the smallest possible p-value is 1 / (PERMUTATIONS + 1).
PERMUTATIONS = 10_000


# [profiles]
def split_profiles(links: pd.DataFrame, a: str, b: str, min_links: int = MIN_LINKS,
                   merge: bool = True) -> tuple[pd.DataFrame, np.ndarray]:
    """Partner shares of every cell labelled ``a`` or ``b``, and a boolean array: True for ``b``.

    With ``merge`` (the default) partner features naming ``a`` or ``b`` become one feature naming both, e.g.
    ``gj = CBb3`` and ``gj = CBb3n`` become ``gj = CBb3|CBb3n``.
    """
    counts, cell_class = partner_profiles(links, min_links)
    keep = cell_class.isin([a, b])
    counts = counts[keep.to_numpy()]
    if merge:
        def rename(feature: str) -> str:
            kind, arrow, partner = feature.split(" ", 2)
            return f"{kind} {arrow} {a}|{b}" if partner in (a, b) else feature
        counts = counts.T.groupby(rename).sum().T
    counts = counts.loc[:, counts.sum(axis=0) > 0]
    shares = counts.div(counts.sum(axis=1), axis=0)
    return shares, (cell_class[keep] == b).to_numpy()
# [/profiles]


def distance(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Total variation distance along the last axis: 0 the same, 1 nothing in common."""
    return 0.5 * np.abs(a - b).sum(axis=-1)


# [held-out]
def held_out(values: np.ndarray, is_b: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Each cell's distance from the mean of label a and of label b, its own label's mean computed without it."""
    n_b = is_b.sum()
    n_a = len(is_b) - n_b
    sum_b = values[is_b].sum(axis=0)
    sum_a = values.sum(axis=0) - sum_b
    own = np.where(is_b[:, None], (sum_b - values) / (n_b - 1), (sum_a - values) / (n_a - 1))
    to_a = np.where(is_b, distance(values, sum_a / n_a), distance(values, own))
    to_b = np.where(is_b, distance(values, own), distance(values, sum_b / n_b))
    return to_a, to_b


def balanced_accuracy(values: np.ndarray, is_b: np.ndarray) -> float:
    """Mean of the two labels' shares of cells whose held-out nearest mean is their own label's."""
    to_a, to_b = held_out(values, is_b)
    says_b = to_b < to_a
    return float(0.5 * ((~says_b[~is_b]).mean() + says_b[is_b].mean()))
# [/held-out]


# [test]
def split_test(shares: pd.DataFrame, is_b: np.ndarray, permutations: int = PERMUTATIONS,
               seed: int = SEED) -> tuple[float, np.ndarray, pd.DataFrame]:
    """Balanced accuracy, its relabelling null, and per partner the two means with p and q from the same relabellings."""
    values = shares.to_numpy()
    observed = balanced_accuracy(values, is_b)
    difference = values[is_b].mean(axis=0) - values[~is_b].mean(axis=0)
    rng = np.random.default_rng(seed)
    null = np.empty(permutations)
    as_far = np.zeros(values.shape[1])
    for i in range(permutations):
        fake = rng.permutation(is_b)
        null[i] = balanced_accuracy(values, fake)
        as_far += np.abs(values[fake].mean(axis=0) - values[~fake].mean(axis=0)) >= np.abs(difference) - PERM_TOLERANCE
    partners = pd.DataFrame({"A_pct": 100 * values[~is_b].mean(axis=0), "B_pct": 100 * values[is_b].mean(axis=0),
                             "Difference_pct": 100 * difference,
                             "p": (as_far + 1) / (permutations + 1)}, index=shares.columns)
    partners["q"] = benjamini_hochberg(partners["p"].to_numpy())
    partners["Discovery"] = partners["q"] < ALPHA
    partners = partners.round({"A_pct": 1, "B_pct": 1, "Difference_pct": 1})
    partners = partners.reindex(partners["Difference_pct"].abs().sort_values(ascending=False).index)
    return observed, null, partners.rename_axis("Partner")
# [/test]


def draw(cells: pd.DataFrame, observed: float, null: np.ndarray, p: float, a: str, b: str, path: Path) -> None:
    """Top: each cell's held-out distance from the two labels' means. Bottom: the score against relabellings."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 1, figsize=(7, 10), gridspec_kw={"height_ratios": [3, 1.4]})
    ax = axes[0]
    for label, marker, colour in ((a, "o", "#1b4f72"), (b, "^", "#c45a00")):
        mine = cells[cells["Label"] == label]
        ax.scatter(mine[f"To_{a}"], mine[f"To_{b}"], marker=marker, s=28, facecolors="none", edgecolors=colour,
                   linewidths=1, label=f"labelled {label} ({len(mine)} cells)")
    top = float(max(cells[f"To_{a}"].max(), cells[f"To_{b}"].max())) * 1.05
    ax.plot([0, top], [0, top], color="0.5", lw=1, ls="--")
    ax.text(top * 0.97, top * 0.06, f"nearer {b}", ha="right", fontsize=9, color="0.3")
    ax.text(top * 0.04, top * 0.94, f"nearer {a}", ha="left", va="top", fontsize=9, color="0.3")
    ax.set_xlim(0, top)
    ax.set_ylim(0, top)
    ax.set_aspect("equal")
    ax.set_xlabel(f"distance from the mean {a} partner profile")
    ax.set_ylabel(f"distance from the mean {b} partner profile")
    ax.set_title("Each cell held out of its own label's mean", fontsize=10)
    ax.legend(fontsize=8, frameon=False, loc="lower left", bbox_to_anchor=(0, 1.06), ncol=2)

    ax = axes[1]
    ax.hist(null, bins=np.linspace(0, 1, 41), color="0.65", label="random relabellings")
    ax.axvline(observed, color="#c45a00", lw=2, label=f"the labels: {observed:.2f} (p = {p:.4f})")
    ax.axvline(0.5, color="0.3", lw=1, ls=":")
    ax.set_xlim(0, 1)
    ax.set_xlabel("balanced accuracy of the held-out assignment (0.5 = chance)")
    ax.set_ylabel("relabellings")
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--a", default="CBb3", help="first label of the split (default CBb3)")
    parser.add_argument("--b", default="CBb3n", help="second label of the split (default CBb3n)")
    parser.add_argument("--min-cells", type=int, default=15,
                        help="a label needs this many cells to be a class of its own (default 15)")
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
                         f"each label needs at least 3 (check the spelling, or lower --min-links)")
    observed, null, partners = split_test(shares, is_b)
    p = float((np.sum(null >= observed - PERM_TOLERANCE) + 1) / (len(null) + 1))
    circular, _ = split_profiles(links, a, b, args.min_links, merge=False)
    print(f"{n_a} {a} and {n_b} {b} cells with at least {args.min_links} linked contacts onto labelled cells")
    print(f"Held-out balanced accuracy: {observed:.2f} (0.5 is chance); "
          f"relabellings reaching it: p = {p:.4f} ({len(null)} relabellings, median {np.median(null):.2f})")
    print(f"For comparison, with partners labelled {a} and {b} kept apart (circular): "
          f"{balanced_accuracy(circular.to_numpy(), is_b):.2f}")
    to_a, to_b = held_out(shares.to_numpy(), is_b)
    cells = pd.DataFrame({"Cell": shares.index.astype(int), "Label": np.where(is_b, b, a),
                          "Links": 0, f"To_{a}": to_a.round(3), f"To_{b}": to_b.round(3)})
    counts, _ = partner_profiles(links, args.min_links)
    cells["Links"] = counts.loc[shares.index].sum(axis=1).to_numpy().astype(int)
    cells["Nearer"] = np.where(to_b < to_a, b, a)
    cells["Agrees"] = cells["Nearer"] == cells["Label"]
    for label in (a, b):
        mine = cells[cells["Label"] == label]
        print(f"  {label}: {int(mine['Agrees'].sum())} of {len(mine)} cells nearer their own label's mean")
    with pd.option_context("display.width", 200, "display.max_rows", 100):
        print(f"\nPartners, largest difference first (A = {a}, B = {b}):")
        print(partners.head(12).to_string())
    args.out.mkdir(parents=True, exist_ok=True)
    stem = f"rc1_{label_stem(a)}_vs_{label_stem(b)}"
    cells.to_csv(args.out / f"{stem}_cells.csv", index=False)
    partners.to_csv(args.out / f"{stem}_partners.csv")
    print(f"wrote {args.out / f'{stem}_cells.csv'} and {args.out / f'{stem}_partners.csv'}")
    if args.figure:
        draw(cells, observed, null, p, a, b, args.out / f"{stem}_split.png")
        print(f"wrote {args.out / f'{stem}_split.png'}")


if __name__ == "__main__":
    main()
