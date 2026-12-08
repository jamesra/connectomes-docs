---
page-kind: tutorial
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells appear only as examples)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/SameStructureMerge.cs (an accepted proposal and a pen loop round a circle take in the cell's circles on that section that they touch or hold, with their links; a pen loop asks before it takes in polygons; a manual polygon merges only with overlapping polygons and leaves circles alone)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/LocationSiblingMerge.cs (the location kept is the one with the most links, then the lowest number; the others' links move to it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/AutoCirclePolygonizeController.cs (Accept: carve against other cells' outlines, apply to the kept location, move links, delete the others)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/ChangeTypeAction.cs (ChangeToPolygonAction: the circle's location becomes a curve polygon; 'Merge polygons' question)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (AddConvertCircleActions: a closed pen loop offers a convert choice for each circle it overlaps)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Pen/ActionSelectionCanvasControl.cs (button label 'Convert <ID> to polygon')"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Change Shape: Convert to Polygon, Segment to Polygon...; UpdateLocationShapeFromVolumePolygon)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/CellOverlap/*.cs (checkerboard and Give overlap to)"
  - "connectomes-docs:source/how-to/find-the-sections-where-a-cell-is-still-drawn-with-circles.md, draw-outlines-pen-and-segmentation.md, find-two-cells-traced-through-one-profile.md (scripts and steps; linked, not repeated)"
  - "connectomes-docs:media/scripts/viking_clips/clips/autopoly-accept.yaml"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(173511) Locations, LocationLinks and children; Locations/$count on sections 123, 124 and 125; circle-sections and overlap scripts run on cell 173511, 2026-12-07)"
---

# Redraw a circle-traced cell with outlines: cell 173511 in RC1

In this lesson you replace the circles of one traced cell with outlines that follow its membrane, section by
section: you list the sections still drawn with circles, let segmentation propose outlines where it can, draw pen
loops where it can't, and check that the new outlines don't overlap the neighbouring cells.

The cell is 173511 in RC1, a short piece of a cell labelled AC (amacrine cell): 13 sections, 5 of them already outlined. You do the
drawing in Viking; nothing in this lesson writes to the volume for you.

Why it matters: a circle says where the cell is and roughly how thick. An outline follows the membrane, so the
cell's area, volume and 3D shape, and the overlap checks against its neighbours, are measured from the tissue
([Measure soma volume and how much circles inflate it](../how-to/measure-soma-volume-and-how-much-circles-inflate-it.md)).

## Before you start

You need:

- Viking, signed in with an account that may annotate RC1 ([Connect to a volume](../how-to/connect-to-a-volume.md)).
  The anonymous login can look but not draw.
- A segmentation service: the status bar shows **Seg Ready**
  ([Choose a segmentation service](../how-to/choose-a-segmentation-service.md)).
- Python 3, for the two read-only checks.
- To have done [Your first Viking session](first-viking-session.md), or to know how to move between sections and go
  to a location number.

Redrawing changes a cell someone else traced. Check that nobody is working on 173511, and claim it
([Pick a cell to trace and hand it on](../how-to/pick-a-cell-and-hand-it-on.md)). If someone has redrawn it already,
step 1 shows that; take a cell from that step's list for the whole volume instead, and follow the same steps.

## 1. List the sections still drawn with circles

1. Copy the script from [Find the sections where a cell is still drawn with circles](../how-to/find-the-sections-where-a-cell-is-still-drawn-with-circles.md),
   and set `cells = [173511]`.
2. Run it. On 2026-12-07 it printed:

   ```text
   cells drawn only with outlines: 0
   cells partly outlined: 1
   cells with no outline: 0
     173511 AC: circles only on 8 of 13 sections (121-123, 125, 131-134); circles beside outlines on 0; points on none; first: section 121, location 1469187
   work list: circle-sections.csv
   ```

3. Open `circle-sections.csv`. Its `several_circles_sections` column says `121-123, 125`: two circles on each of
   those sections.

Here is the cell, read from that list and from the cell's links:

| Sections | What is there | What you will do |
| --- | --- | --- |
| 121-123, 125 | Two circles on each: two branches. One branch's circles are about 300 to 430 nm in radius; the other's shrink from about 280 nm on 121 to about 100 nm on 125. Both branches end on 121, each marked **Terminal**. | One outline per branch on each section. |
| 124 | Nothing. RC1's section 124 holds almost no annotation; the branches are linked straight from 123 to 125. | Leave it ([Recognise damaged and missing sections while tracing](../how-to/recognise-damaged-and-missing-sections-while-tracing.md)). |
| 126-130 | Outlines already. The two branches join on 126. | Nothing. |
| 131-134 | One circle each. The last one, on 134, is small and marked **Terminal**. | One outline each. |

## 2. Go to the first circle

1. Open RC1 in Viking.
2. Press **F12**, type `1469187` and press **Enter**. Viking goes to section 121 and centres the circle of the branch that narrows.
   The other branch's circle is a few µm away on the same section.
3. Zoom in until the status bar's **Magnification** is 2 or less. Automatic proposals pause above that
   (the status bar then reads **AutoPoly Zoom**).

## 3. Accept the proposals that follow the membrane

1. Turn on **AutoPoly** on the status bar. It reads **AutoPoly On**.
2. Keep the view still for half a second. A proposed outline appears over each circle of a cell in view, in that
   cell's colour, with a green check, a red X and a gray eye inside it.
3. Look at the proposal on the other, wider branch. Follow its edge round: it should lie on the dark line of the membrane all the
   way, and not cross into the neighbour.
4. If it does, click the green check, wait for **?**, and click **?** within 2 seconds.

What you will see: the circle is replaced by a filled outline in the cell's colour. It is the same location, so its
links to 122 and its **Terminal** mark stay. Other cells' proposals stay where they were.

The same steps on another RC1 cell, 172 on section 181 (8 s, captioned, no sound; the clicks are not shown):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Accept a proposal movie: the proposal for cell 172 on RC1 section 181 becomes the outline that accepting it saves. Text version below." poster="../_static/figures/viking-clips/autopoly-accept-still.png">
  <source src="../_static/figures/viking-clips/autopoly-accept.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/autopoly-accept.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/autopoly-accept.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: RC1 section 181, close in on cell C 172, marked by a circle. Proposed outlines appear around C 172 and its
neighbors' circles, each with a check, an X and an eye. Then the proposal of C 172 is replaced by the filled outline
that accepting it saves; the other proposals stay. The recording saves nothing.

A proposal is cut back where it would cover another cell's outline or circle on the section, so it never claims a
neighbour's area. If the edge is close but not on the membrane in one place, accept it and fix that stretch with
**Replace boundary** ([Correct an outline with the pen](../how-to/draw-outlines-pen-and-segmentation.md)).

## 4. Draw a pen loop where the proposal fails

Thin processes are where proposals most often go wrong: on this cell, expect it on the branch that narrows (121-125) and on
the small last circle (134). A proposal that leaks into a neighbour, misses part of the profile, or does not come at
all needs a pen loop instead.

1. Reject the proposal: click the red X, wait for **?**, and click **?**. It stays hidden until the circle changes.
2. Turn Pen Mode on: press `*` (numeric keypad, or **Shift+8**). The status bar reads **Pen On**.
3. Draw a loop along the membrane of the branch, round the circle, and end the stroke across its own start.
4. Release. Among the buttons on the right is **Convert 1469187 to polygon**: the number is the circle's location.
   Click it.

What you will see: the circle becomes your outline, in the cell's colour. Its links and its **Terminal** mark stay.

What the loop takes with it: any other circle of this cell on the section that the loop touches or holds is merged
into the outline, and its links, **Terminal**, **Off Edge** and tags move to the outline. On this cell the two branches lie apart, so draw one loop per
branch; a loop round both would make one outline across the gap between them. If the loop overlaps an outline this
cell already has on the section, Viking asks **Merge polygons**: answer **Yes** only if both are the same profile.

