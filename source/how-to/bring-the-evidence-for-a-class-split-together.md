---
page-kind: how-to
sources:
  - connectomes-docs:source/how-to/check-whether-splitting-a-cell-class-is-supported.md (partners; class_split_test.py)
  - connectomes-docs:source/how-to/test-whether-a-class-tiles-the-retina.md (soma tiling; class_tiling.py)
  - connectomes-docs:source/how-to/test-whether-two-cell-classes-are-placed-independently.md (soma independence; class_independence.py)
  - connectomes-docs:source/how-to/test-whether-two-classes-dendritic-fields-overlap-more-than-chance.md (field overlap; field_overlap_test.py)
  - connectomes-docs:source/how-to/compare-two-labels-stratification-profiles.md (stratification; stratification_test.py)
  - connectomes-docs:source/how-to/export-cmp-channel-intensities-per-cell.md (CMP; cmp_intensity.py)
  - connectomes-docs:media/scripts/cmp_intensity.py
  - connectomes-docs:media/scripts/mosaic_regularity.py (regularity, somata; used for the stale-position check)
  - connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (every cell labelled CBb3, CBb3n, CBb5 and CBb6; 2026-12-07)"
  - "RC1 tiles:https://storage2.connectomes.pitt.edu/RC1_Crush/TEM/<section>/<channel>/VikingTEM/Tileset/ (CMP channels of CBb3, CBb3n, CBb5 and CBb6 somata; 2026-12-07)"
---

(class-split-evidence)=
# Bring the evidence for a class split together

Put every kind of evidence on one candidate split, such as RC1's `CBb3` against `CBb3n` ON cone bipolar cells, into
one table: partners, soma tiling, soma independence, field overlap, stratification and molecular signature (CMP),
each beside the same test on a pair you trust. The table informs a classification; it does not decide one.

Each test has its own page, which says how to run it and how to read it. This page says which tests to run, what
each would show if the two labels were two types, and how to write the results up so a reader can weigh them. The
reasoning behind keeping kinds of evidence apart is in
[Clustering cells into types, and why it can be circular](../explanation/clustering-cells-into-types-and-circularity.md).

(class-split-evidence-steps)=
## Steps

1. **Name the candidate split and a trusted pair.** The candidate is two labels that may be one type, spelled
   exactly as in RC1 (`CBb3`, `CBb3n`). The trusted pair is two labels everyone accepts as two types, of the same
   broad class and similar numbers of cells (`CBb5`, `CBb6` for ON cone bipolar cells). The trusted pair shows what
   two real types score with RC1's tracing and cell counts; without it, a weak result cannot be read.
2. **Check the class is complete enough** for population tests:
   [Check that a class is complete](check-that-a-class-is-complete-before-population-statistics.md).
3. **Run each test on both pairs**, from its page (the table below). Use the same options for both pairs.
4. **Fill in one table per candidate split**, like the example below: the value, its chance level and its p for
   both pairs, and what the row says.
5. **Ask how the labels were given.** A test of the evidence annotators used to choose the labels restates the
   labelling rule. Read the cells' notes and label history
   ([Which labels to trust](../explanation/which-labels-to-trust.md)) and mark such a row "circular" in the table.
6. **Write it up as a hypothesis** with the date, the options and the cells
   ([Make an analysis reproducible](make-an-analysis-reproducible.md)), and give it to the people who own the
   classification. Relabelling cells is their decision, not something to do from this table.

(class-split-evidence-tests)=
## The tests

