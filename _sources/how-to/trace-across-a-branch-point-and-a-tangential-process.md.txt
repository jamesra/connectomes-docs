---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnContinueLastTrace, OnMouseDown, ReturnToLastEditedLocation, key table)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs (LastEditedAnnotationID, CanContinueLastTrace)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/CreateNewLinkedLocation.cs (TryCreate, links to the arrow's location)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/CreateNewLinkedLocationCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationActions.cs (CREATELINKEDLOCATION: Enter copies the last location's shape)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/AnnotationViewFactory.cs (CreateAdjacent: outlines on the adjacent section drawn as a marker circle)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationCircleView.cs (AdjacentLocationCircleView.GetPenActionsForShapeAnnotation, GetMouseClickActionForPositionOnAnnotation)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLinkView.cs (IsValidLocationLinkTarget, TryLinksOverlap, OverlapShape)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/SectionLocationLinksAnnotationsViewModel.cs (OverlappedAdjacentLocationIDs)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/OverlappedLocationLinkView.cs (left-drag creates a linked location)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Properties/Settings.Segmentation.cs (SegmentLinkedAnnotations)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (LinkRefusal)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkAnnotationsCommand.cs
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs (_CreateLocationLink)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureLocationRow.cs (IsUnverifiedTerminal)
  - "connectomes-docs:source/reference/viking/client/VikingUsage_MarshakLab2014.pdf (pages 9, 11, 16, 18)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(410)/Locations and /LocationLinks; Locations(201775, 201776, 201777, 201778, 315619, 315620, 315621, 315622); Scale(); 2026-12-07)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
  - "viking-net48:Clients/Viking/WebAnnotation/ViewModel/LocationLinksMenu.cs at 6f2b4887a"
---

# Trace across a branch point and a tangential process

How to link a cell's outlines where a process forks, and where a process runs along the section instead of through
it, so the cell's skeleton has the right shape.

The rules are in [Annotation conventions](../explanation/annotation-conventions.md) (sections "Branches" and
"One disc per section"); the basic keys and the pen are in [Trace a cell and its connections](trace-a-cell-and-its-connections.md)
and [Draw and correct cell outlines](draw-outlines-pen-and-segmentation.md). This page covers the two places where
links most often go wrong.

Why it matters: the location links are the cell's skeleton. A branch point linked to the wrong location moves a
whole branch, with its synapses, to another place on the cell, and changes every path length measured through it
([Measure distance along the cable](measure-distance-along-the-cable.md)). A process traced as unlinked pieces
counts as separate fragments.

## Rules to know first

- **One annotation per continuous region per section.** Each separate profile of the cell on a section gets exactly
  one location: one outline round the whole profile. Two locations of one cell inside one continuous profile are
  wrong, however long the profile is.
- **A link always joins two sections.** Viking refuses a link between two locations of one cell on the same section:
  `Cannot link: both annotations belong to one structure on one section; link them across sections`.
- **Linked location links to the arrow you drew over.** On the next section, a location of the section you left
  shows as a circle with an arrow, also when it is an outline. Once it is linked to a location on this section that
  it overlaps, it shows only as a small numbered link marker inside that location. In {term}`Pen Mode`, a closed loop drawn
  through the arrow
  offers **Linked location**, which saves the loop as a new outline linked to the arrow's location.
- **Enter, F3, and a left click on empty tissue** (Pen Mode off) place a new location linked to the **location you
  placed last**, wherever it is, as long as it is on another section: a copy of its shape, centred on the pointer.
  Moving to another branch does not change which location that is.

## Trace across a branch point

A branch point is a location linked to three others. Usually it has one link to one neighbouring section and two
links to the other: on the next section the process shows as two separate profiles, each with its own outline
linked to the branch point.

Example, RC1 cell 410 (labelled GAC Aii): outline 201776 on section 166 covers the process where it forks. It is
linked up to 201778 on section 167, and down to 201775 and 201777 on section 165, where the process has become two
profiles about 1.6 µm apart. Each profile on 165 has exactly one outline.

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Branch point movie: outline 201776 of RC1 cell 410 on section 166, then section 165, where the process is two separate profiles with one outline each, both linked to 201776. Text version below." poster="../_static/figures/viking-clips/branch-point-fork-still.png">
  <source src="../_static/figures/viking-clips/branch-point-fork.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/branch-point-fork.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/branch-point-fork.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: RC1 section 166 at cell 410. One purple outline, 201776, covers the process where it forks. Then
