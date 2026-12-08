---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/class_sample_size.py
  - connectomes-docs:media/scripts/annotator_mixed_model.py (contact_sizes, class_models)
  - connectomes-docs:media/scripts/synapse_length_agreement.py (contact_lines)
  - connectomes-docs:media/scripts/compare_cell_class.py (anonymous_annotators, percent)
  - connectomes-docs:media/scripts/class_stats.py (permutation_p)
  - "scipy 1.18: scipy.stats.ttest_ind (equal_var=False, axis)"
  - "statsmodels 0.15: statsmodels.formula.api.mixedlm (vc_formula, REML)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; every Structure of the five contact types with its cell; every cell's Label; every Location with TypeCode 3 or 5 with its Radius and Username; 2026-12-07)"
---

# Estimate how many cells you need to compare two classes

Estimate, before you trace or choose cells, how many cells per class a comparison of two classes needs to find a
difference of a given size, by simulating studies with the variance RC1's cells and annotators really show. The
example plans a comparison of ribbon synapse length between ON cone bipolar classes `CBb5` and `CBb6`. The script
reads RC1's public OData service; no account and no Viking. It shows annotators only as anonymous ids.

The power of a study is the share of studies that would find a true difference at p < 0.05. A study with too few
cells usually misses a real difference, and a miss says little: "no significant difference" from 5 cells per class
is not evidence that the classes are alike. Tracing a cell takes days, so decide the number before you start.

This page plans the one-value-per-cell comparison of
[Compare two cell classes statistically](compare-two-cell-classes-statistically.md), and shows what the annotator
term of [Put annotator variance into class comparisons](put-annotator-variance-into-class-comparisons.md) changes.

## What the script simulates

`class_sample_size.py` fits that page's crossed mixed model (cell and annotator as random effects, on the log of each
contact's longest line) to every ribbon synapse of `CBb5` and `CBb6`, and takes three variances from it:

| Variance | Means |
|---|---|
| `cell` | How much cells of one class differ from each other |
| `annotator` | How much the contacts one annotator drew differ from another annotator's |
| `residual` | How much contacts of one cell, drawn by one annotator, differ from each other |

