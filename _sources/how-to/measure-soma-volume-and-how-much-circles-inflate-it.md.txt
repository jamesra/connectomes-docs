---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/soma_volume.py
  - connectomes-docs:media/scripts/soma_size.py (cross_sections, height_run, soma_table, HEIGHT_SHARE)
  - connectomes-docs:media/scripts/z_truncation.py (volume_ends, MIN_SOMA_UM)
  - connectomes-docs:media/scripts/edge_effects.py (nm_per_px)
  - connectomes-docs:media/scripts/compare_cell_class.py (class_cells, get_all)
  - connectomes-docs:media/scripts/soma_circle_agreement.py (cell_group, GLIA)
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Radius: sqrt(area / pi) of a shape with an area, from MosaicShape)"
  - "Viking:AnnotationInterfaces/LocationType.cs (TypeCode: 1 circle, 4 polygon, 6 curve polygon)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Structures and Locations of every cell labelled GAC Aii; every Location with TypeCode 4 or 6 and a radius of 2 µm or more, with its MosaicShape, and the Structures it belongs to; 2026-12-06)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (first and last TEM section, section thickness; 2026-12-06)"
  - "PubMed:3430576 (Gundersen and Jensen 1987), 3288247 (Gundersen et al. 1988)"
---

# Measure soma volume from outlined cells (Cavalieri) and how much circles inflate it

Measure each soma's volume of an RC1 class by summing the areas drawn on its sections, compare it with the sphere
shortcut, and find out how much a circle drawn in place of an outline adds. The script reads RC1's public OData
service; no account and no Viking.

RC1's sections run parallel to the retinal layers, 70 nm apart, and on each section an annotator drew the soma as a
circle or an outline that follows the membrane. **Cavalieri's principle** gives the volume of any shape cut into
parallel slices: the sum of the slice areas times their spacing (Gundersen and Jensen 1987; Gundersen et al. 1988).
With every section drawn, nothing is sampled and nothing is assumed about the shape. What is left is how well each
drawn shape matches the soma, and a circle can match only a round one.

This page measures volume. For the soma's diameter and height, and which somata the volume's ends and edge cut, see
[Measure soma size per class](measure-soma-size-per-class.md); run
[Check that a class is complete before population statistics](check-that-a-class-is-complete-before-population-statistics.md)
first.

## What the script measures

`soma_volume.py` uses the same soma and the same cut-soma rule as `soma_size.py`:

| Column | Means |
|---|---|
| `Volume_um3` | Cavalieri volume: on each section of the soma, the area of the widest circle or outline, times 70 nm, summed. The soma is the run of sections around the widest cross-section where the cell stays at least half as wide |
| `Sections`, `Spacing` | Sections of that run with a shape, and the median step between them. A section drawn after a gap stands for the sections half-way to its neighbours, so a soma drawn on every third section is measured too |
| `CircleShare` | Share of the volume that comes from circles rather than outlines |
| `Sphere_um3`, `SphereRatio` | A sphere with the widest cross-section's diameter, and that sphere against the Cavalieri volume |
| `Keep`, `Reason`, `HeightOpen` | From [Measure soma size per class](measure-soma-size-per-class.md): left out when the soma is cut by an end or the edge; `HeightOpen`: the run reaches the first or last section, so the volume is a lower bound |

For the inflation it reads every outline in RC1 on a cell, 2 µm or more in radius (the radius of a circle of the
same area), with its shape, and puts two circles on each:

| Circle | Drawn as | Stands for |
|---|---|---|
| **Fitted** | Centred on the outline, radius its mean distance to the outline | A circle fitted by eye to the membrane |
| **Covering** | The smallest circle that holds the whole outline | A circle drawn to take in the whole soma |

`FittedRatio` and `CoveringRatio` are each circle's area over the outline's area. Summed over a soma traced with
outlines, they give the volume each kind of circle would have measured.

