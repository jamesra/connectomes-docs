"""Test every class pair of RC1's synapse matrix at once, with cells as samples and the false discovery rate controlled.

Reads Viking's public, read-only OData service for RC1; no account is needed. For each presynaptic cell with at
least ``--min-links`` linked output synapses onto labelled cells, it takes the share of those synapses that go to
each class. For every square of the matrix (presynaptic class A, postsynaptic class B) it asks whether cells of A
send a different share of their outputs to B than the other presynaptic cells do, and tests it by shuffling the
class labels of the presynaptic cells. Each cell keeps its own partners, so many synapses between one pair of cells
count as one cell's share, not as many independent events.

Hundreds of squares are tested at once, so some reach p < 0.05 by chance. The Benjamini-Hochberg procedure turns
the p-values into q-values; the squares with q < 0.05 are the discoveries, and on average at most 5 % of them are
false. The script also reruns the whole test on shuffled labels to show what chance alone gives.

Usage::

    python class_pair_tests.py --out . --figure

writes ``rc1_class_pair_tests.csv`` (one row per square tested) and with ``--figure``
``rc1_class_pair_tests.png``. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too for
``--figure``) and ``connectivity_matrix.py``, ``partner_classes.py`` and ``compare_cell_class.py`` in the same
folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from connectivity_matrix import NO_LABEL, OTHER, class_order, matrix_links

#: A presynaptic cell needs this many linked outputs onto labelled cells to give a share.
MIN_LINKS = 5
#: A presynaptic class needs this many such cells to get a row of tests.
MIN_ROW_CELLS = 5
#: Label shuffles per test; the smallest possible p-value is 1 / (PERMUTATIONS + 1).
PERMUTATIONS = 20_000
#: The false discovery rate to control, and the per-test threshold it is compared with.
ALPHA = 0.05
#: Reruns of the whole test on shuffled labels, to show what chance alone gives.
SHUFFLED_RUNS = 20
SEED = 1


# [shares]
def output_shares(links: pd.DataFrame, min_links: int = MIN_LINKS) -> tuple[pd.DataFrame, pd.Series]:
    """One row per presynaptic cell: the share of its linked output synapses that go to each labelled class.

    Synapses onto cells with no label, or a rare one, are left out of both the counts and the total, so a share is
    "of the partners whose class is known". Returns ``(shares, cell_class)``.
    """
    chemical = links[(links["Kind"] == "chemical") & ~links["PreClass"].isin([NO_LABEL, OTHER])
                     & ~links["PostClass"].isin([NO_LABEL, OTHER])]
    counts = chemical.groupby(["PreCell", "PostClass"]).size().unstack(fill_value=0)
    total = counts.sum(axis=1)
    counts = counts[total >= min_links]
    shares = counts.div(counts.sum(axis=1), axis=0)
    shares = shares.reindex(columns=class_order(set(shares.columns)))
    cell_class = chemical.drop_duplicates("PreCell").set_index("PreCell")["PreClass"].loc[shares.index]
    return shares, cell_class
# [/shares]


# [test]
def permutation_test(shares: pd.DataFrame, cell_class: pd.Series, rows: list[str],
                     permutations: int = PERMUTATIONS, seed: int = SEED) -> tuple[np.ndarray, np.ndarray]:
    """Difference in mean share (class A's cells minus all other cells) for every row and column, and its p-value.

    The p-value is two-sided: the share of label shuffles whose difference is at least as far from 0 as the real one,
    counting the real labelling as one of the shuffles.
    """
    values = shares.to_numpy()
    member = np.stack([(cell_class == name).to_numpy() for name in rows]).astype(float)  # classes x cells
    n_in = member.sum(axis=1, keepdims=True)
    n_out = len(values) - n_in
    total = values.sum(axis=0)

    def difference(m: np.ndarray) -> np.ndarray:
        inside = m @ values
        return inside / n_in - (total - inside) / n_out

    observed = difference(member)
    rng = np.random.default_rng(seed)
    as_far = np.zeros_like(observed)
    for _ in range(permutations):
        as_far += np.abs(difference(member[:, rng.permutation(len(values))])) >= np.abs(observed) - 1e-12
    return observed, (as_far + 1) / (permutations + 1)
# [/test]


# [bh]
def benjamini_hochberg(p: np.ndarray) -> np.ndarray:
    """q-values: sort the m p-values, multiply the i-th smallest by m / i, then keep each one no larger than any after it."""
    p = np.asarray(p, dtype=float)
    m = len(p)
    order = np.argsort(p)
    scaled = p[order] * m / np.arange(1, m + 1)
    q = np.minimum.accumulate(scaled[::-1])[::-1].clip(max=1)
    out = np.empty(m)
    out[order] = q
    return out
# [/bh]


def test_pairs(shares: pd.DataFrame, cell_class: pd.Series, permutations: int = PERMUTATIONS,
               seed: int = SEED) -> pd.DataFrame:
    """One row per square tested: the classes, the shares, p, q and which thresholds it passes."""
    cells = cell_class.value_counts()
    rows = [name for name in class_order(set(cells.index)) if cells[name] >= MIN_ROW_CELLS]
    columns = [name for name in shares.columns if shares[name].sum() > 0]
    shares = shares[columns]
    difference, p = permutation_test(shares, cell_class, rows, permutations, seed)
    table = pd.DataFrame({"PreClass": np.repeat(rows, len(columns)), "PostClass": np.tile(columns, len(rows)),
                          "PreCells": np.repeat([int(cells[name]) for name in rows], len(columns))})
    table["Share_pct"] = [100 * shares.loc[(cell_class == a).to_numpy(), b].mean()
                          for a, b in zip(table["PreClass"], table["PostClass"])]
    table["Difference_pct"] = 100 * difference.ravel()
    table["Others_pct"] = table["Share_pct"] - table["Difference_pct"]
    table["p"] = p.ravel()
    table["q"] = benjamini_hochberg(table["p"].to_numpy())
    table["p<0.05"] = table["p"] < ALPHA
    table["Bonferroni"] = table["p"] < ALPHA / len(table)
    table["Discovery"] = table["q"] < ALPHA
    for column in ("Share_pct", "Difference_pct", "Others_pct"):
        table[column] = table[column].round(1)
    return table[["PreClass", "PostClass", "PreCells", "Share_pct", "Others_pct", "Difference_pct", "p", "q",
                  "p<0.05", "Bonferroni", "Discovery"]]


def shuffled_runs(shares: pd.DataFrame, cell_class: pd.Series, runs: int = SHUFFLED_RUNS,
                  permutations: int = PERMUTATIONS) -> pd.DataFrame:
    """The whole test rerun with the cells' class labels shuffled once per run: no square has a real difference."""
    rng = np.random.default_rng(SEED + 1)
    rows = []
    for run in range(runs):
        fake = pd.Series(rng.permutation(cell_class.to_numpy()), index=cell_class.index)
        table = test_pairs(shares, fake, permutations, seed=SEED + 2 + run)
        rows.append({"Run": run + 1, "Tests": len(table), "p<0.05": int(table["p<0.05"].sum()),
                     "Bonferroni": int(table["Bonferroni"].sum()), "Discovery": int(table["Discovery"].sum())})
    return pd.DataFrame(rows)


def draw(table: pd.DataFrame, path: Path) -> None:
    """Top: difference in share per square, discoveries marked. Bottom: sorted p-values against the BH line."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import TwoSlopeNorm

    grid = table.pivot(index="PreClass", columns="PostClass", values="Difference_pct")
    grid = grid.reindex(index=class_order(set(grid.index)), columns=class_order(set(grid.columns)))
    fig, axes = plt.subplots(2, 1, figsize=(8, 10.5), gridspec_kw={"height_ratios": [3, 2]})
    ax = axes[0]
    limit = float(np.nanmax(np.abs(grid.to_numpy())))
    image = ax.imshow(grid.to_numpy(), cmap="PuOr_r", norm=TwoSlopeNorm(0, -limit, limit), aspect="auto")
    position = {name: i for i, name in enumerate(grid.index)}, {name: j for j, name in enumerate(grid.columns)}
    for marker, mask, label in (("o", table["Discovery"], "q < 0.05 (discovery)"),
                                ("x", table["p<0.05"] & ~table["Discovery"], "p < 0.05 only")):
        mine = table[mask]
        ax.scatter([position[1][b] for b in mine["PostClass"]], [position[0][a] for a in mine["PreClass"]],
                   marker=marker, s=30, color="black", edgecolors="white" if marker == "o" else None,
                   linewidths=0.8 if marker == "o" else 1.2, label=label)
    ax.set_xticks(range(len(grid.columns)), grid.columns, rotation=90, fontsize=8)
    ax.set_yticks(range(len(grid.index)), grid.index, fontsize=8)
    ax.set_xlabel("postsynaptic class")
    ax.set_ylabel("presynaptic class")
    ax.set_title("Share of outputs to the column class: this class's cells minus all other cells", fontsize=10,
                 pad=24)
    ax.legend(fontsize=8, frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
    fig.colorbar(image, ax=ax, label="difference (percentage points)", shrink=0.8)

    ax = axes[1]
    p = np.sort(table["p"].to_numpy())
    m = len(p)
    rank = np.arange(1, m + 1)
    ax.plot(rank, p, "o", ms=3, color="#1b4f72", label="p-values, smallest first")
    ax.plot(rank, ALPHA * rank / m, "-", color="#c45a00", label="Benjamini-Hochberg line, 0.05 × rank / tests")
    ax.axhline(ALPHA, color="0.4", lw=1, ls="--", label="0.05 for each test alone")
    ax.axhline(ALPHA / m, color="0.4", lw=1, ls=":", label="Bonferroni, 0.05 / tests")
    ax.set_yscale("log")
    ax.set_xlabel(f"rank of the p-value (of {m} tests)")
    ax.set_ylabel("p-value")
    ax.legend(fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(0.3, 0.55))
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--min-cells", type=int, default=15,
                        help="a label needs this many cells to be a class of its own (default 15)")
    parser.add_argument("--min-links", type=int, default=MIN_LINKS,
                        help=f"linked outputs a presynaptic cell needs to be counted (default {MIN_LINKS})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the result (needs matplotlib)")
    args = parser.parse_args()
    links, _ = matrix_links(args.min_cells)
    shares, cell_class = output_shares(links, args.min_links)
    table = test_pairs(shares, cell_class)
    print(f"{len(cell_class)} presynaptic cells with at least {args.min_links} linked outputs onto labelled cells; "
          f"{table['PreClass'].nunique()} classes with at least {MIN_ROW_CELLS} of them")
    print(f"{len(table)} squares tested; by chance alone about {ALPHA * len(table):.0f} would reach p < 0.05")
    print(f"  p < 0.05:            {int(table['p<0.05'].sum())}")
    print(f"  Bonferroni:          {int(table['Bonferroni'].sum())}")
    print(f"  q < 0.05 (BH):       {int(table['Discovery'].sum())}")
    shuffled = shuffled_runs(shares, cell_class)
    print(f"With the class labels shuffled ({len(shuffled)} runs, no real differences): "
          f"p < 0.05 in {shuffled['p<0.05'].mean():.1f} squares per run on average; "
          f"q < 0.05 in {int((shuffled['Discovery'] > 0).sum())} of {len(shuffled)} runs")
    with pd.option_context("display.width", 200, "display.max_rows", 200):
        print("\nDiscoveries, smallest q first:")
        print(table[table["Discovery"]].sort_values(["q", "p"]).drop(columns=["p<0.05", "Bonferroni", "Discovery"])
              .to_string(index=False))
    args.out.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.out / "rc1_class_pair_tests.csv", index=False)
    print(f"wrote {args.out / 'rc1_class_pair_tests.csv'}")
    if args.figure:
        draw(table, args.out / "rc1_class_pair_tests.png")
        print(f"wrote {args.out / 'rc1_class_pair_tests.png'}")


if __name__ == "__main__":
    main()
