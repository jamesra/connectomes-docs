"""Check how completely each rod bipolar cell's axon terminal is drawn and linked, before a rod pathway analysis.

Reads Viking's public, read-only OData service for RC1; no account is needed. For every cell of the presynaptic
class (``--pre``, default ``RodBC``) it counts, from one read of every structure and link:

* ``Ribbons``: ribbon synapses drawn on the cell (a rod bipolar cell has them only on its axon terminal);
* ``Linked %``: the share of those ribbons linked to a partner on another cell;
* ``Inputs`` and ``Inputs linked %``: postsynaptic sites drawn on the cell, mostly amacrine feedback onto the
  terminal; evidence that someone annotated the terminal, independent of the ribbon count;
* ``Sections`` and ``OffEdge``: the span and the locations marked off the edge (``compare_cell_class.tracing_extent``);
* ``Divergence`` and ``Synapses``: the postsynaptic-class cells (``--post``, default ``GAC Aii``) it makes a linked
  synapse onto, and its linked synapses onto them, as ``convergence.pathway`` counts them.

Each cell gets one ``Status``, decided without looking at ``Divergence``: ``fragment`` (spans fewer than
``--min-sections``), ``off the edge`` (a location marked off the edge), ``terminal not drawn`` (fewer than
``--min-ribbons`` ribbons), ``terminal not linked`` (under ``--min-linked`` % of its ribbons linked) or ``complete``.
The rules table gives divergence under each cumulative rule; the sweep table gives it for every ``--min-ribbons``,
so you can see how far the choice moves the result.

Usage::

    python terminal_completeness.py --pre RodBC --post "GAC Aii" --out . --figure

writes ``rc1_<pre>_terminals.csv`` (one row per cell), ``rc1_<pre>_terminal_rules.csv``,
``rc1_<pre>_terminal_sweep.csv`` and, with ``--figure``, ``rc1_<pre>_terminals.png``. Takes under a minute. Needs
``requests`` and ``pandas`` (``matplotlib`` too for ``--figure``) and ``convergence.py``, ``compare_cell_class.py``,
``partner_classes.py``, ``connectivity_matrix.py`` and ``motifs.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from compare_cell_class import label_stem, tracing_extent
from connectivity_matrix import POST, matrix_links
from convergence import MIN_LINKED, MIN_SECTIONS

#: Fewest ribbon synapses drawn for a terminal to count as drawn. In RC1 most whole rod bipolar cells have under 10
#: ribbons drawn or 20 to 43, with few between; the how-to page shows how the median divergence moves as this changes.
MIN_RIBBONS = 20
RIBBON = "Ribbon Synapse"
ORDER = ["fragment", "off the edge", "terminal not drawn", "terminal not linked", "complete"]


# [cells]
def terminals(pre: str, post: str, min_sections: int = MIN_SECTIONS, min_ribbons: int = MIN_RIBBONS,
              min_linked: float = MIN_LINKED) -> pd.DataFrame:
    """One row per cell of class ``pre`` with a contact: ribbons drawn and linked, inputs, span, divergence, status."""
    links, children = matrix_links(min_cells=1)  # min_cells=1: every label is its own class
    own = children[children["Class"] == pre]
    own = own.assign(Cell=own["Cell"].astype(int))  # cell IDs as whole numbers in the output
    if own.empty:
        raise ValueError(f"no cell labelled {pre!r} has a contact; labels must match exactly, including case and spaces")
    ribbons = own[own["Type"] == RIBBON].groupby("Cell")["Counted"].agg(["size", "sum"])
    inputs = own[own["Type"] == POST].groupby("Cell")["Counted"].agg(["size", "sum"])
    cells = pd.DataFrame(index=pd.Index(sorted(set(own["Cell"])), name="Cell"))
    cells["Ribbons"] = ribbons["size"].reindex(cells.index, fill_value=0)
    cells["Linked %"] = (100 * ribbons["sum"] / ribbons["size"]).round().reindex(cells.index)
    cells["Inputs"] = inputs["size"].reindex(cells.index, fill_value=0)
    cells["Inputs linked %"] = (100 * inputs["sum"] / inputs["size"]).round().reindex(cells.index)

    extent = tracing_extent(cells.index.tolist())
    cells["Sections"] = (extent["MaxZ"] - extent["MinZ"] + 1).reindex(cells.index, fill_value=0)
    cells["OffEdge"] = extent["OffEdge"].reindex(cells.index, fill_value=0)

    onto = links[(links["Kind"] == "chemical") & (links["PreClass"] == pre) & (links["PostClass"] == post)]
    if onto.empty:
        raise ValueError(f"no linked synapse from a cell labelled {pre!r} onto one labelled {post!r}; "
                         "labels must match exactly, including case and spaces")
    onto = onto.assign(PreCell=onto["PreCell"].astype(int))
    cells["Divergence"] = onto.groupby("PreCell")["PostCell"].nunique().reindex(cells.index, fill_value=0)
    cells["Synapses"] = onto.groupby("PreCell").size().reindex(cells.index, fill_value=0)

    status = pd.Series("complete", index=cells.index)
    status[cells["Linked %"].fillna(0) < min_linked] = "terminal not linked"
    status[cells["Ribbons"] < min_ribbons] = "terminal not drawn"
    status[cells["OffEdge"] > 0] = "off the edge"
    status[cells["Sections"] < min_sections] = "fragment"
    cells["Status"] = pd.Categorical(status, ORDER, ordered=True)
    return cells
# [/cells]


def summary(values: pd.Series) -> dict:
    return {"Cells": len(values), "Median": values.median(),
            "IQR": f"{values.quantile(0.25):g}-{values.quantile(0.75):g}" if len(values) else "",
            "Max": values.max()}


# [rules]
def rules(cells: pd.DataFrame, min_sections: int, min_ribbons: int, min_linked: float) -> pd.DataFrame:
    """Divergence of the cells each cumulative rule keeps, and the share of the pathway's synapses they carry."""
    whole = (cells["Sections"] >= min_sections) & (cells["OffEdge"] == 0)
    drawn = whole & (cells["Ribbons"] >= min_ribbons)
    linked = drawn & (cells["Linked %"] >= min_linked)
    kept = {"every cell with a contact": pd.Series(True, index=cells.index),
            f"spans >= {min_sections} sections, nothing off the edge": whole,
            f"... and >= {min_ribbons} ribbons drawn": drawn,
            f"... and >= {min_linked:g}% of them linked": linked}
    total = cells["Synapses"].sum()
    rows = []
    for rule, keep in kept.items():
        rows.append({"Rule": rule, **summary(cells.loc[keep, "Divergence"]),
                     "Median ribbons": cells.loc[keep, "Ribbons"].median(),
                     "Pathway synapses %": round(100 * cells.loc[keep, "Synapses"].sum() / total)})
    return pd.DataFrame(rows).set_index("Rule")


