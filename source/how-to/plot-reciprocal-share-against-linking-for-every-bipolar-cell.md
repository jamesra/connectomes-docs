---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/reciprocal_linking_scatter.py (on_off_cells, summary, draw)
  - connectomes-docs:media/scripts/reciprocal_ribbons.py (reciprocal_partners, per_cell, NEAR_UM, MIN_LINKED_SITES)
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links: Counted; cell-to-itself links left out)"
  - connectomes-docs:media/scripts/colorblind_check.py
  - "Rehearsal 2026-12-12, RC1 OData after the volume-position update: reciprocal_linking_scatter.py --out . --figure (figure and table redrawn)"
  - connectomes-docs:source/how-to/compare-on-and-off-bipolar-classes-on-the-reciprocal-share.md
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; Structures and StructureLinks of the whole volume; Locations of the ribbon halves and linked conventional inputs of every cell labelled CBa… or CBb…; 2026-12-07)"
---

(reciprocal-linking-scatter)=
# Plot reciprocal share against linking for every bipolar cell

Draw one point per RC1 cone {term}`bipolar cell`: its share of ribbon release sites with a
{term}`reciprocal synapse`, against how much of the cell is linked, OFF (`CBa…`) and ON (`CBb…`) cells apart. The
plot shows at a glance whether a cell's value is set by its circuit or by its missing links. No account and no Viking.

What counts as reciprocal, and why linking biases it, is on
[Compare ON and OFF bipolar classes on the reciprocal share](compare-on-and-off-bipolar-classes-on-the-reciprocal-share.md);
this page draws the cells that comparison uses, and is not a test.

(reciprocal-linking-scatter-steps)=
## Steps

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`reciprocal_linking_scatter.py <../../media/scripts/reciprocal_linking_scatter.py>`,
   {download}`reciprocal_ribbons.py <../../media/scripts/reciprocal_ribbons.py>`,
   {download}`ribbon_partners.py <../../media/scripts/ribbon_partners.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run the script. It reads every link of the volume once, then the ribbons and inputs of each `CBa…` and `CBb…`
   label (one to two minutes):

   % check: run
   ```console
   python reciprocal_linking_scatter.py --out . --figure
   ```

   It writes `rc1_on_off_reciprocal_linking.csv` (one row per cell with a linked release site) and
   `rc1_reciprocal_linking.png`, and prints one line per group. On 2026-12-12:

   ```text
              Cells  Cells (10+ linked sites)  rho with InputsLinked %  rho with RibbonHalvesLinked %
   OFF (CBa)    198                        15                     0.76                           0.27
   ON (CBb)     174                        96                     0.38                           0.11
   ```

   `rho` is the rank (Spearman) correlation of `Reciprocal %` with each linking share, over the cells with 10 or
   more linked sites.

4. Open the PNG. Before you use it in a talk or paper, check it for colour-blind readers
   ([Check a figure for colour-blind readers](https://github.com/jamesra/connectomes-docs/blob/main/maintenance/how-to/check-a-figure-for-colour-blind-readers.md)); the groups differ in
   both colour and marker shape.

(reciprocal-linking-scatter-read)=
## Read the plot

```{figure} ../_static/figures/reciprocal-ribbons/rc1_reciprocal_linking.png
:alt: Two scatter plots side by side with a shared vertical axis, the reciprocal share of each RC1 cone bipolar cell's linked release sites. Horizontal axes: share of inputs linked (left) and share of ribbon halves linked (right). OFF cells are orange squares, ON cells blue circles; cells with enough linked sites are large, filled and outlined, the rest small and hollow. Details in the text version below.
:width: 100%

Reciprocal share against inputs linked (left) and ribbon halves linked (right), one point per RC1 cone bipolar
cell, from `reciprocal_linking_scatter.py --figure` (RC1 OData, 2026-12-12).
```

Text version: Two scatter plots side by side with a shared vertical axis, the reciprocal share of each RC1 cone bipolar cell's linked release sites from 0 to 100 per cent. The left plot's horizontal axis is the share of the cell's inputs that are linked, the right plot's the share of its ribbon halves that are linked, both 0 to 100 per cent. OFF cells (CBa labels) are orange squares and ON cells (CBb labels) blue circles; cells with 10 or more linked sites are filled and outlined in black, cells with fewer are small and hollow. The hollow points lie mostly on the rows at 0, 33, 50 and 100 per cent. The 15 filled orange squares sit between 7 and 42 per cent of inputs linked and rise from about 0 to 60 per cent reciprocal as more inputs are linked. The filled blue circles form two groups on the left plot, one between 0 and 35 per cent of inputs linked with reciprocal shares from 0 to 50 per cent, and one between 55 and 100 per cent with shares mostly from 10 to 40 per cent.

| What you see | What it means |
|---|---|
| Hollow points on the rows at 0, 33, 50 and 100 % | Cells with fewer than 10 linked sites. A share of 1 of 2 or 0 of 3 sites says little; leave them out of a comparison. |
| A filled group rising from left to right on the left plot | The share follows input linking: a return is found only where the cell's input from the partner is linked. In RC1 the OFF cells do this (rho 0.76); their values are a floor, not a measurement. |
| A flat filled group | The share does not depend on linking; the group's median is a fair estimate. ON cells with half or more of their inputs linked lie mostly between 10 and 40 %. |
| Groups that cover different linking ranges | They can't be compared directly. All 15 OFF cells have less than half their inputs linked; compare them only with ON cells in the same range, as the reciprocal page does. |
| Little slope on the right plot | The ribbon link is in both the share's numerator and denominator, so ribbon linking moves it less than input linking. |

To find one cell, look up its point in `rc1_on_off_reciprocal_linking.csv` (`Cell`, `Label`, `LinkedSites`,
`Returns`, and the three shares) and open it in Viking ([Find a cell](find-a-cell.md)).

(reciprocal-linking-scatter-next)=
## Next

- Test ON against OFF with cells as samples, and match linking ranges:
  [Compare ON and OFF bipolar classes on the reciprocal share](compare-on-and-off-bipolar-classes-on-the-reciprocal-share.md).
- Choose an inclusion rule from the plot, then write it down before testing:
  {ref}`Measure linking completeness per class <linking-completeness-rules>`.
- Link more of a class's inputs, so its points move right:
  [Find your cells' unlinked synapse halves](find-your-cells-unlinked-synapse-halves-across-the-volume.md).

(reciprocal-linking-scatter-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'reciprocal_ribbons'` (or another script) | A script is not in the folder | Download all six scripts into one folder (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib | Install it (step 1), or run without `--figure` for the CSV only |
| `<label>: nothing to measure; skipped` | No ribbon of that label is linked with a linked input on the same cell | Expected for rarely linked labels |
| `requests.exceptions.ReadTimeout` | The OData service was slow | Run the script again |
