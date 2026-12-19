---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/soma_size.py
  - connectomes-docs:media/scripts/z_truncation.py (volume_ends, MIN_SOMA_UM; the cut-soma rule)
  - connectomes-docs:media/scripts/edge_effects.py (volume_edge, distance_inside, nm_per_px)
  - connectomes-docs:media/scripts/compare_cell_class.py (class_cells)
  - connectomes-docs:media/scripts/class_stats.py
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Radius: circle radius, or sqrt(area / pi) of an outline, from MosaicShape)"
  - "Viking:AnnotationInterfaces/LocationType.cs (TypeCode: 1 circle, 4 polygon, 6 curve polygon)"
  - "connectomes-docs:media/scripts/cell_skeleton.py (volume_radius_px: stored Radius is in mosaic pixels, about 1 % from volume)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Structures and Locations of every cell labelled GAC Aii, yAC Ai, GAC and RodBC; every Location with OffEdge true; 2026-12-06)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (first and last TEM section; 2026-12-06)"
  - "PubMed:21311605 (Anderson et al. 2011, RC1), 19855814 (Anderson et al. 2009, Viking)"
---

# Measure soma size per class

Measure the soma diameter, cross-section area and height of every cell of an RC1 class, leave out the somata that
the volume's ends or edge cut, and compare two classes. The script reads RC1's public OData service; no account and
no Viking.

RC1 is a column of rabbit retina 0.25 mm across, through the inner nuclear, inner plexiform and ganglion cell layers
(Anderson et al. 2011). Its sections run parallel to the retinal layers, so each section cuts a soma en face, as a
retinal wholemount shows it. On each section an annotator drew the soma in Viking (Anderson et al. 2009) as a circle
or an outline. The widest of those cross-sections gives the soma's en-face diameter; the sections it spans give its
height across the layers.

Before you start, run [Check that a class is complete before population statistics](check-that-a-class-is-complete-before-population-statistics.md)
for the class: its spellings and cells with no soma decide which cells you have.

## What the script measures

| Column | Means |
|---|---|
| `Radius_um`, `Diameter_um` | The widest cross-section drawn on the cell: a circle's radius, or for an outline the radius of a circle of the same area. Diameter is twice that |
| `Area_um2` | The area of that cross-section |
| `SomaZ`, `Shape` | Its section, and whether it was drawn as a circle or an outline |
| `Height_um` | How far along Z the cell stays at least half as wide as its widest cross-section (gaps of up to 3 unannotated sections are stepped over): a rough soma height |
| `HeightOpen` | That run reaches the first or last section, so the height is a lower bound |
| `ToEnd_um`, `ToEdge_um` | How far the widest cross-section lies from the nearer end of the volume (along Z), and its centre from the lateral edge |
| `Keep`, `Reason` | The cut-soma rule below |

Only circles and outlines count; points and lines drawn with a width have no cross-section.

## The cut-soma rule

[Check how truncation at the top and bottom of the volume biases per-cell measures](check-how-truncation-at-the-top-and-bottom-of-the-volume-biases-per-cell-measures.md)
shows that many somata in RC1 reach past its first or last section: every rod bipolar soma, most ganglion cell
somata, and some amacrine somata. For a soma cut that way the widest section may be outside the volume, so its
diameter is a lower bound, and its height is short. The script leaves a cell out when:

| `Reason` | Test | Why |
|---|---|---|
| `no soma traced` | Widest cross-section under 2 µm radius (`--min-soma-um`) | The widest shape is a process |
| `soma cut by the first or last section` | The nearer end is closer than the soma's radius (`SomaCut` on the Z page) | Part of the soma lies above section 1 or below the last |
| `soma cut by the lateral edge` | The lateral edge is closer than the radius | Part of the soma lies outside the imaged column |

For `Height_um`, also leave out the cells with `HeightOpen` true. Write the rule down before you compute, and report
how many cells it dropped ([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)).

