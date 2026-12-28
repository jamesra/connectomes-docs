---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureGeneralPage.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureLocationsPage.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureChildStructuresPage.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureLocationRow.cs (IsUnverifiedTerminal, Section)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureListODataQuery.cs (Num Links = SourceOfLinks + TargetOfLinks)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureRow.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Unmarked process terminals)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/CellOverlap/CellOverlapOverlay.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/CellOverlap/AssignOverlapAction.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/CellOverlap/CellOverlapIndex.cs (outlines only)
  - Viking-Net4.8:Clients/WebAnnotationModel/Objects/LocationObj.cs (AllowsInteriorHoles)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/ODataListLoad.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Check, Done, Needs Work, Questionable tags and keys)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/VolumeAccessRoles.cs
  - "connectomes-docs:source/how-to/find-and-fix-common-tracing-mistakes.md and find-and-clean-up-duplicate-synapse-halves.md (their scripts, linked as steps 9 and 10)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(180)/Locations, /LocationLinks, /Children with SourceOfLinks and TargetOfLinks, StructureTypes; 2026-12-06)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
  - "viking-net48:Clients/Viking/WebAnnotation/ViewModel/LocationLinksMenu.cs at 6f2b4887a"
---

# Review a finished cell

A checklist for checking a cell someone marked `Check` or `Done`: its ends, its links between sections, its
synapses and gap junctions, and its label and tags, using what Viking and the volume's OData service show today.

The rules a cell is checked against are in [Annotation conventions](../explanation/annotation-conventions.md). This
page only shows where to look. Why it matters: a reviewed cell goes into analyses as a fact. An unmarked end, a
missed link or a synapse half with no partner changes its length, its branching or its place in the circuit, and
nobody downstream can see that from the exported data.

## Before you start

1. Find the cell: list the **Cell** type and sort by **Attributes** to find the cells tagged `Check`
   ([List the structures of a type](list-structures-by-type.md)), or go to it by number
   ([Find a cell](find-a-cell.md)).
2. Read the cell's **Notes** tab: the tracer may say what is left or doubtful
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)).
3. Check that nobody is still working on it: no `In Progress:` tag under its number
   ([Work alongside other annotators](work-alongside-other-annotators.md)).

## The checklist

Do each step on the cell's **Properties** window (right double-click any of its locations, **Properties**) unless it says
otherwise. A middle double-click opens the same menu (on a pen, a side button set to **Middle Click**:
[Set up a pen tablet](set-up-a-pen-tablet.md)). Write what you find in the cell's notes as you go.

| # | Check | Where | Pass when |
| --- | --- | --- | --- |
| 1 | The cell has a class label | **General** tab, **Label:** | The label is filled in and matches the cell's shape and its partners. |
| 2 | Every end is marked | **Locations** tab, sort by **IsUnverifiedTerminal** | No `True` rows ({ref}`find-unfinished-branches`). |
| 3 | The cell is one piece | Review script below, `pieces` | One piece. |
| 4 | No unexplained jumps between sections | Review script below, links by sections skipped | Every long jump crosses damaged or missing sections, or the cell is not visible on the sections skipped. |
| 5 | Synapses and gap junctions are linked | **Child Structures** tab, sort by **Num Links** | Every synapse or gap junction half with `0` is one whose partner cell is not traced yet, and the notes say so. |
| 6 | Each child is on the right cell and of the right type | **Child Structures** tab, sort by **Type**; double-click rows to look | Each child sits on this cell's membrane and its type matches what you see ([Recognise structures](../explanation/recognise-structures.md)). |
| 7 | No outline overlaps another cell's | Step through the sections with **=** and **-** | No checkerboard areas on the cell. |
| 8 | Doubtful spots are resolved | Locations tagged `Questionable` (review script), the notes | Each one is fixed, or the reason it stays is in the notes. |
| 9 | Links point the right way | Link-check script ([Find and fix common tracing mistakes](find-and-fix-common-tracing-mistakes.md), "Check a cell's links with a script") | It prints no link. |
| 10 | No synapse is annotated twice | Duplicate-halves script ([Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md), "List the candidates for one cell") | Every pair it lists is removed, merged, or explained in the notes. |

### 2. Ends

