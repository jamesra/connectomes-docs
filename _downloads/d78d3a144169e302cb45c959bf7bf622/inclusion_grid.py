"""Report a rod pathway result under every combination of three inclusion rules: fragment, ribbon and linking cuts.

Reads Viking's public, read-only OData service for RC1; no account is needed. The measure is **divergence**: for each
cell of the presynaptic class (``--pre``, default ``RodBC``), how many cells of the postsynaptic class (``--post``,
default ``GAC Aii``) it makes a linked synapse onto (``convergence.pathway``; only linked synapses count). Three
inclusion rules decide which presynaptic cells count, and each has a cut:

* **fragment cut**: the cell spans at least this many sections and has nothing marked off the edge
  (``convergence.MIN_SECTIONS``, 100 by default);
* **ribbon cut**: at least this many output synapses of the pathway's type drawn on the cell, i.e. its terminal is
  drawn (``terminal_completeness.MIN_RIBBONS``, 20 by default);
* **linking cut**: at least this share (%) of those output synapses linked to a partner (``convergence.MIN_LINKED``,
  70 by default).

The script reads the pathway once and then, for every combination of the cuts in ``FRAGMENT_CUTS``, ``RIBBON_CUTS``
and ``LINKING_CUTS`` (fixed here, before looking at any result), keeps the cells that pass all three and gives the
median, quartiles and number of cells kept. It also gives, for each rule alone, how far the median moves when only
that rule's cut changes and the other two stay at their defaults.

Usage::

    python inclusion_grid.py --pre RodBC --post "GAC Aii" --out . --figure

writes ``rc1_inclusion_grid_<pre>_<post>.csv`` (one row per combination), ``..._one_at_a_time.csv`` (one row per rule
and cut) and, with ``--figure``, ``..._grid.png``. Takes under a minute. Needs ``requests``, ``numpy`` and ``pandas``
(``matplotlib`` too for ``--figure``) and ``convergence.py``, ``terminal_completeness.py``, ``compare_cell_class.py``,
``partner_classes.py``, ``connectivity_matrix.py`` and ``motifs.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import itertools
import re
from pathlib import Path

import pandas as pd

from convergence import MIN_LINKED, MIN_SECTIONS, pathway
from terminal_completeness import MIN_RIBBONS

#: The cuts tried for each rule, defaults included. Fixed before the result is read, so it cannot steer them.
FRAGMENT_CUTS = (0, 50, 100, 200)
RIBBON_CUTS = (0, 10, 20, 30)
LINKING_CUTS = (0, 50, 70, 90)
#: A combination keeping fewer cells than this is flagged: its median rests on a handful of cells.
MIN_CELLS = 10
#: Position on the colour scale (0 = lowest median, 1 = highest) above which a cell's fill is light enough for black
#: text instead of white. Provisional: set by eye on the figures, not measured against a contrast ratio.
DARK_TEXT_ABOVE_SHADE = 0.55
RULES = {"Fragment cut": ("Sections", MIN_SECTIONS), "Ribbon cut": ("Outputs", MIN_RIBBONS),
         "Linking cut": ("Linked %", MIN_LINKED)}


# [grid]
def kept(pre: pd.DataFrame, fragment: int, ribbons: int, linked: float) -> pd.Series:
    """Divergence of the presynaptic cells that pass all three cuts."""
    keep = ((pre["Sections"] >= fragment) & (pre["OffEdge"] == 0) & (pre["Outputs"] >= ribbons)
            & (pre["Linked %"].fillna(0) >= linked))
    return pre.loc[keep, "Divergence"]


def summary(values: pd.Series) -> dict:
    return {"Cells": len(values), "Median": values.median(),
            "Q1": values.quantile(0.25), "Q3": values.quantile(0.75),
            "Flag": f"under {MIN_CELLS} cells" if len(values) < MIN_CELLS else ""}


def grid(pre: pd.DataFrame, fragments=FRAGMENT_CUTS, ribbons=RIBBON_CUTS, linking=LINKING_CUTS) -> pd.DataFrame:
    """One row per combination of the three cuts: cells kept and their median divergence with quartiles."""
    rows = []
    for f, r, k in itertools.product(fragments, ribbons, linking):
        rows.append({"Fragment cut": f, "Ribbon cut": r, "Linking cut": k, **summary(kept(pre, f, r, k))})
    table = pd.DataFrame(rows)
    table["Default"] = ((table["Fragment cut"] == MIN_SECTIONS) & (table["Ribbon cut"] == MIN_RIBBONS)
                        & (table["Linking cut"] == MIN_LINKED))
    return table


def one_at_a_time(table: pd.DataFrame) -> pd.DataFrame:
    """For each rule, the rows where only that rule's cut moves and the other two stay at their defaults."""
    parts = []
    for rule in RULES:
        others = [r for r in RULES if r != rule]
        at_default = (table[others[0]] == RULES[others[0]][1]) & (table[others[1]] == RULES[others[1]][1])
        parts.append(table.loc[at_default, [rule, "Cells", "Median", "Q1", "Q3", "Flag"]]
                     .rename(columns={rule: "Cut"}).assign(Rule=rule))
    return pd.concat(parts)[["Rule", "Cut", "Cells", "Median", "Q1", "Q3", "Flag"]]
