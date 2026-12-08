---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (In Progress, Check, Done, Needs Work tags with Value=@Username; Toggle Questionable Tag, Shift+Q)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (Sync sets Username: saving any change to a location makes you its Last Editor)"
  - "Viking:.cursor/skills/mosaic-annotation-remap/SKILL.md (a mosaic move saves the moved locations under the operator's name)"
  - "connectomes-docs:source/how-to/reply-to-a-link-check-another-annotator-sent-you.md (the reply itself: open the spot, decide, fix your side, close; linked, not repeated)"
  - "connectomes-docs:source/how-to/ask-another-annotator-to-check-a-link-on-their-cell.md, hand-a-half-traced-cell-to-another-annotator.md, pick-a-cell-and-hand-it-on.md, move-or-delete-an-annotation-another-annotator-made.md, read-a-cells-history-who-changed-what-and-when.md, label-tag-and-note-a-structure.md, check-your-cells-after-a-section-was-rebuilt-or-remapped.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Locations 1318031 and 274702; Structures 96011 and 180 with Label, Tags, Notes; their Locations with Username and LastModified; script run 2026-12-07)"
---

# Answer a link check on a cell you no longer trace

What to do when another annotator asks you to check a {term}`structure link` on a cell you traced once but have
handed on or left: find out who traces it now, pass the question on with what you remember, or answer it yourself.

Why it matters: the person who asks found your name as the cell's {term}`Last Editor` or in its notes, so the
question reaches you, not the person working on the cell now. If you fix the cell yourself, you can undo work the
current tracer did after you; if you ignore the question, the doubtful link stays in the cell's connectivity. One
short step, finding who traces it now, sends the question to the right person.

The reply itself (open the spot, decide from the tissue, fix your side, close) is in
[Reply to a link check another annotator sent you](reply-to-a-link-check-another-annotator-sent-you.md). This page
adds only the step before it.

## 1. Find who traces the cell now

1. Open the spot from the numbers in the message, as in
   [Reply to a link check another annotator sent you](reply-to-a-link-check-another-annotator-sent-you.md), "Open the
   spot". Note the number of the cell on your side.
2. Look at the tags under the cell's number. `In Progress: <user name>`, `Check: <user name>`,
   `Needs Work: <user name>` or `Done: <user name>` names the person who claimed, reviewed or flagged it
   ([Work alongside other annotators](work-alongside-other-annotators.md)).
3. Read the cell's **Notes**: a handover note names the person you handed it to and the date
   ([Hand a half-traced cell to another annotator](hand-a-half-traced-cell-to-another-annotator.md)).
4. Open the cell's **Locations** tab and sort by **Modified (UTC)**. Look at the **Last Editor** of the changes made
   since you stopped. Many changes in one day under one name you don't know, on one section, are usually an
   operator moving a rebuilt section, not tracing
   ([Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md)).

Or let the script below read the same facts for every cell the message touches.

## 2. Pass it on, or answer it

