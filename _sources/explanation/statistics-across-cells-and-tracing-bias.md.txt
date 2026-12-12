---
page-kind: explanation
sources:
  - connectomes-docs:media/scripts/tracing_bias.py
  - connectomes-docs:media/scripts/synapse_density.py
  - connectomes-docs:media/scripts/ipl_depth.py (depth along Z between surfaces fitted to the boundary marks)
  - connectomes-docs:media/scripts/compare_cell_class.py
  - connectomes-docs:media/scripts/connectivity_matrix.py
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Terminal, OffEdge)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureLink.sql"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (every cell labelled RodBC: Locations, LocationLinks, child Structures and their Locations, NetworkLinks; IPL boundary markers; 2026-12-06)"
---

# Statistics across cells and tracing bias

A number for a cell class (synapses per µm, partners per cell, a depth) is built from cells that were traced and
annotated to different extents. This page explains why the cell, not the synapse, is the unit of a class-level
statistic, how to choose which cells go in, and how unfinished tracing pushes counts in one direction. The worked
example is RC1's rod bipolar cells, where three reasonable-looking choices give ribbon densities that differ by more
than a factor of three.

## One value per cell, not pooled contacts

Two ways of turning per-cell data into a class number look alike and are not:

- **Pooled:** add every cell's contacts and every cell's cable, and divide. Each cell counts in proportion to its
  cable, so a fully traced cell outweighs ten fragments. Any statistic over the pooled contacts (a standard error, a
  test between two classes) treats each synapse as an independent sample. They are not: synapses on one cell share
  its annotators (the people who traced it and marked its contacts in Viking), its stretch of the volume and its
  biology. The sample size is then the number of
  synapses, hundreds or thousands, when the number of independent units is the number of cells.
- **One value per cell:** compute the measure for each cell (its density, its median path distance, its share of
  a partner class), then describe those values: median and interquartile range, or a test with cells as the
  samples. The sample size is the number of cells, which is what the evidence supports.

Use pooled numbers to describe a connection (how many synapses class A makes onto class B in this volume), and
per-cell numbers to describe a class (what a typical cell of class A does). The scripts on this site keep one row
per cell for that reason: `per_cell` in
[Place cells by depth in the retina](../how-to/place-cells-by-depth-in-the-retina.md), the `groupby("Cell")` in
[Measure synapse size and position](../how-to/measure-synapse-size-and-position.md), one row per cell in
[Measure synapse density along a cell](../how-to/measure-synapse-density-along-a-cell.md).

## How incomplete tracing biases counts

An annotation exists where someone looked. Each way tracing can be unfinished moves numbers one way:

