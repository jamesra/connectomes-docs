---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/terminal_completeness.py (terminals: Ribbons, Linked %, Inputs, Inputs linked %, Sections, OffEdge, Divergence, Synapses, Status; rules; sweep; MIN_RIBBONS)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links: children Counted, PRE, POST; cell_classes: doubtful labels unlabelled)"
  - "connectomes-docs:media/scripts/convergence.py (MIN_SECTIONS, MIN_LINKED; pathway: Divergence)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (tracing_extent: MinZ, MaxZ, OffEdge)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes, StructureSpatialCaches and Locations of the RodBC cells; 2026-12-07)"
---

# Check rod bipolar terminal completeness before a rod pathway analysis

Before you count what rod bipolar cells (`RodBC`) do in RC1, find out which of them have their axon terminal drawn
and linked, decide which to leave out, and see how far that choice moves the result. The example result is
divergence onto AII amacrine cells (`GAC Aii`). Read-only: the script reads RC1's public OData service; no account
and no Viking.

A rod bipolar cell makes its ribbon synapses only on its {term}`axon terminal`, deep in the IPL. In RC1 many rod
bipolar cells were traced from soma to terminal as a skeleton, but their ribbons were drawn on only some of them. A
cell whose terminal has no ribbons drawn reaches no AII cell in the data, whatever it does in the tissue.
[Count rod bipolar to AII convergence and divergence, per AII cell, matched on extent](count-rod-bipolar-to-aii-convergence-and-divergence-per-aii-cell-matched-on-extent.md)
compares cells within bands of ribbons drawn. This page decides which cells enter an analysis at all.

## What the script measures

`terminal_completeness.py` reads every structure and link once and gives each rod bipolar cell:

| Column | What it counts | What it tells you |
|---|---|---|
| `Ribbons` | Ribbon synapses drawn on the cell | Whether the terminal's output was annotated |
| `Linked %` | Share of those ribbons linked to a partner on another cell | Whether the partners were found |
| `Inputs`, `Inputs linked %` | Postsynaptic sites drawn on the cell, mostly amacrine feedback onto the terminal | A second sign that someone annotated the terminal, independent of the ribbons |
| `Sections`, `OffEdge` | Sections spanned; locations marked off the edge | Fragments and cells the volume cuts |
| `Divergence`, `Synapses` | AII cells it makes a linked synapse onto, and those synapses | The result you are about to analyse |

Each cell then gets one `Status`, decided without looking at `Divergence`:

| Status | Rule |
|---|---|
| `fragment` | Spans fewer than 100 sections |
| `off the edge` | A location is marked off the edge |
| `terminal not drawn` | Fewer than 20 ribbons drawn (`--min-ribbons`) |
| `terminal not linked` | Under 70 % of its ribbons linked (`--min-linked`) |
| `complete` | None of the above |

The section and linking rules are the ones of
[Measure convergence and divergence of a pathway](measure-convergence-and-divergence-of-a-pathway.md). The rules
are applied in the order of the table: a cell is given the first status it meets.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/terminal_completeness.py
:language: python
:start-after: "# [cells]"
:end-before: "# [/cells]"
```

## 1. Run the check

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`terminal_completeness.py <../../media/scripts/terminal_completeness.py>`,
   {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it (under a minute):

   % check: run
   ```console
   python terminal_completeness.py --pre RodBC --post "GAC Aii" --out . --figure
   ```

It prints how many cells have each status and the rules table, and writes:

| File | Holds |
|---|---|
| `rc1_RodBC_terminals.csv` | One row per rod bipolar cell with a contact: the columns above and `Status`. |
| `rc1_RodBC_terminal_rules.csv` | One row per inclusion rule: cells kept, their median divergence, its interquartile range, maximum, median ribbons, and the share of the pathway's linked synapses they carry. |
| `rc1_RodBC_terminal_sweep.csv` | One row per ribbon cut from 0 up: whole cells kept, and their median and quartiles of divergence. |
| `rc1_RodBC_terminals.png` | The figure below. |

## 2. Read which terminals are drawn

```{figure} ../_static/figures/terminal-completeness/rc1_RodBC_terminals.png
:alt: Three panels, one above the other. Top, one point per rod bipolar cell: ribbons drawn against share of ribbons linked, with dotted threshold lines; marker shape and colour give terminal status, and complete terminals fill the upper right. Middle, median AII cells reached per rod bipolar cell against the ribbon cut. Bottom, whole cells kept falls as the cut rises. Numbers in the text version below.
:width: 90%

