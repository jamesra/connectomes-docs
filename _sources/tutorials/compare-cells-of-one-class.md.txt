---
page-kind: tutorial
sources:
  - connectomes-docs:media/scripts/compare_cell_class.py
  - "Viking:Servers/ConnectomeODataV4/Controllers/StructuresController.cs"
  - "Viking:Servers/ConnectomeODataV4/Controllers/NetworkHops.cs (NetworkLinks)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureSpatialCache.sql"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Terminal, OffEdge)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures Label eq 'CBb6' and 'GAC Aii', StructureTypes, StructureSpatialCaches, Locations $apply, NetworkLinks; 2026-12-06)"
---

# Compare the cells of one class

In about 20 minutes you will put every CBb6 {term}`ON cone bipolar cell` in RC1 side by side: how far each was traced, and
how many {term}`ribbon synapses <ribbon synapse>`, {term}`conventional synapses <conventional synapse>`, postsynaptic
sites and {term}`gap junctions <gap junction>` each has. Then you will see
which differences the tracing can support and which it can't.

The queries are the ones in [Query annotations with OData](../how-to/query-annotations-with-odata.md), run for a whole
class at once. Every number comes from RC1 when you run the code, so yours may differ from a colleague's a month
later: annotators keep tracing.

You need Python 3.10 or later and an internet connection. No account and no Viking.

## 1. Set up

1. Make a new folder and open a terminal in it.
2. Install the two packages the script uses:

   % check: run
   ```console
   python -m pip install requests pandas
   ```

