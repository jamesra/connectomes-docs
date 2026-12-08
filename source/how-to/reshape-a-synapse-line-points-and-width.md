---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLineView.cs (LocationLineViewBase.GetMouseClickActionForPositionOnAnnotation: drag on a control point adjusts it, off a point links, Shift+drag on a point moves the line, Ctrl+click on the line adds a point, on a point removes it unless 2 remain, edits only on the line's own section; GetPenContactActionForPositionOnAnnotation: Shift moves; control-point hit radius is half the width; Help entries; LocationLineView (straight-segment polyline): plain drag starts a linked location, Ctrl+click only adds a point, Shift does nothing)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationOpenCurveView.cs (control points hidden in Pen Mode; GetPenActionsForShapeAnnotation: a stroke that does not cross itself offers Change1DContourAction)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/AnnotationViewFactory.cs (OPENCURVE drawn as LocationOpenCurveView, POLYLINE as LocationLineView; on the adjacent section an open curve is an arrow circle, a polyline a faint line)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationActions.cs (GetCursor; CreateCommandForlineOrOpenCurve; UpdateLineLocationCallback saves with no undo step; 'Could not save annotation'; EditableGeometry and UneditableMessage 'Cannot edit annotation'; ShowUnmappedEdit)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/AdjustControlPointCommand.cs (AdjustCurveControlPointCommand: 'Release Left Mouse Button to place control point')"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Pen/AddRemoveLineControlPointCommand.cs (a point is added on the nearest segment where the pointer is and saved at once; the point nearest the pointer is removed)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/TranslateLocationCommand.cs (TranslateOpenCurveCommand: Shift+wheel changes the width, which never goes below 1; middle click resets the size, not the width; TranslateCurveLocationCommand: Ctrl over another open curve copies its control points)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/RotateTranslateScaleCommand.cs, TranslateScaleCommandBase.cs (right drag rotates, wheel resizes, release the left button to place)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/ChangeContourAction.cs (Change1DContourAction: replaces the whole line, keeps the width, undo step 'Change Contour'; an unmapped stroke changes nothing and shows no message)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/ChangeTypeAction.cs (ChangeToPolylineAction, undo step 'Change Type')"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/CreateNewLinkedLocation.cs (a pen Linked location from an open stroke is a POLYLINE)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Pen/ActionSelectionCanvasControl.cs (LabelFor: 'Replace line', 'Convert <ID> to line')"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnMouseDown: location actions start before a Pen Mode stroke; OnPenContact; QueuePlacementCommandForOpenCurveStructure)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/CreateNewLinkedLocationCommand.cs ('Recoverable Error': same-section message)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UndoManager.cs (Ctrl+Z reverts the newest recorded step)"
  - "Viking-Net4.8:SqlGeometryAnnotationExtensions/LocationVolumeGeometry.Inverse.cs (Unmapped: 'points of the edited shape ... lie outside the region this section's transform maps')"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (key 2: Convert Annotation To Open Curve; synapse and gap junction shortcuts place open curves)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Location 466091: open curve of ribbon synapse 6060; 2026-12-07)"
  - "connectomes-docs:source/how-to/trace-a-synapse-that-spans-several-sections.md, reshape-an-outline-with-the-mouse-points-holes-and-moving-it.md, convert-a-locations-shape-circle-outline-line-and-what-it-keeps.md, measure-synapse-size-and-position.md, undo-an-edit-or-get-back-a-deleted-annotation.md (linked, not repeated)"
  - "connectomes-docs:media/scripts/viking_clips/clips/synapse-replace-line.yaml"
---

# Reshape a synapse line: points and width

How to fix a line {term}`location` that is nearly right (a synapse half, a gap junction or another contact drawn along
a membrane) by moving, adding and removing its points, moving or turning the whole line, changing its width, or
redrawing it with the pen, and what each edit saves and whether **Ctrl+Z** takes it back.

Why it matters: a line marks a contact on one section. The server measures a contact's area as the length of its line
on each section times the section thickness, summed over the sections
([Measure synapse size and position](measure-synapse-size-and-position.md)). A line that runs past the density adds
contact that is not there; one that stops short loses some; one on the wrong side of the cleft puts the contact on the
wrong cell. The width is how thick Viking draws the line and how wide a target its points are; it is not part of the
area.

