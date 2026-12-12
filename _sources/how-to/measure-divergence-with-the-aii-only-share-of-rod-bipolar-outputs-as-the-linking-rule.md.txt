---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/divergence_linked_share.py (divergence_share: Post linked, Could be post, Other classes, Other, one partner, Post linked %; compare; draw)"
  - "connectomes-docs:media/scripts/pathway_linked_share.py (both_rules, cuts)"
  - "connectomes-docs:media/scripts/convergence.py (pathway: Outputs, Linked %, Divergence, Sections, OffEdge; estimates; MIN_LINKED, MIN_SECTIONS)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links: Counted, Contact, NO_LABEL; doubtful labels unlabelled)"
  - "connectomes-docs:media/scripts/terminal_completeness.py (MIN_RIBBONS)"
  - "connectomes-docs:media/scripts/inclusion_grid.py (LINKING_CUTS)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes, all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureSpatialCaches and Locations of the RodBC and GAC Aii cells; 2026-12-07)"
---

# Measure divergence with the AII-only share of rod bipolar outputs as the linking rule

Keep a rod bipolar cell for a {term}`divergence` count by how many of its ribbons that could drive an
{term}`AII amacrine cell` are linked to one, not by how many of all its ribbons are linked, and compare the two rules.
The example is rod bipolar (`RodBC`) divergence onto AII amacrine cells (`GAC Aii`) in RC1. The script reads RC1's
public OData service; no account and no Viking.

This is the divergence counterpart of
[Use the rod bipolar share of AII inputs as the linking rule for convergence](use-the-rod-bipolar-share-of-aii-inputs-as-the-linking-rule-for-convergence.md);
read that page first. [Measure convergence and divergence of a pathway](measure-convergence-and-divergence-of-a-pathway.md)
introduces the all-output rule (`Linked %`) that `convergence.py` uses as its {term}`inclusion rule`.

## Why a second rule

A rod bipolar {term}`ribbon synapse` drives AII cells and other amacrine cells; in RC1 most rod bipolar ribbons
linked to another class are linked to AI amacrine cells (`yAC Ai`). The all-output `Linked %` counts a ribbon linked only to an AI cell as linked, although it adds nothing to the AII
count. For divergence onto AII cells, only the ribbons that are or could be AII outputs matter.

Each ribbon on the rod bipolar cell goes into one group:

| Ribbons on the rod bipolar cell | In the AII share |
|---|---|
| Linked to at least one AII cell (`Post linked`) | Counted as linked |
| Linked to nothing, or to an unlabelled or doubtful cell and to no AII cell (`Could be post`) | Counted as not linked: each could hide an AII partner |
| Linked only to cells of other labelled classes (`Other classes`) | Left out: no AII partner is linked; `Other, one partner` of them have a single partner |

`Post linked %` = `Post linked` / (`Post linked` + `Could be post`).

As on the convergence side, the AII share is never higher than the all-output share, so the all-output rule is the
lenient one: it keeps a cell whose ribbons are linked to AI cells while AII partners may still be missing.

## 1. Install and download

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`divergence_linked_share.py <../../media/scripts/divergence_linked_share.py>`,
   {download}`pathway_linked_share.py <../../media/scripts/pathway_linked_share.py>`,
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
python divergence_linked_share.py --pre RodBC --post "GAC Aii" --out . --figure
```

It takes under a minute. `--min-linked` sets the cut for both rules (default 70 %, as in `convergence.py`);
`--snapshot <folder>` reads a saved snapshot instead of the service
([Deposit a snapshot with the methods table](deposit-a-snapshot-with-the-methods-table-for-a-fully-offline-rebuild.md)).
It writes three tables:

| File | Holds |
|---|---|
| `rc1_divergence_linked_RodBC_GACAii_cells.csv` | One row per rod bipolar cell: `Sections`, `OffEdge`, `Outputs` (ribbons), the all-output `Linked %`, `Post linked`, `Could be post`, `Other classes`, `Other, one partner`, `Post linked %`, `Divergence`, `Fragment partners`. |
| `..._rules.csv` | `convergence.estimates` of divergence under each rule: cells kept, median, IQR, maximum. |
| `..._cuts.csv` | For each linking cut in `inclusion_grid.py` (0, 50, 70, 90 %): whole cells (100 sections or more, nothing off the edge) each rule keeps, the median divergence under each, and the cells only one rule keeps. |

On 2026-12-07, for the rod bipolar cells with the most AII partners and the cells named in step 4:

| Cell | Ribbons | `Linked %` | `Post linked` | `Could be post` | `Other classes` | `Post linked %` | Divergence |
|---|---|---|---|---|---|---|---|
| 516 | 43 | 79 | 27 | 9 | 7 | 75 | 6 |
| 10872 | 39 | 82 | 32 | 7 | 0 | 82 | 6 |
| 10625 | 43 | 91 | 33 | 5 | 5 | 87 | 6 |
| 422 | 31 | 90 | 25 | 3 | 3 | 89 | 5 |
| 380 | 30 | 70 | 20 | 9 | 1 | 69 | 4 |
| 6163 | 30 | 73 | 20 | 9 | 1 | 69 | 3 |

The cuts table covers every whole rod bipolar cell, including those whose terminal is not drawn. Over the 92 whole
cells, the all-output rule kept 45 at 70 % and the AII rule 39; the median divergence was 2 under both rules at every
cut.

## 3. Plot the two shares

```{figure} ../_static/figures/divergence-linked-share/rc1_divergence_linked_RodBC_GACAii_cells.png
:alt: Scatter plot, one point per rod bipolar cell. Across, the share of all its ribbon outputs linked to a partner; up, the share of its possible AII outputs linked to an AII cell, both 0 to 100 percent. Orange squares are whole cells with 20 or more ribbons drawn, light blue triangles whole cells with fewer, open grey circles fragments. A grey diagonal marks equal shares; dotted lines at 70 percent. Orange squares hug the diagonal; triangles lie further below it.
:width: 90%