| Evidence | Page | Two types would show | One type would show |
|---|---|---|---|
| Partners | [Check whether splitting a cell class is supported](check-whether-splitting-a-cell-class-is-supported.md) | Held-out cells nearer their own label's partner profile, beyond relabellings | Balanced accuracy near 0.5 |
| Soma tiling | [Test whether a class tiles the retina](test-whether-a-class-tiles-the-retina.md) | Each label a regular mosaic, more regular than random halves of the pooled somata | Each label no more regular than a random half |
| Soma independence | [Test whether two cell classes are placed independently](test-whether-two-cell-classes-are-placed-independently.md) | Cross nearest-neighbour distances as in random shifts | Cross distances longer than shifts give (halves keep apart) |
| Field overlap | [Test whether two classes' dendritic fields overlap more than chance](test-whether-two-classes-dendritic-fields-overlap-more-than-chance.md) | Overlap ratio about 1 | Overlap ratio well below 1 |
| Stratification | [Compare two labels' stratification profiles](compare-two-labels-stratification-profiles.md) | Depth profiles further apart than relabellings give | Distance at the relabelling median |
| Molecular (CMP) | [Export molecular (CMP) channel intensities per cell](export-cmp-channel-intensities-per-cell.md) | A channel whose percentiles differ between the labels | The same percentiles |

Each test can fail to show two types that are real: few cells, short tracing or a small volume widen the chance
level. That is what the trusted pair is for.

(class-split-evidence-example)=
## Example: `CBb3` against `CBb3n` in RC1

The numbers come from the test pages, run on 2026-12-07; the CMP row from the step after the table. Each test page
holds the commands, the cell counts and its figure.

| Evidence | `CBb3` against `CBb3n` | `CBb5` against `CBb6` (trusted) | Reads as |
|---|---|---|---|
| Partners: held-out balanced accuracy (chance 0.5) | 0.94, p = 0.0001 (25 and 46 cells); 0.80 from chemical synapses alone | 0.91 | Two types, if partners were not how the labels were chosen |
| Soma tiling: mean nearest-neighbour regularity index of the two labels | 5.35; random splits median 2.68, p = 0.001 (20 and 37 somata) | 3.59; 7 % of random splits reach it (20 and 12 somata) | Two mosaics. The trusted pair is too sparse for this test |
| Soma independence: cross nearest-neighbour distance, each direction | 13.7 µm (shifts 12.9, p = 0.61); 17.3 µm (17.1, p = 0.90) | 19.1 µm (shifts 21.1, p = 0.45); 17.2 µm (17.8, p = 0.84) | Independent, as two types are; halves of one mosaic keep apart |
| Field overlap ratio (chance 1) | 1.03, p = 0.43 (29 and 45 fields); random halves of `CBb3n` 0.08 | 1.01, p = 0.83 (24 and 15 fields) | Two types: the fields ignore each other |
| Stratification: whole-profile distance | 0.13; relabelling median 0.06, p = 0.02; centroids do not differ (p = 0.45) | 0.31; relabelling median 0.09, p = 0.0001 | A small difference in shape, much smaller than the trusted pair's |
| CMP: median soma percentile | Glycine 76 and 74 (15 and 22 cells, p = 0.21); GABA 48 and 47 (9 and 14, p = 0.72) | Glycine 75 and 79 (12 and 7, p = 0.21); GABA 51 and 42 (5 and 2) | No difference; nor between the trusted pair, so CMP cannot tell these types apart |

How to read it: four kinds of evidence (partners, soma tiling, soma independence, field overlap) agree with two
types, and the spatial three do not depend on partners or labels of other cells. Stratification differs a little,
and CMP not at all, which is what the trusted pair shows too. Before this becomes a classification, the people
who own it need the answer to step 5: if `CBb3n` was given to cells for their coupling to AII amacrine cells, the
partner row is circular, and the spatial rows carry the case.

(class-split-evidence-cmp)=
## Compare the CMP channels of the two labels

The CMP page gives each cell's percentiles; this compares two labels per channel, with cells as samples.

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas pillow
   ```

2. Download {download}`cmp_intensity.py <../../media/scripts/cmp_intensity.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Sample the somata of both labels (under a minute):

   % check: run
   ```console
   python cmp_intensity.py --label CBb3 --label CBb3n --out .
   ```

4. Start `python` in the folder and paste. For each channel it prints each label's median percentile and a
   permutation p for the difference of medians:

   % check: run
   ```python
   import numpy as np
   import pandas as pd

   a, b = "CBb3", "CBb3n"
   cells = pd.read_csv("rc1_cmp_cells.csv")
   rng = np.random.default_rng(1)
   for channel in ("AGB", "GABA", "Glycine", "Taurine"):
       rows = cells.dropna(subset=[channel])
       is_b = (rows["Label"] == b).to_numpy()
       values = rows[channel].to_numpy(float)
       if min(is_b.sum(), (~is_b).sum()) < 3:
           print(f"{channel}: {(~is_b).sum()} {a} and {is_b.sum()} {b} cells; too few to compare")
           continue
       observed = np.median(values[is_b]) - np.median(values[~is_b])
       null = [np.median(values[p]) - np.median(values[~p]) for p in (rng.permutation(is_b) for _ in range(5000))]
       p = (np.sum(np.abs(null) >= abs(observed)) + 1) / (len(null) + 1)
       print(f"{channel}: {a} {np.median(values[~is_b]):.0f} ({(~is_b).sum()} cells), "
             f"{b} {np.median(values[is_b]):.0f} ({is_b.sum()} cells), p = {p:.3f}")
   ```

On 2026-12-07, 38 of the 76 cells had a soma on a CMP section. Bipolar cells carry glutamate, and the inner nuclear
layer has GABA, glycine, AGB and taurine channels only
([Export molecular (CMP) channel intensities per cell](export-cmp-channel-intensities-per-cell.md), "What you cannot
get from the public data"), so CMP can tell bipolar cells from amacrine cells but has little to say between two ON
cone bipolar types.

(class-split-evidence-positions)=
## RC1's volume positions are stale: what it does to the table

RC1's `VolumeX` and `VolumeY` are currently stale against the 2026-12-03 registration, typically by under 1 µm but by
several µm on some sections ({ref}`RC1 volume positions <rc1-volume-positions-stale>`); the jitter checks below use
1.1 µm, so they bound the typical error, not the worst sections. Each row reads positions differently:

| Evidence | Reads | Effect of about 1 µm |
|---|---|---|
| Partners | Links between cells | None |
| CMP | Mosaic `X` and `Y`, which are current | None |
| Soma tiling and independence | Soma `VolumeX`, `VolumeY` | Mean nearest-neighbour distances are 28.9 µm (`CBb3`) and 23.2 µm (`CBb3n`), so 1.1 µm is 4 to 5 % of them. The regularity index divides by the spread of those distances (4.8 and 4.6 µm), so it moves more: moving every soma by a random distance up to 1.1 µm, 50 times, gave 5.0 to 6.4 for `CBb3` (5.80 measured) and 4.55 to 5.31 for `CBb3n` (4.90), all still far above the random splits' 95th percentile of 3.51 |
| Field overlap | Field outlines from `VolumeX`, `VolumeY` | Fields are 29 to 33 µm across; moving every outline corner up to 1.1 µm changed areas by a median 2.7 % and the overlap ratio from 1.03 to 1.02 to 1.03 |
| Stratification | Depth from the section (`Z`) between the two boundary surfaces, read at the location's `VolumeX`, `VolumeY` | Small: the borders' height changes little over 1 µm en face, and their fit is uncertain by about 0.04 of the IPL anyway ([Compare two labels' stratification profiles](compare-two-labels-stratification-profiles.md), limits) |

Both checks move each soma or corner on its own, which overstates the error: a section's locations move together.
Tens of µm of spacing and field size make about 1 µm matter little to the conclusions; it matters more to the
regularity index as a number, so quote it with the date. Refresh the positions or check your cells before you
publish ([Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md)).

(class-split-evidence-limits)=
## Limits

- **Two labels, not every split.** The table says whether the annotators' division is visible in the evidence. It
  cannot find a better division, or a third type.
- **Agreement is not independence.** Partners and soma spacing are different kinds of evidence, but both depend on
  the same annotators' labels. Read step 5 before counting rows.
- **"Not different" is weak evidence of one type**, most of all when the trusted pair is not different either (CMP,
  soma tiling of `CBb5` and `CBb6` above).
- **One volume.** A split supported in RC1 is a fact about RC1's cells and their labels.

(class-split-evidence-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| A label has no rows in `rc1_cmp_cells.csv` | The label is not spelled as in RC1, or none of its somata cross a CMP section | Copy the label from the label list in [Query annotations with OData](query-annotations-with-odata.md) |
| `<channel>: 0 CBb3 and 2 CBb3n cells; too few to compare` | Few of the labels' somata cross a section with that channel | Report the channel as not measurable |
| A test page's script stops with an error | See that page's troubleshooting table | |
| The trusted pair is not different on a test | The test cannot separate types with RC1's cell counts | Report the row as uninformative, not as evidence of one type |