def sweep(cells: pd.DataFrame, min_sections: int) -> pd.DataFrame:
    """Divergence of whole cells with at least n ribbons drawn, for every n from 0 to the largest count."""
    whole = cells[(cells["Sections"] >= min_sections) & (cells["OffEdge"] == 0)]
    rows = []
    for n in range(0, int(whole["Ribbons"].max()) + 1):
        values = whole.loc[whole["Ribbons"] >= n, "Divergence"]
        rows.append({"Min ribbons": n, "Cells": len(values), "Median": values.median(),
                     "Q1": values.quantile(0.25), "Q3": values.quantile(0.75)})
    return pd.DataFrame(rows)
# [/rules]


def draw(cells: pd.DataFrame, swept: pd.DataFrame, names: tuple[str, str], min_ribbons: int, min_linked: float,
         path: Path) -> None:
    """Top: ribbons drawn against the share linked, one point per cell by status. Middle: median divergence (and
    IQR) of whole cells against the ribbon cut. Bottom: whole cells kept against the ribbon cut."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt
    import numpy as np

    pre, post = names
    styles = {"fragment": dict(marker="o", facecolors="none", edgecolors="#777777"),
              "off the edge": dict(marker="x", color="#777777"),
              "terminal not drawn": dict(marker="v", color="#56B4E9", edgecolors="black", linewidths=0.4),
              "terminal not linked": dict(marker="o", color="#0072B2", edgecolors="black", linewidths=0.4),
              "complete": dict(marker="s", color="#D55E00", edgecolors="black", linewidths=0.4)}
    rng = np.random.default_rng(1)
    fig, axes = plt.subplots(3, 1, figsize=(8, 12.5), gridspec_kw={"height_ratios": [1.4, 1, 0.7]})
    ax = axes[0]
    for status, style in styles.items():
        kept = cells[cells["Status"] == status]
        x = kept["Ribbons"] + rng.uniform(-0.3, 0.3, len(kept))  # counts are whole numbers; spread ties apart
        ax.scatter(x, kept["Linked %"].fillna(0), s=42, alpha=0.85, label=f"{status} ({len(kept)})", **style)
    ax.axvline(min_ribbons - 0.5, color="black", ls=":", lw=1.2)
    ax.axhline(min_linked, color="black", ls=":", lw=1.2)
    ax.set_xlabel(f"ribbon synapses drawn on the {pre} cell")
    ax.set_ylabel("ribbons linked (%)")
    ax.set_ylim(-5, 105)
    ax.legend(frameon=False, fontsize=11, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)

    ax = axes[1]
    ax.fill_between(swept["Min ribbons"], swept["Q1"], swept["Q3"], step="mid", color="#999999", alpha=0.35,
                    label="interquartile range")
    ax.step(swept["Min ribbons"], swept["Median"], where="mid", color="black", lw=2, label="median")
    ax.axvline(min_ribbons, color="black", ls=":", lw=1.2)
    ax.set_ylabel(f"{post} cells reached\nby one {pre} cell")
    ax.legend(frameon=False, fontsize=11, loc="upper left")

    ax = axes[2]
    ax.step(swept["Min ribbons"], swept["Cells"], where="mid", color="#0072B2", lw=2)
    ax.axvline(min_ribbons, color="black", ls=":", lw=1.2)
    ax.set_ylim(bottom=0)
    ax.set_ylabel("whole cells kept")
    ax.set_xlabel("fewest ribbons drawn for a whole cell to be kept")
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--pre", default="RodBC", help="presynaptic class label (default RodBC)")
    parser.add_argument("--post", default="GAC Aii", help='postsynaptic class label (default "GAC Aii")')
    parser.add_argument("--min-ribbons", type=int, default=MIN_RIBBONS,
                        help=f"fewest ribbons drawn for a terminal to count as drawn (default {MIN_RIBBONS})")
    parser.add_argument("--min-linked", type=float, default=MIN_LINKED,
                        help=f"linked share of the ribbons, in %% (default {MIN_LINKED})")
    parser.add_argument("--min-sections", type=int, default=MIN_SECTIONS,
                        help=f"fewest sections a cell spans not to be a fragment (default {MIN_SECTIONS})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the cells and the sweep")
    args = parser.parse_args()
    try:
        cells = terminals(args.pre, args.post, args.min_sections, args.min_ribbons, args.min_linked)
    except ValueError as error:
        parser.error(str(error))
    table = rules(cells, args.min_sections, args.min_ribbons, args.min_linked)
    swept = sweep(cells, args.min_sections)
    stem = f"rc1_{label_stem(args.pre)}"
    args.out.mkdir(parents=True, exist_ok=True)
    cells.to_csv(args.out / f"{stem}_terminals.csv")
    table.to_csv(args.out / f"{stem}_terminal_rules.csv")
    swept.to_csv(args.out / f"{stem}_terminal_sweep.csv", index=False)
    with pd.option_context("display.width", 200, "display.max_columns", 10):
        print(cells["Status"].value_counts(sort=False).to_string())
        print(table.to_string())
    print(f"wrote {stem}_terminals.csv, {stem}_terminal_rules.csv and {stem}_terminal_sweep.csv in {args.out}")
    if args.figure:
        draw(cells, swept, (args.pre, args.post), args.min_ribbons, args.min_linked, args.out / f"{stem}_terminals.png")
        print(f"wrote {stem}_terminals.png")


if __name__ == "__main__":
    main()
