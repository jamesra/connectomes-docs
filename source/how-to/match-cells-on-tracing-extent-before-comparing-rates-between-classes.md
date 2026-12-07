---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/same_cell_contacts.py (GapHalves, GapSame, GapSame % per cell)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (tracing_extent: Locations, MinZ, MaxZ per cell)"
  - "connectomes-docs:media/scripts/class_stats.py (compare: medians, Cliff's delta and permutation p with cells as samples)"
  - "connectomes-docs:media/scripts/morphometrics.py (Cable_um per cell, from volume positions; output rc1_<label>_morphometrics.csv with spaces as underscores)"
  - "connectomes-docs:source/explanation/statistics-across-cells-and-tracing-bias.md (why extent biases counts; linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures and StructureLinks; Locations per cell and StructureSpatialCaches for GAC Aii and CBb3n cells with 10 or more gap junction halves; 2026-12-07)"
---

# Match cells on tracing extent before comparing rates between classes

Compare a per-cell rate between two classes only among cells traced to a similar extent: put the cells in bands of
{term}`tracing extent`, compare the classes within each band, and test with a {term}`stratified permutation test`.
The example is RC1's self gap junctions in AII amacrine cells (`GAC Aii`) against `CBb3n` cone bipolar cells. No
account and no Viking.

A cell traced further has more sites, so more chances for a rare event, and its rate is less noisy. When one class
was traced further than the other, an unmatched comparison mixes the class difference with the tracing difference,
and the mix can hide a difference as well as create one. The reasons are on
[Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md); this page is
the procedure.

## Choose the extent measure

| Measure | Where it comes from | Use it when |
| --- | --- | --- |
| Sites of the kind you count (here gap junction halves) | `same_cell_contacts.py`, or any table with a site count | The rate is per site, and "has any" depends on the number of chances |
| Locations drawn on the cell | `tracing_extent` in `compare_cell_class.py` | You want extent that doesn't depend on how the contacts were marked |
| Cable (µm) | `morphometrics.py` (`Cable_um`) | Lengths matter, e.g. a density per µm; slower, and it uses volume positions |
| Sections spanned | `tracing_extent` (`MaxZ - MinZ`) | Rarely: it tracks the volume's depth more than tracing, and correlates weakly with the others in RC1 |

Matching holds extent equal, so it also removes differences in extent that are biology: a class of larger cells has
more cable when every cell is finished. Matching then answers "at equal traced amount", which is the right question
for a rate but not for a size. Check the class's tracing status tags
([Which labels to trust](../explanation/which-labels-to-trust.md)) to tell unfinished cells from small ones.

## 1. Get one row per cell

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`same_cell_contacts.py <../../media/scripts/same_cell_contacts.py>`,
   {download}`class_stats.py <../../media/scripts/class_stats.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>` and
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` into the folder.
3. Run the script (about half a minute). It writes `rc1_same_cell_contacts.csv`, one row per cell:

   % check: run
   ```console
   python same_cell_contacts.py --out .
   ```

## 2. Check whether the classes differ in extent

Start `python` in the folder and paste. It keeps the cells of the two classes with 10 or more gap junction halves,
adds the number of locations drawn on each cell, and compares both extents between the classes:

% check: run
```python
import numpy as np
import pandas as pd
from class_stats import compare
from compare_cell_class import tracing_extent

a_name, b_name = "GAC Aii", "CBb3n"
cells = pd.read_csv("rc1_same_cell_contacts.csv")
c = cells[cells["Class"].isin([a_name, b_name]) & (cells["GapHalves"] >= 10)].copy()
c["Any"] = (c["GapSame"] > 0).astype(float)
c = c.join(tracing_extent(c["Cell"].tolist())[["Locations"]], on="Cell")  # locations drawn on each cell
a, b = c[c["Class"] == a_name], c[c["Class"] == b_name]
print(compare(a, b, ["GapHalves", "Locations"], (a_name, b_name))[
    [f"{a_name} median", f"{b_name} median", "Cliff's delta", "Delta 95% CI", "p (permutation)"]].to_string())
```

On 2026-12-07:

| Extent | `GAC Aii` median | `CBb3n` median | Cliff's delta (95 % CI) |
| --- | --- | --- | --- |
| Gap junction halves | 48 | 33 | 0.16 (-0.11 to 0.43) |
| Locations | 1548 | 1127 | 0.32 (0.03 to 0.59) |

The AII cells were traced further. If the two classes' extents overlap this little or less, match before comparing.

## 3. Compare within bands of extent

In the same session, paste. `stratified_test` cuts the cells into bands with equal numbers of cells (three by
default), takes the difference between the classes in each band, averages the differences weighted by band size, and
gets a p-value by shuffling the class labels only within each band, so every shuffled data set has the same extent
in each class. With `strata=1` it is the ordinary, unmatched permutation test:

% check: run
```python
rng = np.random.default_rng(1)

def stratified_test(c, measure, extent, strata=3, n=10_000):
    """Difference in the mean of `measure` (class A minus class B) within strata of `extent`, weighted by stratum
    size, and a two-sided p-value from permuting the class labels within each stratum (cells as samples)."""
    stratum = pd.qcut(c[extent], strata, labels=False, duplicates="drop").to_numpy()
    is_a, v = (c["Class"] == a_name).to_numpy(), c[measure].to_numpy(float)
    groups = [np.flatnonzero(stratum == s) for s in np.unique(stratum)]

    def difference(labels):
        both = [g for g in groups if labels[g].any() and (~labels[g]).any()]  # strata with both classes
        return sum(len(g) * (v[g][labels[g]].mean() - v[g][~labels[g]].mean()) for g in both) / sum(map(len, both))

    observed, hits = difference(is_a), 0
    for _ in range(n):
        labels = is_a.copy()
        for g in groups:
            labels[g] = rng.permutation(labels[g])
        hits += abs(difference(labels)) >= abs(observed) - 1e-12
    return observed, (hits + 1) / (n + 1)

rows = []
for measure, scale, name in (("Any", 100, "Has any"), ("GapSame %", 1, "Mean self %")):
    row = {"Measure (A - B, points)": name}
    for label, extent, strata in (("Unmatched", "GapHalves", 1), ("Matched on GapHalves", "GapHalves", 3),
                                  ("Matched on Locations", "Locations", 3)):
        d, p = stratified_test(c, measure, extent, strata)
        row[label] = f"{scale * d:.1f} (p = {p:.3f})"
    rows.append(row)
print(pd.DataFrame(rows).set_index("Measure (A - B, points)").to_string())
```

On 2026-12-07 (`GAC Aii` minus `CBb3n`, 35 and 45 cells):

| Measure | Unmatched | Matched on gap junction halves | Matched on locations |
| --- | --- | --- | --- |
| Share of cells with a self gap junction | -10.5 points (p = 0.34) | -18.7 points (p = 0.07) | -23.7 points (p = 0.045) |
| Mean per-cell self gap junction % | -1.5 points (p = 0.02) | -1.7 points (p = 0.02) | -1.8 points (p = 0.03) |

Then look at the bands themselves, so a single band doesn't carry the result:

% check: run
```python
print(pd.crosstab(pd.qcut(c["GapHalves"], 3), [c["Class"], c["GapSame"] > 0]))
```

| Gap junction halves | `GAC Aii` cells with any | `CBb3n` cells with any |
| --- | --- | --- |
| 10 to 28 | 1 of 13 | 2 of 14 |
| 29 to 52 | 0 of 6 | 6 of 20 |
| 53 to 176 | 7 of 16 | 7 of 11 |

## 4. Read it

1. **Matching moved the answer.** Unmatched, AII cells are 10 points less likely than `CBb3n` cells to have a self
   gap junction, well within chance. At equal extent the gap is about twice as large, because the AII cells' extra
   tracing gave them extra chances. In every band fewer AII cells have one. A self gap junction on an AII cell can
   only be between {term}`sister branches`, never a {term}`keyhole`, which fits the lower rate
   ([Use self gap junctions per class as a tracing-quality check](use-self-gap-junctions-per-class-as-a-tracing-quality-check.md)).
2. **The per-cell rate moves less.** A rate is hits over sites, so extent mostly cancels; matching changes the mean
   rate from -1.5 to -1.8 points. "Has any" is the measure extent moves most.
3. **Two extent measures, one answer.** Gap junction halves and locations agree here (they correlate strongly in RC1).
   If they disagree, report both; a result that only one extent measure supports is weak.
4. **Bands need both classes.** A band with cells of only one class adds nothing to the matched difference
   (`stratified_test` skips it), so check the table. With few cells, use two bands, not three.
5. **A simpler match:** keep only the cells inside the range of extent both classes cover (drop the AII cells with
   more halves than any `CBb3n` cell, and the reverse), then run the unmatched test. It wastes cells at the ends but
   needs no bands.

The labels are RC1's ([Which labels to trust](../explanation/which-labels-to-trust.md)); these were the data on
2026-12-07. Gap junction halves and locations read no positions, so RC1's stale volume positions
({ref}`RC1 volume positions <rc1-volume-positions-stale>`) don't affect steps 2 and 3.

## Match on cable instead

Cable needs the skeletons from `morphometrics.py` (about a minute per class of 50 cells), and is computed from the
volume positions, which are stale for RC1 at the moment: refresh them, or treat cable as approximate. Download
{download}`morphometrics.py <../../media/scripts/morphometrics.py>`,
{download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
{download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
{download}`cable_distance.py <../../media/scripts/cable_distance.py>` and
{download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` too, then in the terminal:

% check: skip takes about two minutes for the two classes; run by hand on 2026-12-07
```console
python morphometrics.py --label "GAC Aii" --out .
python morphometrics.py --label CBb3n --out .
```

and in the `python` session:

% check: skip needs the morphometrics tables from the block above
```python
cable = pd.concat([pd.read_csv(f"rc1_{name.replace(' ', '_')}_morphometrics.csv") for name in (a_name, b_name)])
c = c.merge(cable[["Cell", "Cable_um"]], on="Cell")
for measure, scale in (("Any", 100), ("GapSame %", 1)):
    d, p = stratified_test(c, measure, "Cable_um")
    print(f"{measure}: {scale * d:.1f} points matched on cable (p = {p:.3f}), {len(c)} cells")
```

On 2026-12-07 matching on cable gave -18.4 points for "has any" (p = 0.13) and -1.4 points for the mean rate
(p = 0.08): the same direction as the other two measures, with wider uncertainty. How cable is measured, and how to
check each cell's root, is on [Measure morphometrics across a class](measure-morphometrics-across-a-class.md).

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| `ZeroDivisionError: division by zero` | No band has cells of both classes | The classes' extents don't overlap; use fewer bands (`strata=2`) or report that they can't be compared at equal extent. |
| `FileNotFoundError: [Errno 2] No such file or directory: 'rc1_GAC_Aii_morphometrics.csv'` | `morphometrics.py` ran in another folder, or not yet | Run it in the folder you started `python` in; spaces in the label become underscores in the file name. |
| `ModuleNotFoundError: No module named 'class_stats'` | A helper script is not in the folder | Download all five scripts in step 1 into the folder. |
