---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/pathway_linked_share.py (pathway_share: Pre linked, Could be pre, Other classes, Pre linked %; both_rules; cuts)"
  - "connectomes-docs:media/scripts/convergence.py (pathway: Inputs, Linked %, Convergence; estimates; MIN_LINKED, MIN_SECTIONS)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links: Counted, Contact, NO_LABEL; doubtful labels unlabelled; POST)"
  - "connectomes-docs:media/scripts/inclusion_grid.py (LINKING_CUTS)"
  - "connectomes-docs:media/scripts/case_series.py (memo; MIN_LINKED)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes, all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureSpatialCaches and Locations of the RodBC and GAC Aii cells; 2026-12-07)"
  - "PubMed:1460111 (Strettoi et al. 1992, abstract: rod bipolar input in the most vitreal region of the IPL; doi:10.1002/cne.903250203)"
---

# Use the rod bipolar share of AII inputs as the linking rule for convergence

Keep an AII amacrine cell for a {term}`convergence` count by how many of its possible rod bipolar inputs are linked
to a rod bipolar cell, not by how many of all its inputs are linked, and compare the two rules. The example is rod
bipolar (`RodBC`) convergence onto the {term}`AII amacrine cell`s (`GAC Aii`) of RC1. The script reads RC1's public
OData service; no account and no Viking.

[Measure convergence and divergence of a pathway](measure-convergence-and-divergence-of-a-pathway.md) introduces the
all-input rule (`Linked %`) that `convergence.py` uses as its {term}`inclusion rule`.

## Why a second rule

An AII cell's inputs come mostly from other classes: on cell 514, 135 of 423 postsynaptic sites are linked to rod
bipolar cells and 286 to partners that can't be rod bipolar cells. The all-input `Linked %` therefore mostly measures how well the
amacrine and cone bipolar inputs were linked. For a rod bipolar count, only the sites that are or could be rod bipolar
inputs matter.

An unlinked postsynaptic site does not say which class drove it. So the rule counts each such site as a possible rod
bipolar input:

| Sites on the AII cell | In the rod bipolar share |
|---|---|
| Linked to a rod bipolar cell (`Pre linked`) | Counted as linked |
| Linked to an unlabelled or doubtful cell by a ribbon synapse, or linked to nothing (`Could be pre`) | Counted as not linked: each could hide a rod bipolar input |
| Linked to a cell of another labelled class, or to an unlabelled cell by another kind of synapse (`Other classes`) | Left out: known not to be rod bipolar input |

`Pre linked %` = `Pre linked` / (`Pre linked` + `Could be pre`).

## What the two shares mean

The rod bipolar share is never higher than the all-input share. They are equal only when nothing is unlinked or
everything linked comes from rod bipolar cells. The two bracket the share you would want:

- **All-input `Linked %`** is close to the rod bipolar share if the unlinked sites come from rod bipolar and other
  cells in the same proportion as the linked sites do (exactly, when no site is linked to an unlabelled cell).
- **Rod bipolar `Pre linked %`** is the rod bipolar share if every unlinked site is a rod bipolar input: the worst
  case.

So the all-input rule is the lenient one for a convergence count: it keeps a cell whose many linked amacrine inputs
lift its share while rod bipolar inputs may still be missing. The rod bipolar rule keeps only cells whose rod bipolar
count can't rise much.

