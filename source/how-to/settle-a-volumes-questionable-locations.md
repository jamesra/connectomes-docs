---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Toggle Questionable Tag: a location tag, Value @Username, Shift+Q)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnToggleLocationTag: the location under the mouse; Del hides the annotation under the mouse for a while, Insert brings it back; F12 and Ctrl+G clear the last edited location, Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete removes the location and its links; neighbours are not relinked)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Tags stored as XML; LastModified set on every update, including volume position refreshes)"
  - "connectomes-docs:source/how-to/use-unknown-structure-the-questionable-tag-or-a-note.md (when to tag; contains(Tags,...) fails, so read every tagged location; linked, not repeated)"
  - "connectomes-docs:source/how-to/settle-a-doubtful-cell-and-relabel-it.md, merge-a-fragment-into-its-cell.md, split-or-merge-a-cell.md, trace-a-cell-and-its-connections.md (fixes; linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; Locations with Tags ne null, expanded with Parent and LocationLinksA/B; Locations by Z, X and Y around each tagged location; Structures of the tagged cells with Notes; script run 2026-12-07)"
  - "viking-net48:Clients/Viking/WebAnnotation/ViewModel/LocationLinksMenu.cs at 6f2b4887a"
---

(settle-questionable)=
# Settle a volume's Questionable locations

How to list every location on a volume tagged **Questionable**, decide each one from the tissue, then clear the tag
or fix the annotation, and leave the outcome in the notes.

A **Questionable** {term}`tag` marks one {term}`location` that its tracer placed as a best guess: a link that may jump
to the wrong process, a possible merge with a neighbour, a branch that may not be the cell's. The tag changes
nothing in the data. Every export and analysis counts the guess as a fact until someone settles it. When to set the
tag, and how one person finds their own, is on
[Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md). This page is for
whoever works through all of them on a volume: a reviewer, a lead, or an annotator cleaning up.

Reading the list needs no account. Changing a tag, a location or a note needs Annotate rights; a split or a merge
needs Review rights.

## 1. List the Questionable locations

The script reads the volume's public {term}`OData` service and changes nothing. For each tagged location it prints
the cell, the section, which sections the location links to, whether it is an end, and which other cells touch it
on its own section. It groups the locations by cell, because one doubt (for example a possible merge) often spans
several sections, and writes the same list to `questionable.csv` for you to work through.

1. Install the packages it needs (`shapely` measures distances between shapes):

   % check: run
   ```console
   python -m pip install requests shapely
   ```

