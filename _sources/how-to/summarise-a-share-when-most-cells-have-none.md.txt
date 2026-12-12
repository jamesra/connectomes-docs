---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/same_cell_contacts.py (GapHalves, GapSame, GapSame % and the chemical columns per cell)"
  - "connectomes-docs:media/scripts/matrix_square_ci.py (the bootstrap over cells, not sites)"
  - "connectomes-docs:source/how-to/choose-a-pooled-share-or-a-median-of-cells.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label and all StructureLinks; self gap junction halves per cell for CBb4w, CBb5, CBb3n, CBb3, CBb6 and GAC Aii; 2026-12-07)"
---

# Summarise a share when most cells have none

Describe a per-cell share that is zero for most cells of a class (self gap junctions, same-cell synapses, synapses
onto a rare partner class) with two numbers that mean something, instead of a median of 0 %. The example is RC1's
self gap junctions. No account and no Viking.

When most cells have none, the share is {term}`zero-inflated <zero-inflated share>`: the median of the cells is 0 % whatever the cells
that have some do, and the mean mixes two different things, how many cells have any and how many they have. Two
classes with the same mean can differ in either. Whether to use cells or sites at all is on
[Report a pooled share or a median of cells](choose-a-pooled-share-or-a-median-of-cells.md); this page is for the
case its troubleshooting table ends with, a median of 0.

## The rule

| Your question | Report | With |
| --- | --- | --- |
| How common is it among the class's cells? | The share of cells with any | A 95 % Wilson interval for a proportion of cells, and the number of cells |
| When a cell has it, how much? | The median share among the cells with any | Their number and quartiles |
| One number to compare classes or volumes | The mean of the per-cell shares | A 95 % interval from resampling cells (bootstrap) |

Report the first two together; add the mean when a single number is needed. Use cells as the samples throughout:
halves on one cell share its tracer and its biology, so resampling halves gives intervals that are too narrow.

Always say the minimum number of halves a cell needs to be kept (here 10), and check whether cells with any have
more halves than cells with none (step 3). If they do, "has any" partly measures how far a cell was traced.

## 1. Get one row per cell

Any table with one row per cell, a hit count and a site count will do. The example uses self gap junctions from
[Use self gap junctions per class as a tracing-quality check](use-self-gap-junctions-per-class-as-a-tracing-quality-check.md).

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`same_cell_contacts.py <../../media/scripts/same_cell_contacts.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run the script (about half a minute). It writes `rc1_same_cell_contacts.csv`, one row per cell, with `GapHalves`
   (gap junction halves) and `GapSame` (those linked to a half on the same cell):

   % check: run
   ```console
   python same_cell_contacts.py --out .
   ```

## 2. Compute the summaries

Start `python` in the folder and paste. For each class it prints the median, the share of cells with any and its
Wilson interval, the median among the cells with any, the mean and its interval, and the median number of halves of the
cells with and without any. Change `kind` to `"Chem"` for same-cell chemical synapses, or the class list:

% check: run
```python
import numpy as np
import pandas as pd

cells = pd.read_csv("rc1_same_cell_contacts.csv")
kind = "Gap"  # "Gap": self gap junctions; "Chem": same-cell chemical synapses
rng = np.random.default_rng(1)

def wilson(k, n):  # 95 % Wilson score interval for k cells of n, in percent
    z, p = 1.96, k / n
    centre = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return f"{100 * (centre - half):.0f} to {100 * (centre + half):.0f}"

def ci(values, digits=1):  # the middle 95 % of the bootstrap values
    return f"{np.percentile(values, 2.5):.{digits}f} to {np.percentile(values, 97.5):.{digits}f}"

rows = []
for cls in ["CBb4w", "CBb5", "CBb3n", "CBb3", "CBb6", "GAC Aii"]:
    c = cells[(cells["Class"] == cls) & (cells[f"{kind}Halves"] >= 10)]
    share = c[f"{kind}Same %"].to_numpy()
    has = share > 0
    boot = rng.choice(share, size=(10_000, len(share)))  # resample cells, not halves
    rows.append({"Class": cls, "Cells": len(c), "Median %": round(np.median(share), 1),
                 "With any %": round(100 * has.mean()), "With any 95 % CI": wilson(has.sum(), len(has)),
                 "Median of those with any %": round(np.median(share[has]), 1) if has.any() else None,
                 "Mean %": round(share.mean(), 1), "Mean 95 % CI": ci(boot.mean(axis=1)),
                 "Halves, with any": int(c.loc[has, f"{kind}Halves"].median()) if has.any() else None,
                 "Halves, none": int(c.loc[~has, f"{kind}Halves"].median()) if (~has).any() else None})
