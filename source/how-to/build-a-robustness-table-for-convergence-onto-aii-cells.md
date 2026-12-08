---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/convergence_grid.py (partners_drawn, kept, grid; Partners dropped %)"
  - "connectomes-docs:media/scripts/inclusion_grid.py (FRAGMENT_CUTS, RIBBON_CUTS, LINKING_CUTS, MIN_CELLS, summary, one_at_a_time)"
  - "connectomes-docs:media/scripts/convergence.py (pathway: post Inputs, Linked %, Convergence, Sections, OffEdge; pre Outputs; pairs; MIN_SECTIONS, MIN_LINKED)"
  - "connectomes-docs:media/scripts/terminal_completeness.py (MIN_RIBBONS)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links: Counted, doubtful labels unlabelled)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes, StructureSpatialCaches and Locations of the RodBC and GAC Aii cells; 2026-12-07)"
---

# Build a robustness table for convergence onto AII cells

Recompute the {term}`convergence` of rod bipolar cells (`RodBC`) onto AII amacrine cells (`GAC Aii`) for every
combination of the fragment, ribbon and linking cuts, and read which rule the result depends on. The script reads
RC1's public OData service; no account and no Viking.

[Report a result under every combination of inclusion rules](report-a-result-under-every-combination-of-inclusion-rules.md)
builds the same table for {term}`divergence` and explains how to read and report one. This page covers what changes
when the measured cell is the postsynaptic one.

## What changes compared with the divergence table

| | Divergence table | Convergence table |
|---|---|---|
| One value per | Rod bipolar cell | AII cell |
| Fragment cut | Chooses rod bipolar cells | Chooses AII cells |
| Linking cut | Share of the rod bipolar cell's ribbons linked | Share of the AII cell's inputs linked (from every class, not only rod bipolar cells) |
| Ribbon cut | Chooses rod bipolar cells (terminal drawn) | Chooses which **partners** count: a rod bipolar partner counts only with that many ribbons drawn |
| Effect of a stricter ribbon cut | Changes which cells are summarised | Lowers each AII cell's count; it can never raise it |

The cuts are the same numbers, imported from `inclusion_grid.py` (`FRAGMENT_CUTS`, `RIBBON_CUTS`, `LINKING_CUTS`), so
the two tables line up square for square. The one-at-a-time rows and the under-10-cells flag come from the same
script. `convergence_grid.py` adds a column, `Partners dropped %`: the share of the kept AII cells' partners that the
ribbon cut left out.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/convergence_grid.py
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