2. Start `python` and paste the script. For another volume, change `RC1` in `odata` and set `cell_types` to the
   numbers of the types that are cells there
   ([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

   % check: run
   ```python
   import csv
   import requests
   from xml.etree import ElementTree
   from shapely import wkt
   from shapely.geometry import Point

   odata = "https://websvc.codepharm.net/RC1/OData"
   cell_types = [1]  # the structure types that are cells on your volume (RC1: 1, Cell)
   touch_um = 0.1    # another cell's location this close on the same section, edge to edge, is listed

   def get_all(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=300).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   def tag_names(xml):
       try:
           return {a.get("Name") for a in ElementTree.fromstring(xml).iter("Attrib")}
       except (ElementTree.ParseError, TypeError):  # no tags, or a broken tag field
           return set()

   def area(loc):
       """A location's shape on its section: its outline, its circle, or its line."""
       text = loc["MosaicShape"]["Geometry"]["WellKnownText"]
       if text.startswith(("CURVEPOLYGON", "CIRCULARSTRING", "POINT")):  # circles
           return Point(loc["X"], loc["Y"]).buffer(loc["Radius"])
       return wkt.loads(text).buffer(0)

   um = requests.get(f"{odata}/Scale()", timeout=60).json()["X"]["Value"] / 1000  # µm per pixel
   types = {t["ID"]: t["Name"].strip() for t in get_all("StructureTypes", **{"$select": "ID,Name"})}
   SHAPE = "ID,ParentID,Z,X,Y,Radius,MosaicShape"

   # 1. Every tagged location; keep the Questionable ones
   tagged = get_all("Locations", **{"$filter": "Tags ne null", "$select": SHAPE + ",Tags,Terminal,OffEdge",
                                    "$expand": "Parent($select=ID,TypeID,ParentID),"
                                               "LocationLinksA($select=B;$expand=LocationB($select=Z)),"
                                               "LocationLinksB($select=A;$expand=LocationA($select=Z))"})
   questionable = [l for l in tagged if "Questionable" in tag_names(l["Tags"])]

   def cell_of(loc):
       return loc["Parent"]["ParentID"] or loc["Parent"]["ID"]

   cells = {c["ID"]: c for c in get_all("Structures", **{
       "$filter": " or ".join(f"ID eq {c}" for c in {cell_of(l) for l in questionable}) or "ID eq -1",
       "$select": "ID,TypeID,Label,Notes"})}

   # 2. For each, its links and the other cells that touch it on its section
   is_cell = "(" + " or ".join(f"Parent/TypeID eq {t}" for t in cell_types) + ")"
   rows = []
   for l in sorted(questionable, key=lambda l: (cell_of(l), l["Z"])):
       linked = sorted([k["LocationB"]["Z"] for k in l["LocationLinksA"]] +
                       [k["LocationA"]["Z"] for k in l["LocationLinksB"]])
       shape = area(l)
       x0, y0, x1, y1 = shape.buffer(touch_um / um).bounds
       near = get_all("Locations", **{"$filter": f"Z eq {l['Z']} and {is_cell} and ParentID ne {cell_of(l)}"
                                                 f" and X gt {x0 - 5000:.0f} and X lt {x1 + 5000:.0f}"
                                                 f" and Y gt {y0 - 5000:.0f} and Y lt {y1 + 5000:.0f}",
                                      "$select": SHAPE, "$expand": "Parent($select=Label)"})
       touching = sorted({(n["ParentID"], (n["Parent"]["Label"] or "").strip()) for n in near
                          if area(n).distance(shape) * um <= touch_um})
       cell = cells[cell_of(l)]
       rows.append({
           "cell": cell["ID"], "label": (cell["Label"] or "").strip(),
           "note_chars": len((cell["Notes"] or "").strip()),
           "location": l["ID"], "section": l["Z"],
           "on": "cell" if l["Parent"]["ID"] == cell["ID"] else
                 f"{types.get(l['Parent']['TypeID'], l['Parent']['TypeID'])} {l['Parent']['ID']}",
           "links_to": " ".join(f"{z:g}" for z in linked),
           "skips": max((abs(z - l["Z"]) - 1 for z in linked), default=0),
           "end": "Off Edge" if l["OffEdge"] else "Terminal" if l["Terminal"] else "",
           "touches": " ".join(f"{c} {lab!r}" for c, lab in touching),
           "outcome": ""})

   # 3. Print, one block per cell, and write the work list
   current = None
   for r in rows:
       if r["cell"] != current:
           current = r["cell"]
           n = sum(x["cell"] == current for x in rows)
           print(f"\ncell {current} {r['label']!r}: {n} Questionable location(s); "
                 + (f"note, {r['note_chars']} characters" if r["note_chars"] else "no note"))
       print(f"  section {r['section']:g}  location {r['location']}  on {r['on']}  "
             + (f"links to {r['links_to']}" if r["links_to"] else "no links")
             + ("  (an end)" if len(r["links_to"].split()) == 1 else "")
             + (f"  (skips {r['skips']} section(s))" if r["skips"] else "")
             + (f"  {r['end']}" if r["end"] else "")
             + (f"  touches {r['touches']}" if r["touches"] else ""))
   print(f"\nQuestionable locations: {len(rows)} on {len({r['cell'] for r in rows})} cell(s)")
   with open("questionable.csv", "w", newline="", encoding="utf-8") as out:
       w = csv.DictWriter(out, fieldnames=list(rows[0]) if rows else ["cell"])
       w.writeheader()
       w.writerows(rows)
   print("work list: questionable.csv")
   ```

It reads only tagged locations and the cells around them, so it takes under a minute on RC1. It uses
{term}`mosaic space` positions on each location's own section and no volume positions, so RC1's stale positions don't
affect it ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

Example on RC1, checked 2026-12-07 (shortened):

```text
cell 5280 'GAC': 10 Questionable location(s); note, 429 characters
  section 153  location 1387128  on cell  links to 152 154
  section 182  location 1396445  on cell  links to 181  (an end)  touches 58592 'AC'
  section 184  location 747569  on cell  links to 182 182 185  (skips 1 section(s))  touches 97605 ''
  section 196  location 1396641  on cell  links to 195 197  touches 5279 'CBb3n'
  section 212  location 1396480  on cell  links to 211  (an end)
  ...

cell 7267 'GAC': 3 Questionable location(s); note, 406 characters
  section 223  location 539747  on cell  links to 222 225  (skips 1 section(s))
  section 223  location 1374402  on cell  links to 222 225  (skips 1 section(s))  touches 120423 'AC'
  section 241  location 1395211  on cell  links to 240  (an end)

cell 94633 '': 1 Questionable location(s); no note
  section 217  location 1396898  on cell  links to 216 218

Questionable locations: 18 on 4 cell(s)
work list: questionable.csv
```

The labels are RC1's and show the pattern only; your volume prints its own.

### Read the output

| Part of a line | What it tells you | Where to look first |
| --- | --- | --- |
| `note, ... characters` / `no note` | Whether the cell's notes may say what the doubt was. | With a note: read it before you open the image. Without one: the image is all you have. |
| `on cell` / `on <type> <number>` | The tag sits on the cell's own location, or on a child structure such as a synapse half. | A tag on a child is a doubt about that contact, not about the cell's path. |
| `links to ...` | The sections of the locations this one is linked to. The same section twice is a branch. | The links: a doubtful link is the usual reason for the tag. |
| `(an end)` | The location has one link: the cell stops here. | Whether the process really ends, or the tracer stopped because the way on was unclear. |
| `no links` | The location is linked to nothing. | Which piece of the cell it belongs to, if any. |
| `(skips ... section(s))` | A link jumps over sections. | The skipped sections: a damaged section explains it; otherwise the link may join two processes. |
| `Off Edge`, `Terminal` | The location also carries an end mark. | Whether the mark is right ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)). |
| `touches <number> <label>` | Another cell's location on the same section lies within `touch_um` of this one. | That cell: the doubt may be which of the two the profile belongs to, or whether the two are one cell. |

