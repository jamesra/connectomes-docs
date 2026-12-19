---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/gap_junction_density.py (--cell, --label, --depth-range, --partner; per cell and scope: Cable_um, Locations, GapJunctions, Linked, SelfGJ, To <partner>, per µm; self gap junctions left out of every count but SelfGJ)"
  - "connectomes-docs:media/scripts/synapse_density.py (load_skeleton, place_contacts, on_skeleton: the same skeleton, contact placement and trimmed scope as the synapse density)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links: Counted, SelfLinked; a doubtful label is no class)"
  - "connectomes-docs:media/scripts/gap_junction_network.py (self gap junctions counted apart, as here)"
  - "connectomes-docs:media/scripts/class_stats.py (compare: medians, Cliff's delta and permutation p with cells as samples; stratified_test: permutation within bands of extent)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (class_cells: exact label match, so a doubtful label is not in the class)"
  - "connectomes-docs:source/how-to/compute-a-synapse-density-per-um-of-cable-matched-on-tracing-extent.md (the same method for synapses; linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (every cell labelled CBb5, CBb6 and GAC Aii: Locations, LocationLinks, child structures and their Locations; all Structures and StructureLinks; INL-IPL and IPL-GCL boundary markers; 2026-12-07)"
  - "Rehearsal 2026-12-12, RC1 OData after the volume-position update: gap_junction_density.py --label CBb5 and --label CBb6 with --depth-range 0.6 1.2 --partner \"GAC Aii\", --label \"GAC Aii\" --partner \"GAC Aii\", then the step 2 to 5 code"
---

# Compute gap-junction coupling density per µm of cable, matched on extent

Count each cell's {term}`gap junction`s per µm of its traced cable, with {term}`self gap junction`s left out, compare
two classes with each cell as one sample, and check the difference holds among cells traced to a similar
{term}`tracing extent`. The examples are RC1's AII amacrine cells (`GAC Aii`) and the `CBb5` and `CBb6` ON cone
bipolar cells they couple to. No account and no Viking.

A coupling share ([Test the gap-junction coupling matrix](test-the-gap-junction-coupling-matrix.md)) says where a
cell's gap junctions go; a density says how many it makes on each µm of cable. The method is that of
[Compute a synapse density per µm of cable, matched on tracing extent](compute-a-synapse-density-per-um-of-cable-matched-on-tracing-extent.md):
read it first. What changes for gap junctions:

- **Self gap junctions are not coupling.** A gap junction linked to one on its own cell (on a bipolar cell usually
  a {term}`keyhole`) is counted in `SelfGJ` and left out of every other count, as
  [Map a gap-junction coupling network](map-a-gap-junction-coupling-network.md) does.
- **Three densities per cell.** `GapJunctions /um` counts every gap junction on the cable; `Linked /um` only those
  linked to a gap junction on another cell; `To GAC Aii /um` only those linked to an AII cell. The last two need the
  partner's half traced and linked, so they depend on linking as well as on tracing.

## 1. Get one row per cell

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`gap_junction_density.py <../../media/scripts/gap_junction_density.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`class_stats.py <../../media/scripts/class_stats.py>` into the folder.
3. Try one cell first (under a minute; most of it reads every gap junction and link in RC1). `--depth-range 0.6 1.2`
   counts only the cable and gap junctions from 0.6 of the {term}`inner plexiform layer` depth to past its ganglion
   cell border, where these classes' axon terminals lie; `--partner "GAC Aii"` adds the count linked to AII cells:

   % check: run
   ```console
   python gap_junction_density.py --cell 180 --depth-range 0.6 1.2 --partner "GAC Aii" --out .
   ```

4. Run both bipolar classes, about three minutes each:

   % check: skip takes about six minutes for the two classes; run by hand on 2026-12-12
   ```console
   python gap_junction_density.py --label CBb5 --depth-range 0.6 1.2 --partner "GAC Aii" --out .
   python gap_junction_density.py --label CBb6 --depth-range 0.6 1.2 --partner "GAC Aii" --out .
   ```

   Each writes `rc1_<label>_gj_density.csv` with two rows per cell (scopes `all` and `trimmed`, as in
   [Measure synapse density along a cell](measure-synapse-density-along-a-cell.md)). With the same `--depth-range`,
   `Cable_um` is the cable `synapse_density.py` gives, so a ribbon and a gap-junction density of one cell share
   their denominator.

## 2. Keep the cells with a density to measure

Start `python` in the folder and paste:

% check: skip needs the class tables from step 1
```python
import numpy as np
import pandas as pd
from class_stats import compare, stratified_test

