---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/class_split_test.py
  - connectomes-docs:media/scripts/partner_outliers.py (partner_profiles, MIN_LINKS)
  - connectomes-docs:media/scripts/class_pair_tests.py (benjamini_hochberg, ALPHA)
  - connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links, NO_LABEL, OTHER)
  - connectomes-docs:media/scripts/partner_classes.py (structure_types)
  - connectomes-docs:media/scripts/compare_cell_class.py (get_all)
  - connectomes-docs:source/explanation/clustering-cells-into-types-and-circularity.md
  - "Benjamini Y, Hochberg Y (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. J R Stat Soc B 57(1): 289-300."
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes; 2026-12-07)"
---

# Check whether splitting a cell class is supported

Test whether two labels that may be one cell type, such as RC1's `CBb3` and `CBb3n`, differ in their partners: hold
each cell out, ask which label's partner profile it is nearer, and compare the score with random relabellings. The
script reads RC1's public OData service; no account and no Viking. The result informs a classification; it does not
decide one.

RC1 has label pairs that look like a class and a variant of it: `CBb3` and `CBb3n`, `CBb4` and `CBb4w`. Whether
such a pair is two types or one decides how every class-level number is pooled.
[Test the gap-junction coupling matrix](test-the-gap-junction-coupling-matrix.md) found that `CBb3` and `CBb3n`
cells couple strongly to each other and little within their own label, which raises the question. This page tests
one kind of evidence, partners, and says what else a split needs. To check single cells against their class
instead, use [Find cells whose partners differ from their class](find-cells-whose-partners-differ-from-their-class.md).

## What the script tests

1. **A partner profile per cell.** For every cell labelled `--a` or `--b` with at least 10 linked contacts onto
   labelled cells, the share of those contacts in each kind and partner class (`out > GC`, `in < AC`,
   `gj = GAC Aii`), as in [Find cells whose partners differ from their class](find-cells-whose-partners-differ-from-their-class.md).
2. **The split's own labels are merged.** Partners labelled `CBb3` or `CBb3n` become one partner class,
   `CBb3|CBb3n`. Otherwise "couples to `CBb3n` cells" would be a feature, and the labels under test would describe
   their own evidence: the circle of
   [Clustering cells into types, and why it can be circular](../explanation/clustering-cells-into-types-and-circularity.md).
3. **Held-out assignment.** Each cell in turn is left out of its own label's mean profile, and assigned to the label
   whose mean is nearer (total variation distance: half the sum of the absolute differences of the shares). No cell
   helps define the mean it is judged against.

   % check: skip shown for reading; the same code runs from the downloaded script
   ```{literalinclude} ../../media/scripts/class_split_test.py
   :language: python
   :start-after: "# [held-out]"
   :end-before: "# [/held-out]"
   ```

4. **A score and its chance level.** The balanced accuracy is the mean of the two labels' shares of cells assigned
   to their own label, so 0.5 is chance whatever the labels' sizes. Its p-value is the share of 10,000 random
   relabellings of the same cells, keeping the label sizes, that score at least as high.
5. **Which partners differ.** For each partner, the two labels' mean shares, with a p-value from the same
   relabellings and a Benjamini-Hochberg q-value over all partners
   ([Test many class pairs at once](test-many-class-pairs-at-once.md)).

## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`class_split_test.py <../../media/scripts/class_split_test.py>`,
   {download}`partner_outliers.py <../../media/scripts/partner_outliers.py>`,
   {download}`class_pair_tests.py <../../media/scripts/class_pair_tests.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it with the two labels, spelled as in the matrix:

   % check: run
   ```console
   python class_split_test.py --a CBb3 --b CBb3n --out . --figure
   ```

   It takes about half a minute. It prints the score, its p-value, the score you would get without merging the
   labels, how many cells of each label are nearer their own mean, and the partners that differ most. It writes
   `rc1_CBb3_vs_CBb3n_cells.csv`, `rc1_CBb3_vs_CBb3n_partners.csv` and `rc1_CBb3_vs_CBb3n_split.png`.

`--min-links` changes the 10-link rule and `--min-cells` the 15 cells a label needs to be a class of its own.

## Read the result

```{figure} ../_static/figures/class-split-test/rc1_CBb3_vs_CBb3n_split.png
:alt: Two panels. Top, a square scatter, one point per cell: across, its distance from the mean CBb3 partner profile; up, its distance from the mean CBb3n profile; a dashed diagonal. Blue circles (CBb3) lie mostly above it, orange triangles (CBb3n) mostly below. Bottom, a grey histogram of balanced accuracy for random relabellings, with an orange vertical line far to its right.
:width: 80%

