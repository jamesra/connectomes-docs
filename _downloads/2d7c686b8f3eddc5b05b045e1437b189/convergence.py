"""Measure convergence and divergence of a synaptic pathway in RC1, e.g. rod bipolar cells onto AII amacrine cells.

Reads Viking's public, read-only OData service for RC1; no account is needed. **Convergence** is, for each cell of
the postsynaptic class, how many different cells of the presynaptic class make a linked synapse onto it.
**Divergence** is, for each cell of the presynaptic class, how many different cells of the postsynaptic class it
makes a linked synapse onto. Only linked synapses count, as in ``connectivity_matrix.py``: a synapse with no structure
link has no known partner.

Because unlinked synapses and partly traced cells can only lower these numbers, the script reports each cell's
controls beside its count and gives class estimates under rules that use those controls, not the count itself:

* ``Linked %``: the share of the cell's inputs (postsynaptic sites) or outputs (presynaptic structures of the
  pathway's types) that are linked to a partner on any cell.
* ``OffEdge``: locations marked as leaving the volume or the traced area.
* ``Sections``: how many sections the cell spans. A cell spanning fewer than ``--min-sections`` is a fragment.
* ``Fragment partners``: partners that are fragments; two fragments of one real cell count as two partners.

Usage::

    python convergence.py --pre RodBC --post "GAC Aii" --out . --figure

writes ``rc1_convergence_<pre>_<post>_post.csv`` (one row per postsynaptic cell), ``..._pre.csv`` (one row per
presynaptic cell), ``..._pairs.csv`` (one row per connected pair, with its synapse count) and ``..._rules.csv`` (the
class estimates) and, with ``--figure``, ``..._linked.png``. A class name ending in ``*`` matches every label that
starts with it. Needs ``requests`` and ``pandas`` (``numpy`` and ``matplotlib`` too for ``--figure``) and
``compare_cell_class.py``, ``partner_classes.py``, ``connectivity_matrix.py`` and ``motifs.py`` in the same folder.
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd

from compare_cell_class import get_all, tracing_extent
from connectivity_matrix import POST, PRE, matrix_links
from motifs import matches

#: Default share of a cell's inputs (or outputs) that must be linked for the "well linked" rule, in %.
MIN_LINKED = 70
#: Default fewest sections a cell must span not to count as a fragment. In RC1, rod bipolar and AII amacrine cells
#: traced from soma to terminal span over 200 sections; their fragments span under 100 (see the how-to page).
MIN_SECTIONS = 100


# [counts]
def pathway(pre: str, post: str, min_sections: int = MIN_SECTIONS, fetch=get_all) -> dict[str, pd.DataFrame]:
    """Per-cell convergence and divergence of the linked synapses ``pre -> post``, with each cell's controls.

    Returns ``post`` (one row per postsynaptic-class cell with a postsynaptic site), ``pre`` (one row per
    presynaptic-class cell with an output structure) and ``pairs`` (one row per connected cell pair).
    """
    links, children = matrix_links(min_cells=1, fetch=fetch)  # min_cells=1: every label is its own class
    chemical = links[(links["Kind"] == "chemical") & matches(links["PreClass"], pre) & matches(links["PostClass"], post)]
    if chemical.empty:
        raise ValueError(f"no linked synapse from a cell labelled {pre!r} onto one labelled {post!r}; "
                         "labels must match exactly, including case and spaces")
    pre_types = sorted(set(chemical["Contact"]))  # e.g. Ribbon Synapse for a bipolar cell
    pairs = chemical.groupby(["PreCell", "PostCell"]).size().rename("Synapses").reset_index()

    inputs = children[matches(children["Class"], post) & (children["Type"] == POST)]
    outputs = children[matches(children["Class"], pre) & children["Type"].isin(pre_types)]
    post_cells = inputs.groupby("Cell")["Counted"].agg(Inputs="size", Linked="sum")
    pre_cells = outputs.groupby("Cell")["Counted"].agg(Outputs="size", Linked="sum")
    for table in (post_cells, pre_cells):
        table["Linked %"] = (100 * table["Linked"] / table.iloc[:, 0]).round()

    extent = tracing_extent(sorted(set(post_cells.index) | set(pre_cells.index)), fetch=fetch)
    sections = extent["MaxZ"] - extent["MinZ"] + 1
    pairs["PreFragment"] = pairs["PreCell"].map(sections).fillna(0) < min_sections
    pairs["PostFragment"] = pairs["PostCell"].map(sections).fillna(0) < min_sections

    post_cells["Convergence"] = pairs.groupby("PostCell").size().reindex(post_cells.index, fill_value=0)
    post_cells["Fragment partners"] = (pairs[pairs["PreFragment"]].groupby("PostCell").size()
                                           .reindex(post_cells.index, fill_value=0))
    post_cells["Synapses"] = pairs.groupby("PostCell")["Synapses"].sum().reindex(post_cells.index, fill_value=0)
    pre_cells["Divergence"] = pairs.groupby("PreCell").size().reindex(pre_cells.index, fill_value=0)
    pre_cells["Fragment partners"] = (pairs[pairs["PostFragment"]].groupby("PreCell").size()
                                          .reindex(pre_cells.index, fill_value=0))
    pre_cells["Synapses"] = pairs.groupby("PreCell")["Synapses"].sum().reindex(pre_cells.index, fill_value=0)
    for table in (post_cells, pre_cells):
        table["Sections"] = sections.reindex(table.index, fill_value=0)
        table["OffEdge"] = extent["OffEdge"].reindex(table.index, fill_value=0)
    return {"post": post_cells.drop(columns="Linked"), "pre": pre_cells.drop(columns="Linked"), "pairs": pairs}
# [/counts]


# [rules]
def estimates(cells: pd.DataFrame, measure: str, min_linked: float, min_sections: int) -> pd.DataFrame:
    """Class estimates of ``measure`` (one value per cell) under inclusion rules that do not look at ``measure``."""
    whole = (cells["Sections"] >= min_sections) & (cells["OffEdge"] == 0)
    rules = {
        "every cell with a contact of this kind": cells,
        f"spans >= {min_sections} sections, nothing off the edge": cells[whole],
        f"... and >= {min_linked:g}% of these contacts linked": cells[whole & (cells["Linked %"] >= min_linked)],
    }
    rows = []
    for rule, kept in rules.items():
        values = kept[measure]
        connected = values[values > 0]
        rows.append({"Rule": rule, "Cells": len(kept), "Connected": len(connected),
                     "Median": values.median(), "IQR": f"{values.quantile(0.25):g}-{values.quantile(0.75):g}",
                     "Max": values.max(), "Median of connected": connected.median()})
    return pd.DataFrame(rows).set_index("Rule")
# [/rules]


def draw(post: pd.DataFrame, pre: pd.DataFrame, names: tuple[str, str], min_linked: float, min_sections: int,
         path: Path) -> None:
    """Convergence and divergence per cell against the linked share of that cell's contacts, one panel above the other."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 12
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.ticker import MaxNLocator

    rng = np.random.default_rng(0)
    fig, axes = plt.subplots(2, 1, figsize=(7.5, 9.5))
    panels = [(post, "Convergence", f"{names[0]} cells onto one {names[1]} cell", "inputs"),
              (pre, "Divergence", f"{names[1]} cells reached by one {names[0]} cell", "outputs")]
    for ax, (cells, measure, ylabel, contacts) in zip(axes, panels):
        whole = (cells["Sections"] >= min_sections) & (cells["OffEdge"] == 0)
        jitter = rng.uniform(-0.15, 0.15, len(cells))
        y = cells[measure] + jitter
        ax.scatter(cells.loc[~whole, "Linked %"], y[~whole], s=30, facecolors="none", edgecolors="#555555",
                   label=f"fragment (< {min_sections} sections) or off the edge")
        ax.scatter(cells.loc[whole, "Linked %"], y[whole], s=30, marker="s", color="#D55E00",
                   label=f"spans >= {min_sections} sections, nothing off the edge")
        ax.axvline(min_linked, color="#000000", linestyle=":", linewidth=1.5)
        ax.set_xlim(-3, 103)
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_xlabel(f"{contacts} of the cell linked to a partner (%)")
        ax.set_ylabel(ylabel)
        ax.set_title(f"{measure}: one point per cell", loc="left", fontsize=12)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False, fontsize=10, loc="upper left")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--pre", required=True, help="presynaptic class label, e.g. RodBC")
    parser.add_argument("--post", required=True, help='postsynaptic class label, e.g. "GAC Aii"')
    parser.add_argument("--min-linked", type=float, default=MIN_LINKED,
                        help=f"linked share (%%) a cell needs in the last rule (default {MIN_LINKED})")
    parser.add_argument("--min-sections", type=int, default=MIN_SECTIONS,
                        help=f"fewest sections a cell spans not to be a fragment (default {MIN_SECTIONS})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the counts against the linked share")
    args = parser.parse_args()
    result = pathway(args.pre, args.post, args.min_sections)
    post, pre, pairs = result["post"], result["pre"], result["pairs"]
    rules = pd.concat({"Convergence": estimates(post, "Convergence", args.min_linked, args.min_sections),
                       "Divergence": estimates(pre, "Divergence", args.min_linked, args.min_sections)})
    stem = "rc1_convergence_" + "_".join(re.sub(r"\W", "", name) for name in (args.pre, args.post))
    args.out.mkdir(parents=True, exist_ok=True)
    post.to_csv(args.out / f"{stem}_post.csv")
    pre.to_csv(args.out / f"{stem}_pre.csv")
    pairs.to_csv(args.out / f"{stem}_pairs.csv", index=False)
    rules.to_csv(args.out / f"{stem}_rules.csv")
    print(f"{args.pre} -> {args.post}: {len(pairs)} connected cell pairs, {pairs['Synapses'].sum()} linked synapses; "
          f"synapses per pair: median {pairs['Synapses'].median():g}, max {pairs['Synapses'].max()}")
    print(f"Pairs with a fragment (< {args.min_sections} sections) on either side: "
          f"{(pairs['PreFragment'] | pairs['PostFragment']).sum()}")
    with pd.option_context("display.width", 200, "display.max_columns", 10):
        print(rules.to_string())
    print(f"wrote {stem}_post.csv, _pre.csv, _pairs.csv and _rules.csv in {args.out}")
    if args.figure:
        draw(post, pre, (args.pre, args.post), args.min_linked, args.min_sections, args.out / f"{stem}_linked.png")
        print(f"wrote {args.out / (stem + '_linked.png')}")


if __name__ == "__main__":
    main()
