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
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Toggle VaricosityCap Tag, Shift+V)
  - "connectomes-docs:source/reference/viking/client/VikingUsage_MarshakLab2014.pdf (pages 9, 11)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(4890) Label, Locations and LocationLinks; locations 832650-832679 and 833572-833578; Scale(); 2026-12-06)"
---

# Trace a varicosity and a rapidly narrowing process

How to place a cell's circles where its process swells into a varicosity, and where it narrows quickly while running
along the section, so the circles measure the process instead of averaging it away.

The rules are in [Annotation conventions](../explanation/annotation-conventions.md) ("One disc per section" and the
"Stack of Coins"); the keys for continuing a cell are in [Trace a cell and its connections](trace-a-cell-and-its-connections.md),
and the zigzag along the section in [Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md).
This page covers sizing the circles, section by section and step by step.

Why it matters: each circle's radius is the calibre of the process at that point. Skeleton exports carry it as the
radius of each node ([Get a cell skeleton](get-a-cell-skeleton.md)), and 3D views draw tubes of that radius
([Render a cell in 3D](render-a-cell-in-3d.md)). A varicosity traced with circles of one size loses the swelling,
which is often where the synapses are. A narrowing process traced with one large circle reaches across the membrane
into the neighbouring cells.

## Size a circle while you place it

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
**Ctrl+Z** undoes a resize from Viking 1.2.157 ([not yet released](install-viking.md#viking-versions)); before it,
drag the edge again to correct it.

Size each circle as the largest that fits inside the membrane, centred on the profile, on the section you are on.

## Trace a varicosity: a stack of coins

A varicosity runs through the sections, so it shows as a profile that grows over a few sections and then shrinks.
The annotation guide's way to trace it is the "Stack of Coins": one circle per section, one above the other, each
sized to the profile on its own section.

Example, RC1 cell 4890 (`yAC SAC`, a starburst amacrine cell): a dendrite swells over sections 230 to 221. The
centres move less than 0.2 µm between most sections while the radius rises and falls (radii from the stored
`Radius`, 2.176 nm per pixel):

| Location | Section | Radius (µm) |
| --- | --- | --- |
| 832650 | 231 | 0.33 |
| 832667 | 230 | 0.38 |
| 832668 | 229 | 0.48 |
| 832669 | 228 | 0.47 |
| 832672 | 227 | 0.51 |
| 832674 | 225 | 0.54 |
| 832676 | 224 | 0.68 |
| 832677 | 223 | 0.61 |
| 832678 | 221 | 0.34 |
| 832679 | 220 | 0.31 |

The tracing skips sections 226 and 222: the links there join locations two sections apart. The widest location's
record in the volume's OData service:

% check: odata Locations(832676)
```json
{"ID": 832676, "ParentID": 4890, "Z": 224}
```

The stack, one location at a time (9 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Varicosity movie: the circles of RC1 cell 4890 from section 230 to 220 grow to their widest on section 224 and shrink again. Text version below." poster="../_static/figures/viking-clips/varicosity-stack-of-coins-still.png">
  <source src="../_static/figures/viking-clips/varicosity-stack-of-coins.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/varicosity-stack-of-coins.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/varicosity-stack-of-coins.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: RC1 cell 4890 from section 230 down to 220, centred on each of the locations in the table in turn.
The circle stays on almost the same spot and grows to its widest on section 224, where a postsynaptic density of the
cell (PSD 64867) sits beside it, then shrinks again.

1. Trace the process up to the section where the swelling starts.
2. Press **+** (or **-**) to the next section.
3. Put the mouse on the middle of the swollen profile and press **Enter**. Roll the wheel until the circle fills the
   profile without crossing its membrane, then click.
4. Repeat on each section until the profile is back to the width of the process. A section without a circle is a
   section whose width is not measured, and it may be the widest one.
5. If the process ends in the varicosity, mark the last location with the `Varicosity Cap` tag: mouse on it,
   **Shift+V** ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)).

## Trace a rapidly narrowing process

A process that runs along the section and narrows quickly (a dendrite tapering away from a thick trunk, a thin
process leaving a soma) cannot be described by one circle per section: the first circle that fits the wide end is far
too big for the thin end. The annotation guide names rapidly narrowing tangential processes as an exception to one
disc per section: put several circles along the process on the same section, each sized to the profile where it sits.

A link always joins two sections ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)),
so the circles step along the process alternating between two neighbouring sections, each linked to the one before.
Each section ends up with several locations of the cell along the one process.

Example, RC1 cell 4890: a dendrite tapers from 0.51 µm to 0.07 µm radius in about 2 µm along sections 271 and 272.

| Location | Section | Radius (µm) | Distance from the one before (µm) |
| --- | --- | --- | --- |
| 833573 | 271 | 0.51 | |
| 833574 | 272 | 0.20 | 1.23 |
| 833575 | 271 | 0.12 | 0.17 |
| 833576 | 272 | 0.07 | 0.53 |

Section 271 holds 833573 and 833575; section 272 holds 833574 and 833576. One of them in the volume's OData service:

% check: odata Locations(833575)
```json
{"ID": 833575, "ParentID": 4890, "Z": 271}
```

The four locations in turn (7 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Narrowing process movie: four ever smaller circles of RC1 cell 4890 alternate between sections 271 and 272 along a tapering dendrite. Text version below." poster="../_static/figures/viking-clips/narrowing-process-zigzag-still.png">
  <source src="../_static/figures/viking-clips/narrowing-process-zigzag.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/narrowing-process-zigzag.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/narrowing-process-zigzag.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: RC1 cell 4890. On section 271 a large circle sits at the wide end of the dendrite, with the process
running off to one side. The view then centres on 833574 (section 272), 833575 (back on 271, a second, much smaller
circle of the cell on that section) and 833576 (272), each smaller than the one before.

1. Place the location at the wide end, on the section you are on (section N), at its full size.
2. Press **+** to section N+1. Put the mouse a little way along the process, where the profile is centred on this
   section, and press **Enter**. Roll the wheel down until the circle fits the profile there, then click.
3. Press **-** back to section N, move further along, press **Enter**, size the circle, click.
4. Repeat, alternating **+** and **-**, shrinking each circle as the process narrows. Keep each step short enough
   that each circle sits on the process, inside its membrane.
5. When the process leaves the two sections, go on section by section as usual.

Each **Enter** links to the location you placed last, which is on the other section, so the zigzag links itself.
The number of the location you placed last pulses, so you can see which one **Enter** will continue.

## Check your work

The script prints the sections, radii and steps along an unbranched stretch of a cell, starting at one location and
going away from a neighbour of it. A varicosity should show the radius rising and falling with no skipped section in
the middle; a narrowing process should show the radius falling step by step. It reads the volume's public OData
service, needs no account, and changes nothing.

1. Install the one package it needs:

   % check: run
   ```console
   python -m pip install requests
   ```

2. Start `python` and paste the script. Set `start` to the first location and `away_from` to its neighbour on the
   side you do not want; for another volume, change `RC1` in `odata`.

   % check: run
   ```python
   import math
   import requests

   odata = "https://websvc.codepharm.net/RC1/OData"
   start, away_from, steps = 832667, 832650, 9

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

The radius is the stored `Radius` (in the section's mosaic pixels) times the volume's pixel size; the volume-space
radius differs slightly ([Get a cell skeleton](get-a-cell-skeleton.md), "Radius").

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| The new circle is the size of the varicosity on a thin section | The circle starts at the size of the location it continues. | Roll the wheel before you click, or drag the edge afterwards. |
| A drag on a circle moves it, or starts a link, instead of resizing | The drag began inside the outer eighth of the radius. | Start the drag right on the edge; zoom in if the circle is small. |
| **Enter** does nothing | The location you placed last is on this section. | Press **+** or **-** first: each **Enter** must go to the other section. |
| `The new linked location must be on a different section.  Location links cannot be linked on the same section.` | You started a linked location on the section of the location it continues. | Alternate between two sections as above. Viking's message suggests a polygon for a long thin shape; the outline tools are in [Draw and correct cell outlines](draw-outlines-pen-and-segmentation.md). |
| No arrow circle for the varicosity on the next section | Its last location has an end mark, for example `Varicosity Cap`. | If the process goes on, remove the mark: **Shift+V** again ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)). |
