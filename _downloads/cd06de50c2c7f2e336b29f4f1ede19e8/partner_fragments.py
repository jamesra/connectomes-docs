"""Check whether the partners of a class's ribbon synapses are whole cells or fragments: their size, by label.

Reads Viking's public, read-only OData service for RC1; no account is needed. A partner is a cell (a ``Cell``
structure) whose ``Postsynapse`` half is linked to a ribbon synapse of a cell of one of the labels, the links
``connectivity_matrix.py`` counts. Many partners are pieces traced only a short way from the synapse, each its own
"cell" until someone joins it to the rest. For every partner the script measures how much of it is traced:

* ``Locations``: drawn shapes of the cell itself (not of its synapses);
* ``Sections``: sections from its first to its last shape (times the section thickness: depth in the volume);
* ``Cable_um``: total length (µm) of the links between its shapes, in volume space;
* ``ConventionalOut``: conventional synapses it makes (``Conventional``, ``BC Conventional Synapse``); one or more
  marks it as presynaptic, as amacrine processes are;

and puts its label in a broad group (``group`` in ``dyad_composition.py``: amacrine, ganglion, bipolar, other, or
``unlabelled`` for no label or a label with a ``?``). A partner is a **fragment** when it spans fewer than
``--min-sections`` sections (default ``FRAGMENT_SECTIONS``).

``Locations``, ``Sections`` and ``ConventionalOut`` read no positions. ``Cable_um`` reads the stored volume
positions, so stale positions add small jogs between sections to it.

Usage::

    python partner_fragments.py --label CBb3 --label CBb3n --label CBb5 --label CBb6 --out .

writes ``rc1_ribbon_partner_sizes.csv`` (one row per partner cell) and ``rc1_ribbon_partner_fragments.csv`` (one row
per bipolar label and partner group); with ``--figure`` also ``rc1_ribbon_partner_sizes.png``. Needs ``requests``
and ``pandas`` (``numpy`` and ``matplotlib`` too for ``--figure``), and ``dyad_composition.py``,
``ribbon_partners.py``, ``connectivity_matrix.py``, ``partner_classes.py`` and ``compare_cell_class.py`` in the same
folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import chunks, get_all
from connectivity_matrix import matrix_links
from dyad_composition import group
from ribbon_partners import RIBBON

#: A partner spanning fewer sections than this is a fragment (RC1: 20 sections of 70 nm, 1.4 µm of depth). Chosen
#: from RC1's ribbon partners: nine in ten unlabelled partners span fewer, nine in ten labelled ganglion cells more.
FRAGMENT_SECTIONS = 20
CONVENTIONAL = ["Conventional", "BC Conventional Synapse"]
GROUPS = ["unlabelled", "amacrine", "ganglion", "bipolar", "other"]


# [sizes]
def sizes(cells: set[int], fetch=get_all) -> pd.DataFrame:
    """Per cell: its drawn shapes, the sections from first to last, and the cable between its shapes (µm)."""
    scale = fetch("Scale()")[0]
    xy, z = scale["X"]["Value"] / 1000, scale["Z"]["Value"] / 1000
    rows = []
    for chunk in chunks(cells):
        rows += fetch("Locations", {"$filter": f"ParentID in ({chunk})", "$select": "ID,ParentID,VolumeX,VolumeY,Z",
                                    "$expand": "LocationLinksA($select=B)"})
    shapes = pd.DataFrame([{k: r[k] for k in ("ID", "ParentID", "VolumeX", "VolumeY", "Z")} for r in rows])
    shapes = shapes.set_index("ID")
    # Each location link is stored once; both ends belong to the same cell, so reading the A side finds them all.
    edges = pd.DataFrame([(r["ID"], link["B"]) for r in rows for link in r.get("LocationLinksA") or []],
                         columns=["A", "B"])
    edges = edges[edges["B"].isin(shapes.index)]
    a, b = shapes.loc[edges["A"]], shapes.loc[edges["B"]]
    length = np.sqrt(((a["VolumeX"].to_numpy() - b["VolumeX"].to_numpy()) * xy) ** 2
                     + ((a["VolumeY"].to_numpy() - b["VolumeY"].to_numpy()) * xy) ** 2
                     + ((a["Z"].to_numpy() - b["Z"].to_numpy()) * z) ** 2)
    cable = pd.Series(length, index=a["ParentID"].to_numpy()).groupby(level=0).sum()
    per = shapes.groupby("ParentID")
    table = pd.DataFrame({"Locations": per.size(), "Sections": per["Z"].max() - per["Z"].min() + 1,
                          "Cable_um": cable.reindex(per.size().index).fillna(0).round(2)})
    return table.reindex(sorted(cells)).fillna({"Locations": 0, "Sections": 0, "Cable_um": 0}).astype(
        {"Locations": int, "Sections": int})
# [/sizes]


# [partners]
def partners(labels: list[str], fetch=get_all) -> pd.DataFrame:
    """One row per partner cell of the labels' ribbon synapses: its label, group, size and conventional outputs."""
    links, children = matrix_links(min_cells=1, fetch=fetch)  # min_cells=1: every label is its own class
    ribbons = children[children["Class"].isin(labels) & (children["Type"] == RIBBON)]
    mine = links[(links["Kind"] == "chemical") & links["PreChild"].isin(ribbons.index)]
    table = mine.groupby("PostCell").agg(Label=("PostClass", "first"), RibbonLinks=("PreChild", "nunique"),
                                         BipolarCells=("PreCell", "nunique"),
                                         FromLabels=("PreClass", lambda c: " ".join(sorted(set(c)))))
    per_label = mine.groupby(["PostCell", "PreClass"])["PreChild"].nunique().unstack(fill_value=0)
    table = table.join(per_label.add_prefix("Links "))
    table.index = table.index.astype(int)
    table["Group"] = table["Label"].map(group)
    out = children[children["Type"].isin(CONVENTIONAL)].groupby("Cell").size()
    table["ConventionalOut"] = out.reindex(table.index).fillna(0).astype(int)
    table = table.join(sizes(set(table.index), fetch))
    return table.rename_axis("Cell").reset_index()