A location with one link or none, and no end mark, is an end nobody finished. Its number is drawn in orange, and a ` ?` follows the ID in its label. For each
`True` row: double-click it, then continue the tracing or mark the end. Which mark to use, and the right double-click list
**Unmarked process terminals**: [Mark the ends of a cell](mark-the-ends-of-a-cell.md).

### 3 and 4. Pieces and jumps between sections

Viking's tables do not show how a cell's locations are linked across sections. The review script below reads the
links from the volume's public OData service and lists:

- **pieces**: groups of locations that no link joins to the rest of the cell. A second piece is usually a missed link
  or a fragment traced separately.
- **links by sections skipped**: `0` is a link between neighbouring sections, `1` skips one section number, and so on.
  Section numbers missing from the volume count here; the script in
  [recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)
  leaves them out. The
  circle tracing often placed locations on alternating sections, and links skip damaged sections
  ([Annotation conventions](../explanation/annotation-conventions.md)), so `1` is common. The script prints each
  link that skips two or more sections.

For each piece and each long jump:

1. Type the location number into **Annotation → Go to Location ID** (**F12**).
2. Step through the sections the jump crosses. If the cell is visible there, the tracing missed it.
3. To fill a jump: right double-click a location the link joins, **Links**, the partner's row, **Delete Link** (**Go to** on that row jumps to the partner; [how](move-or-delete-an-annotation-another-annotator-made.md)); continue the cell from one end across the skipped sections;
   then link the last new location to the other end
   ([Link locations](trace-a-cell-and-its-connections.md)).
4. To join a piece: link its nearest location to the main piece the same way.

### 5. Synapse and gap junction partners

A child with `0` under **Num Links** has no {term}`structure link`. A synapse half with no link is missing from every
network export. For each such row of a synapse or gap junction type:

1. Double-click the row to go there.
2. If the partner cell is traced, place the partner half on it and link the two
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).
3. If it is not, leave it and say so in the notes, or start the partner yourself
   ([Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md)).

A ribbon cluster never has a link; one that does is a ribbon synapse typed as a cluster or a link made by mistake
([Mark ribbon material that is not a synapse](mark-ribbon-clusters-and-loops.md)).

Many child types never link (organelles, boundaries, markers). Which types may link to which:
{ref}`Structure types and links, "Which types may link" <which-types-may-link>`.

### 7. Overlaps with other cells

Viking draws an area where two cells' outlines overlap as a checkerboard of the two cells' colours. Right double-click
it and choose **Give overlap to** the cell the area belongs to
([Draw outlines](draw-outlines-pen-and-segmentation.md)). Circles are not checked; only outlines are.

### 9 and 10. Link directions and duplicate halves

A link drawn backwards, or one synapse annotated twice, looks the same in the viewer as a correct one. Two more
scripts find them; like the review script below they read the public OData service and change nothing. Set `cell` in
each to the cell you review:

- [Find and fix common tracing mistakes](find-and-fix-common-tracing-mistakes.md), "Check a cell's links with a
  script": synapses linked backwards or both ways, gap junctions linked one way, both halves on one cell.
- [Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md), "List the candidates
  for one cell": pairs of halves that may be one synapse. Fix the links (step 9) first; a merge needs Review rights
  (below).

Each page says what every printed line means and how to fix it.

## Run the review script

