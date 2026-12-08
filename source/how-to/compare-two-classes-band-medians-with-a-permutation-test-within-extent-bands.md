---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/band_median_perm.py (class_cells, assign_bands, weighted_difference, banded_test, band_table; BANDS, PERMUTATIONS, SEED, MIN_PER_CLASS)"
  - "connectomes-docs:media/scripts/convergence.py (pathway: Convergence, Divergence, Outputs, Linked %, Sections, OffEdge; MIN_SECTIONS)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (get_all; tracing_extent: Locations)"
  - "connectomes-docs:media/scripts/class_stats.py (stratified_test: the within-band permutation of the class labels, on means)"
  - "connectomes-docs:media/scripts/convergence_by_extent.py (equal-count bands of whole cells, for one class)"
  - "van Elteren PH (1960). On the combination of independent two-sample tests of Wilcoxon. Bull Int Stat Inst 37: 351-361."
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes, StructureSpatialCaches and Locations of the RodBC, GAC Aii and yAC Ai cells; 2026-12-07)"
---

# Compare two classes' band medians with a permutation test within extent bands

Test whether two cell classes differ in a median count, such as rod bipolar cells onto one cell, among cells traced
about as far: band the cells of both classes by {term}`tracing extent`, compare the medians in each band, and get a
p-value by shuffling the class labels only within each band. The example is AII amacrine cells (`GAC Aii`) against
AI amacrine cells (`yAC Ai`) in RC1. The script reads RC1's public OData service; no account and no Viking.

Related pages, not repeated here:

- [Count rod bipolar to AII convergence and divergence, per AII cell, matched on extent](count-rod-bipolar-to-aii-convergence-and-divergence-per-aii-cell-matched-on-extent.md)
  bands **one** class and reports each band's median; [Put a confidence interval on a per-band median](put-a-confidence-interval-on-a-per-band-median.md)
  says how precise each median is.
- [Match cells on tracing extent before comparing rates between classes](match-cells-on-tracing-extent-before-comparing-rates-between-classes.md)
  explains why to match, how to choose the extent measure, and tests a difference of **means** (`stratified_test`).
  Use this page when the summary is a median: counts with a long tail, where a few heavily traced cells would set a
  mean.

## What the script computes

`band_median_perm.py` counts, for every whole cell of the two classes (spanning 100 sections or more, nothing off
the edge), the partner-class cells with a linked synapse onto it (`--side post`, convergence, extent = locations
drawn on the cell) or the partner-class cells it reaches (`--side pre`, divergence, extent = output synapses drawn).
Then:

1. **Bands.** The two classes' cells are pooled and cut into `--bands` bands (three by default) with equal numbers of
   cells. The bands are equal in cells, not in classes: a band can hold many cells of one class and few of the other.
2. **Per band:** the median of class A minus the median of class B. A band with no cell of one class is skipped.
3. **Combined:** the bands' differences are averaged with one of two weights:
   - `cells`: the band's number of cells;
   - `balance`: n<sub>A</sub> × n<sub>B</sub> / (n<sub>A</sub> + n<sub>B</sub>). It is largest when the band holds
     both classes equally and small when one class has a cell or two there, as in stratified tests such as van
     Elteren's (1960).
4. **p-value:** the class labels are shuffled 10,000 times, each time only among the cells of one band, so every
   shuffled data set has the same number of cells of each class in each band as the real one. The p-value is the
   share of shuffles whose combined difference is at least as far from 0 as the observed one, the observed
   labelling counted as one shuffle. This is a {term}`stratified permutation test`.

`--bands 1` gives the unmatched test, for comparison: one band holding every cell.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/band_median_perm.py
:language: python
:start-after: "# [test]"
:end-before: "# [/test]"
```

## 1. Run the test

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`band_median_perm.py <../../media/scripts/band_median_perm.py>`,
   {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it (under a minute, most of it reading RC1):

   % check: run
   ```console
   python band_median_perm.py --a "GAC Aii" --b "yAC Ai" --partner RodBC --out . --figure
   ```

It writes:

| File | Holds |
|---|---|
| `rc1_band_median_perm_GACAii_yACAi_RodBC_post.csv` | One row per band: extent range, cells and median of each class, the difference, both weights, and a `Flag`. |
| `rc1_band_median_perm_GACAii_yACAi_RodBC_post_test.csv` | One row per test: unmatched, and matched with each weight; the combined difference and its p-value. |
| `rc1_band_median_perm_GACAii_yACAi_RodBC_post_cells.csv` | One row per whole cell: class, count, extent and `Linked %`. |
| `rc1_band_median_perm_GACAii_yACAi_RodBC_post.png` | With `--figure`: the figure below. |

`--a`, `--b` and `--partner` take any labels; `--side pre` counts divergence instead.

## 2. Read the bands

```{figure} ../_static/figures/band-median-perm/rc1_band_median_perm_GACAii_yACAi_RodBC_post.png
:alt: Scatter plot, one point per cell: rod bipolar cells onto one cell against locations drawn on the cell, on a log axis. Blue circles are AII cells, orange squares AI cells. Dotted vertical lines split three bands; each band has a solid blue bar at the AII median and a dashed orange bar at the AI median. AI squares sit mostly in band 1; AII circles spread across all three bands.
:width: 90%

Rod bipolar cells onto one AII cell and onto one AI cell, against the locations drawn on the cell, in three bands
of the pooled cells, with each class's band median. From `band_median_perm.py --a "GAC Aii" --b "yAC Ai" --partner
RodBC --figure` (RC1 OData, 2026-12-07).
```

Text version: the vertical axis runs from 0 to 17 and the locations axis from 200 to 5000. Above each band are the cells per class, AII then AI: 6 and 11, 13 and 4, 16 and 1. Band 1: both medians 1. Band 2: AII 2 and AI 2.5. Band 3: AII 8.5 and AI 5, the AI bar resting on its one cell. The AI squares sit mostly below 800 locations; the AII circles spread to 4837 locations and up to 17 partners.

On 2026-12-07 (35 whole AII cells, 16 whole AI cells):

| Band | Locations | AII cells | AI cells | AII median | AI median | Difference | Weight (cells) | Weight (balance) |
|---|---|---|---|---|---|---|---|---|
| 1 | 207 to 678 | 6 | 11 | 1 | 1 | 0 | 17 | 3.88 |
| 2 | 723 to 1391 | 13 | 4 | 2 | 2.5 | -0.5 | 17 | 3.06 |
| 3 | 1734 to 4837 | 16 | 1 | 8.5 | 5 | 3.5 | 17 | 0.94 |

| Test | Difference (AII − AI) | p |
|---|---|---|
| Unmatched (`--bands 1`) | 2.5 | 0.10 |
| Three bands, weighted by cells | 1.0 | 0.50 |
| Three bands, weighted by balance | 0.22 | 0.71 |

1. **The AI cells were traced less far.** Their median is 563 locations against 1390 for the AII cells. Unmatched,
   AII cells have 2.5 more rod bipolar partners at the median; that comparison mixes class with tracing.
2. **At equal extent the difference is gone.** In the two bands that hold both classes well, the medians are equal or
   AI is higher. Only band 3 shows AII ahead, and it holds one AI cell.
3. **The weight decides how much that one cell counts.** Weighted by cells, band 3 counts as much as the others, and
   its single AI cell pulls the combined difference to 1.0. Weighted by balance it counts a quarter as much, and the
   difference is 0.22. Neither is significant.
4. **Read the result as "no difference at equal traced amount", not "no difference".** AI cells are wide-field and
   receive from far more rod bipolar cells in the tissue than any RC1 AI cell has linked. The test answers how the
   classes compare among the parts traced so far ([Which labels to trust](../explanation/which-labels-to-trust.md)).

## When bands are unbalanced

Equal-count bands of pooled cells put each class where its cells are. When one class was traced further, the top
band fills with it, as band 3 does here (16 AII to 1 AI). The script flags a band with fewer than 3 cells of either
class (`under 3 cells of one class`), and skips one with none (`one class only: skipped`).

To see how the answer moves, start `python` in the folder and paste. It repeats the test with two and four bands and
with only the cells in the extent range both classes cover:

% check: run
```python
import pandas as pd
from band_median_perm import band_table, banded_test

names = ("GAC Aii", "yAC Ai")
cells = pd.read_csv("rc1_band_median_perm_GACAii_yACAi_RodBC_post_cells.csv")
for bands in (2, 4):
    table = band_table(cells, "Convergence", "Locations", names, bands)
    print(table[["Band", "Extent from", "Extent to", "GAC Aii cells", "yAC Ai cells", "Difference", "Flag"]].to_string(index=False))
    for weighting in ("cells", "balance"):
        print(bands, weighting, banded_test(cells, "Convergence", "Locations", names[0], bands, weighting))
low = cells.groupby("Class")["Locations"].min().max()
high = cells.groupby("Class")["Locations"].max().min()
shared = cells[cells["Locations"].between(low, high)]
print(low, high, shared["Class"].value_counts().to_dict(), banded_test(shared, "Convergence", "Locations", names[0], 1))
```

On 2026-12-07:

| Match | Cells per band (AII : AI) | Difference, cells weight (p) | Difference, balance weight (p) |
|---|---|---|---|
| Two bands | 14 : 12, 21 : 4 | 1.7 (0.17) | 1.2 (0.17) |
| Three bands | 6 : 11, 13 : 4, 16 : 1 | 1.0 (0.50) | 0.22 (0.71) |
| Four bands | 4 : 9, 10 : 3, 9 : 3, 12 : 1 | 1.0 (0.30) | 0.50 (0.37) |
| Shared range only (222 to 2138 locations), unmatched | 26 : 13 | 0 (1.0) | |

What to do:

| What you see | What to do |
|---|---|
| A flagged band, and the two weights give different differences | Report the `balance` weight; it gives a band the weight its cells can carry. Show the band table beside it. |
| The answer changes with the number of bands | Report every number of bands you tried. With few cells, use two bands: more cells of each class per band. |
| One class has no cells in a band | That band adds nothing. If most bands are like this, the classes don't overlap in extent: say they can't be compared at equal tracing, and trace the less traced class further. |
| You want the simplest match | Keep only the cells inside the extent range both classes cover, then run the unmatched test. It drops the cells at the ends. |

Here every match agrees: no significant difference once extent is held equal, against p = 0.10 unmatched.

## Read it with care

- **Medians of small counts tie.** Many cells have 0, 1 or 2 partners, so band medians take few values and the
  p-value moves in steps. Keep the default 10,000 shuffles and fixed seed so a rerun gives the same p.
- **The p-value is about the cells, not the synapses.** Each cell counts once, as on
  [Compare two cell classes statistically](compare-two-cell-classes-statistically.md).
- **The bands come from the same cells.** Their edges move if cells are added. Give the extent range of each band.
- **Only linked synapses count.** Every count is a lower bound; a class whose inputs are less linked looks smaller
  ([Measure linking completeness per class before a partner analysis](measure-linking-completeness-per-class-before-a-partner-analysis.md)).
  The cells file has `Linked %` to check that the classes are linked alike.
- **The whole-cell cut is 100 sections.** [Check how a rod pathway result moves with the fragment cut](check-how-a-rod-pathway-result-moves-with-the-fragment-cut.md)
  shows how to check that the result does not depend on it (`--min-sections`).
- **Counts don't use volume positions**, so RC1's stale positions
  ({ref}`RC1 volume positions <rc1-volume-positions-stale>`) don't affect this page.

Record the date, the number of bands, the weight, the seed and the number of shuffles
([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `band_median_perm.py: error: no linked synapse from a cell labelled 'RodBc' onto one labelled 'GAC Aii'; labels must match exactly, including case and spaces` | A label is misspelled, or the pathway has no linked synapse | Labels are case- and space-sensitive; quote labels with spaces |
| `band_median_perm.py: error: 51 whole cells in the two classes; --bands must be 1 to 51` | `--bands` is higher than the number of whole cells | Lower `--bands` |
| The combined difference is `nan` | No band holds cells of both classes | Use fewer bands, or report that the classes can't be compared at equal extent |
| `ModuleNotFoundError: No module named 'convergence'` (or another script) | A shared script is not in the folder | Download all six scripts (step 2) |
| The numbers differ from this page | Annotators have traced and linked more since 2026-12-07 | Nothing: the script reads the current data |

## References

- van Elteren PH (1960) On the combination of independent two-sample tests of Wilcoxon. *Bulletin of the
  International Statistical Institute* 37: 351-361.
