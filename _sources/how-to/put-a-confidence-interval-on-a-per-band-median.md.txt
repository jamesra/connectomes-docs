---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/band_median_ci.py (bootstrap_median, order_interval, band_table, difference, coverage; BOOT, MIN_ORDER_CELLS, FEW_DISTINCT, SIZES, STUDIES)"
  - "connectomes-docs:media/scripts/convergence_by_extent.py (per_cell: Whole, Band by equal-count bands, Locations, Outputs)"
  - "connectomes-docs:media/scripts/convergence.py (pathway: Convergence, Divergence)"
  - "connectomes-docs:media/scripts/matrix_square_ci.py (bootstrap over cells, for comparison)"
  - "scipy 1.18: scipy.stats.binom (ppf, cdf)"
  - "Efron B, Tibshirani RJ (1993). An Introduction to the Bootstrap. Chapman & Hall."
  - "Conover WJ (1999). Practical Nonparametric Statistics, 3rd ed. Wiley (confidence interval for a quantile from order statistics)."
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes, StructureSpatialCaches and Locations of the RodBC and GAC Aii cells; 2026-12-07)"
---

# Put a confidence interval on a per-band median

Give each band's median count, such as the median number of rod bipolar cells onto one AII amacrine cell among the
AII cells traced furthest, a 95 % confidence interval by resampling the band's cells, and know when a band is too
small for one. The script reads RC1's public OData service; no account and no Viking.

[Count rod bipolar to AII convergence and divergence, per AII cell, matched on extent](count-rod-bipolar-to-aii-convergence-and-divergence-per-aii-cell-matched-on-extent.md)
puts cells in bands of {term}`tracing extent` and reports each band's median, for example 8.5 rod bipolar partners
per AII cell in the top band. That band holds 12 cells. Read that page first. This page says how precisely 12 cells
pin the median down, and whether the bands really differ.

## Resample cells, not synapses

The sample is the cell ([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)).
A band of 12 AII cells with about 100 rod bipolar partners between them is 12 samples, not 100: two AII cells in one band
can differ by a factor of three because of how far each was linked. So every draw takes whole cells, each with its
count, and never single synapses or single partners. A synapse-level interval (a binomial or Poisson interval on the
pooled count) treats every partner as independent and is far too narrow; the same holds for a connectivity-matrix
square ([Put a confidence interval on one connectivity-matrix square](put-a-confidence-interval-on-one-connectivity-matrix-square.md)).

## What the script computes

`band_median_ci.py` takes the per-cell counts and bands of `convergence_by_extent.py` (whole cells only, equal-count
bands) and gives each band's median two intervals:

- **Percentile bootstrap:** draw as many cells as the band holds, with replacement, from that band only; take the
  median; repeat 10,000 times. The interval is the 2.5th to 97.5th percentile of those medians (Efron and
  Tibshirani 1993).
- **Order-statistic interval:** sort the band's counts and take the k-th smallest to the k-th largest, with k chosen
  from the binomial distribution so that the interval holds the true median at least 95 % of the time, whatever
  the counts' distribution (Conover 1999). It needs no resampling. With fewer than 6 cells no such k exists: even
  the smallest to the largest count holds the median only 1 − 2 × 0.5<sup>n</sup> of the time, under 95 % for
  n = 5.

It also gives the difference between the top and bottom band medians, with a bootstrap interval (each band
resampled on its own), and with `--coverage` it simulates how often each interval holds the true median for bands of
5 to 30 cells, using the side's whole cells as the population.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/band_median_ci.py
:language: python
:start-after: "# [bootstrap]"
:end-before: "# [/bootstrap]"
```

## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas scipy matplotlib
   ```

