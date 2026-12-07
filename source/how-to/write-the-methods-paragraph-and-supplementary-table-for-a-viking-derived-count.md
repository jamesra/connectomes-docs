---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/methods_table.py (cell_table, paragraph, git_blob; provenance JSON fields)"
  - "connectomes-docs:media/scripts/odata_snapshot.py (software, now)"
  - "connectomes-docs:media/scripts/convergence.py (pathway; MIN_SECTIONS, MIN_LINKED)"
  - "connectomes-docs:media/scripts/convergence_grid.py (partners_drawn)"
  - "connectomes-docs:media/scripts/terminal_completeness.py (MIN_RIBBONS)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (ODATA, doubtful)"
  - "connectomes-docs:source/reference/example-volumes.md (RC1 publications)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes, StructureSpatialCaches and Locations of the RodBC and GAC Aii cells; 2026-12-07)"
---

# Write the methods paragraph and supplementary table for a Viking-derived count

Write the methods text and the per-cell supplementary table for a count read from a Viking volume, such as rod
bipolar divergence onto AII amacrine cells, so a reviewer can see which cells were counted, why the others were left
out, and rebuild the number. The script reads RC1's public OData service; no account and no Viking.

[Cite the data and tools](../reference/cite-the-data-and-tools.md) lists the papers to cite.
[Make an analysis reproducible](make-an-analysis-reproducible.md) saves the rows themselves. This page turns both
into text and a table.

## The template

A methods paragraph for a count needs every item below. Leave one out and a reviewer will ask for it.

| Item | What to write | RC1 example |
|---|---|---|
| Volume and its paper | The volume's name and the paper that published it ([Example volumes](../reference/example-volumes.md)) | RC1 (Anderson et al. 2011, *Molecular Vision* 17: 355-379; Anderson et al. 2009, *PLoS Biology* 7(3): e1000074) |
| Date the annotations were read | The UTC date (annotators edit every day) | 2026-12-07 |
| How they were read | The OData service address, and the script or query | `https://websvc.codepharm.net/RC1/OData/`, `convergence.py` and `methods_table.py` |
| Which version of the script | The script's git blob ID, and the commit that holds it | Blob IDs in `..._provenance.json` (step 3) |
| Classes | That labels are the annotators' on that date, and how doubtful labels were treated | `RodBC`, `GAC Aii`; labels with `?` counted as unlabelled |
| The count | Exactly what is counted, and that only linked synapses count | Distinct AII cells reached by linked synapses; a lower bound |
| Inclusion rules | Each rule as a number, and how the numbers were fixed | 100 sections, nothing off the edge; 20 ribbons drawn; 70 % linked; fixed from spans and counts before the result |
| Linking share | The linked share of the included cells' contacts | Median 89 % (range 70 to 98 %) |
| Tracing extent | Sections the included cells span | Median 304 (range 279 to 371) |
| Cells | How many cells had a contact, how many were included | 22 of 103 |
| Result | Median, quartiles, range, n | 3 (quartiles 3 to 4.75; range 2 to 6; n = 22) |
| Robustness | The range over other defensible rules | From the robustness grid |
| Positions | Whether the analysis used volume positions, and when they were last refreshed | Not used (counts only) |

## 1. Install and download

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`methods_table.py <../../media/scripts/methods_table.py>`,
   {download}`convergence_grid.py <../../media/scripts/convergence_grid.py>`,
   {download}`inclusion_grid.py <../../media/scripts/inclusion_grid.py>`,
   {download}`odata_snapshot.py <../../media/scripts/odata_snapshot.py>`,
   {download}`terminal_completeness.py <../../media/scripts/terminal_completeness.py>`,
   {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.

## 2. Write the paragraph and the table

Run it for divergence (under a minute):

% check: run
```console
python methods_table.py --measure divergence --pre RodBC --post "GAC Aii" --out .
```

`--min-sections`, `--min-ribbons` and `--min-linked` set the cuts (defaults 100, 20 and 70). For convergence onto AII
cells, where the ribbon cut applies to the partners
([Build a robustness table for convergence onto AII cells](build-a-robustness-table-for-convergence-onto-aii-cells.md)):

% check: run
```console
python methods_table.py --measure convergence --pre RodBC --post "GAC Aii" --out .
```

Each run writes three files:

| File | Holds |
|---|---|
| `rc1_methods_<measure>_RodBC_GACAii_methods.txt` | The methods paragraph, every number filled in from this run. |
| `rc1_methods_<measure>_RodBC_GACAii_cells.csv` | Table S1: one row per cell of the measured class with a contact of the pathway. |
| `rc1_methods_<measure>_RodBC_GACAii_provenance.json` | Service, `read_started_utc` and `read_finished_utc`, the cuts, Python and package versions, and `sha256` and `git_blob` of every script the run loaded. |

Table S1 has these columns:

| Column | Holds |
|---|---|
| `Cell` | Structure ID; the same number finds the cell in Viking ([Find a cell](find-a-cell.md)). |
| `Sections`, `OffEdge` | Sections the cell spans; locations marked off the edge. |
| `Contacts drawn`, `Linked %` | Ribbon outputs (divergence) or postsynaptic sites (convergence) drawn, and the share linked. |
| `Count` | The cell's divergence or convergence. |
| `Partners left out` | Convergence only: partners the ribbon cut did not count. |
| `Included`, `Left out because` | Whether the cell counts, and the first rule it failed: `fragment`, `off the edge`, `terminal not drawn` or `not linked`. |

## 3. The filled-in RC1 example

On 2026-12-07 the divergence run wrote:

> Annotations of volume RC1 (Anderson et al., 2011; Anderson et al., 2009) were read from its public OData service
> (https://websvc.codepharm.net/RC1/OData/) on 2026-12-07 (UTC) with convergence.py, convergence_grid.py,
> inclusion_grid.py and methods_table.py (git blob IDs in the supplementary provenance file) from the
> connectomes-docs repository. Cell classes are the annotators' labels on that date; labels marked doubtful (with
> '?') were counted as unlabelled. Divergence is the number of distinct GAC Aii cells onto which a RodBC cell makes at
> least one synapse linked to a postsynaptic site on that cell. Synapses not linked to a partner do not count, so
> every value is a lower bound. A RodBC cell was included when it spans 100 sections or more with no location marked
> off the edge, has 20 or more output synapses drawn, and has 70 % or more of them linked to a partner. The rules
> were fixed from the cells' spans, contact counts and linked shares before the result was computed. Of 103 RodBC
> cells with a contact of this pathway, 22 were included (Table S1 lists every cell and the first rule that left it
> out). Included cells spanned 304 sections (median; range 279 to 371) and had 89 % of their output synapses linked
> (median; range 70 to 98 %). Median divergence was 3 (quartiles 3 to 4.75; range 2 to 6; n = 22 cells).

Add one sentence on robustness from the grid
([Report a result under every combination of inclusion rules](report-a-result-under-every-combination-of-inclusion-rules.md),
step 3), and the RC1 papers in the reference list ([Example volumes](../reference/example-volumes.md)). Write the
class labels as the cell types they stand for in the rest of the paper (rod bipolar cells, AII amacrine cells), and
give the labels once so a reader can find the cells.

To find the commit that holds a script version, clone the documentation repository and search for the blob ID from
the provenance file:

% check: skip needs a clone of the documentation repository
```console
git clone https://github.com/jamesra/connectomes-docs
git -C connectomes-docs log --oneline --find-object=<git_blob from the provenance file>
```

The ID is that of the file's exact bytes: a script saved with different line endings has a different ID, so keep the
copies you ran.

To see why cells were left out, start `python` in the folder and paste:

% check: run
```python
import pandas as pd

cells = pd.read_csv("rc1_methods_divergence_RodBC_GACAii_cells.csv")
print(cells["Left out because"].fillna("(included)").value_counts().to_string())
```

On 2026-12-07 it listed 56 `terminal not drawn`, 22 included, 14 `not linked`, 6 `fragment` and 5 `off the edge`.
Give these numbers in the text or the table legend: a reader needs to know that most rod bipolar cells were left out
because their terminal was not drawn, not because of their result.

## 4. What reviewers ask for

| Question | Answer from |
|---|---|
| Which cells, exactly? | Table S1 (`Cell` IDs open in Viking) |
| Why were so many cells left out? | `Left out because` counts (step 3) and the rule values |
| Were the rules chosen after seeing the result? | The sentence on how the rules were fixed, and the robustness grid with every combination |
| Does the result depend on the rules? | [The divergence grid](report-a-result-under-every-combination-of-inclusion-rules.md) or [the convergence grid](build-a-robustness-table-for-convergence-onto-aii-cells.md), as a supplementary table |
| Is the count complete? | It is a lower bound: only linked synapses count. Give the linking share, and see [Measure linking completeness per class before a partner analysis](measure-linking-completeness-per-class-before-a-partner-analysis.md) |
| Does tracing extent drive it? | The sections spanned, and a comparison at equal extent ([Compare a median count between two classes with tracing extent as a covariate](compare-a-median-count-between-two-classes-with-tracing-extent-as-a-covariate.md)) |
| Are the cell classes right? | Labels are annotators'; say how you checked the classes you rely on ([Which labels to trust](../explanation/which-labels-to-trust.md)) |
| What is the confidence interval? | [Put a confidence interval on a per-band median](put-a-confidence-interval-on-a-per-band-median.md) |
| Can I rebuild the number? | The provenance file, the scripts and a saved snapshot ([Make an analysis reproducible](make-an-analysis-reproducible.md)) |
| Can I see a cell? | Give the volume and cell ID; RC1 opens in Viking without an account ([Your first Viking session](../tutorials/first-viking-session.md)) |

## Read it with care

- **The paragraph is a draft.** It states what the script did. Check each sentence against your analysis, and rewrite
  the parts you changed (another count, other rules).
- **The provenance file does not hold the rows.** OData has no dated view: to rebuild the number offline, also save a
  snapshot ([Make an analysis reproducible](make-an-analysis-reproducible.md)) and deposit it.
- **Counts don't use volume positions**, so RC1's stale positions
  ({ref}`RC1 volume positions <rc1-volume-positions-stale>`) don't affect this example. An analysis that uses
  distances must say when the positions were last refreshed.
- **If you traced cells yourself**, give the Viking version from the window title and cite the Viking paper
  ([Cite the data and tools](../reference/cite-the-data-and-tools.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `methods_table.py: error: no linked synapse from a cell labelled 'RodBc' onto one labelled 'GAC Aii'; labels must match exactly, including case and spaces` | A label is misspelled, or the pathway has no linked synapse | Labels are case- and space-sensitive; quote labels with spaces |
| `ModuleNotFoundError: No module named 'odata_snapshot'` (or another script) | A shared script is not in the folder | Download all ten scripts (step 1) |
| `git log --find-object` prints nothing | The script's bytes differ from every committed version (edited, or saved with other line endings) | Download the script again from the page, or record your edited copy's SHA-256 and deposit it |
| The numbers differ from this page | Annotators have traced and linked more since 2026-12-07 | Nothing: the script reads the current data |
