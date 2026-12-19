---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21"
  - connectomes-docs:media/scripts/dyad_composition.py (this page's script)
  - "connectomes-docs:media/scripts/ribbon_partners.py (release_sites: halves linked to the same postsynaptic half merged; per_cell: Linked %)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links: linked contacts, oriented pre to post, cell-to-itself links left out)"
  - connectomes-docs:media/scripts/partner_classes.py (structure_types)
  - connectomes-docs:media/scripts/ribbons_per_terminal.py (its RibbonSites, ribbons merged by distance, 0.3 µm on a shared section)
  - connectomes-docs:source/how-to/trace-a-dyad-or-triad.md (one presynaptic half linked once to each partner)
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes; Structures and StructureLinks of the whole volume; cells labelled CBb3, CBb3n, CBb5 and CBb6 and their partners' labels; 2026-12-07)"
---

(dyad-composition)=
# Which partner classes share a ribbon (dyad composition) per bipolar class

For every ribbon release site with two or more linked partners, list which classes the partners belong to, and count
per bipolar cell and class how often each pair occurs: amacrine with ganglion, amacrine with amacrine, and so on. The
example is RC1's ON cone bipolar labels `CBb3`, `CBb3n`, `CBb5` and `CBb6`. No account and no Viking.

At a {term}`dyad` the ribbon faces two postsynaptic processes. Which two matters for the circuit: a ganglion cell
process takes the bipolar cell's signal out of the retina, and an amacrine cell process beside it can feed back onto
the same terminal or forward onto the ganglion cell ([Find reciprocal and serial motifs](find-reciprocal-and-serial-motifs.md)).
The classic description of a cone bipolar dyad is one amacrine and one ganglion cell process (Dowling and Boycott
1966). This page measures what RC1's links and labels say, and how far they can say it.

How many partners each site has is on [Count ribbon synapse partners](count-ribbon-synapse-partners-dyads-and-triads-per-class.md);
this page starts where that one ends, from the same release sites.

The main thing to know before you start: **a dyad tells you its composition only when both partner cells carry a
label.** On RC1 most do not yet, so read step 3 before any number.

(dyad-composition-what)=
## What is counted

Two scripts on this site call something a release site, and they merge ribbons differently:

| Name | Script | Two ribbon halves are one release site when |
|---|---|---|
| `RibbonSites` | `ribbons_per_terminal.py` ([Compare ribbon counts per terminal](compare-ribbon-counts-per-terminal-between-two-classes.md)) | their lines lie within 0.3 µm of each other on a shared section (by position) |
| `RibbonSites`, `Site` | `ribbon_partners.py`, and this page's `dyad_composition.py` | they are on the same cell and linked to the same postsynaptic half (by link) |

This page uses the second, so its sites do not read positions. A ribbon drawn as two halves, each
linked to a different partner, stays two sites with one partner each (see Limits).

Each partner cell's label is put in a broad group by its prefix, in `GROUPS` at the top of the script. For RC1:
`GC...` is ganglion; `AC...`, `yAC...` and `GAC...` are amacrine; `CB...` and `RodBC` are bipolar; anything else is
other. A partner with no label, or with a `?` in its label (`GC?`, `?`), is **unlabelled**. These prefixes are RC1's
labelling, an example: for another volume, edit `GROUPS` to its labels.

The script writes three tables:

| File | One row per | Columns |
|---|---|---|
| `rc1_<label>_dyad_sites.csv` | release site with 2 or more partner cells | `Site` (ID of one of its ribbon halves), `Cell`, `RibbonIDs` (all its halves), `Partners` (partner cells), `PartnerCells` (each partner as `ID (label)`), `Composition` (the partners' groups, sorted, e.g. `amacrine + ganglion`), `Labelled` (every partner labelled) |
| `rc1_<label>_dyad_cells.csv` | bipolar cell | `RibbonSites` and `LinkedSites` (by link, as above), `Linked %`, then its dyads (sites with exactly 2 partners) by kind: `amacrine + ganglion`, `amacrine + amacrine`, `ganglion + ganglion`, `other pair` (both labelled, another pair), `unlabelled partner`; `Dyads`, `LabelledDyads`, and `AC+GC %` (share of its labelled dyads that are amacrine + ganglion) |
| `rc1_dyad_composition.csv` | label, rule and kind | `Rule` (`all cells`, or `50 %+ linked`: cells with at least half their sites linked), `Cells`, `Dyads`, `% of labelled dyads`, `Cells with one`, `Cells with labelled dyads` |

Sites with 3 or more partners keep their full composition in the sites table; the cell and class tables count
dyads only.

(dyad-composition-steps)=
## 1. Find the compositions

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`dyad_composition.py <../../media/scripts/dyad_composition.py>`,
   {download}`ribbon_partners.py <../../media/scripts/ribbon_partners.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it for the four labels (about half a minute; it reads every link of the volume once):

   % check: run
   ```console
   python dyad_composition.py --label CBb3 --label CBb3n --label CBb5 --label CBb6 --out .
   ```

It prints one line per label. On 2026-12-07:

```text
CBb3: 183 dyads, 42 with both partners labelled: {'amacrine + ganglion': 11, 'amacrine + amacrine': 29, 'ganglion + ganglion': 2, 'other pair': 0}; 22 sites with 3 or more partners
CBb3n: 227 dyads, 40 with both partners labelled: {'amacrine + ganglion': 13, 'amacrine + amacrine': 23, 'ganglion + ganglion': 4, 'other pair': 0}; 31 sites with 3 or more partners
CBb5: 453 dyads, 84 with both partners labelled: {'amacrine + ganglion': 19, 'amacrine + amacrine': 64, 'ganglion + ganglion': 0, 'other pair': 1}; 107 sites with 3 or more partners
CBb6: 135 dyads, 48 with both partners labelled: {'amacrine + ganglion': 12, 'amacrine + amacrine': 36, 'ganglion + ganglion': 0, 'other pair': 0}; 19 sites with 3 or more partners
```

Only 18 to 36 % of the dyads have both partners labelled. Add `--figure` to draw the labelled ones:

```{figure} ../_static/figures/dyad-composition/rc1_dyad_composition.png
:alt: Horizontal stacked bars, two per class: all cells, and cells with at least half their ribbon sites linked. Each bar splits dyads into amacrine plus ganglion (blue, plain), amacrine plus amacrine (orange, diagonal hatching), ganglion plus ganglion (green, dotted) and other pair (pink, cross-hatched). Amacrine plus amacrine is the largest part of every bar. Dyad and cell counts are printed beside each bar. Numbers in the text version below.
:width: 90%

Dyads of RC1's ON cone bipolar labels whose two partner cells are both labelled, by the partners' groups, for all
cells and for cells with half their ribbon sites linked, from `dyad_composition.py --figure` (RC1 OData,
2026-12-07). The text beside each bar gives the dyads and the cells they come from.
```

Text version: Horizontal stacked bars, two per label: all cells, and cells with at least half their ribbon sites linked. Each bar splits the dyads with both partners labelled into amacrine + ganglion (blue, plain), amacrine + amacrine (orange, diagonal hatching), ganglion + ganglion (green, dotted) and other pair (pink, cross-hatched), 0 to 100 per cent. Amacrine + amacrine is the largest part of every bar, 58 to 78 per cent; amacrine + ganglion 20 to 41 per cent; ganglion + ganglion appears only for CBb3 and CBb3n, at most 10 per cent. Beside each bar: CBb3 42 dyads from 10 cells and 22 from 3; CBb3n 40 from 17 and 24 from 8; CBb5 84 from 11 and 73 from 6; CBb6 48 from 7 and 37 from 4.

(dyad-composition-labels)=
## 2. Check how much the labels can tell

Start `python` in the folder and paste. It prints every composition with the unlabelled partners left in, the cells
that have at least 5 labelled dyads, and the three commonest labelled pairs per label by exact label:

% check: run
```python
import pandas as pd

pd.set_option("display.width", 200)
labels = ("CBb3", "CBb3n", "CBb5", "CBb6")
sites = pd.concat(pd.read_csv(f"rc1_{label}_dyad_sites.csv") for label in labels)
cells = pd.concat(pd.read_csv(f"rc1_{label}_dyad_cells.csv") for label in labels)

dyads = sites[sites["Partners"] == 2]
print("Dyads by composition, unlabelled partners included:")
print(pd.crosstab(dyads["Composition"], dyads["Label"]).to_string(), "\n")

print("Cells with 5 or more labelled dyads:")
enough = cells[cells["LabelledDyads"] >= 5]
print(enough[["Label", "Cell", "Linked %", "Dyads", "LabelledDyads", "AC+GC %"]].to_string(index=False), "\n")

print("Most common labelled pairs, by exact label:")
labelled = dyads[dyads["Labelled"]]
pairs = labelled["PartnerCells"].str.replace(r"\d+ \(([^)]*)\)", r"\1", regex=True)
print(pairs.groupby(labelled["Label"]).value_counts().groupby(level=0).head(3).to_string())
```

On 2026-12-07 the first table was:

| Composition | `CBb3` | `CBb3n` | `CBb5` | `CBb6` |
|---|---|---|---|---|
| amacrine + amacrine | 29 | 23 | 64 | 36 |
| amacrine + ganglion | 11 | 13 | 19 | 12 |
| ganglion + ganglion | 2 | 4 | 0 | 0 |
| amacrine + bipolar | 0 | 0 | 1 | 0 |
| amacrine + unlabelled | 60 | 68 | 115 | 51 |
| ganglion + unlabelled | 9 | 5 | 21 | 9 |
| bipolar + unlabelled | 1 | 0 | 0 | 0 |
| unlabelled + unlabelled | 71 | 114 | 233 | 27 |

And 1 to 5 cells per label had 5 labelled dyads or more (`CBb3` 3, `CBb3n` 1, `CBb5` 5, `CBb6` 4); one `CBb5` cell
alone holds 28 of its label's 84 labelled dyads.

(dyad-composition-read)=
## 3. Read the result

- **Most dyads can't be classified yet.** 64 to 82 % have at least one partner cell that nobody has labelled.
- **Labels are not missing at random.** Where one partner is labelled, it is an amacrine cell five to fourteen times
  as often as a ganglion cell. Either amacrine partners are commoner, or an amacrine piece is easier to name than a
  ganglion cell dendrite, which must be followed to its soma or axon. The counts can't tell these apart, so the
  share of amacrine + amacrine among labelled dyads (58 to 78 % here) is an upper bound shaped by labelling, not a
  measurement of the tissue. It disagrees with the classic amacrine + ganglion dyad; that disagreement is a reason to
  label partners, not a finding.
- **A few cells carry the result.** With cells as samples, each label has 1 to 5 cells with enough labelled dyads,
  and their `AC+GC %` spreads from 0 to 50 %. That is too few to compare classes
  ([Compare two cell classes statistically](compare-two-cell-classes-statistically.md) needs more cells). Pooled
  dyads are dominated by those cells.
- **The thoroughly linked cells hold most labelled dyads**: 22 of 42 (`CBb3`), 24 of 40 (`CBb3n`), 73 of 84
  (`CBb5`) and 37 of 48 (`CBb6`). For `CBb5` and `CBb6` the `50 %+ linked` bars therefore match the `all cells`
  bars; for `CBb3` and `CBb3n` they rest on 3 and 8 cells and move by up to 15 points.

What to do next, in order:

1. Pick the cells with the most dyads that have an unlabelled partner (`unlabelled partner` in
   `rc1_<label>_dyad_cells.csv`) and open their sites in Viking from `rc1_<label>_dyad_sites.csv`: `Site` and
   `RibbonIDs` are structure IDs, which **Go to Structure ID** (F11) accepts like a cell number ([Find a cell](find-a-cell.md)).
2. Trace and label the unlabelled partners of those sites
   ([Match an unlabelled cell to a class](match-an-unlabelled-cell-to-a-class.md),
   [Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md)).
   Label every partner of a site, not only the easy ones, or the bias above stays.
3. Run step 1 again. Report the composition per cell, for cells whose dyads are all or nearly all labelled, with the
   rule written before the result ([Measure linking completeness per class](measure-linking-completeness-per-class-before-a-partner-analysis.md)
   explains such rules).

Write the result up with the date and the rule ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

(dyad-composition-limits)=
## Limits

- **Linked partners only.** A dyad with one partner linked is a single-partner site here and has no composition. The
  numbers are about linked dyads, which [Count ribbon synapse partners](count-ribbon-synapse-partners-dyads-and-triads-per-class.md)
  shows are a minority of all ribbons.
- **One ribbon, two halves, two partners.** A ribbon drawn as two presynaptic halves, each linked to a different
  partner, is two single-partner sites and its dyad is lost. Only the image tells
  ([Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md)).
- **Two pieces of one cell.** Two partner structures that are pieces of one cell not yet joined count as two
  partners; a `ganglion + ganglion` dyad is worth opening to check
  ([Link the pieces a merge left apart](link-the-pieces-a-merge-left-apart.md)).
- **Groups are coarse.** `amacrine` lumps many types. The sites table keeps the exact labels for finer questions.
- **Labels can be wrong.** A label is someone's call ([Which labels to trust](../explanation/which-labels-to-trust.md)).

(dyad-composition-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `<label>: 0 dyads, 0 with both partners labelled: ...` | The label is not spelled as in RC1, or no ribbon of the class has two linked partners | Copy the label from the label list in [Query annotations with OData](query-annotations-with-odata.md) |
| `ModuleNotFoundError: No module named 'ribbon_partners'` | A script is not in the folder | Download all five scripts into one folder (step 1) |
| `FileNotFoundError: ... rc1_CBb3_dyad_sites.csv` | Step 2 ran in another folder than step 1 | Start `python` in the folder that holds the CSV files |
| Every partner shows as `other` | Another volume's labels don't match RC1's prefixes | Edit `GROUPS` in `dyad_composition.py` |
| `requests.exceptions.ReadTimeout` | The OData service was slow | Run the command again |

## Reference

Dowling JE, Boycott BB (1966). Organization of the primate retina: electron microscopy. *Proceedings of the Royal
Society of London B* 166: 80-111.