2. Download {download}`band_median_ci.py <../../media/scripts/band_median_ci.py>`,
   {download}`convergence_by_extent.py <../../media/scripts/convergence_by_extent.py>`,
   {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it (under a minute, most of it reading RC1):

   % check: run
   ```console
   python band_median_ci.py --pre RodBC --post "GAC Aii" --out . --coverage --figure
   ```

It writes:

| File | Holds |
|---|---|
| `rc1_band_median_ci_RodBC_GACAii.csv` | One row per side and band: cells, extent range, median, bootstrap interval (`Boot low`, `Boot high`), how many distinct medians the draws gave, order-statistic interval and its exact coverage, and a `Flag`. |
| `rc1_band_median_ci_RodBC_GACAii_difference.csv` | Top band median minus bottom band median per side, with its bootstrap interval and the share of draws at 0 or below. |
| `rc1_band_median_ci_RodBC_GACAii_coverage.csv` | With `--coverage`: for each band size, the share of simulated intervals that hold the true median. |
| `rc1_band_median_ci_RodBC_GACAii_post.png` | With `--figure`: the figure below. `--side pre` draws and simulates divergence instead. |

`--bands` sets the number of bands, as on the convergence-by-extent page; `--pre` and `--post` take any other
pathway.

## Read the intervals

```{figure} ../_static/figures/band-median-ci/rc1_band_median_ci_RodBC_GACAii_post.png
:alt: Two panels. Top, rod bipolar cells onto one AII cell in three bands of locations drawn: hollow grey circles for the cells, an orange dot with error bar for the median and its bootstrap interval, a blue square with error bar for the order-statistic interval. Bottom, the share of intervals that hold the true median against cells in the band, with a dotted line at 0.95; the orange bootstrap line stays at or just above it and the dashed blue line above that.
:width: 90%

Median rod bipolar convergence onto AII cells in each band of tracing extent, with its bootstrap and
order-statistic 95 % intervals (top), and how often each interval holds the true median in simulated bands of 5 to
30 cells drawn from RC1's whole AII cells (bottom). From `band_median_ci.py --pre RodBC --post "GAC Aii" --coverage
--figure` (RC1 OData, 2026-12-07).
```

Text version: top, the bands are 222 to 983 locations (12 cells), 985 to 1910 (11 cells) and 1960 to 4837 (12 cells). Band 1: median 1, both intervals 0 to 2. Band 2: median 4, bootstrap 2 to 5, order-statistic 1 to 9. Band 3: median 8.5, bootstrap 6 to 10, order-statistic 5 to 10, its cells spread from 5 to 17. Bottom, cells in the band run from 5 to 30; the bootstrap line stays between 0.95 and 0.98 and the order-statistic line starts at 6 cells and stays between 0.98 and 1.

On 2026-12-07 (three bands; 35 whole AII cells and 92 whole rod bipolar cells):

| Count | Band | Cells | Extent | Median | Bootstrap 95 % | Order-statistic 95 % |
|---|---|---|---|---|---|---|
| Convergence | 1 | 12 | 222 to 983 locations | 1 | 0 to 2 | 0 to 2 |
| Convergence | 2 | 11 | 985 to 1910 locations | 4 | 2 to 5 | 1 to 9 |
| Convergence | 3 | 12 | 1960 to 4837 locations | 8.5 | 6 to 10 | 5 to 10 |
| Divergence | 1 | 31 | 1 to 5 ribbons | 1 | 0 to 1 | 0 to 1 |
| Divergence | 2 | 30 | 5 to 24 ribbons | 2 | 1 to 2 | 1 to 2 |
| Divergence | 3 | 31 | 25 to 43 ribbons | 3 | 3 to 4 | 3 to 4 |

1. **Report the top band as "8.5 (95 % CI 6 to 10)", with its extent range and cell count.** It is still a lower
   bound on the cells' true convergence (only linked synapses count), and the interval says how well 12 cells pin
   down that lower bound, not how far it is from the truth.
2. **The bands differ.** The top band's median is 7.5 above the bottom band's (bootstrap 5 to 9); no draw gave 0
   or less. For divergence the difference is 2 (2 to 3).
3. **When the two intervals disagree, give both.** In band 2 the bootstrap gives 2 to 5, the order statistic 1 to 9:
   most of the band's 11 cells have 0 to 5 partners, and two have 9 and 10. The bootstrap's interval comes only from
   the medians the band's own cells can produce; the order-statistic interval makes no assumption and is wider.
4. **Both held their 95 % in the simulation.** With RC1's spread of AII convergence, the bootstrap held the true
   median in 95 to 98 % of simulated bands from 5 cells up, and the order-statistic interval in 98 to 100 % from 6
   cells up. The many tied counts help the bootstrap here; with counts that rarely tie it covers less at small sizes.

## When bands are too small

Make more bands and each holds fewer cells. With `--bands 7` each AII band holds 5 cells, and on 2026-12-07:

| Sign | What it means | What to do |
|---|---|---|
| `Flag` is `too few cells for a 95 % interval` (fewer than 6 cells) | No interval from the band's own counts can promise 95 %: the order-statistic interval does not exist, and a bootstrap interval of 5 cells (for example 5 to 17 for the top AII band at `--bands 7`) looks like one but has no such guarantee | Use fewer bands, or show the cells' values instead of an interval |
| `Flag` is `few distinct medians: coarse ends` (the draws gave 3 or fewer distinct medians) | The counts are small whole numbers, so the interval's ends jump from one count to the next (divergence: 1 to 1, 3 to 4). Its real coverage is not 95 %, usually more | Report the interval as it is, and say the counts are whole numbers; don't interpolate |
| The intervals of neighbouring bands overlap widely | The bands are too narrow for this many cells to separate | Test the top against the bottom band (the difference file), not every neighbour |

The rule of thumb from this volume: three bands of 11 or more cells give usable intervals for AII convergence;
seven bands of 5 do not.

To see which medians the draws of one band can take, start `python` in the folder and paste (about half a minute,
most of it reading RC1). It prints the top AII band's counts, its two intervals, and how often each median was drawn:

% check: run
```python
import numpy as np
import pandas as pd
from band_median_ci import bootstrap_median, order_interval
from convergence_by_extent import per_cell

cells = per_cell("RodBC", "GAC Aii")["post"]
top = cells[cells["Whole"] & (cells["Band"] == cells["Band"].max())]["Convergence"].to_numpy(float)
draws = bootstrap_median(top)
print(sorted(top.tolist()), np.percentile(draws, [2.5, 97.5]), order_interval(top))
print(pd.Series(draws).value_counts().sort_index())
```

A median of an even number of cells can fall half-way between two counts, so the draws take whole and half values
only.

## Read it with care

- **The bands are taken as given.** Their edges come from the same cells, and a cell near an edge could have fallen
  in the next band. The interval does not include that. Give the extent range with every band, and check that the
  conclusion holds with `--bands 2` and `--bands 4`.
- **A narrow interval is not an accurate count.** Every count is a lower bound (only linked synapses count, and
  partly traced partners are missed). The interval is about the spread of the cells, not about what annotators have
  not yet drawn. [Check rod bipolar terminal completeness before a rod pathway analysis](check-rod-bipolar-terminal-completeness-before-a-rod-pathway-analysis.md)
  shows how far the choice of cells moves a median.
- **Cells are taken as independent.** Neighbouring AII cells share rod bipolar partners and often an annotator, so
  the true interval is somewhat wider than either.
- **A median, not a mean.** For "how many on average", or a count where most cells have 0, see
  [Summarise a share when most cells have none](summarise-a-share-when-most-cells-have-none.md) and
  [Report a pooled share or a median of cells](choose-a-pooled-share-or-a-median-of-cells.md).
- **The simulation is RC1's own spread.** The coverage panel draws from this volume's whole AII cells; another
  class or volume can cover differently. Run `--coverage --side pre` for divergence.

Record the date, the number of bands, the seed and the number of draws
([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `band_median_ci.py: error: 35 whole cells on the post side; --bands must be 1 to 35` | `--bands` is higher than the number of whole cells | Lower `--bands`; keep 6 or more cells per band |
| `band_median_ci.py: error: no linked synapse from a cell labelled 'RodBc' onto one labelled 'GAC Aii'; labels must match exactly, including case and spaces` | A label is misspelled, or the pathway has no linked synapse | Labels are case- and space-sensitive; quote labels with spaces |
| `ModuleNotFoundError: No module named 'scipy'` | The order-statistic interval needs scipy | Install it (step 1) |
| `ModuleNotFoundError: No module named 'convergence_by_extent'` (or another script) | A shared script is not in the folder | Download all seven scripts (step 2) |
| The intervals' ends move by one count between runs with another `--boot` | Few distinct medians: the 2.5th percentile sits on a jump | Keep the default 10,000 draws and the fixed seed; report the flag |
| The numbers differ from this page | Annotators have traced and linked more since 2026-12-07 | Nothing: the script reads the current data |

## References

- Efron B, Tibshirani RJ (1993) *An Introduction to the Bootstrap*. Chapman & Hall.
- Conover WJ (1999) *Practical Nonparametric Statistics*, 3rd edition. Wiley. Confidence interval for a quantile
  from order statistics.
