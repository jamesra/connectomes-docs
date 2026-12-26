"""Test every class pair of RC1's gap-junction coupling matrix, in both directions, with cells as samples.

Reads Viking's public, read-only OData service for RC1; no account is needed. A gap junction counts only when it is
linked to the gap junction on the partner cell. A gap junction has no direction, so each link is counted once from
each of its two cells. For each cell with at least ``--min-links`` linked gap junctions onto labelled cells, the
script takes the share of them that go to each class. For every square (class A, partner class B) it asks whether
cells of A put a different share of their coupling on B than all other coupled cells do, and tests it by shuffling
the class labels of the cells, as ``class_pair_tests.py`` does for synapses. The matrix is symmetric in links, but
the test is not: square (A, B) uses A's cells as samples and square (B, A) uses B's, so a pair is read from both
sides. The Benjamini-Hochberg procedure controls the false discovery rate over every square tested.

Usage::

    python gap_junction_pair_tests.py --out . --figure

writes ``rc1_gj_pair_tests.csv`` (one row per square tested), ``rc1_gj_pair_tests_both.csv`` (one row per class
pair with both directions side by side) and with ``--figure`` ``rc1_gj_pair_tests.png``. Needs ``requests``,
``numpy`` and ``pandas`` (``matplotlib`` too for ``--figure``) and ``class_pair_tests.py``,
``connectivity_matrix.py``, ``partner_classes.py`` and ``compare_cell_class.py`` in the same folder.
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from class_pair_tests import ALPHA, MIN_LINKS, MIN_ROW_CELLS, shuffled_runs, test_pairs
from connectivity_matrix import NO_LABEL, OTHER, class_order, matrix_links


# [shares]
def coupling_shares(links: pd.DataFrame, min_links: int = MIN_LINKS) -> tuple[pd.DataFrame, pd.Series]:
    """One row per cell: the share of its linked gap junctions that go to each labelled class.

    Each gap-junction link is counted from both of its cells, so a cell's coupling to class B and B's coupling to
    the cell's class come from the same links. Partners with no label, or a rare one, are left out of the counts
    and the total. Returns ``(shares, cell_class)``.
    """
    gaps = links[(links["Kind"] == "gap junction") & ~links["PreClass"].isin([NO_LABEL, OTHER])
                 & ~links["PostClass"].isin([NO_LABEL, OTHER])]
    both_ways = pd.concat([
        gaps[["PreCell", "PreClass", "PostClass"]].set_axis(["Cell", "Class", "PartnerClass"], axis=1),
        gaps[["PostCell", "PostClass", "PreClass"]].set_axis(["Cell", "Class", "PartnerClass"], axis=1)])
    counts = both_ways.groupby(["Cell", "PartnerClass"]).size().unstack(fill_value=0)
    counts = counts[counts.sum(axis=1) >= min_links]
    shares = counts.div(counts.sum(axis=1), axis=0)
    shares = shares.reindex(columns=class_order(set(shares.columns)))
    cell_class = both_ways.drop_duplicates("Cell").set_index("Cell")["Class"].loc[shares.index]
    return shares, cell_class
# [/shares]


# [both]
def both_directions(table: pd.DataFrame) -> pd.DataFrame:
    """One row per unordered class pair: the square read from each side, and whether each side is a discovery.

    A pair of a class with itself has one square. A side whose class has too few coupled cells for a row is
    ``NaN``. ``Both`` is true when both sides are discoveries (the one square, for a class with itself).
    """
    squares = table.set_index(["Class", "PartnerClass"])
    pairs = sorted({tuple(sorted((a, b), key=str.lower)) for a, b in squares.index})
    rows = []
    for a, b in pairs:
        row = {"ClassA": a, "ClassB": b}
        for side, key in (("A", (a, b)), ("B", (b, a))):
            if a == b and side == "B":
                break
            found = key in squares.index
            row[f"{side}Cells"] = squares.loc[key, "Cells"] if found else np.nan
            row[f"{side}Share_pct"] = squares.loc[key, "Share_pct"] if found else np.nan
            row[f"{side}Difference_pct"] = squares.loc[key, "Difference_pct"] if found else np.nan
            row[f"{side}q"] = squares.loc[key, "q"] if found else np.nan
        rows.append(row)
    out = pd.DataFrame(rows)
    discovery = out[["Aq", "Bq"]].lt(ALPHA).where(out[["Aq", "Bq"]].notna())
    out["Tested"] = out[["Aq", "Bq"]].notna().sum(axis=1)
    out["Discoveries"] = discovery.sum(axis=1).astype(int)
    out["Both"] = out["Discoveries"] == np.where(out["ClassA"] == out["ClassB"], 1, 2)
    return out[out["Tested"] > 0].reset_index(drop=True)
# [/both]


def draw(table: pd.DataFrame, path: Path) -> None:
    """Difference in coupling share per square, discoveries marked; rows are the tested classes."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import TwoSlopeNorm

    grid = table.pivot(index="Class", columns="PartnerClass", values="Difference_pct")
    grid = grid.reindex(index=class_order(set(grid.index)), columns=class_order(set(grid.columns)))
    fig, ax = plt.subplots(figsize=(8, 0.42 * len(grid.index) + 3.4))
    limit = float(np.nanmax(np.abs(grid.to_numpy())))
    image = ax.imshow(grid.to_numpy(), cmap="PuOr_r", norm=TwoSlopeNorm(0, -limit, limit), aspect="auto")
    position = {name: i for i, name in enumerate(grid.index)}, {name: j for j, name in enumerate(grid.columns)}
    for marker, mask, label in (("o", table["Discovery"], "q < 0.05 (discovery)"),
                                ("x", table["p<0.05"] & ~table["Discovery"], "p < 0.05 only")):
        mine = table[mask]
        ax.scatter([position[1][b] for b in mine["PartnerClass"]], [position[0][a] for a in mine["Class"]],
                   marker=marker, s=30, color="black", edgecolors="white" if marker == "o" else None,
                   linewidths=0.8 if marker == "o" else 1.2, label=label)
    ax.set_xticks(range(len(grid.columns)), grid.columns, rotation=90, fontsize=8)
    ax.set_yticks(range(len(grid.index)), grid.index, fontsize=8)
    ax.set_xlabel("partner class")
    ax.set_ylabel("class (its cells are the samples)")
    ax.set_title("Share of gap junctions with the column class: this class's cells minus all other cells",
                 fontsize=10, pad=24)
    ax.legend(fontsize=8, frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
    fig.colorbar(image, ax=ax, label="difference (percentage points)", shrink=0.8)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--min-cells", type=int, default=15,
                        help="a label needs this many cells to be a class of its own (default 15)")
    parser.add_argument("--min-links", type=int, default=MIN_LINKS,
                        help=f"linked gap junctions a cell needs to be counted (default {MIN_LINKS})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the result (needs matplotlib)")
    args = parser.parse_args()
    links, _ = matrix_links(args.min_cells)
    shares, cell_class = coupling_shares(links, args.min_links)
    table = test_pairs(shares, cell_class).rename(
        columns={"PreClass": "Class", "PostClass": "PartnerClass", "PreCells": "Cells"})
    print(f"{len(cell_class)} cells with at least {args.min_links} linked gap junctions onto labelled cells; "
          f"{table['Class'].nunique()} classes with at least {MIN_ROW_CELLS} of them")
    print(f"{len(table)} squares tested; by chance alone about {ALPHA * len(table):.0f} would reach p < 0.05")
    print(f"  p < 0.05:            {int(table['p<0.05'].sum())}")
    print(f"  Bonferroni:          {int(table['Bonferroni'].sum())}")
    print(f"  q < 0.05 (BH):       {int(table['Discovery'].sum())}")
    shuffled = shuffled_runs(shares, cell_class)
    print(f"With the class labels shuffled ({len(shuffled)} runs, no real differences): "
          f"p < 0.05 in {shuffled['p<0.05'].mean():.1f} squares per run on average; "
          f"q < 0.05 in {int((shuffled['Discovery'] > 0).sum())} of {len(shuffled)} runs")
    both = both_directions(table)
    with pd.option_context("display.width", 200, "display.max_rows", 200):
        print("\nDiscoveries, smallest q first:")
        print(table[table["Discovery"]].sort_values(["q", "p"]).drop(columns=["p<0.05", "Bonferroni", "Discovery"])
              .to_string(index=False))
        print("\nClass pairs with a discovery, read from both sides:")
        print(both[both["Discoveries"] > 0].to_string(index=False))
    args.out.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.out / "rc1_gj_pair_tests.csv", index=False)
    both.to_csv(args.out / "rc1_gj_pair_tests_both.csv", index=False)
    print(f"wrote {args.out / 'rc1_gj_pair_tests.csv'} and {args.out / 'rc1_gj_pair_tests_both.csv'}")
    if args.figure:
        draw(table, args.out / "rc1_gj_pair_tests.png")
        print(f"wrote {args.out / 'rc1_gj_pair_tests.png'}")


if __name__ == "__main__":
    main()
