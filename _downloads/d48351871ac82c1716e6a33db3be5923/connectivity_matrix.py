"""Build RC1's class-by-class connectivity matrices from linked contacts, with how many contacts are linked.

Reads Viking's public, read-only OData service for RC1; no account is needed. A contact counts only when it is
linked: a structure link joins the presynaptic structure on one cell to the postsynaptic structure on another, or a
gap junction to the gap junction on the partner. An unlinked contact has no known partner and is not counted; the
coverage table says, for each class, what share of its contacts are linked, so you can see which rows and columns
rest on few links. Every number comes from the service when the script runs.

Usage::

    python connectivity_matrix.py --min-cells 15 --out . --figure

writes ``rc1_chemical_matrix.csv`` (presynaptic class by row, postsynaptic class by column, links in each cell),
``rc1_gap_junction_matrix.csv`` (symmetric), ``rc1_class_coverage.csv`` and ``rc1_matrix_links.csv`` (one row per
link counted), and with ``--figure`` ``rc1_chemical_matrix.png``. Needs ``requests`` and ``pandas`` (``numpy`` and
``matplotlib`` too for ``--figure``) and ``compare_cell_class.py`` and ``partner_classes.py`` in the same folder.
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from compare_cell_class import doubtful, get_all
from partner_classes import structure_types

#: Presynaptic structure types, by their RC1 names; the postsynaptic side of a chemical synapse is ``POST``.
PRE = ["Ribbon Synapse", "Conventional", "BC Conventional Synapse"]
POST = "Postsynapse"
GAP = "Gap Junction"
NO_LABEL = "(no label)"
OTHER = "(other labels)"


# [classes]
def cell_classes(structures: pd.DataFrame, min_cells: int) -> pd.Series:
    """The class of every cell: its label if at least ``min_cells`` cells carry it, else a catch-all.

    A doubtful label (``GC?``) is no class: such a cell is unlabelled, like one with no label.
    """
    cells = structures[structures["Type"] == "Cell"]
    label = cells["Label"].fillna("").str.strip()
    label = label.where(~label.isin(["", "NULL"]), NO_LABEL)  # empty and the text NULL both mean "not classified"
    label = label.where(~label.map(doubtful), NO_LABEL)
    counts = label.value_counts()
    return label.where(label.map(counts) >= min_cells, OTHER).where(label != NO_LABEL, NO_LABEL)
# [/classes]


# [links]
def matrix_links(min_cells: int = 15, fetch=get_all) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Every link between contacts on two different cells, oriented pre to post, with both cells' classes.

    Returns ``(links, children)``: ``children`` is every contact structure on a cell, with its class, whether a
    counted link touches it (``Counted``) and whether it is a gap junction linked to one on its own cell
    (``SelfLinked``; such self links are never in ``links``). A chemical synapse is a link between a ``PRE`` type and ``POST``, oriented by the types
    (not by the link's source and target, which a few links have the wrong way round); a gap junction is a link
    between two ``GAP`` structures. ``fetch`` reads one OData query (default: the live service); pass a saved
    snapshot's reader from ``odata_snapshot.py`` to rebuild the same numbers offline.
    """
    types = structure_types(fetch)
    structures = pd.DataFrame(fetch("Structures", {"$select": "ID,ParentID,TypeID,Label"}),
                              columns=["ID", "ParentID", "TypeID", "Label"]).set_index("ID")
    structures["Type"] = structures["TypeID"].map(types)
    classes = cell_classes(structures, min_cells)
    children = structures[structures["ParentID"].isin(classes.index)
                          & structures["Type"].isin(PRE + [POST, GAP])][["ParentID", "Type"]]
    children = children.rename(columns={"ParentID": "Cell"})
    children["Class"] = children["Cell"].map(classes)
    raw = pd.DataFrame(fetch("StructureLinks", {"$select": "SourceID,TargetID"}), columns=["SourceID", "TargetID"])
    raw = raw[raw["SourceID"].isin(children.index) & raw["TargetID"].isin(children.index)]
    a, b = children.loc[raw["SourceID"]].reset_index(), children.loc[raw["TargetID"]].reset_index()
    pre_first = a["Type"].isin(PRE) & (b["Type"] == POST)
    post_first = (a["Type"] == POST) & b["Type"].isin(PRE)
    gap = (a["Type"] == GAP) & (b["Type"] == GAP)
    pre, post = a.where(~post_first, b), b.where(~post_first, a)  # put the presynaptic end first
    links = pd.DataFrame({"Kind": "chemical", "Contact": pre["Type"],
                          "PreChild": pre["ID"], "PreCell": pre["Cell"], "PreClass": pre["Class"],
                          "PostChild": post["ID"], "PostCell": post["Cell"], "PostClass": post["Class"]})
    links.loc[gap.to_numpy(), "Kind"] = "gap junction"
    links = links[(pre_first | post_first | gap).to_numpy()]
    same_cell = links["PreCell"] == links["PostCell"]
    self_gap = links[same_cell & (links["Kind"] == "gap junction")]
    links = links[~same_cell]  # a contact between a cell and itself is not a connection
    counted = set(links["PreChild"]) | set(links["PostChild"])
    children["Counted"] = children.index.isin(counted)
    # A gap junction linked to another gap junction on its own cell (e.g. a keyhole) is a self gap junction.
    children["SelfLinked"] = children.index.isin(set(self_gap["PreChild"]) | set(self_gap["PostChild"]))
    return links.reset_index(drop=True), children
