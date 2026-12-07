"""Count, per cell and per class, the synapses and gap junctions whose two halves are on the same cell.

Reads Viking's public, read-only OData service for RC1; no account is needed. A chemical synapse is drawn as a
presynaptic half (``Ribbon Synapse``, ``Conventional``, ``BC Conventional Synapse``) on one cell and a ``Postsynapse``
half on the other, joined by a structure link; a gap junction as a ``Gap Junction`` half on each cell. When both
linked halves have the same parent cell, the link is a same-cell contact: for a chemical synapse a possible autapse or
a tracing error, for a gap junction a keyhole, sister branches or a tracing error. ``connectivity_matrix.py`` leaves
these links out of the matrices; this script counts them.

Per cell (one row per cell with at least one chemical or gap junction half):

* ``ChemHalves``: presynaptic and postsynaptic halves on the cell, each structure once;
* ``ChemSame``: of those, halves in a chemical link whose other half is on the same cell (one link adds two);
* ``GapHalves`` and ``GapSame``: the same for gap junction halves (``GapSame`` is ``SelfGJ`` in
  ``gap_junction_network.py`` and ``Self gap junctions`` in the connectivity matrix's coverage table);
* ``ChemSame %`` and ``GapSame %``: the shares;
* ``OtherSame``: halves in a same-cell link between two contact types that are neither a chemical synapse nor a gap
  junction (e.g. a postsynaptic half linked to a postsynaptic half); a wrong type, listed on the audit page.

It reads no positions, so a refresh of the volume positions does not change it.

Usage::

    python same_cell_contacts.py --min-cells 15 --out . --figure

writes ``rc1_same_cell_contacts.csv`` (one row per cell) and ``rc1_same_cell_by_class.csv`` (one row per class and
kind), and with ``--figure`` ``rc1_same_cell_contacts.png``: the per-cell share of same-cell halves for the classes
named by ``--plot`` (default: the RC1 example classes). Needs ``requests`` and ``pandas`` (``numpy`` and
``matplotlib`` too for ``--figure``), and ``connectivity_matrix.py``, ``partner_classes.py`` and
``compare_cell_class.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import get_all
from connectivity_matrix import GAP, POST, PRE, cell_classes
from partner_classes import structure_types

#: A cell's share is shown and summarised only when it has at least this many halves of the kind.
MIN_HALVES = 10
#: Classes drawn by ``--figure`` unless ``--plot`` names others (RC1 labels).
PLOT_CLASSES = ["CBb4w", "CBb4", "CBb5", "CBb3n", "CBb3", "GAC Aii", "CBb6"]


# [cells]
def same_cell_contacts(min_cells: int = 15, fetch=get_all) -> pd.DataFrame:
    """One row per cell with contact halves: its class, and how many of its halves are linked to its own halves."""
    types = structure_types(fetch)
    structures = pd.DataFrame(fetch("Structures", {"$select": "ID,ParentID,TypeID,Label"}),
                              columns=["ID", "ParentID", "TypeID", "Label"]).set_index("ID")
    structures["Type"] = structures["TypeID"].map(types)
    classes = cell_classes(structures, min_cells)
    halves = structures[structures["ParentID"].isin(classes.index)
                        & structures["Type"].isin(PRE + [POST, GAP])][["ParentID", "Type"]]
    halves = halves.rename(columns={"ParentID": "Cell"}).astype({"Cell": int})
    raw = pd.DataFrame(fetch("StructureLinks", {"$select": "SourceID,TargetID"}), columns=["SourceID", "TargetID"])
    raw = raw[raw["SourceID"].isin(halves.index) & raw["TargetID"].isin(halves.index)]
    a, b = halves.loc[raw["SourceID"]].reset_index(), halves.loc[raw["TargetID"]].reset_index()
    same = (a["Cell"] == b["Cell"]).to_numpy()
    chemical = ((a["Type"].isin(PRE) & (b["Type"] == POST)) | ((a["Type"] == POST) & b["Type"].isin(PRE))).to_numpy()
    gap = ((a["Type"] == GAP) & (b["Type"] == GAP)).to_numpy()

    def ids(mask: np.ndarray) -> set[int]:
        return set(a.loc[mask, "ID"]) | set(b.loc[mask, "ID"])

    halves["ChemSame"] = halves.index.isin(ids(same & chemical))
    halves["GapSame"] = halves.index.isin(ids(same & gap))
    halves["OtherSame"] = halves.index.isin(ids(same & ~chemical & ~gap))
    is_gap = halves["Type"] == GAP
    cells = pd.DataFrame({
        "ChemHalves": (~is_gap).groupby(halves["Cell"]).sum(),
        "ChemSame": (halves["ChemSame"] & ~is_gap).groupby(halves["Cell"]).sum(),
        "GapHalves": is_gap.groupby(halves["Cell"]).sum(),
        "GapSame": (halves["GapSame"] & is_gap).groupby(halves["Cell"]).sum(),
        "OtherSame": halves["OtherSame"].groupby(halves["Cell"]).sum()}).astype(int)
    cells.insert(0, "Class", classes.reindex(cells.index))
    for kind in ("Chem", "Gap"):
        cells[f"{kind}Same %"] = (100 * cells[f"{kind}Same"] / cells[f"{kind}Halves"]).round(2)
    cells.index.name = "Cell"
    return cells.reset_index()
# [/cells]


# [classes]
def per_class(cells: pd.DataFrame, kind: str = "Chem") -> pd.DataFrame:
    """One row per class for ``kind`` (``Chem`` or ``Gap``): halves, same-cell halves, pooled share, cells with any,
    and the median of the per-cell shares over cells with at least ``MIN_HALVES`` halves."""
    rows = []
    for cls, c in cells[cells[f"{kind}Halves"] > 0].groupby("Class"):
        enough = c[c[f"{kind}Halves"] >= MIN_HALVES]
        rows.append({"Class": cls, "Cells": len(c), "Halves": c[f"{kind}Halves"].sum(),
                     "Same-cell halves": c[f"{kind}Same"].sum(),
                     "Pooled %": round(100 * c[f"{kind}Same"].sum() / c[f"{kind}Halves"].sum(), 2),
                     "Cells with any": int((c[f"{kind}Same"] > 0).sum()),
                     f"Cells with {MIN_HALVES}+ halves": len(enough),
                     "Median cell %": round(enough[f"{kind}Same %"].median(), 2) if len(enough) else None})
    return pd.DataFrame(rows).set_index("Class").sort_values("Pooled %", ascending=False)
# [/classes]


def draw(cells: pd.DataFrame, classes: list[str], path: Path) -> None:
    """Per-cell share of same-cell halves, chemical (top) and gap junction (bottom), one column per class, each
    class with its own colour and marker; a black bar marks the median of the cells, a dashed bar the pooled share."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    # Okabe-Ito colours, each class also with its own marker so colour never carries the meaning alone
    colours = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9", "#D55E00", "#000000"]
    markers = ["o", "s", "^", "D", "v", "P", "X"]
    rng = np.random.default_rng(1)
    fig, axes = plt.subplots(2, 1, figsize=(9, 9.5))
    titles = {"Chem": "Chemical synapse halves linked to the same cell",
              "Gap": "Gap junction halves linked to the same cell"}
    for ax, kind in zip(axes, ("Chem", "Gap")):
        ticks = []
        for i, cls in enumerate(classes):
            c = cells[(cells["Class"] == cls) & (cells[f"{kind}Halves"] >= MIN_HALVES)]
            ticks.append(f"{cls}\n{len(c)} cells")
            if c.empty:
                continue
            x = i + rng.uniform(-0.2, 0.2, len(c))
            ax.scatter(x, c[f"{kind}Same %"], s=40, marker=markers[i % 7], facecolors="none",
                       edgecolors=colours[i % 7], linewidths=1.4)
            pooled = 100 * c[f"{kind}Same"].sum() / c[f"{kind}Halves"].sum()
            ax.hlines(c[f"{kind}Same %"].median(), i - 0.34, i + 0.34, color="black", linewidth=2.5,
                      label="median of cells" if i == 0 else None)
            ax.hlines(pooled, i - 0.34, i + 0.34, color="black", linewidth=1.5, linestyle="--",
                      label="pooled share" if i == 0 else None)
        ax.set_title(titles[kind], fontsize=13)
        ax.set_ylabel("Per cell (%)")
        ax.set_ylim(bottom=-1)
        ax.set_xlim(-0.6, len(classes) - 0.4)
        ax.set_xticks(range(len(classes)), ticks)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend(frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--min-cells", type=int, default=15,
                        help="a label is its own class when at least this many cells carry it (default 15)")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw rc1_same_cell_contacts.png")
    parser.add_argument("--plot", action="append", help="a class to draw; repeat for more (default: RC1 examples)")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    cells = same_cell_contacts(args.min_cells)
    cells.to_csv(args.out / "rc1_same_cell_contacts.csv", index=False)
    summary = pd.concat({kind: per_class(cells, kind) for kind in ("Chem", "Gap")}, names=["Kind"]).reset_index()
    summary.to_csv(args.out / "rc1_same_cell_by_class.csv", index=False)
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(per_class(cells, "Chem").to_string())
    print("wrote rc1_same_cell_contacts.csv and rc1_same_cell_by_class.csv", flush=True)
    if args.figure:
        draw(cells, args.plot or PLOT_CLASSES, args.out / "rc1_same_cell_contacts.png")
        print("wrote rc1_same_cell_contacts.png")


if __name__ == "__main__":
    main()
