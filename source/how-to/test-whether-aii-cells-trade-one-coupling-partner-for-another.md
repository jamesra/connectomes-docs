---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/aii_partner_tradeoff.py (partner_counts, MIN_LOCATIONS; residuals: log(1 + count) on log10(locations); tradeoff: Spearman of residuals, N_PERM permutation p, N_BOOT bootstrap interval, thirds by locations; draw)"
  - "connectomes-docs:media/scripts/partner_classes.py (partner_links: Contact, PartnerLabel, SameCell)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (class_cells: exact label match; tracing_extent: Locations)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (every cell labelled GAC Aii, CBb3n, CBb4w, CBb5 and CBb6; child Structures, NetworkLinks(IDs=[...],Hops=0), Locations counts; 2026-12-07)"
---

# Test whether AII cells trade one coupling partner for another

Test whether RC1 AII amacrine cells (label `GAC Aii`) with more {term}`gap junction`s with one ON cone
{term}`bipolar cell` class have fewer with another, at equal {term}`tracing extent`: for example more with `CBb6`
and fewer with `CBb3n`. No account and no Viking.

The question is whether each AII cell has a fixed budget of coupling that it divides between partner classes. A
cell traced further has more gap junctions of every kind, so raw counts rise together whatever the biology; the test
removes extent first. [Plot AII coupling density against tracing extent, per cell](plot-aii-coupling-density-against-tracing-extent-per-cell.md)
shows how strongly extent drives an AII cell's coupling, and
[Find where along the IPL depth AII–cone bipolar gap junctions sit](find-where-along-the-ipl-depth-aii-cone-bipolar-gap-junctions-sit.md)
shows that the classes couple at different depths.

## 1. Run the test

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`aii_partner_tradeoff.py <../../media/scripts/aii_partner_tradeoff.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Test `CBb6` against `CBb3n` (under a minute):

   % check: run
   ```console
   python aii_partner_tradeoff.py --pair CBb6 CBb3n --out . --figure
   ```

4. Test other pairs the same way, with one `--pair` each:

   % check: skip same run as step 3 with four pairs; under a minute, run by hand on 2026-12-07
   ```console
   python aii_partner_tradeoff.py --pair CBb6 CBb3n --pair CBb5 CBb3n --pair CBb6 CBb5 --pair CBb4w CBb3n --out .
   ```

For each AII cell with 300 locations or more (`--min-locations` changes it) the script counts the linked gap
junctions with each class and then, per pair:

1. fits, for each class, a straight line of log(1 + count) against the logarithm of the cell's locations. A cell's
   **residual** is its distance from the line: above 0, more gap junctions with that class than AII cells traced as
   far; below 0, fewer;
2. gives Spearman's rank correlation of the two classes' residuals over cells (`rho given extent`, a partial
   correlation). A trade-off makes it negative;
3. shuffles one class's residuals over the cells 10,000 times (`p (permutation)`: the share of shuffles at least as
   far from 0 as the real value, two-sided);
4. resamples cells 2,000 times and refits, for a 95 % interval (`95% CI`);
5. as a check that needs no fitted line, gives the correlation of the raw counts within each third of the cells by
   locations (`rho low third` and so on).

It writes:

| File | Holds |
|---|---|
| `rc1_aii_partner_counts.csv` | One row per AII cell: `Locations`, linked gap junctions with each class, and each class's `residual`. |
| `rc1_aii_partner_tradeoff.csv` | One row per pair: the numbers in the table below. |
| `rc1_aii_partner_tradeoff.png` | The figure below (first pair). |

## 2. Read the result

```{figure} ../_static/figures/aii-partner-tradeoff/rc1_aii_partner_tradeoff.png
:alt: Two panels, one above the other. Top: a scatter of linked gap junctions per AII cell (0 to 27) against locations on the cell (log scale, 300 to 5000); blue circles for CBb6 and orange squares for CBb3n both rise with locations, the squares mostly above the circles. Bottom: a scatter of one grey point per AII cell, the CBb6 residual (-2 to 1) across and the CBb3n residual (-1.5 to 1) up, with grey lines at 0; the points form a round cloud with no clear slope. Its title: rho -0.15 (95 % CI -0.46 to 0.22), p 0.36.
:width: 100%

