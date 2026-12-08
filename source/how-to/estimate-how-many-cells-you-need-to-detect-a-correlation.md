---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/correlation_sample_size.py (templates; simulated_counts: Gaussian copula on RC1 residuals, locations drawn from RC1 cells, counts rounded; simulate: residuals refitted, Spearman, t-approximation p; realised; cells_needed: simulation and Bonett-Wright formula)"
  - "connectomes-docs:media/scripts/aii_partner_tradeoff.py (partner_counts, residuals, MIN_LOCATIONS)"
  - "connectomes-docs:media/scripts/partner_classes.py (partner_links)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (class_cells, tracing_extent: Locations)"
  - "scipy 1.18: scipy.stats.rankdata (axis), scipy.stats.t, scipy.stats.norm"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (every cell labelled GAC Aii, CBb6 and CBb3n; child Structures, NetworkLinks(IDs=[...],Hops=0), Locations counts; 2026-12-07)"
  - "Bonett DG, Wright TA (2000) Sample size requirements for estimating Pearson, Kendall and Spearman correlations. Psychometrika 65(1): 23-28"
---

# Estimate how many cells you need to detect a correlation

Estimate, before you trace more cells, how many cells a study needs to find a correlation of a given size between two
per-cell counts, by simulating studies with the spread {term}`RC1`'s own cells show. The example is the trade-off question of
[Test whether AII cells trade one coupling partner for another](test-whether-aii-cells-trade-one-coupling-partner-for-another.md):
the number of linked {term}`gap junction`s each AII amacrine cell (`GAC Aii`) makes with `CBb6` and with `CBb3n`
cone bipolar cells, compared at equal {term}`tracing extent`. The script reads RC1's public OData service; no account
and no Viking.

[Estimate how many cells you need to compare two classes](estimate-how-many-cells-you-need-to-compare-two-classes.md)
plans a difference between two classes. This page plans a correlation between two measures on the cells of one class.

## What the script simulates

`correlation_sample_size.py` takes RC1's AII cells with 300 locations or more and, for each, its locations and its
linked gap junctions with each of the two classes. For each class it fits the line the trade-off page uses:
log(1 + count) against log10(locations). A cell's **residual** is its distance from that line. Then, for each true
correlation and each number of cells, it simulates 2,000 studies:

1. Each simulated cell takes the locations of a real AII cell, drawn at random.
2. Its two residuals are drawn from RC1's own residuals of each class, joined so that their rank correlation is the
   true correlation (a Gaussian copula).
3. Its two counts are the line plus the residual, back on the count scale and rounded to whole gap junctions.
4. The study is tested as on the trade-off page: lines refitted to the simulated cells, Spearman's correlation of the
   two residuals, p < 0.05 two-sided.

The share of studies with p < 0.05 is the **power**. With a true correlation of 0 it is the false-positive rate. The
script gives that rate for the raw counts too, the test with extent left in.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/correlation_sample_size.py
:language: python
:start-after: "# [simulate]"
:end-before: "# [/simulate]"
```

## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas scipy matplotlib
   ```

2. Download {download}`correlation_sample_size.py <../../media/scripts/correlation_sample_size.py>`,
   {download}`aii_partner_tradeoff.py <../../media/scripts/aii_partner_tradeoff.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it with the two partner classes (under a minute):

   % check: run
   ```console
   python correlation_sample_size.py --pair CBb6 CBb3n --out . --figure
   ```

   It prints the power with RC1's current number of AII cells, the cells needed for 80 % power and the false-positive
   rates. It writes `rc1_aii_correlation_CBb6_CBb3n_power.csv` (one row per true correlation and number of cells),
   `rc1_aii_correlation_CBb6_CBb3n_cells_needed.csv` and `rc1_aii_correlation_CBb6_CBb3n_power.png`.

Any two partner labels work (`--pair CBb5 CBb3n`); `--min-locations` sets the cut, as on the trade-off page.

## Read the result

```{figure} ../_static/figures/correlation-sample-size/rc1_aii_correlation_CBb6_CBb3n_power.png
:alt: Two panels, both against the number of AII cells in the study on a log axis. Top, power for four true correlations (-0.2, -0.3, -0.4, -0.5), each curve with its own colour, marker and line style, a dashed line at power 0.8 and a dotted vertical line marking RC1 now. Bottom, false positives with no true correlation: the given-extent line stays at the dashed 0.05 line; the raw-counts line is far above it.
:width: 90%

