---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/aii_coupling_extent_figure.py (MIN_CABLE_UM, N_BOOT, aii_cells, trend: least squares on log10 locations, bootstrap over cells; fit_all: slope per tenfold locations, Spearman, residuals; draw)"
  - "connectomes-docs:media/scripts/gap_junction_density.py (run: scope all, GapJunctions /um and To GAC Aii /um, self gap junctions left out)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (class_cells: exact label match)"
  - "connectomes-docs:source/how-to/compute-gap-junction-coupling-density-per-um-of-cable-matched-on-extent.md (the densities and the AII bands; linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (every cell labelled GAC Aii: Locations, LocationLinks, child structures and their Locations; all Structures and StructureLinks; 2026-12-07)"
  - "Rehearsal 2026-12-12, RC1 OData after the volume-position update: aii_coupling_extent_figure.py --out . --figure (figure, table and residual cells redrawn)"
---

# Plot AII coupling density against tracing extent, per cell

Draw one point per RC1 AII amacrine cell (label `GAC Aii`): its {term}`gap junction`s per 100 µm of cable against
its {term}`tracing extent`, with a fitted trend and its 95 % band, and get each cell's distance from the trend. Use
it before you compare AII cells with each other. No account and no Viking.

[Compute gap-junction coupling density per µm of cable, matched on extent](compute-gap-junction-coupling-density-per-um-of-cable-matched-on-extent.md)
defines the densities and shows, in bands of extent, that an AII cell's density rises with how far it was traced
(its step 5). This page plots that per cell and puts a number on the slope.

## 1. Make the figure

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`aii_coupling_extent_figure.py <../../media/scripts/aii_coupling_extent_figure.py>`,
   {download}`gap_junction_density.py <../../media/scripts/gap_junction_density.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Try four cells first (under a minute):

   % check: run
   ```console
   python aii_coupling_extent_figure.py --cell 223 --cell 476 --cell 7861 --cell 5464 --out .
   ```

   With four cells the slope's 95 % interval runs from far below 0 to far above it: a trend needs the class.
4. Run the whole AII class (about four minutes: it measures every cell's cable and gap junctions):

   % check: skip takes about four minutes for 74 cells; run by hand on 2026-12-12
   ```console
   python aii_coupling_extent_figure.py --out . --figure
   ```

   If you already have `rc1_GAC_Aii_gj_density.csv` from the density page (made with `--partner "GAC Aii"`), reuse
   it; this takes seconds:

   % check: skip needs the AII density table
   ```console
   python aii_coupling_extent_figure.py --table rc1_GAC_Aii_gj_density.csv --out . --figure
   ```

It prints one row per density and writes:

| File | Holds |
|---|---|
| `rc1_aii_coupling_extent.csv` | One row per AII cell with 100 µm of cable or more: `Cable_um`, `Locations`, `GapJunctions`, `Linked %`, both densities per 100 µm, and each density's `residual`. |
| `rc1_aii_coupling_extent.png` | The figure below. |

Cells with less than 100 µm of cable are left out (`--min-cable` changes it): three gap junctions on 50 µm is a
density of 6 per 100 µm, and one more makes it 8.

## 2. Read the figure

```{figure} ../_static/figures/aii-coupling-extent/rc1_aii_coupling_extent.png
:alt: A scatter plot of gap junctions per 100 micrometres of cable (vertical) against locations on each AII cell (horizontal, log scale). Each cell appears twice: a blue circle for every gap junction and an orange square for those linked to another AII cell. A solid blue line and a dashed orange line, each with a pale band, rise with extent; the orange line is lower. Numbers in the text version below.
:width: 100%

Gap junctions per 100 µm of cable for each RC1 AII cell with 100 µm of cable or more (39 cells), against its
locations. Blue circles and solid line: every gap junction, self gap junctions left out. Orange squares and dashed
line: those linked to another AII cell. Lines: least-squares fit against the logarithm of locations; bands: 95 % from
2000 bootstrap resamples of cells. From `aii_coupling_extent_figure.py --figure` (RC1 OData, 2026-12-12).
```

Text version: A scatter plot. The horizontal axis is the number of locations on each AII cell, on a log scale from about 200 to 5000; the vertical axis is gap junctions per 100 µm of cable, 0 to 17. Each cell appears twice: a blue circle for every gap junction and an orange square for gap junctions linked to another AII cell. A solid blue line with a pale blue band rises from about 0.5 at 210 locations to about 13 at 4800. A dashed orange line with a pale orange band rises from 0 at about 400 locations to about 6 at 4800. Many orange squares sit at 0 below 1000 locations; the points scatter widely around both lines.

On 2026-12-12 the script printed:

| Density | Cells | Rise per tenfold more locations (per 100 µm) | 95 % interval | Spearman's rho |
|---|---|---|---|---|
| Every gap junction | 39 | 9.2 | 6.8 to 11.5 | 0.77 |
| Linked to another AII cell | 39 | 6.0 | 3.8 to 8.6 | 0.74 |

- **Both densities rise with extent, and the interval is far from 0.** A cell with ten times more locations has
  about 9 more gap junctions per 100 µm. That is larger than the median density of the least-traced third of the
  cells (3.7 per 100 µm, step 5 of the density page).
- **The AII-to-AII density is 0 for most cells under about 1000 locations.** Their AII neighbours' halves were not
  traced and linked yet, so a link cannot exist. This density measures linking as much as coupling.
- **The scatter around the line is wide.** Between about 1300 and 2500 locations, cells range from 4 to 14 gap
  junctions per 100 µm. Part of that is the cell, part is where on the cell the annotators worked.
- **The line is a description, not a law.** Below about 400 locations the dashed line falls under 0; there are only a few cells
  there, and a density can't be negative. Read the trend where the points are.

## 3. What the trend means for comparing AII cells

The density of a well-traced AII cell and a sparsely traced one differ mostly because of the tracing, so:

1. **Don't rank AII cells by raw density.** The ranking would mostly be a ranking by extent.
2. **Compare a cell with cells traced as far as it was.** The `residual` columns hold each cell's density minus the
   trend's at its own extent. A cell with a residual of -3.5 makes 3.5 fewer gap junctions per 100 µm than AII
   cells of its extent; one of +3.5 makes more. Start `python` in the folder and paste:

   % check: skip needs rc1_aii_coupling_extent.csv from step 1
   ```python
   import pandas as pd
   cells = pd.read_csv("rc1_aii_coupling_extent.csv", index_col="Cell")
   columns = ["Locations", "Cable_um", "GapJunctions /100um", "GapJunctions /100um residual", "Linked %"]
   print(cells.sort_values("GapJunctions /100um residual")[columns].head(8))
   ```

   On 2026-12-12 the lowest residuals were cells 4835, 7564, 7861, 284 and 7157 (about -3 to -4.5 per 100 µm each,
   with 1330 to 2196 locations). A low residual is a reason to open the cell in Viking
   ([Find a cell](find-a-cell.md)): look for gap junctions that are visible but not annotated before you call the
   cell weakly coupled.
3. **Or compare within bands of extent.** For a comparison between groups of AII cells (for example, cells near the
   centre against cells near the edge of the volume), match the groups on extent as in
   [Match cells on tracing extent before comparing rates between classes](match-cells-on-tracing-extent-before-comparing-rates-between-classes.md),
   with cells as samples.
4. **Or report the best-traced cells alone, and say so.** For example the top third by locations (about 1900 or
   more on 2026-12-12); name the cut in your methods, because a density from those cells is higher than one from
   the whole class.
5. **Say what the residual leans on.** The trend is fitted on the same cells it judges, and on a straight line in
   the logarithm of locations; with few cells, one cell can move it (the four-cell try in step 1 shows how wide the
   interval gets). Run again with another `--min-cable` and compare: if a cell's residual changes sign, don't draw
   a conclusion from it.

## 4. Read it with care

- **Locations measure annotation effort, not the cell's true size.** A cell with many locations is drawn densely,
  not necessarily large. Matching on cable as well
  ([Compute gap-junction coupling density](compute-gap-junction-coupling-density-per-um-of-cable-matched-on-extent.md),
  step 4) checks that the result does not depend on the choice.
- **Cable comes from volume positions** and is an upper estimate: each section's shape is placed by hand, so the path
  zig-zags a little between sections. The densities are approximate; the location counts are not affected.
- **A gap junction is one annotated contact**, not a size or a conductance, and {term}`self gap junction`s are left
  out ([Use self gap junctions per class as a tracing-quality check](use-self-gap-junctions-per-class-as-a-tracing-quality-check.md)).
- **The label is RC1's** ([Which labels to trust](../explanation/which-labels-to-trust.md)): cells labelled
  `GAC Aii?` are not in the plot.

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| `error: the table has no 'To GAC Aii /um' column; make it with --partner "GAC Aii"` | The `--table` was made without `--partner "GAC Aii"`. | Run `gap_junction_density.py` again with it, or leave out `--table`. |
| `error: 2 cells have 100 µm of cable or more; a trend needs at least 3` | Too few cells with `--cell`, or `--min-cable` set high. | Give more cells, or lower `--min-cable`. |
| `ModuleNotFoundError: No module named 'gap_junction_density'` (or another script) | A helper script is not in the folder. | Download all eight scripts in step 1. |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib. | Install it (step 1), or leave out `--figure`. |
| `FileNotFoundError: [Errno 2] No such file or directory: 'rc1_aii_coupling_extent.csv'` | Step 1 ran in another folder, or not yet. | Run it in the folder you started `python` in. |
