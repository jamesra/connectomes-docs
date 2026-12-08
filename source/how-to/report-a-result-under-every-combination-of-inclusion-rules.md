---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/inclusion_grid.py (kept, summary, grid, one_at_a_time; FRAGMENT_CUTS, RIBBON_CUTS, LINKING_CUTS, MIN_CELLS)"
  - "connectomes-docs:media/scripts/convergence.py (pathway: Divergence, Outputs, Linked %, Sections, OffEdge; MIN_SECTIONS, MIN_LINKED)"
  - "connectomes-docs:media/scripts/terminal_completeness.py (MIN_RIBBONS)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (tracing_extent: MinZ, MaxZ, OffEdge)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes, StructureSpatialCaches and Locations of the RodBC and GAC Aii cells; 2026-12-07)"
---

# Report a result under every combination of inclusion rules

Recompute a rod pathway result for every combination of three inclusion rules (fragment cut, ribbon cut and linking
cut) in one robustness table, read which rule the result depends on, and report it so a reader can see the result
does not rest on one chosen set of cuts. The example is the divergence of rod bipolar cells (`RodBC`) onto AII
amacrine cells (`GAC Aii`) in RC1. The script reads RC1's public OData service; no account and no Viking.

Each rule has its own page, which sweeps that rule alone:

| Rule | Keeps a rod bipolar cell when | Default | Swept alone on |
|---|---|---|---|
| Fragment cut | It spans this many sections or more, and nothing is marked off the edge | 100 | [Check how a rod pathway result moves with the fragment cut](check-how-a-rod-pathway-result-moves-with-the-fragment-cut.md) |
| Ribbon cut | It has this many ribbon synapses drawn or more (its terminal is drawn) | 20 | [Check rod bipolar terminal completeness before a rod pathway analysis](check-rod-bipolar-terminal-completeness-before-a-rod-pathway-analysis.md) |
| Linking cut | This share of its ribbons or more is linked to a partner | 70 % | [Measure linking completeness per class before a partner analysis](measure-linking-completeness-per-class-before-a-partner-analysis.md) |

A sweep of one rule holds the other two at their defaults. The rules overlap, so a rule that does nothing at the
others' defaults can matter at other cuts. This page tries them together.

## What the script computes

`inclusion_grid.py` reads the pathway once with no cut. Then, for every combination of

- fragment cut 0, 50, 100 and 200 sections,
- ribbon cut 0, 10, 20 and 30 ribbons,
- linking cut 0, 50, 70 and 90 %,

it keeps the rod bipolar cells that pass all three and gives their median divergence (AII cells reached per rod
bipolar cell), its quartiles and the cells kept. A combination keeping fewer than 10 cells is flagged. The cuts are
fixed in the script, before any result is read, so the result cannot steer them. It also gives the one-at-a-time
rows: one rule moves, the other two stay at their defaults.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/inclusion_grid.py
:language: python
:start-after: "# [grid]"
:end-before: "# [/grid]"
```

## 1. Run the grid

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`inclusion_grid.py <../../media/scripts/inclusion_grid.py>`,
   {download}`terminal_completeness.py <../../media/scripts/terminal_completeness.py>`,
   {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it (under a minute, most of it reading RC1):

   % check: run
   ```console
   python inclusion_grid.py --pre RodBC --post "GAC Aii" --out . --figure
   ```

It prints the one-at-a-time rows and a summary, and writes:

| File | Holds |
|---|---|
| `rc1_inclusion_grid_RodBC_GACAii.csv` | One row per combination: the three cuts, cells kept, median, quartiles, `Flag`, and `Default` (true for the default combination). |
| `rc1_inclusion_grid_RodBC_GACAii_one_at_a_time.csv` | One row per rule and cut, the other two rules at their defaults. |
| `rc1_inclusion_grid_RodBC_GACAii_grid.png` | With `--figure`: the figure below. |

`--pre` and `--post` take another pathway. To try other cuts, change `FRAGMENT_CUTS`, `RIBBON_CUTS` or
`LINKING_CUTS` at the top of the script before you run it, not after you have seen the result.

## 2. Read the table

```{figure} ../_static/figures/inclusion-grid/rc1_inclusion_grid_RodBC_GACAii_grid.png
:alt: Four heat-map panels, one per linking cut (0, 50, 70 and 90 percent). Rows are the fragment cut and columns the ribbon cut; each square shows the median AII cells reached by one rod bipolar cell and the cells kept. The ribbon cut 0 column is dark in every panel and all other squares are one mid shade, except one lighter square at linking cut 70. The default square is outlined in orange.
:width: 90%

