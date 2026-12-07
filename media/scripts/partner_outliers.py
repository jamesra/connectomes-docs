"""Find RC1 cells whose partner classes differ from the rest of their class, as checks on tracing or classification.

Reads Viking's public, read-only OData service for RC1; no account is needed. For every labelled cell with at least
``--min-links`` linked contacts onto labelled cells, the script builds the cell's partner profile: the share of
those contacts in each kind and partner class (``out > B`` for its synapses onto class B, ``in < B`` for synapses
it receives from B, ``gj = B`` for gap junctions with B). It compares each cell with the mean profile of the other
cells of its class, as a distance from 0 (the same) to 1 (no partner class in common).

A cell with few links lies far from its class by chance, so each distance is tested against what the class itself
gives: many times, take another cell of the class, draw as many links as the tested cell has from that cell's
profile, and measure the same distance. The p-value is the share of draws at least as far. The Benjamini-Hochberg
procedure then controls the false discovery rate over every cell tested. An outlier is a question, not a finding:
a contact on the wrong cell, a partner with the wrong label, a cell of another class, or a real variant.

Usage::

    python partner_outliers.py --out . --figure
    python partner_outliers.py --cell 476 --out .

writes ``rc1_partner_outliers.csv`` (one row per cell tested) and with ``--figure`` ``rc1_partner_outliers.png``;
with ``--cell`` also ``rc1_cell<ID>_partner_profile.csv`` (the cell's shares against its class's). Needs
``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too for ``--figure``) and ``class_pair_tests.py``,
``connectivity_matrix.py``, ``partner_classes.py`` and ``compare_cell_class.py`` in the same folder.
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from class_pair_tests import ALPHA, MIN_ROW_CELLS, benjamini_hochberg
from connectivity_matrix import NO_LABEL, OTHER, class_order, matrix_links

#: A cell needs this many linked contacts onto labelled cells to get a profile.
MIN_LINKS = 10
#: Draws from the class per cell; the smallest possible p-value is 1 / (DRAWS + 1).
DRAWS = 20_000
SEED = 1


# [profiles]
def partner_profiles(links: pd.DataFrame, min_links: int = MIN_LINKS) -> tuple[pd.DataFrame, pd.Series]:
    """One row per labelled cell: the share of its linked contacts in each kind and partner class.

    Columns are ``out > B`` (its synapses onto class B), ``in < B`` (synapses from B onto it) and ``gj = B`` (gap
    junctions with B). Contacts with a cell that has no label, or a rare one, are left out of the counts and the
    total. Returns ``(counts, cell_class)``; divide by the row sums for shares.
    """
    known = links[~links["PreClass"].isin([NO_LABEL, OTHER]) & ~links["PostClass"].isin([NO_LABEL, OTHER])]
    chemical, gaps = known[known["Kind"] == "chemical"], known[known["Kind"] == "gap junction"]
    rows = pd.concat([
        pd.DataFrame({"Cell": chemical["PreCell"], "Class": chemical["PreClass"], "Feature": "out > " + chemical["PostClass"]}),
        pd.DataFrame({"Cell": chemical["PostCell"], "Class": chemical["PostClass"], "Feature": "in < " + chemical["PreClass"]}),
        pd.DataFrame({"Cell": gaps["PreCell"], "Class": gaps["PreClass"], "Feature": "gj = " + gaps["PostClass"]}),
        pd.DataFrame({"Cell": gaps["PostCell"], "Class": gaps["PostClass"], "Feature": "gj = " + gaps["PreClass"]})])
    counts = rows.groupby(["Cell", "Feature"]).size().unstack(fill_value=0)
    total = counts.sum(axis=1)
    counts = counts[total >= min_links]
    cell_class = rows.drop_duplicates("Cell").set_index("Cell")["Class"].loc[counts.index]
    return counts, cell_class
# [/profiles]


def distance(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Total variation distance between profiles along the last axis: 0 the same, 1 nothing in common."""
    return 0.5 * np.abs(a - b).sum(axis=-1)


