---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/linking_completeness.py (the worked example's per-cell tables)
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links, coverage: the pooled linked share per class)"
  - connectomes-docs:media/scripts/matrix_square_ci.py (mean of cells against pooled share, bootstrap over cells)
  - "connectomes-docs:source/explanation/statistics-across-cells-and-tracing-bias.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures and StructureLinks of the whole volume; cells labelled CBb3, CBb3n, CBb5 and CBb6; self-linked gap junction halves per class; 2026-12-07)"
---

# Report a pooled share or a median of cells

Decide whether a class-level share (linked halves, reciprocal sites, self gap junctions, synapses onto one partner
class) should be reported pooled over all sites or as the median of per-cell shares, and check how far unequal
tracing per cell moves the pooled number. The example is RC1's linking completeness for four ON cone bipolar labels.
No account and no Viking.

Why one value per cell is the default for describing a class is explained in
[Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md). This page is
the rule for a share, and the check that tells you how much the choice matters for your data.

## The rule

A {term}`pooled share` adds every cell's sites and every cell's hits, then divides. That is the same as a weighted
mean of the cells' own shares, each cell weighted by how many sites it has. So:

- **Pooled share minus mean of cells shows how much the cells with many sites differ from the rest.** If the cells
  with the most sites (usually the most completely traced) also have the highest share, the pooled share is above the
  typical cell; if they have the lowest, below it. If share and site count are unrelated, the two agree, whatever
  the spread.
- **Mean of cells minus median of cells shows skew.** A few cells with very high shares pull the mean up; the median
  stays with the typical cell.

Use this to choose:

| Your question | Report | With |
| --- | --- | --- |
| How a typical cell of the class behaves, or whether two classes differ | Median of the per-cell shares (cells with enough sites) | Quartiles, the number of cells, and a test with cells as samples ([Compare two cell classes statistically](compare-two-cell-classes-statistically.md)) |
| How many of the volume's sites of this kind do something (a connection's share in this volume) | Pooled share | An interval from resampling cells, not sites ([Put a confidence interval on one connectivity-matrix square](put-a-confidence-interval-on-one-connectivity-matrix-square.md)) |
| Either, when share rises with site count (step 2) | Both, side by side | The rank correlation and the share of sites the top quarter of cells hold; say which cells the pooled number mostly describes |
| Either, when most cells have only a few sites | Pooled share, or the median over cells with 10 or more sites | How many cells the minimum dropped |

Never treat sites as independent samples for an interval or a test: sites on one cell share its tracer, its
annotator and its biology.

## 1. Get per-cell counts

Any table with one row per cell, a hit count and a site count will do. The example uses
[linking completeness](measure-linking-completeness-per-class-before-a-partner-analysis.md): sites are a cell's ribbon
synapse halves, hits are those linked to a partner.

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`linking_completeness.py <../../media/scripts/linking_completeness.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Measure four labels (about half a minute):

   % check: run
   ```console
   python linking_completeness.py --label CBb3 --label CBb3n --label CBb5 --label CBb6 --out .
   ```

It writes `rc1_<label>_linking.csv`, one row per cell, with `RibbonHalves` and `RibbonLinked`.

## 2. Compare the three numbers and test for the bias

Start `python` in the folder and paste. For each label it prints the pooled share, the mean and median of the cells,
the share of sites held by the top quarter of cells, and the rank correlation between a cell's site count and its
share. Change `hits` and `sites` to use another pair of columns:

% check: run
```python
import pandas as pd

hits, sites = "RibbonLinked", "RibbonHalves"
cells = pd.concat(pd.read_csv(f"rc1_{label}_linking.csv") for label in ("CBb3", "CBb3n", "CBb5", "CBb6"))
cells = cells[cells[sites] >= 10]  # a share of a few sites is noise