It then simulates 2,000 studies for each true difference (10, 15, 20 and 30 % of length) and each number of cells
per class from 3 to 50. Each simulated cell copies a real RC1 cell of the two classes: its number of contacts and the
share each annotator drew. Each annotator's effect is drawn once per study and shared by every cell that annotator
worked on, as in the volume. Each study is tested with one value per cell (the cell's mean log length) and Welch's
t-test.

| Scenario | What it assumes |
|---|---|
| `annotators as in RC1` | Cells, annotators and contacts as the fit found them |
| `annotator part removed` | No annotator variance: the best an analysis that models the annotator could do |
| `one annotator per class` | One annotator drew every cell of class a, another every cell of class b; run with no true difference, it gives the false-positive rate |

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/class_sample_size.py
:language: python
:start-after: "# [simulate]"
:end-before: "# [/simulate]"
```

## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas scipy statsmodels matplotlib
   ```

2. Download {download}`class_sample_size.py <../../media/scripts/class_sample_size.py>`,
   {download}`annotator_mixed_model.py <../../media/scripts/annotator_mixed_model.py>`,
   {download}`synapse_length_agreement.py <../../media/scripts/synapse_length_agreement.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it:

   % check: run
   ```console
   python class_sample_size.py --a CBb5 --b CBb6 --type "Ribbon Synapse" --out . --figure
   ```

   It takes about a minute, most of it reading every contact line in RC1. It prints the three variances, the cells
   per class each scenario needs for 80 % power, and the false-positive rates. It writes
   `rc1_CBb5_vs_CBb6_Ribbon_Synapse_power.csv` (one row per scenario, difference and number of cells),
   `rc1_CBb5_vs_CBb6_Ribbon_Synapse_cells_needed.csv` and `rc1_CBb5_vs_CBb6_Ribbon_Synapse_power.png`.

Any two labels and any contact type in `compare_cell_class.CONTACTS` work, as on the annotator page. Pick two classes
whose contacts are drawn like the ones you will study: the variances come from them.

## Read the result

```{figure} ../_static/figures/class-sample-size/rc1_CBb5_vs_CBb6_Ribbon_Synapse_power.png
:alt: Two panels, one above the other, against cells per class on a log axis. Top, statistical power for four true differences, each as a solid line (annotators as in RC1) and a dotted line (annotator part removed), with a dashed line at 0.8; power rises with cells and dotted lines lie above solid ones. Bottom, false positives with no true difference: near the dashed line for RC1 annotators, much higher for one annotator per class. Numbers in the text version below.
:width: 90%

Power to find a true difference in ribbon synapse length between two classes (top) and false positives with no true
difference (bottom), by cells per class, with the variances of RC1's `CBb5` and `CBb6` ribbon synapses, from
`class_sample_size.py --a CBb5 --b CBb6 --figure` (RC1 OData, 2026-12-07).
```

Text version: Two panels, one above the other. Top, power on a vertical axis from 0 to 1 against cells per class on a log axis from 3 to 50, with a dashed line at 0.8. Four true differences, 10, 15, 20 and 30 percent, each as a solid line for annotators as in RC1 and a dotted line for the annotator part removed. Every dotted line lies above its solid line. Solid lines reach 0.8 at about 15 cells for 30 percent, 25 for 20 percent, 50 for 15 percent, and the 10 percent line stays below 0.6 at 50 cells. Dotted lines reach 0.8 at about 8, 12, 20 and 40 cells. Bottom, false positives with no true difference against cells per class: the line for annotators as in RC1 stays near the dashed line at 0.05; the line for one annotator per class starts at 0.4 with 3 cells and rises to almost 0.9 at 40 and 50 cells.

What RC1 gave (2026-12-07): 5,419 ribbon synapses on 42 cells, by 23 annotators. Variances of the log length: cell
0.018, annotator 0.081, residual 0.18. As typical factors, that is about 14 % between cells, 33 % between annotators
and 53 % between contacts.

| Cells per class for 80 % power | 10 % | 15 % | 20 % | 30 % |
|---|---|---|---|---|
| Annotators as in RC1 | more than 50 | 50 | 25 | 15 |
| Annotator part removed | 40 | 20 | 12 | 8 |

- **The contacts per cell hardly matter.** A cell has over a hundred ribbons on average, so the residual variance shrinks to
  almost nothing in the cell's mean. What is left is the cells and the annotators. More contacts per cell do not
  replace more cells.
- **The annotators set most of the sample size.** In RC1 the annotator variance is four to five times the
  cell variance, and on the median cell one annotator drew about 60 % of the contacts, so the annotator effects do
  not average out within a cell. Without the annotator part, a study needs about half
  the cells. That is what fitting the annotator term can gain, at best, when both classes were drawn by the same mix
  of annotators.
- **A class drawn by one annotator breaks the test.** With no true difference, the one-value-per-cell test finds a
  difference in 40 % of studies with 3 cells per class and in almost 90 % with 40. More cells make it worse: the
  annotator difference does not average out, so the test grows surer of it. With the annotators mixed as in RC1, the
  false-positive rate stays at about 5 %.
- **RC1's `CBb5` and `CBb6` already have 25 and 17 cells with ribbon lines.** That is enough for a difference of
  about 20 % with 80 % power, not for 10 %.

The simulation uses Welch's t-test for speed. `class_stats.py` tests the difference in medians by permutation, which
is a little less powerful on these data: at 15 cells per class and a 20 % difference, 50 % of studies against the
t-test's 57 % (300 studies). Plan a few cells more if you will use it.

## Plan for your own measure

`simulate()` takes any three variances and any list of templates. For a measure with one value per cell, such as a
field diameter from [Measure morphometrics across a class](measure-morphometrics-across-a-class.md), use the
variance of its log between cells of one class and one template with one value. Start `python` in the folder and
paste:

% check: run
```python
import pandas as pd
from class_sample_size import simulate

variances = {"cell": 0.25 ** 2, "annotator": 0.0, "residual": 0.0}
one_value_per_cell = [pd.Series({"A01": 1})]
power = simulate(variances, one_value_per_cell, differences=(10, 20, 30))
mine = power[power["Scenario"] == "annotator part removed"]
print(mine.pivot(index="Cells", columns="Difference_pct", values="Power"))
```

With a standard deviation of 0.25 on the log (cells differ by about 28 %), 80 % power needs about 30 cells per class
for a 20 % difference and 15 for 30 %. With no annotator variance the first two scenarios are the same; read one.
Take the standard deviation from cells you trust
([Check that a class is complete](check-that-a-class-is-complete-before-population-statistics.md)), on the log of
the measure, within one class.

## Use it in a plan

1. **Name the smallest difference that matters** for your question, before you look at any data. The power is for
   that difference.
2. **Read the cells needed** in the scenario that matches how the cells will be drawn. If you cannot trace that many,
   say in the paper what difference your study could have found.
3. **Mix the annotators.** Have the same annotators trace cells of both classes, and never let one person trace one
   class. Record who traced which cell.
4. **Fit the annotator term** ([Put annotator variance into class comparisons](put-annotator-variance-into-class-comparisons.md))
   when the annotators are mixed; it can halve the cells needed.
5. **Report** the planned difference, the power, the variances and where they came from, and the date of the query
   ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Limits

- **Variances from two classes.** The variances come from `CBb5` and `CBb6` ribbon synapses. Other classes, other
  contact types and other measures vary differently; rerun the script on classes like yours.
- **The annotator variance is uncertain.** A handful of annotators drew most contacts, so the annotator variance is
  estimated from few levels. It also holds which contacts each annotator chose to draw, not only how they draw
  ([Put annotator variance into class comparisons](put-annotator-variance-into-class-comparisons.md) explains). The
  one-annotator-per-class scenario is a worst case.
- **The removed scenario is a bound.** A real mixed model estimates the annotator effects from the data and
  removes them less than fully.
- **Tracing extent is not simulated.** Cells traced to different extents differ for reasons the model does not hold
  ([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)).
- **One volume.** The variances are between cells of one retina. A study across animals needs the variance between
  animals too, which one volume cannot give.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'statsmodels'` | statsmodels is not installed | Install the packages (step 1) |
| `ModuleNotFoundError: No module named 'annotator_mixed_model'` | A helper script is not in the folder | Download all four scripts into one folder (step 2) |
| `need at least 2 cells with Ribbon Synapse lines in each of CBb5 and CBb7` | The label or the type has no contacts drawn as lines | Check the label's spelling and the contact type |
| `<NA>` in the cells-needed table | No number of cells up to 50 reached 80 % power | The difference is too small for this design; read the power table for what 50 cells give |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |
