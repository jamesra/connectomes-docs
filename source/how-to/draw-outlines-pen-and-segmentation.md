---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationModeToolbar.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationStatusChips.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/CellOverlap/*.cs
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/OutlineOverlapClip.cs (drawn and edited outlines clipped against unrelated structures' outlines and circles; whole-outline move asks; fully covered outline refused; a clip saved without asking shows 'Outline cut back where it overlapped <names>.'; another cell's circle whose centre is outside the outline shrinks to clear it, saved and undone with the edit)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/LocationShapeUpdate.cs, Location_ViewModelBase.cs, UI/AnnotationOverlay.cs SaveReshape (Convert to Polygon, Segment to Polygon, Resegment and the shape keys are clipped and undoable; e50157dd5)"
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Pen/*.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationPolygonView.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Properties/Settings*.cs
  - Viking-Net4.8:Clients/WebAnnotationWPFControls/Forms/AnnotationPreferencesDialog.xaml
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs
  - Viking-Net4.8:VikingChangelog.md
  - "connectomes-docs:media/scripts/viking_clips/clips/pen-draw-outline.yaml"
  - "connectomes-docs:media/scripts/viking_clips/clips/pen-replace-boundary.yaml"
  - "connectomes-docs:source/how-to/get-and-accept-a-segmentation-proposal.md (proposals, paintbrush, Resegment; linked)"
---

# Draw and correct cell outlines with Pen Mode

How to draw or correct a cell's outline with Pen Mode, and what Viking does where outlines of different cells meet.
To let the segmentation service (SAM2) propose an outline instead:
[Get and accept a segmentation proposal](get-and-accept-a-segmentation-proposal.md).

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
   A loop drawn around an existing hole, such as the one Viking leaves around another cell's circle, is offered as
   **Cut hole** too: the loop becomes the hole. A hole drawn over existing holes merges with them.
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

## Simplify an outline

1. Right double-click the polygon, then **Simplify Shape**.
2. Viking removes the points that move the outline by less than **Pen Simplify Threshold** (**Edit > Annotation
   Preferences > Advanced Settings**, 3 volume pixels by default).

A second **Simplify Shape** uses the same threshold, so it removes few or no further points. To simplify more,
raise the threshold and choose **Simplify Shape** again.

## Troubleshooting

| Symptom | Cause | What to do |
| --- | --- | --- |
| `*` does not switch Pen Mode. | The `*` key is the one on the numeric keypad, or **Shift+8**. | Use either key, or click **Pen On/Off** on the status bar. |
| **Simplify Shape** does nothing the second time. | It uses the same threshold each time. | Raise **Pen Simplify Threshold** and choose **Simplify Shape** again. |
| Control points cannot be dragged. | Pen Mode hides them. | Turn Pen Mode off, or clear **Hide polygon points in pen mode**. |
| An area is drawn as a checkerboard of two colours. | Two cells' outlines overlap there. | Right double-click it and choose **Give overlap to** one of the two cells. **Ctrl+Z** undoes it. |

Proposals: [Get and accept a segmentation proposal](get-and-accept-a-segmentation-proposal.md#troubleshooting).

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

Another cell's circle gives way instead of cutting your outline: it shrinks, keeping its centre, until it just clears
the outline, and the status line names the cell whose circle shrank. Ctrl+Z restores the outline and the circle
together. A circle whose centre lies inside your outline, one that would become smaller than the minimum circle size,
and a circle of a locked cell still cut the outline.

Where two cells' outlines overlap, Viking shades the area as a checkerboard of both cells' colours; right
double-click it and choose **Give overlap to** to cut it out of the other cell. Outlines of the same cell may
overlap: they are merged into one.

An accepted outline merges with any polygon of the same structure that it overlaps on that section. A polygon drawn by
hand leaves the structure's circles on that section alone; a pen loop drawn round a circle takes in the circles it
touches or holds, and asks before it takes in polygons. A location taken in this way passes its links, **Terminal**,
**Off Edge** and tags to the outline.

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