Two locations of one cell on the same section, with the same links (cell 7267, section 223, in the example), is a
pattern to look at: the same profile may be traced twice.

## 2. Decide each one from the tissue

The list says where to look. The tissue decides. Take one cell at a time, so that you read its notes once.

1. Read the cell's notes: right double-click any of its locations, **Properties**, **Notes** tab
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)). Look for the location number, a pasted
   position, or words such as "possible merge".
2. In Viking, press **F12**, type the location number and press **Enter**. Viking centres on it.
3. Step through the sections around it with **=** and **-**, one section at a time, at least two sections beyond
   each section in `links to`. Don't use **Shift+=** for this: it skips ten sections.
4. Follow the membrane and the contents from section to section
   ([Tell a crossing or touching process from a branch](tell-a-crossing-or-touching-process-from-a-branch.md),
   [Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)). Where an annotation
   hides the profile, point at it and press **Del**: that hides it for a while and deletes nothing; **Insert** over
   the spot brings it back.
5. Choose the outcome:

   | What you see | Outcome | Step 3 |
   | --- | --- | --- |
   | The location and its links follow the cell's own process | The guess was right | Clear the tag |
   | The location lies in another cell's profile, or a link jumps to another process | Wrong location or link | Fix the trace |
   | The cell's trace continues in another cell from here on | The trace ran into a neighbour | Split |
   | The cell and a touching cell are one process | One cell under two numbers | Merge |
   | The tag is on a synapse or gap junction half whose type or partner is in doubt | A doubt about the contact | Fix the half |
   | You can't decide either | Still open | Keep the tag, add what you checked |

## 3. Clear the tag or fix the annotation

