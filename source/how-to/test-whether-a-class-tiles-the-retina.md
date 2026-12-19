---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/class_tiling.py
  - connectomes-docs:media/scripts/mosaic_regularity.py (somata, regularity, random_inside, MIN_SOMA_UM)
  - connectomes-docs:media/scripts/edge_effects.py (volume_edge, distance_inside, nm_per_px)
  - connectomes-docs:media/scripts/morphometrics.py (polygon_area)
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); every Location with OffEdge true; Structures and Locations of every cell labelled CBb3, CBb3n, CBb5 and CBb6; 2026-12-07)"
  - "Rehearsal 2026-12-12, RC1 OData after the volume-position update: class_tiling.py --a CBb3 --b CBb3n --figure; class_tiling.py --a CBb6; the CBb5 against CBb6 split test on this page"
  - "PubMed:26058 (Wässle and Riemann 1978), 10688875 (Rockhill, Euler and Masland 2000), 12722109 (Raven et al. 2003), 8730986 (Cook 1996), 32026463 (Keeley, Eglen and Reese 2020)"
---

(test-class-tiles)=
# Test whether a class tiles the retina

Test whether the somata of an RC1 cell class are spaced as a mosaic, by their nearest-neighbour and Voronoi
regularity against random placement in the same region, and whether two labels such as `CBb3` and `CBb3n` form two
mosaics or are two halves of one. The result is evidence for or against splitting a class. The script reads RC1's
public OData service; no account and no Viking.

Cells of one type keep away from each other and cover the retina about once; cells of different types are placed
independently of each other, as Rockhill, Euler and Masland (2000) found for six types in rabbit retina. So if two labels are two types, each label's somata
form a regular mosaic of their own, and pooling them gives a less regular pattern. If two labels are one type
divided arbitrarily, each label is a random half of one mosaic, and neither half is more regular than any other
random half. This page tests that.

For one class's density, density recovery profile and the check that every soma was found, see
[Measure a class's mosaic](measure-a-class-mosaic-regularity-and-density.md); for the overlap of dendritic
fields, [Measure dendritic field coverage and tiling](measure-dendritic-field-coverage-and-tiling.md). For the
partner evidence on the same split, see
[Check whether splitting a cell class is supported](check-whether-splitting-a-cell-class-is-supported.md).

(tiles-what)=
## What the script measures

| Measure | Means | Edge correction |
|---|---|---|
| **Soma position** | The centre of the widest circle or outline drawn on the cell, in volume X and Y (µm), as in [Measure a class's mosaic](measure-a-class-mosaic-regularity-and-density.md). Cells with no soma (radius under 2 µm) are left out. | None needed |
| **Region** | The volume's lateral edge: the convex hull of every location marked Off Edge | It is the correction |
| **Nearest-neighbour regularity index** | Mean distance from each soma to its nearest neighbour of the same label, divided by the standard deviation (Wässle and Riemann 1978) | Only somata further from the edge than from their nearest neighbour are reference somata |
| **Voronoi regularity index** | Each soma's Voronoi domain is the area nearer to it than to any other soma of the label. Mean domain area divided by its standard deviation, as used by Raven et al. (2003) | Only domains wholly inside the region count; one that reaches past the edge is shaped by somata nobody can see. Fewer than 5 whole domains give no index |
| **Random baseline** | Both indices for 1000 random patterns of the same number of somata in the same region, kept at least one median soma diameter apart | The same corrections |
| **Split test** (two labels) | The mean of the two labels' nearest-neighbour indices, against 1000 random splits of the same somata into groups of the same sizes | The same correction |

Neither index has a fixed threshold for "regular": the index of random points depends on their number and on the
region's shape (Cook 1996), which is why each is compared with random patterns drawn in the same region.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/class_tiling.py
:language: python
:start-after: "# [split]"
:end-before: "# [/split]"
```

(tiles-run)=
## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`class_tiling.py <../../media/scripts/class_tiling.py>`,
   {download}`mosaic_regularity.py <../../media/scripts/mosaic_regularity.py>`,
   {download}`edge_effects.py <../../media/scripts/edge_effects.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`morphometrics.py <../../media/scripts/morphometrics.py>`,
   {download}`cable_distance.py <../../media/scripts/cable_distance.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>` and
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>` into the folder.
3. Run it with the two labels, spelled exactly as in RC1:

   % check: run
   ```console
   python class_tiling.py --a CBb3 --b CBb3n --out . --figure
   ```

   It takes about two to three minutes, most of it drawing the random patterns. It prints each label's indices
   against random patterns, the index of both labels pooled and the split test, and writes
   `rc1_CBb3_vs_CBb3n_tiling.csv` (one row per soma) and `rc1_CBb3_vs_CBb3n_tiling.png`.

For one class alone, leave out `--b` (`python class_tiling.py --a "GAC Aii" --out .`). `--runs` changes the number of
random patterns and splits; `--min-soma-um` the smallest soma radius.

(tiles-read)=
## Read the result

```{figure} ../_static/figures/class-tiling/rc1_CBb3_vs_CBb3n_tiling.png
:alt: Three panels. Top left and top right, maps of the RC1 volume with its edge as a dashed polygon: dark blue dots for CBb3 somata and orange triangles for CBb3n somata, each in its Voronoi domain, both evenly spread; domains wholly inside the edge are shaded. Bottom, a grey histogram of the mean regularity index of random splits of the somata, with an orange line for the two labels beyond every random split.
:width: 85%

RC1 `CBb3` and `CBb3n` somata with their Voronoi domains (top; shaded domains lie wholly inside the volume), and
the two labels' mean regularity index against random splits of the same somata (bottom), from
`class_tiling.py --a CBb3 --b CBb3n --figure` (RC1 OData, 2026-12-12).
```

Text version: the maps are about 250 micrometres across. CBb3 has 20 somata, with 9 whole domains shaded light blue; CBb3n has 37, closer together, with 21 whole domains shaded light orange. The histogram is of the mean nearest-neighbour regularity index of 1000 random splits of the 57 somata into groups of 20 and 37, from about 1.9 to 5.2 with its peak near 2.7; the orange line is at 5.40.

What RC1 gave (2026-12-12):

| | `CBb3` | `CBb3n` |
|---|---|---|
| Somata (cells left out with no soma) | 20 (9) | 37 (10) |
| Nearest-neighbour index (reference somata) | 5.81 (14) | 4.98 (29) |
| Random patterns as regular or more | 0.6 % | 0.0 % |
| Voronoi index (whole domains) | 5.04 (9) | 4.36 (21) |
| Random patterns as regular or more | 1.5 % | 0.0 % |

| Split test | Value |
|---|---|
| Both labels pooled: nearest-neighbour index | 2.88 |
| Mean of the two labels' indices | 5.40 |
| Random splits of the same 57 somata: median, 95th percentile | 2.68, 3.51 |
| Random splits reaching 5.40 | none of 1000 (p = 0.001, the smallest possible) |

- **Each label is a mosaic.** Both labels' somata are far more regular than random somata of their size, by both
  indices.
- **Two mosaics, not one.** Pooled, the 57 somata are much less regular (2.88) than either label alone. Random halves of them score
  about 2.7; the two labels score 5.40. A random division of one type cannot produce two mosaics this regular, so
  the spacing supports `CBb3` and `CBb3n` being two types. It agrees with the partners
  ([Check whether splitting a cell class is supported](check-whether-splitting-a-cell-class-is-supported.md)), and
  is a different kind of evidence.
- **The cells left out.** Nine `CBb3` and ten `CBb3n` cells have no soma in the volume. Somata that exist but were
  not traced leave gaps, which lower a label's index; they work against the result here, not for it. Check where
  they are, as in [Measure a class's mosaic](measure-a-class-mosaic-regularity-and-density.md).

`rc1_<a>_vs_<b>_tiling.csv` has one row per soma: `Label`, `X_um`, `Y_um`, `Z`, `Radius_um`, `Edge_um` (distance
inside the edge), `NND_um` (to the nearest soma of the same label), `Reference`, `Domain_um2` and `DomainInside`.
Every ID opens in Viking ([Find a cell](find-a-cell.md)).

(tiles-small-volume)=
## The volume is small: run a pair you trust

RC1 is one field about 250 µm across. A bipolar class with somata 30 to 40 µm apart has a few dozen somata in it,
and the edge correction leaves only some of them as reference somata or whole domains. Before you read a
"not supported" result as one type, run a pair everyone accepts as two types. Start `python` in the folder and
paste:

% check: run
```python
from edge_effects import nm_per_px, volume_edge
from mosaic_regularity import somata
from class_tiling import split_test

edge = volume_edge() * nm_per_px() / 1000
a = somata("CBb5")[0][["X_um", "Y_um"]].to_numpy(float)
b = somata("CBb6")[0][["X_um", "Y_um"]].to_numpy(float)
observed, null = split_test(a, b, edge)
print(len(a), "and", len(b), "somata; mean index", round(observed, 2), "; random splits reaching it:", (null >= observed).mean())
```

On 2026-12-12 this gave 20 `CBb5` and 12 `CBb6` somata, a mean index of 3.37, and 12 % of random splits reaching
it: not significant, although `CBb5` and `CBb6` differ in their partners
([Compare two cell classes' partner distributions](compare-two-cell-classes-partner-distributions.md)). `CBb6` has
5 reference somata and 3 whole Voronoi domains, too few for its index to mean much. In RC1 the test can show that
two labels are two mosaics, as for `CBb3` and `CBb3n`; for sparse classes it often cannot show that they are not.

(tiles-evidence)=
## Use it as split evidence

1. **Check the labels were not given by position.** If an annotator chose a label to fill a gap in one label's
   mosaic, the spacing restates the labelling rule. Read the cells' notes and label history
   ([Which labels to trust](../explanation/which-labels-to-trust.md)).
2. **Check the class was found everywhere** (the empty-area share and the profile's plateau in
   [Measure a class's mosaic](measure-a-class-mosaic-regularity-and-density.md)). A label traced in one part of the
   volume only is not a mosaic sample.
3. **Report both indices** with the number of reference somata and whole domains, both random baselines, the split
   test, the trusted pair's result, and the date
   ([Make an analysis reproducible](make-an-analysis-reproducible.md)). Treat the indices as how far from random the
   somata are, not as a yes or no (Keeley, Eglen and Reese 2020).
4. **Combine it** with partners, stratification and molecular signature, as listed in
   [Check whether splitting a cell class is supported](check-whether-splitting-a-cell-class-is-supported.md). The
   decision to relabel belongs to the people who own the classification.

(tiles-limits)=
## Limits

- **Somata, not dendritic fields.** Two types can space their somata independently and still be told apart only
  by their fields, and the reverse. Field coverage is a separate test
  ([Measure dendritic field coverage and tiling](measure-dendritic-field-coverage-and-tiling.md)).
- **Somata at the top of the volume.** Bipolar somata lie in the inner nuclear layer, at the first sections of
  RC1, where the volume cuts some of them. The position of the widest circle is still close; see
  [Check how truncation at the top and bottom of the volume biases per-cell measures](check-how-truncation-at-the-top-and-bottom-of-the-volume-biases-per-cell-measures.md).
- **En face only.** Positions are `VolumeX` and `VolumeY`, following the current registration
  ([Corrected positions in exports](../explanation/corrected-positions-in-exports.md)).
- **One exclusion distance for the random patterns:** the label's median soma diameter.
- **Two labels, not every split.** The test says whether the annotators' division gives two mosaics; it cannot
  find a better division.
- **One volume.** A result in RC1 is a fact about this field of one retina.

(tiles-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `class_tiling.py: error: no cell is labelled '<label>'; labels are case- and space-sensitive` | The label is not spelled as in RC1 | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md); quote labels with spaces |
| `class_tiling.py: error: 2 somata of '<label>' with a radius of 2.0 um or more; need 3` | Too few cells of the label were traced to a soma | Check the cells in Viking; lower `--min-soma-um` only if their somata are drawn with small circles |
| `Voronoi index: only 3 domains lie wholly inside the volume; need 5` | The label is too sparse for the Voronoi index in this volume | Use the nearest-neighbour index, and say so |
| `RuntimeError: could not place <n> points <d> um apart in the region` | The random somata of that size do not fit in the region | Report the label's indices with the split test only, and say the size-constrained baseline could not be drawn |
| `ModuleNotFoundError: No module named 'mosaic_regularity'` (or another helper) | A shared script is not in the folder | Download all nine scripts into one folder (step 2) |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |

(tiles-references)=
## References

- Wässle H, Riemann HJ (1978) The mosaic of nerve cells in the mammalian retina. *Proc R Soc Lond B* 200: 441-461.
  [doi:10.1098/rspb.1978.0026](https://doi.org/10.1098/rspb.1978.0026). The nearest-neighbour regularity index.
- Rockhill RL, Euler T, Masland RH (2000) Spatial order within but not between types of retinal neurons. *Proc
  Natl Acad Sci USA* 97: 2303-2307. [doi:10.1073/pnas.030413497](https://doi.org/10.1073/pnas.030413497). Types
  are placed independently of each other.
- Raven MA, Eglen SJ, Ohab JJ, Reese BE (2003) Determinants of the exclusion zone in dopaminergic amacrine cell
  mosaics. *J Comp Neurol* 461: 123-136. [doi:10.1002/cne.10693](https://doi.org/10.1002/cne.10693). The Voronoi
  domain regularity index.
- Cook JE (1996) Spatial properties of retinal mosaics: an empirical evaluation of some existing measures. *Vis
  Neurosci* 13: 15-30. [doi:10.1017/s0952523800007094](https://doi.org/10.1017/s0952523800007094).
- Keeley PW, Eglen SJ, Reese BE (2020) From random to regular: variation in the patterning of retinal mosaics.
  *J Comp Neurol* 528: 2135-2160. [doi:10.1002/cne.24880](https://doi.org/10.1002/cne.24880).
