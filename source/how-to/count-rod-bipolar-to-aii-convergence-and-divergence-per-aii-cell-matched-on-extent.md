---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/convergence_by_extent.py (per_cell: Locations for postsynaptic cells, Outputs for presynaptic cells, Whole, Band by equal-count bands of whole cells, Synapses per partner; draw)"
  - "connectomes-docs:media/scripts/convergence.py (pathway: Convergence, Divergence, Inputs, Outputs, Linked %, Sections, OffEdge, Fragment partners; MIN_SECTIONS, MIN_LINKED)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (tracing_extent: Locations)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes, StructureSpatialCaches and Locations of the RodBC and GAC Aii cells; 2026-12-07)"
  - "Papers:22498714.pdf (Marc et al. 2012, Curr Opin Neurobiol: rod bipolar contacts of four adjacent AII cells in RC1)"
---

# Count rod bipolar to AII convergence and divergence, per AII cell, matched on extent

Count, for each RC1 AII amacrine cell (`GAC Aii`), how many rod bipolar cells (`RodBC`) make a linked synapse onto
it, and for each rod bipolar cell how many AII cells it reaches, and compare each cell only with cells traced about
as far. No account and no Viking.

[Measure convergence and divergence of a pathway](measure-convergence-and-divergence-of-a-pathway.md) defines
{term}`convergence` and {term}`divergence`, gives class estimates under rules on the linked share, and plots the
counts against it. Read it first. This page adds each cell's {term}`tracing extent` and puts the cells in bands of
it, because a partly traced cell has fewer partners whatever its biology.

## What the script measures

`convergence_by_extent.py` runs `convergence.pathway` and adds one extent measure per side:

| Side | Count | Extent | Why this extent |
|---|---|---|---|
| AII cell | Convergence: rod bipolar cells with a linked synapse onto it | Locations drawn on the cell | Its rod bipolar input sits on dendrites deep in the IPL; a cell traced less far has fewer of them drawn |
| Rod bipolar cell | Divergence: AII cells it makes a linked synapse onto | Ribbon synapses drawn on the cell (`Outputs`) | Rod bipolar cells span a similar number of locations; what differs is how much of the axon terminal, with its ribbons, was drawn |

Only **whole** cells are put in bands: they span 100 sections or more and have no location marked off the edge
(the rule of the convergence page). The bands hold equal numbers of cells (three by default, `--bands`). It also
gives each cell's **synapses per partner**: its linked rod bipolar to AII synapses divided by its partners.

The ribbon count is an extent measure for divergence, but not a free one: a rod bipolar cell with one ribbon drawn
can reach one AII cell at most. Read the lowest band as "terminal not traced", not as biology.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/convergence_by_extent.py
:language: python
:start-after: "# [bands]"
:end-before: "# [/bands]"
```

## 1. Count per cell

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`convergence_by_extent.py <../../media/scripts/convergence_by_extent.py>`,
   {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it (under a minute):

   % check: run
   ```console
   python convergence_by_extent.py --pre RodBC --post "GAC Aii" --out . --figure
   ```

It writes:

| File | Holds |
|---|---|
| `rc1_convergence_by_extent_RodBC_GACAii_post.csv` | One row per AII cell: the convergence page's columns, plus `Locations`, `Whole`, `Synapses per partner` and `Band` (empty for cells that are not whole). |
| `rc1_convergence_by_extent_RodBC_GACAii_pre.csv` | One row per rod bipolar cell, the same with `Outputs` as extent. |
| `rc1_convergence_by_extent_RodBC_GACAii_bands.csv` | One row per side and band: cells, extent range, median count, its interquartile range, maximum and median `Linked %`. |
| `rc1_convergence_by_extent_RodBC_GACAii_bands.png` | The figure below. |

`--pre` and `--post` take any other pathway, as on the convergence page.

## 2. Read the bands

```{figure} ../_static/figures/convergence-by-extent/rc1_convergence_by_extent_RodBC_GACAii_bands.png
:alt: Two scatter plots, one above the other, one point per cell, dotted vertical lines at the band edges and a black bar at each band's median. Hollow grey circles are fragments, blue circles whole cells with fewer contacts linked, orange squares whole cells with most linked. Top, rod bipolar cells onto one AII cell against locations; bottom, AII cells per rod bipolar cell against ribbons. Medians rise with band. Numbers in the text version below.
:width: 90%

Convergence of rod bipolar cells onto each AII cell against its locations (top) and divergence of each rod bipolar
cell onto AII cells against its ribbon synapses drawn (bottom); counts spread up or down by up to 0.15 so that ties
stay visible. From `convergence_by_extent.py --pre RodBC --post "GAC Aii" --figure` (RC1 OData, 2026-12-07).
```

Text version: Two scatter plots, one above the other, one point per cell, with dotted vertical lines at the band edges and a black bar at each band's median. Hollow grey circles are fragments or cells with a location off the edge; blue circles are whole cells with under 70 percent of their contacts linked; orange squares are whole cells with 70 percent or more linked. Top, rod bipolar cells onto one AII cell against locations on the AII cell, log scale from 3 to about 5000: fragments below 300 locations have 0 to 2 partners; band medians rise from 1 (about 200 to 1000 locations) to 4 (1000 to 1900) to 8.5 (2000 to 4800); the three orange squares, all above 3900 locations, have 10, 14 and 17. Bottom, AII cells reached by one rod bipolar cell against ribbon synapses drawn on it, log scale from 1 to 43: band medians 1, 2 and 3; most orange squares with 25 or more ribbons reach 3 to 6 AII cells.

On 2026-12-07 (196 connected pairs; 35 of 62 AII cells and 92 of 103 rod bipolar cells whole):

| Count | Band | Cells | Extent | Median | IQR | Max | Median linked % |
|---|---|---|---|---|---|---|---|
| Convergence | 1 | 12 | 222 to 983 locations | 1 | 0-2 | 4 | 24 |
| Convergence | 2 | 11 | 985 to 1910 locations | 4 | 2.5-5 | 10 | 25 |
| Convergence | 3 | 12 | 1960 to 4837 locations | 8.5 | 6.5-10 | 17 | 43 |
| Divergence | 1 | 31 | 1 to 5 ribbons | 1 | 0-1 | 2 | 60 |
| Divergence | 2 | 30 | 5 to 24 ribbons | 2 | 1-2 | 3 | 67 |
| Divergence | 3 | 31 | 25 to 43 ribbons | 3 | 3-4 | 6 | 84 |

1. **Convergence rises with extent at every step.** An AII cell in the top band has a median of 8.5 rod bipolar
   partners, one in the lowest band 1. No band is flat, so even the top band is not yet the full count: report it
   as a lower bound and give its extent range.
2. **Within the top band, linking still matters.** The three AII cells with all their inputs linked (514, 3679,
   2610) have 17, 14 and 10 partners; the other nine, at 26 to 53 % linked, have 5 to 10. The fully linked cells
   agree with the 11.5 ± 3.7 rod bipolar cells per AII cell that Marc et al. (2012) report for four adjacent,
   carefully linked AII cells in RC1.
3. **Divergence is low where the terminal was not drawn.** Rod bipolar cells with 25 or more ribbons drawn reach a
   median of 3 AII cells (up to 6); those in the lowest band, 1 to 5 ribbons, reach 1. A third of the whole rod bipolar cells are in
   that lowest band: their terminal was barely traced.
4. **Synapses per partner rise with extent too.** In the top AII band the cells with their inputs fully linked
   have 8 to 10 synapses from each rod bipolar partner; the median AII cell in the lower bands has about 2. A
   partly traced pair looks like a weak connection.

## 3. Look at the cells of one band

Start `python` in the folder and paste. It lists the AII cells of the top band with their counts:

% check: run
```python
import pandas as pd
post = pd.read_csv("rc1_convergence_by_extent_RodBC_GACAii_post.csv", index_col="Cell")
top = post[post["Whole"] & (post["Band"] == post["Band"].max())]
print(top.sort_values("Locations", ascending=False)[["Locations", "Linked %", "Convergence", "Synapses per partner"]])
```

Every ID opens in Viking ([Find a cell](find-a-cell.md)). Before you report a cell's convergence, check in Viking
that its rod bipolar input region, deep in the IPL, is traced and that its postsynaptic sites there are linked.

## What incomplete tracing does to both counts

Every connected pair counts once in convergence and once in divergence (196 pairs, so the AII cells' convergence and
the rod bipolar cells' divergence each add up to 196). A pair that is missing lowers both counts at once: one AII
cell's convergence and one rod bipolar cell's divergence. A pair goes missing in three ways:

| What is incomplete | Convergence (per AII cell) | Divergence (per rod bipolar cell) |
|---|---|---|
| The AII cell's dendrites in the rod bipolar stratum are not traced | Low on that cell | Low on every rod bipolar cell over it |
| The rod bipolar cell's axon terminal is not traced (few ribbons drawn) | Low on every AII cell under it | Low on that cell |
| The synapse is drawn but not linked | Low | Low |
| A rod bipolar terminal is traced as its own {term}`fragment` | **High**: one real cell counts as two partners | Split between the two pieces |

So matching on one side's extent is not enough: a fully traced AII cell surrounded by barely traced rod bipolar
terminals still shows low convergence. Two checks:

- **For convergence**, the convergence page's `Fragment partners` column and its pairs table list each AII cell's
  partners that are fragments. Look at the partner rod bipolar cells' `Outputs` in the `_pre.csv` file: partners
  with few ribbons drawn point to a region where the terminals were not traced.
- **For divergence**, look at the AII cells under a rod bipolar cell: if they are in the lowest convergence band or
  not whole, the rod bipolar cell's divergence is low for that reason.

Neither count is a density: partners do not grow in proportion to extent, because a cell's partners stop growing
when its arbor is traced. Don't divide convergence by locations; compare within bands.

## Read it with care

- **Only linked synapses count**, as on the convergence page. Every number is a lower bound.
- **The volume edge.** Whole cells have nothing marked off the edge, but annotators did not always mark it
  (the convergence page's Limits). An AII cell near the side of the volume loses the rod bipolar cells beyond it.
- **Bands are relative.** Equal-count bands split this volume's cells. Give the extent range of the band you report,
  not only its number.
- **Labels are annotators' labels** ([Which labels to trust](../explanation/which-labels-to-trust.md)). Cells
  labelled `GAC Aii?` or `RodBC?` are left out.
- **Locations don't depend on volume positions**, so this page is not affected by the stale RC1 positions
  ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

Record the date and the classes you queried ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `convergence_by_extent.py: error: no linked synapse from a cell labelled 'RodBc' onto one labelled 'GAC Aii'; labels must match exactly, including case and spaces` | A label is misspelled, or the pathway has no linked synapse | Labels are case- and space-sensitive; quote labels with spaces |
| `convergence_by_extent.py: error: 35 whole cells on the post side; --bands must be 1 to 35` | `--bands` is higher than the number of whole cells | Lower `--bands`; with few whole cells, use 2 or 3 |
| `ModuleNotFoundError: No module named 'convergence'` (or another script) | A shared script is not in the folder | Download all six scripts (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib | Install it (step 1), or leave out `--figure` |
| The numbers differ from this page | Annotators have traced and linked more since 2026-12-07 | Nothing: the script reads the current data |

## References

- Marc RE, Jones BW, Lauritzen JS, Watt CB, Anderson JR (2012) Building retinal connectomes. *Current Opinion in
  Neurobiology* 22(4): 568-574. [doi:10.1016/j.conb.2012.03.011](https://doi.org/10.1016/j.conb.2012.03.011).
- [Webvision](https://www.webvision.pitt.edu/): the rod pathway through rod bipolar and AII amacrine cells.
