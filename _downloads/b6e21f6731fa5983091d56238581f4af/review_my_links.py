"""Review the structure links you made recently that join a structure to a cell another annotator traced.

A read-only list from a volume's public OData service. It takes the structure links whose last editor is the account
you name and that were made on or after ``--since`` (seven days ago by default). For each link it finds the cell each
half belongs to, and how much of that cell you traced: the share of the cell's own locations whose Last Editor is you.
A link is listed when at least one of its two cells is mostly someone else's tracing (``MINE_BELOW``), or carries a
status tag (In Progress, Check, Needs Work, Done) set by someone else. For each listed link it prints:

- the two halves: their type, their cell and the cell's label, and the sections each half is on;
- ``apart``: how many section numbers lie between the two halves (0 when they share a section);
- ``your share``: the share of each cell's own locations you last edited, and ``claimed`` when another annotator's
  status tag is on the cell (only the tag's name is printed, never whose it is).

Flip Direction and Bidirectional in Viking delete a link and draw it again, so a link you only flipped counts as made
then, by you. The service keeps only the last state of each record.

The account is only used in the queries; it is never printed or written to the work list.

Usage::

    python review_my_links.py --user "<your user name>" [--since 2026-12-01]
                              [--odata https://websvc.codepharm.net/RC1/OData]
"""

from __future__ import annotations

import argparse
import csv
import xml.etree.ElementTree as ET
from datetime import date, timedelta

import requests

MINE_BELOW = 0.5  # a cell is someone else's when you last edited less than this share of its own locations
STATUS = ("In Progress", "Check", "Needs Work", "Done")  # tags whose value is the user who set them
OUT = "my-links.csv"


def fetch(url: str, params: dict | None, path: str) -> dict:
    """One GET. Errors stop the script without printing the request: its query holds the user name."""
    try:
        r = requests.get(url, params=params, timeout=600)
    except requests.RequestException as e:
        raise SystemExit(f"no answer from the OData service to a {path} query ({type(e).__name__}); try again later")
    if not r.ok:
        raise SystemExit(f"the OData service answered HTTP {r.status_code} to a {path} query"
                         " (404: check the volume name in --odata)")
    return r.json()


def get_all(odata: str, path: str, params: dict) -> list[dict]:
    """Every row of a query, following the service's next-page links."""
    rows, url = [], f"{odata}/{path}"
    while url:
        page = fetch(url, params, path)
        rows += page["value"]
        url, params = page.get("@odata.nextLink"), None
    return rows


def count(odata: str, filter_: str) -> int:
    return fetch(f"{odata}/Locations", {"$filter": filter_, "$count": "true", "$top": "0"}, "Locations")["@odata.count"]


def batches(ids, size: int = 100):
    """Comma-joined lists of at most 100 numbers: the service refuses longer ``in (...)`` lists."""
    ids = sorted(set(ids))
    for i in range(0, len(ids), size):
        yield ",".join(map(str, ids[i:i + size]))