3. Download {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
4. Start Python in the folder:

   % check: run
   ```console
   python
   ```

5. Paste these lines at the `>>>` prompt:

   % check: run
   ```python
   import pandas as pd
   from compare_cell_class import class_cells, tracing_extent, contact_counts, get_all
   pd.set_option("display.width", 200)
   pd.set_option("display.max_columns", 20)
   label = "CBb6"
   ```

## 2. Find the cells of the class

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/compare_cell_class.py
:language: python
:start-after: "# [cells]"
:end-before: "# [/cells]"
```

% check: run
```python
cells = class_cells(label)
ids = cells.index.tolist()
print(len(ids), "cells labelled", label)
print(cells)
```

Each row is one cell. `Done` lists the {term}`tags <tag>` an annotator set to `DONE` on the cell, such as a reviewer's initials; these are lab
notes on who reviewed the cell, not a check the database makes. An empty `Done` means nobody marked the cell.

The {term}`label` is the class an annotator assigned. It can change: the notes of many CBb6 cells start with an older
label, for example cell 180's
[`Structures(180)?$select=ID,Label,Notes`](https://websvc.codepharm.net/RC1/OData/Structures(180)?$select=ID,Label,Notes). Open a cell in Viking before you build an argument on its class.

## 3. See how far each cell was traced

% check: run
```python
extent = tracing_extent(ids)
print(extent)
```

| Column | Means |
|---|---|
| `MinZ`, `MaxZ` | First and last section with an annotation of the cell. |
| `Locations` | How many shapes the annotators drew for the cell: a rough measure of tracing effort. |
| `Terminal` | Locations marked as the true end of a process ({term}`terminal`). |
| `OffEdge` | Locations marked where the process leaves the imaged volume ({term}`Off Edge`). |

Now compare the section range with the volume's:

% check: run
```python
volume_z = get_all("Locations", {"$apply": "aggregate(Z with min as MinZ, Z with max as MaxZ)"})[0]
print("annotated sections in RC1:", volume_z["MinZ"], "to", volume_z["MaxZ"])
print(extent["MaxZ"].value_counts().head())
```

When many cells stop at the same section and it is not the volume's last, something other than the cells ended
there: a damaged or missing section, or the end of a tracing campaign. Check that section in Viking (see
[Handle damaged and missing sections](../how-to/handle-damaged-and-missing-sections.md)). A process that stops there
was cut, not finished, and so were the synapses beyond it.

## 4. Count each cell's contacts

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/compare_cell_class.py
:language: python
:start-after: "# [contacts]"
:end-before: "# [/contacts]"
```

% check: run
```python
contacts = contact_counts(ids)
print(contacts)
```

Each count is the number of {term}`child structures <child structure>` of that type on the cell. For a bipolar cell:

| Column | What it is on this cell |
|---|---|
| `Ribbon Synapse` | Its output synapses (the ribbon is on its side). |
| `Conventional`, `BC Conventional Synapse` | Conventional (non-ribbon) output synapses. RC1 has a separate type for those made by bipolar cells; a `Conventional` on a bipolar cell is worth checking in Viking. |
| `Postsynapse` | Its input sites: the postsynaptic side of another cell's synapse. |
| `Gap Junction` | Electrical contacts, no direction. |
| `Linked %` | The share of those contacts that a {term}`structure link` ties to a partner cell. |

`Linked %` matters more than it looks. A contact without a link has a known position but an unknown partner: someone
marked the synapse but never traced or linked the cell on the other side. Partner analysis (which cell classes a CBb6
talks to) rests only on the linked part. The types and their link directions are in
[Structure types and links](../reference/structure-types-and-links.md).

## 5. Put them side by side

% check: run
```python
table = cells.join(extent).join(contacts)
table["Inputs per output"] = (table["Postsynapse"] / table["Ribbon Synapse"]).round(2)
print(table.sort_values("Locations", ascending=False))
```

Sorting by `Locations` puts the most fully traced cells first. Look down the `Ribbon Synapse` column, then measure
how closely the counts follow tracing effort:

% check: run
```python
print(table[["Locations", "Ribbon Synapse", "Postsynapse", "Gap Junction"]].corr(method="spearman")["Locations"])
```

A correlation near 1 means the counts mostly measure how much of each cell was traced, not a difference between
cells.

Compare the cells someone marked done with the others:

% check: run
```python
table["Marked done"] = table["Done"] != ""
columns = ["Locations", "Ribbon Synapse", "Postsynapse", "Gap Junction", "Linked %", "Inputs per output"]
print(table.groupby("Marked done")[columns].median())
```

A ratio such as `Inputs per output` cancels out how much of a cell was traced only if inputs and outputs were
annotated with the same care everywhere. Compare its medians in the two groups: if they differ, one kind of contact
was annotated more thoroughly on the reviewed cells, and the ratio measures the review as much as the cell.

Save the table for R, Excel or a figure:

% check: run
```python
table.to_csv(f"rc1_{label}_compare.csv")
```

## What these numbers can and can't support

- **Can:** which contact types a class makes, where they sit (each child has locations; see
  [Query annotations with OData](../how-to/query-annotations-with-odata.md)), and comparisons among cells traced to a
  similar extent.
- **Can, with care:** ratios between contact types on a cell, and partner analysis restricted to linked contacts.
- **Can't, without more checks:** total synapse numbers per cell, differences between cells that were traced to
  different extents, or a claim that a cell has *no* contacts of a type. An absent annotation is not an absent
  synapse. A cell that leaves the volume (`OffEdge`, or a range ending at the volume's edge) is a partial cell.
- **Labels and types are annotator judgements.** Check surprising rows in Viking; ask the lab before you publish a
  count, and cite the data as in [Cite the data and tools](../reference/cite-the-data-and-tools.md).

## Try another class

Run the whole comparison for any label from a terminal; it writes `rc1_<label>_compare.csv`, with spaces in the label
written as `_` (here `rc1_GAC_Aii_compare.csv`):

% check: run
```console
python compare_cell_class.py --label "GAC Aii" --out .
```

{term}`AII amacrine cells <AII amacrine cell>` (`GAC Aii` in RC1) show the problem plainly: many are
{term}`fragments <fragment>` spanning a few sections, with a
handful of contacts. Filter on `Locations` or on the section range before you compare them. The list of labels and
how many cells carry each is under "Find cells" in
[Query annotations with OData](../how-to/query-annotations-with-odata.md).

## Next

- Follow one cell's partners: [Analyse cell 180's connections in Python](analyze-a-cell-network.md).
- Measure a cell's shape: [Get a cell's skeleton in Python](../how-to/get-a-cell-skeleton.md).
