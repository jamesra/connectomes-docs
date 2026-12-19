---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/soma_circle_agreement.py
  - connectomes-docs:media/scripts/soma_size.py (height_run, HEIGHT_SHARE)
  - connectomes-docs:media/scripts/z_truncation.py (MIN_SOMA_UM)
  - connectomes-docs:media/scripts/edge_effects.py (nm_per_px)
  - connectomes-docs:media/scripts/compare_cell_class.py (get_all, chunks)
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Username: last username to modify the row; Radius: sqrt(area / pi) of a shape with an area)"
  - "Viking:AnnotationInterfaces/LocationType.cs (TypeCode: 1 circle, 4 polygon, 6 curve polygon)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); every Location with TypeCode 1, 4 or 6 and a radius of 2 µm or more, with its Username; the Structures they belong to; 2026-12-06)"
---

# Measure how consistently annotators draw soma circles

Find out how much a soma's drawn size depends on who drew it: each annotator's circles against the shapes other
annotators drew on the same soma a few sections away, the jump in size where one annotator hands over to another,
and the few cells drawn with both circles and outlines. The script reads RC1's public OData service; no account and
no Viking. It shows annotators only as anonymous ids.

Most RC1 somata were drawn by several people, a few sections each, and a soma changes little from one 70 nm section
to the next. So where one annotator's circle sits beside another's, the difference is mostly how the two draw. If
one annotator drew a class's somata larger, a soma size or volume difference between classes could come from the
drawing, not the tissue. This page measures that; it does not measure how far all circles lie from the membrane.
For that, see [Measure soma volume from outlined cells (Cavalieri) and how much circles inflate it](measure-soma-volume-and-how-much-circles-inflate-it.md).

## What the script measures

