---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationModeToolbar.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationStatusChips.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/*.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/CellOverlap/*.cs
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/OutlineOverlapClip.cs (drawn and edited outlines clipped against unrelated structures' outlines and circles; whole-outline move asks; fully covered outline refused; a clip saved without asking shows 'Outline cut back where it overlapped <names>.')"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/LocationShapeUpdate.cs, Location_ViewModelBase.cs, UI/AnnotationOverlay.cs SaveReshape (Convert to Polygon, Segment to Polygon, Resegment and the shape keys are clipped and undoable; e50157dd5)"
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Pen/*.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/*.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationPolygonView.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Properties/Settings*.cs
  - Viking-Net4.8:Clients/WebAnnotationWPFControls/Forms/AnnotationPreferencesDialog.xaml
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs
  - Viking-Net4.8:VikingChangelog.md
  - "connectomes-docs:media/scripts/viking_clips/clips/paintbrush-segment.yaml"
  - "connectomes-docs:media/scripts/viking_clips/clips/pen-draw-outline.yaml"
  - "connectomes-docs:media/scripts/viking_clips/clips/pen-replace-boundary.yaml"
  - "connectomes-docs:media/scripts/viking_clips/clips/autopoly-proposals.yaml"
  - "connectomes-docs:media/scripts/viking_clips/clips/autopoly-accept.yaml"
  - "connectomes-docs:media/scripts/viking_clips/clips/resegment.yaml"
---

# Draw and correct cell outlines: Pen Mode and segmentation

How to draw or correct a cell's outline with Pen Mode, or let the segmentation service (SAM2) propose an outline that
you accept or correct.

An outline is a polygon {term}`location` of a {term}`structure` on one section. Press **F1** in the viewer at any
time: the help window lists the keys and mouse actions of the tool you are in.

## Turn Pen Mode on or off

<!-- clip: Pen Mode toggle (* key, toolbar, status bar) -->

1. Press `*`: the `*` key on the numeric keypad, or **Shift+8**.
2. Or click **Pen On** / **Pen Off** on the status bar under the image, the **Pen Mode** button on the viewer
   toolbar, or **Annotation > Pen Mode**.
3. Check the status bar: it reads **Pen On** while Pen Mode is on.

These keys are fixed in Viking; they are not in your hotkey settings. Viking remembers the setting the next time it
starts.

While Pen Mode is on, a left-drag with the mouse draws a pen stroke, and the control points of polygons are hidden
(**Edit > Annotation Preferences > Visuals > Hide polygon points in pen mode**, on by default).

## Draw a new outline with the pen

1. Press **F6** and check that the {term}`structure type` you want is among your favourites. The pen offers only
   favourite types.
2. Turn Pen Mode on.
3. Draw a closed loop around the cell, on empty image: end the stroke across its own start so that it crosses
   itself.
4. Release. Choice buttons appear in a column on the right, one per favourite type, plus **Linked location** when
   the stroke crosses the arrow of a location on the adjacent section (a circle's or an outline's). See "Continue onto the next section" in
   [Trace a cell and its connections](trace-a-cell-and-its-connections.md).
5. Click the button of the type. To leave without saving, press **Esc** or click the red **X**.

To hide the choice buttons and click the shape previews instead, clear **Annotation > Show Pen Action Buttons**.

A loop around a neurite, then the type (10 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Pen outline movie: a pen loop around a neurite on RC1 section 181, then the structure type buttons and the Cell outline preview. Text version below." poster="../_static/figures/viking-clips/pen-draw-outline-still.png">
  <source src="../_static/figures/viking-clips/pen-draw-outline.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/pen-draw-outline.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/pen-draw-outline.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: a round neurite in RC1 section 181 that has no annotation. A thin orange pen stroke is drawn as a loop
along its membrane and ends past its start. When the pen lifts, round buttons appear on the right in two columns: the
favourite structure types (Cell, Gap Junction, Conventional, Postsynapse, Ribbon Synapse, Adherens), **New structure**,
**Replace boundary** (the loop touches the outline of the Müller cell below) and **Cancel**. The **Cell** button lights
up and the new outline is previewed, filled. The recording saves nothing.

## Correct an outline with the pen

1. Turn Pen Mode on.
2. Draw along the membrane where the outline should be, crossing the outline twice:
   - to shrink the outline, start and end the stroke outside it;
   - to enlarge it out to the membrane, start and end the stroke inside it.
3. Release and click **Replace boundary**. Only the stretch you drew changes; the rest of the outline keeps its
   points.
4. To cut a hole, hold **Ctrl** and draw a loop inside the outline, or draw the loop and click **Cut hole**.
5. To undo the last edit, press **Ctrl+Z**.

A stroke that crosses the outline more than twice cuts out the region it encloses, or adds it when the stroke ends
inside; each piece is offered as a choice. To drag single control points instead, turn Pen Mode off and drag a point.

A staged rough edge, then a stroke along the membrane that corrects it (11 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Replace boundary movie: a staged rough edge on cell 185663, then a pen stroke along the membrane that corrects it. Text version below." poster="../_static/figures/viking-clips/pen-replace-boundary-still.png">
  <source src="../_static/figures/viking-clips/pen-replace-boundary.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/pen-replace-boundary.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/pen-replace-boundary.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: the outline of cell C 185663 in RC1 section 179, which follows the cell's membrane. To stage a mistake
for this demo, a straight pen stroke is drawn across the left end of the cell and kept with **Replace boundary**: the
outline's left edge now cuts straight across the cytoplasm. A second stroke starts inside the outline, runs along the
membrane around the left end and ends inside the outline again. **Replace boundary** is chosen, and the outline once
more runs along the membrane. To enlarge an outline, as here, start and end the stroke inside it; a stroke that
starts outside cuts the outline instead. The recording saves nothing.

## Get a segmentation proposal

The segmentation service must be selected: the status bar shows **Seg Ready**. If it shows **Seg Off**, click it, or
choose **Annotation > Select Segmentation Service…**.

### Automatic proposals for circles

1. Turn on **AutoPoly** on the status bar (or **Annotation > Auto Polygonize Circles**, or the **Auto Polygonize**
   toolbar button). It starts on for reviewers and off for annotators until you change it.
2. Place a circle on the cell.
3. Keep the view still for half a second, with the circle wholly on screen.
4. A proposed outline appears over the circle, in the cell's colour.

Only circles of cells get proposals; circles of child structures (synapses, organelles) stay circles. Circles smaller
than **Auto Polygonize Min Size** (40 nm by default) are skipped. **Shift+F8** sends the circles in view again.

Proposals for the circles in view (8 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="AutoPoly proposals movie: proposed outlines appear around the circles of cells on RC1 section 181. Text version below." poster="../_static/figures/viking-clips/autopoly-proposals-still.png">
  <source src="../_static/figures/viking-clips/autopoly-proposals.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/autopoly-proposals.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/autopoly-proposals.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: RC1 section 181 with its annotations shown. Several cells are marked only by circles (C 40602, C 6169, C
10720, C 10625). Then a thin outline appears around each of these circles, along the cell's membrane and in the cell's
colour, with a grey eye, a green check and a red X inside it. The recording saves nothing.

### A proposal you guide with a paintbrush

<!-- clip: accept step of the paintbrush (record mode has no accept op yet) -->

1. Start it one of three ways (a middle double-click opens the same menu as a right double-click; on a pen, set a
   side button to **Middle Click**, see [Set up a pen tablet](set-up-a-pen-tablet.md)):
   - On a circle: right double-click it, then **Change Shape > Segment to Polygon...**. The circle is the starting paint.
   - On a proposal: right double-click its outline, then **Paint mask**.
   - For a new structure: select its type in the Structure Types panel, then press **Tab** over the viewer.
2. Left-drag over the cell to paint it (blue).
3. **Shift**+left-drag to paint what is not the cell (red). **Shift**+left-drag that starts on paint erases.
   **Shift**+wheel changes the brush size.
4. Stop. A third of a second after you release, the paint is sent, and the outline that comes back is shown.
5. Paint more to correct it; each change sends again.

**F5** sends again after a server error, **Ctrl+Delete** clears all paint, **Ctrl+Z** undoes the last stroke.

Paint, then the proposal (7 s, captioned, no sound; annotations are hidden in the movie):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Paintbrush movie: paint inside an axon terminal on RC1 section 248, then the outline SAM2 proposes. Text version below." poster="../_static/figures/viking-clips/paintbrush-segment-still.png">
  <source src="../_static/figures/viking-clips/paintbrush-segment.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/paintbrush-segment.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/paintbrush-segment.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: an axon terminal full of synaptic vesicles in RC1 section 248. A round blue brush mark is painted inside
it, then the outline SAM2 proposes appears as a thin red line along the terminal's membrane, with the paint still
visible on top. Last, the outline is shown as it looks once accepted. The recording saves nothing.

## Accept or reject a proposal

For an automatic proposal:

1. To accept, click the green circle with the check inside the proposal. After a short pause it shows **?**; click
   the **?** within 2 seconds.
2. To reject, do the same on the red square with the **X**. The proposal stays hidden until the circle changes.
3. To hide it for a while (to reach what is under it), click the grey eye once, or press **Del** over it. **Insert**
   brings it back.
4. Instead of the buttons: right double-click the circle and choose **Accept segmentation** (the first item), or
   double-click the proposal's outline. Right double-click the outline for **Accept polygonalization**,
   **Paint mask** and **Reject proposal**.

**Esc** or a click elsewhere cancels a button that waits for its **?**. The timing and size of the buttons are in
**Edit > Annotation Preferences > Segmentation > Auto-Segmentation Buttons**.

For a paintbrush proposal, accept with **Enter**, a double-click on the result, or the check button. Cancel with
**Esc** or the red **X**.

A proposal, then the outline it saves when accepted (8 s, captioned, no sound; the clicks are not shown):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Accept a proposal movie: the proposal for cell 172 on RC1 section 181 becomes the outline that accepting it saves. Text version below." poster="../_static/figures/viking-clips/autopoly-accept-still.png">
  <source src="../_static/figures/viking-clips/autopoly-accept.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/autopoly-accept.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/autopoly-accept.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: RC1 section 181, close in on cell C 172, marked by a circle. Proposed outlines appear around C 172 and its
neighbours' circles, each with a check, an X and an eye. Then the proposal of C 172 is replaced by the filled outline
that accepting it saves; the other proposals stay. The recording saves nothing.

An accepted outline merges with any polygon of the same structure that it overlaps on that section. A polygon drawn by
hand leaves the structure's circles on that section alone; a pen loop drawn round a circle takes in the circles it
touches or holds, and asks before it takes in polygons. A location taken in this way passes its links, **Terminal**,
**Off Edge** and tags to the outline.

## Resegment a polygon

1. Right double-click the polygon, then **Change Shape > Resegment...**.
2. A teal mask covers the polygon, with its old outline dashed. Turn the wheel to grow (up) or shrink (down) it;
   **Shift**+wheel for fine steps. Drag to move it. The label beside it shows the change, for example `+40 nm`.
3. Accept with the green check beside the mask, a double-click on the mask, or **Enter**. Cancel with the red **X**
   or **Esc**. Nothing is sent before you accept.
4. Wait for the result (see below). The paintbrush then opens with the new outline; correct and accept it as in
   the paintbrush steps above.

Resegment, grow the mask, accept, and the new outline (10 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Resegment movie: the mask over Müller cell 8887 grows by 40 nm, is accepted, and the new outline appears. Text version below." poster="../_static/figures/viking-clips/resegment-still.png">
  <source src="../_static/figures/viking-clips/resegment.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/resegment.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/resegment.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: the outline of Müller cell C 8887 in RC1 section 181. A teal mask covers it, with the old outline dashed,
and grows by 40 nm, with a `+40 nm` label and a green check and red X beside it. After accepting, the mask dims while
the server works. Then the outline SAM2 returns is drawn in red along the cell's membrane, and last it is filled as it
looks once accepted. The recording saves nothing.

## Simplify an outline

1. Right double-click the polygon, then **Simplify Shape**.
2. Viking removes the points that move the outline by less than **Pen Simplify Threshold** (**Edit > Annotation
   Preferences > Advanced Settings**, 3 volume pixels by default).

A second **Simplify Shape** uses the same threshold, so it removes few or no further points. To simplify more,
raise the threshold and choose **Simplify Shape** again.

## What to expect while it works

The status bar under the image says what segmentation is doing:

| Status bar | Meaning |
| --- | --- |
| **AutoPoly On** | Waiting for the view to stay still. |
| **AutoPoly Busy** | Proposals for the circles in view are being made. |
| **AutoPoly Zoom** | Paused: the view is zoomed out too far (see the table below). |
| **Seg Busy** | The server is working on a paintbrush or Resegment request. |
| **Seg Processing** | The server answered; Viking is building the outline. |
| **Seg Ready** | Idle, ready for the next request. |

After you accept a Resegment mask, the mask stays on screen, dimmed, with the old outline dashed, and the status bar
shows **Seg Busy** until the result arrives. A failure is reported on the status bar.

## Troubleshooting

| Symptom | Cause | What to do |
| --- | --- | --- |
| `*` does not switch Pen Mode. | The `*` key is the one on the numeric keypad, or **Shift+8**. | Use either key, or click **Pen On/Off** on the status bar. |
| Accepting a proposal needs a precise click on its thin outline. | The outline is one line wide. | Use the green check button (click, then **?**), or right double-click the circle and choose **Accept segmentation**. |
| The check does nothing on the first click. | Each button needs two clicks, so a stray click does not accept. | Click once, wait for **?**, click **?** within 2 seconds. |
| The proposal's buttons are missing. | Buttons fade out when they would be too small to hit at this zoom. | Zoom in, or right double-click the circle and choose **Accept segmentation**. |
| No proposals appear; the status bar shows **AutoPoly Zoom**. | Automatic proposals run only up to **Max Auto-Segment Downsample** (default 2). The status bar's **Magnification** shows the current {term}`downsample`; larger means zoomed out further. | Zoom in until **Magnification** is at or below the limit. Raise the limit (up to 6) in **Edit > Annotation Preferences > Segmentation** only for very large cells. |
| No proposals appear for some circles. | The circle is partly off screen, too near the edge, smaller than **Auto Polygonize Min Size**, or belongs to a child structure. | Centre the circle in the view. Child structures keep their circles. |
| `Segment skipped: zoom in (max downsample …).` on the status bar | The paintbrush request was made zoomed out past the limit. | Zoom in and paint again. |
| `No segmentation service is selected.` after **Tab** | No segmentation service is chosen. | Click **Seg Off** on the status bar and choose a service. |
| **Simplify Shape** does nothing the second time. | It uses the same threshold each time. | Raise **Pen Simplify Threshold** and choose **Simplify Shape** again. |
| Control points cannot be dragged. | Pen Mode hides them. | Turn Pen Mode off, or clear **Hide polygon points in pen mode**. |
| An area is drawn as a checkerboard of two colours. | Two cells' outlines overlap there. | Right double-click it and choose **Give overlap to** one of the two cells. **Ctrl+Z** undoes it. |

## Outlines of different cells

On one section, an area should belong to one cell only. Viking clips auto-segmentation proposals against the outlines and
circles of other cells already saved on that section; existing annotations win. A proposal keeps an overlap only
where clipping would cut off a foreground point you placed inside the cell (blue, marked **+**; background points are
red, marked **-**).

Outlines you draw or change yourself are clipped the same way when they are saved: a new pen outline, **Replace
boundary**, a moved control point, a pen loop that converts a circle, a moved outline, a paintbrush result from
**Segment to Polygon...** or **Resegment...**, **Convert to Polygon**, and an outline made with a shape key. When an
edit is cut back without asking, the status line says so: `Outline cut back where it overlapped <structure names>.` The structure's own
locations, its parent and its child structures (its synapses, for example) are not clipped against. If the clip
splits the outline, the largest part is kept. Moving a whole outline onto a neighbour asks first
(**Outline overlaps another structure**: `At its new place the outline overlaps {structure}. ... Move it and cut off
the overlap?`); an outline that would lie entirely inside another structure is not saved
(`The outline lies entirely inside {structure}, so it was not saved.`). The clip follows the neighbour's saved
outline, not the membrane: if the neighbour's outline is wrong, fix it first.

Where two cells' outlines overlap, Viking shades the area as a checkerboard of both cells' colours; right
double-click it and choose **Give overlap to** to cut it out of the other cell. Outlines of the same cell may
overlap: they are merged into one.
