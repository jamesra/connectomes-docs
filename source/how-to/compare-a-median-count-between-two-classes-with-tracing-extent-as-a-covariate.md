---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/quantile_regression_compare.py (design, fit, bootstrap, compare; BOOTSTRAP, SEED, MIN_CELLS)"
  - "connectomes-docs:media/scripts/band_median_perm.py (class_cells, SIDES: the cells, counts and extents)"
  - "connectomes-docs:media/scripts/convergence.py (pathway: Convergence, Divergence, Outputs, Linked %, Sections, OffEdge; MIN_SECTIONS)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (tracing_extent: Locations)"
  - "Koenker R, Bassett G (1978). Regression quantiles. Econometrica 46(1): 33-50."
  - "Machado JAF, Santos Silva JMC (2005). Quantiles for counts. J Am Stat Assoc 100(472): 1226-1237."
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes, StructureSpatialCaches and Locations of the RodBC, GAC Aii and yAC Ai cells; 2026-12-07)"
---

# Compare a median count between two classes with tracing extent as a covariate

Test whether two cell classes differ in a median count, such as rod bipolar cells onto one cell, at equal
{term}`tracing extent`, by fitting one median regression of the count on class and extent over all the cells,
instead of cutting them into bands. The example is AII amacrine cells (`GAC Aii`) against AI amacrine cells
(`yAC Ai`) in RC1, the same comparison as the band page, so the two methods can be read side by side. The script
reads RC1's public OData service; no account and no Viking.