The script reads one cell from the volume's public OData service; it needs no account and no Viking. It changes
nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python`, and paste the script. Change `cell` to the cell you review (cell 180 is a CBb6 ON cone bipolar
   cell in RC1); for another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import requests
   from collections import Counter
   from xml.etree import ElementTree

   odata = "https://websvc.codepharm.net/RC1/OData"
   cell = 180

   def get(path):
       return requests.get(f"{odata}/{path}", timeout=120).json()["value"]

   def tag_names(xml):
       try:
           return {a.get("Name") for a in ElementTree.fromstring(xml).iter("Attrib")} if xml else set()
       except ElementTree.ParseError:  # a few old locations hold a bare ";" instead of XML
           return set()

   locations = {loc["ID"]: loc for loc in get(f"Structures({cell})/Locations?$select=ID,Z,Tags")}
   links = [(l["A"], l["B"]) for l in get(f"Structures({cell})/LocationLinks")
            if l["A"] in locations and l["B"] in locations]

   # Links by how many sections they skip; print those that skip two or more
   skips = Counter(abs(locations[a]["Z"] - locations[b]["Z"]) - 1 for a, b in links)
   print("links by sections skipped:", dict(sorted(skips.items())))
   for a, b in links:
       za, zb = sorted((locations[a]["Z"], locations[b]["Z"]))
       if zb - za > 2:
           print(f"  location {a} on section {za:g} to {b} on section {zb:g}")

   # Pieces: groups of locations that no link joins
   neighbours = {i: set() for i in locations}
   for a, b in links:
       neighbours[a].add(b)
       neighbours[b].add(a)

   pieces, seen = [], set()
   for start in locations:
       if start in seen:
           continue
       piece, todo = [], [start]
       seen.add(start)
       while todo:
           i = todo.pop()
           piece.append(i)
           for j in neighbours[i] - seen:
               seen.add(j)
               todo.append(j)
       pieces.append(piece)

   pieces.sort(key=len, reverse=True)
   print("pieces:", len(pieces))
   for piece in pieces[1:]:
       print(f"  {len(piece)} locations, one of them location {min(piece)}")

   # Locations tagged Questionable
   print("Questionable:", [i for i, loc in locations.items() if "Questionable" in tag_names(loc["Tags"])])

   # Child structures with no structure link, by type
   types = {t["ID"]: t["Name"].strip() for t in get("StructureTypes?$select=ID,Name")}
   children = get(f"Structures({cell})/Children?$select=ID,TypeID"
                  "&$expand=SourceOfLinks($select=SourceID),TargetOfLinks($select=TargetID)")
   unlinked = Counter(types[c["TypeID"]] for c in children
                      if not c["SourceOfLinks"] and not c["TargetOfLinks"])
   print("children with no structure link:", dict(unlinked))
   ```

It prints the four lists. Location numbers go into **Go to Location ID**; the children with no link are the same rows as
`0` under **Num Links** in step 5, counted by type.

The same data as a skeleton file, with each unmarked tip listed:
[Get a cell's skeleton in Python](get-a-cell-skeleton.md).

## Finish the review

1. Put the mouse on the cell and set its status tag:
   - Passed: press **Shift+F4** (on RC1: no key, [RC1's keys](https://github.com/jamesra/Viking/blob/dev/guides/explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md#rc1s-keys-that-differ-from-the-repo-file)) to remove `Check`, then **F8** for `Done: <your user name>`.
   - Not passed: press **F9** to set {term}`Needs Work` (`Needs Work: <your user name>`), and leave `Check` or `Done` as the team agrees.
2. In the cell's **Notes**, write what you checked, what you fixed and what is left, with positions (**Ctrl+C** over
   a spot copies it; [Share a location](share-a-location.md)).

A status key removes a tag of that name whoever set it, and adds it when there is none
([Work alongside other annotators](work-alongside-other-annotators.md)).

## Fixes that need Review rights

Splitting a cell traced into a neighbour, merging two structures that are one cell, and deleting a structure someone
else last edited need **Review** rights on the volume. Without them, write the fix in the cell's notes (the location
or link, and what should happen) and tag the cell **Needs Work**; a reviewer does it. Which actions need Review:
[Work alongside other annotators](work-alongside-other-annotators.md). With Review rights, the **Review Changes**
tab lists recent edits to check.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `Could not load the {rows}: {reason}.` or `Loaded {n} {rows}, then the rest failed: {reason}.` on the **Locations** or **Child Structures** tab | The volume's OData service did not answer. | Click **Retry**; see [List the structures of a type](list-structures-by-type.md). |
| The script stops with `KeyError: 'value'` | The OData service answered with an error, for example a wrong volume name or cell number. | Open the `odata` URL with `/Structures(<cell>)` in a browser and read the error. |
| **Unmarked process terminals** lists an end that is tagged **Untraceable** | That list counts only **Terminal** and **Off Edge**. | Use the **Locations** tab, which counts the tags too. |
| The script shows a second piece, but in Viking the locations look linked | The link joins a location of another structure (a link drawn to the wrong cell). The script ignores those. | Go to the piece; delete the wrong link and link to this cell's location. |
