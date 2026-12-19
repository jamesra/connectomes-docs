---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/field_coverage.py
  - connectomes-docs:media/scripts/morphometrics.py
  - connectomes-docs:media/scripts/ipl_depth.py
  - connectomes-docs:media/scripts/compare_cell_class.py
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (every cell labelled CBb5: Locations, LocationLinks, StructureSpatialCaches; INL-IPL and IPL-GCL boundary markers; 2026-12-06)"
---

# Measure dendritic field coverage and tiling

Measure how the fields of one RC1 cell class cover the retina: how much neighbouring cells overlap, and the
**coverage factor**, the number of fields over an average point. The example is the axon terminals of the `CBb5`
ON cone bipolar cells. The scripts read RC1's public OData service; no account and no Viking.

Many retinal classes tile: their fields cover the retina once, with little overlap, so every point is sampled by
about one cell of the class ([Webvision](https://www.webvision.pitt.edu/)). A coverage factor near 1 with small
overlaps fits tiling; well above 1 means the fields overlap heavily; well below 1 means gaps, or cells of the
class that are missing from the data. In a traced volume the last is common, so most of this page is about telling
them apart.

## 1. Measure the fields

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`field_coverage.py <../../media/scripts/field_coverage.py>`,
   {download}`morphometrics.py <../../media/scripts/morphometrics.py>`,
   {download}`cable_distance.py <../../media/scripts/cable_distance.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.
3. Measure each cell's field. For a bipolar cell the field that tiles is the axon terminal, so keep only the part
   of each cell in the {term}`IPL` (a few minutes):

   % check: run
   ```console
   python morphometrics.py --label CBb5 --depth-range 0 1.2 --out .
   ```

   Each cell's field is the convex hull of its skeleton seen en face (RC1's sections are parallel to the retinal
   layers); [Measure morphometrics across a class](measure-morphometrics-across-a-class.md#morphometrics-dendritic-field)
   explains it. For an amacrine or ganglion cell class leave out `--depth-range`, or give the depth of the stratum
   you mean.

## 2. Measure coverage and overlap

% check: run
```console
python field_coverage.py --label CBb5 --min-cable 100 --out . --figure
```

It needs no network: it reads `rc1_CBb5_morphometrics.csv` and `rc1_CBb5_hulls.csv`, prints the coverage table and
the pairs that overlap most, and writes `rc1_CBb5_overlap.csv` and `rc1_CBb5_coverage.png`.

```{figure} ../_static/figures/field-coverage/rc1_CBb5_coverage.png
:alt: Two maps of the same area. Left, CBb5 axon terminal fields as coloured convex outlines with light fill, each root a black dot; fields abut like irregular tiles with a few gaps and overlaps; a dashed line marks the sampled region and a dotted line the inner region. Right, the same area shaded by how many fields cover each point, from white for none to darker blue for more, with a colour bar. Numbers in the text version below.
:width: 100%

RC1 `CBb5` axon terminal fields (left) and the number of fields covering each point (right), from
`field_coverage.py --label CBb5 --min-cable 100 --figure` on the tables `morphometrics.py --label CBb5
--depth-range 0 1.2` wrote (RC1 OData, 2026-12-06).
```

Text version: Two maps of the same area, about 10 to 245 micrometres in x and 15 to 215 in y. Left, titled CBb5: 24 fields, each cell's axon terminal field drawn as a coloured convex outline with light fill, and each cell's root as a black dot. The outlines abut like irregular tiles, most touching their neighbours along an edge, with a few clear gaps between them and a few overlapping pairs; one pair near x 60, y 110 overlaps by about half. A dashed line joins the outermost roots (the sampled region) and a dotted line inside it marks the inner region. Right, titled fields covering each point, the same area shaded by how many fields cover each point: white for none, light blue for one over most of the area, darker blue for two in small slivers where outlines overlap, and one larger patch of two near x 60, y 110; the same dashed and dotted lines are drawn on top, with a colour bar from 0 to 4.

## 3. Read the coverage table

| Column | Means |
|---|---|
| `Area_um2` | Area of the region the row describes. |
| `Cells with root inside` | Cells of the class whose root (normally the soma) lies in the region. |
| `Coverage factor` | Mean number of fields over the points of the region (a 1 µm grid). |
| `Uncovered %`, `Covered by 2+ %` | Share of the region's points under no field, and under two or more. |
| `Density x mean area` | The classic estimate: cells per µm² in the region times the mean field area. |

Two regions, because the volume has edges:

- **Sampled region** (dashed): the convex hull of the roots, where cells of the class were found. Near its edge,
  cells whose soma lies just outside are missing, so coverage there is low.
- **Inner region** (dotted): the sampled region shrunk by the median field radius. A point inside it is reached
  mostly by fields of cells inside the sampled region. Report this row.

The two estimates in a row agree only when the cells are spread evenly. With few cells in the inner region
`Density x mean area` jumps with each cell; the grid count does not, so prefer it.

On RC1's `CBb5` terminals the coverage factor is a little below 1, about a fifth of the inner region is under no
field, and most touching pairs share only a few per cent of the smaller field. The fields in the figure abut like
tiles, with gaps.

## 4. Check the gaps and the large overlaps

A gap is either a real gap between fields or a cell that is not in the data. Before you call it biology:

1. **Look for unlabelled or broadly labelled cells.** A bipolar cell labelled `CBb`, `CB` or `BC`, or not labelled at
   all, may be the missing `CBb5`. Go to the gap in Viking with **Ctrl+G** ([Share a location](share-a-location.md)):
   X and Y there are volume pixels, so multiply the figure's µm by 1000 and divide by the pixel size from
   [`Scale()`](https://websvc.codepharm.net/RC1/OData/Scale()) (2.176 nm in RC1); for Z pick a section in the IPL.
   Look at the bipolar terminals there.
2. **Look for partly traced cells.** A cell left out under `--min-cable`, or a cell traced only near its soma, leaves
   its field empty. `rc1_CBb5_morphometrics.csv` lists every cell with its cable.
3. **Look at the volume edge.** A gap along the dashed line is usually the edge effect above.

A large overlap is worth the same check. Sort the pairs:

% check: run
```python
import pandas as pd
pairs = pd.read_csv("rc1_CBb5_overlap.csv")
print(pairs.sort_values("Share of smaller %", ascending=False).head(5))
```

`Share of smaller %` is the shared area as a share of the smaller of the two fields. Two cells whose fields
share half the smaller field and whose roots are a few µm apart are worth opening in Viking: one of them may be
another type, a misidentified cell, or the same cell traced twice. Report the pairs you checked and what you found.

## 5. Report

- The class, the depth range, the inclusion rule (`--min-cable`), and how many cells it kept and left out.
- The inner-region coverage factor with its uncovered and 2+ shares, and the region's area.
- The median overlap of touching pairs, and which large overlaps you checked.
- What you did about the gaps: how many you checked in Viking and what was there.

Coverage depends on finding every cell of the class in a region, so it is a statement about the annotation as much
as about the retina. Say how complete you believe the class is in the region, and why.

## Limits

- **The field is a convex hull.** It includes the gaps between branches, so it overstates both the area a cell
  samples and its overlap with neighbours whose branches interleave with it. A coverage factor from hulls is an
  upper bound for that class's arbors, given the cells found.
- **Fields are as complete as the tracing.** An untraced branch shrinks the hull; the scatter of field against cable
  in [Measure morphometrics across a class](measure-morphometrics-across-a-class.md) shows how much that matters.
- **One depth range.** Cells that stratify in two layers have two fields; measure each with its own
  `--depth-range`.
- **Positions follow the current registration** of RC1 (volume space); a misregistered section shifts the
  locations on it ([Corrected positions in exports](../explanation/corrected-positions-in-exports.md)).
- **The root is the widest location.** For a few cells it is not the soma ([Check the roots](measure-morphometrics-across-a-class.md#morphometrics-check-the-roots));
  it moves that cell's point in the sampled region, not its field.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `FileNotFoundError: ... rc1_CBb5_morphometrics.csv` | `morphometrics.py` has not been run for that label in this folder | Run step 1 with the same `--label` and `--out` |
| `error: 2 cells with at least 100 um of cable; need 3 or more` | Too few well-traced cells for a coverage estimate | Lower `--min-cable` only if the cells are complete; otherwise the class cannot be measured yet |
| `Coverage factor` is `NaN` in the inner region | The inner region is empty: the class covers less than one field width | Use the sampled region, and say that the estimate is edge-dominated |
| Spurious huge field for one cell | One long process, or a location linked to the wrong cell | Find the cell in `rc1_<label>_hulls.csv`, check it in Viking |