[Compare two classes' band medians with a permutation test within extent bands](compare-two-classes-band-medians-with-a-permutation-test-within-extent-bands.md)
matches the classes by cutting the cells into bands of extent. This page is the alternative: extent as a
covariate in a quantile regression. Read the band page first; this page does not repeat why to match on extent.

## What the script computes

`quantile_regression_compare.py` takes the same cells and counts as the band page: every whole cell of the two
classes (spanning 100 sections or more, nothing off the edge), with the partner-class cells linked onto it
(`--side post`, extent = locations drawn on the cell) or that it reaches (`--side pre`, extent = output synapses
drawn). It then fits three median regressions (quantile regression at the 0.5 quantile, Koenker and
Bassett 1978):

| Model | Formula | Its class coefficient is |
|---|---|---|
| `unadjusted` | count ~ class | the difference of the two medians, extent ignored |
| `adjusted` | count ~ class + log10(extent) | the difference at equal extent, with one extent slope for both classes |
| `interaction` | count ~ class × log10(extent) | the difference at the pooled cells' median extent, with a slope per class |

The extent slope is "partners per tenfold extent". The `interaction` model's `Class:extent` term is how much
steeper class A's slope is than class B's; when its interval excludes 0, the one-slope `adjusted` model does not
fit.

Quantile regression's usual standard errors assume a continuous outcome, and counts tie. So the intervals come from
a bootstrap of cells: 2,000 resamples, each class resampled within itself, fixed seed. The p-value is twice the
smaller share of resampled differences on either side of 0. The fit is solved exactly; with tied counts the best
fit is not always unique, and the solver returns one of the equally good ones.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/quantile_regression_compare.py
:language: python
:start-after: "# [fit]"
:end-before: "# [/fit]"
```

## 1. Run the comparison

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas scipy matplotlib
   ```

2. Download {download}`quantile_regression_compare.py <../../media/scripts/quantile_regression_compare.py>`,
   {download}`band_median_perm.py <../../media/scripts/band_median_perm.py>`,
   {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it (about a minute, most of it reading RC1):

   % check: run
   ```console
   python quantile_regression_compare.py --a "GAC Aii" --b "yAC Ai" --partner RodBC --out . --figure
   ```

It prints each class's extent range and the three models, and writes:

| File | Holds |
|---|---|
| `rc1_quantile_regression_GACAii_yACAi_RodBC_post.csv` | One row per model: `Difference` (A − B) with its 95 % interval and `p`; `Slope per 10x extent` (class B's in the `interaction` row) and `Class:extent`, each with its interval. |
| `rc1_quantile_regression_GACAii_yACAi_RodBC_post_cells.csv` | One row per whole cell: class, count, extent and `Linked %`. |
| `rc1_quantile_regression_GACAii_yACAi_RodBC_post.png` | With `--figure`: the figure below. |

`--a`, `--b` and `--partner` take any labels; `--side pre` counts divergence instead; `--quantile 0.75` fits the
upper quartile instead of the median.

## 2. Read the fit

```{figure} ../_static/figures/quantile-regression/rc1_quantile_regression_GACAii_yACAi_RodBC_post.png
:alt: Two scatter plots, one above the other, sharing a log horizontal axis of locations drawn on the cell; vertical axis, rod bipolar cells onto one cell. AII cells are blue circles, AI cells orange squares. Top, one extent slope for both classes: the two fitted lines coincide. Bottom, a slope per class: the AII line (solid) is steeper than the AI line (dashed) and crosses it. Numbers in the text version below.
:width: 90%

Rod bipolar cells onto one AII cell and onto one AI cell, against the locations drawn on the cell, with the fitted
median lines of the one-slope model (top) and of the slope-per-class model (bottom): AII solid, AI dashed, each
dotted beyond its class's cells. From `quantile_regression_compare.py --a "GAC Aii" --b "yAC Ai" --partner RodBC --figure` (RC1 OData,
2026-12-07).
```

Text version: Two scatter plots, one above the other, sharing a log x axis of locations drawn on the cell (200 to 5000); y is rod bipolar cells onto one cell (0 to 17). Blue circles are AII cells, orange squares AI cells; the AI squares lie between 207 and 2138 locations, the AII circles from 222 to 4837. Top, one extent slope for both classes: the blue solid and orange dashed fitted median lines lie on top of each other, rising from about -1.5 at 200 locations to about 8 at 5000. Bottom, a slope per class: the orange dashed AI line rises gently from 0 at 207 locations to about 4.5 at 2138, then continues dotted to about 6 at 5000; the blue solid AII line is steeper, from about -4 at 222 locations to about 11 at 4837, crossing the AI line near 900 locations. Both panels have a grey line at 0.

On 2026-12-07 (35 whole AII cells, 222 to 4837 locations, median 1390; 16 whole AI cells, 207 to 2138, median 563):

| Model | Difference AII − AI (95 % interval) | p | Extent slope per tenfold (95 % interval) |
|---|---|---|---|
| `unadjusted` | 2 (0 to 4) | 0.11 | |
| `adjusted` | 0 (−2.1 to 1.0) | 0.84 | 6.9 (5.3 to 11.6) |
| `interaction`, at 1011 locations | 0.34 (−1.2 to 2.2) | 0.61 | AI 4.3 (0 to 6.2); AII steeper by 6.9 (2.0 to 13.7) |

1. **Unadjusted, AII cells have about 2 more rod bipolar partners at the median.** The plain medians are 4 and 1.5
   (a difference of 2.5); with 16 AI cells the median is anywhere between the 8th and 9th value, 1 and 2, and the
   regression takes 2. The band page's unmatched test gives 2.5, p = 0.10.
2. **At equal extent the difference is gone.** With one slope for both classes the difference is 0, interval −2.1
   to 1.0. The band page gives 1.0 (p = 0.50) or 0.22 (p = 0.71) by weighting. Both methods agree: no difference at
   equal traced amount.
3. **But the one-slope model does not fit.** The `Class:extent` interval, 2.0 to 13.7, excludes 0: the AII line
   rises faster with extent than the AI line (11.2 partners per tenfold against 4.3). The two lines cross near 900 locations, so the difference depends on
   where you compare. At the pooled median extent, 1011 locations, it is 0.34, interval −1.2 to 2.2.
4. **The steeper AII slope comes from cells AI cells don't reach.** 16 AII cells but 1 AI cell lie above 1391
   locations; the AI line beyond 2138 locations is extrapolated (dotted). See the check below.
5. **A straight line is only an approximation.** The AII line falls below 0 under about 500 locations, where no
   count can be. The fitted line is a summary of the trend, not the median at every extent; read the difference
   near the middle of the data, not at the ends.

## Check the overlap

Fit again with only the cells inside the extent range both classes cover. Start `python` in the folder and paste
(about 20 seconds):

% check: run
```python
import pandas as pd
from quantile_regression_compare import compare

cells = pd.read_csv("rc1_quantile_regression_GACAii_yACAi_RodBC_post_cells.csv")
low = cells.groupby("Class")["Locations"].min().max()
high = cells.groupby("Class")["Locations"].max().min()
shared = cells[cells["Locations"].between(low, high)]
print(low, high, shared["Class"].value_counts().to_dict())
print(compare(shared, "Convergence", "Locations", "GAC Aii").to_string(index=False))
```

On 2026-12-07 it kept 26 AII and 13 AI cells between 222 and 2138 locations. The `adjusted` difference was 0.13
(−1.4 to 0.7) and the `Class:extent` interval, −2.0 to 10.3, now includes 0. Inside the shared range one slope
fits, and the answer is the same: no difference at equal extent.

## Bands or regression: which to use

| | Extent bands (band page) | Quantile regression (this page) |
|---|---|---|
| Uses | Every cell, but each band compares only its own cells | Every cell at once |
| Assumes | Nothing about how the count rises with extent; only that cells in one band are alike | A straight line in log extent, the same slope for both classes in the `adjusted` model |
| Band edges | Choices that move the answer (two, three or four bands gave 0.22 to 1.7 on the band page) | None |
| Sparse ends | A band with one cell of a class is flagged or skipped | The line carries the trend into the sparse end; the dotted part is extrapolation |
| Gives | A weighted difference and a permutation p-value | A difference with an interval, the extent slope, and a test of equal slopes |
| More covariates | One variable per banding | Add a column (for example `Linked %`) to the design |
| Small samples | Works with a few cells per band | Under about 10 cells per class the bootstrap is rough; the script stops under 8 |

Use the regression when the classes overlap in extent over most of their range, when you want a difference with an
interval, or when you need a second covariate. Use bands when the count's rise with extent is not close to a line
(a floor at 0, a plateau), when the classes barely overlap, or when you want no model at all. With a clear
`Class:extent` effect, report the difference at a stated extent inside both classes' range, or report the two
slopes, rather than one number. When the two methods disagree, report both and the reason.

## Read it with care

- **Counts are discrete.** The median of a count jumps in whole steps and ties are common. The bootstrap interval
  is the honest one; don't use the solver's own standard errors. For a smoother estimate, Machado and Santos Silva
  (2005) jitter the counts; this script does not.
- **The p-value is about the cells, not the synapses.** Each cell counts once, as on
  [Compare two cell classes statistically](compare-two-cell-classes-statistically.md).
- **Extent is an annotation measure, not a biological one.** Matching on it answers how the classes compare among
  the parts traced so far; AI cells are wide-field and receive from more rod bipolar cells in the tissue than any
  RC1 AI cell has linked ([Which labels to trust](../explanation/which-labels-to-trust.md)).
- **Only linked synapses count.** Every count is a lower bound; a class whose inputs are less linked looks smaller.
  The cells file has `Linked %` to check that the classes are linked alike
  ([Measure linking completeness per class before a partner analysis](measure-linking-completeness-per-class-before-a-partner-analysis.md)).
- **The whole-cell cut is 100 sections**; check the result does not depend on it with
  [Report a result under every combination of inclusion rules](report-a-result-under-every-combination-of-inclusion-rules.md).
- **Counts don't use volume positions**, so RC1's stale positions
  ({ref}`RC1 volume positions <rc1-volume-positions-stale>`) don't affect this page.

Record the date, the model, the quantile, the seed and the number of resamples
([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `quantile_regression_compare.py: error: no linked synapse from a cell labelled 'RodBc' onto one labelled 'GAC Aii'; labels must match exactly, including case and spaces` | A label is misspelled, or the pathway has no linked synapse | Labels are case- and space-sensitive; quote labels with spaces |
| `quantile_regression_compare.py: error: whole cells per class: {'GAC Aii': 35, 'yAC Ai': 5}; each class needs 8 or more` | Too few whole cells of one class | Use the band page, or trace more cells of that class |
| `quantile_regression_compare.py: error: --quantile must be between 0 and 1, e.g. 0.5 for the median` | `--quantile` given as a percentage | Give a fraction: `--quantile 0.75` |
| `ModuleNotFoundError: No module named 'scipy'` | scipy is not installed | Install it (step 1) |
| `ModuleNotFoundError: No module named 'band_median_perm'` (or another script) | A shared script is not in the folder | Download all seven scripts (step 2) |
| The numbers differ from this page | Annotators have traced and linked more since 2026-12-07 | Nothing: the script reads the current data |

## References

- Koenker R, Bassett G (1978) Regression quantiles. *Econometrica* 46(1): 33-50.
- Machado JAF, Santos Silva JMC (2005) Quantiles for counts. *Journal of the American Statistical Association*
  100(472): 1226-1237.