Each `CBb3` and `CBb3n` cell's held-out distance from the two labels' partner profiles (top), and the score
against random relabellings (bottom), from `class_split_test.py --a CBb3 --b CBb3n --figure` (RC1 OData, 2026-12-07).
```

Text version: both axes run from 0 to about 0.8. The 25 blue circles are the cells labelled CBb3 and the 46 orange triangles those labelled CBb3n; two circles and two triangles lie on the wrong side, close to the line. The histogram is of 10,000 random relabellings, centred on 0.5 and spread from about 0.2 to 0.75; the orange line is at 0.94, labelled p = 0.0001.

What RC1 gave (2026-12-07): 25 `CBb3` and 46 `CBb3n` cells with at least 10 linked contacts onto labelled cells.

| Measure | Value |
|---|---|
| Held-out balanced accuracy | 0.94 (23 of 25 `CBb3`, 44 of 46 `CBb3n` nearer their own label) |
| Relabellings reaching it | none of 10,000 (p = 0.0001, the smallest possible); their median was 0.51 |
| Without merging the two labels as partners (circular) | 1.00 |

The partners that differ most, as mean shares of each label's cells' linked contacts:

| Partner | `CBb3` | `CBb3n` | q |
|---|---|---|---|
| `gj = CBb3\|CBb3n` (gap junctions with either label) | 46.1 % | 25.6 % | 0.0006 |
| `gj = GAC Aii` (gap junctions with AII amacrine cells) | 0.0 % | 19.8 % | 0.0006 |
| `out > GC` (synapses onto ganglion cells) | 9.8 % | 2.5 % | 0.0006 |
| `gj = CBb4` | 3.3 % | 9.3 % | 0.008 |

- **The partners separate the labels.** Held out, almost every cell is nearer its own label's mean, far beyond
  what any relabelling gave. The clearest difference is coupling to AII amacrine cells: about a fifth of a `CBb3n`
  cell's linked contacts, and none of a `CBb3` cell's.
- **Merging matters.** Kept apart, the partner labels give a perfect score, because `CBb3` cells couple to
  `CBb3n` cells and the reverse: the feature is the label. 0.94 is the score from evidence the labels do not name.
- **The cells on the wrong side** are listed in `rc1_CBb3_vs_CBb3n_cells.csv` with `Agrees` false. On
  2026-12-07 they were cells 5278 and 5531 (`CBb3`, each with more than 170 links) and 6909 and 8040 (`CBb3n`, 26
  links each), all within 0.06 of the diagonal; 8040 is equally far from both. They are the cells to look at first ([Find cells whose partners differ from their class](find-cells-whose-partners-differ-from-their-class.md)).

The two CSV files:

| File, column | Means |
|---|---|
| `_cells.csv`: `Cell`, `Label`, `Links` | The cell, its label, and its linked contacts onto labelled cells. |
| `_cells.csv`: `To_<a>`, `To_<b>` | Held-out distance from each label's mean profile, 0 to 1. |
| `_cells.csv`: `Nearer`, `Agrees` | The nearer label, and whether it is the cell's own. |
| `_partners.csv`: `Partner`, `A_pct`, `B_pct`, `Difference_pct` | The partner and each label's mean share; B minus A in percentage points. |
| `_partners.csv`: `p`, `q`, `Discovery` | Relabelling p-value, Benjamini-Hochberg q-value, and q < 0.05. |

## Check that one partner does not carry the result

A split resting on one partner is only as good as that partner's links and label. Drop the partners that drive it
and test again. To drop every gap junction, start `python` in the folder and paste:

% check: run
```python
from connectivity_matrix import matrix_links
from class_split_test import split_profiles, split_test

links, _ = matrix_links()
shares, is_b = split_profiles(links, "CBb3", "CBb3n")
rest = shares.drop(columns=[name for name in shares.columns if name.startswith("gj")])
keep = (rest.sum(axis=1) > 0).to_numpy()
rest = rest[keep].div(rest[keep].sum(axis=1), axis=0)
score, null, partners = split_test(rest, is_b[keep], permutations=2000)
print(keep.sum(), "cells; balanced accuracy", round(score, 2), "; relabellings reaching it:", (null >= score).mean())
```

On 2026-12-07, from chemical synapses alone, 70 cells scored 0.80 and no relabelling of 2000 reached it. The
split does not rest on the AII coupling alone.

## Use it as evidence, not as the decision

A supported split says the two labels' cells differ in their linked partners. Before you treat them as two types,
or as one:

1. **Ask how the labels were given.** If annotators told `CBb3n` from `CBb3` by its partners (for example by
   coupling to AII cells), the partners restate the labelling rule, merged or not. Read the cells' notes and label
   history ([Which labels to trust](../explanation/which-labels-to-trust.md)) and record what you find.
2. **Rule out tracing.** Partners follow what was linked, and when. Compare how far the two labels' cells were
   traced (`Links` in the cells file;
   [Compare the cells of one class](../tutorials/compare-cells-of-one-class.md)) and where they lie in the volume
   ([Check for edge effects](check-for-edge-effects-by-distance-from-the-volume-edge.md)). On 2026-12-07 the median
   cell had 35 links (`CBb3`) and 38 (`CBb3n`).
3. **Add evidence of another kind.** Stratification
   ([Measure a cell's stratification profile](measure-a-cells-stratification-profile.md), with `--label CBb3
   --label CBb3n`), molecular signature
   ([Export molecular (CMP) channel intensities per cell](export-cmp-channel-intensities-per-cell.md)) and tiling
   ([Measure dendritic field coverage and tiling](measure-dendritic-field-coverage-and-tiling.md); for soma spacing,
   [Test whether a class tiles the retina](test-whether-a-class-tiles-the-retina.md)). Tiling is the
   strongest test: the cells of one type cover the retina about once, so two types each tile on their own and
   overlap each other, while two halves of one type tile only when merged.
4. **Run the same test on a pair you trust.** A pair everyone accepts as two types (`--a CBb5 --b CBb6`) shows what
   a real split scores with RC1's tracing; 0.91 on 2026-12-07.
5. **Write it up as a hypothesis** with the evidence for each side, the dates and options
   ([Make an analysis reproducible](make-an-analysis-reproducible.md)). Relabelling cells is a decision for the
   people who own the classification, not something to do from this table.

## Limits

- **A test of two labels, not of every possible split.** It says whether the annotators' split is visible in the
  partners. It cannot say that a split elsewhere (into three, or along other lines) would not fit better.
- **"Not supported" is weak evidence of one type.** With few cells, or few links per cell, a real difference can
  score near chance. Read the number of cells and the links per cell before concluding the labels are the same.
- **Partners are labels too.** A difference in `gj = GAC Aii` is only as reliable as the labels of the AII cells
  and the links to them ([Check that both halves of a gap junction agree](check-that-both-halves-of-a-gap-junction-agree.md)).
- **Linked contacts onto labelled cells only.** Unlinked contacts and partners with no label, or a label fewer than
  15 cells carry, are left out.
- **One volume.** A split supported in RC1 is a fact about RC1's cells and their labels.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `0 CBb3 and 46 CBb3n cells have 10 linked contacts onto labelled cells; each label needs at least 3 (check the spelling, or lower --min-links)` | A label is misspelt, or its cells have few links | Copy the label from the matrix; lower `--min-links` and say so when you report |
| `ModuleNotFoundError: No module named 'partner_outliers'` | A helper script is not in the folder | Download all six scripts into one folder (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs it | Install the packages (step 1), or run without `--figure` |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |
