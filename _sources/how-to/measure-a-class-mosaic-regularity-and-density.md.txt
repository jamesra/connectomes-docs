---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/mosaic_regularity.py
  - connectomes-docs:media/scripts/edge_effects.py (volume_edge, distance_inside, nm_per_px)
  - connectomes-docs:media/scripts/compare_cell_class.py (class_cells)
  - connectomes-docs:media/scripts/morphometrics.py (polygon_area)
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (OffEdge, Radius)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); every Location with OffEdge true; Structures and Locations of every cell labelled GAC Aii and RodBC; 2026-12-06)"
  - "Rehearsal 2026-12-12, RC1 OData after the volume-position update: mosaic_regularity.py --label \"GAC Aii\" and --label RodBC with --figure"
  - "PubMed:26058 (Wässle and Riemann 1978), 2049333 (Rodieck 1991), 8730986 (Cook 1996), 29905123 (Keeley and Reese 2018), 32026463 (Keeley, Eglen and Reese 2020), 1955580 (Vaney, Gynther and Young 1991)"
---

# Measure a class's mosaic: soma density and regularity

Measure how the somata of one RC1 cell class are spread across the retina: their density, how regular their
spacing is (the nearest-neighbour regularity index), and the empty zone around each soma (the density recovery
profile), with the volume's edge taken into account. The script reads RC1's public OData service; no account and no
Viking.

