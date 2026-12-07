---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (StructureLinkRefusal: children of one parent may always link, so Viking never refuses a link from a cell to itself)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/StructureLink_ContextMenuView.cs (right double-click a link: Flip Direction on a one-way link, Bidirectional, Delete; Delete removes only the link)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLink_ContextMenuView.cs (Delete Link, Split structure)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs (Change Parent on a saved structure saves the new parent at once)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; F12 and Ctrl+G clear the last edited location; Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Ctrl+R Annotate Ribbon Post-Synaptic Density with tags Bipolar;Ribbon;Glutamate; Shift+Q Toggle Questionable Tag)"
  - "Viking-Net4.8:AnnotationInterfaces/ILocationReadOnly.cs (LocationType: circles are CURVEPOLYGON (CIRCULARSTRING ...) in the shape text)"
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (an edge from each link's source parent to its target parent, also when both are one cell)"
  - "connectomes-docs:source/how-to/audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md, split-or-merge-a-cell.md, fix-a-synapse-half-on-the-wrong-cell-or-type.md, find-synapse-halves-whose-link-points-the-wrong-way.md, find-cells-merged-from-two-cells.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureLinks filtered on Source/ParentID eq Target/ParentID and (Bidirectional eq false or Source/TypeID ne Target/TypeID); StructureLinks $apply groupby Source/TypeID, Target/TypeID; Structures(64939) CBb4: Conventional 69440 to Postsynapse 69419 sections 286-287, Ribbon Synapse 69707 to Postsynapse 69715 sections 284-286; Structures(169678) Postsynapse 169687 to Conventional 169686; Structures(4876) Ribbon Synapse 131361 to Conventional 44420; Locations 873249, 875820, 1437835; script run 2026-12-07)"
  - "Van der Loos H, Glaser EM (1972). Autapses in neocortex cerebri: synapses between a pyramidal cell's axon and its own dendrites. Brain Res 48:355-360"
---

# Audit same-cell chemical synapses: autapse or merged cells

How to list every chemical synapse whose presynaptic and postsynaptic halves are on the same cell, decide for each
whether the tissue shows a synapse of a cell onto itself or an annotation error, and fix the errors.

Why it matters: a chemical synapse is linked from the presynaptic half (the source) to the postsynaptic half (the
target), and each half's parent says which cell sends and which receives
([Annotation conventions](../explanation/annotation-conventions.md#links)). When both parents are the same cell,
network exports draw an edge from the cell to itself. A real one is an {term}`autapse`, a finding worth confirming.
A wrong one hides a connection between two cells: one partner loses an input or an output, and the cell may carry a
neighbour's branches as well. Viking never refuses a link between two children of one cell, so nothing stops such a
link being made by accident.

Same-cell gap junctions have their own page, with their own explanations (keyholes, sister branches):
[Audit a cell's self gap junctions](audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md). This page
covers the links that have a direction. The steps are general; RC1 appears only as an example, and its type names
(**Conventional**, **Ribbon Synapse**, **Postsynapse**) stand for whatever your volume calls them
([Read a volume's structure types](read-a-volumes-structure-types-before-you-start.md)).

(same-cell-synapse-patterns)=
## What each pattern suggests

| What you find | What it suggests | Fix |
| --- | --- | --- |
| The postsynaptic half lies on a profile that does not continue into the cell on the sections either side | The half was placed on the wrong parent: it belongs to the neighbour across the cleft | [Move the half](#same-cell-synapse-move-half) |
| Both halves lie on profiles of the cell, but one branch reaches the cell only through a place where the trace jumps to another profile | The cell was traced into a neighbour, and the synapse is between the two | [Split the cell](#same-cell-synapse-split) |
| Several same-cell links near one place (chemical synapses, gap junctions, adherens), or a cell with two somata or an abrupt change of calibre | Two cells traced as one | [Find cells merged from two cells](find-cells-merged-from-two-cells.md) |
| The two halves are hundreds of nanometres or more apart, on a shared section | The link joins halves of two different synapses | [Delete the link](#same-cell-synapse-delete-link) and link each half to its partner |
| The volume links this pair of types mostly the other way round | The link points the wrong way | **Flip Direction** ([Find synapse halves whose link points the wrong way](find-synapse-halves-whose-link-points-the-wrong-way.md)) |
| A pair of types the volume almost never links, such as a postsynaptic half onto a postsynaptic half | One half has the wrong type | [Fix a synapse half of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md) |
| Both halves on profiles you can follow, along membrane, back to the cell; vesicles on one side of a cleft, a density on the other, on more than one section | Possibly a real autapse | [Keep it and record it](#same-cell-synapse-keep) |

Autapses were named in cortex by Van der Loos and Glaser (1972). Whether a class of cell in your tissue makes them is
a question for your volume's papers and your lab lead; treat each one as a finding to confirm, never as the default.

## 1. List the same-cell links that have a direction

A link with a direction is one-way, or joins halves of two different types. A query on the volume's OData service
lists them (this changes nothing). For RC1:
[`StructureLinks?$filter=Source/ParentID eq Target/ParentID and (Bidirectional eq false or Source/TypeID ne Target/TypeID)`](https://websvc.codepharm.net/RC1/OData/StructureLinks?$filter=Source/ParentID%20eq%20Target/ParentID%20and%20(Bidirectional%20eq%20false%20or%20Source/TypeID%20ne%20Target/TypeID)&$expand=Source($select=TypeID,ParentID),Target($select=TypeID)).
For another volume, replace `RC1` with its name; your lab lead knows the address.

The script below lists the same links with each end's type, the sections of the two halves, the largest gap between
them on a shared section, how often the volume links that pair of types each way, and a location to jump to. It
reads only, and takes under a minute for all of RC1.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Put your cell numbers in `cells`, or leave it empty for the whole volume;
   for another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import math
   import re
   import requests

   odata = "https://websvc.codepharm.net/RC1/OData"
   cells = []  # your cell numbers, e.g. [476, 410]; leave empty for the whole volume

   def get(path, **params):
       r = requests.get(f"{odata}/{path}", params=params, timeout=300).json()
       return r.get("value", r)

   nm = get("Scale()")["X"]["Value"]  # nm per pixel
   types = {t["ID"]: t["Name"].strip() for t in get("StructureTypes", **{"$select": "ID,Name"})}

   # How often the volume links each pair of types, in each direction (all links)
   pairs = {(p["Source"]["TypeID"], p["Target"]["TypeID"]): p["N"] for p in get(
       "StructureLinks", **{"$apply": "groupby((Source/TypeID,Target/TypeID),aggregate($count as N))"})}

   # Same-cell links that have a direction: one-way, or two ends of different types
   which = f"({' or '.join(f'Source/ParentID eq {c}' for c in cells)}) and " if cells else ""
   links = get("StructureLinks", **{
       "$filter": which + "Source/ParentID eq Target/ParentID"
                  " and (Bidirectional eq false or Source/TypeID ne Target/TypeID)",
       "$expand": "Source($select=TypeID,ParentID),Target($select=TypeID)"})

   def points(location):  # the shape's points, in the section's own (mosaic) pixels
       wkt = location["MosaicShape"]["Geometry"]["WellKnownText"]
       text = re.sub(r"[A-Za-z()]+", " ", wkt)  # drops POLYGON, CIRCULARSTRING, brackets
       return [tuple(map(float, p.split()[:2])) for p in text.split(",")]

   def sections(structure):
       locations = get("Locations", **{"$filter": f"ParentID eq {structure}",
                                       "$select": "ID,Z,MosaicShape", "$orderby": "Z"})
       return {l["Z"]: l for l in locations}

   per_cell = {}
   for link in links:
       per_cell[link["Source"]["ParentID"]] = per_cell.get(link["Source"]["ParentID"], 0) + 1

   for link in sorted(links, key=lambda l: l["Source"]["ParentID"]):
       cell = link["Source"]["ParentID"]
       s, t = link["Source"]["TypeID"], link["Target"]["TypeID"]
       a, b = sections(link["SourceID"]), sections(link["TargetID"])
       shared = sorted(set(a) & set(b))
       gaps = [min(math.dist(p, q) for p in points(a[z]) for q in points(b[z])) * nm for z in shared]
       near = sorted(set(a) | set(b))
       print(f"cell {cell}: {types[s]} {link['SourceID']} -> {types[t]} {link['TargetID']}, "
             f"sections {near[0]}-{near[-1]}, largest gap {max(gaps, default=float('nan')):.0f} nm, "
             f"go to location {a[min(a)]['ID'] if a else '-'}")
       print(f"    the volume has {pairs.get((s, t), 0)} links {types[s]} -> {types[t]}"
             f" and {pairs.get((t, s), 0)} the other way; this cell has {per_cell[cell]} such same-cell links")
   print("same-cell links with a direction:", len(links))
   ```

How to read each pair of lines:

- **Largest gap:** measured in the section's own pixels, so it does not depend on the volume positions. The two
  halves of one synapse lie across one cleft, a few tens of nanometres apart. Hundreds of nanometres or more: the
  link joins two places. `nan`: the halves share no section; look at both, they may be on neighbouring sections.
- **The volume has ... links:** if the other way round is far more common, the link points the wrong way. If both
  numbers are small next to the volume's usual synapse pairs, one half may have the wrong type.
- **This cell has ... such links:** more than one, near the same sections, is a reason to check for two cells
  traced as one.

## 2. Look at each link in Viking

For each pair of lines:

1. Press **F12**, enter the location number, and step one section at a time (**+**, **-**) across the sections the
   line gives, and two or three past them. Never **Shift+Plus** here: you would skip the sections that decide it.
2. Find the cleft between the two halves. Check that the presynaptic half has vesicles behind it (and a ribbon, for
   a ribbon synapse) and the postsynaptic half a density, on more than one section
   ([Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md)).
   No synapse there at all: the halves themselves are wrong; delete them as in step 3.
3. Follow the profile under each half back towards the cell, one section at a time. A profile that turns out to be a
   neighbouring process, with no membrane you can follow into the cell, is not the cell's
   ([Tell a crossing or touching process from a branch](tell-a-crossing-or-touching-process-from-a-branch.md)).
4. Read the cell's notes and its history at those sections
   ([Read a cell's history](read-a-cells-history-who-changed-what-and-when.md)). A note about another cell there, a
   merge, or a parent change at those sections points to an error.
5. Match what you saw to a row of the [table above](#same-cell-synapse-patterns).

## 3. Fix each one

(same-cell-synapse-move-half)=
### The half belongs to the neighbour

Right double-click the half, choose **Change Parent...**, and click the neighbouring cell
([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md); Viking
1.2.157 and later). The link stays, and now joins two cells. Before 1.2.157, delete the half and place it again on the
neighbour. If you place a postsynaptic half opposite a ribbon with **Ctrl+R**, Viking presets the tags `Bipolar`,
`Ribbon` and `Glutamate`; check them against your volume's convention.

(same-cell-synapse-split)=
### The trace went into the neighbour

Split the cell at the first wrong link ([Split or merge a cell](split-or-merge-a-cell.md#split-cell); this needs Review
rights). The split gives each child structure to the nearer part, so check afterwards that each half sits on the
part whose membrane it lies on, and move any that do not. If the neighbour already has its own number, merge the
split-off part into it.

(same-cell-synapse-delete-link)=
### The link joins two places

Right double-click the line of the link and choose **Delete**; that removes the link only, and both halves stay.
Then link each half to its real partner across its own cleft
([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).

(same-cell-synapse-keep)=
### A possible autapse

Keep the link. Add a note to the cell with the word `autapse` and the location number
([Label, tag and add notes](label-tag-and-note-a-structure.md)), and press **Shift+Q** over one half (the
Questionable tag) so a reviewer looks at it ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).
Tell your lab lead: a confirmed autapse is a result, and an analysis must decide whether to count it.

### Someone else's cell

Don't split or move another annotator's work without asking: write what you found in the cell's notes and tell its
tracer or your lab lead
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

### Keys you need while you fix

- **A location that must go:** right double-click it and choose **Delete**. Delete removes the location's links and
  does not link its neighbours to each other; link the locations on either side by hand.
- **A half hidden under the cell's outline:** point at the outline and press **Del**. It hides for a while; nothing
  is deleted. **Insert** over the spot brings it back early.
- After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump
  clears the location Viking continues from. **Backspace** returns to the location you edited last in this session
  and keeps it. **Enter** after **Shift+Plus** makes one link across all ten sections.

## RC1 example

The labels and types here are RC1's ([Which labels to trust](../explanation/which-labels-to-trust.md)); they show
the patterns, not a rule for your volume.

- Cell 64939 (`CBb4`, a bipolar cell by its label) has two same-cell chemical links close together: a
  **Conventional** synapse 69440 onto its own **Postsynapse** 69419 on sections 286 and 287, and a **Ribbon Synapse**
  69707 onto its own **Postsynapse** 69715, on sections 284 to 286. Two at one place on one cell is the third row of
  the table: worth a check for two cells traced as one. Press **F12**, enter `873249` (section 286), and step from
  283 to 289.
- Cell 169678 has a **Postsynapse** 169687 linked to its own **Conventional** 169686. RC1 links that pair far more
  often the other way, so the direction is the first thing to check, then whether both halves are the cell's.
- Cell 4876 has a **Ribbon Synapse** linked to a **Conventional** half, a pair RC1 almost never links: one half
  probably has the wrong type.

% check: odata Locations(873249)?$select=ID,ParentID,Z
```json
{"ID": 873249, "ParentID": 69440, "Z": 286}
```

% check: odata Locations(875820)?$select=ID,ParentID,Z
```json
{"ID": 875820, "ParentID": 69707, "Z": 285}
```

% check: odata Locations(1437835)?$select=ID,ParentID,Z
```json
{"ID": 1437835, "ParentID": 169687, "Z": 210}
```

These were the data on 2026-12-07; someone may have fixed them since. This page decides none of them; the sections
do.

Compare positions in Viking, not from exported volume positions, unless they are current; on RC1 they are stale at
the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| `same-cell links with a direction: 0` for a cell you know has one | A number in `cells` is a child structure, not the cell | Use the cell's number (**F11**, [Find a cell](find-a-cell.md)). |
| `requests.exceptions.JSONDecodeError: Expecting value` | The volume name or a cell number is wrong, so the service answered with an error page | Check both; open the `StructureLinks` address above in a browser. |
| The link's menu shows **Flip Direction** where you expected none | The link is one-way, as a chemical synapse should be | Flip it only if it points from the postsynaptic half to the presynaptic one. |
| A connectivity matrix shows the cell connected to itself | A same-cell link counted as a connection | Fix it as above, or, for a confirmed autapse, decide with your lab lead whether the analysis counts it. |
| The cell is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand. |