for label, c in cells.groupby("Label", sort=False):
    share = c[hits] / c[sites]
    pooled = c[hits].sum() / c[sites].sum()
    top = c[sites].nlargest(max(1, len(c) // 4)).sum() / c[sites].sum()
    rho = c[sites].rank().corr(share.rank())
    print(f"{label}: {len(c)} cells; pooled {100 * pooled:.0f} %, mean of cells {100 * share.mean():.0f} %, "
          f"median of cells {100 * share.median():.0f} %; top quarter of cells hold {100 * top:.0f} % of the "
          f"sites; rank correlation of sites with share {rho:.2f}")
```

On 2026-12-07:

```text
CBb3: 26 cells; pooled 31 %, mean of cells 23 %, median of cells 15 %; top quarter of cells hold 44 % of the sites; rank correlation of sites with share 0.56
CBb3n: 46 cells; pooled 34 %, mean of cells 28 %, median of cells 17 %; top quarter of cells hold 39 % of the sites; rank correlation of sites with share 0.49
CBb5: 23 cells; pooled 45 %, mean of cells 34 %, median of cells 18 %; top quarter of cells hold 37 % of the sites; rank correlation of sites with share 0.47
CBb6: 16 cells; pooled 31 %, mean of cells 28 %, median of cells 12 %; top quarter of cells hold 38 % of the sites; rank correlation of sites with share 0.34
```

## 3. Read it and decide

1. **Pooled above the mean, positive correlation:** in every label the cells with more ribbon halves also have more
   of them linked (rank correlation 0.34 to 0.56). Those are the cells someone traced and linked thoroughly, so the
   pooled share is pulled toward them: 45 % for `CBb5` against 34 % for the mean cell. The pooled share is a fair
   description of RC1's linked ribbons, and an overstatement for a typical `CBb5` cell.
2. **Mean above the median:** a few cells are linked far more than the rest (see the figure on the
   [linking completeness page](measure-linking-completeness-per-class-before-a-partner-analysis.md)). The median,
   12 to 18 %, is the typical cell.
3. **Decide:** to say how complete a typical cell's linking is, report the median and quartiles over cells with 10
   or more halves, and how many cells that kept. To say how much of the class's annotated output is linked in this
   volume, report the pooled share, with an interval from resampling cells. Whichever you report, a reader needs
   the gap to the other: give both when they differ by more than the interval.

What this does not show: a linked share measures how thoroughly annotators linked a class's ribbon halves, not how
many of the real synapses of that class have a partner. A low median means the typical cell is incompletely linked,
and a high pooled share means the linked cells are the well-worked ones; neither is a connectivity rate of the
circuit until the linking is complete.

The same check applies to any share. For the self gap junction rate
([Use self gap junctions per class as a tracing-quality check](use-self-gap-junctions-per-class-as-a-tracing-quality-check.md)),
RC1's `CBb4` has a pooled rate of 9.3 % and a median cell of 5.9 % on 2026-12-07: a few cells carry most of the self
links. For a reciprocal share, the [ribbon reciprocity page](find-reciprocal-synapses-at-a-ribbon.md) prints both
columns.

## How unequal tracing biases a pooled share

Tracing and linking are not spread evenly over a class: a few cells are worked through, most are partial. If the
quantity you measure depends on how far a cell was worked (a linked share does by definition; a partner count or a
reciprocal share follows it), the fully worked cells have both more sites and a different share. The pooled share
then follows those cells, and adding more partial cells does not correct it, because each adds few sites. The remedy
is to choose cells by an independent rule (enough sites, a review tag, a soma in the volume) and report per-cell
values; see [Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md).

If site count and share are unrelated (rank correlation near 0), pooled and mean agree, and the choice is only about
whether your question is about sites or about cells.

<!-- media wanted: one panel per label, each cell's share against its site count (log x), with horizontal lines for pooled, mean and median; from the step 2 table. -->

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| `FileNotFoundError: [Errno 2] No such file or directory: 'rc1_CBb3_linking.csv'` | Step 1 was not run in this folder | Run step 1, then start `python` in the same folder. |
| `KeyError: 'RibbonLinked'` | `hits` or `sites` names a column the table does not have | Check the column names with `print(cells.columns.tolist())`. |
| `rank correlation of sites with share nan` | Fewer than two cells kept, or every cell has the same share | Lower the 10-site minimum only if you say so in your methods, or use the pooled share with a cell bootstrap. |
| Median of cells 0 % | Most cells have none of the hits (e.g. self gap junctions in most classes) | Give the number of cells with any and the pooled share; a median of 0 says only that the typical cell has none. |
