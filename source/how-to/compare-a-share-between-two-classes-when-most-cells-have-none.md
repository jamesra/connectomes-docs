---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/same_cell_contacts.py (GapHalves, GapSame, GapSame % per cell)"
  - "connectomes-docs:media/scripts/class_stats.py (compare: median difference, Cliff's delta, bootstrap intervals and permutation p with cells as samples)"
  - "connectomes-docs:source/how-to/summarise-a-share-when-most-cells-have-none.md (the two-part summary; linked, not repeated)"
  - "connectomes-docs:source/how-to/match-cells-on-tracing-extent-before-comparing-rates-between-classes.md (the matched test; linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label and all StructureLinks; self gap junction halves per cell for CBb4w and CBb5; 2026-12-07)"
---

# Compare a share between two classes when most cells have none

Test whether two cell classes differ in a {term}`zero-inflated share <zero-inflated share>` with two tests that
each answer one question: a permutation test on whether a cell has any, and a comparison of the share among the cells
that have some. The example is RC1's self gap junctions in `CBb4w` against `CBb5`. No account and no Viking.

A test on the median of all cells fails here: the medians are 0 % or close to it, so it has nothing to compare. A
test on the mean mixes two questions, how many cells have any and how much those cells have, and can't say which
one differs. How to describe each class first is on
[Summarise a share when most cells have none](summarise-a-share-when-most-cells-have-none.md); this page tests the
difference.

## The two tests

| Question | Value per cell | Test | Cells used |
| --- | --- | --- | --- |
| Do more cells of one class have any? | 1 if the cell has any, 0 if not | Permutation of the class labels over all cells; difference in the share with any | Every cell with enough sites (here 10 gap junction halves) |
| When a cell has some, does it have more? | The cell's share | Permutation of the class labels; difference in medians, with Cliff's delta | Only the cells with any |

Cells are the samples in both: halves on one cell share its tracer and its biology. Report both results. If you
claim a difference on either one, adjust the two p-values together (Holm, as `class_stats.py` does for several
measures).

## 1. Get one row per cell

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`same_cell_contacts.py <../../media/scripts/same_cell_contacts.py>`,
   {download}`class_stats.py <../../media/scripts/class_stats.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run the script (about half a minute). It writes `rc1_same_cell_contacts.csv`, one row per cell:

   % check: run
   ```console
   python same_cell_contacts.py --out .
   ```

Any other table with one row per cell, a `Class`, a hit count and a site count works; change the column names in
step 2.

## 2. Run the two tests

Start `python` in the folder and paste. Change the two class names, or `kind` to `"Chem"` for same-cell chemical
synapses:

% check: run
```python
import numpy as np
import pandas as pd
from class_stats import compare

a_name, b_name, kind = "CBb4w", "CBb5", "Gap"  # kind "Chem" for same-cell chemical synapses
cells = pd.read_csv("rc1_same_cell_contacts.csv")
c = cells[cells["Class"].isin([a_name, b_name]) & (cells[f"{kind}Halves"] >= 10)].copy()
c["Any"] = c[f"{kind}Same"] > 0
rng = np.random.default_rng(1)

# Test 1: the share of cells with any. Permute the class labels over the cells; two-sided.
is_a, has = (c["Class"] == a_name).to_numpy(), c["Any"].to_numpy(float)
observed = has[is_a].mean() - has[~is_a].mean()
shuffled = np.array([rng.permutation(is_a) for _ in range(10_000)])
null = (shuffled * has).sum(1) / is_a.sum() - (~shuffled * has).sum(1) / (~is_a).sum()
p_any = ((np.abs(null) >= abs(observed) - 1e-12).sum() + 1) / (len(null) + 1)
for name, m in ((a_name, is_a), (b_name, ~is_a)):
    print(f"{name}: {int(has[m].sum())} of {m.sum()} cells with any ({100 * has[m].mean():.0f} %)")
print(f"Has any: difference {100 * observed:.0f} points, p = {p_any:.3f}")

