---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/class_stats.py
  - connectomes-docs:media/scripts/morphometrics.py
  - connectomes-docs:media/scripts/compare_cell_class.py
  - connectomes-docs:media/scripts/synapse_density.py
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (every cell labelled CBb5, CBb6, CBb4 and CBb4w: Locations, LocationLinks, StructureSpatialCaches; INL-IPL and IPL-GCL boundary markers; 2026-12-06)"
---

# Compare two cell classes statistically

Test whether two RC1 cell classes differ in a per-cell measure, with each cell as one sample: a permutation test,
an effect size with a confidence interval, and a correction when you test several measures. The example compares
the axon terminals of ON cone bipolar classes `CBb5` and `CBb6`. No account and no Viking.

The test answers "do the cells of class A differ from the cells of class B?". It does not count synapses or
branches as samples: [Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)
explains why, and how incomplete tracing biases the per-cell numbers before any test sees them.

## 1. Measure both classes

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`class_stats.py <../../media/scripts/class_stats.py>`,
   {download}`morphometrics.py <../../media/scripts/morphometrics.py>`,
   {download}`cable_distance.py <../../media/scripts/cable_distance.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.
3. Measure the axon terminal (the part of each cell in the {term}`IPL`) of every cell of the two classes, as in
   [Measure morphometrics across a class](measure-morphometrics-across-a-class.md). Each run takes a few minutes:

   % check: run
   ```console
   python morphometrics.py --label CBb5 --depth-range 0 1.2 --out .
   python morphometrics.py --label CBb6 --depth-range 0 1.2 --out .
   ```

## 2. Decide which cells go in

Write the rule down **before** you look at the comparison, from evidence about the tracing, not from the measure
you test. Here: at least 100 µm of traced cable in the IPL, which leaves out fragments. `class_stats.py` applies it
with `--min-cable` and prints how many cells each class kept. For other rules (a review tag, a soma in the volume,
a part of the volume), filter the tables in Python and call `compare` yourself (step 5).

## 3. Run the comparison

% check: run
```console
python class_stats.py rc1_CBb5_morphometrics.csv rc1_CBb6_morphometrics.csv --measure FieldDiameter_um --measure Cable_um --measure BranchPoints --min-cable 100 --figure
```

It prints one column per measure and writes `rc1_CBb5_vs_CBb6_stats.csv` and `rc1_CBb5_vs_CBb6_stats.png`:

| Row | Means |
|---|---|
| `CBb5 cells`, `CBb6 cells` | Cells with a value, after the rule. This is the sample size. |
| `median`, `IQR` | Each class's median and interquartile range (25th to 75th percentile). |
| `Median difference`, `Difference 95% CI` | A's median minus B's, and its 95 % bootstrap interval (cells resampled within each class). |
| `Cliff's delta`, `Delta 95% CI` | How often a cell of A exceeds a cell of B, minus how often it falls below, over every pair: from -1 to 1, 0 for no difference. |
| `p (permutation)` | Two-sided p-value of the difference in medians (below). |
| `p (Holm)` | The same, corrected for testing several measures at once. |

```{figure} ../_static/figures/class-stats/rc1_CBb5_vs_CBb6_stats.png
:alt: A dot plot with two columns, CBb5 (24 cells, blue circles) and CBb6 (15 cells, orange squares), of axon terminal field diameter in micrometres on a vertical axis from 0 to about 55. CBb5 values spread from about 15 to 54 with a black median bar near 37; CBb6 values spread from about 22 to 41 with a median bar near 34. The two clouds overlap over most of their range. The title reads: Cliff's delta 0.32 (-0.04 to 0.64), p = 0.25.
:width: 70%

Axon terminal field diameter of RC1 `CBb5` and `CBb6` cells with at least 100 µm of cable in the IPL, one point
per cell, from `class_stats.py ... --figure` on the tables `morphometrics.py --depth-range 0 1.2` wrote (RC1 OData,
2026-12-06).
```

## 4. Read the result

Read the effect size and its interval first, the p-value last.

- **Field diameter**: the medians differ by a few µm, Cliff's delta is about 0.3, and its interval includes 0. These
  cells give no clear evidence that the two classes' terminal fields differ in size, and the interval says how large
  a difference they cannot rule out.
