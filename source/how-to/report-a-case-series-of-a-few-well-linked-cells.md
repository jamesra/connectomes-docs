---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/case_series.py (series: Partners, Fewest, Most, Fragment partners, Unlabelled partners, Unlinked sites; smallest_p; MIN_LINKED)"
  - "connectomes-docs:media/scripts/convergence.py (pathway: Inputs, Linked %, Convergence, Fragment partners, Sections, OffEdge; MIN_SECTIONS)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links: Counted, NO_LABEL; doubtful labels unlabelled)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (tracing_extent, fetch)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes, all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureSpatialCaches and Locations of the RodBC and GAC Aii cells; 2026-12-07)"
---

# Report a case series of a few well-linked cells

When only a handful of cells are traced and linked well enough to measure, report each cell's value with the limits
on it, as a case series, instead of a mean and a test. The example is rod bipolar (`RodBC`) {term}`convergence` onto
the {term}`AII amacrine cell`s (`GAC Aii`) of RC1 whose inputs are almost all linked. The script reads RC1's public
OData service; no account and no Viking.

[Build a robustness table for convergence onto AII cells](build-a-robustness-table-for-convergence-onto-aii-cells.md)
shows that only 3 AII cells pass the default {term}`inclusion rule`s, so a class median there rests on three values.
This page reports such cells one by one.

## When a case series is the right form

- Fewer than about 5 cells pass your inclusion rules (step 4 shows why 5).
- The cells passed because they are the best-traced ones, not a random sample of the class: their values describe
  them, not the class.
- Each cell's value has a known floor and ceiling from how it was traced. Those limits say more than a standard
  deviation of three numbers.

With more cells, use the class methods instead:
[Compare the cells of one class](../tutorials/compare-cells-of-one-class.md) and
[Compare two cell classes statistically](compare-two-cell-classes-statistically.md).

