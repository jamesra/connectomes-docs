"""Write RC1's structure types and the type pairs its structure links join into the reference page.

Reads Viking's public, read-only OData service for the RC1 volume; no account is needed. Replaces the text between
the two marker comments in ``source/reference/structure-types-and-links.md`` with:

- the number of permitted structure links (link rules) RC1 stores, and a table of them when there are any;
- one row per structure type: ID, name, code and parent type (a type with a parent type makes Viking ask for a parent
  structure when you create one);
- one row per pair of types that RC1's structure links actually join: source type, target type, direction and the
  number of links.

Usage::

    python structure_types_table.py            # rewrite the page
    python structure_types_table.py --check    # exit 1 if the page differs from the live data

Needs ``requests`` (``pip install requests``).
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

import requests

ODATA_URL = "https://websvc.codepharm.net/RC1/OData"
PAGE = Path(__file__).resolve().parents[2] / "source" / "reference" / "structure-types-and-links.md"
BEGIN = "<!-- structure_types_table.py: begin (generated, do not edit by hand) -->"
END = "<!-- structure_types_table.py: end -->"
TIMEOUT_SECONDS = 300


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


def cell(text: str) -> str:
    """Make ``text`` safe inside a Markdown table cell."""
    return text.strip().replace("|", "\\|").replace("\n", " ")


def type_label(types: dict[int, dict[str, Any]], type_id: int | None) -> str:
    """Return ``Name (ID)`` for a type, or an empty string for no type."""
    if type_id is None:
        return ""
    row = types.get(type_id)
    return f"{cell(row['Name'])} ({type_id})" if row else f"unknown ({type_id})"


def build_section(session: requests.Session) -> str:
    """Query RC1 and return the generated Markdown that goes between the markers."""
    type_rows = get_all(
        session,
        f"{ODATA_URL}/StructureTypes",
        {"$select": "ID,ParentID,Name,Code", "$expand": "SourceOfLinks", "$orderby": "ID"},
    )
    types = {row["ID"]: row for row in type_rows}
    permitted = [link for row in type_rows for link in row.get("SourceOfLinks", [])]

    links = get_all(
        session,
        f"{ODATA_URL}/StructureLinks",
        {
            "$select": "SourceID,TargetID,Bidirectional",
            "$expand": "Source($select=TypeID),Target($select=TypeID)",
        },
    )
    pairs: Counter[tuple[int, int, bool]] = Counter()
    for link in links:
        source, target = link["Source"]["TypeID"], link["Target"]["TypeID"]
        if link["Bidirectional"] and source > target:
            source, target = target, source  # a two-way link has no source side
        pairs[(source, target, link["Bidirectional"])] += 1

    out: list[str] = [BEGIN, ""]
    out.append(f"Generated from RC1's public OData service on {date.today().isoformat()} by "
               "[`media/scripts/structure_types_table.py`]"
               "(https://github.com/jamesra/connectomes-docs/blob/main/media/scripts/structure_types_table.py).")
    out.append("")
    out.append("### Link rules stored for RC1")
    out.append("")
    if permitted:
        out.append(f"RC1 stores {len(permitted)} permitted structure links:")
        out.append("")
        out.append("| Source type | Target type | Either direction |")
        out.append("|---|---|---|")
        for link in sorted(permitted, key=lambda l: (l["SourceTypeID"], l["TargetTypeID"])):
            out.append(f"| {type_label(types, link['SourceTypeID'])} | {type_label(types, link['TargetTypeID'])} | "
                       f"{'yes' if link['Bidirectional'] else 'no'} |")
    else:
        out.append("RC1 stores no permitted structure links, so its link rules list is empty.")
    out.append("")

    out.append("### RC1 structure types")
    out.append("")
    out.append("A type with a parent type makes Viking ask for a parent structure when you create one.")
    out.append("")
    out.append("| ID | Name | Code | Parent type |")
    out.append("|---:|---|---|---|")
    for type_id in sorted(types):
        row = types[type_id]
        out.append(f"| {type_id} | {cell(row['Name'])} | {cell(row['Code'] or '')} | "
                   f"{type_label(types, row['ParentID'])} |")
    out.append("")

    out.append("### Type pairs RC1's structure links join")
    out.append("")
    out.append("What annotators have linked so far, most common first. A pair that is not listed is not forbidden; "
               "it has just not been used.")
    out.append("")
    out.append("| Source type | Target type | Direction | Links |")
    out.append("|---|---|---|---:|")
    for (source, target, bidirectional), count in sorted(pairs.items(), key=lambda kv: (-kv[1], kv[0])):
        direction = "both ways" if bidirectional else "source to target"
        out.append(f"| {type_label(types, source)} | {type_label(types, target)} | {direction} | {count} |")
    out.append("")
    out.append(END)
    return "\n".join(out)


def replace_section(page_text: str, section: str) -> str:
    """Return ``page_text`` with the text between the markers (markers included) replaced by ``section``."""
    start = page_text.index(BEGIN)
    stop = page_text.index(END) + len(END)
    return page_text[:start] + section + page_text[stop:]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--page", type=Path, default=PAGE, help="page to rewrite (default: %(default)s)")
    parser.add_argument("--check", action="store_true", help="only report whether the page is out of date")
    args = parser.parse_args()

    with requests.Session() as session:
        section = build_section(session)

    old = args.page.read_text(encoding="utf-8")
    new = replace_section(old, section)
    if args.check:
        # The date line always differs; compare the rest.
        strip = lambda text: [line for line in text.splitlines() if not line.startswith("Generated from RC1")]
        if strip(old) != strip(new):
            print(f"{args.page} is out of date; run {Path(__file__).name}")
            sys.exit(1)
        print(f"{args.page} matches RC1")
        return
    with args.page.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(new)
    print(f"wrote {args.page}")


if __name__ == "__main__":
    main()
