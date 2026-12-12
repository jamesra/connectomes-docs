"""Measure the size and IPL depth of every synapse and gap junction of one RC1 cell class.

Reads Viking's public, read-only OData service for RC1; no account is needed. For each contact (a child structure of
a cell of the class, of a type in ``CONTACTS``) it takes:

* its area from ``StructureSpatialCaches``: the server sums the length of the line drawn on each section and
  multiplies by the section thickness, so the area is in nm²; the script reports µm²;
* its depth in the inner plexiform layer (IPL), from ``ipl_depth.py``: the median depth of its locations.

Contacts drawn as circles or points get no area (the server's sum is then a circumference, not a length).

Usage::

    python synapse_size_depth.py --label "GAC Aii" --out . --figure

prints one row per contact type and writes ``rc1_<label>_contacts.csv`` (one row per contact) and, with
``--figure``, ``rc1_<label>_contact_depth.png``. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too
for ``--figure``) and ``compare_cell_class.py`` and ``ipl_depth.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import CONTACTS, chunks, class_cells, get_all, label_stem
from ipl_depth import IPL, load_ipl

#: Location shapes drawn as lines (Viking's LocationType POLYLINE = 3, OPENCURVE = 5). The area of a structure drawn
#: only with these is line length times section thickness.
LINE_SHAPES = {3, 5}
#: IPL depth bins for the histograms: 0.05 wide from just inside the INL to just inside the GCL.
DEPTH_BINS = np.arange(-0.2, 1.2001, 0.05)
#: Contact types with fewer contacts than this are listed in the summary but get no panel in the figure.
MIN_TO_DRAW = 10


# [contacts]
def contact_table(label: str, ipl: IPL, contacts: list[str] = CONTACTS) -> pd.DataFrame:
    """One row per contact of the class's cells: type, area (µm²), sections, and IPL depth."""
    types = {row["Name"].strip(): row["ID"] for row in get_all("StructureTypes", {"$select": "ID,Name"})}
    names = {types[name]: name for name in contacts}
    cells = class_cells(label).index.tolist()
    children = []
    for chunk in chunks(cells):
        children += get_all("Structures", {"$filter": f"ParentID in ({chunk}) and TypeID in ({','.join(map(str, names))})",
                                           "$select": "ID,ParentID,TypeID"})
    table = pd.DataFrame(children, columns=["ID", "ParentID", "TypeID"]).set_index("ID")
    table = table.rename(columns={"ParentID": "Cell"})
    table.insert(1, "Contact", table.pop("TypeID").map(names))
    caches, locations = [], []
    for chunk in chunks(table.index):
        caches += get_all("StructureSpatialCaches", {"$filter": f"ID in ({chunk})", "$select": "ID,Area,MinZ,MaxZ"})
        locations += get_all("Locations", {"$filter": f"ParentID in ({chunk})",
                                           "$select": "ID,ParentID,Z,VolumeX,VolumeY,TypeCode"})
    caches = pd.DataFrame(caches, columns=["ID", "Area", "MinZ", "MaxZ"]).set_index("ID")
    locations = ipl.depth(pd.DataFrame(locations, columns=["ID", "ParentID", "Z", "VolumeX", "VolumeY", "TypeCode"]))
    per_contact = locations.groupby("ParentID")
    table["Locations"] = per_contact.size()
    table["Sections"] = (caches["MaxZ"] - caches["MinZ"] + 1).astype("Int64")
    table["Lines"] = per_contact["TypeCode"].agg(lambda codes: set(codes) <= LINE_SHAPES)
    # The server stores nm²; a structure drawn with any circle or point has no meaningful area.
    table["Area_um2"] = (caches["Area"] / 1e6).where(table["Lines"] == True).round(5)  # noqa: E712 (NaN-safe)
    table["IPLDepth"] = per_contact["IPLDepth"].median().round(3)
    table["NearestMarker_um"] = per_contact["NearestMarker_um"].max()
    return table.sort_values(["Contact", "Cell"])
# [/contacts]


# [summary]
def summary(table: pd.DataFrame) -> pd.DataFrame:
    """Per contact type: how many, how many have an area, the area's quartiles, and the depth's median and range."""
    grouped = table.groupby("Contact")
    out = pd.DataFrame({"Contacts": grouped.size(),
                        "Cells": grouped["Cell"].nunique(),
                        "With area": grouped["Area_um2"].count(),
                        "Area P25": grouped["Area_um2"].quantile(0.25),
                        "Area median": grouped["Area_um2"].median(),
                        "Area P75": grouped["Area_um2"].quantile(0.75),
                        "Depth P10": grouped["IPLDepth"].quantile(0.1),
                        "Depth median": grouped["IPLDepth"].median(),
                        "Depth P90": grouped["IPLDepth"].quantile(0.9)})
    return out.round({"Area P25": 4, "Area median": 4, "Area P75": 4,
                      "Depth P10": 2, "Depth median": 2, "Depth P90": 2})
# [/summary]


def depth_histograms(table: pd.DataFrame) -> pd.DataFrame:
    """Contacts per IPL depth bin (rows, by bin centre) and contact type (columns)."""
    bins = pd.cut(table["IPLDepth"], DEPTH_BINS)
    counts = table.groupby([bins, "Contact"], observed=False).size().unstack(fill_value=0)
    counts.index = [round(interval.mid, 3) for interval in counts.index]
    return counts


def draw(table: pd.DataFrame, label: str, path: Path) -> None:
    """One panel per contact type: contacts by IPL depth (INL at the top), with the median area in the title."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    import matplotlib.pyplot as plt

    counts = depth_histograms(table)
    contacts = [name for name in CONTACTS if name in counts.columns and counts[name].sum() >= MIN_TO_DRAW]
    stats = summary(table)
    fig, axes = plt.subplots(1, len(contacts), figsize=(2.3 * len(contacts) + 0.8, 5.2), sharey=True,
                             squeeze=False)
    for ax, name in zip(axes[0], contacts):
        ax.barh(counts.index, counts[name], height=0.045, color="#257de0")
        ax.axhspan(0, 1, color="#f2f2f2", zorder=0)  # the IPL
        ax.set_title(f"{name}\nn = {stats.at[name, 'Contacts']}, median area\n"
                     f"{stats.at[name, 'Area median']:.4f} µm²", fontsize=9)
        ax.set_xlabel("contacts")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="x", color="#dddddd", linewidth=0.6)
    first = axes[0][0]
    first.set_ylim(DEPTH_BINS[-1], DEPTH_BINS[0])  # INL at the top, GCL at the bottom, as in a retina section
    first.set_ylabel("IPL depth (0 = INL border, 1 = GCL border)")
    first.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    fig.suptitle(f"RC1 {label}: where each contact type sits in the IPL", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", required=True, help="cell class label, e.g. 'GAC Aii'")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the depth histograms (needs matplotlib)")
    args = parser.parse_args()
    table = contact_table(args.label, load_ipl())
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(summary(table))
    args.out.mkdir(parents=True, exist_ok=True)
    stem = f"rc1_{label_stem(args.label)}"
    table.to_csv(args.out / f"{stem}_contacts.csv")
    print(f"wrote {args.out / f'{stem}_contacts.csv'}")
    if args.figure:
        draw(table, args.label, args.out / f"{stem}_contact_depth.png")
        print(f"wrote {args.out / f'{stem}_contact_depth.png'}")


if __name__ == "__main__":
    main()