def read_tags(xml: str | None) -> list[tuple[str, str]]:
    """(name, value) pairs of a structure's tags."""
    try:
        return [((a.get("Name") or "").strip(), (a.get("Value") or "").strip())
                for a in ET.fromstring(xml).iter("Attrib")] if xml else []
    except ET.ParseError:  # a few old records hold a bare ";" instead of XML
        return []


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--user", required=True, help="your user name, exactly as Viking shows it under Last Editor")
    ap.add_argument("--since", default=str(date.today() - timedelta(days=7)),
                    help="first day to include, YYYY-MM-DD (default: seven days ago)")
    ap.add_argument("--odata", default="https://websvc.codepharm.net/RC1/OData", help="the volume's OData address")
    a = ap.parse_args()
    odata = a.odata.rstrip("/")
    me = a.user.strip()
    who = me.replace("'", "''")  # a quote in a name is doubled inside an OData string

    # 1. Your links, with the two halves they join
    half = "$select=ID,ParentID,TypeID"
    links = get_all(odata, "StructureLinks", {
        "$filter": f"trim(Username) eq '{who}' and Created ge {date.fromisoformat(a.since)}T00:00:00Z",
        "$select": "SourceID,TargetID,Bidirectional,Created",
        "$expand": f"Source({half}),Target({half})"})
    print(f"structure links you made since {a.since}: {len(links)}")
    if not links:
        print("nothing to review (check the user name against Last Editor on a location you know you placed)")
        return

    # 2. The cell of each half: follow ParentID up to a structure with no parent
    structures: dict[int, dict] = {}
    want = {s["ID"] for l in links for s in (l["Source"], l["Target"])}
    while want:
        for ids in batches(want):
            for s in get_all(odata, "Structures", {"$filter": f"ID in ({ids})",
                                                   "$select": "ID,ParentID,TypeID,Label,Tags"}):
                structures[s["ID"]] = s
        want = {s["ParentID"] for s in structures.values() if s["ParentID"] and s["ParentID"] not in structures}

    def cell_of(sid: int) -> int:
        while structures[sid]["ParentID"]:
            sid = structures[sid]["ParentID"]
        return sid

    # 3. How much of each cell is yours, and whether someone else's status tag is on it
    cells = {}
    for c in {cell_of(s["ID"]) for l in links for s in (l["Source"], l["Target"])}:
        total = count(odata, f"ParentID eq {c}")
        yours = count(odata, f"ParentID eq {c} and trim(Username) eq '{who}'")
        claimed = sorted({n for n, v in read_tags(structures[c]["Tags"]) if n in STATUS and v and v != me})
        cells[c] = {"share": yours / total if total else 0.0, "claimed": claimed,
                    "label": (structures[c]["Label"] or "").strip()}

    # 4. The sections each half is on, and one location to go to
    sections: dict[int, list[int]] = {}
    goto: dict[int, int] = {}
    halves = {s["ID"] for l in links for s in (l["Source"], l["Target"])}
    for ids in batches(halves):
        for loc in get_all(odata, "Locations", {"$filter": f"ParentID in ({ids})", "$select": "ID,ParentID,Z",
                                                "$orderby": "Z"}):
            sections.setdefault(loc["ParentID"], []).append(int(loc["Z"]))
            goto.setdefault(loc["ParentID"], loc["ID"])
    types = {t["ID"]: t["Name"].strip() for t in get_all(odata, "StructureTypes", {"$select": "ID,Name"})}

    def span(sid: int) -> str:
        z = sections.get(sid)
        return "none" if not z else (f"{z[0]}" if z[0] == z[-1] else f"{z[0]}-{z[-1]}")

    def apart(s: int, t: int) -> str:
        zs, zt = sections.get(s), sections.get(t)
        if not zs or not zt:
            return "?"
        return str(max(0, max(zs[0], zt[0]) - min(zs[-1], zt[-1])))

    # 5. The links that touch someone else's cell, one line each; one row per link in the work list
    rows = []
    for l in sorted(links, key=lambda l: l["Created"]):
        s, t = l["Source"]["ID"], l["Target"]["ID"]
        cs, ct = cell_of(s), cell_of(t)
        others = [c for c in (cs, ct) if cells[c]["share"] < MINE_BELOW or cells[c]["claimed"]]
        if not others:
            continue
        rows.append({
            "made": l["Created"][:10], "source": s, "source_type": types.get(l["Source"]["TypeID"], ""),
            "source_cell": cs, "source_label": cells[cs]["label"], "source_sections": span(s),
            "source_share": f"{cells[cs]['share']:.0%}", "source_claimed": " ".join(cells[cs]["claimed"]),
            "target": t, "target_type": types.get(l["Target"]["TypeID"], ""),
            "target_cell": ct, "target_label": cells[ct]["label"], "target_sections": span(t),
            "target_share": f"{cells[ct]['share']:.0%}", "target_claimed": " ".join(cells[ct]["claimed"]),
            "apart": apart(s, t), "two_way": "yes" if l["Bidirectional"] else "no",
            "same_cell": "yes" if cs == ct else "", "go_to": goto.get(s, ""), "outcome": ""})

    print(f"links that touch a cell mostly traced by someone else, or claimed by someone else: {len(rows)}\n")
    for r in rows:
        print(f"{r['made']}  {r['source_type']} {r['source']} -> {r['target_type']} {r['target']}"
              f"{'  (two-way)' if r['two_way'] == 'yes' else ''}{'  SAME CELL' if r['same_cell'] else ''}")
        for end in ("source", "target"):
            claimed = f", claimed: {r[end + '_claimed']}" if r[end + "_claimed"] else ""
            print(f"    {end}: cell {r[end + '_cell']} {r[end + '_label'][:16]:<16} sections {r[end + '_sections']:<9}"
                  f" your share {r[end + '_share']:>4}{claimed}")
        print(f"    apart: {r['apart']} sections; go to location {r['go_to']}")
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["made"])
        w.writeheader()
        w.writerows(rows)
    print(f"\nwork list ({len(rows)} rows): {OUT}")


if __name__ == "__main__":
    main()
