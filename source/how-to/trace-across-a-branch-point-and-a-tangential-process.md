---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnContinueLastTrace, OnMouseDown, ReturnToLastEditedLocation, key table)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs (LastEditedAnnotationID, CanContinueLastTrace)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/CreateNewLinkedLocation.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/CreateNewLinkedLocationCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationCircleView.cs (GetMouseClickActionForPositionOnAnnotation)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLinkView.cs (IsValidLocationLinkTarget)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (LinkRefusal)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkAnnotationsCommand.cs
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs (_CreateLocationLink)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureLocationRow.cs (IsUnverifiedTerminal)
  - "connectomes-docs:source/reference/viking/client/VikingUsage_MarshakLab2014.pdf (pages 9, 11, 16, 18)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(180)/Locations and /LocationLinks; Locations(6050, 6049, 784047, 784052, 784050, 784049, 402564); LocationLinks; Scale(); 2026-12-06)"
---

# Trace across a branch point and a tangential process

How to link a cell's locations where a process forks, and where a process runs along the section instead of through
it, so the cell's skeleton has the right shape.

The rules are in [Annotation conventions](../explanation/annotation-conventions.md) (sections "Branches" and
"One disc per section"); the basic keys are in [Trace a cell and its connections](trace-a-cell-and-its-connections.md).
This page covers the two places where those keys most often make a wrong link.

Why it matters: the location links are the cell's skeleton. A branch point linked to the wrong location moves a
whole branch, with its synapses, to another place on the cell, and changes every path length measured through it
([Measure distance along the cable](measure-distance-along-the-cable.md)). A process traced as unlinked pieces
counts as separate fragments.

## Two Viking rules to know first

- **Enter, F3, and a left click on empty tissue** (Pen Mode off) place a new location linked to the **location you
  placed last**, wherever it is, as long as it is on another section. Moving to another branch does not change which
  location that is.