After a jump (**F12**, **Ctrl+G**), [Where Enter and F3 continue from](../reference/viking/client/shortcuts.md#where-enter-and-f3-continue-from) says what **Enter**, **F3**, a click on empty tissue and **Backspace** do.

**Clear the tag.** Put the mouse on the location and press **Shift+Q**. The same key sets and clears the tag; the
label under the structure loses its `Questionable` line. If your volume binds another key, see
[Keyboard shortcuts](../reference/viking/client/shortcuts.md).

**Fix the trace.** Delete the wrong link or location, then link the right ones
([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Fix mistakes" and "Link locations"):

- A wrong link: right double-click a location the link joins, **Links**, the partner's row, **Delete Link** ([how](move-or-delete-an-annotation-another-annotator-made.md)).
- A wrong location: right double-click it, **Delete**. Delete removes the location, its tag and its links, and does
  not relink its neighbours: link the locations on either side yourself, section to section. Don't press **Enter**
  after **Shift+=** to do it: that makes one link across ten sections.
- If the location was right but a link was wrong, clear the tag after the fix.

**Split.** At the first wrong link, split the cell
({ref}`Split or merge a cell, "Split the cell" <split-cell>`;
[Find where a trace left its cell](find-where-a-trace-left-its-cell.md)).

**Merge.** Check and merge the two as on [Merge a fragment into its cell](merge-a-fragment-into-its-cell.md). Its
check script takes the two numbers from the `touches` part of the line.

**Fix the half.** [Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md).
If the contact can't be typed, it is an **Unknown** structure, not a tagged guess
([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).

**Still open.** Leave the tag. Go on to step 4.

A location someone else placed is theirs to change unless you are sure
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

## 4. Note the outcome

The tag says only that someone doubted. The notes are the record: without them, nobody can tell a settled location
from one nobody looked at, and the next reviewer starts again.

1. Right double-click a location of the cell, **Properties**, **Notes** tab.
2. Add a line at the end; don't replace what is there. Write the location, what you saw, what you did, the date and
   your name, for example:

   ```text
   Questionable at location <number> (section <z>) settled 2026-12-07, <your name>: one process on <z-2> to <z+2>;
   tag cleared.
   ```

   or `...: link to section <z+2> joined a neighbouring process; link deleted, relinked to <number>.` or
   `...: still open; membrane lost on <z+1> (fold). Tag kept.`
3. Click **OK**.
4. Write the same outcome in the `outcome` column of `questionable.csv` if you keep the list for others. The file is
   only your work list; the notes are what the next person reads.

## 5. Check the volume

Run the script again. Each location you settled is gone from the list, or (if you kept the tag) still listed with a
longer note. A location you deleted is gone with its tag.

Analyses that read the volume pick up the changes at their next run.

## Limits

- **Only location tags are listed.** A doubt written only in the notes, or as a doubtful label, is not a tag; see
  [Settle a doubtful cell and relabel it](settle-a-doubtful-cell-and-relabel-it.md) and the notes search on
  [Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md).
- **No date or author for the tag.** The tag's value is meant to hold the user name, but on RC1 the tags checked on
  2026-12-07 have none. A location's `LastModified` changes with every volume position refresh, so it does not date
  the tag either. Ask on the cell's notes, or read **Last Editor** in Viking
  ([Work alongside other annotators](work-alongside-other-annotators.md)).
- **`touches` is one section only.** A cell that comes close on the next section is not listed.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `Questionable locations: 0 on 0 cell(s)` | The volume has no tagged locations, or the tag has another name there. | Open a tagged location in Viking and read the tag's name; change `"Questionable"` in the script to it. |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata`. | Open the `odata` URL with `/Locations?$top=1` in a browser and read the error. |
| `Argument data type xml is invalid for argument 1 of like function.` | A `contains()` filter on `Tags` in a query of your own. | Filter `Tags ne null` and look inside the tags on your computer, as the script does. |
| `ModuleNotFoundError: No module named 'shapely'` | Step 1 ran in another Python, or not at all. | Run step 1 with the same `python` you start in step 2. |
| **Shift+Q** does nothing | The mouse was not on a location, or another command was running. | Press **Esc**, put the mouse on the location, press **Shift+Q** again. |
| A location you cleared is still listed | The change did not save, or the script read the volume first. | Run it again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
| **Enter** places nothing after **F12** | The jump cleared the location Viking continues from. | Drag a new location from the location's arrow circle, or press **Backspace** to return to your last edit. |