`soma_circle_agreement.py` reads every circle or outline in RC1 that is at least 2 µm in radius (for an outline,
the radius of a circle of the same area) on a cell. Per cell and section it keeps the widest shape. It keeps the run
of sections around the cell's widest cross-section where the cell stays at least half as wide, the soma rule of
[Measure soma size per class](measure-soma-size-per-class.md). Neurons are cells with a firm class label other than
the glia labels `MC` (Müller cells) and `uG` (microglia). A cell with no label or a doubtful one (`GC?`, `uG?`) is
unlabelled, neither neuron nor glia
([Record a cell's class](record-a-cells-class-when-the-soma-is-outside-the-volume-or-the-class-is-uncertain.md)).

| Output | Means |
|---|---|
| `Annotator` | An anonymous id: `A01` drew the most soma shapes in RC1, `A02` the next. `unknown`: the shape has no user name, or a network address in place of one (early clients) |
| `Offset_pct`, `Low_pct`, `High_pct` | Per annotator: the median of their circle's area against the median area of the shapes other annotators drew on the same cell within 2 sections, in per cent, with a 95 % interval from resampling cells. Needs 2 or more such sections per circle; reported for annotators with 50 or more circles on 5 or more cells |
| `Step`, `Handover` | For two consecutive sections both drawn as circles: the change of area (natural log of the ratio), and whether two different annotators drew them |
| `Ratio` | On a cell drawn partly with circles and partly with outlines: a circle's area over the median outline area within 2 sections |
| `MixOffset_pct`, `Main`, `Main_share`, `Unrated_share` | Per class with 5 or more cells: the offset the class's mix of annotators alone would give its circles; the annotator who drew the largest share, and that share; the share by annotators without a reported offset |

Viking keeps on each shape the user name of the last person to change it (`Username`), not the person who first
drew it. A shape resized by a reviewer counts as the reviewer's.

## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`soma_circle_agreement.py <../../media/scripts/soma_circle_agreement.py>`,
   {download}`soma_size.py <../../media/scripts/soma_size.py>`,
   {download}`z_truncation.py <../../media/scripts/z_truncation.py>`,
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>`,
   {download}`edge_effects.py <../../media/scripts/edge_effects.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`morphometrics.py <../../media/scripts/morphometrics.py>`,
   {download}`cable_distance.py <../../media/scripts/cable_distance.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>` and
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>` into the folder.
3. Run it:

   % check: run
   ```console
   python soma_circle_agreement.py --out . --figure
   ```

   It takes under a minute. It prints how many somata and annotators it found, one row per annotator, the steps
   between sections, the circle-to-outline ratios and one row per class, and writes
   `rc1_soma_annotator_offsets.csv`, `rc1_soma_steps.csv`, `rc1_soma_circle_vs_outline.csv`,
   `rc1_soma_class_offsets.csv` and `rc1_soma_circle_agreement.png`.

## Read the result

```{figure} ../_static/figures/soma-agreement/rc1_soma_circle_agreement.png
:alt: Three panels, one above the other. Top, a dot plot of anonymous annotators, each dot the median circle area against others' shapes nearby with a 95 percent interval, around a dashed line at 0. Middle, two histograms of area change between consecutive sections, same annotator (green) and handover (orange). Bottom, one row per cell, each dot a circle's area over the nearby outline's, neurons green and glia orange. Numbers in the text version below.
:width: 90%

How large each annotator draws a soma circle against the others (top), the size change between sections where one
annotator kept drawing and where another took over (middle), and circles against outlines on the same cell
(bottom), from `soma_circle_agreement.py --figure` (RC1 OData, 2026-12-06).
```

Text version: Three panels, one above the other. Top, a dot plot of 13 anonymous annotators, each dot the median area of their soma circles against other annotators' shapes nearby, with a 95 percent interval; the dots run from about minus 3 percent (A05) to plus 5 percent (A16), and the dashed line for all annotators is at 0. Middle, two histograms of the area change between consecutive sections drawn as circles; the same-annotator histogram (green, median 5.9 percent) is taller near 0 than the handover histogram (orange, median 7.8 percent), and both have long tails. Bottom, one row per cell drawn partly with circles and partly with outlines, each dot a circle's area over the nearby outline's: 11 neurons (green) lie mostly between 0.5 and 0.9, one at 1.1; glia (orange) lie between 0.36 and 0.6 except one Müller cell at about 1.2.

What RC1 showed (2026-12-06):

- **Many hands per soma.** 715 neuron somata carry soma-sized shapes, almost all circles (99.9 %). A soma's
  sections were last changed by a median of 5 named annotators; 24 of 713 somata were drawn by one. 29 % of the
  shapes have no usable user name.
- **Annotators agree within a few per cent.** 12,229 circles on 690 cells had other annotators' shapes within 2
  sections. 13 annotators drew enough to be rated. Their median offsets run from -3.1 % (A05) to +5.1 % (A16) of
  area, a standard deviation of 2 % between annotators. For the four who drew most (A01 to A04, 509 to 612 cells
  each) the offset is within ±0.5 %. In diameter these are half as large: +5 % of area is +2.5 % of diameter.
- **One circle against its neighbours varies more than annotators do.** Single circles sit between -6.6 and
  +6.5 % of their neighbours' area (quartiles), whoever drew them. Most of the scatter is the drawing of each circle,
  not a habit of the annotator.
- **Handovers add a little.** Between consecutive sections the area changes by a median of 5.9 % when the same
  annotator drew both (14,672 pairs) and 7.8 % at a handover (5,860 pairs).
- **Class mixes cancel out.** Every class with 5 or more traced somata was drawn by 8 or more annotators, and the
  largest share any one annotator drew is two thirds (`yAC SAC`, 7 cells). The offset the mix alone gives a class
  is under 0.5 % of area for every class.
- **Circles against outlines on one cell.** Only 11 neurons and 5 Müller cells have both near each other. On the
  neurons the circles are smaller than the outlines (median 0.71 of the area, 28 circles); most of these outlines
  lie on sections 1 to 4, at the top of the volume. Cells 410 (sections 68 and 69) and 5485 (sections 14 to 18)
  give 0.70 to 0.79 inside the volume. Too few cells to be a correction factor; read it as: on these cells the
  circles were drawn inside the membrane.

So in RC1 a difference in soma size between two classes of more than a few per cent of area does not come from who
drew the circles. Whether the circles as a whole sit inside, on or outside the membrane is a separate question that
these numbers cannot answer.

## Check a class or a cell before you report a size

1. **Your class.** Open `rc1_soma_class_offsets.csv` and find your classes. Compare the difference in
   `MixOffset_pct` between two classes with the difference in area you found. Check `Unrated_share`: the share drawn
   by annotators with too few circles to rate, or without a user name.
2. **One cell.** In Python, see who drew a soma's sections:

   % check: run
   ```python
   from soma_circle_agreement import annotator_offsets, neighbour_offsets, soma_shapes

   shapes = soma_shapes()
   print(shapes[shapes["ParentID"] == 410][["Z", "TypeCode", "Radius_um", "Annotator"]].head(10))
   offsets = neighbour_offsets(shapes)
   print(annotator_offsets(offsets))
   ```

   `soma_shapes()` returns one row per soma section, indexed by Location ID, with `ParentID` (the cell),
   `Label`, `Group`, `TypeCode` (1 circle, 4 or 6 outline), `Radius_um`, `Area_um2` and `Annotator`.
   `neighbour_offsets(shapes)` one row per compared circle (`Offset` is the natural log of the area ratio);
   `section_steps(shapes)`, `circle_vs_outline(shapes)` and `class_offsets(shapes, annotators, offsets)` give the
   other tables.
3. **Look at it.** Open the cell in Viking ([Find a cell](find-a-cell.md)) and step through a handover: see whether
   the circles follow the membrane.

## Report

- That the somata were drawn as circles by several annotators, the spread of annotator offsets (here -3 to +5 % of
  area) and your classes' `MixOffset_pct`.
- The date of the query ([Make an analysis reproducible](make-an-analysis-reproducible.md)). The anonymous ids are
  ranks on that date and change when annotators draw more; don't compare ids across dates.
- Don't publish user names: report annotators as anonymous ids.

## Limits

- **Relative, not absolute.** Every offset is against other annotators. If all annotators draw circles a little
  large, this page cannot see it ([soma volume page](measure-soma-volume-and-how-much-circles-inflate-it.md)).
- **Last person to change the shape.** A reviewer's resize, or a correction drawn over another's circle, is
  credited to the reviewer.
- **Neighbouring sections differ in the tissue too.** A circle is compared with sections up to 140 nm away. Near the
  top and bottom of a soma the cell narrows from section to section; that adds to every annotator's scatter, and
  the pooled median (0.0 %) shows it does not shift the offsets.
- **Only the soma's middle.** Shapes under 2 µm in radius are not read, so where a soma tapers below that the
  comparison stops.
- **`unknown` shapes.** 29 % of shapes carry no user name or a network address. They serve as neighbours but are not
  rated.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'soma_size'` (or another helper) | A shared script is not in the folder | Download all eleven scripts into one folder (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib | Install the packages (step 1), or run without `--figure` |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |
| An annotator's id is different from last time | Ids are ranks by number of shapes on the day of the query | Compare offsets within one run |