Power to find a true correlation between AII cells' `CBb6` and `CBb3n` gap-junction counts, given tracing extent
(top), and false positives with no true correlation (bottom), by number of AII cells, with the spread of RC1's AII
cells; 2,000 simulated studies per point. From `correlation_sample_size.py --pair CBb6 CBb3n --figure` (RC1 OData,
2026-12-07).
```

Text version: the cell axis runs from 10 to 200 and power from 0 to 1; the dotted line is at 38 cells. The -0.5 curve crosses 0.8 near 40 cells, -0.4 near 60 and -0.3 near 100; -0.2 reaches only 0.75 at 200. In the bottom panel the given-extent line stays at 0.05 at every size; the raw-counts line starts at 0.55 with 10 cells and reaches 1 by 50.

On 2026-12-07 (38 AII cells with 300 locations or more):

| True correlation | Realised after rounding | Power with 38 cells | Cells for 80 % power | Formula |
|---|---|---|---|---|
| -0.2 | -0.18 | 0.21 | more than 200 | 198 |
| -0.3 | -0.28 | 0.39 | 100 | 89 |
| -0.4 | -0.37 | 0.66 | 60 | 51 |
| -0.5 | -0.46 | 0.83 | 40 | 33 |

`Cells for 80 % power` is the first number of cells on the simulated grid (10, 15, ... 90, 100, 120, 150, 200) that
reaches 80 %. `Formula` is the textbook number for Spearman's correlation (Bonett and Wright 2000).

1. **RC1's AII cells can find a strong trade-off, not a moderate one.** With 38 cells a true correlation of -0.5 is
   found in 83 % of studies, -0.3 in 39 %. The trade-off page's null result (-0.15, interval -0.46 to 0.22) fits
   this: it rules out a strong trade-off and says little about a weak one.
2. **Counts need more cells than the formula.** Rounding to whole gap junctions, and the many cells with 0 or 1
   gap junctions of a class, weaken a correlation of -0.3 to about -0.28 in the data, so the simulation needs about
   10 % more cells than the formula. The formula is a floor; the simulation is the plan.
3. **Leave extent in and the test is meaningless.** With no true correlation, the raw counts correlate at p < 0.05
   in 55 % of studies of 10 cells and in almost all studies of 40 or more: a cell traced further has more of both.
   Given extent, the false-positive rate stays at about 5 % at every size.
4. **The sign doesn't matter.** A positive correlation of the same size needs the same number of cells; the
   simulation is symmetric. `CBb5` and `CBb3n` (+0.45 on the trade-off page) are at about the -0.5 row.

## Check another number of cells

`simulate()` takes any true correlations and any numbers of cells. Start `python` in the folder and paste; it asks
how many more AII cells a correlation of -0.3 between `CBb5` and `CBb3n` needs (about half a minute, most of it
reading RC1):

% check: run
```python
from aii_partner_tradeoff import partner_counts
from correlation_sample_size import simulate, templates

table = partner_counts(["CBb5", "CBb3n"])
template = templates(table, "CBb5", "CBb3n")
power = simulate(template, "CBb5", "CBb3n", correlations=(-0.3,), cells=(len(table), 60, 100), studies=1000)
print(power[["Cells", "Power"]].to_string(index=False))
```

On 2026-12-07 that gave a power of 0.39 with RC1's 38 cells, 0.61 with 60 and 0.82 with 100.

For a measure that is not a gap-junction count of AII cells, build `template` yourself: a dictionary with
`"locations"` (each real cell's extent) and, for each of the two measures, `"slope"` and `"intercept"` of its line on
log10(extent) and `"residuals"` (each real cell's residual). `templates()` shows how.

## What the simulation assumes

- **RC1's cells are the population.** Locations and residuals are drawn from the 38 real cells. A study of other
  cells (another region, another volume, better-traced cells) can spread differently.
- **Extent works the same way at every size.** One straight line of log(1 + count) on log10(locations) per class,
  as fitted to RC1. If extent bends the counts in a way the line misses, what is left raises the correlation
  ([Plot AII coupling density against tracing extent, per cell](plot-aii-coupling-density-against-tracing-extent-per-cell.md)
  shows the trend).
- **The true correlation is the whole story.** No shared per-cell factor (how thoroughly a cell was linked, by whom)
  is simulated. The trade-off page shows one is there; it pulls a real trade-off towards 0, so a study needs more
  cells than this page says.
- **Cells are independent.** Neighbouring AII cells can share partner cells and annotators, which makes them less
  independent than the simulation assumes.
- **Only linked gap junctions count**, with the linking as it is on the day you run it. After annotators link
  more, run the script again: the residuals, and so the cells needed, change.
- **The test is the t approximation of Spearman's correlation**, for speed. On RC1's 38 cells it gives p 0.36 for
  `CBb6` and `CBb3n` and 0.005 for `CBb5` and `CBb3n`, where the trade-off page's permutation test gives 0.36 and
  0.006; the false-positive rates in the figure show it holds down to 10 cells.

## Use it in a plan

1. **Name the smallest correlation that matters** before you look at the data.
2. **Read the cells needed** from the simulation, not the formula. If RC1 has fewer cells traced that far, either
   trace more or report what correlation your study could have found (the power at your number of cells).
3. **Remove extent** in the test you run. Never test raw counts.
4. **Report** the planned correlation, the power, the cut on extent and the date of the query
   ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `correlation_sample_size.py: error: no cell is labelled 'cbb6'; labels must match exactly, including case and spaces` | A label is not spelled as in RC1 | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md) |
| `correlation_sample_size.py: error: 5 AII cells have 3000 locations or more; the simulation needs 10` | `--min-locations` is set too high | Lower it |
| `ModuleNotFoundError: No module named 'aii_partner_tradeoff'` (or another script) | A helper script is not in the folder | Download all four scripts (step 2) |
| `ModuleNotFoundError: No module named 'scipy'` | scipy is not installed | Install the packages (step 1) |
| An empty `Cells needed (simulation)` cell | No number of cells up to 200 reached 80 % power | The correlation is too weak for a study of this kind; read the power table for what 200 cells give |
| The numbers differ from this page | Annotators have traced and linked more since 2026-12-07 | Nothing: the script reads the current data. Record the date |

## References

- Bonett DG, Wright TA (2000) Sample size requirements for estimating Pearson, Kendall and Spearman correlations.
  *Psychometrika* 65(1): 23-28. [doi:10.1007/BF02294183](https://doi.org/10.1007/BF02294183).