Placing a line and carrying it to the next section are in
[Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md). Changing a line into a
circle or an outline is in [Convert a location's shape](convert-a-locations-shape-circle-outline-line-and-what-it-keeps.md).
Outlines have their own page: [Reshape an outline with the mouse](reshape-an-outline-with-the-mouse-points-holes-and-moving-it.md).
To edit a line someone else drew, read
[Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md) first.

## Before you start

1. Go to the section the line is on. A line is edited only on its own section; on the next section it shows as a
   circle with an arrow.
2. For the mouse edits, turn Pen Mode off (`*`, or **Pen On** on the status bar). Pen Mode hides the line's points.
3. Zoom in until the dots along the line (its control points) are easy to hit. A point's target is as wide as the
   line, so a thin line needs more zoom.
4. Hover and watch the cursor: it shows what a click or drag will do there. Press **F1** for the help window.

**Example (RC1):** **Goto Location** (**F12**) `466091` shows the line of ribbon synapse 6060 on section 250, with the
lines of its two partners nearby. Look, but practise on your own lines: every edit here saves to the server at once.

% check: odata Locations(466091)
```json
{"ID": 466091, "ParentID": 6060}
```

## Move a point

1. Point at a dot on the line. The cursor becomes a four-way arrow.
2. Drag the dot to where the density is, and release the left button.

The line is drawn as a smooth curve through its points, so moving one point also bends the curve on either side.

## Add or remove a point

1. Hold **Ctrl** and point at the line between two dots. The cursor changes to the add-point cursor.
2. Click. A point is added where the pointer is, and the line is saved. Drag the new dot into place as above.
3. To remove a point, hold **Ctrl** and point at the dot itself. The cursor becomes a no-entry sign. Click.

A line keeps at least two points: on a two-point line, **Ctrl** over a dot does nothing.

## Move, turn, resize or change the width

1. Hold **Shift** and point at one of the dots. The cursor becomes a hand.
2. Press the left button and drag. While the button is down:

   | To | Do this |
   | --- | --- |
   | Move the line | Drag. |
   | Turn it | Hold the right button as well and move the mouse. It turns about its middle. |
   | Make it longer or shorter | Release **Shift** and roll the wheel. The shape grows or shrinks about its middle. |
   | Make it thicker or thinner | **Shift** + wheel. |
   | Go back to the starting length | Middle click. The width stays as you set it. |
   | Take the shape of another line on this section | Hold **Ctrl** with the pointer on that line, for example the partner's half. |

3. Release the left button to place it. **Esc** cancels.

This is the only way to change the width of a line that is already placed. A line never gets thinner than one unit.

## Redraw the line with the pen

Use this when the line is wrong along most of its length; it is quicker than moving many points.

1. Turn Pen Mode on.
2. Draw along the density, so that the stroke touches or crosses the old line and does not cross itself. With the
   mouse, start the stroke just beside the line, not on it: in Pen Mode a mouse drag that starts on the line still
   starts a link, or moves a hidden point.
3. Release, then click **Replace line**.

The stroke replaces the whole line; the width stays the same. A stroke that crosses itself offers no choice for the
line. With a pen tablet, **Shift** with the pen tip on the line starts the move above, and the pen drags it.

A staged short line, then a stroke along the whole ribbon that redraws it (11 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Replace line movie: a staged short line on ribbon synapse 6060, then a pen stroke along the whole ribbon that redraws it. Text version below." poster="../_static/figures/viking-clips/synapse-replace-line-still.png">
  <source src="../_static/figures/viking-clips/synapse-replace-line.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/synapse-replace-line.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/synapse-replace-line.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: location 466091 in RC1 section 250, the line of ribbon synapse 6060, drawn along the ribbon (the dark
bar), with the lines of its partners below. To stage a mistake for this demo, a short pen stroke along the top half of
the ribbon is kept with **Replace line**: the line now stops halfway. A second stroke runs along the whole ribbon,
across the short line. **Replace line** is chosen, and the line again runs the full length of the ribbon, with the
same width. The recording saves nothing.

## What each edit saves, and undo

Every edit saves when you release or click; nothing waits for a later save.

| Edit | Ctrl+Z |
| --- | --- |
| **Replace line** with the pen | Puts the old line back. |
| Moving, adding or removing a point | No undo step. |
| Moving, turning, resizing or changing the width | No undo step. |

After a mouse edit of a line, **Ctrl+Z** does not undo that edit: it reverts the edit before it that has an undo step,
which may be on another location, such as an outline you changed a minute ago. To take back a mouse edit of a line,
edit the line again by hand, or redraw it with the pen. See
[Undo an edit or get back a deleted annotation](undo-an-edit-or-get-back-a-deleted-annotation.md) for what **Ctrl+Z**
covers.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| A drag on the line draws a link line instead of moving it. | The drag started off a dot. | **Esc**. Zoom in and start on a dot (four-way arrow cursor). |
| No dots on the line. | Pen Mode is on. | Turn Pen Mode off. |
| **Ctrl**+click on a dot does nothing. | The line has only two points. | Add a point first, or redraw it with the pen. |
| **Ctrl**+click beside the line does nothing. | The click missed the line: the target is only as wide as the line. | Zoom in, or widen the line first. |
| The wheel changes the width, not the length. | **Shift** is still held. | Release **Shift**, then roll the wheel. |
| **Ctrl+Z** changed a different annotation. | Mouse edits of a line have no undo step, so **Ctrl+Z** reverted the edit before. | Redo that edit by hand; fix the line by editing it again. |
| No **Replace line** after a pen stroke. | The stroke crossed itself, or did not touch the line. | Draw again, as an open stroke across the line. |
| **Replace line** leaves the old line, with no message. | Part of the stroke lies where the section's registration has no mapping. | Draw within the aligned part of the section. |
| **Cannot edit annotation**: `Part of this annotation lies outside the region this section's alignment maps, so it cannot be edited on this section.` | Some of the line's points lie where the section's registration has no mapping. | Report it with the location number ([Report a bad section or registration](report-a-bad-section.md)). |
| **Could not save annotation**: `<n> of <m> points of the edited shape, the first at (<x>, <y>), lie outside the region this section's transform maps, so it cannot be saved in section coordinates. The annotation keeps its previous shape.` | You moved a point or the line where the section's registration has no mapping. | Keep the line on the aligned part of the section. |
| **Recoverable Error**: `The new linked location must be on a different section.  Location links cannot be linked on the same section.` after a drag on the line | The line is a straight-segment line (drawn by a pen **Linked location** or **Convert *ID* to line**). With the mouse such a line only takes added points; on the next section it shows as a faint line, not an arrow circle. | Point at it and press **2** to redraw it as a curved line ([Convert a location's shape](convert-a-locations-shape-circle-outline-line-and-what-it-keeps.md)), or redraw it with the pen (the button reads **Convert *ID* to line**). |
