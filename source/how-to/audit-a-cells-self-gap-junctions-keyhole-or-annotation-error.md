---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/StructureLink_ContextMenuView.cs (right double-click a link: Flip Direction for a one-way link, Bidirectional, Delete; Delete removes only the link)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (StructureLinkRefusal: children of one parent may always link, so a same-cell link is never refused)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs (Change Parent on a saved structure saves the new parent at once)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; GoToLocation: F12 and Ctrl+G clear the last edited location; Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (G Annotate Gap Junction, Shift+Q Toggle Questionable Tag)"
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (an edge from each link's source parent to its target parent, also when both are one cell)"
  - "connectomes-docs:source/how-to/link-a-gap-junction-between-sister-branches-of-one-cell.md, recognise-a-keyhole-and-trace-the-process-through-it.md, check-that-both-halves-of-a-gap-junction-agree.md, find-and-fix-common-tracing-mistakes.md, split-or-merge-a-cell.md, fix-a-synapse-half-on-the-wrong-cell-or-type.md, read-a-cells-history-who-changed-what-and-when.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureLinks filtered on Source/ParentID eq Target/ParentID, with each end's TypeID; Structures(476) Label GAC Aii, Notes record a junction with another AII at sections 266 and 293; its same-cell links: Gap Junction 10473/10445 sections 265-267, Gap Junction 10462/160444 sections 287-293, Conventional 169284 to Postsynapse 16481 sections 267-268, Adherens 133712/8397; Structures(593) CBb5 and (5729) CBb4w for comparison; Locations 1381971, 1432499; checked 2026-12-07)"
  - "Papers:24016532.pdf (Marc et al. 2013, Prog Retin Eye Res 37:141-162, section 3.11.4: keyholes on cone bipolar terminals; AII amacrine cells never form them)"
  - "Papers:32332119.pdf (Sigulinsky et al. 2020, J Neurosci 40:4483-4511: self gap junctions between sister branches; frequent in CBb4 and CBb4w, rare in other ON cone bipolar classes)"
---

# Audit a cell's self gap junctions: keyhole or annotation error

How to list every link whose two ends are on one cell, and decide for each whether the tissue shows a real contact of
the cell with itself or the annotation is wrong.

Why it matters: a {term}`gap junction` linked between two halves on one cell is either real (a {term}`keyhole`, or a
{term}`self gap junction` between {term}`sister branches`) or a sign that something went wrong: the cell was traced
into a neighbour, two cells were merged, or a half was placed on the wrong parent. A real self contact is left out of
coupling between cells. A wrong one hides a real junction between two cells, so a coupling map loses an edge, and the
cell may carry a neighbour's branches and synapses as well.

How to place and link a self contact is on two pages; this one does not repeat them:
[Link a gap junction between sister branches of one cell](link-a-gap-junction-between-sister-branches-of-one-cell.md)
and [Recognise a keyhole and trace the process through it](recognise-a-keyhole-and-trace-the-process-through-it.md).
To check every gap junction of a volume at once, see
[Check that both halves of a gap junction agree](check-that-both-halves-of-a-gap-junction-agree.md). The steps are
general; RC1 appears only as an example.

(self-gj-audit-plausible)=
## When a self contact is plausible

| What you find | Plausible? | Why |
| --- | --- | --- |
| A ring of one cell's membrane, closed by the contact, round a thin process of another cell | Yes: a keyhole | Marc et al. (2013) describe keyholes on cone bipolar cell terminals ([keyhole page](recognise-a-keyhole-and-trace-the-process-through-it.md#keyhole-what-you-see)). |
| Two branches that you can follow, along membrane, back to the same cell | Yes: sister branches | Sigulinsky et al. (2020) found self gap junctions often in some cone bipolar classes and rarely in others. |
| A cell of a class that forms no keyholes, with nothing inside a loop | Check first | Marc et al. (2013) found no keyholes on AII amacrine cells, which couple strongly to other AII cells. A self gap junction on such a cell is either sister branches or two cells traced as one. |
| A same-cell chemical synapse or adherens junction at the same place | Check first | A synapse from a cell onto itself is unusual; several self contacts at one place suggest two cells traced as one. |
| A note on the cell about a junction with another cell, at the sections of the self link | Likely an error | The tracer saw two cells there. |
| One branch reaches the cell only through a link where the trace jumps to another profile | An error | The cell was traced into a neighbour. |
| The two halves are far apart on the section | An error | A gap junction's halves lie across one contact; the link joins the wrong halves. |

Which classes form self contacts, and how often, depends on the tissue and the species. Your volume's own papers and
notes decide what to expect; the papers above are examples, not a rule for every volume.

## 1. List the cell's same-cell links

Any link whose two ends have the same parent, from the volume's OData service (this changes nothing). For one cell
in RC1 (cell 476 here; change the number in both places):
[`StructureLinks?$filter=Source/ParentID eq 476 and Target/ParentID eq 476`](https://websvc.codepharm.net/RC1/OData/StructureLinks?$filter=Source/ParentID%20eq%20476%20and%20Target/ParentID%20eq%20476&$select=SourceID,TargetID,Bidirectional).
For another volume, replace `RC1` with its name; your lab lead knows the address.

The script below lists the same links with each end's type, the sections of each half, the largest gap between the
two halves on a shared section, and a location to jump to. It reads only.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Change `cell`; for another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import math
   import re
   import requests

   odata = "https://websvc.codepharm.net/RC1/OData"
   cell = 476

   def get(path, **params):
       r = requests.get(f"{odata}/{path}", params=params, timeout=120).json()
       return r.get("value", r)

   nm = get("Scale()")["X"]["Value"]  # nm per pixel
   types = {t["ID"]: t["Name"].strip() for t in get("StructureTypes", **{"$select": "ID,Name"})}
   info = get(f"Structures({cell})", **{"$select": "Label,Notes"})
   notes = (info["Notes"] or "").lower()
   print(f"cell {cell}, label {info['Label']!r}, notes mention a keyhole: {'keyhole' in notes}")

   def points(location):  # the shape's points, in the section's own (mosaic) pixels
       wkt = location["MosaicShape"]["Geometry"]["WellKnownText"]
       text = re.sub(r"[A-Za-z()]+", " ", wkt)  # also CURVEPOLYGON(CIRCULARSTRING(...)) circles
       return [tuple(map(float, p.split()[:2])) for p in text.split(",")]

   def sections(structure):
       locations = get("Locations", **{"$filter": f"ParentID eq {structure}",
                                       "$select": "ID,Z,MosaicShape", "$orderby": "Z"})
       return {l["Z"]: l for l in locations}

   links = get("StructureLinks", **{
       "$filter": f"Source/ParentID eq {cell} and Target/ParentID eq {cell}",
       "$expand": "Source($select=TypeID),Target($select=TypeID)"})
   for link in links:
       a, b = sections(link["SourceID"]), sections(link["TargetID"])
       shared = sorted(set(a) & set(b))
       gaps = [min(math.dist(p, q) for p in points(a[z]) for q in points(b[z])) * nm for z in shared]
       print(f"{types[link['Source']['TypeID']]} {link['SourceID']} - {types[link['Target']['TypeID']]} {link['TargetID']}: "
             f"sections {min(a, default='-')}-{max(a, default='-')} and {min(b, default='-')}-{max(b, default='-')}, "
             f"largest gap {max(gaps, default=float('nan')):.0f} nm, go to location {a[min(a)]['ID'] if a else '-'}")
   print("same-cell links:", len(links))
   ```

Each line is one link. The gap is measured in the section's own pixels, so it does not depend on the volume
positions. Two halves drawn across one contact are a few tens of nanometres apart; a gap of hundreds of nanometres
or more means the link joins halves at two different places. `nan` means the halves share no section: look at both.

## 2. Look at each link in Viking

For each line:

1. Press **F12**, enter the location number, and step one section at a time (**+**, **-**) across the sections the
   line gives, and two or three past them. Never **Shift+Plus** here.
2. Look inside the loop the two branches make. A profile of another cell inside it, continuing out of the ring:
   a keyhole. Check it as in
   [Recognise a keyhole and trace the process through it](recognise-a-keyhole-and-trace-the-process-through-it.md)
   (step 2).
3. No profile inside: follow each branch back to the cell, as in
   [Link a gap junction between sister branches of one cell](link-a-gap-junction-between-sister-branches-of-one-cell.md)
   (step 2). Both branches reach the cell along membrane you can follow: sister branches.
4. Read the cell's notes and its history at those sections
   ([Read a cell's history](read-a-cells-history-who-changed-what-and-when.md)). A note about another cell there, or
   a merge or a parent change at those sections, points to an error.
5. Look at the other same-cell links the script listed near the same sections. A chemical synapse from the cell onto
   itself next to the junction is a reason to check for two cells traced as one.

## 3. Decide and fix

1. **A keyhole or sister branches:** keep the link. If the cell has no note about it yet, add one with the word
   `keyhole` or `sister branches` and the location number
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)), so the next audit and any reviewer see that you
   looked.
2. **One branch belongs to a neighbouring cell:** split the cell at the first wrong link
   ([Split or merge a cell](split-or-merge-a-cell.md);
   [Find where a trace left its cell](find-where-a-trace-left-its-cell.md)). The half on the split-off piece goes
   with it, and the link becomes one between two cells.
3. **Both branches are this cell's, but one half belongs on a neighbouring cell** (the contact is with a third
   profile beside the branch): move that half
   ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)).
   With **Change Parent...** (Viking 1.2.157) the link stays.
4. **The link joins halves at two places** (a large gap in step 1): right double-click the link line and choose
   **Delete**; that removes the link only. Then link each half to its real partner.
5. **You can't decide** (a damaged section, or a branch that leaves the volume): keep the link, press **Shift+Q** over
   one half (the Questionable tag), and write in a note what you could not follow
   ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).
6. **Two cells were merged and you did not trace them:** write it in the cell's notes and tell the cell's tracer or
   your lab lead; don't split another annotator's cell without asking
   ([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

Keys you need while you fix:

- **A location that must go:** right double-click it and choose **Delete**. Delete removes the location's links and
  does not link its neighbours to each other; link the locations on either side by hand.
- **A half hidden under the cell's outline:** point at the outline and press **Del**. It hides for a while; nothing
  is deleted. **Insert** over the spot brings it back early.
- After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump
  clears the location Viking continues from. **Backspace** returns to the location you edited last in this session
  and keeps it. **Enter** after **Shift+Plus** makes one link across all ten sections.

## RC1 example

Cell 476 (`GAC Aii`, an AII amacrine cell by RC1's label) has two same-cell gap junctions: 10473 with 10445 on
sections 265 to 267, and 10462 with 160444 on sections 287 to 293. It also has a Conventional synapse 169284 onto its
own Postsynapse 16481 on sections 267 and 268, next to the first. Its notes record a junction with another AII cell
at sections 266 and 293. An AII cell forms no keyholes (Marc et al. 2013), so these links are worth an audit: sister
branches, or two cells traced as one. This page does not decide it; the sections do. Press **F12**, enter `1381971`
(section 265), and step from 263 to 269.

% check: odata Locations(1381971)?$select=ID,ParentID,Z
```json
{"ID": 1381971, "ParentID": 10473, "Z": 265}
```

% check: odata Locations(1432499)?$select=ID,ParentID,Z
```json
{"ID": 1432499, "ParentID": 169284, "Z": 267}
```

For comparison, run the script for cell 593 (`CBb5`), the self gap junction example in Sigulinsky et al. (2020), and
for cell 5729 (`CBb4w`), whose notes mark a keyhole. The labels are RC1's
([Which labels to trust](../explanation/which-labels-to-trust.md)). These were the data on 2026-12-07; someone may
have changed them since.

Compare positions in Viking, not from exported volume positions, unless they are current; on RC1 they are stale at
the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| `same-cell links: 0` for a cell you know has one | The number in `cell` is a child structure, not the cell | Use the cell's number (**F11**, [Find a cell](find-a-cell.md)). |
| `requests.exceptions.JSONDecodeError: Expecting value` | The volume name or the cell number is wrong, so the service answered with an error page | Check both; open the `StructureLinks` address above in a browser with your numbers. |
| A large gap on one section only | One half was drawn on that section at another contact | Look at that section; move or redraw the half there. |
| The link's menu shows **Flip Direction** | The link is one-way | Click **Bidirectional**; a gap junction's link is two-way. |
| A coupling map shows the cell coupled to itself | Same-cell links counted as links between cells | Leave them out ([Link a gap junction between sister branches](link-a-gap-junction-between-sister-branches-of-one-cell.md#sister-branch-links-in-analyses)). |
| The cell is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand. |
