"""Measure linking completeness per cell and per class: the share of a cell's synapse halves linked to a partner.

Reads Viking's public, read-only OData service for RC1; no account is needed. A synapse or gap junction is drawn as
one half on each cell (a ``Ribbon Synapse`` or ``Conventional`` half on the presynaptic cell, a ``Postsynapse`` half
on the postsynaptic one, a ``Gap Junction`` half on each side), and a structure link joins the two halves. A half
with no link has no known partner. For every cell of each label the script counts its halves of each kind and how
many are linked to a partner half on another cell, the same links ``connectivity_matrix.py`` counts (a link to glia,
such as Glial Adjacency, or from a cell to itself, is not a partner).

Per cell and kind (``Ribbon``, ``Conventional``, ``Inputs``, ``GapJunctions``, and ``All`` for the four together):

* ``<kind>Halves``: halves of that kind on the cell, each structure once;
* ``<kind>Linked``: of those, halves linked to at least one partner half; ``<kind>Linked %``: the share;

and per cell ``LinkedNotPartner`` (halves with a link, but none to a partner half: glia, the cell itself, or a
structure type that is not the other half), ``OutputPartners`` and ``InputPartners`` (distinct partner cells reached
by its linked output and input halves).

Linking completeness reads no positions: a refresh of the volume positions does not change it.

Usage::

    python linking_completeness.py --label CBb3 --label CBb3n --label CBb5 --label CBb6 --out .

writes ``rc1_<label>_linking.csv`` (one row per cell) and ``rc1_linking_by_class.csv`` (one row per label and kind);
with ``--figure`` also ``rc1_linking_completeness.png``. Needs ``requests`` and ``pandas`` (``numpy`` and
``matplotlib`` too for ``--figure``), and ``connectivity_matrix.py``, ``partner_classes.py`` and
``compare_cell_class.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import get_all, label_stem
from connectivity_matrix import matrix_links

#: Kind of half for each structure type name in RC1.
KINDS = {"Ribbon Synapse": "Ribbon", "Conventional": "Conventional", "BC Conventional Synapse": "Conventional",
         "Postsynapse": "Inputs", "Gap Junction": "GapJunctions"}
KIND_ORDER = ["Ribbon", "Conventional", "Inputs", "GapJunctions", "All"]
#: A cell needs this many halves of a kind before its share of that kind is summarised (a share of 3 halves is noise).
MIN_HALVES = 10


def cached(fetch=get_all):
    """``fetch`` that reads each OData query once, so the raw links can be reused after ``matrix_links``."""
    store: dict = {}

    def read(path, params=None):
        key = (path, tuple(sorted((params or {}).items())))
        if key not in store:
            store[key] = fetch(path, params)
        return store[key]
    read.store = store
    return read


# [cells]
def per_cell(children: pd.DataFrame, links: pd.DataFrame, any_link: set[int], label: str) -> pd.DataFrame:
    """One row per cell of ``label``: halves, linked halves and linked share per kind, and partner cells."""
    mine = children[children["Class"] == label].assign(Kind=lambda c: c["Type"].map(KINDS))
    grouped = mine.groupby(["Cell", "Kind"])["Counted"]
    table = pd.DataFrame({"Halves": grouped.size(), "Linked": grouped.sum()}).unstack(fill_value=0)
    table.columns = [f"{kind}{what}" for what, kind in table.columns]
    for kind in KIND_ORDER[:-1]:
        for what in ("Halves", "Linked"):
            table[f"{kind}{what}"] = table.get(f"{kind}{what}", 0)
    table["AllHalves"] = table[[f"{k}Halves" for k in KIND_ORDER[:-1]]].sum(axis=1)
    table["AllLinked"] = table[[f"{k}Linked" for k in KIND_ORDER[:-1]]].sum(axis=1)
    columns = []
    for kind in KIND_ORDER:
        with np.errstate(invalid="ignore", divide="ignore"):
            table[f"{kind}Linked %"] = (100 * table[f"{kind}Linked"] / table[f"{kind}Halves"]).round(1)
        columns += [f"{kind}Halves", f"{kind}Linked", f"{kind}Linked %"]
    table = table[columns].astype({c: int for c in columns if not c.endswith("%")})
    other = mine[~mine["Counted"] & mine.index.isin(any_link)]
    table["LinkedNotPartner"] = other.groupby("Cell").size().reindex(table.index, fill_value=0)
    chemical = links[links["Kind"] == "chemical"]
    table["OutputPartners"] = chemical[chemical["PreClass"] == label].groupby("PreCell")["PostCell"].nunique()
    table["InputPartners"] = chemical[chemical["PostClass"] == label].groupby("PostCell")["PreCell"].nunique()
    table[["OutputPartners", "InputPartners"]] = table[["OutputPartners", "InputPartners"]].fillna(0).astype(int)
    table.index = table.index.astype(int)
    return table.rename_axis("Cell").reset_index().assign(Label=label)
# [/cells]


# [classes]
def per_class(cells: pd.DataFrame) -> pd.DataFrame:
    """One row per label and kind: pooled share, the per-cell spread, and how few cells hold half the links."""
    rows = []
    for (label, kind) in [(lab, k) for lab in cells["Label"].unique() for k in KIND_ORDER]:
        c = cells[(cells["Label"] == label) & (cells[f"{kind}Halves"] > 0)]
        if c.empty:
            continue
        enough = c[c[f"{kind}Halves"] >= MIN_HALVES][f"{kind}Linked %"]
        linked = c[f"{kind}Linked"].sort_values(ascending=False)
        half = int((linked.cumsum() < linked.sum() / 2).sum() + 1) if linked.sum() else 0
        rows.append({"Label": label, "Kind": kind, "Cells": len(c), "Halves": int(c[f"{kind}Halves"].sum()),
                     "Linked": int(linked.sum()),
                     "Pooled %": round(100 * linked.sum() / c[f"{kind}Halves"].sum(), 1),
                     f"Cells with {MIN_HALVES}+": len(enough),
                     "Median cell %": round(enough.median(), 1) if len(enough) else np.nan,
                     "Quartiles %": f"{enough.quantile(.25):.0f} to {enough.quantile(.75):.0f}" if len(enough) else "",
                     "Cells 50 %+": int((enough >= 50).sum()),
                     "Cells holding half the links": half})
    return pd.DataFrame(rows)
# [/classes]


def run(labels: list[str]) -> list[pd.DataFrame]:
    """Per label, the per-cell table."""
    fetch = cached()
    links, children = matrix_links(min_cells=1, fetch=fetch)  # min_cells=1: every label is its own class
    raw = pd.DataFrame(next(v for k, v in fetch.store.items() if k[0] == "StructureLinks"))
    any_link = set(raw["SourceID"]) | set(raw["TargetID"])
    tables = []
    for label in labels:
        cells = per_cell(children, links, any_link, label)
        ribbon = cells[cells["RibbonHalves"] > 0]
        print(f"{label}: {len(cells)} cells with synapse halves; ribbon halves linked "
              f"{ribbon['RibbonLinked'].sum()} of {ribbon['RibbonHalves'].sum()}, inputs linked "
              f"{cells['InputsLinked'].sum()} of {cells['InputsHalves'].sum()}", flush=True)
        tables.append(cells)
    return tables


def draw(cells: pd.DataFrame, path: Path) -> None:
    """Per-cell linked share of ribbon halves (left) and input halves (right), one column per label, with the
    median of the cells (solid bar) and the pooled share (dashed bar)."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    colours = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9", "#D55E00"]
    markers = ["o", "s", "^", "D", "v", "P"]
    labels = list(cells["Label"].unique())
    rng = np.random.default_rng(1)
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.2), sharey=True)
    for ax, kind, title in zip(axes, ("Ribbon", "Inputs"), ("Ribbon synapse halves", "Postsynaptic halves")):
        for i, label in enumerate(labels):
            c = cells[(cells["Label"] == label) & (cells[f"{kind}Halves"] >= MIN_HALVES)]
            x = i + rng.uniform(-0.18, 0.18, len(c))
            ax.scatter(x, c[f"{kind}Linked %"], s=36, marker=markers[i % 6], facecolors="none",
                       edgecolors=colours[i % 6], linewidths=1.4)
            pooled = 100 * c[f"{kind}Linked"].sum() / c[f"{kind}Halves"].sum()
            ax.hlines(c[f"{kind}Linked %"].median(), i - 0.32, i + 0.32, color="black", linewidth=2.5,
                      label="median of cells" if i == 0 else None)
            ax.hlines(pooled, i - 0.32, i + 0.32, color="black", linewidth=1.5, linestyle="--",
                      label="pooled share" if i == 0 else None)
        ax.set_xticks(range(len(labels)), labels)
        ax.set_title(title)
        ax.set_ylim(0, 100)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Halves linked to a partner (%)")
    axes[0].legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", action="append", required=True, help="class label, e.g. CBb3; repeat for more")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw rc1_linking_completeness.png")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    tables = run(args.label)
    for label, cells in zip(args.label, tables):
        cells.to_csv(args.out / f"rc1_{label_stem(label)}_linking.csv", index=False)
    summary = per_class(pd.concat(tables))
    summary.to_csv(args.out / "rc1_linking_by_class.csv", index=False)
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        if not summary.empty:
            print(summary[summary["Kind"].isin(["Ribbon", "Inputs"])].to_string(index=False))
    print("wrote rc1_<label>_linking.csv and rc1_linking_by_class.csv", flush=True)
    if args.figure:
        draw(pd.concat(tables), args.out / "rc1_linking_completeness.png")
        print("wrote rc1_linking_completeness.png")


if __name__ == "__main__":
    main()
