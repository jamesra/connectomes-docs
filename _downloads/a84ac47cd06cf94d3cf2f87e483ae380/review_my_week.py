"""Review the annotations you changed recently, grouped by cell, before others use them.

A read-only list from a volume's public OData service. It takes the locations whose Last Editor is the account you
name and whose change time is on or after ``--since`` (seven days ago by default), and for each cell they belong to
lists what to look at again:

- ``open end``: a location of the cell with one link and no end mark (no Terminal or Off Edge, no Untraceable or
  Varicosity Cap tag), the rule of Viking's unmarked-terminal list;
- ``unlinked``: a location of the cell with no link at all (an island, or a cell of one location);
- ``no partner``: a child structure (a synapse or gap junction half, for example) with no structure link, of a type
  that is linked in at least ``MIN_SHARE`` of its structures across the volume;
- ``tags``: the tags now on your changed locations, and on the cells and child structures whose own record you saved.

The service keeps only the last state of each record, so tags are what is there now, not what you changed them from.
Points (Radius 0), circles, outlines and lines are all read the same way: by their links and marks, not their shape.

The account is only used in the query; it is never printed or written to the work list.

Usage::

    python review_my_week.py --user "<your user name>" [--since 2026-12-01]
                             [--odata https://websvc.codepharm.net/RC1/OData]
"""

from __future__ import annotations

import argparse
import csv
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import date, timedelta

import requests

MIN_SHARE = 0.10  # child types linked this rarely across the volume are not expected to have a partner
END_TAGS = {"Untraceable", "Varicosity Cap"}  # location tags that mark an end on purpose
OUT = "my-week.csv"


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
    return fetch(f"{odata}/Structures", {"$filter": filter_, "$count": "true", "$top": "0"}, "Structures")["@odata.count"]


def batches(ids, size: int = 100):
    """Comma-joined lists of at most 100 numbers: the service refuses longer ``in (...)`` lists."""
    ids = sorted(set(ids))
    for i in range(0, len(ids), size):
        yield ",".join(map(str, ids[i:i + size]))


