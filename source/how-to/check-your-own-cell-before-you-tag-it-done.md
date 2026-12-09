---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (In Progress, Check, Done, Needs Work tags and keys)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureLocationsPage.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureChildStructuresPage.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureLocationRow.cs (IsUnverifiedTerminal, Last Editor)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Change Parent..., Unmarked process terminals)
  - "connectomes-docs:source/how-to/review-a-finished-cell.md (the reviewer's checklist and its review script, linked, not repeated)"
  - "connectomes-docs:source/reference/annotation-records.md (X, Y are 0 for lines; VolumeX, VolumeY, Radius)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(180) Label, Tags, Notes; Structures(180)/Locations Username, LastModified, VolumeX, VolumeY, Radius; Structures(180)/Children expanded with Locations; 2026-12-07)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Check your own cell before you tag it Done

What to check on a cell you traced before you tag it finished, so a reviewer finds nothing you could have found
yourself.

A reviewer works through [Review a finished cell](review-a-finished-cell.md). Run the same checklist on your own cell
first, then the few checks on this page that only the tracer can answer: what you meant to finish, and whether the
child structures you placed sit on the cell. Why it matters: a cell tagged finished goes into analyses as a fact.
Every open end, missed link or synapse half on the wrong cell you fix now is one that never reaches an exported
network or a published count.

Which {term}`tag` marks a finished cell is your team's choice: `Check` asks for a review, `Done` says it is finished
([Work alongside other annotators](work-alongside-other-annotators.md)). This page is the same for both.

## 1. Finish what you know is open

1. Open the cell's **Properties** (right double-click any of its locations, **Properties**).
2. On the **Locations** tab, sort by **IsUnverifiedTerminal**. For each `True` row, continue the tracing or mark the
   end ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)).
