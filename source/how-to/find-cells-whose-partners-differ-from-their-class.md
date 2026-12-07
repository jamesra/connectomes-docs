---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/partner_outliers.py
  - connectomes-docs:media/scripts/class_pair_tests.py (benjamini_hochberg, ALPHA, MIN_ROW_CELLS)
  - connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links, class_order, NO_LABEL, OTHER)
  - connectomes-docs:media/scripts/partner_classes.py (structure_types)
  - connectomes-docs:media/scripts/compare_cell_class.py (get_all)
  - "numpy 2: numpy.random.Generator.multivariate_hypergeometric"
  - "Benjamini Y, Hochberg Y (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. J R Stat Soc B 57(1): 289-300."
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes; Structures(391); 2026-12-07)"
---

# Find cells whose partners differ from their class

Compare each RC1 cell's partner classes with those of the other cells of its class, test whether the difference is
more than its class's own spread, and list the outliers to check: a contact on the wrong cell, a partner with the
wrong label, or a cell that belongs to another class. The script reads RC1's public OData service; no account and
no Viking.

Class-level analyses ([Test many class pairs at once](test-many-class-pairs-at-once.md),
[Find the partner classes of a cell class](find-the-partner-classes-of-a-cell-class.md)) average over a class. One
mislabelled cell, or one cell whose synapses were linked to the wrong partner, moves that average without showing
up. This page turns the question round: which single cells do not look like their class? For one unlabelled cell
against candidate classes, use [Match an unlabelled cell to a class](match-an-unlabelled-cell-to-a-class.md)
instead.

## What the script measures

1. **A partner profile per cell.** For every labelled cell with at least 10 linked contacts onto labelled cells,
   the share of those contacts in each kind and partner class: `out > RodBC` for its synapses onto rod bipolar
   cells, `in < RodBC` for synapses it receives from them, `gj = GAC Aii` for gap junctions with AII cells.
   Contacts with cells that have no label, or a label fewer than 15 cells carry, are left out, as in the
   [connectivity matrix](../tutorials/build-a-connectivity-matrix.md).
2. **A distance from its class.** The total variation distance between the cell's profile and the mean profile of
   the other cells of its class: half the sum of the absolute differences of the shares. 0 means the same shares,
   1 means no partner class in common.
3. **A test against the class's own spread.** A cell with 10 links lies far from any mean by chance, and some
   classes vary more than others. So the reference is the class itself: for every other cell of the class, draw as
   many of its linked contacts as the tested cell has, and measure their distance from the class mean without
   either cell. The p-value is the share of those draws at least as far as the tested cell.

   % check: skip shown for reading; the same code runs from the downloaded script
   ```{literalinclude} ../../media/scripts/partner_outliers.py
   :language: python
   :start-after: "# [test]"
   :end-before: "# [/test]"
   ```

4. **Many cells, one false discovery rate.** Every cell is a test, so the Benjamini-Hochberg q-values of
   [Test many class pairs at once](test-many-class-pairs-at-once.md) decide which cells are
   outliers (q < 0.05). Only classes with at least 5 tested cells are tested.

The script also names each cell's **nearest class**: the class whose mean profile is closest to the cell's,
counting its own class without it.

## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`partner_outliers.py <../../media/scripts/partner_outliers.py>`,
   {download}`class_pair_tests.py <../../media/scripts/class_pair_tests.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Screen every cell, and look closer at one:

   % check: run
   ```console
   python partner_outliers.py --cell 391 --out . --figure
   ```

   It takes about a minute. It prints how many cells were tested, how many pass each threshold, the outliers, and
   cell 391's profile against its class. It writes `rc1_partner_outliers.csv` (one row per cell tested),
   `rc1_cell391_partner_profile.csv` and `rc1_partner_outliers.png`. Leave out `--cell` to screen only.

`--min-links` changes the 10-link rule and `--min-cells` the 15 cells a label needs to be a class of its own.

## Read the screen

```{figure} ../_static/figures/partner-outliers/rc1_partner_outliers.png
:alt: A strip plot with one row per RC1 class, 15 rows from AC at the top to yAC Ai at the bottom, each with the number of cells tested. Each cell is a hollow blue circle placed by its distance from the rest of its class, from 0 to 1. The bipolar classes and yAC Ai lie mostly between 0.1 and 0.5; the broad labels AC, GC, GAC and yAC lie between 0.45 and 0.95. One orange diamond, the only outlier, lies at 0.96 in the yAC row.
:width: 90%

