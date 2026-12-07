"""Plot every RC1 cone bipolar cell's reciprocal share against how much of the cell is linked, ON against OFF.

Reads Viking's public, read-only OData service for RC1; no account is needed. For every label that starts with
``CBa`` (OFF cone bipolar cells) or ``CBb`` (ON), labels with ``?`` left out, the script runs
``reciprocal_ribbons.py``'s ``reciprocal_partners`` and ``per_cell`` and keeps one row per cell with a linked release
site: ``Reciprocal %`` (the share of the cell's linked release sites with a partner that synapses back within
``NEAR_UM`` of the ribbon), ``InputsLinked %`` and ``RibbonHalvesLinked %``. The figure has one point per cell in two
panels, ``Reciprocal %`` against each linking share; when the share rises with linking, missing links, not the
circuit, may set the value.

Usage::

    python reciprocal_linking_scatter.py --out . --figure

writes ``rc1_on_off_reciprocal_linking.csv`` (one row per cell) and with ``--figure``
``rc1_reciprocal_linking.png``, and prints per group the cells, the cells with ``MIN_LINKED_SITES`` or more linked
sites, and the rank correlation of ``Reciprocal %`` with each linking share over those cells. Needs ``requests``,
``numpy`` and ``pandas`` (``matplotlib`` too for ``--figure``), and ``reciprocal_ribbons.py``,
``ribbon_partners.py``, ``connectivity_matrix.py``, ``partner_classes.py`` and ``compare_cell_class.py`` in the same
folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from compare_cell_class import doubtful, get_all
from connectivity_matrix import matrix_links
from reciprocal_ribbons import MIN_LINKED_SITES, NEAR_UM, per_cell, reciprocal_partners
from ribbon_partners import RIBBON

#: Label prefix of each group, with its name, Okabe-Ito colour and marker (colour and shape both tell them apart).
GROUPS = {"CBa": ("OFF (CBa)", "#E69F00", "s"), "CBb": ("ON (CBb)", "#0072B2", "o")}
#: The two linking shares on the horizontal axes, with their axis labels.
LINKING = {"InputsLinked %": "inputs linked (%)", "RibbonHalvesLinked %": "ribbon halves linked (%)"}


# [cells]
def on_off_cells(near: float = NEAR_UM, fetch=get_all) -> pd.DataFrame:
    """One row per OFF (``CBa…``) or ON (``CBb…``) cone bipolar cell with a linked release site."""
    links, children = matrix_links(min_cells=1, fetch=fetch)  # every label is its own class
    ribbons = children[children["Type"] == RIBBON]
    labels = sorted(label for label in ribbons.loc[ribbons["Counted"], "Class"].unique()
                    if label.startswith(tuple(GROUPS)) and not doubtful(label))
    tables = []
    for label in labels:
        try:
            slots = reciprocal_partners(label, links, children, near, fetch)
        except ValueError:  # no linked ribbon with a linked input on the same cell
            print(f"{label}: nothing to measure; skipped", flush=True)
            continue
        one = per_cell(slots, children, label)
        one["Returns"] = one["Cell"].map(slots[slots["Return_um"].notna()].groupby("Cell").size()).fillna(0).astype(int)
        tables.append(one)
    cells = pd.concat(tables, ignore_index=True)
    cells.insert(1, "Group", cells["Label"].str[:3].map(lambda prefix: GROUPS[prefix][0]))
    return cells[["Cell", "Group", "Label", "LinkedSites", "ReciprocalSites", "Returns", "Reciprocal %",
                  "InputsLinked %", "RibbonHalvesLinked %"]]
# [/cells]


def summary(cells: pd.DataFrame) -> pd.DataFrame:
    """Per group: cells, cells with enough linked sites, and over those the rank correlation with each linking share."""
    rows = {}
    for group, c in cells.groupby("Group"):
        kept = c[c["LinkedSites"] >= MIN_LINKED_SITES]
        row = {"Cells": len(c), f"Cells ({MIN_LINKED_SITES}+ linked sites)": len(kept)}
        for column in LINKING:
            row[f"rho with {column}"] = round(kept["Reciprocal %"].rank().corr(kept[column].rank()), 2)
        rows[group] = row
    table = pd.DataFrame(rows).T
    return table.astype({column: int for column in table.columns if column.startswith("Cells")})


def draw(cells: pd.DataFrame, path: Path, near: float = NEAR_UM) -> None:
    """Two panels, ``Reciprocal %`` against each linking share; one point per cell, filled when the cell has
    ``MIN_LINKED_SITES`` or more linked sites, hollow and smaller when it has fewer."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    fig, axes = plt.subplots(1, 2, figsize=(11, 5.4), sharey=True)
    for ax, (column, xlabel) in zip(axes, LINKING.items()):
        for name, colour, marker in GROUPS.values():
            c = cells[cells["Group"] == name]
            few = c[c["LinkedSites"] < MIN_LINKED_SITES]
            many = c[c["LinkedSites"] >= MIN_LINKED_SITES]
            ax.scatter(few[column], few["Reciprocal %"], s=22, marker=marker, facecolors="none",
                       edgecolors=colour, linewidths=0.9, alpha=0.6)
            ax.scatter(many[column], many["Reciprocal %"], s=46, marker=marker, color=colour,
                       edgecolors="black", linewidths=0.5, alpha=0.85)
        ax.set_xlim(-3, 103)
        ax.set_ylim(-3, 103)
        ax.set_xlabel(xlabel)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel(f"reciprocal share of linked sites (%; {near:g} µm rule)")
    handles = []
    for name, colour, marker in GROUPS.values():
        handles.append(Line2D([], [], linestyle="", marker=marker, markersize=8, color=colour,
                              markeredgecolor="black", label=f"{name}, {MIN_LINKED_SITES}+ linked sites"))
        handles.append(Line2D([], [], linestyle="", marker=marker, markersize=6, markerfacecolor="none",
                              markeredgecolor=colour, label=f"{name}, fewer"))
    fig.tight_layout(rect=(0, 0.12, 1, 1))
    fig.legend(handles=handles, frameon=False, loc="lower center", ncol=2)
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--near", type=float, default=NEAR_UM,
                        help=f"µm within which a return synapse counts as reciprocal (default {NEAR_UM})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw rc1_reciprocal_linking.png")
    args = parser.parse_args()
    cells = on_off_cells(args.near)
    args.out.mkdir(parents=True, exist_ok=True)
    cells.to_csv(args.out / "rc1_on_off_reciprocal_linking.csv", index=False)
    print(summary(cells).to_string())
    print(f"wrote {args.out / 'rc1_on_off_reciprocal_linking.csv'}", flush=True)
    if args.figure:
        draw(cells, args.out / "rc1_reciprocal_linking.png", args.near)
        print(f"wrote {args.out / 'rc1_reciprocal_linking.png'}")


if __name__ == "__main__":
    main()