3. Read your own **Notes** from the top. Each place you wrote down to come back to ("lost here", "check the branch
   at") is either done now, or still open and still in the notes.
4. Find the locations you tagged `Questionable` (the review script in step 2 lists them). Settle each one, or say in
   the notes why it stays.

## 2. Run the reviewer's checklist on your cell

Work through the table in [Review a finished cell](review-a-finished-cell.md), "The checklist", with its three
scripts. Fix what you can. What needs **Review** rights (a split, a merge, deleting someone else's structure) goes in
the notes, as that page says under "Fixes that need Review rights".

Viking itself covers only some of these checks: the open ends (step 1), **Num Links**, and each child's type and
place. It has no tool for pieces, long jumps between sections, link direction or duplicate synapse halves. If you
cannot run the Python scripts, ask a colleague to run them for your cell number and send you the output.

## 3. Check what only the tracer knows

This script reads your cell from the volume's public {term}`OData` service. It needs no account and no Viking, and
it changes nothing. It prints:

- **label, tags and notes**: the class label the cell will be grouped by, the tags still on it, and whether it has
  notes at all.
- **locations last changed by someone else**: how many of the cell's locations show another user as
  {term}`Last Editor`, newest first. Look at the newest: you are about to sign off on them too. A bulk job (for
  example an operator updating volume positions) also counts here.
- **child locations farthest from the cell**: each {term}`child structure` location (synapse halves, gap junction
  halves, organelles, markers), measured to the nearest location of the cell on the same section or the next one up
  or down, from edge to edge, in volume pixels. A synapse half placed on the neighbouring cell, or on the right cell
  on the wrong section, comes out near the top.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `cell` to your cell and `me` to your Viking user name; for another volume,
   change `RC1` in `odata`.

   % check: run
   ```python
   import requests
   from xml.etree import ElementTree

   odata = "https://websvc.codepharm.net/RC1/OData"
   cell = 180
   me = "your user name"

   def get(path):
       return requests.get(f"{odata}/{path}", timeout=120).json()

   def tag_names(xml):
       try:
           return sorted({a.get("Name") for a in ElementTree.fromstring(xml).iter("Attrib")}) if xml else []
       except ElementTree.ParseError:  # a few old records hold a bare ";" instead of XML
           return []

   # The cell's own record: label, tags, notes
   record = get(f"Structures({cell})?$select=Label,Tags,Notes")
   print("label:", record["Label"] or "(none)")
   print("tags:", tag_names(record["Tags"]) or "(none)")
   print("notes:", len(record["Notes"] or ""), "characters")

   # Locations someone else changed last
   locations = get(f"Structures({cell})/Locations?$select=ID,Z,VolumeX,VolumeY,Radius,Username,LastModified")["value"]
   others = sorted((loc for loc in locations if loc["Username"].strip() != me),
                   key=lambda loc: loc["LastModified"], reverse=True)
   print(f"locations last changed by someone else: {len(others)} of {len(locations)}")
   for loc in others[:5]:
       print(f"  location {loc['ID']} on section {loc['Z']:g}, {loc['LastModified'][:10]}")

   # Child structure locations farthest from the cell (same section, or one up or down)
   types = {t["ID"]: t["Name"].strip() for t in get("StructureTypes?$select=ID,Name")["value"]}
   children = get(f"Structures({cell})/Children?$select=ID,TypeID"
                  "&$expand=Locations($select=ID,Z,VolumeX,VolumeY,Radius)")["value"]
   far = []
   for child in children:
       for c in child["Locations"]:
           near = [p for p in locations if abs(p["Z"] - c["Z"]) <= 1]
           gap = min((((c["VolumeX"] - p["VolumeX"]) ** 2 + (c["VolumeY"] - p["VolumeY"]) ** 2) ** 0.5
                      - p["Radius"] - c["Radius"] for p in near), default=float("inf"))
           far.append((gap, types[child["TypeID"]], child["ID"], c["ID"], c["Z"]))

   far.sort(reverse=True)
   print("child locations farthest from the cell:")
   for gap, name, sid, lid, z in far[:10]:
       where = "no cell location within one section" if gap == float("inf") else f"{gap:.0f} px outside"
       print(f"  {name} {sid}, location {lid} on section {z:g}: {where}")
   ```

For cell 180 in RC1 (a CBb6 ON cone bipolar cell) on 2026-12-07 the last part began:

```text
child locations farthest from the cell:
  Postsynapse 95755, location 1066363 on section 257: 872 px outside
  Adherens 132909, location 1317952 on section 257: 739 px outside
  Ribbon Synapse 56879, location 763551 on section 266: 586 px outside
```

### Read the output

The distances use volume positions. On RC1 the stored volume positions are stale on some sections ({ref}`RC1 volume positions <rc1-volume-positions-stale>`); check the sections this depends on before trusting distances across sections.

| Line | Looks wrong when | What to do |
| --- | --- | --- |
| `label: (none)` | Always, for a cell you call finished. | Set the label ([Label, tag and add notes](label-tag-and-note-a-structure.md)). An analysis counts a cell with no label as unclassified. |
| `tags:` | `In Progress` is still there, or `Needs Work` from someone else that you have not answered. | Remove your `In Progress` when you tag the cell finished (step 4). Read the notes for the `Needs Work` reason first. |
| `notes: 0 characters` | Always, for a finished cell. | Write what you traced and why each branch ends where it does (step 4). |
| `locations last changed by someone else` | The newest are recent and you don't know why. | Go to them (**Annotation →** {term}`Go to Location ID`, **F12**) and look; ask the {term}`Last Editor` ([Work alongside other annotators](work-alongside-other-annotators.md)). |
| `child locations farthest from the cell` | A row far outside, or `no cell location within one section`. | Go to the location and step through the sections around it (below). |

The distance is a rough measure. It treats every location as a circle (an outline counts by its radius), and a cell
traced on alternating sections, or a thin process drawn with small circles, leaves a fine synapse a few hundred pixels
"outside". Look at the first rows of the list; they are the ones worth a look, not a list of errors. On RC1 a volume
pixel is 2.18 nm.

For each row you look at:

1. Type the location number into **Annotation → Go to Location ID** (**F12**).
2. Step one section up and down with **+** and **-**. Look at whose membrane the child sits on.
3. On this cell: nothing to do.
4. On another cell: move it with **Change Parent...**
   ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)).
5. On this cell, but the cell has no location there: the cell was skipped on that section. Add the missing
   location and link it ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).

## 4. Tag it and say what you did

1. In the cell's **Notes**, add a dated line: what you checked, what you fixed, and what is left with a position for
   each (**Ctrl+C** over the spot; [Share a location](share-a-location.md)).
2. Put the mouse on the cell, remove your `In Progress` (**F4**), and set the finished tag your team uses:
   **Shift+F4** for `Check`, or **F8** for `Done`. On a volume with its own keys, or where a key does nothing, add the
   tag in **Properties** ([Label, tag and add notes](label-tag-and-note-a-structure.md)).

A tag key removes a tag of that name if the cell already has one, whoever set it. Look at the tags under the cell's
number after you press it.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| The script stops with `KeyError: 'value'` or `KeyError: 'Label'` | The OData service answered with an error, for example a wrong volume name or cell number. | Open the `odata` URL with `/Structures(<cell>)` in a browser and read the error. |
| Every location is listed as changed by someone else | `me` is not your Viking user name exactly as the server stores it (spaces at the end are ignored). | Read your name from **Last Editor** on a location you changed today, and set `me` to it. |
| Many rows `no cell location within one section` along one stretch of sections | The cell was traced on every other section or more there, or the child was placed on a section where you never traced the cell. | Check one row; if the cell is visible there, trace it on those sections. |
| A child far "outside" sits on the cell's membrane when you look | The cell's circle on that section is small, or an outline's radius doesn't follow its shape. | Nothing to fix. |
| A reviewer finds something this page did not | The checks here and on the review page are not every rule of your project. | Add it to your notes, and to your team's checklist. |

More messages: [Viking error messages](../reference/viking-error-messages.md).