## 1. Install and download

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`pathway_linked_share.py <../../media/scripts/pathway_linked_share.py>`,
   {download}`case_series.py <../../media/scripts/case_series.py>`,
   {download}`inclusion_grid.py <../../media/scripts/inclusion_grid.py>`,
   {download}`terminal_completeness.py <../../media/scripts/terminal_completeness.py>`,
   {download}`odata_snapshot.py <../../media/scripts/odata_snapshot.py>`,
   {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.

## 2. Measure both shares per cell

% check: run
```console
python pathway_linked_share.py --pre RodBC --post "GAC Aii" --out . --figure
```

It takes under a minute. `--min-linked` sets the cut for both rules (default 70 %, as in `convergence.py`);
`--snapshot <folder>` reads a saved snapshot instead of the service
([Deposit a snapshot with the methods table](deposit-a-snapshot-with-the-methods-table-for-a-fully-offline-rebuild.md)).
It writes three tables:

| File | Holds |
|---|---|
| `rc1_pathway_linked_RodBC_GACAii_cells.csv` | One row per AII cell: `Sections`, `OffEdge`, `Inputs`, the all-input `Linked %`, `Pre linked`, `Could be pre`, `Other classes`, `Pre linked %`, `Convergence`, `Fragment partners`. |
| `..._rules.csv` | `convergence.estimates` under each rule: cells kept, median, IQR, maximum. |
| `..._cuts.csv` | For each linking cut in `inclusion_grid.py` (0, 50, 70, 90 %): whole cells (100 sections or more, nothing off the edge) each rule keeps, the median convergence under each, and the cells only one rule keeps. |

On 2026-12-07, for the AII cells with the most rod bipolar partners and the cells named in step 4:

| Cell | Inputs | `Linked %` | `Pre linked` | `Could be pre` | `Other classes` | `Pre linked %` | Convergence |
|---|---|---|---|---|---|---|---|
| 514 | 423 | 100 | 135 | 2 | 286 | 99 | 17 |
| 3679 | 445 | 100 | 136 | 1 | 308 | 99 | 14 |
| 410 | 308 | 97 | 96 | 13 | 199 | 88 | 12 |
| 476 | 309 | 41 | 91 | 182 | 36 | 33 | 10 |
| 2610 | 333 | 100 | 95 | 0 | 238 | 100 | 10 |
| 6169 | 156 | 53 | 44 | 73 | 39 | 38 | 5 |

And the cuts, over the 35 whole AII cells:

| Cut (%) | Kept, all inputs | Kept, rod bipolar only | Median, all inputs | Median, rod bipolar only | Only the all-input rule keeps |
|---|---|---|---|---|---|
| 0 | 35 | 35 | 4 | 4 | |
| 50 | 6 | 5 | 7.5 | 10 | 6169 |
| 70 | 3 | 3 | 14 | 14 | |
| 90 | 3 | 3 | 14 | 14 | |

## 3. Plot the two shares

```{figure} ../_static/figures/pathway-linked-share/rc1_pathway_linked_RodBC_GACAii_cells.png
:alt: Scatter plot, one point per AII cell. Across, the share of all its inputs linked to a partner; up, the share of its possible rod bipolar inputs linked to a rod bipolar cell, both 0 to 100 percent. Orange squares are whole cells, open grey circles fragments or cells off the edge. A grey diagonal marks equal shares and every point lies on or below it; dotted lines at 70 percent. Most points lie below 70 on both axes.
:width: 90%

All-input linked share against rod bipolar linked share for each RC1 AII cell, 2026-12-07, with the 70 % cut on both
axes. Points below the diagonal are cells whose linked share is lifted by inputs from other classes. From
`pathway_linked_share.py --pre RodBC --post "GAC Aii" --figure`.
```

Text version: three orange squares sit at the top right near 100 across and 100 up; one open circle at 97 across and 88 up; one at 83 and 82; the rest lie below 70 on both axes, most well below the diagonal.

`--figure` writes `rc1_pathway_linked_RodBC_GACAii_cells.png`. The distance below the diagonal is how much of a cell's
all-input share comes from linked inputs of other classes. A cell labelled with its ID passes the cut under one rule
only (none at the 70 % default in RC1).

## 4. Choose the rule and report it

What the RC1 example shows:

- **At 70 % and 90 % the rules agree.** Both keep cells 514, 3679 and 2610, with a median of 14 rod bipolar partners.
  For RC1's convergence onto AII cells, the choice of linking rule doesn't move the reported number at these cuts.
- **At 50 % they differ.** The all-input rule also keeps cell 6169 (53 % of all inputs linked, but 38 % of its
  possible rod bipolar inputs), and its 5 partners pull the median down to 7.5; the rod bipolar rule keeps 5 cells
  with a median of 10.
- **Cell 410 is off the edge**, so neither cut keeps it among whole cells. In the case series, which allows
  off-edge cells at a 90 % cut, it passes under the all-input rule (97 %) and fails under the rod bipolar rule
  (88 %): 13 of its possible rod bipolar inputs are unlinked or go to unlabelled cells
  ([Report a case series of a few well-linked cells](report-a-case-series-of-a-few-well-linked-cells.md)).
- **Cell 476 fails both** (41 % and 33 %): 182 of its 309 postsynaptic sites are unlinked or linked to unlabelled
  cells, and any of them could be a further rod bipolar input.

So:

1. **Use the rod bipolar share as the inclusion rule** when the count must not rise with more linking: it is the
   worst case, so a cell that passes is nearly finished for this pathway.
2. **Report both** in a robustness table: the cut, the cells each rule keeps, and the medians
   ([Build a robustness table for convergence onto AII cells](build-a-robustness-table-for-convergence-onto-aii-cells.md)).
3. **Say which share you used** in the methods: "the share of postsynaptic sites linked to a rod bipolar cell, out of
   those linked to a rod bipolar cell, an unlabelled cell by a ribbon synapse, or nothing".

## Read it with care

- **The rule needs labelled partners.** A site linked to a cell with no label (or a doubtful one) counts as possibly
  rod bipolar, so a class with many unlabelled partners gets a low share even when every site is linked.
- **Other classes are taken at their label.** A site linked to a mislabelled cell is left out of the share
  ([Which labels to trust](../explanation/which-labels-to-trust.md)).
- **Position could narrow the unlinked sites.** Rod bipolar input to AII cells lies in the most vitreal part of the
  inner plexiform layer ([Strettoi et al. 1992](https://doi.org/10.1002/cne.903250203)), so an unlinked site far
  from it is unlikely to be rod bipolar input. This page doesn't use
  positions: RC1's are stale ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).
- **Another pathway:** `--pre` and `--post` take any labels, as in `convergence.py`. The ribbon condition becomes the
  synapse kind the two classes are linked by.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `pathway_linked_share.py: error: no linked synapse from a cell labelled 'RodBc' onto one labelled 'GAC Aii'; labels must match exactly, including case and spaces` | A label is misspelled | Labels are case- and space-sensitive; quote labels with spaces |
| `ModuleNotFoundError: No module named 'terminal_completeness'` (or another script) | A script is missing from the folder; `inclusion_grid.py` needs `terminal_completeness.py` | Download every script in step 1 |
| `KeyError: 'query not in snapshot ...'` | `--snapshot` points at a snapshot recorded for other classes | Record a snapshot for these classes ([Deposit a snapshot with the methods table](deposit-a-snapshot-with-the-methods-table-for-a-fully-offline-rebuild.md)) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib | `python -m pip install matplotlib` |
| The cells or numbers differ from this page | Annotators have traced and linked more since 2026-12-07 | Nothing: the script reads the current data |