# [/links]


# [matrix]
def matrices(links: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Links per class pair: chemical (pre by row, post by column) and gap junctions (symmetric, both ways)."""
    chemical = links[links["Kind"] == "chemical"]
    chem = chemical.groupby(["PreClass", "PostClass"]).size().unstack(fill_value=0)
    gaps = links[links["Kind"] == "gap junction"]
    both_ways = pd.concat([gaps[["PreClass", "PostClass"]],
                           gaps[["PostClass", "PreClass"]].set_axis(["PreClass", "PostClass"], axis=1)])
    gap = both_ways.groupby(["PreClass", "PostClass"]).size().unstack(fill_value=0)
    order = class_order(set(chem.index) | set(chem.columns) | set(gap.index))
    return chem.reindex(index=order, columns=order, fill_value=0), gap.reindex(index=order, columns=order, fill_value=0)
# [/matrix]


# [coverage]
def coverage(children: pd.DataFrame) -> pd.DataFrame:
    """Per class: cells, and for outputs, inputs and gap junctions how many contacts there are and the share counted.

    Self gap junctions (linked to a gap junction on the same cell, e.g. a keyhole) are counted in
    ``Self gap junctions`` and left out of ``Gap junctions Contacts`` and ``Gap junctions Linked %``: they are neither
    coupling nor an unlinked contact (as in ``gap_junction_network.py``).
    """
    kind = children["Type"].map(lambda t: "Outputs" if t in PRE else ("Inputs" if t == POST else "Gap junctions"))
    own = children[~children["SelfLinked"]]
    grouped = own.assign(Kind=kind).groupby(["Class", "Kind"])["Counted"]
    table = pd.DataFrame({"Contacts": grouped.size(), "Linked %": (100 * grouped.mean()).round()}).unstack()
    table.columns = [f"{kind} {what}" for what, kind in table.columns]
    table.insert(0, "Cells with contacts", children.groupby("Class")["Cell"].nunique())
    columns = [f"{k} {w}" for k in ("Outputs", "Inputs", "Gap junctions") for w in ("Contacts", "Linked %")]
    table = table.reindex(index=class_order(set(children["Class"])), columns=["Cells with contacts"] + columns)
    table["Self gap junctions"] = children.groupby("Class")["SelfLinked"].sum().reindex(table.index).fillna(0)
    for column in ("Outputs Contacts", "Inputs Contacts", "Gap junctions Contacts", "Self gap junctions"):
        table[column] = table[column].fillna(0).astype(int)
    return table
# [/coverage]


def class_order(names: set[str]) -> list[str]:
    """Classes alphabetically, ignoring case, with the catch-alls last."""
    return sorted(names - {NO_LABEL, OTHER}, key=str.lower) + [name for name in (OTHER, NO_LABEL) if name in names]


def draw(chem: pd.DataFrame, cover: pd.DataFrame, path: Path) -> None:
    """The chemical matrix as a heat map (log colour scale), with the outputs' and inputs' linked share beside it."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.colors import ListedColormap, LogNorm

    n = len(chem)
    fig = plt.figure(figsize=(10.5, 10.5))
    grid = fig.add_gridspec(2, 2, width_ratios=[n, 4.5], height_ratios=[n, 4.5], wspace=0.04, hspace=0.04)
    ax = fig.add_subplot(grid[0, 0])
    right = fig.add_subplot(grid[0, 1], sharey=ax)
    below = fig.add_subplot(grid[1, 0], sharex=ax)
    values = chem.to_numpy().astype(float)
    # One hue, light to dark; the lightest 20 % of Blues is too close to the white "no links" background.
    blues = ListedColormap(plt.get_cmap("Blues")(np.linspace(0.2, 1.0, 256)))
    image = ax.imshow(np.where(values > 0, values, np.nan), cmap=blues,
                      norm=LogNorm(vmin=1, vmax=max(values.max(), 10)), aspect="auto")
    ax.set_facecolor("white")
    for i in range(n):
        for j in range(n):
            if values[i, j] > 0:
                light = image.norm(values[i, j]) > 0.55
                ax.text(j, i, int(values[i, j]), ha="center", va="center", fontsize=6,
                        color="white" if light else "black")
    ax.set_yticks(range(n), chem.index, fontsize=8)
    ax.set_ylabel("presynaptic class (ribbon and conventional synapses)")
    ax.xaxis.set_ticks_position("top")
    ax.xaxis.set_label_position("top")
    ax.set_xticks(range(n), chem.columns, rotation=90, fontsize=8)
    ax.set_xlabel("postsynaptic class")
    linked_out = cover["Outputs Linked %"].reindex(chem.index)
    right.barh(range(n), linked_out, color="#6b6b6b", height=0.7)
    right.set_xlim(0, 100)
    right.set_xlabel("outputs linked (%)", fontsize=8)
    right.tick_params(labelleft=False, labelsize=7)
    linked_in = cover["Inputs Linked %"].reindex(chem.columns)
    below.bar(range(n), linked_in, color="#6b6b6b", width=0.7)
    below.set_ylim(100, 0)
    below.set_ylabel("inputs\nlinked (%)", fontsize=8)
    below.tick_params(labelbottom=False, labelsize=7)
    for side in (right, below):
        side.spines[["top", "right"]].set_visible(False)
    bar = fig.colorbar(image, ax=[right], location="right", shrink=0.6, pad=0.15)
    bar.set_label("links (log scale; blank = none)", fontsize=8)
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--min-cells", type=int, default=15,
                        help="a label needs this many cells to get its own row (default 15)")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the chemical matrix (needs matplotlib)")
    args = parser.parse_args()
    links, children = matrix_links(args.min_cells)
    chem, gap = matrices(links)
    cover = coverage(children)
    with pd.option_context("display.width", 220, "display.max_columns", 30, "display.max_rows", 100):
        print("Contacts per class, and the share linked to a partner on another cell:")
        print(cover)
        print(f"\nCounted links: {(links['Kind'] == 'chemical').sum()} chemical, "
              f"{(links['Kind'] == 'gap junction').sum()} gap junction")
    args.out.mkdir(parents=True, exist_ok=True)
    chem.to_csv(args.out / "rc1_chemical_matrix.csv")
    gap.to_csv(args.out / "rc1_gap_junction_matrix.csv")
    cover.to_csv(args.out / "rc1_class_coverage.csv")
    links.to_csv(args.out / "rc1_matrix_links.csv", index=False)
    print(f"wrote rc1_chemical_matrix.csv, rc1_gap_junction_matrix.csv, rc1_class_coverage.csv and "
          f"rc1_matrix_links.csv in {args.out}")
    if args.figure:
        draw(chem, cover, args.out / "rc1_chemical_matrix.png")
        print(f"wrote {args.out / 'rc1_chemical_matrix.png'}")


if __name__ == "__main__":
    main()