# Test 2: how much, among the cells with any. Cells without any are left out of this test.
a, b = c[is_a & c["Any"]], c[~is_a & c["Any"]]
print(compare(a, b, [f"{kind}Same %"], (a_name, b_name)).T.to_string())
```

`compare` is the function from [Compare two cell classes statistically](compare-two-cell-classes-statistically.md):
medians, the difference in medians and Cliff's delta with bootstrap intervals, and a permutation p-value.

On 2026-12-07 (cells with 10 or more gap junction halves):

| | `CBb4w` | `CBb5` | Difference (95 % CI) | p |
| --- | --- | --- | --- | --- |
| Cells with any | 12 of 15 (80 %) | 12 of 20 (60 %) | 20 points | 0.29 |
| Median share among cells with any | 16.8 % | 12.4 % | 4.4 points (-3.6 to 10.2); Cliff's delta 0.19 (-0.30 to 0.65) | 0.27 |

Neither test finds a difference, and after the Holm adjustment for the two tests both p-values are 0.54: both classes form self gap junctions in most cells, and at similar rates when they
do. With 12 cells with any per class, the second test can only find a large difference.

## 3. Check tracing extent before reading a difference

A cell traced further has more halves, so more chances to show at least one self gap junction. If one class was
traced further, "has any" differs for that reason alone. The second test is less exposed: a share is hits over
sites, so extent mostly cancels, but a share from 12 halves is noisier than one from 60.

In the same session, compare the halves per cell, and count the cells with any in bands of halves:

% check: run
```python
print(compare(c[is_a], c[~is_a], [f"{kind}Halves"], (a_name, b_name))[
    [f"{a_name} median", f"{b_name} median", "Cliff's delta", "Delta 95% CI"]].to_string())
c["Halves band"] = pd.cut(c[f"{kind}Halves"], [9, 24, 49, np.inf], labels=["10-24", "25-49", "50+"])
print(c.groupby(["Halves band", "Class"], observed=True)["Any"].agg(Cells="size", Any="sum").unstack().to_string())
```

On 2026-12-07:

| Gap junction halves | `CBb4w` cells with any | `CBb5` cells with any |
| --- | --- | --- |
| 10 to 24 | 2 of 3 | 4 of 8 |
| 25 to 49 | 4 of 6 | 7 of 11 |
| 50 or more | 6 of 6 | 1 of 1 |

`CBb4w` cells have more halves (median 43 against 28.5; Cliff's delta 0.38, interval -0.03 to 0.75). Within the
bands the two classes are close (67 % against 50 %, 67 % against 64 %), and most of the 20-point difference comes
from the band where `CBb5` has a single cell. So in RC1, part of the difference in "has any" is how far the cells
were traced. To test with extent held equal, compare cells only within bands of extent:
[Match cells on tracing extent before comparing rates between classes](match-cells-on-tracing-extent-before-comparing-rates-between-classes.md).

## 4. Read it

1. **Say both parts.** For example: "80 % of `CBb4w` cells (12 of 15) and 60 % of `CBb5` cells (12 of 20) had a self
   gap junction (permutation p = 0.29); among those, the median share of gap junction halves was 16.8 % and 12.4 %
   (p = 0.27)".
2. **What the tests do and do not mean.** Test 1 is a permutation test on a 0/1 value per cell (a randomised
   version of Fisher's exact test, which gives 0.28 on the same counts, 12 of 15 against 12 of 20); test 2 is the median test of
   [Compare two cell classes statistically](compare-two-cell-classes-statistically.md), whose
   [References](compare-two-cell-classes-statistically.md#references) name the permutation, bootstrap, Cliff's
   delta and Holm methods. For the circuit, "more cells of one class have a self gap junction" is a statement about
   annotation of that class, not yet about coupling: see point 3.
3. **No difference is not sameness.** With 15 and 20 cells, a 20-point difference in "has any" is within chance.
   How many cells a given difference needs is on
   [Estimate how many cells you need to compare two classes](estimate-how-many-cells-you-need-to-compare-two-classes.md).
4. **A self gap junction rate is a tracing check as much as biology.** Before reading a difference between two
   classes as biology, audit a few cells of the higher one
   ([Use self gap junctions per class as a tracing-quality check](use-self-gap-junctions-per-class-as-a-tracing-quality-check.md)).
5. **The labels are RC1's** ([Which labels to trust](../explanation/which-labels-to-trust.md)). These were the data
   on 2026-12-07; someone may have changed them since. The tests read no positions, so RC1's stale volume positions
   ({ref}`RC1 volume positions <rc1-volume-positions-stale>`) don't affect them.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| `ValueError: GapSame %: 1 and 12 cells; need at least 2 per class` | Fewer than two cells of a class have any | Report test 1 only, and the counts ("1 of 13 cells"). |
| `FileNotFoundError: [Errno 2] No such file or directory: 'rc1_same_cell_contacts.csv'` | Step 1 ran in another folder | Start `python` in the folder where step 1 wrote the file. |
| `ModuleNotFoundError: No module named 'class_stats'` | A helper script is not in the folder | Download all five scripts in step 1 into the folder. |
| A class has 0 cells | The name is misspelt, or no cell has 10 or more halves | Check the name against the `Class` column; RC1's labels are case-sensitive. |
