"""List the partner classes of one RC1 cell class: which labelled cells its synapses and gap junctions link to.

Reads Viking's public, read-only OData service for RC1; no account is needed. Only linked contacts count: a
contact with no structure link has no known partner, and the script reports how many of those there are instead of
guessing. Every number comes from the service when the script runs.

Usage::

    python partner_classes.py --label CBb6 --out .

writes ``rc1_<label>_partner_links.csv`` (one row per link) and ``rc1_<label>_partner_classes.csv`` (the rollup).
Needs ``requests`` and ``pandas`` (``pip install requests pandas``) and ``compare_cell_class.py`` in the same
folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from compare_cell_class import NETWORK_CHARS, chunks, class_cells, get_all, label_stem


def structure_types(fetch=get_all) -> dict[int, str]:
    """Structure type names by ID, stripped of the padding the database stores.

    ``fetch`` reads one OData query; pass a saved snapshot's reader (``odata_snapshot.py``) to work offline.
    """
    return {row["ID"]: row["Name"].strip() for row in fetch("StructureTypes", {"$select": "ID,Name"})}


def structures(ids: set[int], select: str) -> pd.DataFrame:
    """The structures with these IDs, in chunks short enough for the server's address limit."""
    rows = []
    for chunk in chunks(ids):
        rows += get_all("Structures", {"$filter": f"ID in ({chunk})", "$select": select})
    return pd.DataFrame(rows, columns=select.split(","))


# [links]
def partner_links(label: str | None = None, cells: list[int] | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Every link from a child structure of the class's cells to a child of another cell, one row per link.

    Give a class ``label``, or the cell IDs themselves in ``cells``. Returns ``(links, children)``: ``children`` is
    every child structure of the cells, with ``Linked`` true when at least one link touches it.
    """
    types = structure_types()
    if cells is None:
        cells = class_cells(label).index.tolist()
    children = []
    for chunk in chunks(cells):
        children += get_all("Structures", {"$filter": f"ParentID in ({chunk})", "$select": "ID,ParentID,TypeID"})
    children = pd.DataFrame(children, columns=["ID", "ParentID", "TypeID"]).set_index("ID")
    # NetworkLinks(IDs=[...],Hops=0): every link whose source or target is a child of one of the IDs. The IDs go in
    # the address path, and IIS refuses a path segment over 260 characters, so they go in short chunks.
    raw = []
    for chunk in chunks(cells, max_chars=NETWORK_CHARS):
        raw += get_all(f"NetworkLinks(IDs=[{chunk}],Hops=0)", {"$select": "SourceID,TargetID,Bidirectional"})
    raw = pd.DataFrame(raw, columns=["SourceID", "TargetID", "Bidirectional"]).drop_duplicates()
    rows = []
    for link in raw.itertuples(index=False):
        for ours, theirs, side in ((link.SourceID, link.TargetID, "source"), (link.TargetID, link.SourceID, "target")):
            if ours in children.index:
                direction = "both" if link.Bidirectional else ("out" if side == "source" else "in")
                rows.append({"Cell": children.at[ours, "ParentID"], "Child": ours,
                             "Contact": types[children.at[ours, "TypeID"]], "Direction": direction,
                             "PartnerChild": theirs})
    links = pd.DataFrame(rows, columns=["Cell", "Child", "Contact", "Direction", "PartnerChild"])
    partner_children = structures(set(links["PartnerChild"]), "ID,ParentID,TypeID").set_index("ID")
    links["PartnerContact"] = links["PartnerChild"].map(partner_children["TypeID"]).map(types)
    links["PartnerCell"] = links["PartnerChild"].map(partner_children["ParentID"])
    partner_cells = structures(set(links["PartnerCell"].dropna().astype(int)), "ID,Label").set_index("ID")
    labels = partner_cells["Label"].fillna("").str.strip()
    links["PartnerLabel"] = links["PartnerCell"].map(labels.where(labels != "", "(no label)"))
    links["SameCell"] = links["Cell"] == links["PartnerCell"]  # e.g. a cell's adherens junction with itself
    children["Contact"] = children["TypeID"].map(types)
    children["Linked"] = children.index.isin(links["Child"])
    return links, children
# [/links]


# [rollup]
def partner_classes(links: pd.DataFrame) -> pd.DataFrame:
    """Per contact type, direction and partner label: links, partner cells, cells of the class, links to the same cell."""
    grouped = links.groupby(["Contact", "Direction", "PartnerLabel"])
    table = pd.DataFrame({"Links": grouped.size(),
                          "Partner cells": grouped["PartnerCell"].nunique(),
                          "Class cells": grouped["Cell"].nunique(),
                          "Same-cell links": grouped["SameCell"].sum()})
    return table.sort_values(["Contact", "Direction", "Links"], ascending=[True, True, False])
# [/rollup]


def linked_share(children: pd.DataFrame) -> pd.DataFrame:
    """Per child type of the class's cells: how many children, and how many have at least one link."""
    grouped = children.groupby("Contact")["Linked"]
    table = pd.DataFrame({"Children": grouped.size(), "Linked": grouped.sum()})
    table["Linked %"] = (100 * table["Linked"] / table["Children"]).round()
    return table.sort_values("Children", ascending=False)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", required=True, help="cell class label, e.g. CBb6")
    parser.add_argument("--top", type=int, default=5, help="partner labels to print per contact and direction")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    links, children = partner_links(args.label)
    table = partner_classes(links)
    with pd.option_context("display.width", 200, "display.max_columns", 20, "display.max_rows", 200):
        print(f"Child structures of {args.label} cells, and how many are linked to a partner:")
        print(linked_share(children))
        print(f"\nMost-linked partner labels (top {args.top} per contact and direction):")
        print(table.groupby(level=["Contact", "Direction"], group_keys=False).head(args.top))
    args.out.mkdir(parents=True, exist_ok=True)
    stem = f"rc1_{label_stem(args.label)}"
    links.to_csv(args.out / f"{stem}_partner_links.csv", index=False)
    table.to_csv(args.out / f"{stem}_partner_classes.csv")
    print(f"wrote {stem}_partner_links.csv and {stem}_partner_classes.csv in {args.out}")


if __name__ == "__main__":
    main()
