---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/class_pair_tests.py
  - connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links, class_order, NO_LABEL, OTHER)
  - connectomes-docs:media/scripts/partner_classes.py (structure_types)
  - connectomes-docs:media/scripts/compare_cell_class.py (get_all)
  - "scipy 1.18: scipy.stats.false_discovery_control (method 'bh')"
  - "Benjamini Y, Hochberg Y (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. J R Stat Soc B 57(1): 289-300."
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes; 2026-12-07)"
---

# Test many class pairs at once

Test every square of RC1's synapse matrix for a real preference, with each cell as one sample, and keep the false
discoveries under control with the Benjamini-Hochberg procedure. The script reads RC1's public OData service; no
account and no Viking.

A connectivity matrix invites hundreds of tests: does class A prefer class B, for every A and B? Each test alone
at p < 0.05 is wrong 1 time in 20 when there is no preference, so 300 tests give about 15 squares that look
significant by chance. [Compare two cell classes statistically](compare-two-cell-classes-statistically.md) corrects
a few planned measures with Holm's method, which keeps the chance of even one false positive under 5 %. Over hundreds
of squares that is too strict: it misses most real preferences. The false discovery rate (FDR) asks for less: of the
squares you call discoveries, on average at most 5 % are false.

Build and read the matrix first: [Build a class-by-class connectivity matrix](../tutorials/build-a-connectivity-matrix.md).

## What the script tests

For each presynaptic cell with at least 5 linked output synapses onto labelled cells, `class_pair_tests.py` takes
the share of those synapses that go to each class. For every square (presynaptic class A, postsynaptic class B) it
compares the mean share of A's cells with the mean share of all other presynaptic cells, and gets a p-value by
shuffling the class labels of the presynaptic cells 20,000 times.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/class_pair_tests.py
:language: python
:start-after: "# [test]"
:end-before: "# [/test]"
```

- **Cells are the samples.** Each cell keeps its own partners when the labels are shuffled, so a hundred synapses
  from one cell onto one partner count as one cell's share, not as a hundred independent events
  ([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)).
- **Shares, not counts.** A cell with many traced synapses and one with few weigh the same. A class whose cells were
  traced further does not win every square for that reason alone.
- **Only labelled partners.** Synapses onto cells with no label, a doubtful label (`GC?`), or a label fewer than 15 cells carry, are left
  out of the counts and the totals, as in the matrix's `(no label)` and `(other labels)` columns. A share is "of the
  partners whose class is known".
- **Rows need 5 cells.** A class with fewer than 5 cells that pass the 5-synapse rule gets no row: shuffling a
  handful of cells cannot give a small p-value.

Then the Benjamini-Hochberg procedure turns the p-values into q-values:

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/class_pair_tests.py
:language: python
:start-after: "# [bh]"
:end-before: "# [/bh]"
```

Sort the m p-values; the one of rank i passes when it is at most 0.05 × i / m, and so does every smaller one. A
square's q-value is the smallest FDR at which it would pass, so "q < 0.05" is the list of discoveries at an FDR of
5 %.

## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas scipy matplotlib
   ```

2. Download {download}`class_pair_tests.py <../../media/scripts/class_pair_tests.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it:

   % check: run
   ```console
   python class_pair_tests.py --out . --figure
   ```

   It takes about a minute: half reading every structure and link in RC1, half the shuffles. It prints how many
   squares pass each threshold, what the same test gives on shuffled labels, and the list of discoveries. It writes
   `rc1_class_pair_tests.csv` (one row per square) and `rc1_class_pair_tests.png`.

`--min-links` changes the 5-synapse rule and `--min-cells` the 15 cells a label needs to be a class of its own.

## Read the result

```{figure} ../_static/figures/class-pair-tests/rc1_class_pair_tests.png
:alt: Two panels, one above the other. Top, a grid with 14 presynaptic RC1 classes as rows and 20 postsynaptic classes as columns. Each square is coloured by how much more (orange) or less (purple) of its outputs the row class sends to the column class than all other presynaptic cells do, from minus 90 to plus 90 percentage points; most squares are near white. Black dots mark squares with q below 0.05 and crosses squares with p below 0.05 only. The strongest orange squares are RodBC to GAC Aii, yAC Ai to RodBC, and GAC Aii to CBa, all with dots; the cone bipolar rows have dots in the AC column. Bottom, the 280 p-values sorted from smallest, on a log axis, against their rank, with a rising Benjamini-Hochberg line from about 0.0002 to 0.05, a dashed horizontal line at 0.05 and a dotted one at 0.05 divided by 280. The p-values lie below the Benjamini-Hochberg line up to about rank 53 and below the dashed line up to about rank 76.
:width: 90%

Every tested square of RC1's synapse matrix (top) and the sorted p-values against the three thresholds (bottom),
from `class_pair_tests.py --figure` (RC1 OData, 2026-12-07).
```

What RC1 gave (2026-12-07): 378 presynaptic cells, 14 classes with a row, 280 squares tested.