2. Download {download}`convergence_grid.py <../../media/scripts/convergence_grid.py>`,
   {download}`inclusion_grid.py <../../media/scripts/inclusion_grid.py>`,
   {download}`terminal_completeness.py <../../media/scripts/terminal_completeness.py>`,
   {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it (about a minute, most of it reading RC1):

   % check: run
   ```console
   python convergence_grid.py --pre RodBC --post "GAC Aii" --out . --figure
   ```

It prints the one-at-a-time rows and a summary, and writes:

| File | Holds |
|---|---|
| `rc1_convergence_grid_RodBC_GACAii.csv` | One row per combination: the three cuts, AII cells kept, median, quartiles, `Flag`, `Partners dropped %`, and `Default`. |
| `rc1_convergence_grid_RodBC_GACAii_one_at_a_time.csv` | One row per rule and cut, the other two at their defaults. |
| `rc1_convergence_grid_RodBC_GACAii_grid.png` | With `--figure`: the figure below. |

## 2. Read the table

```{figure} ../_static/figures/convergence-grid/rc1_convergence_grid_RodBC_GACAii_grid.png
:alt: Four heat-map panels, one per AII linking cut (0, 50, 70 and 90 percent). In each, rows are the AII fragment cut and columns the partner ribbon cut; each square shows the median rod bipolar cells onto one AII cell and the AII cells kept. Squares are dark at 0 percent and light at 70 and 90; hatching marks squares with under 10 cells; the default square is outlined in orange.
:width: 90%

Median rod bipolar cells onto one AII cell, and the AII cells kept, for every combination of the three cuts. Hatched
squares keep under 10 cells; the default combination is outlined. From
`convergence_grid.py --pre RodBC --post "GAC Aii" --figure` (RC1 OData, 2026-12-07).
```

Text version: the rows of each panel are the AII fragment cut (0, 50, 100, 200 sections) and the columns the partner ribbon cut (0, 10, 20, 30 ribbons). At linking cut 0 %, medians are 0 to 4 with 33 to 56 cells; within a row the median falls as the ribbon cut rises (4, 3, 2, 1 at fragment cut 100). At 50 %, medians are 2 to 7.5 with 6 to 10 cells. At 70 and 90 %, medians are 9 to 14, with 3 or 5 cells. Squares with under 10 cells are hatched: every square at 70 and 90 %, and all but the top row at 50 %. The default square (fragment 100, ribbon 20, linking 70 %) has median 11 with 3 cells.

On 2026-12-07, one at a time (other rules at their defaults: 100 sections, 20 partner ribbons, 70 % linked):

| Rule | Cut | AII cells | Median | Quartiles |
|---|---|---|---|---|
| Fragment cut | 0 | 5 | 10 | 0 to 11 |
| Fragment cut | 50, 100 or 200 | 3 | 11 | 10.5 to 14 |
| Ribbon cut (partners) | 0 | 3 | 14 | 12 to 15.5 |
| Ribbon cut (partners) | 10 | 3 | 12 | 11 to 14.5 |
| Ribbon cut (partners) | 20 (default) | 3 | 11 | 10.5 to 14 |
| Ribbon cut (partners) | 30 | 3 | 10 | 9.5 to 13.5 |
| Linking cut | 0 | 35 | 2 | 0 to 4.5 |
| Linking cut | 50 | 6 | 7.5 | 4.25 to 10.75 |
| Linking cut | 70 (default) | 3 | 11 | 10.5 to 14 |
| Linking cut | 90 | 3 | 11 | 10.5 to 14 |

Every square at linking cut 70 or 90 % is flagged: the divergence defaults leave 3 AII cells. Read it in this
order:

1. **The linking cut moves the result most.** Medians run from 0 to 4 at no linking cut and from 9 to 14 at 70 % or
   more. The linked share of whole AII cells' inputs is not spread evenly: on 2026-12-07, 32 of the 35 AII cells
   spanning 100 sections or more had 0 to 58 % of their inputs linked, and 3 had 100 %. Any cut from 59 to 100 %
   keeps the same 3 cells. A cut that sits in that gap is defensible, as on the divergence page, but here the cells
   above it are too few to stand for the class.
2. **The partner ribbon cut lowers every count.** At linking cut 0 and fragment cut 100 the median falls from 4 to 1
   as the ribbon cut rises from 0 to 30, and the cut leaves out 29 to 48 % of the partners (`Partners dropped %`).
   Most of the partners it drops are not fragments: of the 80 rod bipolar partners of whole AII cells, 43 have fewer
   than 20 ribbons drawn, and 40 of those span 100 sections or more. They are whole rod bipolar cells whose terminal
   was only partly drawn, and their linked ribbon onto the AII cell is real.
3. **The fragment cut matters below 100 sections only.** At no linking cut, AII fragments with few partners enter at
   cuts of 0 and 50 and pull the median down (4 at 100 sections, 2 at 50 and 1 at 0, with no ribbon cut); from 100
   to 200 the median does not move
   ([Check how a rod pathway result moves with the fragment cut](check-how-a-rod-pathway-result-moves-with-the-fragment-cut.md)
   sweeps it in steps of 5).

## 3. Count partners by span instead

The ribbon cut was made to tell a rod bipolar cell whose terminal is drawn from one whose terminal is not. For
convergence the question is different: is the partner a real cell, or a fragment of one that also counts elsewhere?
A partner fragment cut on span asks that directly. Start `python` in the folder and paste (about a minute):

% check: run
```python
from convergence import pathway
from convergence_grid import kept, partners_drawn

result = pathway("RodBC", "GAC Aii", min_sections=0)
pre, post, pairs = result["pre"], result["post"], result["pairs"]
whole_partner = pairs[pairs["PreCell"].map(pre["Sections"]) >= 100]
by_span = whole_partner.groupby("PostCell").size().reindex(post.index, fill_value=0)
for linked in (0, 70):
    keep = kept(post, 100, linked)
    for name, counts in (("every partner", post["Convergence"]), ("partners with 20+ ribbons", partners_drawn(result, 20)),
                         ("partners spanning 100+ sections", by_span)):
        c = counts[keep]
        print(f"linking cut {linked:>2} %, {name:<32} cells {len(c):>2}, median {c.median():g} "
              f"(quartiles {c.quantile(0.25):g} to {c.quantile(0.75):g})")
```

On 2026-12-07 it printed:

| AII linking cut | Partners counted | AII cells | Median | Quartiles |
|---|---|---|---|---|
| 0 % | Every partner | 35 | 4 | 1 to 7.5 |
| 0 % | 20 or more ribbons drawn | 35 | 2 | 0 to 4.5 |
| 0 % | Spanning 100 or more sections | 35 | 4 | 1 to 7.5 |
| 70 % | Every partner | 3 | 14 | 12 to 15.5 |
| 70 % | 20 or more ribbons drawn | 3 | 11 | 10.5 to 14 |
| 70 % | Spanning 100 or more sections | 3 | 12 | 11 to 14.5 |

Counting partners by span changes nothing at no linking cut and little at 70 %: partner fragments are rare here. The
ribbon cut on partners mostly removes real partners. For convergence, fix the partner rule on span, not on ribbons
drawn, and say which you used.

## 4. Report it

Follow the report steps of the
[divergence page](report-a-result-under-every-combination-of-inclusion-rules.md), with these changes:

1. **Give two numbers, each with its n.** The well-linked cells give the closest estimate of true convergence; all
   whole cells give a lower bound for the class. On 2026-12-07: "median convergence 14 (range 10 to 17) for the 3 AII
   cells with every input linked; median 4 (quartiles 1 to 7.5) for all 35 AII cells spanning 100 sections or more,
   a lower bound because 32 of them have under 60 % of their inputs linked."
2. **Name the partner rule**, and say that a stricter one can only lower the count.
3. **Don't call the default square robust when it is flagged.** Three cells are a case series. Say what would settle
   it: more AII cells with their inputs linked
   ([Measure linking completeness per class before a partner analysis](measure-linking-completeness-per-class-before-a-partner-analysis.md)).
4. **Put both grids in the supplement**, divergence and convergence, since they share the cuts.
   [Write the methods paragraph and supplementary table for a Viking-derived count](write-the-methods-paragraph-and-supplementary-table-for-a-viking-derived-count.md)
   writes the per-cell table and the methods text.

## Read it with care

- **The AII linking share counts every input**, from amacrine and cone bipolar cells too. An AII cell can have its
  rod bipolar inputs fully linked and still fall under the cut. To rule on rod bipolar inputs alone, filter the
  inputs by partner class before computing the share; this script does not.
- **The two tables count the same pairs.** Each linked rod bipolar → AII cell pair counts once on each side. Rules
  that keep most pairs on one side and few on the other make the two medians disagree through selection, not
  biology: here the divergence defaults keep 22 rod bipolar cells, the convergence defaults 3 AII cells.
- **Matching on extent is a different control.**
  [Count rod bipolar to AII convergence and divergence, per AII cell, matched on extent](count-rod-bipolar-to-aii-convergence-and-divergence-per-aii-cell-matched-on-extent.md)
  compares cells within bands of tracing extent instead of leaving them out.
- **Counts don't use volume positions**, so RC1's stale positions
  ({ref}`RC1 volume positions <rc1-volume-positions-stale>`) don't affect this page.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `convergence_grid.py: error: no linked synapse from a cell labelled 'RodBc' onto one labelled 'GAC Aii'; labels must match exactly, including case and spaces` | A label is misspelled, or the pathway has no linked synapse | Labels are case- and space-sensitive; quote labels with spaces |
| `ModuleNotFoundError: No module named 'inclusion_grid'` (or another script) | A shared script is not in the folder | Download all eight scripts (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib | Install it (step 1), or leave out `--figure` |
| Every row at the default linking cut flagged `under 10 cells` | Few AII cells have 70 % of their inputs linked | Expected in RC1; report the two numbers (step 4) |
| The numbers differ from this page | Annotators have traced and linked more since 2026-12-07 | Nothing: the script reads the current data |
