---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/gap_junction_network.py
  - connectomes-docs:media/scripts/connectivity_matrix.py
  - connectomes-docs:media/scripts/partner_classes.py
  - connectomes-docs:media/scripts/compare_cell_class.py
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureLink.sql"
  - "Viking:Servers/ConnectomeODataV4/Controllers/StructureLinksController.cs"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes, StructureSpatialCaches and Locations of the GAC Aii cells; 172 Gap Junction links with both halves on one cell, 10 of them on GAC Aii cells; 2026-12-07)"
  - "Papers:24016532.pdf (Marc et al. 2013, Prog Retin Eye Res 37:141-162, section 3.11.4: keyholes are bipolar cell self gap junctions; AII amacrine cells never form them)"
---

# Map a gap-junction coupling network

Map which cells one RC1 class is electrically coupled to through {term}`gap junction`s, cell by cell, and how much
of that coupling is linked: the AII amacrine cells (`GAC Aii`) with each other and with ON cone bipolar cells
(`CBb…`) as the example. The script reads the public OData service; no account and no Viking. It takes about
20 minutes to work through.

AII cells carry rod signals into the cone pathway: they are coupled by gap junctions to each other and to ON cone
bipolar cells ([Webvision](https://www.webvision.pitt.edu/)). In Viking each side of a gap junction is its own
structure on its own cell, and a {term}`structure link` joins the two. Only a linked gap junction has a known
partner cell, so every number below rests on the links, and the first thing to read is how many there are.

A link between two gap junctions on the **same** cell is a self link, not coupling. On a cone bipolar cell it is
usually a {term}`keyhole` ([Recognise a keyhole](recognise-a-keyhole-and-trace-the-process-through-it.md)). The
script leaves self links out of the network, and counts their halves apart as self gap junctions, not as gap
junctions or unlinked ones.

## 1. Set up

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests pandas matplotlib networkx
   ```

2. Download {download}`gap_junction_network.py <../../media/scripts/gap_junction_network.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.

## 2. Build the network

% check: run
```console
python gap_junction_network.py --label "GAC Aii" --partner-prefix CBb --out . --figure
```

It reads every structure and link in RC1 (about half a minute) and writes:

| File | Holds |
|---|---|
| `rc1_GAC_Aii_gj_cells.csv` | One row per AII cell: how far it was traced, its gap junctions, the share linked, its self gap junctions (`SelfGJ`), and its partners. |
| `rc1_GAC_Aii_gj_edges.csv` | One row per coupled cell pair: `CellA` (the AII cell), `CellB`, their classes, and `Links`, the linked gap junctions between them. |
| `rc1_GAC_Aii_gj_partner_classes.csv` | One row per partner class. |
| `rc1_GAC_Aii_gj_cells.png` | The per-cell figure below. |

`--partner-prefix CBb` groups every label starting with `CBb` (the ON cone bipolar classes) in the per-cell table;
`--label` takes any class. The labels are free text ([Which labels to trust](../explanation/which-labels-to-trust.md)),
so `CBb` also catches the broad label `CBb` with no subtype.

## 3. Read the coverage first

The first printed line gives the class's gap junctions and the share linked, then the self gap junctions left out.
For AII cells most are linked, far more than for most synapse types
([Build a connectivity matrix](../tutorials/build-a-connectivity-matrix.md), step 3).

A self gap junction on an AII cell is not a keyhole: AII cells don't form them (Marc et al. 2013). It can join
sister branches of one cell (Sigulinsky et al. 2020 report some on RC1 AII cells), or be a tracing error; open it in
Viking ([Audit a cell's self gap junctions](audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md)) before
you trust that cell's tracing. Counted as unlinked, they
would lower a class's linked share, most for the classes with keyholes (`CBb4w`, `CBb4`, `CBb5`); the partner
class table below leaves them out. Then read the partner class table:

| Column | Means |
|---|---|
| `Links` | Linked gap junctions between the class and this partner class. A pair of AII cells counts once. |
| `Cells` | Partner cells of this class coupled to at least one AII cell. |
| `Class GJ`, `Class GJ linked %` | All gap junctions on cells of the partner class, to anyone, and the share linked; self gap junctions left out. |
| `Class cells with GJ` | Cells of the partner class with at least one gap junction. |
| `Cells coupled %` | Of those, the share coupled to an AII cell. |

`Class GJ linked %` is the partner side's coverage. When it is high and `Cells coupled %` is too, as for the
`CBb3n` and `CBb6` rows, the coupling of that class to AII cells is well sampled in RC1. When `Cells coupled %` is
low, as for the broad `CB`, `AC` and `(no label)` rows, most of those cells have gap junctions with someone else, and
the few AII partners among them are cells nobody has classified further.

## 4. Look at each cell

```{figure} ../_static/figures/gap-junction-network/rc1_GAC_Aii_gj_cells.png
:alt: A horizontal bar chart with one bar per RC1 AII amacrine cell, the most traced cell at the top and the least traced at the bottom. Each bar is the cell's gap junctions, split into links to other AII cells (solid blue), links to ON cone bipolar cells labelled CBb (orange, hatched), links to cells with other labels (green, dotted) and unlinked gap junctions (white); self gap junctions are left out. The top twenty or so cells have about 20 to 175 gap junctions each, with blue and orange segments of similar size and short white ends. Further down the bars get shorter; the bottom twenty cells have one to five gap junctions each, many all blue or all orange.
:width: 90%

Gap junctions per RC1 AII amacrine cell by partner, most traced cell at the top, from
`gap_junction_network.py --label "GAC Aii" --figure` (RC1 OData, 2026-12-07).
```

The cells at the bottom are fragments: a few sections of dendrite with one or two gap junctions. They are part of
some AII cell in the tissue that has not been traced as one. Leave them out of statistics per cell, and keep them in
the network if you count connections between classes. Start `python` in the folder and paste:

% check: run
```python
import pandas as pd
cells = pd.read_csv("rc1_GAC_Aii_gj_cells.csv", index_col="ID")
traced = cells[cells["Locations"] >= 1000]
print(len(traced), "of", len(cells), "AII cells have 1000 or more locations")
print(traced[["GapJunctions", "Linked %", "Links to CBb*", "Cells, CBb*", "Cells, same class"]].describe().round(1))
```

The 1000-location cut is a choice about tracing extent, made without looking at the gap junctions; change it and
see whether your conclusion changes. On the well-traced cells, each AII cell is coupled to about ten ON cone bipolar
cells and a handful of other AII cells. Why one value per cell, and why the cut is made on extent rather than on
the coupling itself, is in
[Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md).

Look also for well-traced cells with few links of one kind. A cell in the upper half with almost no blue segment
has AII neighbours whose gap junctions with it were not marked or not linked, or neighbours outside the traced
part of the volume. Open it in Viking ([Find a cell](find-a-cell.md)) before you read biology into it.

## 5. Analyse the network

`rc1_GAC_Aii_gj_edges.csv` is a weighted edge list. Load it into NetworkX:

% check: run
```python
import networkx as nx
edges = pd.read_csv("rc1_GAC_Aii_gj_edges.csv")
graph = nx.from_pandas_edgelist(edges, "CellA", "CellB", edge_attr="Links")
nx.set_node_attributes(graph, dict(zip(edges["CellB"], edges["ClassB"])), "Class")
nx.set_node_attributes(graph, {cell: "GAC Aii" for cell in edges["CellA"]}, "Class")
print(graph.number_of_nodes(), "cells,", graph.number_of_edges(), "coupled pairs,",
      nx.number_connected_components(graph), "connected group(s)")
on = edges[edges["ClassB"].str.startswith("CBb")]
print(on.groupby("ClassB")["Links"].agg(["sum", "count", "median"])
        .rename(columns={"sum": "Links", "count": "Pairs", "median": "Links per pair"}))
```

The second table gives, for each ON cone bipolar class, its linked gap junctions with AII cells, the number of
AII–bipolar cell pairs, and the median gap junctions per pair. To save the graph for Cytoscape or Gephi, add
`nx.write_graphml(graph, "rc1_GAC_Aii_gj.graphml")`. For R, `igraph::graph_from_data_frame(read.csv(...))`
reads the same CSV.

The script also prints how the AII cells group among themselves: AII cells joined to each other by linked gap
junctions form groups, and cells with no linked AII partner stand alone. In the tissue the AII cells form one
coupled network; a separate group or a lone cell is a place where the AII–AII links have not been traced yet.

## What these numbers can and can't support

- **Can:** which classes a class is coupled to, and how many partner cells a well-traced cell has, as long as the
  partner class's own coverage is high.
- **Can, with care:** gap junctions per pair. A gap junction in Viking is one annotated contact, not a size or a
  conductance; for size use [Measure synapse size and position](measure-synapse-size-and-position.md).
- **Can't:** that two cells are not coupled. An absent link is a pair nobody traced to the contact, and one plaque
  can be missed.
- **Labels can change.** Several ON cone bipolar classes in RC1 were revised as a group; the notes hold the earlier
  labels ([Which labels to trust](../explanation/which-labels-to-trust.md)).

Record the date and the options you ran with
([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `error: no cell labelled '<label>' has contacts; labels must match exactly, including case and spaces` | No cell carries that label exactly, or none has a contact | Copy the label from the list under "Find cells" in [Query annotations with OData](query-annotations-with-odata.md); quote labels with spaces |
| `ModuleNotFoundError: No module named 'connectivity_matrix'` (or `partner_classes`, `compare_cell_class`) | A shared script is not in the folder | Download all four scripts into one folder (step 1) |
| `ModuleNotFoundError: No module named 'networkx'` | Step 5 needs it | `python -m pip install networkx` |
| A cell's `Links to …` columns add up to more than `Linked` | A gap junction linked to two partners counts once per link | Expected; it is rare |