print(pd.DataFrame(rows).set_index("Class").to_string())
```

On 2026-12-07 (cells with 10 or more gap junction halves):

| Class | Cells | Median % | With any % (95 % CI) | Median of those with any % | Mean % (95 % CI) | Halves, with any | Halves, none |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `CBb4w` | 15 | 15.4 | 80 (55 to 93) | 16.8 | 12.4 (8.0 to 16.6) | 49 | 26 |
| `CBb5` | 20 | 6.7 | 60 (39 to 78) | 12.4 | 8.6 (4.7 to 13.0) | 31 | 25 |
| `CBb3n` | 45 | 0.0 | 33 (21 to 48) | 6.1 | 2.2 (1.2 to 3.3) | 48 | 31 |
| `CBb3` | 26 | 0.0 | 38 (22 to 57) | 7.4 | 2.8 (1.4 to 4.2) | 32 | 23 |
| `CBb6` | 13 | 0.0 | 23 (8 to 50) | 8.7 | 2.1 (0.0 to 4.4) | 30 | 14 |
| `GAC Aii` | 35 | 0.0 | 23 (12 to 39) | 2.9 | 0.7 (0.3 to 1.3) | 92 | 37 |

The per-cell values are drawn in the figure on
[Screen a class for same-cell chemical synapses](screen-a-class-for-same-cell-chemical-synapses.md) (bottom panel).

## 3. Read it

1. **The median hides the difference.** `CBb3n`, `CBb3`, `CBb6` and `GAC Aii` all have a median of 0 %. The two
   parts separate them: about a third of `CBb3n` and `CBb3` cells have a self gap junction, and those that do have
   6 to 7 % of their halves self-linked; a quarter of `GAC Aii` cells have one, and those have about 3 %. A sentence
   such as "a quarter of AII cells (12 to 39 %) had a self gap junction, a median of 2.9 % of their gap junction
   halves" says what the median of 0 % does not.
2. **Small classes give wide intervals.** `CBb6` has 13 cells: its share with any could be anywhere from 8 to 50 %.
   The bootstrap interval for the mean touches 0 because 3 of 13 cells have any: a resample can hold none of them,
   so that interval is too narrow at the low end for a class this small. With fewer than about 20 cells, give the
   counts ("3 of 13 cells") rather than a percentage alone.
3. **Cells with any have more halves.** In every class the cells with a self gap junction have more gap junction
   halves than those without; in `GAC Aii` 92 against 37. A cell traced further has more chances to show one, so
   part of "with any" is tracing extent. Raise the minimum number of halves, or compare classes on cells with
   similar numbers of halves, before reading a difference in "with any" as biology
   ([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)).
4. **What the share means is a separate question.** For self gap junctions, a rate in a class that should have
   none is a tracing check, not a biological rate; see the
   [self gap junction page](use-self-gap-junctions-per-class-as-a-tracing-quality-check.md).

To test whether two classes differ, use cells as samples: a permutation test on the mean
([Compare two cell classes statistically](compare-two-cell-classes-statistically.md)), and for the share with any,
the same permutation on the 0/1 "has any" value of each cell; worked through on
[Compare a share between two classes when most cells have none](compare-a-share-between-two-classes-when-most-cells-have-none.md).

## Other zero-inflated shares

The same summary fits any per-cell share that is mostly zero: the share of a cell's output synapses onto a rare
partner class ([Find the partner classes of a cell class](find-the-partner-classes-of-a-cell-class.md)), same-cell
chemical synapses (`kind = "Chem"`; on RC1 almost every cell has none, so give the count of cells with any and leave
out the rates), or a share of reciprocal sites. Put one row per cell in a table with the hit and site counts and
change the column names in step 2.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| `FileNotFoundError: [Errno 2] No such file or directory: 'rc1_same_cell_contacts.csv'` | Step 1 ran in another folder | Start `python` in the folder where step 1 wrote the file. |
| `ValueError: cannot convert float NaN to integer` | No cell of a class has 10 or more halves, or the class name is misspelt | Check the name against the `Class` column; RC1's labels are case-sensitive. |
| `Median of those with any %` is `None` | No cell of the class has any | Report "0 of N cells" and the interval for the share with any. |
| `ModuleNotFoundError: No module named 'connectivity_matrix'` | A helper script is not in the folder | Download all four scripts in step 1 into the folder. |

## References

- The Wilson score interval for a proportion: Wilson EB (1927) *J Am Stat Assoc* 22: 209-212,
  [doi:10.1080/01621459.1927.10502953](https://doi.org/10.1080/01621459.1927.10502953). Brown LD, Cai TT, DasGupta A
  (2001) *Stat Sci* 16: 101-133, [doi:10.1214/ss/1009213286](https://doi.org/10.1214/ss/1009213286), shows why it
  beats the simple interval for small counts. Neither is in PubMed.
- The bootstrap (resampling cells with replacement): Efron B (1979) *Ann Stat* 7: 1-26,
  [doi:10.1214/aos/1176344552](https://doi.org/10.1214/aos/1176344552). It is approximate for a mean of 13 cells of
  which 3 are not zero; read its low end with care.