section 165: the same process is two separate profiles, one outline on each (201775 and 201777), both linked to
201776.

1. Trace the cell up to the last section where the process is one profile, and draw its outline there (the branch
   point).
2. Press **=** (or **-**) to the next section. The branch point shows as a circle with an arrow, between or over
   the two new profiles.
3. Turn Pen Mode on (`*`). Start a stroke on the branch point's arrow, run it out to the first branch's membrane,
   follow the membrane all the way round, and end past where you joined it. Click **Linked location**. The outline
   is saved, linked to the branch point.
4. For the second branch, look for the branch point's arrow again.
   - If it is still there, loop round the second profile through it, as in step 3. **Linked location** always links
     to the arrow the stroke crossed, so this branch is linked to the branch point too.
   - Usually it is gone: the first branch's outline overlaps the branch point's outline, so Viking shows the branch
     point only as a small numbered link marker inside the first branch's outline, and the pen does not hit it. Turn
     Pen Mode off and drag from that marker to the middle of the second branch. Viking places a copy of the branch
     point's outline there, linked to the branch point (with **Segment linked annotations** on, SAM2 first refits it;
     the pen buttons accept it). Then make it cover only the second profile: in Pen Mode, draw along the profile's
     membrane and click **Replace boundary** ([Draw and correct cell outlines](draw-outlines-pen-and-segmentation.md)).
5. On the next section, each branch's outline shows its own arrow. Continue each branch from its own arrow.

**Enter** is where the wrong links come from. It places a location linked to the location you placed last, so it
cannot start the second branch: the location you placed last is the first branch's outline, on this same section,
and Viking places nothing. Worse, if you trace one branch for twenty sections, then return to the other branch's tip
and press **Enter**, the new location is linked to the end of the branch you just traced: a single link twenty
sections long, and the two branches joined in the wrong place. Delete that link (right double-click it, **Delete
Link**) and draw the location again through the right arrow.

To find a branch you left, right double-click any location of the cell, **Unmarked process terminals**, and click
the branch's tip ({ref}`find-unfinished-branches`). A branch you notice only after tracing past it is added the same
way: go to the section after the branch point and start the missed branch from the branch point's arrow or link
marker, as in step 4.

## Trace a tangential process

A tangential process runs along the section, not through it. On each section it shows as one long, narrow profile,
shifted a little along from the section before. Trace it like any other process: one outline round the whole
profile on each section, linked section to section.

Example, RC1 cell 410: on sections 188, 189, 190 and 191 a process runs along the section for about 7.7 µm. Each
section has one outline round all of it (315622, 315621, 315620 and 315619), linked in that order.

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Tangential process movie: RC1 cell 410 on sections 188 to 191, where a process runs along the section; each section has one outline along the whole profile, linked to the next. Text version below." poster="../_static/figures/viking-clips/tangential-process-still.png">
  <source src="../_static/figures/viking-clips/tangential-process.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/tangential-process.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/tangential-process.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: RC1 sections 188 to 191 at a process of cell 410 that runs along the section plane, so each section
shows it as a long, narrow profile. On every section one purple outline covers the whole profile, and each outline
is linked to the one on the next section.

1. On the first section where the process runs along the section, zoom out until the whole profile is in view.
2. In Pen Mode, draw one loop along the profile's membrane, all the way round, through the arrow of the cell's
   location on the section before, and end past the start. Click **Linked location**.
3. Press **=** (or **-**) to the next section and do the same: one outline round the whole profile, drawn through
   the arrow of the outline you just made.
4. Repeat until the process turns through the sections again, then go on section by section as usual.

If the profile is too long for one stroke at a useful zoom, draw the outline at a coarser zoom and correct its
boundary afterwards ([Draw and correct cell outlines](draw-outlines-pen-and-segmentation.md)). Never split one
profile into several locations. If the process branches inside the section, the branch point is the outline whose
profile forks on the next section, as above.