## Measure one or more classes

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`soma_size.py <../../media/scripts/soma_size.py>`,
   {download}`z_truncation.py <../../media/scripts/z_truncation.py>`,
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>`,
   {download}`edge_effects.py <../../media/scripts/edge_effects.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`morphometrics.py <../../media/scripts/morphometrics.py>`,
   {download}`cable_distance.py <../../media/scripts/cable_distance.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>` and
   {download}`class_stats.py <../../media/scripts/class_stats.py>` into the folder.
3. Measure AII amacrine cells, Ai amacrine cells and the cells labelled only as glycinergic amacrine (`GAC`):

   % check: run
   ```console
   python soma_size.py --label "GAC Aii" --label "yAC Ai" --label GAC --out . --figure
   ```

   It takes under a minute. For each class it prints the cells per reason and the median and quartiles of each
   measure for the kept cells and for the cut ones, and writes `rc1_<label>_soma.csv` (every cell) and
   `rc1_<label>_soma_kept.csv` (the kept cells). With `--figure` it draws `rc1_GAC_Aii_yAC_Ai_GAC_soma.png`.

The script keeps only cells whose label is exactly what you typed (OData's `Label eq` ignores case).

## Read the result

```{figure} ../_static/figures/soma-size/rc1_GAC_Aii_yAC_Ai_GAC_soma.png
:alt: A dot plot of soma diameter, 4.5 to 12 micrometres, one row per class. GAC, top: 43 filled green circles for kept cells and 73 hollow orange squares for cut ones, mixed together between about 6 and 10.5 micrometres; a black bar marks the kept median, 8.1 micrometres. yAC Ai, middle: 7 kept cells and 9 cut ones, mostly between 9 and 11 micrometres; kept median 10.3. GAC Aii, bottom: 26 kept cells between 7 and 11.3 micrometres, kept median 9.1; the 13 cut ones lie mostly to the right, between 9.5 and 12, with one at 4.7.
:width: 90%

Soma diameter per cell for three RC1 amacrine classes, kept cells filled and cut ones hollow, from
`soma_size.py --label "GAC Aii" --label "yAC Ai" --label GAC --figure` (RC1 OData, 2026-12-06).
```

What RC1 showed (2026-12-06):

| Class | Kept | Cut by an end | Cut by the edge | No soma | Kept diameter, median (quartiles) | Kept height, median |
|---|---|---|---|---|---|---|
| `GAC Aii` | 26 | 12 | 1 | 35 | 9.05 µm (8.51 to 9.76) | 8.05 µm |
| `yAC Ai` | 7 | 8 | 1 | 134 | 10.26 µm (9.32 to 10.34) | 6.30 µm |
| `GAC` | 43 | 72 | 1 | 39 | 8.06 µm (7.54 to 8.89) | 6.09 µm |

- **The cut somata are not a random sample.** The 13 cut AII somata have a median diameter of 10.20 µm against
  9.05 µm for the kept ones. Pooling them would raise the class median, by an amount that depends on where in the
  volume the cut cells sit, not on the cells. Keep the rule.
- **Every kept soma was drawn as a circle.** The diameter is the annotator's circle fitted to the soma on its widest
  section, not a traced membrane.
- **Rod bipolar cells cannot be measured.** 66 of 69 somata are cut by section 1 (`--label RodBC` keeps 3).
- **Height is coarse.** It counts sections at 70 nm each and is shorter for a soma whose widest circle is drawn
  generously; read it as a check, not a shape measure.

## Compare two classes

`class_stats.py` takes the two kept tables:

% check: run
```console
python class_stats.py rc1_GAC_Aii_soma_kept.csv rc1_GAC_soma_kept.csv --measure Diameter_um
```

On 2026-12-06 the AII somata were wider than the somata labelled only `GAC`: median difference 0.99 µm (95 %
interval 0.37 to 1.57), Cliff's delta 0.47, permutation p 0.002, with 26 and 43 cells. `GAC` is a broad label: it
holds every glycinergic amacrine cell not yet given a narrower class, and may hold AII cells nobody named. Say that
when you report it. How to read the table: [Compare two cell classes statistically](compare-two-cell-classes-statistically.md).

Two things limit what this comparison shows. The cut-soma rule drops cells by size: a larger soma is more likely to
reach an end of the volume, and the cut AII somata are the wider ones (10.20 µm against 9.05 µm). Both kept samples are
therefore biased toward smaller somata, by different amounts (13 of 39 AII cells cut, 73 of 116 `GAC` cells cut), so
the true difference in diameter could be larger or smaller than 0.99 µm. And a larger soma says nothing by itself
about the circuit: it supports the idea that the two labels hold different cells, which you then test with their
partners and synapses ([Find the partner classes of a cell class](find-the-partner-classes-of-a-cell-class.md)); it
does not show that they signal differently. The permutation test, Cliff's delta and the intervals are explained, with
references, on the compare page.

## Use it in Python

Start `python` in the folder and paste:

% check: run
```python
from soma_size import soma_table, summary

cells = soma_table("GAC Aii")
print(summary(cells))
print(cells["Reason"].value_counts())
kept = cells[cells["Keep"] & (cells["HeightOpen"] == False)]
print(len(kept), "AII somata with a whole soma and a closed height")
```

`soma_table(label, min_soma_um=2.0)` returns one row per cell, indexed by cell ID; `summary(table)` the medians.
Every cell ID opens in Viking ([Find a cell](find-a-cell.md)).

## Report

- The class, the rule (`--min-soma-um`, the cut-soma rule) and how many cells each reason dropped.
- Per class: the number of kept cells, the median and quartiles, and one dot per cell.
- That the diameter is the widest annotated cross-section, en face, and the date of the query
  ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Limits

- **Annotation, not segmentation.** A circle fitted by eye to a soma that is not round misses part of it or covers
  some neighbour. Outlines follow the membrane more closely; RC1's somata are mostly circles.
- **Size on the section's own image.** Viking stores the radius on the section's mosaic, before the registration
  maps it into the volume; the two differ by about 1 %.
- **Tissue processing.** Fixation, embedding and sectioning shrink and compress tissue, by amounts that differ from a
  live-cell or wholemount preparation. Compare sizes within RC1; compare with other studies with care.
- **Z is the section number times 70 nm.** Section thickness varies, so heights are good to a few tenths of a
  micrometre at best.
- **One volume, one place in one retina.** Soma size can change with eccentricity; RC1 is one field.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `soma_size.py: error: no cell is labelled '<label>'; labels are case- and space-sensitive` | The label is not spelled as in RC1 | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md); quote labels with spaces |
| A class has 0 kept cells and `Median` is `NaN` | Every soma is cut or none was traced | Expected for a class whose somata all lie at an end of the volume; it cannot be measured in RC1 |
| `KeyError: 'Label'` from `class_stats.py` | A table from another script was passed | Pass the two `_soma_kept.csv` files |
| `ModuleNotFoundError: No module named 'ipl_depth'` (or another helper) | A shared script is not in the folder | Download all eleven scripts into one folder (step 2) |
| `requests.exceptions.HTTPError: 5xx` | The OData server or the volume host is busy | Run again |

## References

- Anderson JR, Jones BW, Watt CB, et al. (2011) Exploring the retinal connectome. *Mol Vis* 17: 355-379.
  [PMC3036568](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/). The RC1 volume.
- Anderson JR, Jones BW, Yang JH, et al. (2009) A computational framework for ultrastructural mapping of neural
  circuitry. *PLoS Biol* 7(3): e1000074. [doi:10.1371/journal.pbio.1000074](https://doi.org/10.1371/journal.pbio.1000074).
  Viking and the annotation framework.
