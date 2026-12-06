"""Gather, for every RC1 cell, the evidence that says how far to trust its class label.

Reads Viking's public, read-only OData service for RC1; no account is needed. For each cell (structure type Cell)
it collects what the database holds and nothing else:

* the label, and whether it is empty, the text ``NULL``, or has a ``?`` in it;
* earlier labels written in the notes (``Original label: ...``, ``formerly ...``) and merges recorded there
  (``*****BEGIN MERGE FROM <ID>*****``);
* tags: those whose value is ``DONE`` (a reviewer's initials as the name), Viking's ``Done`` tag (the user as the
  value), and the ``Fragment`` and ``Soma`` tags;
* how far it was traced: number of locations, first and last section, and locations marked ``Terminal`` or
  ``OffEdge``.

Usage::

    python label_evidence.py --out .

writes ``rc1_label_evidence.csv`` (one row per cell) and prints a summary per label. Needs ``requests`` and
``pandas`` (``pip install requests pandas``) and ``compare_cell_class.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd

from compare_cell_class import get_all

#: An earlier label in the notes: "Original Label:  CBb5i", "formerly:  CBb5-6i 01222016", "formerly CBb5w".
FORMER_LABEL = re.compile(r"(?:original\s+label|formerly)\s*:?\s*([^\s\[\]]+)", re.IGNORECASE)
MERGE = re.compile(r"BEGIN MERGE FROM (\d+)")
TAG = re.compile(r'<Attrib Name="([^"]*)"(?: Value="([^"]*)")?')


def _tags(xml: str) -> dict[str, str]:
    return {name: value for name, value in TAG.findall(xml or "")}


# [evidence]
def label_evidence() -> pd.DataFrame:
    """One row per cell with its label, label history, review tags and tracing extent."""
    cells = pd.DataFrame(get_all("Structures", {"$filter": "TypeID eq 1", "$select": "ID,Label,Notes,Tags"}),
                         columns=["ID", "Label", "Notes", "Tags"]).set_index("ID")
    label = cells["Label"].fillna("").str.strip()
    notes = cells["Notes"].fillna("")
    tags = cells["Tags"].fillna("").map(_tags)
    table = pd.DataFrame(index=cells.index)
    table["Label"] = label
    table["Unlabelled"] = label.isin(["", "NULL"])
    table["Uncertain"] = label.str.contains("?", regex=False)
    table["FormerLabels"] = notes.map(lambda text: " ".join(FORMER_LABEL.findall(text)))
    table["Merges"] = notes.map(lambda text: len(MERGE.findall(text)))
    table["DoneBy"] = tags.map(lambda t: " ".join(sorted(
        [name for name, value in t.items() if value.upper() == "DONE"] + ([t["Done"]] if t.get("Done") else []))))
    table["Fragment"] = tags.map(lambda t: any(name.lower() == "fragment" for name in t))
    table["Soma"] = tags.map(lambda t: any(name.lower() == "soma" for name in t))
    # Tracing extent, for every cell at once: the server groups the locations.
    extent = get_all("Locations", {"$apply": "filter(Parent/TypeID eq 1)/groupby((ParentID),aggregate("
                                             "$count as Locations, Z with min as MinZ, Z with max as MaxZ))"})
    ends = get_all("Locations", {"$apply": "filter(Parent/TypeID eq 1 and (Terminal or OffEdge))"
                                           "/groupby((ParentID,Terminal,OffEdge),aggregate($count as N))"})
    extent = pd.DataFrame(extent, columns=["ParentID", "Locations", "MinZ", "MaxZ"]).set_index("ParentID")
    ends = pd.DataFrame(ends, columns=["ParentID", "Terminal", "OffEdge", "N"])
    table = table.join(extent)
    table["Terminal"] = ends[ends.Terminal].groupby("ParentID")["N"].sum()
    table["OffEdge"] = ends[ends.OffEdge].groupby("ParentID")["N"].sum()
    for column in ["Locations", "MinZ", "MaxZ", "Terminal", "OffEdge"]:
        table[column] = table[column].fillna(0).astype(int)
    table["Sections"] = (table["MaxZ"] - table["MinZ"] + 1).where(table["Locations"] > 0, 0)
    return table
# [/evidence]


def relabelled(table: pd.DataFrame) -> pd.Series:
    """True where the notes name an earlier label different from the current one."""
    return table.apply(lambda row: any(old.rstrip(".,;") != row["Label"] for old in row["FormerLabels"].split()),
                       axis=1)


# [summary]
def summary(table: pd.DataFrame, min_cells: int = 15) -> pd.DataFrame:
    """Per label carried by at least ``min_cells`` cells: how many cells, and the share with each kind of evidence."""
    table = table.assign(Relabelled=relabelled(table), Reviewed=table["DoneBy"] != "",
                         Merged=table["Merges"] > 0)
    grouped = table.assign(Label=table["Label"].where(~table["Unlabelled"], "(no label)")).groupby("Label")
    out = pd.DataFrame({"Cells": grouped.size(),
                        "Median locations": grouped["Locations"].median(),
                        "Median sections": grouped["Sections"].median()})
    for column in ["Relabelled", "Merged", "Reviewed", "Fragment", "Soma"]:
        out[f"{column} %"] = (100 * grouped[column].mean()).round()
    return out[out["Cells"] >= min_cells].sort_values("Cells", ascending=False)
# [/summary]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--min-cells", type=int, default=15, help="print labels carried by at least this many cells")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    table = label_evidence()
    with pd.option_context("display.width", 200, "display.max_columns", 20, "display.max_rows", 200):
        print(summary(table, args.min_cells))
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / "rc1_label_evidence.csv"
    table.to_csv(path)
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