```{note}
**Hopscotch.** In older circle-traced cells you will meet "Hopscotch": circles that step along a tangential process,
alternating between two neighbouring sections, each linked to the one before. Annotators did it so that the 3D
rendering of the time showed the process as a continuous tube, working around the rule of one annotation per
continuous region. It is no longer needed: outlines and the current rendering tools show a tangential process as it
is. Don't trace new cells this way. These zigzags will disappear as cells are migrated to polygon annotations.
```

## Check your work

The script lists every branch point of a cell with the sections of the locations linked to it, and names any branch
point with a link that jumps more than two sections (usually the **Enter** trap above). It also counts locations
whose two links both go to one neighbouring section, the shape Hopscotch leaves. It reads the volume's public OData
service, needs no account, and changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Change `cell` to your cell; for another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import requests
   from collections import Counter, defaultdict

   odata = "https://websvc.codepharm.net/RC1/OData"
   cell = 410

   def get(path):
       return requests.get(f"{odata}/{path}", timeout=120).json()["value"]

   section = {loc["ID"]: int(loc["Z"]) for loc in get(f"Structures({cell})/Locations?$select=ID,Z")}
   neighbours = defaultdict(list)
   for link in get(f"Structures({cell})/LocationLinks"):
       a, b = link["A"], link["B"]
       if a in section and b in section:
           neighbours[a].append(b)
           neighbours[b].append(a)

   shapes = Counter()
   for i, linked in neighbours.items():
       if len(linked) < 3:
           continue
       steps = tuple(sorted(section[j] - section[i] for j in linked))
       shapes[steps] += 1
       if any(abs(s) > 2 for s in steps):
           print(f"check branch point {i} on section {section[i]}: links to sections",
                 sorted(section[j] for j in linked))

   print("branch points by section steps to their linked locations:")
   for steps, n in shapes.most_common(5):
       print(f"  {steps}: {n}")

   turns = [i for i, linked in neighbours.items()
            if len(linked) == 2 and section[linked[0]] == section[linked[1]] != section[i]]
   print(len(turns), "locations with both links to one neighbouring section, e.g.", sorted(turns)[:5])
   ```

`(-1, 1, 1)` is a branch point with one link down and two up; `(-1, -1, 1)` is the same fork the other way up, as in
the example. A step of `2` is a link across one skipped section, for example a damaged one. Put a location number
from a `check` line into **Go to Location ID** (**F12**) and look at its links.

The last line counts locations whose two links go to the same neighbouring section. A few are a process that really
turns back through the sections; a run of them along one process is Hopscotch. Look at them in Viking; when you
retrace such a stretch with outlines, draw one outline per profile per section.

For the whole cell (pieces, long jumps, unlinked children), use the script in
[Review a finished cell](review-a-finished-cell.md).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| No **Linked location** button after the loop | The stroke did not cross the arrow, or did not cross itself. A loop that only encloses the arrow offers nothing. | Start the stroke on the arrow, and end it past where it joined the membrane. |
| **Enter** does nothing on the second branch | The location you placed last is on this section; Viking places nothing on the same section. | Start the second branch from the branch point's arrow or link marker (step 4 above). |
| The branch point's arrow is gone after the first branch | The first branch's outline overlaps the branch point, so the branch point shows only as a link marker inside it. | Pen Mode off, drag from that marker to the second branch (step 4 above). |
| `Cannot link: both annotations belong to one structure on one section; link them across sections` | You dragged between two locations of the cell on one section. | Link each to a location on a neighbouring section. If both cover one continuous profile, replace them with one outline. |
| **Link refused**: `No link was made: these annotations are already linked.` | The two locations are linked already. | Nothing to do. |
| A long link line runs across the view from a branch you are not on | **Enter** linked the new location to the end of another branch. | Right double-click a location the link joins, **Links**, the other branch's row, **Delete Link** ([how](move-or-delete-an-annotation-another-annotator-made.md)); draw the location again through the right arrow. |
| A branch tip stays orange after you continued it | The continuation was linked elsewhere, so the tip still has one link. | Check the new location's links; link it to the tip ([Link locations](trace-a-cell-and-its-connections.md)). |
| No arrow circle for the branch point on the next section | The branch point has an end mark (Terminal, Off Edge, Untraceable or Varicosity Cap), so Viking offers nothing to continue. | Remove the mark ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)). |

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