- **Cable**: CBb5 terminals carry more traced cable (Cliff's delta about 0.5, interval above 0), and the
  uncorrected p-value is below 0.05; after the Holm correction for three measures it is not (0.053 on 2026-12-08,
  just above the line, so read it as "unclear", not as "no difference"). Before reading biology into it, ask whether
  one class was simply traced further: cable is the measure most exposed to tracing extent
  ([Compare the cells of one class](../tutorials/compare-cells-of-one-class.md) shows how to check).
- **Branch points**: no clear difference.

Your numbers may differ a little from these: annotators keep tracing, and the tables are read live.

### What the test does

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/class_stats.py
:language: python
:start-after: "# [effect]"
:end-before: "# [/effect]"
```

The permutation test shuffles the class labels over the cells many times and asks how often a random split gives a
difference in medians as large as the real one. It assumes only that, if the classes did not differ, any cell
could have carried either label. It needs no normal distribution, which matters for the skewed, bounded measures
morphology gives (counts, areas) and for the 10 to 30 cells a class usually has in one volume. The seed is fixed,
so the same tables give the same numbers (the p-value counts the observed split as one of the relabellings, so it
is never 0: Phipson and Smyth 2010).

The test is of "the two classes have the same distribution", and it uses the difference in medians as the measure
of how far apart they are. Two classes with the same median but a different spread can still give a small p-value,
so look at the dot plot, not only at the p-value. The bootstrap intervals resample the cells you have; with fewer than
about 15 cells per class they are rough. A cell that is not in the table (not traced, not labelled yet) is not in
either.

Cliff's delta is a rank-based effect size: 0.32 means that, over all pairs of one CBb5 and one CBb6 cell, the CBb5
cell is the larger in 32 percentage points more pairs than it is the smaller (for example larger in 64 %, smaller
in 32 %, tied in 4 %). It does not change if you transform the measure (area instead of diameter), and one
extreme cell cannot dominate it.

## 5. Compare another measure or another table

`compare` takes any two tables with one row per cell. Normalising by cable takes out part of the tracing extent;
start `python` in the folder and paste:

% check: run
```python
import pandas as pd
from class_stats import compare
a = pd.read_csv("rc1_CBb5_morphometrics.csv")
b = pd.read_csv("rc1_CBb6_morphometrics.csv")
a, b = a[a["Cable_um"] >= 100].copy(), b[b["Cable_um"] >= 100].copy()
for table in (a, b):
    table["BranchPointsPer100um"] = 100 * table["BranchPoints"] / table["Cable_um"]
print(compare(a, b, ["BranchPointsPer100um"], ("CBb5", "CBb6")).T)
```

The branch point density of the two classes is close, which fits the cable difference being one of extent more
than of branching.

The same works for the per-cell table of [Measure synapse density along a cell](measure-synapse-density-along-a-cell.md)
(`synapse_density.py --label <class>`): keep one scope (`Scope == "all"` or `"trimmed"`) so each cell is one row,
then compare a column such as `Ribbon Synapse /um`.

## Traps

- **Testing the rule that made the labels.** Annotators assign labels from what they see. RC1's `CBb4w` and `CBb4`
  differ clearly in terminal field diameter, but if the wide field is how a cell came to be labelled `CBb4w`, the
  test confirms the labelling rule, not a biological difference. To ask whether two labels are distinct types, test
  a measure the labels were not based on: depth in the IPL, partners, synapse density. See
  [Which labels to trust](../explanation/which-labels-to-trust.md).
- **Synapses or branches as samples.** Pooling every synapse of a class and testing them treats hundreds of
  dependent values as independent, and the p-value comes out far too small. One value per cell.
- **Choosing cells after seeing the result.** A rule picked because it gives a clear difference makes the p-value
  meaningless. Fix the rule first, report it and the cells it dropped.
- **Many measures, one story.** Test only the measures you planned, and report all of them with the Holm-corrected
  p-values. Measures from one skeleton are correlated, so the correction is on the safe side.
- **Small classes.** With fewer than about 8 cells per class the intervals are wide and the smallest possible
  p-value is large. Report the per-cell values and the interval, and say that the sample is small.
- **Cells chosen by how well they were traced.** The rule in step 2 keeps cells with at least 100 µm of cable. If
  one class was traced further, cable, branch points and field diameter rise with tracing, whatever the biology.
  What a significant difference would mean for the circuit (a class that spreads wider, or a different number of
  inputs) is a hypothesis to test with the synapses and partners of those cells, not something the size of a terminal
  shows. A non-significant one cannot show the classes are the same.
- **One volume.** Every cell comes from one piece of one retina. A difference between classes in RC1 is a
  difference in that tissue; it says nothing about variation between animals.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ValueError: <measure>: 1 and 15 cells; need at least 2 per class` | The rule left too few cells in a class | Check the rule and the class labels; a class this small cannot be tested |
| `KeyError: 'Cable_um'` with `--min-cable` | The table has no `Cable_um` column | Filter the table yourself and call `compare` (step 5) |
| `KeyError: '<measure>'` | The column name is wrong | Use a column name exactly as in the CSV header |
| `ModuleNotFoundError: No module named 'cable_distance'` | A shared script is not in the folder | Download all seven scripts into one folder (step 1) |

## References

- Permutation p-values and why they are never 0: Phipson B, Smyth GK (2010) *Stat Appl Genet Mol Biol* 9: Article 39,
  PMID 21044043, [doi:10.2202/1544-6115.1585](https://doi.org/10.2202/1544-6115.1585).
- Cliff's delta: Cliff N (1993) Dominance statistics: ordinal analyses to answer ordinal questions. *Psychol Bull*
  114: 494-509, [doi:10.1037/0033-2909.114.3.494](https://doi.org/10.1037/0033-2909.114.3.494). Not in PubMed.
- The bootstrap: Efron B (1979) *Ann Stat* 7: 1-26,
  [doi:10.1214/aos/1176344552](https://doi.org/10.1214/aos/1176344552). Not in PubMed.
- Holm's step-down correction, valid whatever the correlation between the measures: Holm S (1979) A simple
  sequentially rejective multiple test procedure. *Scand J Stat* 6: 65-70 (no DOI;
  [JSTOR 4615733](https://www.jstor.org/stable/4615733)). Not in PubMed.
