---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/matrix_square_ci.py
  - connectomes-docs:media/scripts/class_pair_tests.py (output_shares, MIN_LINKS)
  - connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links, NO_LABEL, OTHER)
  - connectomes-docs:media/scripts/partner_classes.py (structure_types)
  - connectomes-docs:media/scripts/compare_cell_class.py (get_all)
  - "scipy 1.18: scipy.stats.bootstrap (methods 'percentile' and 'BCa')"
  - "Efron B, Tibshirani RJ (1993). An Introduction to the Bootstrap. Chapman & Hall."
  - "Wilson EB (1927). Probable inference, the law of succession, and statistical inference. J Am Stat Assoc 22(158): 209-212."
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes; 2026-12-07)"
---

# Put a confidence interval on one connectivity-matrix square

Give one square of RC1's synapse matrix, such as "what share of AII amacrine cell output goes to OFF cone bipolar
cells", a 95 % confidence interval that reflects how much the cells differ, by resampling cells with the bootstrap.
The script reads RC1's public OData service; no account and no Viking.

A square of the [class-by-class connectivity matrix](../tutorials/build-a-connectivity-matrix.md) is a count of
linked synapses. The count grows with how far annotators traced, so it is not a property of the tissue; the share
of a class's outputs that go to a partner class is. A share from 400 synapses looks precise, but those synapses come
from about 20 cells, and cells differ: one AII cell sends most of its output to OFF cone bipolar cells, another
little. The sample is the cell ([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)),
so the interval must come from the cells. To test whether a square differs from the rest of the matrix, use
[Test many class pairs at once](test-many-class-pairs-at-once.md); this page says how precisely one square is known.

## What the script computes

For one presynaptic class (one row of the matrix), every cell with at least 5 linked output synapses onto labelled
cells gives its share of those synapses onto each postsynaptic class, as in
[Test many class pairs at once](test-many-class-pairs-at-once.md). For each square of the row the script gives two
estimates:

- **Mean share:** the average of the cells' shares, each cell counting once. Use this for "a typical AII cell sends
  x % of its output to OFF cone bipolar cells".
- **Pooled share:** all the class's synapses onto the column class divided by all its labelled outputs: what a
  row-normalised matrix shows. Cells with many linked synapses weigh more, so it describes the class's traced
  synapses, and leans toward the cells annotators traced furthest.

Each gets a percentile bootstrap interval: draw as many cells as the class has, with replacement, keep each drawn
cell's synapses together, recompute, and repeat 10,000 times. The interval is the 2.5th to 97.5th percentile of the
draws (Efron and Tibshirani 1993).

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/matrix_square_ci.py
:language: python
:start-after: "# [bootstrap]"
:end-before: "# [/bootstrap]"
```

For comparison the script also gives Wilson's interval (Wilson 1927) on the pooled share, which treats every synapse
as an independent sample. It is the interval a binomial test or a chi-squared test on the matrix would imply, and it
is too narrow whenever cells differ.

## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas scipy matplotlib
   ```

2. Download {download}`matrix_square_ci.py <../../media/scripts/matrix_square_ci.py>`,
   {download}`class_pair_tests.py <../../media/scripts/class_pair_tests.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it for the row and the square you want. `--pre` is the presynaptic class, `--post` the postsynaptic one,
   spelled as in the matrix:

   % check: run
   ```console
   python matrix_square_ci.py --pre "GAC Aii" --post CBa --out . --figure
   ```

   It takes about half a minute, most of it reading every structure and link in RC1. It prints the square's three
   intervals and the whole row, and writes `rc1_GAC_Aii_row_ci.csv` and `rc1_GAC_Aii_row_ci.png`.

`--boot` changes the number of draws (more draws make the ends more repeatable, not the interval narrower);
`--min-links` and `--min-cells` are the rules of [Test many class pairs at once](test-many-class-pairs-at-once.md).

## Read the result

```{figure} ../_static/figures/matrix-square-ci/rc1_GAC_Aii_row_ci.png
:alt: Two panels, one above the other. Top, one hollow blue circle per AII amacrine cell placed by its share of labelled outputs onto CBa cells, spread widely, with an orange dot and error bar for the mean below. Bottom, one row per postsynaptic class, each with three horizontal intervals: mean share (orange), pooled share (blue) and pooled share treating synapses as independent (grey, usually narrowest). Numbers in the text version below.
:width: 90%