a_name, b_name = "CBb5", "CBb6"
d = pd.concat([pd.read_csv(f"rc1_{name}_gj_density.csv") for name in (a_name, b_name)])
cells = d[d["Scope"] == "all"].rename(columns={"Label": "Class"}).set_index("Cell")
cells = cells[cells["Cable_um"] >= 20]  # too little terminal cable for a density
print(cells.sort_values("GapJunctions /um")[["Class", "Cable_um", "GapJunctions", "SelfGJ", "To GAC Aii"]].head(5))
```

On 2026-12-12 the lowest were cell 353 (`CBb5`, no gap junction on 77 µm of terminal cable), cell 276 (`CBb6`, 2 on
99 µm), cell 80755 (`CBb5`, 1 on 34 µm) and cell 268 (`CBb5`, 3 on 85 µm), against about 7 per 100 µm in both
classes. Cells 268 and 353 are the two whose ribbons were not annotated either
([Compute a synapse density](compute-a-synapse-density-per-um-of-cable-matched-on-tracing-extent.md), step 2):
traced for their shape, contacts not marked. Open such cells in Viking, leave out those whose contacts are visible
but not annotated, and name them in your methods. The numbers below leave out 268 and 353 and keep 276:

% check: skip needs the class tables from step 1
```python
cells = cells.drop([268, 353])  # the cells you opened in Viking and found with contacts not annotated
```

Both scripts select a class by its exact label, so cells with a doubtful label (`GAC Aii?`) are not in it, and a
doubtful cell is no partner class: its links don't count in `To GAC Aii`. To see whether that matters, see
[Check how a result moves when doubtful cells are counted](check-how-a-result-moves-when-doubtful-cells-are-counted.md).

## 3. Compare the classes, then check their extent

In the same session, paste:

% check: skip needs the class tables from step 1
```python
a, b = cells[cells["Class"] == a_name], cells[cells["Class"] == b_name]
measures = ["GapJunctions /um", "To GAC Aii /um", "Linked %", "Cable_um", "Locations"]
print(compare(a, b, measures, (a_name, b_name))[
    [f"{a_name} median", f"{b_name} median", "Cliff's delta", "Delta 95% CI", "p (permutation)"]].to_string())
for measure in ("GapJunctions /um", "To GAC Aii /um"):  # Spearman's rank correlation with extent, per class
    print(measure, cells.groupby("Class").apply(lambda g: g["Locations"].rank().corr(g[measure].rank())).round(2).to_dict())
```

On 2026-12-12 (23 `CBb5` and 16 `CBb6` cells):

| Measure | `CBb5` median | `CBb6` median | Cliff's delta (95 % CI) | p |
| --- | --- | --- | --- | --- |
| Gap junctions per µm of terminal cable | 0.072 | 0.070 | 0.07 (-0.30 to 0.43) | 0.87 |
| Gap junctions with AII cells per µm | 0.023 | 0.048 | -0.71 (-0.95 to -0.42) | 0.0001 |
| Linked % | 87 | 100 | -0.14 (-0.48 to 0.20) | 0.33 |
| Terminal cable (µm) | 267 | 221 | 0.36 (0.01 to 0.67) | 0.20 |
| Locations on the cell | 1424 | 1057 | 0.40 (0.08 to 0.72) | 0.04 |

Both classes make about one gap junction per 14 µm of terminal cable, but `CBb6` cells make about twice as many
with AII cells per µm. The `CBb5` cells also have more locations (and more cable at the median, though that
difference is not significant), and within each class the AII density rises with the number of locations
(Spearman 0.61 in `CBb5`, 0.31 in `CBb6`). That is a reason to compare at equal extent.

## 4. Compare within bands of extent

In the same session, paste. `stratified_test` compares the classes within bands of extent and shuffles the class
labels only within each band (step 3 of
[Match cells on tracing extent](match-cells-on-tracing-extent-before-comparing-rates-between-classes.md)):

% check: skip needs the class tables from step 1
```python
rng = np.random.default_rng(1)
for measure in ("GapJunctions /um", "To GAC Aii /um"):
    for label, extent, strata in (("Unmatched", "Cable_um", 1), ("Matched on cable", "Cable_um", 3),
                                  ("Matched on locations", "Locations", 3)):
        difference, p = stratified_test(cells, measure, extent, a_name, strata, rng)
        print(f"{measure}, {label}: {difference:.4f} per um ({a_name} minus {b_name}), p = {p:.4f}")
print(pd.crosstab(pd.qcut(cells["Locations"], 3), cells["Class"]))
```

On 2026-12-12 (`CBb5` minus `CBb6`, mean of the per-cell densities, per 100 µm):

| Comparison | All gap junctions | p | With AII cells | p |
| --- | --- | --- | --- | --- |
| Unmatched | 0.7 | 0.51 | -2.8 | 0.0001 |
| Matched on terminal cable (3 bands) | 0.8 | 0.44 | -2.9 | 0.0003 |
| Matched on locations (3 bands) | 0.6 | 0.59 | -3.3 | 0.0001 |

| Locations band | `CBb5` cells | `CBb6` cells | `CBb5` with AII, median per 100 µm | `CBb6` with AII, median per 100 µm |
| --- | --- | --- | --- | --- |
| 128 to 1065 | 5 | 8 | 0.8 | 4.1 |
| 1065 to 1473 | 8 | 5 | 2.2 | 3.2 |
| 1473 to 2295 | 10 | 3 | 3.0 | 7.1 |

## 5. AII cells: density follows extent

Run the AII class without a depth range (its gap junctions lie on its arboreal dendrites, but the whole cell is the
unit here); it takes about four minutes:

% check: skip takes about four minutes for 74 cells; run by hand on 2026-12-12
```console
python gap_junction_density.py --label "GAC Aii" --partner "GAC Aii" --out .
```

Then, in `python`:

% check: skip needs the AII table from the command above
```python
aii = pd.read_csv("rc1_GAC_Aii_gj_density.csv")
aii = aii[(aii["Scope"] == "all") & (aii["Cable_um"] >= 100)].set_index("Cell")
print(aii["Locations"].rank().corr(aii["GapJunctions /um"].rank()).round(2))  # Spearman
print(aii.groupby(pd.qcut(aii["Locations"], 3))[["GapJunctions /um", "To GAC Aii /um", "Linked %"]].median())
```

On 2026-12-12, 39 of the 74 AII cells had 100 µm of cable or more. Their density rose steeply with extent
(Spearman 0.77):

| Locations band | Cells | Gap junctions per 100 µm | With other AII cells per 100 µm | Linked % |
| --- | --- | --- | --- | --- |
| 213 to 956 | 13 | 4.7 | 0.0 | 88 |
| 956 to 1927 | 13 | 6.4 | 0.7 | 96 |
| 1927 to 4837 | 13 | 10.7 | 5.7 | 98 |

A less-traced AII cell is mostly cable whose gap junctions nobody marked yet, and its AII neighbours are often
untraced, so the AII-to-AII density is 0 in the lowest band. For AII cells a density is a property of the tracing
as much as of the cell: compare AII cells only within a band of extent, or report the best-traced band alone and
say so. Whether a class's cells were traced evenly is on
[Check that a class is complete](check-that-a-class-is-complete-before-population-statistics.md).

## 6. Read it

1. **The bipolar difference is in the partner, not the number.** At equal extent, `CBb5` and `CBb6` make gap
   junctions at the same rate, and `CBb6` cells make about twice as many of them with AII cells per µm, matched on
   cable or on locations. The coupling shares tell the same story
   ([Test the gap-junction coupling matrix](test-the-gap-junction-coupling-matrix.md)); the density adds that
   it is not because `CBb6` cells make more gap junctions overall.
2. **Check the bands.** The top locations band holds 10 `CBb5` cells and 3 `CBb6` cells, so it carries little
   weight. A band with cells of one class only adds nothing. With few cells use `strata=2`.
3. **Read linking beside the AII density.** `To GAC Aii /um` counts only linked gap junctions. Among cells with 75 %
   or more of their gap junctions linked (17 and 13 cells), the AII medians were 2.4 and 5.7 per 100 µm: the
   difference grows, so unlinked gap junctions hid some of it rather than making it.
4. **Look at the trimmed scope too.** Without the cable within 2 µm of an unmarked tip the AII medians were 0.0
   and 1.8 per 100 µm: lower, same direction.
5. **Cells, not gap junctions, are the samples.** The pooled density (all gap junctions with AII cells over all
   cable: 2.6 and 5.4 per 100 µm) weighs long cells more
   ([Report a pooled share or a median of cells](choose-a-pooled-share-or-a-median-of-cells.md)).
6. **What it doesn't say.** A gap junction in Viking is one annotated contact, not a size or a conductance; a
   density is a lower bound wherever annotators missed some. Self gap junctions are left out, not lost: `CBb5`
   cells had 54 and `CBb6` cells 8 on the counted cable. To check them, see
   [Use self gap junctions per class as a tracing-quality check](use-self-gap-junctions-per-class-as-a-tracing-quality-check.md).

Cable, and the IPL depth that picks the range, come from volume positions; locations don't, which is one reason to
match on them as well as on cable. The labels are RC1's
([Which labels to trust](../explanation/which-labels-to-trust.md)); these were the data on 2026-12-12.

<!-- media wanted: per-cell scatter of gap junctions with AII cells per µm against locations, CBb5 and CBb6 in Okabe-Ito colours with different markers, tercile edges as vertical lines; and the AII cells' density against locations. From the three gj_density tables. -->

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| `FileNotFoundError: [Errno 2] No such file or directory: 'rc1_CBb5_gj_density.csv'` | Step 1 ran in another folder, or not yet. | Run it in the folder you started `python` in. |
| `KeyError: '[268, 353] not found in axis'` | The cells are not in your table: they were relabelled, or annotators have since traced them differently. | Find the cells to leave out in your own data (step 2) and drop those. |
| `KeyError: 'To GAC Aii /um'` | The tables were made without `--partner "GAC Aii"`. | Run step 1 again with it. |
| `ZeroDivisionError: division by zero` | No band has cells of both classes. | Use `strata=2`, or report that the classes can't be compared at equal extent. |
| `error: no cell is labelled 'CBB5'; labels must match exactly, including case and spaces` | Labels must match exactly. | Use the class's exact spelling. |
| `ModuleNotFoundError: No module named 'synapse_density'` (or another script) | A helper script is not in the folder. | Download all eight scripts in step 1. |
