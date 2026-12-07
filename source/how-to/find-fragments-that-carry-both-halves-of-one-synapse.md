---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (StructureLinkRefusal: children of one parent may always link, so Viking never refuses a link from a structure to itself)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (_AddChangeParentMenu: Change Parent... for a structure that has a parent or whose type needs one; Delete removes the location and its links, neighbours are not relinked)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs (Select New Parent; Parent refused; Parent not changed; saves at once)"
  - "Viking-Net4.8:VikingChangelog.md (1.2.157, not yet released: Change Parent...)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; F12 and Ctrl+G clear the last edited location; Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (C Annotate Cell with Circle)"
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (an edge from each link's source parent to its target parent, also when both are one structure)"
  - "connectomes-docs:source/how-to/audit-same-cell-chemical-synapses-autapse-or-merged-cells.md, fix-a-synapse-half-on-the-wrong-cell-or-type.md, start-a-partner-cell-from-an-unlinked-synapse-half.md, split-or-merge-a-cell.md, check-whether-unlabelled-partners-are-fragments.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes; StructureLinks filtered on Source/ParentID eq Target/ParentID and (Bidirectional eq false or Source/TypeID ne Target/TypeID) with Source/Parent expanded; Locations grouped by ParentID; Structures(94930), (109565), (112447) with their locations and children; Locations(1318867), (1154981); script run 2026-12-07)"
---

(fragment-both-halves)=
# Find fragments that carry both halves of one synapse

A read-only script that lists small cell pieces holding both the presynaptic and the postsynaptic half of one
synapse, and how to move the wrong half onto the cell it belongs to.

A chemical synapse is two {term}`child structure`s, one on each cell, joined by a one-way {term}`structure link`
from the presynaptic half to the postsynaptic half ([Annotation conventions](../explanation/annotation-conventions.md)).
A {term}`fragment` is a short piece of a process traced as its own cell, often only to hold one half of a synapse.
When the annotator clicks the fragment as the parent of both halves, the database records the fragment making a
synapse onto itself.

Why it matters: a network export draws an edge from each link's presynaptic parent to its postsynaptic parent, so this
synapse becomes an edge from the fragment to itself. The real partner across the cleft loses an input or an output,
and the fragment never shows as anyone's partner. Partner counts and connectivity matrices miss the connection.

[Audit same-cell chemical synapses](audit-same-cell-chemical-synapses-autapse-or-merged-cells.md) covers the same
kind of link on any cell, including a real {term}`autapse` and two cells traced as one. On a fragment of a few
sections the cause is nearly always simpler: one half sits on the wrong parent. This page lists only those small
pieces, whatever their label, so they can be fixed in one pass.

## 1. List the fragments

The script reads the volume's public {term}`OData` service. It needs no account and no Viking, and it changes
nothing. It finds every link with a direction whose two halves have the same parent, keeps the parents with few
locations of their own, and lists each half's sections and a location to jump to.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. For another volume, change `RC1` in `odata`. `max_locations` sets how small a
   parent must be to count as a fragment.

   % check: run
   ```python
   import requests

   odata = "https://websvc.codepharm.net/RC1/OData"
   max_locations = 25  # a structure with at most this many locations of its own counts as a fragment

   def get(path, **params):
       rows, url = [], f"{odata}/{path}"
       while url:
           page = requests.get(url, params=params, timeout=300).json()
           rows += page["value"]
           url, params = page.get("@odata.nextLink"), None
       return rows

   types = {t["ID"]: t["Name"].strip() for t in get("StructureTypes", **{"$select": "ID,Name"})}

   # Links with a direction (one-way, or two types) whose two halves have the same parent
   links = get("StructureLinks", **{
       "$filter": "Source/ParentID eq Target/ParentID and (Bidirectional eq false or Source/TypeID ne Target/TypeID)",
       "$expand": "Source($select=TypeID;$expand=Parent($select=ID,TypeID,Label)),Target($select=TypeID)"})

   # How many locations each of those parents has
   size, ids = {}, sorted({l["Source"]["Parent"]["ID"] for l in links})
   for i in range(0, len(ids), 40):
       which = " or ".join(f"ParentID eq {p}" for p in ids[i:i + 40])
       for row in get("Locations", **{"$apply": f"filter({which})/groupby((ParentID),aggregate($count as N))"}):
           size[row["ParentID"]] = row["N"]

   def sections(structure):
       """{section: location ID} of a structure's locations."""
       return {l["Z"]: l["ID"] for l in get("Locations", **{"$filter": f"ParentID eq {structure}", "$select": "ID,Z"})}

   def span(z):
       return f"sections {min(z):g}-{max(z):g}" if z else "no locations"

   found = 0
   for link in sorted(links, key=lambda l: (size.get(l["Source"]["Parent"]["ID"], 0), l["SourceID"])):
       parent = link["Source"]["Parent"]
       if size.get(parent["ID"], 0) > max_locations:
           continue
       found += 1
       fragment = sections(parent["ID"])
       label = (parent["Label"] or "").strip() or "no label"
       print(f"{types[parent['TypeID']]} {parent['ID']} ({label}, {size[parent['ID']]} locations, {span(fragment)})")
       for end, number in (("Source", link["SourceID"]), ("Target", link["TargetID"])):
           half = sections(number)
           outside = sorted(set(half) - set(fragment))
           print(f"    {'from' if end == 'Source' else 'to'} {types[link[end]['TypeID']]} {number}: {span(half)}"
                 + (f", go to location {half[min(half)]}" if half else "")
                 + (f"; the fragment has no location on {', '.join(f'{z:g}' for z in outside)}" if outside else ""))
   print(f"fragments holding both halves of a link with a direction: {found}")
   ```

It takes about 20 seconds for all of RC1. It reads no volume positions, so RC1's stale positions don't affect it
({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

Example on RC1, checked 2026-12-07 (shortened):

```text
Cell 112447 (no label, 3 locations, sections 270-272)
    from Postsynapse 112452: sections 270-270, go to location 1171245
    to Postsynapse 112448: sections 272-272, go to location 1171234
Cell 169678 (AC, 7 locations, sections 204-211)
    from Postsynapse 169687: sections 210-212, go to location 1437835; the fragment has no location on 212
    to Conventional 169686: sections 205-210, go to location 1437834
...
Cell 94930 (no label, 11 locations, sections 246-256)
    from Conventional 133103: sections 246-249, go to location 1318867
    to Postsynapse 133102: sections 246-249, go to location 1318866
...
Cell 109565 (AC, 13 locations, sections 174-186)
    from Ribbon Synapse 109652: sections 186-186, go to location 1154981
    to Postsynapse 109653: sections 185-186, go to location 1155043
...
fragments holding both halves of a link with a direction: 17
```

The type names and labels are RC1's; on another volume the script prints that volume's.

### Read the output

- **The first line** names the fragment: its type, number, label (`no label` when it has none), how many locations
  it has and the sections they span.
- **`from`** is the link's source, normally the presynaptic half; **`to`** is its target, the postsynaptic half.
  Each gives the half's sections and a location on its first section.
- **`the fragment has no location on ...`**: the half goes on past the fragment's own sections. Look there first:
  the half may follow the other cell.
- **Two halves of one type** (two postsynaptic halves), **or halves on different sections**: the link does not join
  the two halves of one synapse. Use the table in
  [Audit same-cell chemical synapses](audit-same-cell-chemical-synapses-autapse-or-merged-cells.md#same-cell-synapse-patterns)
  (one half of the wrong type, or a link between two places) instead of the steps below.
- **A link the volume usually draws the other way** (a postsynaptic half as source): check the direction as on the
  audit page before you move anything.

## 2. Decide which half is wrong

For each fragment in the list:

1. In Viking, press **F12**, type the location number and press **Enter**. Viking centres on that half.
2. Find the cleft between the two halves. Step one section at a time with **+** and **-** across the halves'
   sections and two or three beyond. Don't use **Shift+Plus** here: it skips ten sections.
3. Find the fragment's own profile. Its circles or outlines sit on one process; follow them on the sections with no
   synapse, where only that process is under them. If the fragment's circle covers both sides of the cleft, point at
   it and press **Del** to hide it for a while; nothing is deleted, and **Insert** over the spot brings it back.
4. Read the cleft ([Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md)):
   the presynaptic side has the vesicle cloud (and the ribbon, for a ribbon synapse); the postsynaptic side has the
   density.
5. Decide:

   | What you see | Wrong half |
   | --- | --- |
   | The fragment's process holds the vesicles | The postsynaptic half: it belongs to the process across the cleft |
   | The fragment's process holds the density | The presynaptic half: it belongs to the process across the cleft |
   | No synapse there at all, on any section | Both halves: delete each from the fragment's **Child Structures** tab ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md), "Delete the old half") |
   | You can't tell which process the fragment is | Neither yet: tag one half `Questionable` with **Shift+Q** and write what you saw in the fragment's notes ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)) |

## 3. Move the wrong half

(fragment-both-halves-move)=
### The process across the cleft is a traced cell

1. Right double-click a line of the wrong half and choose **Change Parent...**.
2. A line labelled "Select New Parent" follows the mouse. Move onto that cell's circle or outline, on this section or
   the next, and click.

Viking saves the new parent at once. Every line of the half moves with it; its link, tags and notes stay, and the
link now joins two cells. **Change Parent...** needs Viking 1.2.157 or later; on older Viking, delete the half and
place it again as in
[Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md).

### Nobody has traced the process across the cleft

1. Put the mouse inside that process, on a section where the half is, and press **C** (**Annotate Cell with
   Circle**; check the key on your volume in [Keyboard shortcuts](../reference/viking/client/shortcuts.md)). Size the
   circle to the membrane and click.
2. Move the wrong half onto the new cell as above.
3. Trace the new cell on, or leave a note on it saying where it came from, so it is found later
   ([Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md)).
   Until someone traces it, the new cell is a fragment too.

After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump
clears the location Viking continues from. **Backspace** returns to the location you edited last and keeps it.

### The fragment is part of a traced cell

Fix the half first, then join the fragment to its cell
([Split or merge a cell](split-or-merge-a-cell.md),
[Link the pieces a merge left apart](link-the-pieces-a-merge-left-apart.md)). Merging first would carry the same-cell
link into the whole cell.

### Someone else's fragment

A half or fragment another annotator placed is theirs to move unless you are sure: write what you found in the
fragment's notes and tell them
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

When you are done, run the script again: the fragments you fixed are gone from the list.

## RC1 example

The labels and types here are RC1's ([Which labels to trust](../explanation/which-labels-to-trust.md)); they show
the patterns, not a rule for your volume.

- **Cell 94930** has no label and 11 locations. Both halves of a **Conventional** synapse, 133103 onto **Postsynapse**
  133102, are its children on sections 246 to 249. Press **F12**, enter `1318867` (section 246), and find which side
  of the cleft the fragment's circles follow.
- **Cell 109565** is labelled `AC` (RC1's broad label for an amacrine cell) and holds a **Ribbon Synapse** 109652 and
  its **Postsynapse** 109653. In the retina, ribbons sit in photoreceptor and bipolar cell terminals, so either the
  ribbon half belongs to the terminal across the cleft or the fragment's label is wrong. The tissue decides which.
- **Cell 112447** has two **Postsynapse** halves linked, on sections 270 and 272: not two halves of one synapse. Use
  the audit page's table.

% check: odata Locations(1318867)?$select=ID,ParentID,Z
```json
{"ID": 1318867, "ParentID": 133103, "Z": 246}
```

% check: odata Locations(1154981)?$select=ID,ParentID,Z
```json
{"ID": 1154981, "ParentID": 109652, "Z": 186}
```

These were the data on 2026-12-07; someone may have fixed them since.

## Limits

- **`max_locations` is a choice.** A larger parent is not listed here; the audit page lists every same-parent link.
- **Gap junctions are left out.** A gap junction's link is two-way between halves of one type. Same-cell gap
  junctions have their own page:
  [Audit a cell's self gap junctions](audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md).
- **A half on a wrong fragment whose partner is elsewhere is not found.** This page finds only halves that share a
  parent with their partner. [Find child structures on the wrong cell](find-child-structures-on-the-wrong-cell.md)
  finds halves that sit off their cell.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name in `odata`. | Open the `odata` URL with `/StructureTypes` in a browser and read the error. |
| `fragments holding both halves of a link with a direction: 0` | None on this volume, or `max_locations` is lower than your fragments' size. | Raise `max_locations`, or use the audit page's query for every cell. |
| No **Change Parent...** on the menu | Viking older than 1.2.157, or you right double-clicked the fragment's circle, which has no parent. | Right double-click the half's line; on older Viking, delete and redraw ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)). |
| **Parent refused**: `That structure cannot be the parent: {reason}.` | The structure under the mouse is not of a type the half may sit under, for example the other half. | Move onto the cell's circle or outline, not onto a synapse line. |
| **Parent not changed**: `The server did not confirm the new parent of structure {number}, so it was probably not changed (it was #{old}).` | The connection failed, or you have no write rights on the volume. | Check your connection and sign-in, then try again. |
| A fragment you fixed is still listed | Viking saved after the script read the volume, or the change did not save. | Run the script again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |

<!-- media wanted: RC1 fragment 94930 near section 246: the fragment's circle over the cleft, the Conventional and
Postsynapse lines, then Change Parent... onto the process across the cleft; needs Viking 1.2.157 and a runner op
menu (record mode saves nothing). -->