Top: linked gap junctions with `CBb6` and with `CBb3n` cells per RC1 AII cell, against its locations. Bottom: each
cell's two residuals (count compared with AII cells traced as far, on a log(1 + count) scale). From
`aii_partner_tradeoff.py --pair CBb6 CBb3n --figure` (RC1 OData, 2026-12-07; 38 AII cells with 300 locations or more).
```

On 2026-12-07, with the four pairs of step 4 (38 AII cells):

| First | Second | Cells with both | rho, raw counts | rho given extent | 95 % interval | p (permutation) |
|---|---|---|---|---|---|---|
| `CBb6` | `CBb3n` | 26 | 0.67 | -0.15 | -0.46 to 0.22 | 0.36 |
| `CBb5` | `CBb3n` | 30 | 0.76 | 0.45 | 0.10 to 0.68 | 0.006 |
| `CBb6` | `CBb5` | 23 | 0.72 | 0.08 | -0.24 to 0.39 | 0.65 |
| `CBb4w` | `CBb3n` | 28 | 0.57 | 0.23 | -0.15 to 0.58 | 0.15 |

1. **Raw counts rise together.** Every pair correlates at 0.57 or more before extent is removed: a cell traced
   further has more of both. Don't read a raw correlation as biology.
2. **No trade-off between `CBb6` and `CBb3n` is detected.** Given extent the correlation is -0.15, and the
   permutation test finds nothing (p 0.36). The raw counts within each third of the cells by locations correlate
   positively, not negatively.
3. **`CBb5` and `CBb3n` go together, not against each other.** An AII cell with more `CBb5` gap junctions than
   cells traced as far also has more `CBb3n` ones (0.45, interval above 0; p 0.006, and 0.02 after a Holm
   correction for the four pairs). Some property of the cell, or of how it was annotated, raises both (step 3).
4. **With four pairs, correct for the number of tests** ([Test many class pairs at once](test-many-class-pairs-at-once.md)).

## 3. What a null result can and can't show

**It can show:** with these 38 cells, a strong trade-off in linked gap-junction counts is unlikely. The interval's
lower end, -0.46, is about the strongest negative correlation the data can't rule out.

**It can't show that there is no trade-off.** A p above 0.05 is absence of evidence:

- **A weaker trade-off fits the data.** Anything between -0.46 and 0 is inside the interval. More cells, or cells
  traced further, narrow it ([Estimate how many cells you need to compare two classes](estimate-how-many-cells-you-need-to-compare-two-classes.md)
  shows the simulation approach).
- **A shared per-cell factor can hide one.** How thoroughly a cell's gap junctions were linked, by whom, and
  where the cell sits raise or lower all its counts together, which pushes the correlation up. The positive
  `CBb5`–`CBb3n` result shows such a factor is there. A real trade-off and this factor can cancel to about 0.
  Compare with the [linking completeness](measure-linking-completeness-per-class-before-a-partner-analysis.md) of
  the AII cells' gap junctions before you read a 0 as biology.
- **Counts are not conductance.** A cell could keep the number of gap junctions and trade their size. This test
  can't see that; a gap junction here is one annotated contact.
- **Unlabelled partners are missing.** Gap junctions with cells labelled `CBb` or `CB` (class not known) count for
  neither class. If one class is left unlabelled more often, its count is low on some cells for that reason alone.
- **Extent is measured by locations.** A cell's locations measure annotation effort; if extent is removed
  imperfectly, what is left of it makes the counts correlate positively, against a trade-off.

**Don't test shares instead.** The share of a cell's gap junctions that go to `CBb6` and the share that go to
`CBb3n` are negatively correlated by construction (they add up to at most 1), so a "trade-off" in shares is
guaranteed.

**Check the result on the best-traced cells.** Start `python` in the folder and paste; it reruns the test on the
cells with 1000 locations or more, from the counts file of step 1:

% check: run
```python
import pandas as pd
from aii_partner_tradeoff import tradeoff
table = pd.read_csv("rc1_aii_partner_counts.csv", index_col="Cell")
best = table[table["Locations"] >= 1000]
print(tradeoff(best, "CBb6", "CBb3n"))
```

On 2026-12-07 that was 24 cells, rho given extent -0.03, interval -0.47 to 0.46, p 0.88: still no trade-off, and a
wider interval, because there are fewer cells. Name the cut in your methods.

## 4. Read it with care

- **The labels define the classes.** `CBb3n` means the cells labelled exactly `CBb3n`; cells labelled `CBb3`,
  `CBb` or with a `?` are not in it ([Which labels to trust](../explanation/which-labels-to-trust.md)). AII cells
  labelled `GAC Aii?` are left out.
- **Only linked gap junctions count.** A gap junction whose other half was never traced and linked has no partner
  class.
- **Links between two halves on the same cell are left out**, {term}`self gap junction`s among them.
- **Cells with few locations are left out** (`--min-locations`, 300 by default): on a barely traced cell both
  counts are 0, and many tied zeros say nothing about a trade-off. Re-run with another cut; if the answer changes
  sign, don't report it.
- **Locations don't depend on volume positions**, so this test is not affected by the stale RC1 positions
  ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| `aii_partner_tradeoff.py: error: no cell is labelled 'cbb6'; labels must match exactly, including case and spaces` | A label is not spelled as in RC1. | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md). |
| `aii_partner_tradeoff.py: error: 5 AII cells have 3000 locations or more; the test needs 10` | `--min-locations` is set too high. | Lower it. |
| `ModuleNotFoundError: No module named 'partner_classes'` (or another script) | A helper script is not in the folder. | Download all three scripts in step 1. |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib. | Install it (step 1), or leave out `--figure`. |
| `FileNotFoundError: [Errno 2] No such file or directory: 'rc1_aii_partner_counts.csv'` | Step 1 ran in another folder, or not yet. | Run it in the folder you started `python` in. |
| The numbers differ from this page | Annotators have traced and linked more since 2026-12-07. | Nothing: the script reads the current data. Record the date ([Make an analysis reproducible](make-an-analysis-reproducible.md)). |
