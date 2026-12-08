---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (_AddConvertShapeMenus: Change Shape > Circle for a non-circle, Convert to Polygon and Segment to Polygon... for a circle, Resegment... for a polygon, no Curve item; ContextMenu_ConvertShape: circle at the shape's centre with the equal-area radius, saved at once, undo step 'Convert to Circle', 'Could not change shape' when unmapped, a failed save restores the old shape; ContextMenu_ConvertCircleToPolygon: 24-point ring, messages 'This circle could not be mapped onto the volume.' and 'There is no open section viewer to convert in.'; UpdateLocationShapeFromVolumePolygon: clip, save, undo steps 'Convert to Polygon', 'Segment to Polygon', 'Resegment', then MergeOverlappingSiblings; e50157dd5)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/LocationShapeUpdate.cs (ApplyVolumePolygon: simplify, OutlineOverlapClip.ClipBeforeSave, save, undo step with the given name)"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Objects/LocationObj.cs (Position: centroid of an outline or line, bounding-box centre of a circle; Radius: sqrt(area/pi) for an outline, half the length for a line)"
  - "Viking-Net4.8:SqlGeometryUtils/Extensions.cs (Centroid: bounding-box centre when a shape has no centroid, as a line)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/ChangeTypeAction.cs (ChangeToPolygonAction: pen loop round a circle, OutlineOverlapClip, undo step 'Change Type', MergeAfterPenLoop, 'Merge polygons' question)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (AddConvertCircleActions; OnChangeLocationAnnotationType: shape keys redraw the location under the mouse, on the current section only; QueuePlacementCommandFor*Structure with SaveToStore; SaveReshape: shape keys clip outlines, save, undo step 'Change Shape', MergeOverlappingSiblings for outlines, 'Could not change shape'; UsePenStrokePlacement)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationActions.cs (UpdateCircleLocationNoSaveCallback used by key 1; ShowUnmappedEdit appends 'The annotation keeps its previous shape.')"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Pen/ActionSelectionCanvasControl.cs (buttons 'Convert <ID> to polygon', 'Convert <ID> to line')"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/ChangeTypeAction.cs (ChangeToPolylineAction: an open stroke becomes a POLYLINE, undo step 'Change Type', no clip; an unmapped stroke changes nothing); View/LocationCircleView.cs, LocationPolygonView.cs, LocationLineView.cs (GetPenActionsForShapeAnnotation: an open stroke on the location's own section offers it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/SameStructureMerge.cs (MergeOverlappingSiblings leaves circles alone; MergeAfterPenLoop takes circles, asks for polygons; CarryMarks: Terminal, Off Edge, location tags)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/LocationSiblingMerge.cs (the kept location has the most links, then the lowest number)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/PlaceOpenCurveCommand.cs (PlaceCurveCommand help: double-click places the last point, right double-click removes the last point)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Convert Annotation To Circle / Open Curve / Curved Polygon on keys 1, 2, 3)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UndoManager.cs"
  - "connectomes-docs:source/how-to/draw-outlines-pen-and-segmentation.md, reshape-an-outline-with-the-mouse-points-holes-and-moving-it.md, place-a-structure-type-that-has-no-key.md, tutorials/redraw-a-circle-traced-cell-with-outlines.md (linked, not repeated)"
  - "connectomes-docs:media/scripts/viking_clips/clips/convert-circle-pen-loop.yaml"
---

# Convert a location's shape (circle, outline, line) and what it keeps

Which Viking commands change a {term}`location` from a circle to an outline, a line or back, what each keeps and
loses, and which to use.

Why it matters: the shape is the location's only measurement of the tissue. An outline gives the profile's real area
and edge, so volume, surface and contact measures come from the membrane; a circle gives a centre and a size; a line
gives a length along a membrane. Converting keeps the location, so the cell's skeleton and its connections stay
intact, but it replaces the measurement, and some commands also move the centre.

## What every conversion keeps

A conversion changes one location's shape on one section. Everything else stays:

- **The structure**: its type, parent, label, tags, notes, child structures and structure links belong to the
  {term}`structure`, not to the location, so no conversion touches them.
- **The location**: its number, its {term}`location links <location link>` to the sections above and below,
  **Terminal**, **Off Edge** and location tags. Viking changes the shape of the same location; it does not delete it
  and place a new one.
- **The section**: a location keeps its section. Shape commands work only on the section the location is on.

The exception is a merge. When the new outline joins other locations of the same structure on that section (see
below), Viking keeps one of them: the one with the most links, and of those the lowest number. The others are
deleted, and their links, **Terminal**, **Off Edge** and location tags move to the one kept. So after a merge the
location may have another number.

## Choose the command

| From | To | Command | Shape you get |
| --- | --- | --- | --- |
| Circle | Outline | Pen loop round it, then **Convert *ID* to polygon** | Your loop, along the membrane. |
| Circle | Outline | **Change Shape > Segment to Polygon...** | The segmentation service's outline, painted from the circle. |
| Circle | Outline | **Change Shape > Convert to Polygon** | A round outline on the circle, to reshape by hand. |
| Circle or outline | Line | Open pen stroke across it, then **Convert *ID* to line** | Your stroke, as a straight-segment line. |
| Outline or line | Circle | **Change Shape > Circle** | A circle computed from the shape (no drawing). |
| Any | Circle | Key **1** | A new circle you size at the mouse. |
| Any | Line | Key **2** | A new line you draw. |
| Any | Outline | Key **3** | A new outline you draw point by point. |

The menu is the location's right double-click menu. The keys act on the location under the mouse and are the
default keys; a volume can ship its own ([Keyboard shortcuts](../reference/viking/client/shortcuts.md)). There is no
menu item that turns a line into an outline or an outline into a line: use keys **2** and **3**, or a pen stroke.

To change a structure's type or parent rather than its shape, see
[Trace a cell and its connections](trace-a-cell-and-its-connections.md) and
[Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md).

## Circle to outline: draw a pen loop (usually best)

Use this to replace a circle with the cell's real profile, by hand.

1. Turn Pen Mode on and draw a closed loop along the membrane, round the circle
   ([Draw outlines](draw-outlines-pen-and-segmentation.md), "Draw a new outline with the pen").
2. Release and click **Convert *ID* to polygon**, where *ID* is the circle's location number.

A pen loop round a circle, and the outline **Convert *ID* to polygon** would save (10 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Convert to polygon movie: a pen loop along the membrane round the circle of cell 173511, then the Convert 1469209 to polygon button and the outline it would save. Text version below." poster="../_static/figures/viking-clips/convert-circle-pen-loop-still.png">
  <source src="../_static/figures/viking-clips/convert-circle-pen-loop.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/convert-circle-pen-loop.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/convert-circle-pen-loop.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: location 1469209 in RC1 section 123, a circle on cell 173511 that is smaller than the profile it
marks. With Pen Mode on, a loop is drawn along the profile's membrane, round the circle, ending past its start. When
the pen lifts, the choice buttons appear, among them **Convert 1469209 to polygon**; pointing at it previews, filled,
the outline it would save, which follows the loop. The recording saves nothing.

What it keeps and changes:

- **Position and size** come from your loop.
- **Neighbours**: the outline is cut back where it covers another structure's outline or circle on the section
  ([Draw outlines](draw-outlines-pen-and-segmentation.md), "Outlines of different cells").
- **Merge**: other circles of the same structure that the loop touches or holds join the outline without asking. If
  the loop overlaps an outline the structure already has on the section, Viking asks **Merge polygons**. Answer
  **Yes** only when both are the same profile; two branches that lie side by side should stay two outlines.
- **Ctrl+Z** puts the circle back.

The [Redraw a circle-traced cell with outlines](../tutorials/redraw-a-circle-traced-cell-with-outlines.md) tutorial
does this on every section of one cell, with segmentation proposals first.

## Circle to outline: Segment to Polygon or Convert to Polygon

Both are on **Change Shape** in the circle's right double-click menu.

- **Segment to Polygon...** opens the paintbrush with the circle painted as the cell. It is on the menu only while a
  segmentation service is selected. Correct the paint and accept
  ([Get and accept a segmentation proposal](get-and-accept-a-segmentation-proposal.md), "A proposal you guide with a paintbrush").
- **Convert to Polygon** needs no service. It saves at once a round outline on the circle's edge, with the circle's
  centre and radius. Then move its points onto the membrane
  ([Reshape an outline with the mouse](reshape-an-outline-with-the-mouse-points-holes-and-moving-it.md)). Until you
  do, the outline is only as accurate as the circle was.

What both keep and change:

- **Merge**: the new outline joins outlines of the same structure that it overlaps on the section, without asking.
  Other circles of the structure are left alone: delete a leftover circle yourself if it marked the same profile.
- **Neighbours**: the new outline is cut back where it covers another structure's outline or circle on the section
  ([Draw outlines](draw-outlines-pen-and-segmentation.md), "Outlines of different cells").
- **Ctrl+Z** puts the circle back (undo steps **Convert to Polygon** and **Segment to Polygon**). **Resegment...** of
  an outline is undone the same way (**Resegment**).

## Outline or line to circle: Change Shape > Circle

Use this when an outline or line was drawn on a structure that is traced with circles, or to get a quick marker back.

1. Right double-click the outline or line and choose **Change Shape > Circle**.

What it keeps and changes:

- **Position**: the circle's centre is the outline's centroid, or the centre of the line's bounding box. On a curved
  or branched profile (a crescent, a process bent in the section) the centroid can lie outside the tissue: check the
  circle and move it if so.
- **Size**: an outline becomes a circle of the same area (holes are not counted in the area). A line becomes a circle
  whose diameter is the line's length.
- **Shape**: the outline's edge, its holes and the line's path are lost. Nothing keeps them, so redraw if you need
  them back.
- **Saving**: the circle is saved at once. **Ctrl+Z** puts the old shape back (undo step **Convert to Circle**).

## Any shape, redrawn: keys 1, 2 and 3

Use a key when the new shape must be drawn fresh, for example to turn a synapse half's circle into a line along the
membrane ([Place a structure type that has no key](place-a-structure-type-that-has-no-key.md#change-the-shape)).

1. Go to the location's section and turn Pen Mode off.
2. Put the mouse on the location, where the new shape should start, and press the key:
   - **1**: a circle centred at the mouse. Move the mouse to size it and click.
   - **2**: a line. Click its points; double-click the last one.
   - **3**: an outline. Click its points round the profile; double-click the last one.
3. A right double-click takes back the last point. **Esc** cancels and keeps the old shape.

With Pen Mode on, keys **2** and **3** take a pen stroke instead of clicks.

What it keeps and changes:

- **Position and size** come only from what you draw. The old shape is discarded, whatever it was.
- **Neighbours and merge**: a new outline (key **3**) is cut back where it covers another structure's outline or
  circle, and joins outlines of the same structure that it overlaps on the section, without asking. Circles and lines
  are not cut back.
- **Ctrl+Z** puts the old shape back (undo step **Change Shape**).

## Circle or outline to line: a pen stroke

Use this to turn a circle or an outline into a line drawn along a membrane.

1. Go to the location's section and turn Pen Mode on.
2. Draw an open stroke (one that does not cross itself) across the location.
3. Release and click **Convert *ID* to line**, where *ID* is the location number.

What it keeps and changes:

- **Position and length** come from your stroke. The line is made of straight segments; its points are edited as in
  [Reshape a synapse line](reshape-a-synapse-line-points-and-width.md).
- **Neighbours and merge**: lines are not cut back against other structures and do not merge.
- **Ctrl+Z** puts the old shape back (undo step **Change Type**).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| **Change Shape** has no **Convert to Polygon**. | The location is not a circle. | Use key **3** to redraw a line as an outline. |
| **Change Shape** has no **Segment to Polygon...** or **Resegment...**. | No segmentation service is selected (the status bar shows **Seg Off**). | Click **Seg Off** and choose a service, or use **Convert to Polygon**. |
| A shape key does nothing. | The mouse is not on a location, or the location is on another section. | Go to the location's section and point at it. |
| **Convert to Polygon**: `This circle could not be mapped onto the volume.` | Part of the circle lies where the section's registration has no mapping. | Report it with the location number ([Report a bad section or registration](report-a-bad-section.md)). |
| **Could not change shape**, ending `The annotation keeps its previous shape.` | Part of the new shape (key **1**, **2** or **3**, or **Change Shape > Circle**) lies where the section's registration has no mapping. | Draw within the aligned part of the section. |
| **Could not convert to line**: `Part of the new line lies where this section has no registration mapping. The annotation keeps its previous shape.` | Part of the pen stroke (**Convert *ID* to line**) lies where the section's registration has no mapping. | Draw within the aligned part of the section. |
| **Could not convert to polygon**: `Part of the new outline lies where this section has no registration mapping. The annotation keeps its previous shape.` | Part of the pen loop (**Convert *ID* to polygon**) lies where the section's registration has no mapping. | Draw within the aligned part of the section. |
| **Merge polygons**: `The new outline overlaps another polygon of this structure (location <n>). Merge them into one?` | Your pen loop overlaps an outline the structure already has on the section. | **Yes** if both are one profile; **No** keeps them apart. |
| The location number changed after a conversion. | The new outline merged with another location of the structure, and that one was kept. | Nothing: the links moved with it. Use the new number. |
| A converted outline stops short of the membrane. | It was cut back against a neighbour's saved outline or circle; the status line names it. | Fix the neighbour's outline, then the edge of this one. |
| A circle from **Change Shape > Circle** sits beside the profile. | The centroid of a curved profile lies outside it. | Move the circle onto the profile. |

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