- **A link always joins two sections.** Viking refuses a link between two locations of one cell on the same section:
  `Cannot link: both annotations belong to one structure on one section; link them across sections` (from Viking
  1.2.157, [not yet released](install-viking.md#viking-versions); before, the line stayed white and nothing happened).

## Trace across a branch point

A branch point is a location linked to three others. In RC1 most branch points have one link to one neighbouring
section and two links to the other: on the next section the process shows as two profiles, each with its own
location linked to the branch point.

Example, RC1 cell 180 (CBb6): location 6050 on section 266 links down to 6051 on section 265, and up to 6049 and
784047 on section 267, about 0.7 µm apart.

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Branch point movie: location 6050 of RC1 cell 180 on section 266, then its two branches on section 267, both linked to it. Text version below." poster="../_static/figures/viking-clips/branch-point-fork-still.png">
  <source src="../_static/figures/viking-clips/branch-point-fork.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/branch-point-fork.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/branch-point-fork.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: RC1 section 266 at location 6050 of cell 180, then section 267, where the cell has two locations, 6049 and 784047, both linked to 6050.


1. Trace the cell up to the last section where the process is one profile, and place its location there (the
   branch point).
2. Press **+** (or **-**) to the next section. The branch point shows as a circle with an arrow.
3. Put the mouse on the middle of the first branch and press **Enter**. The new location is linked to the branch
   point.
4. For the second branch, do **not** press **Enter**: that would link it to the first branch's new location, which
   is on this same section, so Viking does nothing. Instead drag from the branch point's arrow circle to the middle
   of the second branch and release. Viking places a circle there, linked to the branch point. In Pen Mode, draw a
   loop round the second branch through the arrow and click **Linked location** (over a circle's arrow from Viking 1.2.157).
5. Continue the second branch with **Enter**: it is now the location you placed last.
6. To go back to the first branch later, right double-click any location of the cell, **Unmarked process
   terminals**, and click the first branch's tip ({ref}`find-unfinished-branches`). On the next section, start
   with a drag from that tip's arrow, not **Enter**.

The trap is step 6. If you trace one branch for twenty sections, then return to the other branch's tip and press
**Enter**, the new location is linked to the end of the branch you just traced: a single link twenty sections
long, and the two branches joined in the wrong place. Delete that link (right double-click it, **Delete Link**) and
place the location again with a drag from the arrow.

A branch you notice only after tracing past it is added the same way: go to the section after the branch point and
drag from the branch point's arrow to the missed branch. In the example, 784047 was added years after 6049, from
6050.

## Trace a tangential process

A tangential process runs along the section, not through it. It shows as a long profile on one section, or on two
or three neighbouring ones, and then is gone. The annotation guide calls the way to trace it "Hopscotch": the
locations step along the process, alternating between two neighbouring sections, each linked to the one before.
Because a link must join two sections, this zigzag is also the only way to link locations along one stretch of
tissue.

Example, RC1 cell 180: locations 784052 (section 291), 784050 (292), 784049 (291) and 402564 (292) are linked in
that order. Each is 0.5 to 0.8 µm across the section from the one before, while the sections are 70 nm apart: the
process climbs about one section per half micrometre.

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Tangential process movie: locations of RC1 cell 180 alternate between sections 291 and 292, linked in a zigzag along the process. Text version below." poster="../_static/figures/viking-clips/tangential-hopscotch-still.png">
  <source src="../_static/figures/viking-clips/tangential-hopscotch.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/tangential-hopscotch.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/tangential-hopscotch.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: RC1 sections 291 and 292 at a process of cell 180 that runs along the section plane; its locations alternate between the two sections, linked in a zigzag.


1. Place a location at the start of the process on the section you are on (call it section N).
2. Press **+** to section N+1. Find the process on this section too: a tangential process is usually visible on both.
3. Put the mouse a little further along the process, about where the profile is centred on this section, and press
   **Enter**.
4. Press **-** back to section N, move further along, press **Enter**.
5. Repeat, alternating **+** and **-**, until the process leaves the two sections. Then go on section by section as
   usual.

Each **Enter** links to the location you placed last, which is on the other section, so the chain links itself.
Keep the step along the process short enough that each circle sits on the process, inside its membrane.

If the process branches inside the section, make the branch point one of the zigzag's locations and start the
second branch from it with a drag from its arrow, as for any branch.

## Check your work

The script lists every branch point of a cell with the sections of the locations linked to it, and names any branch
point with a link that jumps more than two sections (usually the **Enter** trap above). It reads the volume's public
OData service, needs no account, and changes nothing.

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
   cell = 180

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
   ```

`(-1, 1, 1)` is a branch point with one link down and two up, as in the example; `(-1, -1, 1)` is the same fork
the other way up. A step of `2` is a link across one skipped section, for example a damaged one. Put a location
number from a `check` line into **Goto Location** (**F12**) and look at its links.

For the whole cell (pieces, long jumps, unlinked children), use the script in
[Review a finished cell](review-a-finished-cell.md).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| **Enter** does nothing on the second branch | The location you placed last is on this section; Viking places nothing on the same section. | Drag from the branch point's arrow instead. |
| `Cannot link: both annotations belong to one structure on one section; link them across sections` | You dragged between two locations of the cell on one section. | Link each to a location on a neighbouring section. |
| **Link refused**: `No link was made: these annotations are already linked.` (Viking 1.2.157 and later; before, the line stays white and nothing is said) | The two locations are linked already. | Nothing to do. |
| A long link line runs across the view from a branch you are not on | **Enter** linked the new location to the end of another branch. | Right double-click the link, **Delete Link**; place the location again with a drag from the right arrow. |
| A branch tip stays orange after you continued it | The continuation was linked elsewhere, so the tip still has one link. | Check the new location's links; link it to the tip ([Link locations](trace-a-cell-and-its-connections.md)). |
| No arrow circle for the branch point on the next section | The branch point has an end mark (Terminal, Off Edge, Untraceable or Varicosity Cap), so Viking offers nothing to continue. | Remove the mark ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)). |
