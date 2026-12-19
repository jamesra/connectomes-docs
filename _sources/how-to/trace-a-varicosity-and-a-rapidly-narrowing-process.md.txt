---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnContinueLastTrace, OnMouseDown, key table)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs (LastEditedAnnotationID, CanContinueLastTrace)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationActions.cs (CREATELINKEDLOCATION for circles)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/TranslateLocationCommand.cs (TranslateCircleLocationCommand, middle click)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/TranslateScaleCommandBase.cs (TranslateScaleHelp, wheel)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/ResizeCircleCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationCircleView.cs (GetMouseClickActionForPositionOnAnnotation, RadiusToResizeCircle, RadiusToLinkCircle)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLinkView.cs (IsValidLocationLinkTarget)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/CreateNewLinkedLocationCommand.cs (same-section message)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Pen/ActionSelectionCanvasControl.cs (Linked location)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/AnnotationViewFactory.cs (CreateAdjacent: outlines on the adjacent section drawn as a marker circle)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Toggle VaricosityCap Tag, Shift+V)
  - "connectomes-docs:source/reference/viking/client/VikingUsage_MarshakLab2014.pdf (pages 9, 11)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(17527) Label, Locations and LocationLinks; locations 1427397-1427378 Radius against MosaicShape area; Scale(); 2026-12-07)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(410)/Locations and /LocationLinks; Locations(200596, 200597, 200598) MosaicShape; 2026-12-07)"
---

# Trace a varicosity and a rapidly narrowing process

How to outline a cell's process where it swells into a varicosity, and where it narrows quickly while running along
the section, so the annotations measure the process instead of averaging it away.

The rules are in [Annotation conventions](../explanation/annotation-conventions.md) ("One disc per section");
the keys for continuing a cell are in [Trace a cell and its connections](trace-a-cell-and-its-connections.md), the pen
in [Draw and correct cell outlines](draw-outlines-pen-and-segmentation.md), and a process that runs along the section
in [Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md).
This page covers both shapes, section by section and step by step.

Why it matters: each location's size is the calibre of the process at that point. Skeleton exports carry it as the
radius of each node ([Get a cell skeleton](get-a-cell-skeleton.md)), and 3D views are built from it
([Render a cell in 3D](render-a-cell-in-3d.md)). A varicosity traced with annotations of one size loses the swelling,
which is often where the synapses are. A narrowing process traced with one large circle reaches across the membrane
into the neighbouring cells. An outline follows the membrane, so it records both.

## Trace a varicosity

A varicosity runs through the sections, so it shows as a profile that grows over a few sections and then shrinks.
Trace it like any other process: one outline round the whole profile on each section, linked section to section.
Each outline follows the swollen membrane on its own section, so the swelling is measured where it is. In older
circle-traced cells the same thing shows as a "Stack of Coins": one circle per section, each sized to the profile.

<!-- media wanted: an RC1 varicosity traced with one outline per section (a profile that grows over a few sections
and shrinks again), shown section by section at one position. None found in the RC1 public OData on 2026-12-07:
no labelled, polygon-traced neuron has such a swelling yet. -->

1. Trace the process up to the section where the swelling starts.
2. Press **+** (or **-**) to the next section. In Pen Mode (`*`), draw one loop along the swollen profile's
   membrane, all the way round, through the arrow of the cell's location on the section before, and end past the
   start. Click **Linked location**.
3. Repeat on each section until the profile is back to the width of the process. A section without an outline is a
   section whose width is not measured, and it may be the widest one.
4. If the process ends in the varicosity, mark the last location with the `Varicosity Cap` tag: mouse on it,
   **Shift+V** ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)).

## Trace a rapidly narrowing process

A process that runs along the section and narrows quickly (a dendrite tapering away from a thick trunk, a thin
process leaving a soma) shows on each section as one profile, wide at one end and thin at the other. No single
circle fits it: one that fits the wide end reaches across the membrane at the thin end. Trace it with outlines: one
outline round the whole profile, wide end and thin end together, on each section, linked section to section. The
outline follows the membrane, so it records the taper itself.

The rule is the same as for any process ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md),
"Rules to know first"): one annotation per continuous region per section, and a link always joins two sections.

Example, RC1 cell 410 (labelled GAC Aii): on sections 195, 196 and 197 a process narrows from about 0.8 µm wide to
about 0.2 µm in about 3 µm. Each section has one outline round all of it (200598, 200597 and 200596), linked in that
order; no other location of the cell is near it on these sections. One of them in the volume's OData service:

% check: odata Locations(200597)
```json
{"ID": 200597, "ParentID": 410, "Z": 196}
```

The three sections in turn (7 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Narrowing process movie: RC1 cell 410 on sections 195 to 197, where a process narrows quickly along the section; each section has one outline round the whole profile, wide end and thin end together, linked to the next. Text version below." poster="../_static/figures/viking-clips/narrowing-process-still.png">
  <source src="../_static/figures/viking-clips/narrowing-process.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/narrowing-process.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/narrowing-process.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: RC1 sections 195 to 197 at a process of cell 410 that runs along the section and narrows from a wide
end on the left to a thin end on the right. On every section one purple outline covers the whole profile, and each
outline is linked to the one on the next section.

1. On the first section where the process runs along the section, zoom out until the whole profile, wide end and thin
   end, is in view.
2. In Pen Mode (`*`), draw one loop along the profile's membrane, all the way round to the tip of the thin end and
   back, through the arrow of the cell's location on the section before, and end past the start. Click **Linked
   location**. The outline is saved, linked to that location.
3. Press **+** (or **-**) to the next section and do the same: one outline round the whole profile, drawn through
   the arrow of the outline you just made.
4. Repeat until the process turns through the sections again, then go on section by section as usual.

If the thin end is too fine to follow at the zoom you drew at, zoom in on it and correct that part of the boundary:
in Pen Mode, draw along the membrane and click **Replace boundary**
([Draw and correct cell outlines](draw-outlines-pen-and-segmentation.md)). Never split one profile into several
locations, even where the wide end and the thin end look like different processes.

```{note}
**Hopscotch.** In older circle-traced cells you will meet "Hopscotch" along narrowing processes: ever smaller circles
that step along the process, alternating between two neighbouring sections, each linked to the one before. Annotators
did it because a circle has one size, and the 3D rendering of the time drew the process as a tube through the
circles, so smaller and smaller circles showed the taper; it works around the rule of one annotation per continuous
region. It is no longer needed: an outline follows the taper, and the current rendering tools show it as it is.
Don't trace new cells this way. These zigzags will disappear as cells are migrated to polygon annotations.
```

## Resize a circle in a circle-traced cell

Cells traced before outlines are made of circles. When you correct one, size each circle as the largest that fits
inside the membrane, centred on the profile; or replace it with an outline.

Every way of continuing a cell (**Enter** or **F3**, a left click on empty tissue, or a drag from the arrow) starts
the new circle at the size of the location it continues. Before you click to place it:

| To | Do this |
| --- | --- |
| Make it bigger or smaller | Roll the mouse wheel. |
| Change the size in small steps | **Shift** + mouse wheel. |
| Go back to the size it started with | Middle click. |
| Place it | Left click. |

To resize a circle after it is placed (Pen Mode off): put the mouse on its outer edge, the outer eighth of the radius,
and drag. Further in, a drag makes a link, and in the middle it moves the circle
([Keyboard shortcuts](../reference/viking/client/shortcuts.md)). The new size is saved when you release;
**Ctrl+Z** undoes a resize.

## Check your work

The script prints the sections, radii and steps along an unbranched stretch of a cell, starting at one location and
going away from a neighbour of it. A varicosity should show the radius rising and falling with no skipped section in
the middle. It reads the volume's public OData service, needs no account, and changes nothing. Steps between sections use volume positions: check they are current for the sections this depends on before trusting distances across sections ([Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md)).

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `start` to the first location and `away_from` to its neighbour on the
   side you do not want; for another volume, change `RC1` in `odata`. The values given walk up an outlined process
   of RC1 cell 17527 (labelled GAC Aii) from section 234, where its radius rises from 0.45 µm to 0.68 µm and falls
   again.

   % check: run
   ```python
   import math
   import requests

   odata = "https://websvc.codepharm.net/RC1/OData"
   start, away_from, steps = 1427397, 1427398, 9

   def get(path):
       return requests.get(f"{odata}/{path}", timeout=120).json()

   nm = get("Scale()")["X"]["Value"]
   cell = get(f"Locations({start})?$select=ParentID")["ParentID"]
   locs = {l["ID"]: l for l in get(f"Structures({cell})/Locations?$select=ID,Z,VolumeX,VolumeY,Radius")["value"]}
   linked = {i: [] for i in locs}
   for link in get(f"Structures({cell})/LocationLinks")["value"]:
       if link["A"] in locs and link["B"] in locs:
           linked[link["A"]].append(link["B"])
           linked[link["B"]].append(link["A"])

   prev, here = away_from, start
   print("location  section  radius_um  step_um")
   for _ in range(steps):
       a, b = locs[here], locs[prev]
       step = math.hypot(a["VolumeX"] - b["VolumeX"], a["VolumeY"] - b["VolumeY"]) * nm / 1000
       print(f"{here:>8}  {int(a['Z']):>7}  {a['Radius'] * nm / 1000:9.2f}  {step:7.2f}")
       onward = [j for j in linked[here] if j != prev]
       if len(onward) != 1:
           print("stops here:", "an end" if not onward else f"a branch point to {onward}")
           break
       prev, here = here, onward[0]
   ```

The radius is the stored `Radius` (in the section's mosaic pixels) times the volume's pixel size. For an outline the
stored `Radius` is the radius of a circle with the outline's area. The volume-space radius differs slightly ([Get a cell skeleton](get-a-cell-skeleton.md), "Radius").

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| No **Linked location** button after the loop | The stroke did not cross the arrow, or did not cross itself. | Start the stroke on the arrow, and end it past where it joined the membrane ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)). |
| The new circle is the size of the varicosity on a thin section | The circle starts at the size of the location it continues. | Roll the wheel before you click, or drag the edge afterwards. |
| A drag on a circle moves it, or starts a link, instead of resizing | The drag began inside the outer eighth of the radius. | Start the drag right on the edge; zoom in if the circle is small. |
| **Enter** does nothing | The location you placed last is on this section. | Press **+** or **-** first: each **Enter** must go to the other section. |
| `The new linked location must be on a different section.  Location links cannot be linked on the same section.` | You started a linked location on the section of the location it continues, for example a second circle along a narrowing process. | Draw one outline round the whole profile instead, linked to the cell's location on the section before ("Trace a rapidly narrowing process" above; [Draw and correct cell outlines](draw-outlines-pen-and-segmentation.md)). |
| No arrow circle for the varicosity on the next section | Its last location has an end mark, for example `Varicosity Cap`. | If the process goes on, remove the mark: **Shift+V** again ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)). |

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