## 1. Install and download

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`case_series.py <../../media/scripts/case_series.py>`,
   {download}`odata_snapshot.py <../../media/scripts/odata_snapshot.py>`,
   {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.

## 2. List the cells

% check: run
```console
python case_series.py --pre RodBC --post "GAC Aii" --out . --figure
```

It takes under a minute. A cell enters the series when it spans 100 sections or more (`--min-sections`) and has 90 %
or more of its postsynaptic sites linked to a partner (`--min-linked`). Locations marked off the edge don't exclude a
cell; they are a limit on its value. `--snapshot <folder>` reads a saved snapshot or a deposit's `snapshot` folder
instead of the service
([Deposit a snapshot with the methods table](deposit-a-snapshot-with-the-methods-table-for-a-fully-offline-rebuild.md)).

It writes `rc1_case_series_RodBC_GACAii.csv`, one row per cell:

| Column | Holds |
|---|---|
| `Cell` | Structure ID; opens the cell in Viking ([Find a cell](find-a-cell.md)). |
| `Sections`, `OffEdge` | Sections the cell spans; its locations marked {term}`Off Edge`. |
| `Inputs`, `Linked %` | Postsynaptic sites drawn on the cell, and the share linked to a partner (rounded: 100 means 99.5 % or more). |
| `Partners` | Rod bipolar cells with a linked synapse onto it: the count. Unlinked synapses can't add to it, so it is a lower bound of what the tissue holds. |
| `Fewest` | Partners that are not {term}`fragment`s (span 100 sections or more). If each fragment partner is a piece of a cell already counted, the count falls to this. |
| `Most` | `Partners` plus `Unlabelled partners` plus `Unlinked sites`: the count if every one of those were another rod bipolar cell. |
| `Fragment partners` | Rod bipolar partners that span under 100 sections. |
| `Unlabelled partners` | Cells with no label, or a doubtful one (`?`), with a linked ribbon synapse onto it; each could be a rod bipolar cell. |
| `Unlinked sites` | Postsynaptic sites on the cell linked to nothing; each could come from a rod bipolar cell not yet counted. |

On 2026-12-07 it listed four cells:

| Cell | Sections | OffEdge | Linked % | Partners | Fewest | Most |
|---|---|---|---|---|---|---|
| 514 | 305 | 0 | 100 | 17 | 17 | 19 |
| 3679 | 327 | 0 | 100 | 14 | 12 | 15 |
| 410 | 305 | 2 | 97 | 12 | 11 | 24 |
| 2610 | 305 | 0 | 100 | 10 | 10 | 10 |

Cell 2610 has no fragment, unlabelled or unlinked partner left: 10 is its value, as far as the tracing goes. Cell 410
has the widest range: 3 unlabelled ribbon partners and 9 unlinked sites. It also has 2 locations off the edge, so part
of the cell lies outside the volume and even `Most` may be low.

## 3. Show every cell

```{figure} ../_static/figures/case-series/rc1_case_series_RodBC_GACAii_cells.png
:alt: Dot plot with one row per AII cell, the x axis rod bipolar cells converging on each AII cell from 0 to 25. A blue dot marks each cell's count of linked partners and a grey line runs from the fewest to the most it could be. Cell 514, dot at 17, line 17 to 19. Cell 3679, dot at 14, line 12 to 15. Cell 410, labelled 2 off the edge, dot at 12, line 11 to 24. Cell 2610, dot at 10, no line.
:width: 90%

Rod bipolar convergence onto the four RC1 AII cells with 90 % or more of their inputs linked, 2026-12-07: the linked
partners (dot) and the fewest to most each count could be (line). From
`case_series.py --pre RodBC --post "GAC Aii" --figure`.
```

`--figure` writes `rc1_case_series_RodBC_GACAii_cells.png`. For a paper:

- **One mark per cell, labelled with its ID.** A reader can open each cell in Viking.
- **Each cell's limits, not an error bar of the group.** A mean with a standard error from 3 or 4 cells is wide,
  unstable, and hides which cell is which.
- **Put the table beside it** as a supplementary table, with the columns that set the limits.

## 4. Decide whether a test is possible

An exact test with few cells cannot give a small p value, whatever the data. `case_series.py` prints the smallest
two-sided p for the series' size and writes `rc1_case_series_RodBC_GACAii_smallest_p.csv` for 2 to 8 cells:

| Cells | One group against a value ({term}`sign test`, signed-rank) | Two groups of this size ({term}`permutation test`) | Rank correlation |
|---|---|---|---|
| 3 | 0.25 | 0.1 | 0.33 |
| 4 | 0.125 | 0.029 | 0.083 |
| 5 | 0.0625 | 0.0079 | 0.017 |
| 6 | 0.031 | 0.0022 | 0.0028 |

Read it this way:

1. **If the smallest p is above your threshold, don't run the test.** With 4 cells, no comparison of the series
   with a published value can reach 0.05: the test can only fail, and that failure says nothing.
2. **If it is just below, the test still has almost no power.** It reaches the threshold only when every cell lies on
   one side. [Estimate how many cells you need to compare two classes](estimate-how-many-cells-you-need-to-compare-two-classes.md)
   gives the number of cells a real test needs.
3. **Compare each cell instead.** "All four cells received input from 10 or more rod bipolar cells" is a statement
   each row supports on its own, and its limits show whether it holds (here `Fewest` is 10 or more for every cell).

## 5. Write it up

A results sentence for the RC1 example:

> In RC1, four AII amacrine cells had 97 % or more of their postsynaptic sites linked to a partner. Each received
> linked ribbon synapses from 10 to 17 rod bipolar cells (cells 2610, 410, 3679 and 514: 10, 12, 14 and 17). Allowing
> for partners that may be fragments of one cell, and for unlabelled partners and unlinked sites that may be further
> rod bipolar cells, the counts lie between 10 and 24 (Table S2). With four cells, no statistical test was applied.

In the methods, give the selection rule (sections spanned, linked share), how many cells of the class it left out,
the date the annotations were read, and the deposit
([Deposit a snapshot with the methods table](deposit-a-snapshot-with-the-methods-table-for-a-fully-offline-rebuild.md)).

## Read it with care

- **The cells are chosen by how well they were linked.** Annotators finish cells for their own reasons (place in the
  volume, a project's focus). A case series says what these cells do, not what the class does. To estimate the class,
  see [Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md).
- **`Most` is loose by design.** It treats every unlabelled partner and unlinked site, from any class, as a possible
  rod bipolar cell. Many AII inputs come from other classes, so the real count is likely nearer `Partners`; the line
  shows how far tracing could move it, not where it is likely to be.
- **`Fewest` assumes the worst for fragments.** A fragment partner may be a piece of a rod bipolar cell not counted
  yet; then `Partners` is right.
- **This series counts every linked partner**; the methods table counts only partners with 20 or more ribbons drawn
  ([Write the methods paragraph and supplementary table](write-the-methods-paragraph-and-supplementary-table-for-a-viking-derived-count.md)).
  State which one you report.
- **Three of the four cells span exactly 305 sections**, where much of RC1's AII tracing stops. For AII cells the
  stop removes nothing from the inner plexiform layer
  ([Check that a class is complete](check-that-a-class-is-complete-before-population-statistics.md)); for another
  class, check it.
- **Counts don't use volume positions**, so RC1's stale positions
  ({ref}`RC1 volume positions <rc1-volume-positions-stale>`) don't affect this example.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `case_series.py: error: no GAC Aii cell spans 100 sections with 90 % linked` | No cell passes the rule | Lower `--min-linked` and say so, or report that no cell is linked well enough yet |
| `case_series.py: error: no linked synapse from a cell labelled 'RodBc' onto one labelled 'GAC Aii'; labels must match exactly, including case and spaces` | A label is misspelled | Labels are case- and space-sensitive; quote labels with spaces |
| `KeyError: 'query not in snapshot ...'` | `--snapshot` points at a snapshot recorded for other classes | Record a snapshot for these classes ([Deposit a snapshot with the methods table](deposit-a-snapshot-with-the-methods-table-for-a-fully-offline-rebuild.md)) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib | `python -m pip install matplotlib` |
| `ModuleNotFoundError: No module named 'odata_snapshot'` (or another script) | A script is missing from the folder | Download every script in step 1 |
| The cells or numbers differ from this page | Annotators have traced and linked more since 2026-12-07 | Nothing: the script reads the current data |
