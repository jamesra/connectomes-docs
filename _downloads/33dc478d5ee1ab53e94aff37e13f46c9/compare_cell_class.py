"""Compare the cells of one class in RC1: synapse counts per cell, with how far each cell was traced.

Reads Viking's public, read-only OData service for the RC1 volume; no account is needed. Every number comes from
the service when the script runs; the counts grow as annotators trace.

Usage::

    python compare_cell_class.py --label CBb6 --out .

writes ``rc1_<label>_compare.csv``, one row per cell. Needs ``requests`` and ``pandas``
(``pip install requests pandas``). Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import re
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import requests

ODATA = "https://websvc.codepharm.net/RC1/OData"
TIMEOUT_SECONDS = 120
#: IDs per request; IIS refuses query strings longer than about 2048 characters.
CHUNK = 100
#: Characters of IDs in one NetworkLinks(IDs=[...]) address; IIS refuses a path segment longer than 260.
NETWORK_CHARS = 200
#: The contact types compared, by their RC1 structure type names.
CONTACTS = ["Ribbon Synapse", "Conventional", "BC Conventional Synapse", "Postsynapse", "Gap Junction"]
#: Labels that name no class (see "Which labels to trust").
NO_CLASS = ("", "NULL", "Reference Annotation")
#: The mark of a doubtful label (RC1: ``GC?``, ``GAC Aii?``, ``uG?``); see "Record a cell's class when the soma is
#: outside the volume or the class is uncertain".
DOUBT = "?"


def doubtful(label: str | None) -> bool:
    """True when a label records a doubt (holds a ``?``).

    The rule every script follows: a doubtful label is never a class. Where cells are grouped by class or broad group
    (matrix rows, partner groups, neuron or glia), a doubtful cell counts as unlabelled. Where labels are listed as
    written (partner labels, label tables), it appears under its own text, apart from the firm class; ``--label "GC?"``
    selects such cells on request.
    """
    return isinstance(label, str) and DOUBT in label  # no label (None, NaN) is not doubtful


#: Characters a Windows file name can't hold; ``label_stem`` writes each as ``-``.
UNSAFE_IN_FILE_NAME = re.compile(r'[<>:"/\\|?*]')


def label_stem(label: str) -> str:
    r"""A label as it appears in output file names: spaces as ``_``, each of ``<>:"/\|?*`` as ``-``.

    ``GAC Aii`` gives ``rc1_GAC_Aii_...`` and the doubtful ``GAC Aii?`` gives ``rc1_GAC_Aii-_...``, a file name that
    is valid on Windows, macOS and Linux. Every script names its output files with it.
    """
    return UNSAFE_IN_FILE_NAME.sub("-", label.replace(" ", "_"))


#: A Username that is a network address was written by early clients; it names a computer, not a person.
ADDRESS = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")


def percent(log_ratio: float | np.ndarray) -> float | np.ndarray:
    """A natural-log ratio (of lengths or areas) as a per-cent change."""
    return (np.exp(log_ratio) - 1) * 100


def anonymous_annotators(usernames: pd.Series) -> pd.Series:
    """Viking user names replaced by anonymous ids: ``A01`` for the name on the most rows, ``A02`` the next.

    A blank name or a network address becomes ``unknown``. The ids are ranks within ``usernames`` on the day of the
    query; the names themselves are not returned.
    """
    name = usernames.fillna("").str.strip()
    known = (name != "") & ~name.str.match(ADDRESS)
    ranks = name[known].value_counts()
    ranks = ranks.rename_axis("name").reset_index().sort_values(["count", "name"], ascending=[False, True])
    anonymous = {person: f"A{i + 1:02d}" for i, person in enumerate(ranks["name"])}
    return name.map(anonymous).fillna("unknown")


def get_all(path: str, params: dict[str, str] | None = None) -> list[dict[str, Any]]:
    """Every row of an OData query, following @odata.nextLink across pages."""
    rows: list[dict[str, Any]] = []
    url: str | None = f"{ODATA}/{path}"
    while url:
        reply = requests.get(url, params=params, timeout=TIMEOUT_SECONDS)
        reply.raise_for_status()
        body = reply.json()
        rows += body.get("value", [body])
        url, params = body.get("@odata.nextLink"), None
    return rows


def chunks(ids: Iterable[int], size: int = CHUNK, max_chars: int = 10_000) -> Iterator[str]:
    """Sorted IDs as comma-separated lists of at most ``size`` IDs and ``max_chars`` characters."""
    chunk: list[str] = []
    for text in map(str, sorted(set(ids))):
        if chunk and (len(chunk) == size or len(",".join(chunk + [text])) > max_chars):
            yield ",".join(chunk)
            chunk = []
        chunk.append(text)
    if chunk:
        yield ",".join(chunk)


# [cells]
def class_cells(label: str) -> pd.DataFrame:
    """The cells carrying one class label, with the tracing-status tags annotators left on them."""
    rows = get_all("Structures", {"$filter": f"TypeID eq 1 and Label eq '{label}'", "$select": "ID,Label,Tags"})
    cells = pd.DataFrame(rows, columns=["ID", "Label", "Tags"]).set_index("ID").sort_index()
    # OData's "eq" ignores case and trailing spaces ('CBa2' also returns 'Cba2'). Keep exact matches only, apart
    # from trailing spaces ('CBb3n ' is CBb3n), as connectivity_matrix.py's classes do.
    cells["Label"] = cells["Label"].str.rstrip()
    cells = cells[cells["Label"] == label].copy()
    # Tags are XML attributes, e.g. <Attrib Name="<initials>" Value="DONE" />; keep the ones whose value is DONE.
    cells["Done"] = cells["Tags"].fillna("").map(
        lambda tags: ",".join(re.findall(r'Name="([^"]+)" Value="DONE"', tags)))
    return cells.drop(columns="Tags")
# [/cells]


# [extent]
def tracing_extent(ids: list[int], fetch=get_all) -> pd.DataFrame:
    """Per cell: first and last section, number of locations, and locations marked as an end or as off the edge.

    ``fetch`` reads one OData query (default: the live service); pass a saved snapshot's reader from
    ``odata_snapshot.py`` to read the same rows offline.
    """
    spans, counts, ends = [], [], []
    for chunk in chunks(ids):
        spans += fetch("StructureSpatialCaches", {"$filter": f"ID in ({chunk})", "$select": "ID,MinZ,MaxZ"})
        counts += fetch("Locations", {"$apply": f"filter(ParentID in ({chunk}))"
                                                "/groupby((ParentID),aggregate($count as Locations))"})
        ends += fetch("Locations", {"$apply": f"filter(ParentID in ({chunk}) and (Terminal or OffEdge))"
                                              "/groupby((ParentID,Terminal,OffEdge),aggregate($count as N))"})
    table = pd.DataFrame(spans).set_index("ID")
    table["Locations"] = pd.DataFrame(counts).set_index("ParentID")["Locations"]
    ends = pd.DataFrame(ends, columns=["ParentID", "Terminal", "OffEdge", "N"])
    table["Terminal"] = ends[ends.Terminal.astype(bool)].groupby("ParentID")["N"].sum()
    table["OffEdge"] = ends[ends.OffEdge.astype(bool)].groupby("ParentID")["N"].sum()
    return table.fillna(0).astype(int)
# [/extent]


# [contacts]
def contact_counts(ids: list[int]) -> pd.DataFrame:
    """Per cell: how many child structures of each contact type it has, and how many of those link to a partner."""
    types = {row["Name"].strip(): row["ID"] for row in get_all("StructureTypes", {"$select": "ID,Name"})}
    type_ids = ",".join(str(types[name]) for name in CONTACTS)
    children, linked = [], set()
    for chunk in chunks(ids):
        children += get_all("Structures", {"$filter": f"ParentID in ({chunk}) and TypeID in ({type_ids})",
                                           "$select": "ID,ParentID,TypeID"})
    for chunk in chunks(ids, max_chars=NETWORK_CHARS):
        for link in get_all(f"NetworkLinks(IDs=[{chunk}],Hops=0)", {"$select": "SourceID,TargetID"}):
            linked |= {link["SourceID"], link["TargetID"]}
    children = pd.DataFrame(children, columns=["ID", "ParentID", "TypeID"])
    children["Type"] = children["TypeID"].map({v: k for k, v in types.items()})
    children["Linked"] = children["ID"].isin(linked)
    table = children.pivot_table(index="ParentID", columns="Type", values="ID", aggfunc="count")
    table = table.reindex(index=ids, columns=CONTACTS).fillna(0).astype(int)
    table["Linked %"] = (children.groupby("ParentID")["Linked"].mean() * 100).round().reindex(ids)
    return table
# [/contacts]


# [compare]
def compare_class(label: str) -> pd.DataFrame:
    """One row per cell of the class: tracing extent and status, then contact counts."""
    cells = class_cells(label)
    ids = cells.index.tolist()
    return cells.join(tracing_extent(ids)).join(contact_counts(ids))
# [/compare]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", required=True, help="cell class label, e.g. CBb6")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    table = compare_class(args.label)
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / f"rc1_{label_stem(args.label)}_compare.csv"
    table.to_csv(path)
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(table)
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