Each tested cell's distance from the partner profile of the rest of its class, with the outliers at q < 0.05,
from `partner_outliers.py --figure` (RC1 OData, 2026-12-07).
```

What RC1 gave (2026-12-07): 433 cells in 15 classes; 18 cells at p < 0.05 (about 22 would by chance alone) and 1
outlier at q < 0.05.

- **The spread of a row says how coherent a label is.** Typed classes (`RodBC`, `yAC Ai`, the `CBb…` classes) sit
  close to their mean. The broad labels `AC`, `GC`, `GAC` and `yAC` sit far from theirs: they hold cells of many
  types, so their mean describes none of them. In those rows a large distance is the norm, and the test, which
  measures each cell against its own class's spread, rarely flags one.
- **Few outliers is the usual result.** The test is strict: the reference draws carry both the class's real
  variation and the noise of a small sample. A cell that passes is far from its class by any standard. The cells
  at p < 0.05 but q ≥ 0.05 are worth a look when you check a class, not a finding.
- **The nearest class is a hint, not a vote.** 124 cells are nearer another class's mean than their own: 90 of
  them carry the broad labels, and 14 are `CBa` and `CBa2` cells nearer each other's class. Classes that share most
  of their partners, such as the ON cone bipolar classes, swap nearest classes easily. Read it beside the distance:
  a cell near a typed class and far from its own broad one is a candidate for typing.

`rc1_partner_outliers.csv`, sorted by q:

| Column | Means |
|---|---|
| `Cell`, `Class`, `ClassCells` | The cell, its label and how many cells of that label were tested. |
| `Links` | The cell's linked contacts onto labelled cells: the sample its profile rests on. |
| `Distance` | Its distance from the mean of the rest of its class, 0 to 1. |
| `p`, `q`, `Outlier` | The test against the class's spread, its Benjamini-Hochberg q-value, and q < 0.05. |
| `LargestDifference`, `Cell_pct`, `Class_pct` | The kind and partner class where the cell differs most, its share there and the class's. |
| `NearestClass`, `NearestDistance` | The class whose mean profile is closest, and how close. |

## Read one cell

The outlier on 2026-12-07 was cell 391, labelled `yAC`:

| Partner | Cell 391 | Other `yAC` cells | 10th-90th percentile |
|---|---|---|---|
| `out > RodBC` | 62.5 % | 3.6 % | 0-10 % |
| `in < RodBC` | 37.5 % | 0.4 % | 0-0 % |
| `out > CBb3n` | 0 % | 9.9 % | 0-40.5 % |

Its 16 linked contacts are all with rod bipolar cells, both ways: the reciprocal pattern of an AI amacrine cell,
and its nearest class is `yAC Ai` (distance 0.20, against 0.96 from `yAC`). That is a classification question for
whoever owns the cell, not a correction to make from a table. `rc1_cell391_partner_profile.csv` lists every
partner, with `Rank_pct`, the share of the class's cells with a smaller share than this cell.

To list the cells worth a look (p < 0.05, or nearer another class than their own), best-sampled first, start
`python` in the folder and paste:

% check: run
```python
import pandas as pd

cells = pd.read_csv("rc1_partner_outliers.csv")
odd = cells[(cells["p"] < 0.05) | (cells["NearestClass"] != cells["Class"])]
print(odd.sort_values("Links", ascending=False).head(10)[["Cell", "Class", "Links", "Distance", "q", "NearestClass"]])
```

## Check an outlier

An outlier says the cell's linked partners are unusual for its label. Work through the causes, cheapest first, and
record what you find on the cell ([Label, tag and note a structure](label-tag-and-note-a-structure.md)):

1. **Few links.** Read `Links`. A cell with 10 to 20 links can be an outlier from one traced branch; the test allows
   for sample size, but not for *which* branch was traced. Compare its tracing with its class
   ([Compare the cells of one class](../tutorials/compare-cells-of-one-class.md)).
2. **A contact on the wrong cell.** Check that the contacts behind `LargestDifference` sit on the cell's cable:
   [Check that a cell's synapses and gap junctions lie on its cable](check-that-a-cells-synapses-and-gap-junctions-lie-on-its-cable.md).
3. **A wrong link or a wrong partner label.** Open the partners in Viking ([Find a cell](find-a-cell.md)), check the
   links and the partners' labels ([Fix a synapse half on the wrong cell or type](fix-a-synapse-half-on-the-wrong-cell-or-type.md),
   [Check that both halves of a gap junction agree](check-that-both-halves-of-a-gap-junction-agree.md)).
4. **The cell's own label.** If the contacts are right, test the cell against its nearest class with stratification
   and CMP as well as partners: [Match an unlabelled cell to a class](match-an-unlabelled-cell-to-a-class.md).
   Partners alone are not enough to relabel a cell, and using them to define a class and then to test it is
   circular ([Clustering cells into types, and why it can be circular](../explanation/clustering-cells-into-types-and-circularity.md)).
5. **A real variant.** If all of that holds, the cell is a real exception, and worth reporting as one.

Rerun the screen after a fix; record the date and the options with your results
([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Limits

- **Linked contacts only.** A cell whose contacts are mostly unlinked is judged on the few someone linked.
- **The class mean includes its own errors.** Several mislabelled cells in one label pull its mean toward them and
  hide each other. Broad labels hide most.
- **Unlabelled partners are left out.** A cell whose partners are mostly unlabelled has few links here, and is not
  tested below 10.
- **Different, not wrong.** The test finds cells unlike their class; it cannot say whether the cell, its partners
  or the label is at fault.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `cell <ID> has fewer than 10 linked contacts onto labelled cells, or no label of a class with at least 15 cells` | The cell is not in the screen | Lower `--min-links` or `--min-cells`, or use [Match an unlabelled cell to a class](match-an-unlabelled-cell-to-a-class.md) |
| `ModuleNotFoundError: No module named 'class_pair_tests'` | A helper script is not in the folder | Download all five scripts into one folder (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs it | Install the packages (step 1), or run without `--figure` |
| A class you expected is missing from the screen | Fewer than 5 of its cells have 10 linked contacts onto labelled cells | Lower `--min-links`, and read `Links` before trusting a cell |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |
