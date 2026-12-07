"""Use the share of a presynaptic cell's outputs linked to the target class as the linking rule for divergence.

The divergence counterpart of ``pathway_linked_share.py``. Reads Viking's public, read-only OData service for RC1 (or a
deposit's snapshot, offline); no account is needed. ``convergence.py`` keeps a presynaptic cell for divergence when
enough of **all** its outputs of the pathway's kind (e.g. ribbons) are linked to a partner on any cell (``Linked %``).
A rod bipolar ribbon also drives amacrine cells other than AII cells, so that rule can keep a cell whose AII partners
are not all found. This script sorts each ``--pre`` cell's outputs of the pathway's kind by what they are linked to:

* ``Post linked``: outputs linked to at least one ``--post`` cell;
* ``Could be post``: outputs linked to nothing, or to an unlabelled cell (no label, or a doubtful one), and to no
  ``--post`` cell;
* ``Other classes``: outputs linked only to cells of other labelled classes; ``Other, one partner`` of them have a
  single linked partner, so a second partner (a dyad's other half) may be missing;
* ``Post linked %``: ``Post linked`` / (``Post linked`` + ``Could be post``).

It then gives the class estimates of divergence under both linking rules and, for each cut in
``inclusion_grid.LINKING_CUTS``, how many cells each rule keeps, with ``both_rules`` and ``cuts`` from
``pathway_linked_share.py``.

Usage::

    python divergence_linked_share.py --pre RodBC --post "GAC Aii" --out . --figure
    python divergence_linked_share.py --snapshot deposit/snapshot --out .

writes ``rc1_divergence_linked_<pre>_<post>_cells.csv``, ``..._rules.csv`` and ``..._cuts.csv`` and, with
``--figure``, ``..._cells.png``. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` for ``--figure``) and
``pathway_linked_share.py``, ``case_series.py``, ``convergence.py``, ``inclusion_grid.py``,
``terminal_completeness.py``, ``odata_snapshot.py``, ``compare_cell_class.py``, ``partner_classes.py``,
``connectivity_matrix.py`` and ``motifs.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd

from case_series import memo
from compare_cell_class import get_all
from connectivity_matrix import NO_LABEL, matrix_links
from convergence import MIN_LINKED, MIN_SECTIONS, pathway
from motifs import matches
from odata_snapshot import Snapshot
from pathway_linked_share import both_rules, cuts
from terminal_completeness import MIN_RIBBONS


# [share]
def divergence_share(pre: str, post: str, min_sections: int = MIN_SECTIONS, fetch=get_all) -> pd.DataFrame:
    """Per ``pre`` cell: divergence, the all-output ``Linked %`` and the ``post``-only ``Post linked %``."""
    fetch = memo(fetch)
    cells = pathway(pre, post, min_sections=min_sections, fetch=fetch)["pre"]
    links, children = matrix_links(min_cells=1, fetch=fetch)  # answered from the memo
    chemical = links[(links["Kind"] == "chemical") & links["PreCell"].isin(cells.index)]
    kinds = set(chemical.loc[matches(chemical["PreClass"], pre) & matches(chemical["PostClass"], post), "Contact"])
    outputs = children[children["Cell"].isin(cells.index) & children["Type"].isin(kinds)]
    linked = chemical[chemical["PreChild"].isin(outputs.index)]
    site = pd.DataFrame({
        "Cell": outputs["Cell"],
        "ToPost": outputs.index.isin(linked.loc[matches(linked["PostClass"], post), "PreChild"]),
        "ToUnlabelled": outputs.index.isin(linked.loc[linked["PostClass"] == NO_LABEL, "PreChild"]),
        "Partners": linked.groupby("PreChild")["PostCell"].nunique().reindex(outputs.index, fill_value=0),
    }, index=outputs.index)
    could_be = ~site["ToPost"] & ((site["Partners"] == 0) | site["ToUnlabelled"])
    other = ~site["ToPost"] & ~could_be

    def per_cell(mask: pd.Series) -> pd.Series:
        return site[mask].groupby("Cell").size().reindex(cells.index, fill_value=0)

    cells["Post linked"] = per_cell(site["ToPost"])
    cells["Could be post"] = per_cell(could_be)
    cells["Other classes"] = per_cell(other)
    cells["Other, one partner"] = per_cell(other & (site["Partners"] == 1))
    possible = cells["Post linked"] + cells["Could be post"]
    cells["Post linked %"] = (100 * cells["Post linked"] / possible.where(possible > 0)).round()
    cells.index = cells.index.astype(int).rename("Cell")
    columns = ["Sections", "OffEdge", "Outputs", "Linked %", "Post linked", "Could be post", "Other classes",
               "Other, one partner", "Post linked %", "Divergence", "Fragment partners"]
    return cells[columns].sort_values("Divergence", ascending=False)
# [/share]


# [compare]
def compare(cells: pd.DataFrame, min_linked: float, min_sections: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """``both_rules`` and ``cuts`` from ``pathway_linked_share.py``, on divergence and the outputs' shares."""
    as_convergence = cells.rename(columns={"Divergence": "Convergence", "Post linked %": "Pre linked %"})
    rules = both_rules(as_convergence, min_linked, min_sections).rename(
        index={"All inputs": "All outputs", "Pathway inputs only": "Pathway outputs only"}, level=0)
    table = cuts(as_convergence, min_sections)
    table.columns = [c.replace("inputs", "outputs") for c in table.columns]
    return rules, table