Rod bipolar cells by ribbons drawn and the share linked (top), and what the ribbon cut does to their divergence onto
AII cells (middle) and to the number of whole cells kept (bottom). Counts spread sideways by up to 0.3 so that ties
stay visible. From `terminal_completeness.py --pre RodBC --post "GAC Aii" --figure` (RC1 OData, 2026-12-07).
```

Text version: Three panels, one above the other. Top, one point per rod bipolar cell, ribbon synapses drawn from 0 to 43 against ribbons linked from 0 to 100 percent, with a dotted vertical line at 20 ribbons and a dotted horizontal line at 70 percent. Light blue triangles, terminal not drawn (67 cells), crowd below 10 ribbons at every linked share, many at 0 or 100 percent; a few lie between 10 and 17. Dark blue circles, terminal not linked (14), lie between 20 and 36 ribbons at 20 to 69 percent linked. Orange squares, complete (22), lie between 21 and 43 ribbons at 70 to 98 percent. Grey hollow circles and crosses for fragments and cells off the edge are few, at low ribbon counts. Middle, AII cells reached by one rod bipolar cell against the fewest ribbons a whole cell needs to be kept: the median is 2 with no cut, 3 from a cut of 6 to 30 ribbons, and jumps between 3 and 6 above 30, where few cells remain; the grey interquartile band is 3 to 4 from a cut of 10 to 30. Bottom, whole cells kept falls from 103 with no cut to 42 at 10 ribbons, 36 at 20 and 27 at 30.

On 2026-12-07 (114 rod bipolar cells with a contact):

| Status | Cells | Median ribbons | Median inputs | Median divergence |
|---|---|---|---|---|
| `fragment` | 6 | 2.5 | 1.5 | 1 |
| `off the edge` | 5 | 8 | 9 | 1 |
| `terminal not drawn` | 67 | 4 | 6 | 1 |
| `terminal not linked` | 14 | 29.5 | 29 | 3 |
| `complete` | 22 | 35.5 | 47.5 | 3 |

1. **Most rod bipolar cells have no terminal drawn.** Of the 103 whole cells, 61 have under 10 ribbons drawn
   and 36 have 20 or more; only 6 lie between. The two groups also differ in their inputs (median 6 against 29 to
   48), so the low counts are cells whose terminal was not annotated, not cells with small terminals.
2. **The ribbon cut matters; its exact value does not.** With every whole cell kept, the median divergence is 2.
   Any cut from 6 to 30 ribbons gives 3, with quartiles 3 to 4 from 10 ribbons up. Above 30 ribbons too few cells
   remain for a stable median. Pick the cut from the gap in the top panel, not from the result.
3. **The linking rule moves the result less.** Cells with their terminal drawn but under 70 % linked reach a median
   of 3 AII cells, as the complete cells do. The complete cells reach more at the top (mean 3.7 against 2.9), so a
   divergence that rests on poorly linked cells is a lower bound.

## 3. See how the choice moves the result

The rules table, on 2026-12-07:

| Rule | Cells | Median divergence | IQR | Pathway synapses |
|---|---|---|---|---|
| Every cell with a contact | 114 | 1 | 1-3 | 100 % |
| Spans 100 sections or more, nothing off the edge | 103 | 2 | 1-3 | 97 % |
| … and 20 ribbons or more drawn | 36 | 3 | 3-4 | 82 % |
| … and 70 % or more of them linked | 22 | 3 | 3-4.75 | 63 % |

`Pathway synapses` is the share of all linked rod bipolar to AII synapses that the kept cells make. Leaving out the
cells with no terminal drawn loses few synapses (they made few), but it changes the median from 2 to 3. The linking
rule then costs a further fifth of the synapses for no change in the median.

To see the cells of one status, start `python` in the folder and paste:

% check: run
```python
import pandas as pd
cells = pd.read_csv("rc1_RodBC_terminals.csv", index_col="Cell")
print(cells[cells["Status"] == "terminal not linked"].sort_values("Linked %")[["Ribbons", "Linked %", "Inputs", "Divergence"]])
```

Every ID opens in Viking ([Find a cell](find-a-cell.md)). A `terminal not linked` cell is the cheapest to fix: its
ribbons are drawn and need only their partners linked.

## Which cells to leave out

| Your analysis | Leave out | Keep, and say so |
|---|---|---|
| Divergence, or any per-cell count of a rod bipolar cell's outputs | `fragment`, `off the edge`, `terminal not drawn` | `terminal not linked`, reported as a lower bound; or match on ribbons drawn ([the convergence-by-extent page](count-rod-bipolar-to-aii-convergence-and-divergence-per-aii-cell-matched-on-extent.md)) |
| Synapses per partner, ribbon partners per ribbon | Also `terminal not linked` | Only `complete` |
| Convergence onto AII cells | No rod bipolar cell: every linked partner is real | The share of rod bipolar cells over the AII cell whose terminal is not drawn; their missing synapses lower its convergence |
| Ribbon counts per terminal | `terminal not drawn` | Count release sites, not ribbons ([Compare ribbon counts per terminal between two classes](compare-ribbon-counts-per-terminal-between-two-classes.md)) |

Report the rule, the cut and how many cells it kept. If a conclusion holds only under one rule, say so.

## Read it with care

- **The cut uses ribbons, which are also the means of divergence.** A cell with few ribbons drawn can reach few AII
  cells. That is why the cut is read from the gap between the two groups and checked with the inputs, and why the
  sweep shows the result at every cut.
- **Ribbons are counted on the whole cell.** A ribbon drawn on a separate, unlinked piece of the terminal belongs to
  that piece, not to the cell, and is not counted.
- **Only linked synapses count**, as on the convergence page. Every divergence is a lower bound.
- **Labels are annotators' labels** ([Which labels to trust](../explanation/which-labels-to-trust.md)). Cells
  labelled `RodBC?` are left out.
- **Counts don't depend on volume positions**, so the stale RC1 positions
  ({ref}`RC1 volume positions <rc1-volume-positions-stale>`) do not change this page.

Record the date, the rule and the cut ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `terminal_completeness.py: error: no cell labelled 'RodBc' has a contact; labels must match exactly, including case and spaces` | The `--pre` label is misspelled | Labels are case- and space-sensitive |
| `terminal_completeness.py: error: no linked synapse from a cell labelled 'RodBC' onto one labelled 'GAC AII'; labels must match exactly, including case and spaces` | The `--post` label is misspelled, or the pathway has no linked synapse | Quote labels with spaces: `--post "GAC Aii"` |
| `ModuleNotFoundError: No module named 'convergence'` (or another script) | A shared script is not in the folder | Download all six scripts (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib | Install it (step 1), or leave out `--figure` |
| The numbers differ from this page | Annotators have drawn and linked more since 2026-12-07 | Nothing: the script reads the current data |