The AII amacrine (`GAC Aii`) row of RC1's synapse matrix: each cell's share onto OFF cone bipolar cells (`CBa`,
top) and every square of the row with its three intervals (bottom), from
`matrix_square_ci.py --pre "GAC Aii" --post CBa --figure` (RC1 OData, 2026-12-07).
```

Text version: Two panels, one above the other. Top, titled GAC Aii to CBa, 23 cells: one hollow blue circle per AII amacrine cell, placed by the share of its labelled outputs onto CBa cells, spread from 0 to about 89 percent with no clear cluster; below them an orange dot at 45 percent with an error bar from about 35 to 55 percent. Bottom, one row per postsynaptic class of the AII row, from CBa at the top to GAC at the bottom, each with three horizontal intervals: the mean share with its bootstrap interval in orange, the pooled share with its bootstrap interval in blue, and the pooled share with the interval that treats synapses as independent in grey. For CBa the orange interval runs from about 35 to 55 percent, the blue from about 43 to 63 and the grey only from about 50 to 60. In most rows the grey interval is the narrowest.

What RC1 gave (2026-12-07): 23 AII cells with at least 5 labelled linked outputs, 423 such outputs in all.

| `GAC Aii` → `CBa` | Estimate | 95 % interval |
|---|---|---|
| Mean share, bootstrap over cells | 45.3 % | 34.8 to 55.5 % |
| Pooled share, bootstrap over cells | 55.1 % | 42.8 to 63.3 % |
| Pooled share, synapses as independent | 55.1 % | 50.3 to 59.8 % |

- **The cells disagree.** The top panel shows single AII cells sending anywhere from none to almost 90 % of their
  labelled outputs to `CBa`. That spread is why the bootstrap interval is about twice as wide as the synapse-level one.
  The narrow interval is not wrong arithmetic; it answers a question about these 423 synapses, not about AII cells.
- **Mean and pooled differ by 10 points.** The AII cells traced furthest send more of their output to `CBa` than the
  typical cell does, and the pooled share follows them. Say which one you report. When the two differ this much,
  look at whether the heavily traced cells are typical ([Compare the cells of one class](../tutorials/compare-cells-of-one-class.md)).
- **Small squares need care.** For a square most cells never reach (`GAC Aii` → `RodBC`: 5 links from 5 cells),
  the interval comes from those few cells and is rough. A square with no link at all has no interval: report it as
  "not seen in n cells", not as 0 to 0 %.

`rc1_GAC_Aii_row_ci.csv` has one row per postsynaptic class:

| Column | Means |
|---|---|
| `PostClass` | The square's postsynaptic class. |
| `CellsWithAny` | How many of the row's cells have at least one linked synapse onto it. |
| `Links` | Linked synapses from the row's cells onto it. |
| `Mean_pct`, `MeanLow_pct`, `MeanHigh_pct` | Mean share over cells and its bootstrap interval. |
| `Pooled_pct`, `PooledLow_pct`, `PooledHigh_pct` | Pooled share and its bootstrap interval over cells. |
| `SynapseLow_pct`, `SynapseHigh_pct` | Wilson's interval on the pooled share, synapses as independent: for comparison only. |

The script's percentile interval is the one SciPy gives. To check it, and to see the bias-corrected (BCa)
interval, which corrects for a skewed spread of draws, start `python` in the folder and paste:

% check: run
```python
import numpy as np
from scipy import stats
from connectivity_matrix import matrix_links
from matrix_square_ci import row_counts

links, _ = matrix_links()
counts = row_counts(links, "GAC Aii")
share = (counts["CBa"] / counts.sum(axis=1)).to_numpy()
for method in ("percentile", "BCa"):
    ci = stats.bootstrap((share,), np.mean, method=method, rng=np.random.default_rng(1)).confidence_interval
    print(method, round(100 * ci.low, 1), round(100 * ci.high, 1))
```

On 2026-12-07 the two were within 0.2 points of each other. For a square near 0 % or 100 %, where the draws pile up
against the end, prefer BCa.

## Use it in a study

1. **Report the interval with the number of cells,** not the number of synapses: "45 % (95 % CI 35-55 %, 23
   cells)".
2. **Check how much of the class is linked first.** An interval covers the variation between the traced cells; it
   cannot cover synapses nobody linked. The coverage table of
   [Build a class-by-class connectivity matrix](../tutorials/build-a-connectivity-matrix.md) gives each class's
   linked share, and [Check that a class is complete](check-that-a-class-is-complete-before-population-statistics.md)
   whether the class's cells are all there.
3. **Comparing two squares?** Overlapping intervals do not mean "no difference", and separate ones are not a test.
   Compare with a test on the cells: [Compare two cell classes statistically](compare-two-cell-classes-statistically.md),
   or for a whole matrix [Test many class pairs at once](test-many-class-pairs-at-once.md).
4. **Many squares, one statement?** Each interval covers its own square 95 % of the time; twenty intervals together
   will miss about one. Say so, or report only the squares you chose before looking.
5. **Record the date, the options and the cell count** ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Limits

- **Only the presynaptic cells are resampled.** Synapses onto one postsynaptic cell are not independent either.
  The interval treats the postsynaptic cells as fixed, so it can still be a little too narrow for a square whose
  synapses land on a few heavily contacted cells.
- **Bootstrap intervals from few cells are too narrow.** With fewer than about 10 cells the draws cannot show
  how much a new cell could differ; the script warns. Report such a row as a range of cells, not an interval.
- **Linked, labelled partners only.** Shares are of the partners whose class is known, as in the matrix; synapses
  onto unlabelled cells are left out of both the count and the total.
- **The labels are the annotators'.** A square is only as good as the two classes' labels
  ([Which labels to trust](../explanation/which-labels-to-trust.md)).
- **One volume.** The interval says how precisely RC1's cells give the share. Cells from another retina may differ
  more.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `no <class> cell has 5 linked outputs onto labelled cells; check the label's spelling, or lower --min-links or --min-cells` | The class name is misspelt, or its cells have too few linked outputs | Copy the name from the matrix's row labels; quote names with spaces (`"GAC Aii"`) |
| `<pre> has no linked synapse onto <post>; the row's classes are: ...` | The square is empty | Pick a class from the list, or report the square as not seen |
| `warning: fewer than 10 cells; a bootstrap interval from so few cells is too narrow` | Small class | Report the range of cells instead of an interval |
| `ModuleNotFoundError: No module named 'class_pair_tests'` | A helper script is not in the folder | Download all five scripts into one folder (step 2) |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |
