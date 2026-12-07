---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/synapse_density.py (--label, --depth-range; per cell and scope: Cable_um, Locations, contacts of each type on the counted cable and per µm; the largest linked piece, in volume space)"
  - "connectomes-docs:media/scripts/morphometrics.py (Cable_um from the same skeleton and --depth-range; cell 180 gives 335.5 µm in both scripts, 2026-12-07)"
  - "connectomes-docs:media/scripts/class_stats.py (compare: medians, Cliff's delta and permutation p with cells as samples; stratified_test: permutation within bands of extent)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (class_cells: exact label match, so a doubtful label is not in the class)"
  - "connectomes-docs:source/how-to/match-cells-on-tracing-extent-before-comparing-rates-between-classes.md (explains the stratified permutation test; linked, not repeated)"
  - "connectomes-docs:source/how-to/measure-synapse-density-along-a-cell.md (what the density script does and its controls; linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (every cell labelled CBb5 and CBb6: Locations, LocationLinks, child structures and their Locations, NetworkLinks; INL-IPL and IPL-GCL boundary markers; 2026-12-07)"
---

# Compute a synapse density per µm of cable, matched on tracing extent

Compare how many synapses two classes make per µm of their cable, with each cell as one sample, and check the
difference holds among cells traced to a similar extent. The example is ribbon synapses per µm of axon-terminal cable
in RC1's `CBb5` and `CBb6` ON cone bipolar cells. No account and no Viking.

A density divides out cable, but not every effect of tracing. A cell traced only part-way often has its synapses
marked on less of its cable, and when one class was traced further than the other, the classes differ in that too.
This page computes the density per cell, compares the classes, then repeats the comparison within bands of
{term}`tracing extent`. How the density of one cell is measured, and its controls, is on
[Measure synapse density along a cell](measure-synapse-density-along-a-cell.md); the matching method is on
[Match cells on tracing extent](match-cells-on-tracing-extent-before-comparing-rates-between-classes.md).

## 1. Get one row per cell

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`class_stats.py <../../media/scripts/class_stats.py>` into the folder.
3. Try one cell first (a few seconds). `--depth-range 0.6 1.2` counts only the cable and contacts from 0.6 of the
   {term}`inner plexiform layer` depth to past its ganglion cell border, where these classes' axon terminals and
   ribbons lie ([Measure a cell's stratification profile](measure-a-cells-stratification-profile.md)):

   % check: run
   ```console
   python synapse_density.py --cell 180 --depth-range 0.6 1.2 --out .
   ```

4. Run both classes. Each takes one to two minutes:

   % check: skip takes about 4 minutes for the two classes; run by hand on 2026-12-07
   ```console
   python synapse_density.py --label CBb5 --depth-range 0.6 1.2 --out .
   python synapse_density.py --label CBb6 --depth-range 0.6 1.2 --out .
   ```

   Each writes `rc1_<label>_density.csv` with two rows per cell (scopes `all` and `trimmed`). `Cable_um` there is the
   same number `morphometrics.py` gives with the same `--depth-range`, so if you already have
   [morphometrics](measure-morphometrics-across-a-class.md) for a class, its cable is the denominator here.

Pick the range from where the class makes the contacts you count. A range that also takes in the axon or dendrites
adds cable that can carry none of them, and a class with a longer axon in the range then looks less dense.

## 2. Keep the cells with a density to measure

Start `python` in the folder and paste. It reads both tables, keeps the whole skeleton's row per cell, and leaves out
cells with too little cable in the range for a density:

% check: skip needs the class tables from step 1
```python
import numpy as np
import pandas as pd
from class_stats import compare

a_name, b_name = "CBb5", "CBb6"
d = pd.concat([pd.read_csv(f"rc1_{name}_density.csv") for name in (a_name, b_name)])
d = d.rename(columns={"Label": "Class", "Ribbon Synapse /um": "Ribbons /um"})
cells = d[d["Scope"] == "all"].set_index("Cell")
cells = cells[cells["Cable_um"] >= 20]  # too little terminal cable for a density
print(cells.sort_values("Ribbons /um")[["Class", "Cable_um", "Ribbon Synapse", "Ribbons /um"]].head(5))
```

On 2026-12-07 two `CBb5` cells stood apart: cell 268 with 2 ribbons on 369 µm of terminal cable, and cell 353 with
15 on 451 µm, against a class median of about 0.26 per µm. A terminal with hundreds of µm of cable and almost no
ribbons was traced for its shape, and its synapses were not marked: it is a missing measurement, not a low density
([Measure synapse density along a cell](measure-synapse-density-along-a-cell.md), "Check that the contacts were
annotated"). Open such cells in Viking, and leave out those whose ribbons are visible but not annotated. Name them in
your methods. The numbers below leave these two out:

% check: skip needs the class tables from step 1
```python
cells = cells.drop([268, 353])  # the cells you opened in Viking and found with ribbons not annotated
```

Both scripts select a class by its exact label, so cells with a doubtful label (such as `GC?`) are not in it
([Record a cell's class when the class is uncertain](record-a-cells-class-when-the-soma-is-outside-the-volume-or-the-class-is-uncertain.md)).
To see whether including them would matter, see
[Check how a result moves when doubtful cells are counted](check-how-a-result-moves-when-doubtful-cells-are-counted.md).

## 3. Compare the classes, then check their extent

In the same session, paste:

% check: skip needs the class tables from step 1
```python
a, b = cells[cells["Class"] == a_name], cells[cells["Class"] == b_name]
print(compare(a, b, ["Ribbons /um", "Cable_um", "Locations"], (a_name, b_name))[
    [f"{a_name} median", f"{b_name} median", "Cliff's delta", "Delta 95% CI", "p (permutation)"]].to_string())
print(cells.groupby("Class").apply(lambda g: g["Locations"].rank().corr(g["Ribbons /um"].rank())).round(2))  # Spearman
```

On 2026-12-07 (23 `CBb5` and 17 `CBb6` cells):

| Measure | `CBb5` median | `CBb6` median | Cliff's delta (95 % CI) | p |
| --- | --- | --- | --- | --- |
| Ribbons per µm of terminal cable | 0.27 | 0.48 | -0.61 (-0.86 to -0.29) | 0.002 |
| Terminal cable (µm) | 339 | 251 | 0.49 (0.17 to 0.77) | 0.01 |
| Locations on the cell | 1424 | 1034 | 0.43 (0.09 to 0.73) | 0.04 |

`CBb6` cells carry nearly twice as many ribbons per µm. But the classes also differ in extent: the `CBb5` cells have
more terminal cable and more locations. And within `CBb5`, density rises with the number of locations (Spearman's
rank correlation 0.63; 0.20 in `CBb6`): the less-traced `CBb5` cells have fewer ribbons marked per µm. Both are
reasons to compare at equal extent.

## 4. Compare within bands of extent

In the same session, paste. `stratified_test` in `class_stats.py` compares the classes within bands of extent and
shuffles the class labels only within each band; step 3 of
[Match cells on tracing extent](match-cells-on-tracing-extent-before-comparing-rates-between-classes.md) explains it:

% check: skip needs the class tables from step 1
```python
from class_stats import stratified_test

rng = np.random.default_rng(1)
for label, extent, strata in (("Unmatched", "Cable_um", 1), ("Matched on cable", "Cable_um", 3),
                              ("Matched on locations", "Locations", 3)):
    difference, p = stratified_test(cells, "Ribbons /um", extent, a_name, strata, rng)
    print(f"{label}: {difference:.2f} ribbons per um ({a_name} minus {b_name}), p = {p:.4f}")
print(pd.crosstab(pd.qcut(cells["Cable_um"], 3), cells["Class"]))
print(cells.groupby([pd.qcut(cells["Cable_um"], 3), "Class"])["Ribbons /um"].median().unstack().round(2))
```

On 2026-12-07 (`CBb5` minus `CBb6`, mean of the per-cell densities):

| Comparison | Difference (ribbons per µm) | p |
| --- | --- | --- |
| Unmatched | -0.17 | 0.0003 |
| Matched on terminal cable (3 bands) | -0.20 | 0.001 |
| Matched on locations (3 bands) | -0.21 | 0.0002 |

| Terminal cable band (µm) | `CBb5` cells | `CBb6` cells | `CBb5` median per µm | `CBb6` median per µm |
| --- | --- | --- | --- | --- |
| 35 to 251 | 5 | 9 | 0.26 | 0.44 |
| 251 to 336 | 6 | 7 | 0.29 | 0.53 |
| 336 to 735 | 12 | 1 | 0.27 | 0.51 |

## 5. Read it

1. **The difference holds at equal extent.** In every band `CBb6` cells have more ribbons per µm, and matching on
   either measure makes the difference a little larger, not smaller. The less-traced `CBb5` cells pulled their class
   down a little in the unmatched comparison; they did not create the difference.
2. **Check the bands.** The longest-cable band holds 12 `CBb5` cells and one `CBb6` cell, so it carries little
   weight. A band with cells of one class only adds nothing (`stratified_test` skips it). With few cells use
   `strata=2`; on these data it gave -0.18 (cable) and -0.20 (locations).
3. **Cells, not synapses, are the samples.** The test shuffles cells, so a long cell with many ribbons counts once.
   The pooled density (all ribbons over all cable: 0.31 and 0.49 per µm) weighs long cells more; which to report is
   on [Report a pooled share or a median of cells](choose-a-pooled-share-or-a-median-of-cells.md).
4. **Look at the trimmed scope too.** Without the cable within 2 µm of an unmarked tip, the medians were 0.22 and 0.39
   per µm: lower in both classes, same difference. `trimmed` rows are in the same tables
   ([Measure synapse density along a cell](measure-synapse-density-along-a-cell.md), "Compare `all` with
   `trimmed`").
5. **What it doesn't say.** A density counts only annotated synapses, so it is a lower bound wherever annotators
   missed some, and a ribbon synapse is one release site whatever its number of partners
   ([Count ribbon synapse partners](count-ribbon-synapse-partners-dyads-and-triads-per-class.md)).

Cable, and the IPL depth that picks the range, come from volume positions, which are stale for RC1 at the moment
({ref}`RC1 volume positions <rc1-volume-positions-stale>`). Half of the locations are off by 0.6 µm or less, so cable
changes little, but treat the numbers as approximate until the positions are refreshed, and re-run then
([Re-run an analysis after the volume positions are refreshed](re-run-an-analysis-after-the-volume-positions-are-refreshed.md)).
Locations don't depend on positions, which is one reason to match on them as well as on cable. The labels are RC1's
([Which labels to trust](../explanation/which-labels-to-trust.md)); these were the data on 2026-12-07.

<!-- media wanted: one scatter per class of ribbons per µm against terminal cable, CBb5 and CBb6 in Okabe-Ito colours with different markers, band edges as vertical lines; from the two density tables. -->

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| `FileNotFoundError: [Errno 2] No such file or directory: 'rc1_CBb5_density.csv'` | Step 1 ran in another folder, or not yet. | Run it in the folder you started `python` in. |
| `KeyError: '[268, 353] not found in axis'` | The cells are not in your table: they were relabelled, or annotators have since traced them differently. | Find the cells to leave out in your own data (step 2) and drop those. |
| `ZeroDivisionError: division by zero` | No band has cells of both classes. | Use `strata=2`, or report that the classes can't be compared at equal extent. |
| `NameError: name 'stratified_test' is not defined` | The function from the matching page was not pasted. | Paste it from step 3 of [Match cells on tracing extent](match-cells-on-tracing-extent-before-comparing-rates-between-classes.md). |
| `error: no cell is labelled 'CBB5'; labels must match exactly, including case and spaces` | Labels must match exactly. | Use the class's exact spelling. |
