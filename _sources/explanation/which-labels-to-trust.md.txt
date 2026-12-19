---
page-kind: explanation
sources:
  - connectomes-docs:media/scripts/label_evidence.py
  - "connectomes-docs:media/scripts/connectivity_matrix.py (cell_classes: a row per label with --min-cells cells; doubtful labels into (no label))"
  - "connectomes-docs:media/scripts/pathway_linked_share.py and divergence_linked_share.py (Other classes, Could be pre/post)"
  - "connectomes-docs:source/how-to/export-cmp-channel-intensities-per-cell.md (yAC GABAergic, GAC glycinergic)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Structure.sql (Label, Notes, Tags, Confidence, Verified; no label history)"
  - "Viking:Servers/AnnotationDatabase/dbo/Stored Procedures/MergeStructures.sql (BEGIN/END MERGE FROM markers)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (the Done tag on F8)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures of type Cell with Label, Notes, Tags; Locations grouped by cell; Structures grouped by Verified and Confidence; 2026-12-06)"
  - "Papers:23042441 (Lauritzen et al. 2013, CBa/CBb naming by sublamina), 25237297 (Marc et al. 2014, AII glycinergic, rod bipolar ribbons onto AII)"
---

# Which labels to trust

A cell's label in RC1 is a class an annotator typed, not a measurement. This page explains what else the database
holds about each cell (its label history, review tags, and how far it was traced) and how to use that to decide
which labels can carry an argument. It describes only what the data contain; the lab's own criteria for assigning a
class are in the papers ([Cite the data and tools](../reference/cite-the-data-and-tools.md)).

To see the current numbers for every label, run {download}`label_evidence.py <../../media/scripts/label_evidence.py>`
(with {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` in the same folder):

% check: run
```console
python -m pip install requests pandas
python label_evidence.py --out .
```

It prints one row per label carried by at least 15 cells and writes `rc1_label_evidence.csv`, one row per cell with
every piece of evidence below.

## The label is free text

`Label` is up to 64 characters of text with no list behind it. The same field holds three kinds of answer:

- **No class yet:** empty, missing, or the text `NULL`. Most cells in RC1 are in this group.
- **A broad class:** `AC` (amacrine cell), `GC` (ganglion cell), `CB` (cone bipolar cell), `BC` (bipolar cell). The cell has
  been seen well enough to place it in a family, not to name its type.
- **A narrow class:** `CBb6`, `CBa2`, `GAC Aii`, `yAC SAC` and the like.

A `?` in the label (`GC?`, `GAC Aii?`) is the annotator's own doubt. Spelling is not checked, so look for near
variants (`CBa2-3`, `CBa2w`) when you collect a class; the label list with counts is under "Find cells" in
[Query annotations with OData](../how-to/query-annotations-with-odata.md).

The summary shows how labels go with tracing: cells with no label or a broad label are mostly short fragments of a
few sections, and narrow labels sit on cells traced through much of the volume. A broad label on a fragment says
"seen, not studied", not "studied, and it is an amacrine cell of no known type".

## A broad label in a connectivity matrix is not a cell type

A class-by-class connectivity matrix gives a label its own row and column when enough cells carry it
(`--min-cells` in `connectivity_matrix.py`). In RC1 the broad labels have thousands of cells, so they get rows and
columns like any class. But an `AC` row is not a cell type: it holds every amacrine cell nobody has classified yet,
of many types. Its links are partners that are traced and still unclassified, like `(no label)`.

The squares between two narrow classes are the same whether the broad labels have rows or are folded into
`(no label)`. What changes is everything computed **over a row or column**:

- the share of a class's links that reach a classified partner;
- a share **among labelled partners** ("of the AII cells' labelled inputs, what share comes from rod bipolar cells");
- which partner class looks largest in a row.

Which labels are broad depends on the volume and the question. In RC1, `AC`, `GC`, `CB` and `BC` name only a cell
family, `yAC` (GABAergic) and `GAC` (glycinergic) only a transmitter
([Export molecular (CMP) channel intensities per cell](../how-to/export-cmp-channel-intensities-per-cell.md)).
`CBa` and `CBb` name only OFF or ON (the lab's naming: an OFF cone bipolar cell arborizing mainly in sublamina 1 is
`CBa1`, an ON one in sublamina 5 `CBb5`; Lauritzen et al. 2013,
[PMID 23042441](https://pubmed.ncbi.nlm.nih.gov/23042441/)), so they are broad for a question about cone bipolar
types.
[Check generic labels in a connectivity matrix](../how-to/check-generic-labels-in-a-connectivity-matrix.md) measures
how much each number moves.

A pathway share (of a rod bipolar cell's outputs, the share onto AII cells) has the same blind spot. A partner with
another class's label is known not to be the pathway's class and is left out of the share, but a broad label is a
class label too: a cell labelled only `BC` could be a rod bipolar cell, and one labelled `AC` or `GAC` could be an
AII cell, which is glycinergic and receives rod bipolar cell ribbons (Marc et al. 2014,
[PMID 25237297](https://pubmed.ncbi.nlm.nih.gov/25237297/)). Counting such cells as another class makes the share look more complete than it may
be. `yAC` cannot hide an AII cell: in RC1 it marks GABAergic amacrine cells, which rank high on GABA and low on
glycine. [Check how generic labels move a pathway share](../how-to/check-how-generic-labels-move-a-pathway-share.md)
measures it.

## Labels change, and only the notes remember

The database keeps one label per cell and no history of it. Annotators who reclassify a cell often write the old
label in the cell's notes, as `Original label: CBb5i` or `formerly CBb5-6i <date> <initials>`. Cell 180 is an example:
[`Structures(180)?$select=ID,Label,Notes`](https://websvc.codepharm.net/RC1/OData/Structures(180)?$select=ID,Label,Notes).
The script's `Relabelled %` column is the share of a label's cells whose notes name a different earlier label.

Read a high share as a sign of work, not of error: in RC1 the narrow bipolar classes were revised as a group, and
most of their cells carry an earlier, broader or different label in the notes. Two things follow:

- A figure or count made before the revision used different classes. Compare with older papers class by class.
- Where the notes give no history, you can't tell a label nobody revisited from one that was right first time.

Merges leave a trace too: when two structures are merged, Viking appends the merged structure's notes between
`*****BEGIN MERGE FROM <ID>*****` and `*****END MERGE FROM <ID>*****`. It does so only when the merged structure had
notes, so the `Merges` count is a lower bound.

## Review tags are sparse and mean "someone finished"

Two kinds of tag record that a person finished with a cell:

- **Initials with the value `DONE`**, such as `<Attrib Name="<initials>" Value="DONE" />` on cell 180: an older
  lab convention. The name is the reviewer's initials.
- **Viking's `Done` tag**, set with **F8**, whose value is the user name
  ([Work alongside other annotators](../how-to/work-alongside-other-annotators.md)).

Neither says what was finished: the tracing, the synapses, or the classification. In RC1 only a small share of
cells carry either, almost all in the narrow bipolar classes (the `Reviewed %` column). A cell without the tag is
not unreviewed; it is unrecorded.

Two other tags describe the cell's state: `Fragment`, on pieces not yet joined to a cell, and `Soma` (Viking's
**F2** key), on cells whose cell body an annotator marked. A labelled cell with its soma in the volume is easier to
check than a labelled process.

The `Confidence` and `Verified` fields look like the right place for this, but annotators rarely set them: almost
every cell has the defaults, 0.5 and false
([`Structures?$apply=filter(TypeID eq 1)/groupby((Verified,Confidence),aggregate($count as N))`](https://websvc.codepharm.net/RC1/OData/Structures?$apply=filter(TypeID%20eq%201)/groupby((Verified,Confidence),aggregate($count%20as%20N)))).
Don't filter on them.

## How far the cell was traced

A narrow label on a cell traced across a few sections rests on little. The evidence columns:

| Column | Means |
|---|---|
| `Locations` | Shapes drawn for the cell: a rough measure of tracing effort. |
| `MinZ`, `MaxZ`, `Sections` | The section range the cell spans. |
| `Terminal` | Locations marked as the true end of a process ([Mark the ends of a cell](../how-to/mark-the-ends-of-a-cell.md)). |
| `OffEdge` | Locations where the process leaves the imaged volume: the cell continues outside RC1. |

[Compare the cells of one class](../tutorials/compare-cells-of-one-class.md) shows how tracing extent drives synapse
counts; the same holds for the class itself, since the features that separate classes (where the axon stratifies,
which cells it contacts) are visible only where the cell was traced.

## Putting it together

For each cell your result depends on, the CSV gives the evidence in one row. A label is strongest when:

1. it is narrow and has no `?`;
2. the cell is traced over a long section range, with a soma;
3. the notes show it was revisited (an earlier label) or a review tag is set;
4. the features that define the class can be checked: for a bipolar cell, its axon depth in the IPL
   ([Place cells by depth in the retina](../how-to/place-cells-by-depth-in-the-retina.md)) and its partners
   ([Find the partner classes of a cell class](../how-to/find-the-partner-classes-of-a-cell-class.md)).

Report the cells you used by ID with their labels on the date you queried, so a later reader can tell a change of
label from a change of result ([Cite the data and tools](../reference/cite-the-data-and-tools.md)). Ask the lab before
publishing a result that rests on a label the data support weakly.