Many retinal classes place their somata as a **mosaic**: each cell keeps its distance from others of its type, so
the class samples the image evenly ([Webvision](https://www.webvision.pitt.edu/)). Others are no more regular than
random points kept apart by their own size (Keeley and Reese 2018). The two measures here say which, but only for
a class whose somata were all found in the region you measure; most of this page is about checking that.

This page measures somata. For the overlap of the dendritic fields, see
[Measure dendritic field coverage and tiling](measure-dendritic-field-coverage-and-tiling.md).

## What the script measures

| Measure | Means | Edge correction |
|---|---|---|
| **Soma** | The widest circle or outline drawn on the cell. Lines and points do not count: a line's stored radius is half its length. Cells whose widest circle or outline has a radius under `--min-soma-um` (default 2 µm) were traced without their soma and are left out. | None needed |
| **Region** | The volume's lateral edge: the convex hull of every location marked Off Edge, from [Check for edge effects](check-for-edge-effects-by-distance-from-the-volume-edge.md) | It is the correction |
| **Density** | Somata per mm² of the region | Assumes the class was searched for over the whole region; see the empty-area check below |
| **Regularity index** | Mean nearest-neighbour distance divided by its standard deviation (Wässle and Riemann 1978) | A soma nearer the edge than its nearest neighbour may have a nearer neighbour beyond the edge, so it is not used as a reference (it still counts as a neighbour) |
| **Random baselines** | The index of 1000 random patterns with the same number of somata in the same region: one with no constraint, one with somata at least one median soma diameter apart | Same correction as the real somata |
| **Density recovery profile** | The density of other somata in 5 µm rings around each soma (Rodieck 1991) | Each ring's area counts only the part inside the region, so a ring that crosses the edge is not read as empty |
| **Effective radius, packing factor** | The radius of the empty zone around a soma, and that radius against the largest possible at this density, 1 for a perfect hexagonal array (Rodieck 1991) | From the corrected profile |

The index of random points depends on their number and on the shape of the region (Cook 1996), so a fixed
threshold ("above 3 is regular") is not a test. The script compares the class with random patterns drawn in the
same region instead. The constrained baseline asks a harder question: whether the somata are more regular than
cells of their size placed at random would be (Keeley and Reese 2018).

## Run it for one class

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`mosaic_regularity.py <../../media/scripts/mosaic_regularity.py>`,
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
   python mosaic_regularity.py --label "GAC Aii" --out . --figure
   ```

   It reads the Off Edge marks and the class's locations, draws the random patterns (about two minutes in all),
   prints the measures and writes `rc1_GAC_Aii_mosaic.csv` (one row per soma), `rc1_GAC_Aii_drp.csv` (one row per
   ring), `rc1_GAC_Aii_no_soma.csv` (the cells left out) and `rc1_GAC_Aii_mosaic.png`.

OData compares labels without regard to case, so a query for `CBa` also returns cells labelled `Cba`. The script
keeps only the label exactly as you typed it. Give each spelling you want as its own run.

## Check that the class was found everywhere

Every measure on this page assumes that the somata in the table are all the somata of the class in the region.
A missing soma leaves a gap, which lowers the regularity index steeply; the effective radius changes little until
about half the cells are missing (Cook 1996). Before you report a number, check three things:

1. **The empty area.** The script prints the share of the region further than the median nearest-neighbour distance
   from every soma. In a class found everywhere only the margins and a few gaps are that far, a few per cent of
   the region. A large share means part of the volume was not searched.
2. **The profile's plateau.** Far from a soma, the profile should level off at the mean density (the black line in
   the figure). If it levels off well above that line, the somata fill only part of the region, and the density,
   the effective radius and the packing factor are all too low.
3. **The cells left out.** `rc1_<label>_no_soma.csv` lists the cells of the class traced without a soma, at their
   widest location, furthest from any soma first. One far from every soma, inside the region, may mark a soma
   nobody traced: open it in Viking ([Find a cell](find-a-cell.md)) and look. A cell left out because its soma lies
   above or below the volume is a different problem: see
   [Check how truncation at the top and bottom of the volume biases per-cell measures](check-how-truncation-at-the-top-and-bottom-of-the-volume-biases-per-cell-measures.md).

## Read the result

```{figure} ../_static/figures/mosaic-regularity/rc1_GAC_Aii_mosaic.png
:alt: Three panels, one above the other. Top, a map of the RC1 volume with a dashed edge and orange dots for AII amacrine somata spread evenly; filled dots are reference somata, hollow dots are near the edge. Middle, density recovery profile bars with an empty zone near zero and a dashed line at the effective radius. Bottom, histograms of random patterns' regularity index, with the AII value far to the right. Numbers in the text version below.
:width: 90%

RC1 AII amacrine somata: map (top), density recovery profile (middle), and their regularity index against random
patterns in the same region (bottom), from `mosaic_regularity.py --label "GAC Aii" --figure` (RC1 OData,
2026-12-12).
```

Text version: Three panels, one above the other. Top, a map of the RC1 volume, about 260 micrometres across, its edge drawn as a dashed polygon, with 39 orange dots for AII amacrine somata spread evenly across it, about 25 micrometres apart; filled dots in the middle are reference somata, hollow dots near the edge are not. Middle, the density recovery profile as bars in 5 micrometre rings from 0 to 60 micrometres: no somata closer than 15 micrometres, about 400 per square millimetre at 15 to 20, then bars around 600 to 800 with one at 1400, near a black line for the mean density of 818; a dashed orange line marks the effective radius at 21.3 micrometres. Bottom, histograms of the regularity index of random patterns: unconstrained ones peak near 1.9, ones with somata at least 9.4 micrometres apart peak near 2.6 and nearly all end before 5; an orange line for the AII somata stands alone at 6.21.

What the RC1 AII amacrine cells showed (2026-12-12):

- **Found everywhere.** 39 somata cover the region; 8 % of it is further than the median nearest-neighbour distance
  (24 µm) from every soma. The profile levels off at the mean density. 35 cells labelled `GAC Aii` have no soma;
  30 of them have under 100 locations, and 24 lie within 20 µm of an AII soma. The five larger ones are worth
  opening in Viking before you publish.
- **Density** 818 somata per mm², within the range Vaney et al. (1991) give for rabbit AII cells (400 to 500 at the
  superior margin, 2,500 to 3,000 on the visual streak).
- **Regular.** The index is 6.21 over 28 reference somata. Random patterns in the same region give a median of
  1.92 (none of 1000 reaches 6.21); random patterns with somata at least one soma diameter (9.4 µm) apart give a
  median of 2.81, and none reaches it either.
- **An empty zone of about 21 µm.** No soma has another within 15 µm. The effective radius is 21.3 µm and the
  packing factor 0.32 (maximal radius 37.6 µm).
- **Not what the mouse shows.** Mouse AII somata are no more regular than random somata of their size (Keeley and
  Reese 2018). One field from one rabbit retina cannot say whether species, place in the retina or how the cells
  were found explains the difference; say that when you report it.

Rod bipolar cells (`--label RodBC`) show what an incompletely searched class looks like. The 69 somata fill only
the middle of the volume: 44 % of the region is further than the median nearest-neighbour distance (14 µm) from
every soma, and the profile levels off near 1,700 to 2,100 per mm², well above the 1,448 the whole region gives.
Their index (3.23; 1 % of the size-constrained random patterns reach it) and packing factor (0.09) describe the
rod bipolar cells someone traced, not the rod bipolar mosaic. To measure them you would first have to find every soma in a part of the volume, then measure in that part.

```{figure} ../_static/figures/mosaic-regularity/rc1_RodBC_mosaic.png
:alt: The same three panels for RC1 rod bipolar cells. Top, 69 orange dots crowded in the middle and lower part of the volume, with wide empty margins at the left, top and right inside the dashed edge. Middle, the density recovery profile: no somata within 5 micrometres, about 870 per square millimetre at 5 to 10 and 1,270 at 10 to 15, then bars between about 1,700 and 2,600, all above the black mean-density line at 1,448. Bottom, the random-pattern histograms with the rod bipolar line at 3.23, just beyond most constrained random patterns.
:width: 90%

RC1 rod bipolar somata, from `mosaic_regularity.py --label RodBC --figure`: the profile's plateau above the mean
line shows the class was not searched across the whole volume (RC1 OData, 2026-12-12).
```

## Use it in Python

Start `python` in the folder and paste:

% check: run
```python
from mosaic_regularity import measure, report

result = measure("GAC Aii", runs=100)
print(report(result))
somata = result["table"]
print(somata[somata["Reference"]]["NND_um"].describe())
```

`measure(label, min_soma_um=2.0, runs=1000, seed=1, bin_um=5.0, max_um=60.0)` returns a dictionary: `table` (one row
per soma, indexed by cell ID: position, `Edge_um`, `NND_um`, `Reference`), `left_out`, `drp`, `packing`,
`holes` (the empty-area share), `index` and `baselines`. Every cell ID opens in Viking ([Find a cell](find-a-cell.md)).

## Report

- The class, `--min-soma-um`, and how many cells were kept and left out, with what you found among the left-out ones.
- The empty-area share and whether the profile levelled off at the mean density.
- The density, the regularity index with the number of reference somata, both random baselines (median and the
  share at least as regular), the effective radius and the packing factor.
- The date of the query ([Make an analysis reproducible](make-an-analysis-reproducible.md)); counts grow as
  annotators trace.

Treat the index and the packing factor as descriptions of how far from random the somata are, not as a yes or no
for "regular" (Keeley, Eglen and Reese 2020).

## Limits

- **One region, one sample.** RC1 is a single field about 250 µm across, so the mosaic of a sparse class holds a few
  dozen cells. With 28 reference somata the index moves by a few tenths with one cell; the random baselines show how
  much.
- **The soma is the widest circle.** For a cell traced with a large process but no soma, or a soma cut by the top or
  bottom of the volume, the circle can be in the wrong place or too small. The position matters here, not the size.
- **Somata seen en face.** Positions are `VolumeX` and `VolumeY`; RC1's sections run parallel to the retinal layers,
  so depth is ignored. Positions follow the current registration ([Corrected positions in
  exports](../explanation/corrected-positions-in-exports.md)).
- **The constrained baseline uses one diameter**, the median of the class's widest circles, for every random soma.
  Keeley and Reese (2018) drew each simulated soma's size from the measured distribution; with a narrow size range
  the two agree closely.
- **The region is the hull of the Off Edge marks.** Where few ends were marked, it lies inside the real tissue edge
  ([Check for edge effects](check-for-edge-effects-by-distance-from-the-volume-edge.md)). A soma drawn
  just outside it gets a negative `Edge_um` and is never a reference.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `mosaic_regularity.py: error: no cell is labelled '<label>'; labels are case- and space-sensitive` | The label is not spelled as in RC1 | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md); quote labels with spaces |
| `mosaic_regularity.py: error: 2 somata of '<label>' with a radius of 2.0 um or more; need 3` | Too few cells of the class were traced to a soma | Check the left-out cells in Viking; lower `--min-soma-um` only if their somata are drawn with small circles |
| `RuntimeError: could not place <n> points <d> um apart in the region` | The constrained baseline cannot fit that many somata of that size in the region | Compare with the unconstrained baseline only, and say so |
| `ModuleNotFoundError: No module named 'partner_classes'` (or another helper) | A shared script is not in the folder | Download all eight scripts into one folder (step 2) |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |

## References

- Wässle H, Riemann HJ (1978) The mosaic of nerve cells in the mammalian retina. *Proc R Soc Lond B* 200: 441-461.
  [doi:10.1098/rspb.1978.0026](https://doi.org/10.1098/rspb.1978.0026). The regularity index.
- Rodieck RW (1991) The density recovery profile: a method for the analysis of points in the plane applicable to
  retinal studies. *Vis Neurosci* 6: 95-111.
  [doi:10.1017/s095252380001049x](https://doi.org/10.1017/s095252380001049x). The profile, effective radius and
  packing factor.
- Cook JE (1996) Spatial properties of retinal mosaics: an empirical evaluation of some existing measures. *Vis
  Neurosci* 13: 15-30. [doi:10.1017/s0952523800007094](https://doi.org/10.1017/s0952523800007094). Random
  baselines for bounded samples, and the effect of missing cells.
- Keeley PW, Reese BE (2018) The somal patterning of the AII amacrine cell mosaic in the mouse retina is
  indistinguishable from random simulations matched for density and constrained by soma size. *Vis Neurosci* 35:
  E003. [doi:10.1017/S0952523817000347](https://doi.org/10.1017/S0952523817000347).
- Keeley PW, Eglen SJ, Reese BE (2020) From random to regular: variation in the patterning of retinal mosaics.
  *J Comp Neurol* 528: 2135-2160. [doi:10.1002/cne.24880](https://doi.org/10.1002/cne.24880).
- Vaney DI, Gynther IC, Young HM (1991) Rod-signal interneurons in the rabbit retina: 2. AII amacrine cells. *J Comp
  Neurol* 310: 154-169. [doi:10.1002/cne.903100203](https://doi.org/10.1002/cne.903100203).
