"""Report rod pathway convergence onto AII cells under every combination of three inclusion rules.

Reads Viking's public, read-only OData service for RC1; no account is needed. The measure is **convergence**: for each
cell of the postsynaptic class (``--post``, default ``GAC Aii``), how many different cells of the presynaptic class
(``--pre``, default ``RodBC``) make a linked synapse onto it (``convergence.pathway``; only linked synapses count).
The three rules and cuts are those of ``inclusion_grid.py``, but they apply to different cells:

* **fragment cut** (postsynaptic cell): it spans at least this many sections and has nothing marked off the edge;
* **linking cut** (postsynaptic cell): at least this share (%) of its inputs is linked to a partner;
* **ribbon cut** (each presynaptic partner): a partner counts only if it has at least this many output synapses of
  the pathway's type drawn. The fragment and linking cuts choose which cells are summarised; the ribbon cut changes
  each cell's count, and can only lower it.

The script reads the pathway once and then, for every combination of ``inclusion_grid.FRAGMENT_CUTS``,
``RIBBON_CUTS`` and ``LINKING_CUTS``, gives the median convergence, its quartiles, the cells kept and the share of
their partners the ribbon cut dropped. It also gives the one-at-a-time rows (``inclusion_grid.one_at_a_time``).

Usage::

    python convergence_grid.py --pre RodBC --post "GAC Aii" --out . --figure

writes ``rc1_convergence_grid_<pre>_<post>.csv`` (one row per combination), ``..._one_at_a_time.csv`` and, with
``--figure``, ``..._grid.png``. Takes under a minute. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib``
too for ``--figure``) and ``inclusion_grid.py``, ``convergence.py``, ``terminal_completeness.py``,
``compare_cell_class.py``, ``partner_classes.py``, ``connectivity_matrix.py`` and ``motifs.py`` in the same folder.
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import itertools
import re
from pathlib import Path

import pandas as pd

from convergence import MIN_LINKED, MIN_SECTIONS, pathway
from inclusion_grid import DARK_TEXT_ABOVE_SHADE, FRAGMENT_CUTS, LINKING_CUTS, MIN_CELLS, RIBBON_CUTS, one_at_a_time, summary
from terminal_completeness import MIN_RIBBONS


# [grid]
def partners_drawn(result: dict[str, pd.DataFrame], ribbons: int) -> pd.Series:
    """Per postsynaptic cell: its presynaptic partners that have at least ``ribbons`` outputs drawn."""
    pre, post, pairs = result["pre"], result["post"], result["pairs"]
    drawn = pairs["PreCell"].map(pre["Outputs"]).fillna(0) >= ribbons
    return pairs[drawn].groupby("PostCell").size().reindex(post.index, fill_value=0)


def kept(post: pd.DataFrame, fragment: int, linked: float) -> pd.Series:
    """True for the postsynaptic cells that pass the fragment and linking cuts."""
    return (post["Sections"] >= fragment) & (post["OffEdge"] == 0) & (post["Linked %"].fillna(0) >= linked)


def grid(result: dict[str, pd.DataFrame], fragments=FRAGMENT_CUTS, ribbons=RIBBON_CUTS,
         linking=LINKING_CUTS) -> pd.DataFrame:
    """One row per combination: cells kept, their median convergence with quartiles, and partners dropped."""
    post = result["post"]
    counts = {r: partners_drawn(result, r) for r in ribbons}
    rows = []
    for f, r, k in itertools.product(fragments, ribbons, linking):
        keep = kept(post, f, k)
        every = post.loc[keep, "Convergence"].sum()
        dropped = 100 * (every - counts[r][keep].sum()) / every if every else float("nan")
        rows.append({"Fragment cut": f, "Ribbon cut": r, "Linking cut": k, **summary(counts[r][keep]),
                     "Partners dropped %": round(dropped, 1)})
    table = pd.DataFrame(rows)
    table["Default"] = ((table["Fragment cut"] == MIN_SECTIONS) & (table["Ribbon cut"] == MIN_RIBBONS)
                        & (table["Linking cut"] == MIN_LINKED))
    return table
# [/grid]


def draw(table: pd.DataFrame, names: tuple[str, str], path: Path) -> None:
    """The layout of inclusion_grid.py's figure: one panel per linking cut; fragment cut by row, ribbon cut by
    column; median and cells kept in each square; the default combination outlined."""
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
                if row["Flag"]:  # too few cells to read: hatched, so the mark does not rest on colour alone
                    ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, lw=0, hatch="//",
                                               ec="#BBBBBB"))
                if row["Default"]:
                    ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, lw=3, ec="#D55E00"))
        ax.set_xticks(range(len(ribbons)), [f"{r:g}" for r in ribbons])
        ax.set_yticks(range(len(fragments)), [f"{f:g}" for f in fragments])
        ax.set_xlabel(f"partner ribbon cut ({names[0]})")
        ax.set_ylabel(f"fragment cut ({names[1]})")
        ax.set_title(f"linking cut {k:g} % ({names[1]})", fontsize=13)
    fig.suptitle(f"median {names[0]} cells onto one {names[1]} cell\n(hatched: under {MIN_CELLS} cells)",
                 fontsize=13)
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
        result = pathway(args.pre, args.post, min_sections=0)  # no cut: the grid applies them
    except ValueError as error:
        parser.error(str(error))
    table = grid(result)
    single = one_at_a_time(table)
    args.out.mkdir(parents=True, exist_ok=True)
    stem = "rc1_convergence_grid_" + "_".join(re.sub(r"[^A-Za-z0-9]+", "", n) for n in (args.pre, args.post))
    table.to_csv(args.out / f"{stem}.csv", index=False)
    single.to_csv(args.out / f"{stem}_one_at_a_time.csv", index=False)
    default = table[table["Default"]].iloc[0]
    usable = table[table["Flag"] == ""]
    same = (usable["Median"] == default["Median"]).sum()
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(single.to_string(index=False))
    print(f"default ({MIN_SECTIONS} sections, {MIN_RIBBONS} partner ribbons, {MIN_LINKED} % linked): median "
          f"{default['Median']:g} (IQR {default['Q1']:g} to {default['Q3']:g}), {default['Cells']} cells, "
          f"{default['Partners dropped %']:g} % of their partners dropped by the ribbon cut")
    print(f"{len(table)} combinations, {len(usable)} with {MIN_CELLS} cells or more; their medians run from "
          f"{usable['Median'].min():g} to {usable['Median'].max():g}; {same} of them equal the default's")
    print(f"wrote {stem}.csv and {stem}_one_at_a_time.csv in {args.out}")
    if args.figure:
        draw(table, (args.pre, args.post), args.out / f"{stem}_grid.png")
        print(f"wrote {stem}_grid.png")


if __name__ == "__main__":
    main()