## Run it for one class

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`soma_volume.py <../../media/scripts/soma_volume.py>`,
   {download}`soma_size.py <../../media/scripts/soma_size.py>`,
   {download}`soma_circle_agreement.py <../../media/scripts/soma_circle_agreement.py>`,
   {download}`z_truncation.py <../../media/scripts/z_truncation.py>`,
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>`,
   {download}`edge_effects.py <../../media/scripts/edge_effects.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`morphometrics.py <../../media/scripts/morphometrics.py>`,
   {download}`cable_distance.py <../../media/scripts/cable_distance.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>` and
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>` into the folder.
3. Run it for AII amacrine cells:

   % check: run
   ```console
   python soma_volume.py --label "GAC Aii" --out . --figure
   ```

   It takes about a minute. It prints the medians for the whole somata, the inflation for each group of outlines,
   and one row per soma traced with outlines, and writes `rc1_GAC_Aii_soma_volume.csv` (one row per cell),
   `rc1_outline_inflation.csv` (one row per outline), `rc1_outlined_soma_volumes.csv` and `rc1_soma_volume.png`.

The script keeps only cells whose label is exactly what you typed (OData's `Label eq` ignores case).

## Read the result

```{figure} ../_static/figures/soma-volume/rc1_soma_volume.png
:alt: Two panels, one above the other. Top, a scatter of AII amacrine somata, sphere volume from the widest diameter against Cavalieri volume, with a dashed line where they are equal; most points lie above it. Bottom, histograms of circle area over outline area: fitted circles (green) peak just above 1, covering circles (orange) spread higher and pile up at 3 and above. Numbers in the text version below.
:width: 90%

AII amacrine soma volume from summed sections against the sphere shortcut (top), and what a circle on each outlined
neuron cross-section would add (bottom), from `soma_volume.py --label "GAC Aii" --figure` (RC1 OData, 2026-12-06).
```

Text version: Two panels, one above the other. Top, a scatter of 25 AII amacrine somata, the sphere volume from the widest diameter (about 190 to 760 cubic micrometres) against the Cavalieri volume (about 130 to 490), with a dashed line where they are equal; most points lie above the line, a few below. Bottom, histograms of circle area over outline area for 73 outlines on RC1 neurons. The fitted-circle histogram (green) has a tall peak just above 1, a smaller group from 1.15 to 1.3 and a thin tail to 3; the covering-circle histogram (orange) spreads from 1.2 to 2.9 with its largest group piled at 3 and above.

What RC1 showed (2026-12-06):

- **AII somata, Cavalieri.** 25 of the 74 cells labelled `GAC Aii` have a whole soma and a closed run of sections
  (35 have no soma, 13 are cut by an end or the edge, and the run of cell 3679 reaches an end). Median volume 346 µm³ (quartiles 298
  to 367), over a median of 98 sections. Every one was drawn with circles (`CircleShare` 1.00).
- **The sphere shortcut is off by cell.** A sphere with the widest diameter gives a median of 406 µm³, 1.22 times the
  Cavalieri volume, and from 0.62 to 1.70 times it cell by cell. An AII soma is not a sphere: its height (median
  8.05 µm) is shorter than its diameter (median 9.19 µm). Do not use the sphere.
- **Circles on neuron outlines.** 73 outlines on 14 neurons, half of them (36) on one AII amacrine cell (410): the
  fitted circle adds a median of 17 % of area (quartiles 2 to 128 %); the covering circle adds 156 % (quartiles 51
  to 672 %). Outlines with a process leaving them make the long tail. No neuron soma in RC1 is traced with
  outlines through its height, so there is no neuron volume to compare.
- **Glia.** Neurons are cells with a firm class label other than the glia labels `MC` (Müller cells) and `uG`
  (microglia); a cell with no label or a doubtful one (`uG?`, `GC?`) is neither. On 2456 outlines of Müller cells
  the fitted circle adds 27 % and the covering circle 180 %: their cross-sections are irregular. On 124 outlines of 3 microglia the fitted circle adds 3 % and the covering circle
  58 %. On the two microglial somata traced with outlines (cells 5016 and 18999) the fitted circles would add 17
  and 11 % to the volume, the covering circles 138 and 88 %.

So if the annotators drew circles on or around the membrane, the AII volumes above are too large by somewhere
between a few per cent (circles fitted to the membrane) and more than half (circles drawn round the soma). Real
circles need not do either: on the 11 RC1 neurons with circles and outlines on nearby sections, the circles were
smaller than the outlines (median 0.71 of the area; most of those outlines lie on sections 1 to 4), see
[Measure how consistently annotators draw soma circles](measure-how-consistently-annotators-draw-soma-circles.md).
That is too few cells to say which way the AII circles err. Open a few AII somata in Viking ([Find a cell](find-a-cell.md)) and look at where the circle
lies against the membrane before you report a volume.

## Get a volume you can report

1. **Outline the somata you need.** Trace the soma's membrane as an outline on every section, or on every second
   or third section through the whole soma ([Draw and correct cell outlines](draw-outlines-pen-and-segmentation.md)).
   The script weights a section drawn after a gap by the sections it stands for. Check that `CircleShare` is near 0
   for those cells.
2. **Compare like with like.** If two classes were drawn differently (circles in one, outlines in the other),
   the difference in volume can come from the drawing. Compare `CircleShare` first.
3. **Report the drawing.** Say whether the volumes come from circles or outlines, and give the inflation
   measured here as the range for circles.

## Use it in Python

Start `python` in the folder and paste:

% check: run
```python
from soma_volume import outline_inflation, soma_volumes

cells = soma_volumes("GAC Aii")
whole = cells[cells["Keep"] & (cells["HeightOpen"] == False)]
print(whole[["Volume_um3", "Sphere_um3", "SphereRatio", "CircleShare"]].describe())
shapes = outline_inflation()
print(shapes.groupby("Group")[["FittedRatio", "CoveringRatio"]].median())
```

`soma_volumes(label, min_soma_um=2.0)` returns one row per cell, indexed by cell ID; `outline_inflation()` one row
per outline, with its cell (`ParentID`), section, label and group. `outlined_soma_volumes(shapes)` sums them per
soma. Every cell ID opens in Viking ([Find a cell](find-a-cell.md)).

## Report

- The class, how many cells the cut-soma rule kept, and the median and quartiles of `Volume_um3`.
- Whether the somata were drawn as circles or outlines (`CircleShare`), and for circles the inflation range above.
- The section thickness used (70 nm), and the date of the query
  ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Limits

- **The soma's ends are cut at half width.** The run stops where the cell narrows to half its widest radius, so the
  soma's tapering top and bottom are left out. For a sphere that is about 3 % of the volume; for a soma that tapers
  into a thick dendrite, the dendrite's first micrometres may be counted.
- **One shape per section.** On each section the widest circle or outline counts. A soma drawn as two shapes on one
  section is measured by the larger.
- **The fitted and covering circles are models of how an annotator draws.** Both are at least as large as the
  outline; real circles vary by annotator and can be smaller (see above).
- **Few neuron cross-sections are outlined in RC1.** The inflation for neurons rests on 73 cross-sections from 14 cells,
  half of them on one cell; read it as a range, not a correction factor.
- **Z is the section number times 70 nm.** Section thickness varies and tissue shrinks in processing, so compare
  volumes within RC1 ([Measure soma size per class](measure-soma-size-per-class.md), Limits).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `soma_volume.py: error: no cell is labelled '<label>'; labels are case- and space-sensitive` | The label is not spelled as in RC1 | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md); quote labels with spaces |
| `0 with a whole soma and a closed run of sections` and `NaN` medians | Every soma of the class is cut by an end or the edge, or none was traced | Expected for some classes (rod bipolar cells); see [Measure soma size per class](measure-soma-size-per-class.md) |
| `ModuleNotFoundError: No module named 'ipl_depth'` (or another helper) | A shared script is not in the folder | Download all twelve scripts into one folder (step 2) |
| `requests.exceptions.HTTPError: 5xx` | The OData server or the volume host is busy | Run again |

## References

- Gundersen HJ, Jensen EB (1987) The efficiency of systematic sampling in stereology and its prediction. *J Microsc*
  147: 229-263. [doi:10.1111/j.1365-2818.1987.tb02837.x](https://doi.org/10.1111/j.1365-2818.1987.tb02837.x).
  The Cavalieri volume estimator.
- Gundersen HJ, Bendtsen TF, Korbo L, et al. (1988) Some new, simple and efficient stereological methods and their
  use in pathological research and diagnosis. *APMIS* 96: 379-394.
  [doi:10.1111/j.1699-0463.1988.tb05320.x](https://doi.org/10.1111/j.1699-0463.1988.tb05320.x).