def tag_names(xml: str | None) -> set[str]:
    try:
        return {a.get("Name") for a in ET.fromstring(xml).iter("Attrib")} if xml else set()
    except ET.ParseError:  # a few old records hold a bare ";" instead of XML
        return set()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--user", required=True, help="your user name, exactly as Viking shows it under Last Editor")
    ap.add_argument("--since", default=str(date.today() - timedelta(days=7)),
                    help="first day to include, YYYY-MM-DD (default: seven days ago)")
    ap.add_argument("--odata", default="https://websvc.codepharm.net/RC1/OData", help="the volume's OData address")
    a = ap.parse_args()
    odata = a.odata.rstrip("/")
    who = a.user.strip().replace("'", "''")  # a quote in a name is doubled inside an OData string
    mine = f"trim(Username) eq '{who}' and LastModified ge {date.fromisoformat(a.since)}T00:00:00Z"

    # 1. Your changed locations, with their structure and their links (one level of $expand)
    locs = get_all(odata, "Locations", {
        "$filter": mine,
        "$select": "ID,ParentID,Z,TypeCode,Radius,Tags,Terminal,OffEdge,Created,LastModified",
        "$expand": "Parent($select=ID,ParentID,TypeID,Label),LocationLinksA($select=B),LocationLinksB($select=A)"})
    print(f"locations you changed since {a.since}: {len(locs)}")
    if not locs:
        print("nothing to review (check the user name against Last Editor on a location you know you changed)")
        return
    for day, n in sorted(Counter(l["LastModified"][:10] for l in locs).items()):
        print(f"  {day}  {n:>6}")

    # 2. Group by cell: a child structure's location counts toward the cell it belongs to
    cells: dict[int, dict] = defaultdict(lambda: {"label": "", "changed": 0, "made": 0, "sections": set(),
                                                  "open end": [], "unlinked": [], "no partner": [],
                                                  "tags": Counter()})
    children: dict[int, dict] = {}
    for l in locs:
        p = l["Parent"]
        cell = p["ParentID"] or p["ID"]
        c = cells[cell]
        c["changed"] += 1
        c["made"] += l["Created"] >= a.since
        c["sections"].add(int(l["Z"]))
        tags = tag_names(l["Tags"])
        c["tags"].update(tags)
        if p["ParentID"] is None:
            c["label"] = (p["Label"] or "").strip()
            links = len(l["LocationLinksA"]) + len(l["LocationLinksB"])
            marked = l["Terminal"] or l["OffEdge"] or tags & END_TAGS
            if links == 0:
                c["unlinked"].append(l)
            elif links == 1 and not marked:
                c["open end"].append(l)
        else:
            children.setdefault(p["ID"], {"cell": cell, "type": p["TypeID"], "location": l})

    # 3. Child structures with no partner, of the types that are usually linked in this volume
    linked: set[int] = set()
    for ids in batches(children):
        for s in get_all(odata, "Structures", {"$filter": f"ID in ({ids})", "$select": "ID",
                                               "$expand": "SourceOfLinks($select=TargetID),TargetOfLinks($select=SourceID)"}):
            if s["SourceOfLinks"] or s["TargetOfLinks"]:
                linked.add(s["ID"])
    types = {t["ID"]: t["Name"].strip()
             for t in get_all(odata, "StructureTypes", {"$select": "ID,Name"})}
    linking = set()
    for t in {ch["type"] for sid, ch in children.items() if sid not in linked}:
        total = count(odata, f"TypeID eq {t}")
        if total and count(odata, f"TypeID eq {t} and (SourceOfLinks/any() or TargetOfLinks/any())") / total >= MIN_SHARE:
            linking.add(t)
    for sid, ch in children.items():
        if sid not in linked and ch["type"] in linking:
            cells[ch["cell"]]["no partner"].append(ch)

    # 4. Tags on the structures whose own record you saved (cells and child structures)
    for s in get_all(odata, "Structures", {"$filter": f"{mine} and Tags ne null", "$select": "ID,ParentID,Tags"}):
        cell = s["ParentID"] or s["ID"]
        if cell in cells:
            cells[cell]["tags"].update(f"{t} (structure)" for t in tag_names(s["Tags"]))

    # 5. Print one line per cell, the cells with most to look at first; one row per finding in the work list
    rows = []
    for cell, c in cells.items():
        for check in ("open end", "unlinked"):
            for l in c[check]:
                rows.append({"cell": cell, "check": check, "location": l["ID"], "section": int(l["Z"]),
                             "detail": "point" if l["TypeCode"] == 0 or (l["TypeCode"] == 1 and not l["Radius"])
                             else "", "outcome": ""})
        for ch in c["no partner"]:
            l = ch["location"]
            rows.append({"cell": cell, "check": "no partner", "location": l["ID"], "section": int(l["Z"]),
                         "detail": f"{types.get(ch['type'], ch['type'])} {l['ParentID']}", "outcome": ""})
    todo = sorted(cells.items(), key=lambda kv: -(len(kv[1]["open end"]) + len(kv[1]["unlinked"])
                                                  + len(kv[1]["no partner"])))
    print(f"\ncells: {len(cells)}")
    print("cell      label         changed  made  sections   open  unlinked  no partner  tags")
    for cell, c in todo:
        z = sorted(c["sections"])
        span = f"{z[0]}" if z[0] == z[-1] else f"{z[0]}-{z[-1]}"
        tags = ", ".join(f"{t} x{n}" if n > 1 else t for t, n in sorted(c["tags"].items()))
        print(f"{cell:<9} {c['label'][:12]:<12} {c['changed']:>8} {c['made']:>5}  {span:<9} {len(c['open end']):>5}"
              f" {len(c['unlinked']):>9} {len(c['no partner']):>11}  {tags}")
    rows.sort(key=lambda r: (r["cell"], r["check"], r["section"]))
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["cell", "check", "location", "section", "detail", "outcome"])
        w.writeheader()
        w.writerows(rows)
    print(f"\nwork list ({len(rows)} rows): {OUT}")


if __name__ == "__main__":
    main()