Median AII cells reached by one rod bipolar cell, and the cells kept, for every combination of the three cuts. The
default combination is outlined. From `inclusion_grid.py --pre RodBC --post "GAC Aii" --figure` (RC1 OData,
2026-12-07).
```

Text version: rows are fragment cuts of 0, 50, 100 and 200 sections, columns ribbon cuts of 0, 10, 20 and 30 ribbons. The ribbon cut 0 column is median 2 in every panel, with 98 cells at no cut down to 26. Every other square is median 3, except ribbon cut 30 at linking cut 70, which is 3.5 with 20 cells. Within a panel the four rows are the same apart from the cell counts in the ribbon cut 0 column. The default square (fragment 100, ribbon 20, linking 70 %) is median 3 with 22 cells.

On 2026-12-07 the default (100 sections, 20 ribbons, 70 % linked) kept 22 rod bipolar cells, median divergence 3
(quartiles 3 to 4.75). Of the 64 combinations, none kept fewer than 10 cells; their medians run from 2 to 3.5, and
44 equal the default's. One at a time:

| Rule | Cut | Cells | Median | Quartiles |
|---|---|---|---|---|
| Fragment cut | 0, 50, 100 or 200 | 22 | 3 | 3 to 4.75 |
| Ribbon cut | 0 | 45 | 2 | 1 to 3 |
| Ribbon cut | 10 | 26 | 3 | 3 to 4 |
| Ribbon cut | 20 (default) | 22 | 3 | 3 to 4.75 |
| Ribbon cut | 30 | 20 | 3.5 | 3 to 5 |
| Linking cut | 0 | 36 | 3 | 3 to 4 |
| Linking cut | 50 | 31 | 3 | 3 to 4 |
| Linking cut | 70 (default) | 22 | 3 | 3 to 4.75 |
| Linking cut | 90 | 10 | 3 | 3 to 3 |

Read it in this order:

1. **Find the rule that moves the result.** Here it is the ribbon cut at 0 alone: every combination that keeps
   cells with fewer than 10 ribbons drawn has median 2; every other combination has 3, and one has 3.5. A rod
   bipolar cell with no ribbons drawn reaches no AII cell in the data, whatever it does in the tissue, so a cut of 0
   measures how much was drawn, not the pathway.
2. **Check that the moving rule has a reason to sit where it does.** The ribbon cut is set from the ribbon counts,
   not from the result: most whole rod bipolar cells have under 10 ribbons drawn or 20 to 43, with few between (the
   terminal completeness page). Every cut from 10 to 30 gives 3 or 3.5.
3. **Ask why a rule does nothing.** The fragment cut changes nothing here because every rod bipolar fragment has
   fewer than 10 ribbons, so the ribbon cut has already left them out. It only changes the cells kept in the ribbon
   cut 0 column (98 against 92 at no linking cut), not the median. That is overlap between rules, not proof that
   fragments don't matter: for convergence onto AII cells the fragment cut matters a lot (the fragment cut page).
4. **Watch the cells kept, not only the median.** The linking cut at 90 % keeps 10 cells. Their median is still 3,
   but with quartiles 3 to 3 it rests on a few heavily linked cells and says little about the class.
5. **Read the quartiles too.** A median that holds while the quartiles move means the spread depends on the rule.

To list the combinations whose median differs from the default's, start `python` in the folder and paste:

% check: run
```python
import pandas as pd

grid = pd.read_csv("rc1_inclusion_grid_RodBC_GACAii.csv")
default = grid.loc[grid["Default"], "Median"].iloc[0]
moved = grid[grid["Median"] != default]
print(moved.groupby(["Ribbon cut", "Linking cut"])["Median"].agg(["min", "max", "size"]).to_string())
```

On 2026-12-07 it listed the ribbon cut 0 rows at every linking cut (median 2) and ribbon cut 30 at 70 % linked
(3.5): 20 of the 64 combinations.

## 3. Report it

A result is robust when it holds over every combination you can defend before seeing it. Put in the paper:

1. **The result at the default rules**, with the rules as numbers: "median divergence 3 (quartiles 3 to 4.75; 22
   rod bipolar cells spanning 100 sections or more with nothing off the edge, with 20 ribbons or more drawn and 70 %
   or more of them linked)". Give a confidence interval
   ([Put a confidence interval on a per-band median](put-a-confidence-interval-on-a-per-band-median.md) shows one way).
2. **The range over the grid**, in one sentence: "Over 4 fragment, 4 ribbon and 4 linking cuts (64 combinations,
   10 to 98 cells each), the median was 3 or 3.5 whenever cells with fewer than 10 ribbons drawn were left out, and
   2 when they were kept."
3. **The reason for the rule that moves it**: "cells with fewer than 10 ribbons drawn have an unannotated terminal
   and reach no AII cell in the data".
4. **The whole table and the figure** as supplementary material; the grid CSV holds every combination.
5. **How the cuts were chosen** (from the cells' spans, ribbon counts and linked shares, before the result) and the
   date of the data ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

If the conclusion changes inside the range you can defend (here it would if the median fell to 2 at a ribbon cut of
10), don't pick the combination that gives the answer you want. Say the result depends on that rule, give it under
each defensible cut, and say what would settle it (more terminals drawn or linked).

## Read it with care

- **Fix the grid in advance.** A grid chosen after looking can be made to look robust. Choose the cuts from the
  cells, write them down, then run.
- **A flat table is not a correct result.** All 64 combinations share the same data: only linked synapses count, so
  every divergence is a lower bound, and a bias common to all cells moves every square alike.
- **More squares are not more evidence.** Neighbouring squares share most of their cells. Read the table as how far
  the result moves, not as 64 replications, and don't test each square.
- **The measure here is divergence**, where all three rules apply to the same cell. For convergence onto AII cells
  the fragment and linking cuts apply to the AII cell, and the ribbon cut to its partners; sweep those on the
  fragment cut page.
- **Counts don't use volume positions**, so RC1's stale positions
  ({ref}`RC1 volume positions <rc1-volume-positions-stale>`) don't affect this page.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `inclusion_grid.py: error: no linked synapse from a cell labelled 'RodBc' onto one labelled 'GAC Aii'; labels must match exactly, including case and spaces` | A label is misspelled, or the pathway has no linked synapse | Labels are case- and space-sensitive; quote labels with spaces |
| `ModuleNotFoundError: No module named 'terminal_completeness'` (or another script) | A shared script is not in the folder | Download all seven scripts (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib | Install it (step 1), or leave out `--figure` |
| Many rows flagged `under 10 cells` | Few cells of the class pass the stricter cuts | Report those rows as too small to read, or choose wider cuts before you run |
| The numbers differ from this page | Annotators have traced and linked more since 2026-12-07 | Nothing: the script reads the current data |