# [/compare]


def draw(cells: pd.DataFrame, names: tuple[str, str], min_linked: float, min_sections: int, path: Path) -> None:
    """One point per cell: all-output linked share across, ``post``-only linked share up, the cut on both."""
    import matplotlib

    matplotlib.use("Agg")
    matplotlib.rcParams["font.size"] = 12
    import matplotlib.pyplot as plt

    shown = cells.dropna(subset=["Post linked %"])
    whole = (shown["Sections"] >= min_sections) & (shown["OffEdge"] == 0)
    drawn = whole & (shown["Outputs"] >= MIN_RIBBONS)
    fig, ax = plt.subplots(figsize=(7, 6.8))
    groups = [(~whole, dict(s=30, facecolors="none", edgecolors="#555555"),
               f"fragment (< {min_sections} sections) or off the edge"),
              (whole & ~drawn, dict(s=40, marker="^", color="#56B4E9"),
               f"whole, under {MIN_RIBBONS} outputs drawn"),
              (drawn, dict(s=40, marker="s", color="#D55E00"), f"whole, {MIN_RIBBONS} or more outputs drawn")]
    for mask, style, label in groups:
        ax.scatter(shown.loc[mask, "Linked %"], shown.loc[mask, "Post linked %"], label=label, **style)
    ax.plot([0, 100], [0, 100], color="#7f7f7f", linewidth=1)
    ax.text(71, 76, "equal shares", rotation=45, rotation_mode="anchor", color="#555555", fontsize=11)
    ax.axvline(min_linked, color="#000000", linestyle=":", linewidth=1.5)
    ax.axhline(min_linked, color="#000000", linestyle=":", linewidth=1.5)
    ax.set_xlim(-3, 103)
    ax.set_ylim(-3, 108)
    ax.set_xlabel("outputs of the cell linked to a partner (%)")
    ax.set_ylabel(f"possible {names[1]} outputs linked to a {names[1]} cell (%)")
    ax.set_title(f"One point per {names[0]} cell; dotted lines: the {min_linked:g} % cut", loc="left", fontsize=12)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=10, loc="lower center", bbox_to_anchor=(0.5, 1.06), ncol=1)
    fig.tight_layout()
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--pre", default="RodBC", help="presynaptic class label (default RodBC)")
    parser.add_argument("--post", default="GAC Aii", help='postsynaptic class label (default "GAC Aii")')
    parser.add_argument("--min-linked", type=float, default=MIN_LINKED,
                        help=f"linking cut for both rules, %% (default {MIN_LINKED})")
    parser.add_argument("--min-sections", type=int, default=MIN_SECTIONS,
                        help=f"fewest sections a cell spans not to be a fragment (default {MIN_SECTIONS})")
    parser.add_argument("--snapshot", type=Path, help="read a saved snapshot folder instead of the service")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also plot the two linked shares per cell")
    args = parser.parse_args()
    fetch = Snapshot(args.snapshot).get_all if args.snapshot else get_all
    try:
        cells = divergence_share(args.pre, args.post, args.min_sections, fetch=fetch)
    except ValueError as error:
        parser.error(str(error))
    rules, table = compare(cells, args.min_linked, args.min_sections)
    stem = "rc1_divergence_linked_" + "_".join(re.sub(r"[^A-Za-z0-9]+", "", n) for n in (args.pre, args.post))
    args.out.mkdir(parents=True, exist_ok=True)
    cells.to_csv(args.out / f"{stem}_cells.csv")
    rules.to_csv(args.out / f"{stem}_rules.csv")
    table.to_csv(args.out / f"{stem}_cuts.csv")
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(rules.to_string())
        print()
        print(table.to_string())
    print(f"wrote {stem}_cells.csv, _rules.csv and _cuts.csv in {args.out}")
    if args.figure:
        draw(cells, (args.pre, args.post), args.min_linked, args.min_sections, args.out / f"{stem}_cells.png")
        print(f"wrote {stem}_cells.png")


if __name__ == "__main__":
    main()