<!-- media wanted: a pen loop drawn round a circle of a cell, the "Convert <ID> to polygon" button, and the outline
that replaces the circle; RC1, write-free recording (runner op for the convert button, cancelled before saving). -->

Two other ways to turn a circle into an outline are on the circle's right double-click menu under **Change Shape**:
**Convert to Polygon** (a round outline the size of the circle, to reshape by hand) and **Segment to Polygon...**
(the paintbrush). Both leave the cell's other circles on the section alone; they merge only with outlines of the cell
that they overlap. Delete a leftover circle yourself if it marked the same profile.

Note: in older circle-traced cells you may meet "Hopscotch": several circles stepping along one process that runs in
the section plane. One loop round the whole profile replaces them all
([Trace across a branch point and a tangential process](../how-to/trace-across-a-branch-point-and-a-tangential-process.md)).
Cell 173511 has none: its two circles per section are two branches.

## 5. Work through the sections

1. Outline both branches on 121, then press **+** to step to 122 and outline both again.
2. Do the same on 123. Press **+** twice: the cell has no location on 124, so go on to 125.
3. On 125, the narrow branch's circle is small (about 100 nm in radius). If no proposal comes, draw the loop.
4. Step over 126-130: they are outlined already. Look at how the two branches join on 126.
5. Outline 131, 132, 133 and 134.

On each section, turn Pen Mode off when you go back to proposals: a left-drag with Pen Mode on draws a stroke.

## 6. Check for overlaps with the neighbours

On one section an area belongs to one cell only. Proposals and pen loops are both cut back against the outlines and
circles other cells already have on the section, so an overlap left now is usually an older outline, or a
neighbour's outline that itself crosses the membrane (the cut follows that outline, not the tissue).

1. On each section you outlined, look for a checkerboard of two colours along the new outline: there two cells'
   outlines overlap.
2. Right double-click the checkerboard and choose **Give overlap to**, and the cell that owns the area. Look at the
   membrane to decide. **Ctrl+Z** undoes it.
3. Run the script in [Find two cells traced through one profile](../how-to/find-two-cells-traced-through-one-profile.md)
   with `cells = [173511]`. It also measures circles, which the checkerboard does not show. Before the redrawing it
   printed:

   ```text
   cells: 1
   pairs of cells with overlapping locations: 0
   ```

   After yours it should still say 0. A pair it lists is a place where your outline reaches into another cell, or
   theirs into yours: fix it with **Give overlap to** or **Replace boundary**.

## 7. Check the ends and the list

1. Go to the three ends: the two branch tips on 121 and the last location on 134. Each location number should be
   drawn in black (or white on a dark cell), not orange: the **Terminal** mark is still on it
   ([Mark the ends of a cell](../how-to/mark-the-ends-of-a-cell.md)). A merge keeps the mark: the merged location
   takes every end mark and location tag of the circles it took in. If one is orange anyway, put **Terminal** back
   with **Shift+X**.
2. Run the circle-sections script from step 1 again. When every section is outlined it prints:

   ```text
   cells drawn only with outlines: 1
   cells partly outlined: 0
   cells with no outline: 0
   work list: circle-sections.csv
   ```

   A section still listed has a circle left on it: go there and look for it.
3. Hand the cell back: remove your claim and say in the cell's notes that it is outlined
   ([Label, tag and add notes](../how-to/label-tag-and-note-a-structure.md)).

## What you did

You replaced the circles of one cell with outlines on 8 sections, used proposals where they followed the membrane and
pen loops where they did not, and checked the new outlines against the neighbours and the cell's ends. The cell's
links, synapse halves and end marks are the ones it had.

Next:

- Plan a larger cell: [Find the sections where a cell is still drawn with circles](../how-to/find-the-sections-where-a-cell-is-still-drawn-with-circles.md)
  ranks a volume's cells.
- Check a finished cell: [Check your own cell before you tag it Done](../how-to/check-your-own-cell-before-you-tag-it-done.md).
- Check that end marks still agree with the cell's synapses:
  [Find cells whose end marks contradict children beyond them](../how-to/find-cells-whose-end-marks-contradict-children-beyond-them.md).

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
