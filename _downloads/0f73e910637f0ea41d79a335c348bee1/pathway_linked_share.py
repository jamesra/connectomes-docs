"""Use the share of a cell's possible pathway inputs that are linked as the linking rule, beside the all-input share.

Reads Viking's public, read-only OData service for RC1 (or a deposit's snapshot, offline); no account is needed.
``convergence.py`` keeps a postsynaptic cell when enough of **all** its postsynaptic sites are linked (``Linked %``).
For an AII amacrine cell most inputs come from amacrine and cone bipolar cells, so that rule can drop a cell whose rod
bipolar inputs are all linked, or keep one whose rod bipolar inputs are not. This script measures, per ``--post``
cell, only the sites that are or could be ``--pre`` inputs:

* ``Pre linked``: sites linked to a ``--pre`` cell;
* ``Could be pre``: sites linked to an unlabelled cell (no label, or a doubtful one) by a synapse of the pathway's kind
  (e.g. a ribbon), plus sites linked to nothing;
* ``Pre linked %``: ``Pre linked`` / (``Pre linked`` + ``Could be pre``). Sites linked to a cell of another labelled
  class are left out: they are known not to be ``--pre`` inputs.

It then gives the class estimates of convergence (``convergence.estimates``) under both linking rules and, for each
cut in ``inclusion_grid.LINKING_CUTS``, how many cells each rule keeps.

Usage::

    python pathway_linked_share.py --pre RodBC --post "GAC Aii" --out . --figure
    python pathway_linked_share.py --snapshot deposit/snapshot --out .

writes ``rc1_pathway_linked_<pre>_<post>_cells.csv``, ``..._rules.csv`` and ``..._cuts.csv`` and, with ``--figure``,
``..._cells.png``. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` for ``--figure``) and
``case_series.py``, ``convergence.py``, ``inclusion_grid.py``, ``odata_snapshot.py``, ``compare_cell_class.py``,
``partner_classes.py``, ``connectivity_matrix.py`` and ``motifs.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import NamedTuple

import pandas as pd

from case_series import memo
from compare_cell_class import get_all
from connectivity_matrix import NO_LABEL, POST, matrix_links
from convergence import MIN_LINKED, MIN_SECTIONS, estimates, pathway
from inclusion_grid import LINKING_CUTS
from motifs import matches
from odata_snapshot import Snapshot


# [share]
def pathway_share(pre: str, post: str, min_sections: int = MIN_SECTIONS, fetch=get_all) -> pd.DataFrame:
    """Per ``post`` cell: convergence, the all-input ``Linked %`` and the ``pre``-only ``Pre linked %``."""
    fetch = memo(fetch)
    cells = pathway(pre, post, min_sections=min_sections, fetch=fetch)["post"]
    links, children = matrix_links(min_cells=1, fetch=fetch)  # answered from the memo
    chemical = links[(links["Kind"] == "chemical") & links["PostCell"].isin(cells.index)]
    kinds = set(chemical.loc[matches(chemical["PreClass"], pre) & matches(chemical["PostClass"], post), "Contact"])
    from_pre = chemical[matches(chemical["PreClass"], pre)]
    from_unlabelled = chemical[(chemical["PreClass"] == NO_LABEL) & chemical["Contact"].isin(kinds)]
    sites = children[(children["Type"] == POST) & children["Cell"].isin(cells.index)]
    unlinked = sites[~sites["Counted"]]

    def per_cell(frame: pd.DataFrame, cell: str, site: str) -> pd.Series:
        return frame.groupby(cell)[site].nunique().reindex(cells.index, fill_value=0)

    cells["Pre linked"] = per_cell(from_pre, "PostCell", "PostChild")
    unlabelled = per_cell(from_unlabelled[~from_unlabelled["PostChild"].isin(from_pre["PostChild"])],
                          "PostCell", "PostChild")
    cells["Could be pre"] = unlabelled + unlinked.groupby("Cell").size().reindex(cells.index, fill_value=0)
    cells["Other classes"] = cells["Inputs"] - cells["Pre linked"] - cells["Could be pre"]
    possible = cells["Pre linked"] + cells["Could be pre"]
    cells["Pre linked %"] = (100 * cells["Pre linked"] / possible.where(possible > 0)).round()
    cells.index = cells.index.astype(int).rename("Cell")
    columns = ["Sections", "OffEdge", "Inputs", "Linked %", "Pre linked", "Could be pre", "Other classes",
               "Pre linked %", "Convergence", "Fragment partners"]
    return cells[columns].sort_values("Convergence", ascending=False)
# [/share]


# [compare]
class Names(NamedTuple):
    """The columns ``both_rules`` and ``cuts`` read, and the word their rows and columns name the sites by."""

    measure: str  # the per-cell count, e.g. Convergence
    share: str  # the pathway-only linked share, e.g. Pre linked %
    side: str  # inputs or outputs


CONVERGENCE = Names("Convergence", "Pre linked %", "inputs")


def both_rules(cells: pd.DataFrame, min_linked: float, min_sections: int, names: Names = CONVERGENCE) -> pd.DataFrame:
    """``convergence.estimates`` of ``names.measure`` under the all-site linking rule and the pathway-only one."""
    pathway_only = cells.drop(columns="Linked %").rename(columns={names.share: "Linked %"}).fillna({"Linked %": 0})
    return pd.concat({f"All {names.side}": estimates(cells, names.measure, min_linked, min_sections),
                      f"Pathway {names.side} only": estimates(pathway_only, names.measure, min_linked, min_sections)})


def cuts(cells: pd.DataFrame, min_sections: int, linking=LINKING_CUTS, names: Names = CONVERGENCE) -> pd.DataFrame:
    """For each linking cut: cells each rule keeps (whole cells, nothing off the edge), and the cells only one keeps."""
    whole = cells[(cells["Sections"] >= min_sections) & (cells["OffEdge"] == 0)]
    every, only = f"all {names.side}", f"pathway {names.side} only"
    rows = []
    for cut in linking:
        by_all = set(whole.index[whole["Linked %"] >= cut])
        by_pathway = set(whole.index[whole[names.share].fillna(0) >= cut])
        rows.append({"Cut %": cut, f"Kept, {every}": len(by_all), f"Kept, {only}": len(by_pathway),
                     f"Median, {every}": whole.loc[sorted(by_all), names.measure].median(),
                     f"Median, {only}": whole.loc[sorted(by_pathway), names.measure].median(),
                     f"Only {every} keeps": " ".join(map(str, sorted(by_all - by_pathway))),
                     f"Only pathway {names.side} keeps": " ".join(map(str, sorted(by_pathway - by_all)))})
    return pd.DataFrame(rows).set_index("Cut %")
# [/compare]


def draw(cells: pd.DataFrame, names: tuple[str, str], min_linked: float, min_sections: int, path: Path) -> None:
    """One point per cell: all-input linked share across, pathway-only linked share up, the cut on both."""
    import matplotlib

    matplotlib.use("Agg")
    matplotlib.rcParams["font.size"] = 12
    import matplotlib.pyplot as plt

    shown = cells.dropna(subset=["Pre linked %"])
    whole = (shown["Sections"] >= min_sections) & (shown["OffEdge"] == 0)
    fig, ax = plt.subplots(figsize=(7, 6.8))
    ax.scatter(shown.loc[~whole, "Linked %"], shown.loc[~whole, "Pre linked %"], s=30, facecolors="none",
               edgecolors="#555555", label=f"fragment (< {min_sections} sections) or off the edge")
    ax.scatter(shown.loc[whole, "Linked %"], shown.loc[whole, "Pre linked %"], s=40, marker="s", color="#D55E00",
               label=f"spans >= {min_sections} sections, nothing off the edge")
    ax.plot([0, 100], [0, 100], color="#7f7f7f", linewidth=1)
    ax.text(71, 76, "equal shares", rotation=45, rotation_mode="anchor", color="#555555", fontsize=11)
    ax.axvline(min_linked, color="#000000", linestyle=":", linewidth=1.5)
    ax.axhline(min_linked, color="#000000", linestyle=":", linewidth=1.5)
    by_all = whole & (shown["Linked %"] >= min_linked)
    by_pre = whole & (shown["Pre linked %"] >= min_linked)
    for cell in shown.index[by_all != by_pre]:  # cells the two rules disagree on
        ax.annotate(str(cell), (shown.at[cell, "Linked %"], shown.at[cell, "Pre linked %"]), fontsize=10,
                    xytext=(4, -12), textcoords="offset points")
    ax.set_xlim(-3, 103)
    ax.set_ylim(-3, 108)
    ax.set_xlabel("all inputs of the cell linked to a partner (%)")
    ax.set_ylabel(f"possible {names[0]} inputs linked to a {names[0]} cell (%)")
    ax.set_title(f"One point per {names[1]} cell; dotted lines: the {min_linked:g} % cut", loc="left", fontsize=12)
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
        cells = pathway_share(args.pre, args.post, args.min_sections, fetch=fetch)
    except ValueError as error:
        parser.error(str(error))
    rules = both_rules(cells, args.min_linked, args.min_sections)
    table = cuts(cells, args.min_sections)
    stem = "rc1_pathway_linked_" + "_".join(re.sub(r"[^A-Za-z0-9]+", "", n) for n in (args.pre, args.post))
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
