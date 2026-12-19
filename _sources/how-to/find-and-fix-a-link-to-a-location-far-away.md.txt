---
page-kind: how-to
sources:
  - "Viking-Net4.8 at 50235bfb6, the Viking 1.2.158 release commit, for every Viking-Net4.8 entry below"
  - "connectomes-docs:media/scripts/cell_skeleton.py (get_all, volume_scale)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLinkView.cs (LinkContextMenu: Go to partner <ID> pans to the far end on the section on screen; end labels; a link is pickable only where it is drawn)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLink_ContextMenuView.cs (Delete Link, Split structure on a link's line or arrow marker)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/SectionLocationLinksAnnotationsViewModel.cs (a link is drawn on a section when one end is on it and both ends are loaded)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on a location's menu)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/DefaultCommand.cs (right double-click opens the menu of the annotation under the mouse)"
  - "Viking-Net4.8:.cursor/rules/annotation-volume-geometry.mdc (mosaic is the truth; stored volume positions are a cache)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Shift+Q Toggle Questionable Tag)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (F12 opens the goto location dialog; 'Location ID ... was not found in volume ...')"
  - "connectomes-docs:source/how-to/find-where-a-trace-left-its-cell.md, find-unlinked-location-islands-inside-a-cell.md, link-the-pieces-a-merge-left-apart.md, review-a-finished-cell.md, check-a-cells-links-after-its-sections-mosaic-was-replaced.md, make-one-section-look-different.md (linked, not repeated)"
  - "connectomes-docs:source/explanation/annotation-conventions.md (Hopscotch in older circle-traced cells)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Structures(284), (17527), (7279) Locations and LocationLinks; Locations(62790), (72834), (62791), (883594), (883595) with links; Locations on section 108 near cell 284; every cell labelled GAC Aii; read-only, 2026-12-07)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (sections 0 and 105 to 109 present)"
  - "viking-net48:Clients/Viking/WebAnnotation/ViewModel/LocationLinksMenu.cs at 6f2b4887a"
---

# Find and fix a link to a location far away

A read-only script that lists a cell's {term}`location link`s whose two locations lie more than a set distance apart
sideways (20 µm by default), and how to check each one in Viking and unlink or relink it.

A process moves sideways by about its own width, or less, from one section to the next. A link whose two
{term}`location`s lie tens of µm apart is not a process: it is a location placed or linked by mistake, far from the
cell. Viking shows the cell as it should be, so it is easy to miss, but every measure built on the links takes the
detour. The {term}`skeleton` gains a spike across the volume, the {term}`cable length` grows by twice the distance,
and a field size or a stratification profile takes in tissue the cell never reaches. On RC1 (2026-12-07), the two
links of one stray location of cell 284 make up 243 µm of the 777 µm summed over all its links.

Shorter mistakes have their own pages:

- a step of a few radii into a neighbouring process:
  [Find where a trace left its cell](find-where-a-trace-left-its-cell.md);
- a location no link joins to the cell:
  [Find unlinked location islands inside a cell](find-unlinked-location-islands-inside-a-cell.md);
- large pieces no link joins: [Link the pieces a merge left apart](link-the-pieces-a-merge-left-apart.md);
- links across skipped sections: [Review a finished cell](review-a-finished-cell.md), items 3 and 4.

## What the script lists

For each link of each cell in `cells`, the sideways distance between the two locations' centres in
{term}`volume space`, whatever sections they are on. A link longer than `longest_um` is listed, with two notes that
point to the fix:

- **detour**: one end has exactly two links and both are long, while the two locations it links lie close together.
  That location is out of place; the cell runs straight past it. The note says whether the two are also linked to
  each other.
- **deleting this link splits the cell**: no other path of links joins its two ends, and how many locations each
  side keeps. A side of 1 is a single stray location.

The distances use the stored volume positions. Keep `longest_um` well above the sideways step of a process
between two sections; 20 µm is.

## 1. Run the script

It reads the volume's public {term}`OData` service. It needs no account and no Viking, and it changes nothing.

1. Make a folder and open a terminal in it. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>` into the folder. The script uses its
   OData reader and the volume's scale.
3. Start `python` in the folder and paste the script. Set `cells` to your cells. For another volume, change `RC1` in
   `odata`.

   % check: run
   ```python
   from cell_skeleton import get_all, volume_scale

   odata = "https://websvc.codepharm.net/RC1/OData"
   cells = [284, 17527]  # the cells to check
   longest_um = 20       # list links whose two locations lie more than this far apart sideways, in µm

   nm = volume_scale(odata)[0]  # nm per volume pixel

   def apart_um(a, b):
       """Sideways distance between two locations' centres in volume space, in µm; sections are ignored."""
       return ((a["VolumeX"] - b["VolumeX"]) ** 2 + (a["VolumeY"] - b["VolumeY"]) ** 2) ** 0.5 * nm / 1000

   def pieces(locs, links, cut=None):
       """For each location: (its linked piece, the number of locations in that piece), with the link `cut` left out."""
       group = {i: i for i in locs}
       def root(i):
           while group[i] != i:
               group[i] = group[group[i]]
               i = group[i]
           return i
       for link in links:
           if link != cut:
               group[root(link[0])] = root(link[1])
       sizes = {}
       for i in locs:
           sizes[root(i)] = sizes.get(root(i), 0) + 1
       return {i: (root(i), sizes[root(i)]) for i in locs}

   def check(cell):
       locs = {l["ID"]: l for l in get_all(f"{odata}/Structures({cell})/Locations", {"$select": "ID,Z,VolumeX,VolumeY"})}
       links = [(e["A"], e["B"]) for e in get_all(f"{odata}/Structures({cell})/LocationLinks", {"$select": "A,B"})
                if e["A"] in locs and e["B"] in locs]
       partners = {i: set() for i in locs}
       for a, b in links:
           partners[a].add(b)
           partners[b].add(a)
       count = len({piece for piece, _ in pieces(locs, links).values()})
       long = sorted(((apart_um(locs[a], locs[b]), (a, b)) for a, b in links), reverse=True)
       long = [(d, link) for d, link in long if d > longest_um]
       print(f"cell {cell}: {len(links)} links, {count} linked piece(s), {len(long)} longer than {longest_um} µm")
       for d, link in long:
           a, b = sorted((locs[link[0]], locs[link[1]]), key=lambda l: l["Z"])
           print(f"  location {a['ID']} (section {a['Z']:g}) to {b['ID']} (section {b['Z']:g}): {d:.1f} µm apart, "
                 f"{b['Z'] - a['Z']:g} section(s) up")
           for end in (a, b):  # a location whose two links both go far is itself out of place: a detour
               near = [locs[p] for p in partners[end["ID"]]]
               if len(near) == 2 and min(apart_um(end, n) for n in near) > longest_um:
                   joined = "linked to each other too" if near[1]["ID"] in partners[near[0]["ID"]] else "not linked to each other"
                   print(f"    {end['ID']} is a detour: the two locations it links, {near[0]['ID']} and {near[1]['ID']}, "
                         f"are {apart_um(*near):.1f} µm apart and {joined}")
           after = pieces(locs, links, cut=link)
           if after[a["ID"]][0] != after[b["ID"]][0]:
               print(f"    deleting this link splits the cell: {a['ID']} stays in a piece of {after[a['ID']][1]} location(s), "
                     f"{b['ID']} in a piece of {after[b['ID']][1]}")

   for cell in cells:
       check(cell)
   ```

   It takes a second or two per cell.

Example on RC1, checked 2026-12-12:

```text
cell 284: 1747 links, 3 linked piece(s), 2 longer than 20 µm
  location 62790 (section 107) to 72834 (section 108): 121.5 µm apart, 1 section(s) up
    72834 is a detour: the two locations it links, 62790 and 62791, are 0.2 µm apart and linked to each other too
  location 72834 (section 108) to 62791 (section 109): 121.4 µm apart, 1 section(s) up
    72834 is a detour: the two locations it links, 62790 and 62791, are 0.2 µm apart and linked to each other too