# [test]
def outlier_test(counts: pd.DataFrame, cell_class: pd.Series, draws: int = DRAWS, seed: int = SEED) -> pd.DataFrame:
    """Each cell's distance from the mean of the other cells of its class, and how often the class gives one as far.

    The reference is the class's own cells: for every other cell j of the class, draw as many of j's linked
    contacts as the tested cell has (without replacement, so a draw is as noisy as the tested cell), and measure
    their distance from the mean of the class without the tested cell and without j. A cell j with fewer links than
    the tested cell counts with all of its links; it is noisier, which makes the test stricter.
    """
    rng = np.random.default_rng(seed)
    values = counts.to_numpy()
    n_links = values.sum(axis=1)
    shares = values / n_links[:, None]
    rows = []
    for name in sorted(set(cell_class), key=str.lower):
        where = np.flatnonzero((cell_class == name).to_numpy())
        k = len(where)
        if k < MIN_ROW_CELLS:
            continue
        group, total = shares[where], shares[where].sum(axis=0)
        per_cell = -(-draws // (k - 1))
        for i, index in enumerate(where):
            rest = (total - group[i]) / (k - 1)
            observed = distance(group[i], rest)
            n = int(n_links[index])
            null = []
            for j in np.delete(np.arange(k), i):
                reference = (total - group[i] - group[j]) / (k - 2)
                if n_links[where[j]] > n:
                    sample = rng.multivariate_hypergeometric(values[where[j]], n, size=per_cell) / n
                else:
                    sample = np.repeat(group[j][None, :], per_cell, axis=0)
                null.append(distance(sample, reference))
            null = np.concatenate(null)
            p = (np.sum(null >= observed - 1e-12) + 1) / (len(null) + 1)
            gap = group[i] - rest
            top = int(np.argmax(np.abs(gap)))
            rows.append({"Cell": int(counts.index[index]), "Class": name, "ClassCells": k, "Links": n,
                         "Distance": round(float(observed), 3), "p": p,
                         "LargestDifference": counts.columns[top], "Cell_pct": round(100 * group[i, top], 1),
                         "Class_pct": round(100 * rest[top], 1)})
    table = pd.DataFrame(rows)
    table["q"] = benjamini_hochberg(table["p"].to_numpy())
    table["Outlier"] = table["q"] < ALPHA
    return table
# [/test]


# [nearest]
def nearest_class(table: pd.DataFrame, shares: pd.DataFrame, cell_class: pd.Series) -> pd.DataFrame:
    """For each cell, the class whose mean profile is nearest, counting its own class without the cell."""
    tested = cell_class[cell_class.isin(set(table["Class"]))]
    means = shares.loc[tested.index].groupby(tested).mean()
    nearest, nearest_distance = [], []
    for cell, own in zip(table["Cell"], table["Class"]):
        profile = shares.loc[cell].to_numpy()
        mates = tested[tested == own].index.drop(cell)
        candidates = means.copy()
        candidates.loc[own] = shares.loc[mates].mean()
        d = pd.Series(distance(profile, candidates.to_numpy()), index=candidates.index)
        nearest.append(d.idxmin())
        nearest_distance.append(round(float(d.min()), 3))
    return table.assign(NearestClass=nearest, NearestDistance=nearest_distance)
# [/nearest]


# [profile]
def cell_profile(cell: int, shares: pd.DataFrame, cell_class: pd.Series) -> pd.DataFrame:
    """One cell's share in each kind and partner class against the other cells of its class.

    ``Class_pct`` is the class's mean without the cell; ``Class_p10`` and ``Class_p90`` the 10th and 90th
    percentiles of its cells; ``Rank_pct`` the share of the class's cells with a smaller share than this cell.
    """
    own = cell_class.loc[cell]
    mates = shares.loc[cell_class[cell_class == own].index.drop(cell)]
    mine = shares.loc[cell]
    table = pd.DataFrame({"Cell_pct": 100 * mine, "Class_pct": 100 * mates.mean(),
                          "Class_p10": 100 * mates.quantile(0.1), "Class_p90": 100 * mates.quantile(0.9),
                          "Rank_pct": 100 * (mates < mine).mean()})
    table = table[(table["Cell_pct"] > 0) | (table["Class_pct"] > 0)]
    table["Difference_pct"] = table["Cell_pct"] - table["Class_pct"]
    table = table.round(1)
    return table.reindex(table["Difference_pct"].abs().sort_values(ascending=False).index).rename_axis("Partner")
# [/profile]


def draw(table: pd.DataFrame, path: Path) -> None:
    """One row per class: each cell's distance from its class; outliers filled."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    order = class_order(set(table["Class"]))[::-1]
    fig, ax = plt.subplots(figsize=(8, 0.38 * len(order) + 1.8))
    rng = np.random.default_rng(SEED)
    for row, name in enumerate(order):
        mine = table[table["Class"] == name]
        y = row + rng.uniform(-0.25, 0.25, len(mine))
        outlier = mine["Outlier"].to_numpy()
        ax.scatter(mine["Distance"][~outlier], y[~outlier], s=14, facecolors="none", edgecolors="#1b4f72",
                   linewidths=0.8, label="cell" if row == 0 else None)
        ax.scatter(mine["Distance"][outlier], y[outlier], s=30, color="#c45a00", marker="D",
                   label="outlier, q < 0.05" if row == 0 else None)
    ax.set_yticks(range(len(order)), [f"{name} ({(table['Class'] == name).sum()})" for name in order], fontsize=8)
    ax.set_xlim(0, 1)
    ax.set_xlabel("distance of the cell's partner profile from the rest of its class (0 same, 1 nothing shared)")
    ax.set_ylabel("class (cells tested)")
    ax.grid(axis="x", color="0.9")
    ax.legend(fontsize=8, frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--min-cells", type=int, default=15,
                        help="a label needs this many cells to be a class of its own (default 15)")
    parser.add_argument("--min-links", type=int, default=MIN_LINKS,
                        help=f"linked contacts onto labelled cells a cell needs to be tested (default {MIN_LINKS})")
    parser.add_argument("--cell", type=int, help="also list this cell's partner shares against its class's")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the result (needs matplotlib)")
    args = parser.parse_args()
    links, _ = matrix_links(args.min_cells)
    counts, cell_class = partner_profiles(links, args.min_links)
    shares = counts.div(counts.sum(axis=1), axis=0)
    table = nearest_class(outlier_test(counts, cell_class), shares, cell_class)
    table = table.sort_values(["q", "Distance"], ascending=[True, False]).reset_index(drop=True)
    print(f"{len(table)} cells tested in {table['Class'].nunique()} classes (cells with at least "
          f"{args.min_links} linked contacts onto labelled cells, classes with at least {MIN_ROW_CELLS} such cells)")
    print(f"  p < 0.05:        {int((table['p'] < ALPHA).sum())}  (about {ALPHA * len(table):.0f} by chance alone)")
    print(f"  q < 0.05 (BH):   {int(table['Outlier'].sum())}")
    print(f"  nearer another class than its own: {int((table['NearestClass'] != table['Class']).sum())}")
    with pd.option_context("display.width", 220, "display.max_rows", 200):
        print("\nOutliers, smallest q first:")
        print(table[table["Outlier"]].drop(columns=["Outlier"]).to_string(index=False))
    args.out.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.out / "rc1_partner_outliers.csv", index=False)
    print(f"wrote {args.out / 'rc1_partner_outliers.csv'}")
    if args.cell is not None:
        if args.cell not in shares.index:
            raise SystemExit(f"cell {args.cell} has fewer than {args.min_links} linked contacts onto labelled cells, "
                             f"or no label of a class with at least {args.min_cells} cells")
        profile = cell_profile(args.cell, shares, cell_class)
        print(f"\nCell {args.cell} ({cell_class.loc[args.cell]}, {int(counts.loc[args.cell].sum())} links) against the "
              f"other cells of its class:")
        print(profile.head(12).to_string())
        profile.to_csv(args.out / f"rc1_cell{args.cell}_partner_profile.csv")
        print(f"wrote {args.out / f'rc1_cell{args.cell}_partner_profile.csv'}")
    if args.figure:
        draw(table, args.out / "rc1_partner_outliers.png")
        print(f"wrote {args.out / 'rc1_partner_outliers.png'}")


if __name__ == "__main__":
    main()