| What is unfinished | What it does to the numbers | Where to see it |
|---|---|---|
| A process stops at the volume edge or a damaged section | Counts per cell are too low; the cell is partial | `OffEdge` (locations marked {term}`Off Edge`) and `MaxZ` (the last section traced) from `tracing_extent` in {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` ([Compare the cells of one class](../tutorials/compare-cells-of-one-class.md)) |
| A process stops where the annotator stopped | Counts too low; densities near the tip uncertain | Unmarked tips, the `trimmed` scope in the density how-to |
| A process traced for its shape, its synapses never marked | Cable with no contacts: densities far too low, and "no synapses" that is really "not looked at" | Cells far below their class in the figure below |
| A contact marked, its partner never traced or linked | Partner counts describe the partners someone chose to trace | `Linked %` in [Build a connectivity matrix](../tutorials/build-a-connectivity-matrix.md) |
| A piece of the cell not linked to the rest | Its cable and contacts drop out of the skeleton | `OnUnlinkedPiece`, `LeftOutLocations` from {download}`synapse_density.py <../../media/scripts/synapse_density.py>` ([Measure synapse density along a cell](../how-to/measure-synapse-density-along-a-cell.md)) |
| Narrow labels given mostly to well-traced cells | A class looks more complete than the cells of that type in the volume are | [Which labels to trust](which-labels-to-trust.md) |

None of these adds synapses that are not there. So counts and densities from annotation are lower bounds, and
the bias is largest exactly where the tracing was least careful. Averaging more cells does not remove it; it
only makes a biased number look more precise.

## Worked example: rod bipolar ribbon density in RC1

[Measure synapse density along a cell](../how-to/measure-synapse-density-along-a-cell.md) counts the ribbon
synapses on every RC1 cell labelled `RodBC` (rod bipolar cell), on the cable of its axon terminal
({term}`IPL depth` 0.6 to 1.2). The window runs past 1 because depth comes from a surface fitted through the
annotators' IPL/GCL border marks ({download}`ipl_depth.py <../../media/scripts/ipl_depth.py>`), not from the border
in each image: on 2026-12-08 that surface was off by about 0.04 of the IPL's thickness (leave-one-out), and 4 % of
the rod bipolar ribbons and 2 % of their cable lay at depth 1.0 to 1.1. No ribbon lay past 1.1, so an upper limit of 1.1 or 1.2 counts the same ribbons. At the low end, 7.5 % of the rod bipolar ribbons (104 of 1,392) lay at depth below 0.6 (the 1,392 are the ribbons that sit on a cell's linked skeleton; each takes the depth of the segment it sits on; ribbons off the skeleton or on unlinked pieces are in no count),
outside the window: the densities below count neither those ribbons nor the cable they lie on, so they describe the
terminal from depth 0.6 inward, not the whole cell. Cells with
similar terminal cable, about 50 to 150 µm, fall into two groups: one with about 15 to 40 ribbons, and one with fewer
than 10, many with none. A rod bipolar terminal of that size makes many ribbon synapses, so the lower group is a
group whose ribbons were not annotated, not a group of cells without ribbons.

```{figure} ../_static/figures/tracing-bias/rc1_RodBC_tracing_bias.png
:alt: Two plots, one above the other. Top, a histogram of ribbon synapses per micrometre of terminal cable, one value per RC1 rod bipolar cell: most cells lie below 0.1, a flatter group runs from 0.1 to 0.4, and three vertical lines mark class estimates (0.11, 0.07 and 0.22). Bottom, a scatter plot of each cell's ribbons against its postsynaptic sites: cells with fewer than 10 sites crowd near the origin, cells with 10 or more reach about 40 ribbons.
:width: 90%

RC1 rod bipolar cells: per-cell ribbon density with three class estimates (top), and each cell's ribbon count
against its postsynaptic sites (bottom), from `tracing_bias.py --density rc1_RodBC_density.csv --figure` on the
table `synapse_density.py --label RodBC --depth-range 0.6 1.2` wrote (RC1 OData, 2026-12-06).
```

Text version: Two plots, one above the other. Top, a histogram of ribbon synapses per micrometre of terminal cable, one value per RC1 rod bipolar cell with at least 40 micrometres of cable. Most cells are piled up between 0 and 0.1; a second, flatter group spreads from about 0.1 to 0.4, with one cell near 0.47. Three vertical lines mark class estimates, each named with its value in the legend: a solid black line for the pooled density of all these cells (0.11), a dashed blue line for the median per cell of the same cells (0.07), and a dotted orange line for the median per cell of the cells with 10 or more postsynaptic sites marked (0.22). Bottom, a scatter plot of each cell's ribbon synapses against its postsynaptic sites on the same cable. Hollow grey circles, cells with fewer than 10 postsynaptic sites marked, crowd near the origin with mostly under 10 ribbons, a few higher. Filled orange squares, cells with 10 or more, spread upward to about 40 ribbons and 85 postsynaptic sites.

Three class estimates from the same cells:

- **Pooled, every cell with enough cable** (about 0.11 ribbons per µm). The unannotated cells add cable and no
  ribbons, and pull the number down.
- **Median per cell, the same cells** (about 0.07). Worse: more than half the cells are in the unannotated group,
  so the median falls inside it.
- **Median per cell, cells with 10 or more postsynaptic sites marked** (about 0.22). The postsynaptic sites on a
  rod bipolar terminal are its inputs from amacrine cells, a different structure from the ribbons. A cell whose annotators
  marked those also had its ribbons marked: the bottom panel shows the two counts rising together.

The third rule recovers the annotated group without looking at the ribbon count. A rule that did look at it,
"keep cells with at least 10 ribbons", would give a similar number, but by construction: it removes low
densities whether they are missing annotation or real biology, and no test on the kept cells can tell the
difference. Choose inclusion rules from evidence other than the quantity you measure.

The postsynaptic rule is still a proxy. It measures how carefully a cell was annotated, not whether every ribbon
was found. Before publishing, open a few cells from each side of the cut in Viking and look: are there ribbons in
the image that nobody marked ([Recognise structures in the tissue](recognise-structures.md))? The review
tags that would record this are absent from most RC1 cells ([Which labels to trust](which-labels-to-trust.md)).

## Choosing the cells

Decide which cells go in before you compute the measure, from evidence about the tracing, and write the rule down:

1. **Extent.** Enough cable or sections for the measure to mean something; the soma in the volume if you measure
   from it; not cut at the volume edge in the part you measure.
2. **Annotation.** Contacts of the type you measure were marked, checked by an independent signal (another contact
   type, a review tag) and by eye on a sample.
3. **Class.** The label is a narrow class, not a broad one or a guess with `?`, and the cell looks like its class
   in Viking.

[Check that a class is complete before population statistics](../how-to/check-that-a-class-is-complete-before-population-statistics.md)
runs the extent and label checks for one class and writes one row per cell.

Then report the rule, how many cells it kept and dropped and for what reason, the per-cell values (as a table or
a plot with one point per cell), and the date of the query
([Make an analysis reproducible](../how-to/make-an-analysis-reproducible.md)). A reader who disagrees with the rule
can then apply their own.

To run the comparison above for another class or contact type, see the options in
{download}`tracing_bias.py <../../media/scripts/tracing_bias.py>`; it reads the table
`synapse_density.py --label <class>` writes.
