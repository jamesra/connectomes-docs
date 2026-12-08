---
page-kind: tutorial
sources:
  - connectomes-docs:media/scripts/connectivity_matrix.py
  - connectomes-docs:media/scripts/partner_classes.py
  - connectomes-docs:media/scripts/compare_cell_class.py
  - connectomes-docs:media/scripts/label_evidence.py
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureLink.sql"
  - "Viking:Servers/ConnectomeODataV4/Controllers/StructureLinksController.cs"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes; link type pairs counted 2026-12-06)"
  - "Papers:25237297 (Marc et al. 2014, AII cells: rod bipolar input, synapses onto OFF cone bipolar cells, gap junctions with ON but never OFF cone bipolar cells), 32332119 (Sigulinsky et al. 2020, CBb3 never couples with AII cells, half of CBb4 cells do not)"
  - "RC1 OData:GAC Aii row of the gap junction matrix (no CBb3, CBb4 7; 2026-12-08)"
---

# Build a class-by-class connectivity matrix for RC1

In about 30 minutes you will build RC1's connectivity matrix: for every pair of cell classes, how many
{term}`synapses <synapse>` the first makes onto the second, and how many {term}`gap junctions <gap junction>` they
share. Next to it you will put the number that decides how far to trust each row and column: what share of each
class's contacts are linked to a partner at all.

The matrix counts only **linked** contacts, those joined to a partner by a {term}`structure link`. An annotator who
marks a synapse on one cell links it to the
postsynaptic site on the partner cell only when the partner has been traced to that spot; until then the synapse has
no known partner. So an empty cell in the matrix means "no linked contacts", not "no connection".

You need Python 3.10 or later and an internet connection. No account and no Viking.

## 1. Set up

1. Make a new folder and open a terminal in it.
2. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

3. Download {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.

## 2. Build the matrices

Run:

% check: run
```console
python connectivity_matrix.py --min-cells 15 --out . --figure
```

It reads every structure and every link in RC1 (about half a minute), prints the coverage table, and writes:

| File | Holds |
|---|---|
| `rc1_chemical_matrix.csv` | Synapse links: presynaptic class by row, postsynaptic class by column. |
| `rc1_gap_junction_matrix.csv` | Gap junction links between each pair of classes; symmetric. |
| `rc1_class_coverage.csv` | Per class: contacts of each kind and the share linked. |
| `rc1_matrix_links.csv` | One row per link counted, with both structures, both cells and both classes. |
| `rc1_chemical_matrix.png` | The synapse matrix with its coverage, as below. |

`--min-cells 15` gives a {term}`label` its own row and column when at least 15 cells carry it. Rarer labels go into
`(other labels)`; cells with no label, the text `NULL`, or a doubtful label with a `?` (`GC?`) into `(no label)`
([Which labels to trust](../explanation/which-labels-to-trust.md) explains these;
[Record a cell's class](../how-to/record-a-cells-class-when-the-soma-is-outside-the-volume-or-the-class-is-uncertain.md)
explains the `?`).

## 3. Read the coverage first

The printed table has one row per class:

| Column | Means |
|---|---|
| `Cells with contacts` | Cells of the class with at least one synapse, postsynaptic site or gap junction. |
| `Outputs Contacts`, `Outputs Linked %` | Ribbon, conventional and BC conventional synapses on the class's cells, and the share linked to a postsynaptic site on another cell. |
| `Inputs Contacts`, `Inputs Linked %` | Postsynaptic sites, and the share linked to a synapse on another cell. |
| `Gap junctions Contacts`, `Gap junctions Linked %` | Gap junctions, and the share linked to one on another cell; self gap junctions left out. |
| `Self gap junctions` | Gap junctions linked to another gap junction on the same cell ({term}`self gap junction`, e.g. a {term}`keyhole`): not coupling, and not unlinked either. |

A self gap junction would make a class's gap junctions look less linked than they are, so the table counts them
apart, the same way as [Map a gap-junction coupling network](../how-to/map-a-gap-junction-coupling-network.md). In
RC1 they sit mostly on the ON cone bipolar classes (`CBb…`), where keyholes form.

Look for the classes whose outputs are mostly unlinked. Their rows in the matrix describe the partners someone chose
to trace, not all their partners. In RC1 look at the {term}`cone bipolar <cone bipolar cell>` classes (`CBa…`,
`CBb…`): they have many {term}`ribbon synapses <ribbon synapse>`, and for most of them fewer than half are linked. Compare the `Gap junctions Linked %` column with the
two synapse columns: for most classes it is higher.

## 4. Read the matrix

```{figure} ../_static/figures/connectivity/rc1_chemical_matrix.png
:alt: A heat map with one row per presynaptic RC1 cell class and one column per postsynaptic class, labels alphabetical with "(other labels)" and "(no label)" last. Each square holds the number of synapse links from the row class to the column class, shaded from light blue for one link to dark blue for over a thousand on a log scale; blank squares have none. A bar chart to the right gives, for each row, the percentage of that class's output synapses that are linked; a bar chart below gives, for each column, the percentage of its postsynaptic sites that are linked. The rod bipolar row has its darkest square in the AII amacrine column; most cone bipolar rows have their largest numbers in the amacrine, ganglion cell and unlabelled columns, and their output bars are short.
:width: 100%

RC1's synapse matrix with the linked share of each class's outputs (right) and inputs (below), from
`connectivity_matrix.py --figure` (RC1 OData, 2026-12-06).
```

Start with a pathway you know. {term}`Rod bipolar cells <rod bipolar cell>` (`RodBC`) drive
{term}`AII amacrine cells <AII amacrine cell>` (`GAC Aii`) through ribbon synapses, and AII cells in turn make
{term}`conventional synapses <conventional synapse>` onto {term}`OFF cone bipolar cells <OFF cone bipolar cell>`
(`CBa` and its subclasses) (Marc et al. 2014, [PMID 25237297](https://pubmed.ncbi.nlm.nih.gov/25237297/)).
Find the `RodBC` row and the `GAC Aii` column, then the `GAC Aii` row. Then look at the last two columns:
`(no label)` and `(other labels)` hold many links for most classes. Each of those is a traced partner whose class
nobody has decided; the narrow-class columns are a lower bound.

To check one square, open `rc1_matrix_links.csv` and filter on its two classes: `PreCell` and `PostCell` are cell
IDs you can open in Viking ([Find a cell](../how-to/find-a-cell.md)).

## 5. Normalise with care

Start `python` in the folder and paste:

% check: run
```python
import pandas as pd
from connectivity_matrix import matrix_links, matrices, coverage

links, children = matrix_links(min_cells=15)
chem, gap = matrices(links)
cover = coverage(children)
share = chem.div(chem.sum(axis=1), axis=0).round(2)
print(share.loc[["RodBC", "GAC Aii"]].T.query("RodBC > 0 or `GAC Aii` > 0"))
print(cover.loc[["RodBC", "GAC Aii"], ["Outputs Contacts", "Outputs Linked %"]])
```

`share` divides each row by its total: of a class's linked outputs, what share goes to each class. That is the
usual way to compare rows, and it is only as good as the linked share in `cover`. A row whose outputs are mostly
linked describes the class; a row with a low linked share describes the traced part of it.

Two other choices change the numbers:

- **Links or cells.** A square counts links. To count connected cell pairs instead, use
  `links.groupby(["PreClass", "PostClass"])[["PreCell", "PostCell"]].apply(lambda g: len(g.drop_duplicates()))`.
  Many links between few cells is a different circuit from one link each between many.
- **Tracing extent.** A class with a few fully traced cells and many fragments has its links on the traced cells.
  [Compare the cells of one class](compare-cells-of-one-class.md) shows how to check.

## 6. The gap junction matrix

`gap` has the same rows and columns, and is symmetric: a junction between two classes is counted in both squares,
and a junction within a class twice on the diagonal. Print the AII row:

% check: run
```python
print(gap.loc["GAC Aii"][gap.loc["GAC Aii"] > 0])
```

AII cells are coupled to each other and to most {term}`ON cone bipolar <ON cone bipolar cell>` classes (`CBb…`),
never to the OFF classes (`CBa`) (Marc et al. 2014, [PMID 25237297](https://pubmed.ncbi.nlm.nih.gov/25237297/)), so
`CBa` should not appear in this row. Not every ON class couples with AII cells: `CBb3` cells never do, and only some
`CBb4` cells do (Sigulinsky et al. 2020, [PMID 32332119](https://pubmed.ncbi.nlm.nih.gov/32332119/)), so expect
`CBb3` to be missing from the row and `CBb4` to be small.

## What the script does

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/connectivity_matrix.py
:language: python
:start-after: "# [links]"
:end-before: "# [/links]"
```

- A **synapse** is a link between a ribbon, conventional or BC conventional synapse and a postsynaptic site. The
  script orients it by the structure types, not by the link's source and target, so the few links drawn the wrong
  way round count on the right side.
- A **gap junction** is a link between two gap junctions.
- Links to glia (`Glial Adjacency`), adherens junctions, touches and `Unknown` structures are left out, and so are
  links whose two ends are on the same cell.
- To list one class's partners in more detail, by contact type and direction, use
  [Find the partner classes of a cell class](../how-to/find-the-partner-classes-of-a-cell-class.md).

## What you learned

- The matrix counts linked contacts only; the linked share of each class says how far to trust its row and column.
- `(no label)` and broad-label columns hold traced partners with no class yet.
- Normalise by row only after reading the coverage, and decide whether you count links or cell pairs.

Report the date you queried and the `--min-cells` you used, so the numbers can be reproduced
([Cite the data and tools](../reference/cite-the-data-and-tools.md)).

## Next

- Put an uncertainty on one square:
  [Put a confidence interval on one connectivity-matrix square](../how-to/put-a-confidence-interval-on-one-connectivity-matrix-square.md).
- Look inside one class before you trust its row: [Compare the cells of one class](compare-cells-of-one-class.md).
