"""Export one RC1 cell's child structures (synapses, gap junctions, ...) and their links to CSV.

Reads Viking's public, read-only OData service for the RC1 volume; no account is needed.
Writes two files into the output folder:

``rc1_cell<ID>_children.csv``
    One row per child structure of the cell: its ID, type, label, area in nm^2 and the
    section range (MinZ, MaxZ) it was annotated on, and how many links it has.
``rc1_cell<ID>_links.csv``
    One row per link from a child structure to a structure on another cell (for example a
    ribbon synapse to the partner's postsynaptic density), with the partner cell's ID and label.

Usage::

    python export_rc1_example.py --cell 180 --out .

Needs ``requests`` and ``pandas`` (``pip install requests pandas``).
"""

from __future__ import annotations

import argparse
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

import pandas as pd
import requests

ODATA_URL = "https://websvc.codepharm.net/RC1/OData"

# IDs per "$filter=ID in (...)" request. IIS refuses query strings longer than about
# 2048 characters, so long ID lists are sent in chunks.
CHUNK_SIZE = 100

#: Seconds to wait for one OData or Export answer. Provisional: no measured distribution of answer times yet. The
#: other OData scripts import it.
TIMEOUT_SECONDS = 120


def get_all(session: requests.Session, url: str, params: dict[str, str] | None = None) -> list[dict[str, Any]]:
    """Return every row of an OData collection, following ``@odata.nextLink`` across server pages."""
    rows: list[dict[str, Any]] = []
    next_url: str | None = url
    while next_url:
        response = session.get(next_url, params=params, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
        body = response.json()
        rows.extend(body["value"])
        next_url = body.get("@odata.nextLink")
        params = None  # the next link already carries the query
    return rows


def chunks(ids: Iterable[int], size: int = CHUNK_SIZE) -> Iterator[list[int]]:
    """Split IDs into sorted lists of at most ``size``."""
    ordered = sorted(set(ids))
    for start in range(0, len(ordered), size):
        yield ordered[start : start + size]


def get_by_ids(session: requests.Session, entity_set: str, ids: Iterable[int], select: str) -> list[dict[str, Any]]:
    """Fetch rows of ``entity_set`` whose ID is in ``ids``, a chunk at a time."""
    rows: list[dict[str, Any]] = []
    for chunk in chunks(ids):
        id_list = ",".join(str(i) for i in chunk)
        params = {"$filter": f"ID in ({id_list})", "$select": select}
        rows.extend(get_all(session, f"{ODATA_URL}/{entity_set}", params))
    return rows


def structure_type_names(session: requests.Session) -> dict[int, str]:
    """Map structure type ID to its name (the service pads names with spaces; they are stripped)."""
    rows = get_all(session, f"{ODATA_URL}/StructureTypes", {"$select": "ID,Name"})
    return {row["ID"]: row["Name"].strip() for row in rows}


def export_cell(cell_id: int, out_dir: Path) -> tuple[Path, Path]:
    """Write the children and links CSV files for one cell and return their paths."""
    with requests.Session() as session:
        session.headers["Accept"] = "application/json"
        type_names = structure_type_names(session)

        cell = session.get(f"{ODATA_URL}/Structures({cell_id})", params={"$select": "ID,TypeID,Label"}, timeout=TIMEOUT_SECONDS)
        cell.raise_for_status()
        cell_label = cell.json().get("Label")

        link_select = "$select=SourceID,TargetID,Bidirectional"
        children = get_all(
            session,
            f"{ODATA_URL}/Structures({cell_id})/Children",
            {
                "$select": "ID,TypeID,Label",
                "$expand": f"SourceOfLinks({link_select}),TargetOfLinks({link_select})",
            },
        )
        child_ids = [child["ID"] for child in children]

        spatial = {
            row["ID"]: row
            for row in get_by_ids(session, "StructureSpatialCaches", child_ids, "ID,Area,MinZ,MaxZ")
        }

        # One row per link; the partner is the structure at the other end of the link.
        link_rows: list[dict[str, Any]] = []
        for child in children:
            for link in child["SourceOfLinks"]:
                direction = "bidirectional" if link["Bidirectional"] else "out"
                link_rows.append({"ChildID": child["ID"], "ChildTypeID": child["TypeID"], "Direction": direction, "PartnerChildID": link["TargetID"]})
            for link in child["TargetOfLinks"]:
                direction = "bidirectional" if link["Bidirectional"] else "in"
                link_rows.append({"ChildID": child["ID"], "ChildTypeID": child["TypeID"], "Direction": direction, "PartnerChildID": link["SourceID"]})

        partner_children = {
            row["ID"]: row
            for row in get_by_ids(session, "Structures", (r["PartnerChildID"] for r in link_rows), "ID,TypeID,ParentID")
        }
        partner_cell_ids = {row["ParentID"] for row in partner_children.values() if row["ParentID"] is not None}
        partner_cells = {row["ID"]: row for row in get_by_ids(session, "Structures", partner_cell_ids, "ID,Label")}

    children_df = pd.DataFrame(
        {
            "CellID": cell_id,
            "CellLabel": cell_label,
            "ChildID": child["ID"],
            "ChildType": type_names.get(child["TypeID"], str(child["TypeID"])),
            "ChildLabel": child["Label"],
            "AreaNm2": spatial.get(child["ID"], {}).get("Area"),
            "MinZ": spatial.get(child["ID"], {}).get("MinZ"),
            "MaxZ": spatial.get(child["ID"], {}).get("MaxZ"),
            "LinkCount": len(child["SourceOfLinks"]) + len(child["TargetOfLinks"]),
        }
        for child in children
    )

    links_df = pd.DataFrame(
        {
            "CellID": cell_id,
            "ChildID": row["ChildID"],
            "ChildType": type_names.get(row["ChildTypeID"], str(row["ChildTypeID"])),
            "Direction": row["Direction"],
            "PartnerChildID": row["PartnerChildID"],
            "PartnerChildType": type_names.get(partner_children.get(row["PartnerChildID"], {}).get("TypeID"), ""),
            "PartnerCellID": partner_children.get(row["PartnerChildID"], {}).get("ParentID"),
            "PartnerCellLabel": partner_cells.get(partner_children.get(row["PartnerChildID"], {}).get("ParentID"), {}).get("Label"),
        }
        for row in link_rows
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    children_path = out_dir / f"rc1_cell{cell_id}_children.csv"
    links_path = out_dir / f"rc1_cell{cell_id}_links.csv"
    children_df.to_csv(children_path, index=False)
    links_df.to_csv(links_path, index=False)

    print(f"Cell {cell_id} ({cell_label}): {len(children_df)} child structures, {len(links_df)} links")
    print(children_df["ChildType"].value_counts().to_string())
    return children_path, links_path


def main() -> None:
    """Parse the command line and run the export."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--cell", type=int, default=180, help="RC1 cell (structure) ID; default 180")
    parser.add_argument("--out", type=Path, default=Path("."), help="folder for the CSV files; default: current folder")
    args = parser.parse_args()
    for path in export_cell(args.cell, args.out):
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
