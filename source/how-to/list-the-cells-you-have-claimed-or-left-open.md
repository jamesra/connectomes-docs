---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (In Progress, Check, Done, Needs Work tags with Value=@Username; keys F4, Shift+F4, F8, F9)"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Objects/Attribute.cs (ToXml: <Structure><Attrib Name Value/></Structure>; Parse: XML, else the older 'Name=Value;' list; unreadable tags read as none; tags sorted by name)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureRow.cs (Attributes column: 'Name: Value' joined by commas; Last Editor)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureTypeStructuresPage.cs"
  - "Viking:Servers/GrpcAnnotationService/Services/LocationService.cs (LastModified set on every location save)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/$metadata (Structure.Tags is Edm.String over the SQL xml column)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (contains(Tags,'In Progress') answers 'An error has occurred.'; Tags ne null and ParentID eq null pages in under a second; script run 2026-12-07)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# List the cells you have claimed or left open

How to find every cell that carries your `In Progress` tag, and every cell tagged {term}`Needs Work` or `Check`, across a
whole volume.

What the tags mean and when to set them: [Pick a cell to trace and hand it on](pick-a-cell-and-hand-it-on.md) and
[Work alongside other annotators](work-alongside-other-annotators.md). To find cells by your recent edits instead of
by tag: [Resume your own cell after weeks away](resume-your-own-cell-after-weeks-away.md).

Why it matters: a claim you forget blocks the cell for everyone else, and a `Needs Work` nobody picks up leaves
known errors in the circuit that analyses read as data.

## Which way to use

| Way | Good for | Limit |
|---|---|---|
| Viking's **Structures** list | One structure type, a quick look | Status tags sort among the cell's other tags, so you scan by eye |
| The read-only script below | Every type at once, your name only, sorted by tag | Needs Python |

Each status tag stores the user name of whoever set it: `In Progress: <name>`. The volume's {term}`OData` service
cannot search inside tags (they are stored as XML; a `contains()` filter on `Tags` answers `An error has occurred.`),
and a cell's **Last Editor** is whoever saved it last, which may be a reviewer who tagged it after you. So the
practical way is to fetch every tagged cell and read the tags on your own computer. Only tagged cells are fetched, so it
takes seconds.

## In Viking

1. In the **Structure Types** tab, right-click **Cell** (or the type you trace), **Properties**, **Structures** tab
   ([List the structures of a type](list-structures-by-type.md)).
2. Click **Last Editor** to sort. Tagging a cell makes you its last editor, so cells you claimed sit under your name
   unless someone saved the cell after you.
3. Read the **Attributes** column in your rows for `In Progress: <your name>`. The tags are in name order, so a
   status tag can come after others (`Bistratified: ..., In Progress: ...`).
4. For `Needs Work` and `Check` set by anyone, sort by **Attributes** and scan the column; those tags can sit behind
   any other tag the cell has.
5. Double-click a row to go to the cell.

Repeat for each type you trace.

## With a read-only script

The script reads the volume's public OData service, needs no account and no Viking, and changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `me` to your user name exactly as Viking shows it in your tags. For
   another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import requests
   import xml.etree.ElementTree as ET

   odata = "https://websvc.codepharm.net/RC1/OData"
   me = "your user name"
   status = ("In Progress", "Needs Work", "Check")

   def read_tags(text):
       """(name, value) pairs, read the way Viking reads them."""
       if not text:
           return []
       if not text.startswith("<"):  # an older 'Name=Value;' list
           return [(p.split("=", 1) + [""])[:2] for p in text.split(";") if p.strip()]
       try:
           return [(a.get("Name"), a.get("Value") or "") for a in ET.fromstring(text).iter("Attrib")]
       except ET.ParseError:
           return []  # Viking shows unreadable tags as none

   # Cells only: a top-level structure has no parent
   url = (f"{odata}/Structures?$filter=ParentID eq null and Tags ne null"
          "&$select=ID,Label,Tags,LastModified")
   cells = []
   while url:
       page = requests.get(url, timeout=300).json()
       cells += page["value"]
       url = page.get("@odata.nextLink")

   found = [(name.strip(), who.strip(), c) for c in cells
            for name, who in read_tags(c["Tags"]) if name.strip() in status]

   print(f"tagged cells read: {len(cells)}; status tags: {len(found)}  (* = set by you)\n")
   print("  tag          set by           cell     label            cell last saved")
   for name, who, c in sorted(found, key=lambda f: (f[0], f[2]["LastModified"])):
       mark = "*" if who.lower() == me.lower() else " "
       print(f"{mark} {name:<12} {(who or '(no name)')[:16]:<16} {c['ID']:<8} "
             f"{(c['Label'] or '')[:16]:<16} {c['LastModified'][:10]}")
   ```

Rows marked `*` are tags you set. A `Needs Work` with someone else's name on a cell you traced is a reviewer's: read
its notes ([Answer a reviewer's notes after Needs Work](answer-a-reviewers-notes-after-needs-work.md)). A tag with
`(no name)` carries no user name (some older tags were stored that way); read the cell's notes and **Last Editor**
before you take it.

**cell last saved** is the last time the cell's own record (tags, label, notes) was saved, not its tracing. For the
newest tracing on a cell, sort its **Locations** tab by **Modified (UTC)**; a volume-wide position refresh also
rewrites that time ([Resume your own cell after weeks away](resume-your-own-cell-after-weeks-away.md), "When a
position refresh hides your last edit").

Type a cell number into **Annotation → Go to Structure ID** (**F11**) ([Find a cell](find-a-cell.md)).

## Clean up your claims

For each cell marked `*` with `In Progress`:

1. Go to it and read the notes: still yours to finish?
2. If not, hand it on: notes, open ends, and the right tag
   ([Pick a cell to trace and hand it on](pick-a-cell-and-hand-it-on.md), "Hand it on"). On RC1 the status keys
   don't work; set tags under **Properties** ([RC1's keys](https://github.com/jamesra/Viking/blob/dev/guides/explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md#rc1s-keys-that-differ-from-the-repo-file)).

When you pick the cell up again, the first new location starts with a drag from the arrow circle of an open end:
going to a cell by **F11** or **F12**, or by **Backspace** before you have edited anything this session, clears the
location **Enter** links from
([Resume your own cell after weeks away](resume-your-own-cell-after-weeks-away.md), step 5).

## Open ends without a tag

A cell you stopped on without tagging it shows up in neither list. Find it by your recent edits
([Resume your own cell after weeks away](resume-your-own-cell-after-weeks-away.md), step 1), then list its open ends
with **Unmarked process terminals** ({ref}`find-unfinished-branches`).

## Troubleshooting

| Message or symptom | Cause | What to do |
|---|---|---|
| The script lists no row with `*`, but you tagged cells | `me` differs from the name in your tags (spelling, case is ignored), or the tag is on a child structure, not the cell | Copy the name from a tag under one of your cells; the script reads cells only. |
| The script stops with `KeyError: 'value'` | The OData service answered with an error (wrong volume name) | Open the `odata` URL with `/Structures?$top=1` in a browser and read the error. |
| An OData query with `contains(Tags, ...)` answers `An error has occurred.` | Tags are stored as XML, which the service cannot search | Fetch the cells and read the tags locally, as the script does. |
| The **Structures** list shows `This annotation server has no OData service to list structures from.` | The volume has no OData service | Neither way works; ask the volume's administrator. |