cell 17527: 348 links, 1 linked piece(s), 1 longer than 20 µm
  location 883595 (section 0) to 883594 (section 170): 88.4 µm apart, 170 section(s) up
    deleting this link splits the cell: 883595 stays in a piece of 1 location(s), 883594 in a piece of 348
```

To check a whole class, set `cells` from a label and run `check` again in the same session. On RC1 the 82 cells
labelled `GAC Aii` take about a minute:

% check: skip about a minute over 82 cells; the block above runs the same check function
```python
cells = [s["ID"] for s in get_all(f"{odata}/Structures", {"$filter": "Label eq 'GAC Aii'", "$select": "ID"})]
for cell in cells:
    check(cell)
```

On those 82 cells (65,841 links, 2026-12-12) half the links are shorter than 0.13 µm and 99 % shorter than 3.3 µm.
Only the three links above are longer than 20 µm; the next longest is 18.7 µm.

### Read the output

| Line | What it tells you | What it usually means |
| --- | --- | --- |
| `location A (section m) to B (section n): ... µm apart, k section(s) up` | One long link, lower section first. | Look at both ends in Viking. `k` far above 1 is a link across many sections. |
| `... is a detour ... linked to each other too` | The middle location adds nothing: its two neighbours are already joined. | A stray location. Delete it; nothing needs relinking. Cell 284's 72834 gives this note. |
| `... is a detour ... not linked to each other` | The cell's path runs through the stray location. | Delete it, then trace the cell's own profile on that section and link it on both sides. |
| `deleting this link splits the cell: ... a piece of 1` | A single location hangs on the end of the long link. | A stray location. Delete it. Cell 17527's 883595 gives this note. |
| `deleting this link splits the cell` with two large pieces | The long link is the only thing that holds two real parts of the cell together. | The two parts may be one cell joined in the wrong place, or two cells. Look before you change anything. |
| No `detour` and no `splits` note | Other links already join both ends some other way. | Delete the link, or the stray location at its far end. |

## 2. Check it in Viking

Viking draws every location from its {term}`mosaic space` shape through the current registration, so what you see is
where the location really is; the script's µm are from stored positions.

1. Press **F12**, type the location number on the cell's side (for cell 284, `62790`) and press **Enter**. Viking
   centres on it.
2. Right double-click the location and point at **Links**. The submenu has one row per linked location, labelled
   `<section>: <ID>`, so a row for a far section is the long link ([Links submenu](move-or-delete-an-annotation-another-annotator-made.md)).
3. Choose that row, then **Go to**. Viking jumps to the far location on its own section, which is reached even when
   no line is drawn to it. Look at what it sits on: another cell's profile, empty space, a membrane, or the cell
   itself (a branch you did not expect). A long link that is drawn also has a line you can right double-click, with
   **Go to partner**, **Delete Link** and **Split structure**.
4. Go back with **F12** and the first number, and step with **=** and **-** across the sections the link spans.
   Follow the cell's own process: does it run straight past, as the detour note says?

A link across many sections (cell 17527's runs 170 sections) may not be drawn at all: Viking draws a link on a
section only when the locations at both ends are loaded, which for the section on screen are its own and those of
the sections above and below. The **Links** submenu lists it anyway: choose its row, then **Go to**. (Or go to the
far location with **F12**, `883595`.)

## 3. Unlink and relink

| What you see in Viking | What to do |
| --- | --- |
| The far location is a stray: on empty space, on a membrane, or on another cell's profile, and the cell runs straight past (a detour, or a piece of 1) | Go to the stray location, right double-click it and choose **Delete**. That removes the location and all its links, and relinks nothing. If the detour note said `not linked to each other`, trace the cell's own profile on that section ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Continue onto the next section") and link it to the locations on both sides ("Link locations"). |
| The far location is real tissue of this cell, another branch, but linked to the wrong location | Right double-click a location the link joins, point at **Links**, choose the far partner's row and then **Delete Link**. Then link each end to its own neighbour on the next section. Where the sections between are damaged or blank, set **Reference Above** or **Reference Below** as in [Link the pieces a merge left apart](link-the-pieces-a-merge-left-apart.md), "Make each link in Viking". |
| The far location starts a run of locations on another cell, so the long link joins two cells | Don't delete those locations: they are someone's tracing. Split the cell at the long link: right double-click it and choose **Split structure** ([Fix a cell traced into its neighbour](split-or-merge-a-cell.md)). Splitting needs Review rights; without them, write the two location numbers in the cell's notes and ask a reviewer. |
| Many long links into one section, all the same way | The section, not the tracing, moved: its mosaic was replaced, or its stored positions are out of date. Don't change the links: [Check a cell's links after its section's mosaic was replaced](check-a-cells-links-after-its-sections-mosaic-was-replaced.md) and [What to do when many traces jump between two sections](what-to-do-when-many-traces-jump-between-two-sections.md). |
| You can't tell | Put the mouse on the far location and press **Shift+Q** to tag it **Questionable**, and write both location numbers and your doubt in the cell's notes ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). |

Then run the script again with `cells` set to the cell you fixed. The link is gone from the list, and the number of
linked pieces is the same as before, or smaller.

After the jump with **F12**, **Enter** places nothing until you click a location: the jump clears the location Viking
continues from. Deleting and linking need Annotate rights. A location another annotator placed is theirs to delete
unless you are sure
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)); a
delete you regret can be undone
([Undo an edit or get back a deleted annotation](undo-an-edit-or-get-back-a-deleted-annotation.md)).

Note: older cells drawn with circles may carry Hopscotch, circles that step back and forth between two neighbouring
sections along a process that runs in the section plane
([Annotation conventions](../explanation/annotation-conventions.md)). Each step is about a circle's width, far below
20 µm, so Hopscotch does not show here.

## Limits

- **One cell at a time, its own links.** A long {term}`structure link` between a synapse and its partner is not a
  location link and is not checked.
- **`longest_um` is a choice.** Lower it to 10 to see more; below that, short steps of a tangential process
  start to show, and [Find where a trace left its cell](find-where-a-trace-left-its-cell.md) judges
  those better.
- **Sideways only.** A link across many sections whose ends sit one above the other is not listed; those are in
  [Review a finished cell](review-a-finished-cell.md).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'cell_skeleton'` | `cell_skeleton.py` is not in the folder where you started `python`. | Download it into that folder (step 2), or start `python` there. |
| `ModuleNotFoundError: No module named 'requests'` | Step 1 ran in another Python, or not at all. | Run step 1 with the same `python` you start in step 3. |
| `requests.exceptions.HTTPError: 404 Client Error: Not Found for url: ...` | The volume name in `odata` is wrong. | Use the volume's name as in its OData address. |
| `cell ...: 0 links, 0 linked piece(s), 0 longer than 20 µm` | No such cell on this volume, or a cell of one location. | Check the cell number, and that `odata` names the volume the cell is on. |
| `Location ID ... was not found in volume ...` after **F12** | Viking is open on another volume, or the location was deleted since the script ran. | Open the right volume; run the script again. |
| The right double-click opens the location's menu, not the link's | The click landed on the circle, or on the faded middle of the line, which cannot be picked until the mouse is on the link. | Move the mouse onto the line just outside the circle, where it is strongest, then right double-click. |
| A link you fixed is still listed | The change did not save, or the script read the volume first. | Run it again; if it stays, see [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