All-output linked share against AII linked share for each RC1 rod bipolar cell, 2026-12-07, with the 70 % cut on
both axes. Points below the diagonal are cells with ribbons linked only to other classes. From
`divergence_linked_share.py --pre RodBC --post "GAC Aii" --figure`.
```

Text version: every point lies on or below the diagonal. Most orange squares lie on or just below it, from about 20 to 100 percent across; a few sit up to 14 points below it between 79 and 91 percent across, and one sits at 20 across and 8 up. Several light blue triangles are at 100 percent across and 0 to 75 percent up.

`--figure` writes `rc1_divergence_linked_RodBC_GACAii_cells.png`. Cells with few ribbons drawn fall furthest below
the diagonal: with 1 to 3 ribbons, one ribbon linked to an AI cell moves the share by a third or more.

## 4. Combine with the ribbon cut and choose the rule

A rod bipolar cell whose terminal is not drawn reaches few AII cells whatever its linking, so apply the ribbon cut
first ([Check rod bipolar terminal completeness before a rod pathway analysis](check-rod-bipolar-terminal-completeness-before-a-rod-pathway-analysis.md)).
Start `python` in the folder and paste:

% check: run
```python
from divergence_linked_share import divergence_share
from terminal_completeness import MIN_RIBBONS

cells = divergence_share("RodBC", "GAC Aii")
drawn = cells[(cells["Sections"] >= 100) & (cells["OffEdge"] == 0) & (cells["Outputs"] >= MIN_RIBBONS)]
open_dyads = drawn["Post linked"] + drawn["Could be post"] + drawn["Other, one partner"]
shares = {"all outputs": drawn["Linked %"],
          "AII outputs": drawn["Post linked %"],
          "AII outputs, one-partner ribbons open": (100 * drawn["Post linked"] / open_dyads).round()}
for name, share in shares.items():
    kept = drawn[share >= 70]
    print(f"{name}: {len(kept)} of {len(drawn)} cells, median divergence {kept['Divergence'].median():g}, "
          f"quartiles {kept['Divergence'].quantile(0.25):g} to {kept['Divergence'].quantile(0.75):g}")
```

The third share also counts a ribbon linked to a single cell of another class as a possible AII output: a rod
bipolar ribbon often has two partners (a {term}`dyad`), so the AII half may be unlinked. On 2026-12-07:

| Rule at 70 % | Cells kept (of 36) | Median divergence | Quartiles |
|---|---|---|---|
| All outputs | 22 | 3 | 3 to 4.75 |
| AII outputs | 20 | 3 | 3 to 5 |
| AII outputs, one-partner ribbons open | 16 | 3 | 3 to 4.25 |

What the RC1 example shows:

- **The linking rule does not move the median.** All three rules give a median of 3 AII cells per rod bipolar
  cell; the AII rules keep fewer cells. The all-output rule also keeps cells 380 and 6163 (70 % and 73 % of all
  ribbons linked, 69 % of their possible AII ribbons), which reach 4 and 3 AII cells.
- **The ribbon cut moves it.** Without it the median is 2 under every rule, as on
  [Report a result under every combination of inclusion rules](report-a-result-under-every-combination-of-inclusion-rules.md).
- **Few ribbons go only to other classes.** On whole cells, 117 of 1479 ribbons are linked only to other labelled
  classes, and 115 of those have a single partner.

So:

1. **Use the AII share as the linking rule** when the count must not rise with more linking, together with the ribbon
   cut. A cell that passes has few ribbons left that could hide an AII partner.
2. **Report the all-output and AII rules** in a robustness table, with the cells each keeps and the medians
   ([Report a result under every combination of inclusion rules](report-a-result-under-every-combination-of-inclusion-rules.md)).
3. **Say which share you used** in the methods: "the share of ribbon synapses linked to an AII cell, out of those
   linked to an AII cell, to an unlabelled cell, or to nothing".

## Read it with care

- **Generic labels count as other classes.** A ribbon linked to a cell labelled only `AC` or `GAC` is left out, but
  such a cell could be an AII cell ([Which labels to trust](../explanation/which-labels-to-trust.md)). How much this
  moves the result: [Check how generic labels (AC, GAC, BC) move a pathway share](check-how-generic-labels-move-a-pathway-share.md).
- **One partner per ribbon is common.** Of the rod bipolar ribbons linked to an AII cell, most have one linked
  partner, so a single partner of another class does not prove that an AII half is missing. The third share in step 4
  is the worst case.
- **Counts are lower bounds.** Only linked synapses count, as on the convergence page.
- **Another pathway:** `--pre` and `--post` take any labels, as in `convergence.py`. The outputs counted are the
  synapse kinds the two classes are linked by.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `divergence_linked_share.py: error: no linked synapse from a cell labelled 'RodBc' onto one labelled 'GAC Aii'; labels must match exactly, including case and spaces` | A label is misspelled | Labels are case- and space-sensitive; quote labels with spaces |
| `ModuleNotFoundError: No module named 'pathway_linked_share'` (or another script) | A script is missing from the folder | Download every script in step 1 |
| `KeyError: 'query not in snapshot ...'` | `--snapshot` points at a snapshot recorded for other classes | Record a snapshot for these classes ([Deposit a snapshot with the methods table](deposit-a-snapshot-with-the-methods-table-for-a-fully-offline-rebuild.md)) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib | `python -m pip install matplotlib` |
| The cells or numbers differ from this page | Annotators have traced and linked more since 2026-12-07 | Nothing: the script reads the current data |