# [/partners]


def by_class(table: pd.DataFrame, min_sections: int) -> pd.DataFrame:
    """Per bipolar label and partner group: partners, ribbon links, how many of each are on fragments, median sizes."""
    rows = []
    for label in [c[len("Links "):] for c in table.columns if c.startswith("Links ")]:
        mine = table[table[f"Links {label}"] > 0]
        for name in GROUPS + ["all"]:
            g = mine if name == "all" else mine[mine["Group"] == name]
            if g.empty:
                continue
            fragment = g["Sections"] < min_sections
            links = g[f"Links {label}"]
            rows.append({"Label": label, "Group": name, "Partners": len(g),
                         "Fragments": int(fragment.sum()), "Fragments %": round(100 * fragment.mean(), 1),
                         "Links": int(links.sum()), "Links to fragments %": round(100 * links[fragment].sum() / links.sum(), 1),
                         "Median Locations": g["Locations"].median(), "Median Sections": g["Sections"].median(),
                         "Median Cable_um": round(g["Cable_um"].median(), 1),
                         "With ConventionalOut %": round(100 * (g["ConventionalOut"] > 0).mean(), 1)})
    return pd.DataFrame(rows)


def draw(table: pd.DataFrame, min_sections: int, path: Path) -> None:
    """Two panels: cumulative share of partners by sections spanned and by cable, one line per partner group."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    style = {"unlabelled": ("#000000", "-", "o"), "amacrine": ("#E69F00", "--", "s"),
             "ganglion": ("#0072B2", "-.", "^")}
    fig, axes = plt.subplots(2, 1, figsize=(8.5, 9), sharey=True)
    for ax, column, name, low in ((axes[0], "Sections", "sections spanned", 1), (axes[1], "Cable_um", "cable (µm)", 0.1)):
        for g, (colour, line, marker) in style.items():
            v = np.sort(table.loc[table["Group"] == g, column].clip(lower=low).to_numpy())
            if not len(v):
                continue
            share = 100 * np.arange(1, len(v) + 1) / len(v)
            ax.plot(v, share, color=colour, linestyle=line, linewidth=1.8, marker=marker, markersize=6,
                    markevery=max(len(v) // 8, 1), label=f"{g} ({len(v)} partners)")
        if column == "Sections":
            ax.axvline(min_sections, color="black", linestyle=":", linewidth=1.2)
        ax.set_xscale("log")
        ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
        ax.set_xlabel(f"{name}, log scale" + (f"; dotted {min_sections} sections" if column == "Sections" else
                                              f"; values below {low:g} drawn at {low:g}"))
        ax.set_ylabel("partners up to this size (%)")
        ax.set_ylim(0, 100)
        ax.spines[["top", "right"]].set_visible(False)
    handles, names = axes[0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.legend(handles, names, frameon=False, loc="lower center", ncol=3, fontsize=11)
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", action="append", required=True, help="bipolar class label, e.g. CBb5; repeat for more")
    parser.add_argument("--min-sections", type=int, default=FRAGMENT_SECTIONS,
                        help=f"a partner spanning fewer sections is a fragment (default {FRAGMENT_SECTIONS})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw rc1_ribbon_partner_sizes.png")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    table = partners(args.label)
    summary = by_class(table, args.min_sections)
    table.to_csv(args.out / "rc1_ribbon_partner_sizes.csv", index=False)
    summary.to_csv(args.out / "rc1_ribbon_partner_fragments.csv", index=False)
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(summary[summary["Group"].isin(["unlabelled", "amacrine", "ganglion", "all"])].to_string(index=False))
    print("wrote rc1_ribbon_partner_sizes.csv and rc1_ribbon_partner_fragments.csv", flush=True)
    if args.figure:
        draw(table, args.min_sections, args.out / "rc1_ribbon_partner_sizes.png")
        print("wrote rc1_ribbon_partner_sizes.png")


if __name__ == "__main__":
    main()