| What you find | Who answers | What you do |
| --- | --- | --- |
| Someone else's `In Progress` tag, or a handover note to someone | The person tracing it now | Pass the message on to them (below). Change nothing on the cell. |
| Someone else's `Needs Work` tag | Whoever set it and whoever traces it | Pass it on to both; the question may be part of the open review ([Answer a reviewer's notes after Needs Work](answer-a-reviewers-notes-after-needs-work.md)). |
| Someone else's `Check` or `Done` tag, and no tracing since | You, with the reviewer told | Answer it ([Reply to a link check another annotator sent you](reply-to-a-link-check-another-annotator-sent-you.md)). If you change the cell, tell the reviewer: the review covered the cell as it was. |
| No claim, and tracing by someone else since you stopped | The person who traced since | Pass it on to that person. |
| No claim, and nobody has traced it since you stopped | You | Answer it, as in [Reply to a link check another annotator sent you](reply-to-a-link-check-another-annotator-sent-you.md). |
| You can't reach the volume or can't judge the cell any more | A reviewer | Tell the person who asked, and say so in a note on the cell; the doubt goes to a reviewer ([Settle a volume's Questionable locations](settle-a-volumes-questionable-locations.md)). |

Don't take back a cell you handed on to answer one question. Don't remove another person's tag. Saving any change to a
location, a tag included, makes you its Last Editor, so a change you make hides who drew it.

## 3. Pass the question on

1. Send the original message on unchanged, so the numbers stay as they were.
2. Add what you remember about that part of the cell, in one or two lines: why you placed the half there, what you
   doubted, which sections you compared. Use location and half numbers, not names.
3. Tell the person who asked whom you passed it to.

```text
Passed on to <user name>, who traces cell <cell> now.
What I recall: <half> on section <z> was placed on the thin branch; I compared <z-1> and <z+1>.
```

If the current tracer can't be reached, leave the request on the cell as in
[Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md), "Ask,
or leave a note".

## A read-only check of who works on the cell

This script reads the volume's public {term}`OData` service. It needs no account and no Viking, changes nothing, and
prints no user names, so you can paste its output into your reply. For each cell that holds a location from the
message, it prints the claim tags (yours or someone else's), your share of the cell's locations, how many locations
someone else changed since you stopped, by day, and whether the notes hold a handover line.

% check: run
```console
python -m pip install requests
```

Set `me` to the user name you sign in to Viking with, `sent` to the location numbers in the message, and `left_on`
to the day you stopped tracing the cell. For another volume, change `RC1` in `odata`.

% check: run
```python
from collections import Counter
from xml.etree import ElementTree

import requests

odata = "https://websvc.codepharm.net/RC1/OData"
me = "<user name>"            # the user name you sign in to Viking with
sent = [1318031, 274702]      # the location numbers in the message
left_on = "2026-11-01"        # the day you stopped tracing the cell
claims = ("In Progress", "Check", "Needs Work", "Done")


def fetch(url, params, kind):
    """One read from the OData service. An error names the kind of query, never its address."""
    try:
        r = requests.get(url, params=params, timeout=300)
        r.raise_for_status()
    except requests.RequestException as e:
        raise RuntimeError(f"the OData service did not answer a {kind} query"
                           f" ({type(e).__name__}); check the volume name and the numbers") from None
    return r.json()


def get(path, params=None):
    return fetch(f"{odata}/{path}", params, path.split("(")[0])


def get_all(path, params):
    """Every row of a query, following the service's next-page links."""
    rows, url = [], f"{odata}/{path}"
    while url:
        page = fetch(url, params, path)
        rows += page["value"]
        url, params = page.get("@odata.nextLink"), None
    return rows


def tags(xml):
    """Tag name -> stored value ('' when it stored none)."""
    try:
        return {a.get("Name"): a.get("Value") or "" for a in ElementTree.fromstring(xml).iter("Attrib")}
    except (ElementTree.ParseError, TypeError):  # no tags, or a broken tag field
        return {}


def whose(name):
    name = (name or "").strip()
    return "yours" if name == me else "someone else's" if name else "no name stored"


cells = {}
for loc_id in sent:
    loc = get(f"Locations({loc_id})", {"$select": "ID,ParentID"})
    s = get(f"Structures({loc['ParentID']})", {"$select": "ID,ParentID"})
    cells.setdefault(s["ParentID"] or s["ID"], []).append(loc_id)

for cell, locs in cells.items():
    c = get(f"Structures({cell})", {"$select": "ID,Label,Tags,Notes"})
    print(f"cell {cell} {(c['Label'] or '').strip()} (from location {', '.join(map(str, locs))})")
    found = {k: v for k, v in tags(c["Tags"]).items() if k in claims}
    for k, v in found.items():
        print(f"  {k} tag: {whose(v)}")
    if not found:
        print("  no In Progress, Check, Needs Work or Done tag")
    rows = get_all("Locations", {"$filter": f"ParentID eq {cell}", "$select": "Username,LastModified"})
    mine = sum(whose(r["Username"]) == "yours" for r in rows)
    print(f"  your share of its locations: {100 * mine / max(len(rows), 1):.0f} % of {len(rows)}")
    later = [r for r in rows if r["LastModified"] >= left_on and whose(r["Username"]) != "yours"]
    print(f"  locations last changed by someone else since {left_on}: {len(later)}")
    for day, n in sorted(Counter(r["LastModified"][:10] for r in later).items(), reverse=True)[:5]:
        print(f"    {day}: {n}")
    handover = [line for line in (c["Notes"] or "").splitlines() if "handover" in line.lower()]
    print(f"  handover lines in its notes: {len(handover)}")
```

For the RC1 link from conventional synapse 96012 to postsynaptic half 14153 (checked 2026-12-07; `me` left as the
placeholder, so nothing counts as yours):

```text
cell 96011 AC (from location 1318031)
  no In Progress, Check, Needs Work or Done tag
  your share of its locations: 0 % of 18
  locations last changed by someone else since 2026-11-01: 18
    2026-11-17: 18
  handover lines in its notes: 0
cell 180 CBb6 (from location 274702)
  no In Progress, Check, Needs Work or Done tag
  your share of its locations: 0 % of 1518
  locations last changed by someone else since 2026-11-01: 729
    2026-11-18: 1
    2026-11-17: 728
  handover lines in its notes: 0
```

% check: odata Locations(274702)?$select=ID,ParentID
```json
{"ID": 274702, "ParentID": 14153}
```

The labels are RC1's. Read the days: hundreds of changes on one day, across a whole cell, are a
position refresh or a section move by an operator, not tracing, like 2026-11-17 on both cells above. A refresh changes **Modified (UTC)** and keeps the
Last Editor, so a cell you traced alone shows those changes as yours. A few changes on other days are someone
working on the cell: find the name in Viking's **Locations** tab, as in step 1.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| Every tag and change shows as someone else's, though you traced the cell | `me` is not your user name exactly as you sign in | Set `me` to your sign-in name. |
| `your share` is 0 % on a cell you traced | A section move saved your locations under the operator's name, or someone redrew them | Look at **Modified (UTC)** in the **Locations** tab; a move changes many locations at one time. |
| The handover note names someone, but their `In Progress` tag is gone | They finished or stopped | Look for tracing after the note's date; if there is none, answer it yourself. |
| `RuntimeError: the OData service did not answer a Locations query (HTTPError); ...` | A wrong volume name in `odata`, or a location number that doesn't exist | Check both; numbers are per volume. |
| The person who asked says you are the cell's tracer, but the script finds others' claims | They read an old Last Editor or an old note | Pass it on and tell them who answers now. |