# [/grid]


def draw(table: pd.DataFrame, names: tuple[str, str], path: Path) -> None:
    """One panel per linking cut, 2 x 2; in each, fragment cut by row and ribbon cut by column. Each square shows the
    median and, below it, the cells kept; its shade follows the median. The default combination is outlined."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt
    import numpy as np

    linking = sorted(table["Linking cut"].unique())
    fragments = sorted(table["Fragment cut"].unique())
    ribbons = sorted(table["Ribbon cut"].unique())
    low, high = table["Median"].min(), table["Median"].max()
    fig, axes = plt.subplots(2, 2, figsize=(8, 8.6))
    cmap = plt.get_cmap("cividis")  # light to dark, readable with every colour-vision deficiency
    for ax, k in zip(axes.flat, linking):
        part = table[table["Linking cut"] == k].set_index(["Fragment cut", "Ribbon cut"])
        values = np.array([[part.loc[(f, r), "Median"] for r in ribbons] for f in fragments], float)
        ax.imshow(values, cmap=cmap, vmin=low, vmax=high, aspect="auto")
        for i, f in enumerate(fragments):
            for j, r in enumerate(ribbons):
                row = part.loc[(f, r)]
                shade = (row["Median"] - low) / (high - low) if high > low else 0.5
                colour = "black" if shade > DARK_TEXT_ABOVE_SHADE else "white"
                weight = "bold" if row["Default"] else "normal"
                ax.text(j, i - 0.15, f"{row['Median']:g}", ha="center", va="center", color=colour, fontsize=16,
                        fontweight=weight)
                ax.text(j, i + 0.27, f"n={row['Cells']}", ha="center", va="center", color=colour, fontsize=12)
                if row["Default"]:
                    ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, lw=3, ec="#D55E00"))
        ax.set_xticks(range(len(ribbons)), [f"{r:g}" for r in ribbons])
        ax.set_yticks(range(len(fragments)), [f"{f:g}" for f in fragments])
        ax.set_xlabel("ribbon cut (ribbons drawn)")
        ax.set_ylabel("fragment cut (sections)")
        ax.set_title(f"linking cut {k:g} %", fontsize=13)
    fig.suptitle(f"median {names[1]} cells reached by one {names[0]} cell", fontsize=13)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--pre", default="RodBC", help="presynaptic class label (default RodBC)")
    parser.add_argument("--post", default="GAC Aii", help='postsynaptic class label (default "GAC Aii")')
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the grid")
    args = parser.parse_args()
    try:
        pre = pathway(args.pre, args.post, min_sections=0)["pre"]  # no cut: the grid applies them
    except ValueError as error:
        parser.error(str(error))
    table = grid(pre)
    single = one_at_a_time(table)
    args.out.mkdir(parents=True, exist_ok=True)
    stem = "rc1_inclusion_grid_" + "_".join(re.sub(r"[^A-Za-z0-9]+", "", n) for n in (args.pre, args.post))
    table.to_csv(args.out / f"{stem}.csv", index=False)
    single.to_csv(args.out / f"{stem}_one_at_a_time.csv", index=False)
    default = table[table["Default"]].iloc[0]
    usable = table[table["Flag"] == ""]
    same = (usable["Median"] == default["Median"]).sum()
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(single.to_string(index=False))
    print(f"default ({MIN_SECTIONS} sections, {MIN_RIBBONS} ribbons, {MIN_LINKED} % linked): median {default['Median']:g} "
          f"(IQR {default['Q1']:g} to {default['Q3']:g}), {default['Cells']} cells")
    print(f"{len(table)} combinations, {len(usable)} with {MIN_CELLS} cells or more; their medians run from "
          f"{usable['Median'].min():g} to {usable['Median'].max():g}; {same} of them equal the default's")
    print(f"wrote {stem}.csv and {stem}_one_at_a_time.csv in {args.out}")
    if args.figure:
        draw(table, (args.pre, args.post), args.out / f"{stem}_grid.png")
        print(f"wrote {stem}_grid.png")


if __name__ == "__main__":
    main()
