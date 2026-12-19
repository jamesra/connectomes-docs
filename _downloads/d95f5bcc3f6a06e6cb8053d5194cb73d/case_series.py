"""Report convergence onto a few well-linked cells as a case series: each cell's value with its limits, no test.

Reads Viking's public, read-only OData service for RC1 (or a deposit's snapshot, offline); no account is needed. A
case series is the honest form for a result that rests on a handful of cells: each cell is listed with its count and
the two limits on that count, and the summary is the range, not a mean or a p value.

Cells are the ``--post`` cells that span ``--min-sections`` sections or more and have ``--min-linked`` % or more of
their postsynaptic sites linked to a partner. Locations marked off the edge do not exclude a cell; they are listed as
a limit. For each cell:

* ``Partners``: distinct ``--pre`` cells with a linked synapse onto it (``convergence.pathway``). A lower bound.
* ``Fewest``: partners that are not fragments (span ``--min-sections`` or more), or 1 when every partner is a
  fragment. If each fragment partner is a piece of a cell already counted, the count falls to this.
* ``Most``: ``Partners`` plus the unlabelled cells (no label, or a doubtful one) with a linked synapse of the same
  kind onto it, plus its unlinked postsynaptic sites. If each of those were a further ``--pre`` cell, the count rises
  to this.
* ``OffEdge``: locations marked off the edge; part of the cell lies outside the traced volume, so ``Most`` can be
  too low as well.

It also prints the smallest two-sided p value an exact test could give with this many cells.

Usage::

    python case_series.py --pre RodBC --post "GAC Aii" --out . --figure
    python case_series.py --snapshot deposit/snapshot --out .

writes ``rc1_case_series_<pre>_<post>.csv``, ``..._smallest_p.csv`` and, with ``--figure``, ``..._cells.png``.
Needs ``requests`` and ``pandas`` (``matplotlib`` for ``--figure``) and ``odata_snapshot.py``, ``convergence.py``,
``compare_cell_class.py``, ``partner_classes.py``, ``connectivity_matrix.py`` and ``motifs.py`` in the same folder.
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

import pandas as pd

from compare_cell_class import get_all
from connectivity_matrix import NO_LABEL, POST, matrix_links
from convergence import MIN_SECTIONS, pathway
from motifs import matches
from odata_snapshot import Snapshot

#: Default share of a cell's postsynaptic sites that must be linked, in %. A case series is for the best-linked cells.
MIN_LINKED = 90


def memo(fetch):
    """``fetch`` with each query read once, so pathway and matrix_links share one download."""
    cache: dict[str, list] = {}

    def get(path: str, params: dict[str, str] | None = None) -> list:
        key = json.dumps([path, sorted((params or {}).items())])
        if key not in cache:
            cache[key] = fetch(path, params)
        return cache[key]
    return get


# [series]
def series(pre: str, post: str, min_sections: int, min_linked: float, fetch=get_all) -> pd.DataFrame:
    """One row per well-linked ``post`` cell: its partner count and the limits on it."""
    fetch = memo(fetch)
    result = pathway(pre, post, min_sections=min_sections, fetch=fetch)
    links, children = matrix_links(min_cells=1, fetch=fetch)  # answered from the memo
    cells = result["post"]
    cells = cells[(cells["Sections"] >= min_sections) & (cells["Linked %"] >= min_linked)].copy()

    pairs = result["pairs"][result["pairs"]["PostCell"].isin(cells.index)]
    whole = pairs[~pairs["PreFragment"]]
    kinds = set(links.loc[(links["Kind"] == "chemical") & matches(links["PreClass"], pre)
                          & matches(links["PostClass"], post), "Contact"])
    unlabelled = links[(links["Kind"] == "chemical") & links["Contact"].isin(kinds)
                       & (links["PreClass"] == NO_LABEL) & links["PostCell"].isin(cells.index)]
    sites = children[(children["Type"] == POST) & children["Cell"].isin(cells.index)]

    cells["Partners"] = cells["Convergence"]
    whole_n = whole.groupby("PostCell").size().reindex(cells.index, fill_value=0)
    cells["Fewest"] = whole_n.where(whole_n > 0, (cells["Partners"] > 0).astype(int))
    cells["Unlabelled partners"] = unlabelled.groupby("PostCell")["PreCell"].nunique().reindex(cells.index,
                                                                                               fill_value=0)
    cells["Unlinked sites"] = (~sites["Counted"]).groupby(sites["Cell"]).sum().reindex(cells.index, fill_value=0)
    cells["Most"] = cells["Partners"] + cells["Unlabelled partners"] + cells["Unlinked sites"]
    cells.index = cells.index.astype(int).rename("Cell")
    columns = ["Sections", "OffEdge", "Inputs", "Linked %", "Partners", "Fewest", "Most", "Fragment partners",
               "Unlabelled partners", "Unlinked sites"]
    return cells[columns].sort_values("Partners", ascending=False)
# [/series]


# [smallest_p]
def smallest_p(n_max: int = 8) -> pd.DataFrame:
    """The smallest two-sided p value an exact test can reach with n cells: no result can go below it."""
    rows = []
    for n in range(2, n_max + 1):
        rows.append({"Cells": n,
                     "Sign or signed-rank test, one group": min(1.0, 2 / 2 ** n),
                     "Permutation test, n against n": min(1.0, 2 / math.comb(2 * n, n)),
                     "Rank correlation (Spearman)": min(1.0, 2 / math.factorial(n))})
    return pd.DataFrame(rows).set_index("Cells")
# [/smallest_p]


def draw(cells: pd.DataFrame, names: tuple[str, str], path: Path) -> None:
    """One row per cell: the count as a dot, the line from Fewest to Most, and the off-edge mark."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    order = cells.sort_values("Partners")
    fig, ax = plt.subplots(figsize=(7, 1.2 + 0.7 * len(order)), dpi=150)
    y = range(len(order))
    ax.hlines(y, order["Fewest"], order["Most"], color="#7f7f7f", linewidth=3, label="Fewest to most it could be")
    ax.plot(order["Partners"], y, "o", color="#1f5fa8", markersize=10, label="Linked partners (the count)")
    labels = [f"Cell {cell}" + (f"\n{n} off the edge" if n else "") for cell, n in order["OffEdge"].items()]
    ax.set_yticks(list(y), labels, fontsize=12)
    ax.set_xlabel(f"{names[0]} cells converging on each {names[1]} cell", fontsize=12)
    ax.tick_params(axis="x", labelsize=11)
    ax.set_xlim(0, max(order["Most"].max(), order["Partners"].max()) * 1.08 + 1)
    ax.set_ylim(-0.6, len(order) - 0.4)
    ax.grid(axis="x", color="#dddddd")
    ax.set_axisbelow(True)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False, fontsize=11)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--pre", default="RodBC", help="presynaptic class label (default RodBC)")
    parser.add_argument("--post", default="GAC Aii", help='postsynaptic class label (default "GAC Aii")')
    parser.add_argument("--min-sections", type=int, default=MIN_SECTIONS,
                        help=f"fewest sections a cell spans (default {MIN_SECTIONS})")
    parser.add_argument("--min-linked", type=float, default=MIN_LINKED,
                        help=f"share of postsynaptic sites linked, %% (default {MIN_LINKED})")
    parser.add_argument("--snapshot", type=Path, help="read a saved snapshot folder instead of the service")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw one row per cell")
    args = parser.parse_args()
    fetch = Snapshot(args.snapshot).get_all if args.snapshot else get_all
    try:
        cells = series(args.pre, args.post, args.min_sections, args.min_linked, fetch=fetch)
    except ValueError as error:
        parser.error(str(error))
    if cells.empty:
        parser.error(f"no {args.post} cell spans {args.min_sections} sections with {args.min_linked:g} % linked")
    stem = "rc1_case_series_" + "_".join(re.sub(r"[^A-Za-z0-9]+", "", n) for n in (args.pre, args.post))
    args.out.mkdir(parents=True, exist_ok=True)
    cells.to_csv(args.out / f"{stem}.csv")
    table = smallest_p()
    table.to_csv(args.out / f"{stem}_smallest_p.csv")
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(cells.to_string())
    n = len(cells)
    print(f"\n{n} cells; partners {cells['Partners'].min()} to {cells['Partners'].max()} "
          f"(median {cells['Partners'].median():g})")
    if n in table.index:
        print(f"smallest two-sided p with {n} cells: sign test {table.loc[n].iloc[0]:.3g}, "
              f"{n} against {n} {table.loc[n].iloc[1]:.3g}, rank correlation {table.loc[n].iloc[2]:.3g}")
    print(f"wrote {stem}.csv and {stem}_smallest_p.csv in {args.out}")
    if args.figure:
        draw(cells, (args.pre, args.post), args.out / f"{stem}_cells.png")
        print(f"wrote {stem}_cells.png")


if __name__ == "__main__":
    main()