| Threshold | Squares that pass |
|---|---|
| p < 0.05 for each test alone | 76 |
| Benjamini-Hochberg, q < 0.05 | 53 |
| Bonferroni, p < 0.05 / 280 | 20 |

The script then reruns the whole test 20 times with the presynaptic cells' class labels shuffled, so no square has
a real difference. Each run had about 12 squares at p < 0.05, close to the 14 that chance predicts; q < 0.05 found
no square in any of the 20 runs. That is what the procedure promises when nothing is real.

- **The discoveries** include the pathways you would expect: rod bipolar cells (`RodBC`) send 76 % of their
  labelled outputs to AII amacrine cells (`GAC Aii`), against 5 % for other cells; `yAC Ai` (AI amacrine cells)
  send 95 % back to `RodBC`; `GAC Aii` send 45 % to OFF cone bipolar cells (`CBa`). Some are avoidances:
  rod bipolar cells send almost nothing to ganglion cells (`GC`).
- **The 23 squares with p < 0.05 but q ≥ 0.05** are where the correction matters. About 14 of the 76 would pass by
  chance alone, and nothing on their own p-value tells you which. Report them, if at all, as leads to test on new
  cells, not as findings.
- **Bonferroni keeps only 20.** It controls a stricter error (any false positive among all 280) and gives up the
  33 discoveries between it and Benjamini-Hochberg. Use it when one false positive would be costly; use the FDR
  when you screen a matrix for what to study next.

Open `rc1_class_pair_tests.csv` for every square:

| Column | Means |
|---|---|
| `PreClass`, `PostClass` | The square: presynaptic row and postsynaptic column. |
| `PreCells` | Cells of the row class that passed the 5-synapse rule; the samples on that side. |
| `Share_pct`, `Others_pct` | Mean share of outputs to the column class: the row class's cells, and all other presynaptic cells. |
| `Difference_pct` | `Share_pct` minus `Others_pct`, in percentage points: the effect size. |
| `p`, `q` | The permutation p-value and its Benjamini-Hochberg q-value. The smallest possible p is 1 / 20,001. |
| `p<0.05`, `Bonferroni`, `Discovery` | Whether the square passes each threshold; `Discovery` is q < 0.05. |

To check the q-values against SciPy's own Benjamini-Hochberg, start `python` in the folder and paste:

% check: run
```python
import numpy as np
import pandas as pd
from scipy import stats

table = pd.read_csv("rc1_class_pair_tests.csv")
print(np.allclose(table["q"], stats.false_discovery_control(table["p"], method="bh")))
print(table[table["Discovery"]].sort_values("Difference_pct").head(3)[["PreClass", "PostClass", "Difference_pct", "q"]])
```

## Use it in a study

1. **Decide the family before you look.** The m in 0.05 × i / m is every square you would have reported. If you
   scan the whole matrix and then test the three squares that caught your eye, the family is still the whole
   matrix.
2. **Report the q-values with the effect sizes.** A discovery with a 1-point difference is real and small; say so.
3. **Treat the comparison group with care.** Each square compares a class with all other presynaptic cells. When
   one class sends almost everything to a partner (`yAC Ai` to `RodBC`), every other row looks depleted for that
   partner. The CBa, CBb3, CBb3n and CBb5 rows reach p < 0.05 against `RodBC` this way, though none of their cells
   synapse onto it. Read a depletion beside the row that causes it.
4. **Check the linked share first.** A square can only show what was linked. The coverage table of
   [Build a class-by-class connectivity matrix](../tutorials/build-a-connectivity-matrix.md) says which rows rest
   on few linked synapses, and [Check that a class is complete](check-that-a-class-is-complete-before-population-statistics.md)
   which classes are complete enough to pool.
5. **Record the date, the options and the number of tests**
   ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Limits

- **The FDR holds on average.** At q < 0.05 a list of 53 discoveries holds on average at most about 3 false
  ones; the procedure does not say which.
- **Dependent tests.** Squares in one row share cells, and shares in one row add to 100 %. Benjamini-Hochberg is
  proven for independent tests and for positively dependent ones, and is close for most real matrices; the
  shuffled-label runs check it on this one. For a guarantee under any dependence, use
  `stats.false_discovery_control(p, method="by")` (Benjamini-Yekutieli), which is stricter: 26 discoveries on RC1 on 2026-12-07.
- **The labels are the annotators'.** `AC`, `GC` and `CB` are broad labels on cells nobody typed further, and they
  are tested as classes like the others ([Which labels to trust](../explanation/which-labels-to-trust.md)).
- **Unlinked synapses are missing.** The test is on linked synapses only; a class whose outputs are mostly unlinked
  is tested on the partners someone chose to trace.
- **One volume.** Every cell is from one retina; a discovery is a fact about RC1, not yet about the species.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'connectivity_matrix'` | A helper script is not in the folder | Download all four scripts into one folder (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs it | Install the packages (step 1), or run without `--figure` |
| Fewer rows than you expected | `--min-links` or `--min-cells` too high for small classes | Lower them, and read `PreCells` before trusting a row |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |
