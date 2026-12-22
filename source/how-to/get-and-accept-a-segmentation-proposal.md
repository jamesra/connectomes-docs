---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationModeToolbar.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationStatusChips.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/*.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/*.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Properties/Settings*.cs
  - Viking-Net4.8:Clients/WebAnnotationWPFControls/Forms/AnnotationPreferencesDialog.xaml
  - "connectomes-docs:media/scripts/viking_clips/clips/paintbrush-segment.yaml"
  - "connectomes-docs:media/scripts/viking_clips/clips/autopoly-proposals.yaml"
  - "connectomes-docs:media/scripts/viking_clips/clips/autopoly-accept.yaml"
  - "connectomes-docs:media/scripts/viking_clips/clips/resegment.yaml"
  - "connectomes-docs:source/how-to/draw-outlines-pen-and-segmentation.md (Pen Mode, clipping against other cells; linked, not repeated)"
---

# Get and accept a segmentation proposal

How to let the segmentation service (SAM2) propose a cell's outline, then accept, correct or reject it.

Proposals are clipped against other cells' outlines, and an accepted outline merges with the cell's own:
[Outlines of different cells](draw-outlines-pen-and-segmentation.md#outlines-of-different-cells). To draw or correct
an outline by hand: [Draw and correct cell outlines with Pen Mode](draw-outlines-pen-and-segmentation.md). How the
service works and how accurate it is: [Automatic segmentation](../explanation/automatic-segmentation.md).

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

To get proposals for one cell only, for example when many cells are in view, choose **Annotation > Auto Polygonize One
Cell...**, type the cell number and click **OK**. Auto polygonize turns on for that cell's circles, on every section you
visit, and the status chip shows the cell (for example **AutoPoly C 8892**). Leave the number empty, or turn **Auto
Polygonize Circles** off, to go back to every cell. The cell must be a cell, not a child structure.

<!-- media wanted: re-record the proposals clip (autopoly-proposals): proposals now carry four buttons, the paint mask triangle among them -->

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
4. To correct the proposal with the paintbrush, click the blue triangle with a paintbrush in the proposal. One click
   opens the mask painter, as **Paint mask** in the right double-click menu does; **Esc** puts the proposal back.
5. Instead of the buttons: right double-click the circle and choose **Accept segmentation** (the first item), or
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

An accepted outline merges with any polygon of the same structure that it overlaps on that section
([Draw and correct cell outlines with Pen Mode](draw-outlines-pen-and-segmentation.md#outlines-of-different-cells)).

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
| Accepting a proposal needs a precise click on its thin outline. | The outline is one line wide. | Use the green check button (click, then **?**), or right double-click the circle and choose **Accept segmentation**. |
| The check does nothing on the first click. | Each button needs two clicks, so a stray click does not accept. | Click once, wait for **?**, click **?** within 2 seconds. |
| The proposal's buttons are missing. | Buttons fade out when they would be too small to hit at this zoom. | Zoom in, or right double-click the circle and choose **Accept segmentation**. |
| No proposals appear; the status bar shows **AutoPoly Zoom**. | Automatic proposals run only up to **Max Auto-Segment Downsample** (default 2). The status bar's **Magnification** shows the current {term}`downsample`; larger means zoomed out further. | Zoom in until **Magnification** is at or below the limit. Raise the limit (up to 6) in **Edit > Annotation Preferences > Segmentation** only for very large cells. |
| No proposals appear for some circles. | The circle is partly off screen, too near the edge, smaller than **Auto Polygonize Min Size**, or belongs to a child structure. | Centre the circle in the view. Child structures keep their circles. |
| `Segment skipped: zoom in (max downsample …).` on the status bar | The paintbrush request was made zoomed out past the limit. | Zoom in and paint again. |
| `No segmentation service is selected.` after **Tab** | No segmentation service is chosen. | Click **Seg Off** on the status bar and choose a service. |

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
