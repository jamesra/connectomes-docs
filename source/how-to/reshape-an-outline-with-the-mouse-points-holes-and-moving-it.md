---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationPolygonView.cs (GetMouseClickActionForPositionOnAnnotationWithoutPen: drag on a point adjusts it; drag inside half the inscribed circle, or Shift+drag anywhere inside, moves the outline; drag elsewhere inside links; Ctrl+click on an edge adds a point, on a point removes it unless 3 remain; Ctrl inside cuts a hole; Ctrl inside a hole removes it; edits only on the outline's own section; PolygonPenModeContact for Pen Mode; Help entries)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationActions.cs (CreateCommandForPolygon; cursors per action; SaveMosaicPolygonEdit: clip, save, undo step 'Edit Shape'; CutVolumeHole: undo step 'Cut Hole'; PolygonSaveErrorText 'Could not save outline'; UneditableMessage 'Cannot edit annotation'; ShowUnmappedEdit)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/AdjustPolygonVertexCommand.cs (points of the outer edge and of holes; 'Release Left Mouse Button to place control point')"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/AddRemovePolygonVertexCommand.cs (a point is added where you click; an outline keeps at least 3 points)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/AnnotationCommandBase.cs (TryApplyInSection, 'Could not save annotation')"
  - "Viking-Net4.8:SqlGeometryAnnotationExtensions/LocationVolumeGeometry.Inverse.cs (Unmapped: 'points of the edited shape ... lie outside the region this section's transform maps')"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/RemovePolygonHoleCommand.cs, PolygonHoleFill.cs (Ctrl+click inside a hole removes it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/PlaceOpenCurveCommand.cs (PlaceClosedCurveCommand: click to place points, click the first or last point or double-click to finish, right double-click removes the last point)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/TranslatePolygonCommand.cs, RotateTranslateScaleCommand.cs, TranslateScaleCommandBase.cs (move: wheel resizes, Shift+wheel slowly, right-drag rotates, middle click resets size, release the left button to place)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/OutlineOverlapClip.cs (vertex edits, hole removal and moves clipped against other unrelated structures' outlines and circles; a move asks first; an outline wholly inside another is refused; caption 'Outline overlaps another structure')"
  - "Viking-Net4.8 44eb5ba9b: LocationPolygonView.cs (non-pen Help entries match the drag handling), TranslatePolygonCommand.cs (unmapped move: 'Could not save annotation' box), OutlineOverlapClip.cs (a clip saved without asking shows the status line 'Outline cut back where it overlapped <names>.')"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (DefaultKeyTable: Esc cancels the running command)"
  - "Viking-Net4.8:VikingChangelog.md (1.2.158: Outlines no longer overlap their neighbours)"
  - "connectomes-docs:source/how-to/draw-outlines-pen-and-segmentation.md, undo-an-edit-or-get-back-a-deleted-annotation.md, trace-a-cell-wrapped-by-glia.md, move-or-delete-an-annotation-another-annotator-made.md (linked, not repeated)"
---

# Reshape an outline with the mouse: points, holes and moving it

How to fix an outline that is nearly right by dragging, adding and removing its points, cutting or removing a hole,
and moving the whole outline, without drawing it again.

Why it matters: an outline is the cell's profile on that section. Its area goes into every size and volume
measurement, and its edge decides which cell owns the tissue beside it and whether a contact falls on the cell. A
small fix in place keeps the location's number, its links, tags and history; a redrawn outline is a new location
that has to be linked again.

For long stretches of wrong edge, a pen stroke along the membrane is faster
([Draw outlines](draw-outlines-pen-and-segmentation.md), "Correct an outline with the pen"). Use the steps here for
a few misplaced points, a hole, or an outline in the wrong place. To edit an outline someone else drew, read
[Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md) first.

## Before you start

1. Go to the section the outline is on. Outlines are edited only on their own section, not as the outline seen from
   an adjacent section.
2. Turn Pen Mode off (`*`, or **Pen On** on the status bar). Pen Mode hides the points and turns a drag into a pen
   stroke.
3. Zoom in until the points along the edge are easy to hit.
4. Hover over the outline and watch the cursor: it shows what a click or drag will do there. Press **F1** for the
   help window, which lists the actions of what is under the cursor. For an outline with Pen Mode off it lists:

   | Mouse | Where | Action |
   | --- | --- | --- |
   | Drag | On a control point | Move control point |
   | Drag | Near the middle | Move shape |
   | Drag | Inside, away from the middle | Create link |
   | **Shift**+drag | Anywhere inside | Move shape |
   | **Ctrl**+click | Off a control point | Add a control point |
   | **Ctrl**+click | On a control point | Remove control point |

<!-- media wanted: a 10-15 s captioned clip on RC1, Pen Mode off, zoomed in on one cell outline: hover over a point
(four-way arrow), drag it onto the membrane; Ctrl+click on the edge to add a point and drag it; Ctrl+click a point to
remove it; then a drag from the middle of the outline that moves it, with the wheel used to resize. The recording
saves nothing (record mode). -->

## Move a point

1. Point at a point on the edge. The cursor becomes a four-way arrow.
2. Drag the point to where the membrane is, and release the left button.

The points of a hole's edge move the same way.

## Add or remove a point

1. Hold **Ctrl** and point at the edge between two points. The cursor changes to the add-point cursor.
2. Click: a point is added where you clicked. Drag it into place as above.
3. To remove a point, hold **Ctrl** and point at the point itself. The cursor becomes a no-entry sign. Click.

An outline keeps at least three points: on a triangle, **Ctrl** over a point does nothing. To remove many points at
once, use **Simplify Shape** ([Draw outlines](draw-outlines-pen-and-segmentation.md), "Simplify an outline").

## Cut a hole

Cut a hole where the profile you outline surrounds tissue that is not part of it, such as a glial sheet round a
neuron ([Trace a cell wrapped by glia](trace-a-cell-wrapped-by-glia.md)).

1. Hold **Ctrl** and point inside the outline, away from its edge. The cursor becomes scissors.
2. Click to place the hole's first point, then click along the edge of the hole to place the others.
3. To finish, click on the first or the last point, or double-click to place the final point and finish. A right
   double-click takes back the last point; **Esc** cancels.

The hole must lie inside the outline and not cross itself; otherwise Viking shows **Could not save outline** and
keeps the outline as it was.

## Remove a hole

1. Hold **Ctrl** and point inside the hole. The cursor becomes a paint bucket.
2. Click. The hole is filled.

Where another structure's outline or circle lies in the hole, that area stays out of the outline (see
[Overlap with neighbours](#overlap-with-neighbours)).

## Move the whole outline

1. Point near the middle of the outline (the cursor becomes a hand), or hold **Shift** and point anywhere inside it.
2. Drag. While you drag:
   - turn the wheel to change the size (**Shift**+wheel for small steps);
   - hold the right button as well and move the mouse to rotate;
   - click the middle button to go back to the original size.
3. Release the left button to place it. **Esc** cancels.

A plain drag that starts inside the outline but away from its middle draws a link instead. Release it on empty
image or press **Esc** to cancel.

(overlap-with-neighbours)=
## Overlap with neighbours

Outlines of different structures never overlap. When you save a moved point, an added or removed point, a removed
hole or a moved outline, Viking cuts off any part that lies on another structure's saved outline or circle on that
section. The structure's own other locations, its parent and its child structures (its synapses, for example) are not
cut against. If the cut leaves the outline in pieces, the largest piece is kept.

- Dragging a point into a neighbour is cut back without asking, and the status line says
  `Outline cut back where it overlapped <structure names>.` The edge then follows the neighbour's saved outline, not
  the membrane: if the neighbour's outline is wrong, fix that first.
- Moving the whole outline onto a neighbour asks first (**Outline overlaps another structure**). **No** keeps the
  outline where it was.
- An outline that would lie entirely inside another structure is not saved.

[Draw outlines](draw-outlines-pen-and-segmentation.md), "Outlines of different cells", has the checkerboard and
**Give overlap to** for overlaps that are already saved.

## Undo

**Ctrl+Z** reverts each of these edits: point moves, added and removed points, cut and removed holes, and moves
([Undo an edit or get back a deleted annotation](undo-an-edit-or-get-back-a-deleted-annotation.md)).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| No points on the outline; a drag draws an orange stroke. | Pen Mode is on. | Turn Pen Mode off, or clear **Edit > Annotation Preferences > Visuals > Hide polygon points in pen mode**. |
| Dragging the outline's edge draws a line instead of moving a point. | The drag started inside the outline, not on a point. | Zoom in and start on a point (four-way arrow cursor). **Esc** cancels the link. |
| **Ctrl**+click on a point does nothing. | The outline has only three points. | Add a point first, or redraw the outline. |
| Nothing happens when you drag a point of an outline you see on an adjacent section. | Outlines are edited only on their own section. | Go to the outline's section. |
| **Cannot edit annotation**: `Part of this annotation lies outside the region this section's alignment maps, so it cannot be edited on this section.` | Some of the outline's points lie where the section's registration has no mapping. | Report it with the location number ([Report a bad section or registration](report-a-bad-section.md)). |
| **Could not save annotation**: `<n> of <m> points of the edited shape, the first at (<x>, <y>), lie outside the region this section's transform maps, so it cannot be saved in section coordinates. Move those points onto the aligned tissue and try again.` then `The annotation keeps its previous shape.` | You moved a point where the section's registration has no mapping. | Keep the points on the aligned part of the section. |
| **Could not save annotation**: `Moving that point there would make the outline cross itself or one of its holes.` (for a hole's point: `...make the hole cross itself, the outline, or another hole.`) | You released a dragged point where the lines would cross. The annotation keeps its shape. | Drag the point to a spot where no lines cross. |
| **Could not save outline**: `Viking did not save this outline. This happens when the outline crosses itself, or when some of its points lie where this section is not aligned to the volume.` | The edit made the edge cross itself, or a hole crosses the outline's edge. | Move the point or draw the hole so no edges cross. |
| **Outline overlaps another structure**: `The outline lies entirely inside <structure>, so it was not saved. Outlines of different structures never overlap.` | The outline would sit wholly on another structure. | Check which cell owns the profile; fix the other outline first if it is wrong. |
| **Could not save annotation**: `Part of the moved outline lies where this section has no registration mapping. The annotation keeps its previous shape.` | The moved outline was released where the section is not aligned. | Move it again within the aligned part of the section. |
| A point dragged onto the membrane ends short of it. | A neighbour's saved outline reaches past the membrane, and the edit was cut against it. | Fix the neighbour's outline, then drag the point again. |
