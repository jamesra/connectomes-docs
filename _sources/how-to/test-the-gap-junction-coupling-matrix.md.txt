---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/gap_junction_pair_tests.py
  - connectomes-docs:media/scripts/class_pair_tests.py (test_pairs, permutation_test, benjamini_hochberg, shuffled_runs)
  - connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links, class_order, GAP, NO_LABEL, OTHER)
  - connectomes-docs:media/scripts/partner_classes.py (structure_types)
  - connectomes-docs:media/scripts/compare_cell_class.py (get_all)
  - "scipy 1.18: scipy.stats.false_discovery_control (methods 'bh' and 'by')"
  - "Benjamini Y, Hochberg Y (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. J R Stat Soc B 57(1): 289-300."
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes; 2026-12-07)"
---

# Test the gap-junction coupling matrix

Test every square of RC1's {term}`gap junction` matrix for a real coupling preference, read from both classes of
each pair, with each cell as one sample and the false discovery rate controlled by the Benjamini-Hochberg
procedure. The script reads RC1's public OData service; no account and no Viking.

This is the gap-junction version of [Test many class pairs at once](test-many-class-pairs-at-once.md). Read that
page first: the shuffle test, the q-values and how to use them in a study are the same, and are not repeated here.
This page covers what changes when the contact has no direction.

## What is different for gap junctions

A synapse has a presynaptic and a postsynaptic cell, so its matrix has rows and columns of different meaning. A gap
junction joins two cells as equals: in Viking each cell carries its own gap-junction structure, and a
{term}`structure link` joins the two ([Annotation data model](../explanation/annotation-data-model.md)). So:

- **Each link counts for both cells.** A linked gap junction between an AII amacrine cell and an ON cone bipolar
  cell is one of the AII cell's gap junctions with `CBb…` and one of the bipolar cell's gap junctions with
  `GAC Aii`. The matrix of link counts is symmetric.
- **The test is not symmetric.** Square (A, B) asks whether A's cells put a larger or smaller share of their gap
  junctions on B than all other coupled cells do, with A's cells as the samples. Square (B, A) asks the same of
  B's cells. The two can disagree: B may be most of A's coupling while A is a small part of B's.
- **Both squares are in the family.** Every square tested, in either direction, counts in the m of the
  Benjamini-Hochberg line. The script then puts the two sides of each pair next to each other.
- **The diagonal is coupling within a class** (AII to AII, CBb5 to CBb5), tested once. It holds links between two
  cells of the class only: a gap junction linked to one on its own cell (a self link, such as a {term}`keyhole`) is
  left out, so it never adds to the diagonal.

The script reuses `class_pair_tests.py`: only the shares change. Each link is turned into one row per cell:

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/gap_junction_pair_tests.py
:language: python
:start-after: "# [shares]"
:end-before: "# [/shares]"
```

The rules are those of the synapse test: a cell needs 5 linked gap junctions onto labelled cells, a class needs 5
such cells to get a row, and partners with no label or a rare one are left out of the counts and the totals.

## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas scipy matplotlib
   ```

2. Download {download}`gap_junction_pair_tests.py <../../media/scripts/gap_junction_pair_tests.py>`,
   {download}`class_pair_tests.py <../../media/scripts/class_pair_tests.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it:

   % check: run
   ```console
   python gap_junction_pair_tests.py --out . --figure
   ```

   It takes under a minute. It prints how many squares pass each threshold, what the same test gives on shuffled
   labels, the discoveries, and the class pairs with a discovery read from both sides. It writes
   `rc1_gj_pair_tests.csv` (one row per square), `rc1_gj_pair_tests_both.csv` (one row per class pair) and
   `rc1_gj_pair_tests.png`.

`--min-links` changes the 5-gap-junction rule and `--min-cells` the 15 cells a label needs to be a class of its own.

## Read the result

```{figure} ../_static/figures/gap-junction-pair-tests/rc1_gj_pair_tests.png
:alt: A grid with 8 RC1 classes as rows and 15 partner classes as columns. Each square is orange where the row class has more of its gap junctions with the column class than all other coupled cells do, purple where less, from minus 70 to plus 70 percentage points; black dots mark q below 0.05, crosses p below 0.05 only. The darkest orange squares are CBb3 with CBb3n and CBb6 with GAC Aii; the GAC Aii row is pale.
:width: 90%

Every tested square of RC1's gap-junction matrix, with the row class's cells as the samples, from
`gap_junction_pair_tests.py --figure` (RC1 OData, 2026-12-07).
```

Text version: the rows are CBb3, CBb3n, CBb4, CBb4w, CBb5, CBb6, GAC and GAC Aii. CBb4 with CBb4w, CBb4w with CBb4, CBb5 with CBb5 and GAC with CBb3 are also orange, with dots. The GAC Aii row is pale throughout, with dots at CBb3, CBb4 and CBb6.

What RC1 gave (2026-12-07): 203 cells with at least 5 linked gap junctions onto labelled cells, 8 classes with a
row, 120 squares tested.

| Threshold | Squares that pass |
|---|---|
| p < 0.05 for each test alone | 41 |
| Benjamini-Hochberg, q < 0.05 | 28 |
| Bonferroni, p < 0.05 / 120 | 15 |

With the class labels shuffled, 20 runs gave on average 4.8 squares at p < 0.05 (chance predicts 6) and no run had
a square at q < 0.05.

Only ON cone bipolar classes, `GAC` and `GAC Aii` have rows: in RC1 the other classes have too few cells with 5
linked gap junctions. Their columns are still tested, from the rows' side only.

- **Pairs that pass from both sides** are the strongest evidence. `CBb6` cells put 92 % of their gap junctions on
  AII cells (`GAC Aii`), against 22 % for other cells; AII cells put 9 % on `CBb6`, against 0.6 %. `CBb4` and
  `CBb4w` couple to each other from both sides, as do `CBb3` and `CBb3n`. `Both` counts avoidances too: `CBb3`
  and `GAC Aii` pass from both sides because neither couples to the other. Read the sign of `ADifference_pct` and
  `BDifference_pct`.
- **Pairs that pass from one side** are common and not a contradiction. `CBb5` cells put 45 % of their gap
  junctions on AII cells (q = 0.02); from the AII side, `CBb5` is 10 % of their coupling, not more than other
  cells give it (q = 0.38). A class that is a large share of one partner's coupling can be a small share of its own
  partners'. Report which side you tested.
- **Coupling within a class** passes for `CBb5` (44 % of their gap junctions are with other `CBb5` cells, against
  3 %) and `CBb4w`. `CBb3n` to `CBb3n` passes as a *deficit*: those cells couple to `CBb3` instead.
  Strong coupling between two labels and little within one of them is a question for the labels: are `CBb3` and
  `CBb3n` one type? ([Which labels to trust](../explanation/which-labels-to-trust.md)).
- **AII-to-AII coupling is not a discovery**, though AII cells are known to couple to each other: 31 % of their gap
  junctions are with other AII cells, against 26 % for other cells. The other cells here are mostly ON cone bipolar
  cells, and much of *their* coupling is with AII cells. The comparison group decides what a square can show; read
  a square beside its column (step 3 of "Use it in a study" in [Test many class pairs at once](test-many-class-pairs-at-once.md)).

Open `rc1_gj_pair_tests_both.csv` for every pair:

| Column | Means |
|---|---|
| `ClassA`, `ClassB` | The pair, alphabetical. The same class twice for coupling within a class. |
| `ACells`, `AShare_pct`, `ADifference_pct`, `Aq` | The square read from A: A's cells that passed the 5-link rule, their mean share with B, the difference from all other cells in percentage points, and q. Empty when A has no row. |
| `BCells` … `Bq` | The same read from B. Empty for a class with itself. |
| `Tested`, `Discoveries` | How many of the pair's squares were tested and how many have q < 0.05. |
| `Both` | Both sides are discoveries (the one square, for a class with itself). |

`rc1_gj_pair_tests.csv` has the columns of the synapse test, with `Class`, `PartnerClass` and `Cells` in place of
`PreClass`, `PostClass` and `PreCells`.

To list the pairs that pass from both sides, start `python` in the folder and paste:

% check: run
```python
import pandas as pd

pairs = pd.read_csv("rc1_gj_pair_tests_both.csv")
print(pairs[pairs["Both"]][["ClassA", "ClassB", "AShare_pct", "BShare_pct", "Aq", "Bq"]].to_string(index=False))
```

## Limits

The limits on [Test many class pairs at once](test-many-class-pairs-at-once.md) all apply. These matter more
here:

- **Linking is the bottleneck.** A gap junction counts only when someone linked it to its partner, and many are
  unlinked. Read each class's linked share in the coverage table of
  [Build a class-by-class connectivity matrix](../tutorials/build-a-connectivity-matrix.md) and per cell in
  [Map a gap-junction coupling network](map-a-gap-junction-coupling-network.md) before reading a square. A class
  whose gap junctions are mostly unlinked is tested on the partners someone chose to trace.
- **Squares are more dependent.** Each link appears in two rows, so the squares of a pair share links. The
  shuffled-label runs check the false discovery rate on this matrix; for a guarantee under any dependence use
  Benjamini-Yekutieli, `stats.false_discovery_control(p, method="by")`: 20 discoveries on RC1 on 2026-12-07.
- **A mislabelled or wrongly linked gap junction moves a share.** Before you report a pair, check the halves:
  [Check that both halves of a gap junction agree](check-that-both-halves-of-a-gap-junction-agree.md).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'class_pair_tests'` | A helper script is not in the folder | Download all five scripts into one folder (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs it | Install the packages (step 1), or run without `--figure` |
| A class you expected has no row | Fewer than 5 of its cells have 5 linked gap junctions onto labelled cells | Lower `--min-links`, and read `Cells` before trusting the row; or link more of its gap junctions |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |
