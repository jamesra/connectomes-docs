---
page-kind: tutorial
sources:
  - connectomes-docs:media/scripts/analyze_cell_network.py
  - connectomes-docs:media/scripts/export_rc1_example.py
  - "RC1 Export:https://websvc.codepharm.net/RC1/Export/Network/gml?ids=180&hops=1"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ Structures(180)/Children, StructureSpatialCaches, StructureTypes"
  - connectomes-docs:media/scripts/cell_network_json.py
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ Structures(180)/Children with links (Gap Junction and Ribbon cluster children; 2026-12-08)"
  - "Papers:32332119 (Sigulinsky et al. 2020, CBb6 couples with AII cells, rejects in-class coupling, rarely couples with CBb5 or CBb3n)"
  - "Papers:27447117 (Lauritzen et al. 2019, AI γACs; CBb6 drives AI and AII cells), 30487737 (Marc et al. 2018, ON GCs and ON γ+ ACs)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ Structures(410)/Children, Structures, Locations"
---

# Analyse cell 180's connections in Python

In about 20 minutes you will download cell 180's network from RC1's public export, load it with {term}`NetworkX` and pandas,
list the cells it connects to by cell class and by link type, count its synapses per partner, and draw its strongest
partners as a small graph.

This continues [Your first Viking session](first-viking-session.md), where you found cell 180, a {term}`CBb6` ON cone bipolar
cell, and followed it to one {term}`ribbon synapse` and one {term}`gap junction`. Here you look at all of them at once.

You need Python 3.10 or later and an internet connection. You don't need Viking or an account: RC1's export and
{term}`OData` services (web addresses that return annotation tables) are public and read-only.

## 1. Set up

1. Make a new folder and open a terminal in it.
2. Make a [virtual environment](https://docs.python.org/3/library/venv.html) (a private copy of Python that keeps
   these packages apart from your other Python work) and switch it on. In Windows PowerShell:

   % check: skip the checker already runs this page in a fresh virtual environment
   ```powershell
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```

   On Linux or macOS use `python3 -m venv venv` and `source venv/bin/activate`. The prompt now starts with `(venv)`.

3. Install the four packages the scripts use: requests (web downloads), pandas (tables), NetworkX (graphs) and
   Matplotlib (the picture):

   % check: run
   ```console
   python -m pip install requests pandas networkx matplotlib
   ```

4. Download both scripts into the folder:
   {download}`analyze_cell_network.py <../../media/scripts/analyze_cell_network.py>` (this tutorial) and
   {download}`export_rc1_example.py <../../media/scripts/export_rc1_example.py>` (from
   [Export annotations](../how-to/export-annotations.md); step 5 uses it).
5. Start Python in the folder:

   % check: run
   ```console
   python
   ```

6. Paste these lines at the `>>>` prompt:

   % check: run
   ```python
   from pathlib import Path
   import networkx as nx
   import pandas as pd
   from analyze_cell_network import (
       download_network, partner_links, synapse_links,
       synapses_per_partner, node_table, draw_partner_graph,
   )
   cell_id, out_dir = 180, Path(".")
   pd.set_option("display.width", 160)
   pd.set_option("display.max_columns", 10)
   ```

You should see the `>>>` prompt again with no error. Paste each block below the same way, in order; each one uses the
names the earlier ones made.

## 2. Download the network

The Network export returns a cell, every cell linked to it, and the links between them (`hops=1`), as {term}`GraphML`, a
graph format NetworkX reads.

% check: run
```{literalinclude} ../../media/scripts/analyze_cell_network.py
:language: python
:start-after: "# [download]"
:end-before: "# [/download]"
:dedent: 4
```

You should see (counts from 2026-12-05; they grow as annotators trace):

```text
333 cells, 696 edges
```

The file `rc1_cell180_network.graphml` is now in your folder. Each node is a cell; its `Label` holds the cell's
class and its structure ID. Each edge is one partner cell and one link type, not one synapse: three ribbon
synapses onto the same partner are one edge. Gap junctions and other undirected links are written once in each
direction. Some edges join two partners to each other rather than to cell 180.

`download_network` is a plain HTTP request:

```{literalinclude} ../../media/scripts/analyze_cell_network.py
:language: python
:pyobject: download_network
```

## 3. List the partners by cell class

% check: run
```{literalinclude} ../../media/scripts/analyze_cell_network.py
:language: python
:start-after: "# [partners]"
:end-before: "# [/partners]"
:dedent: 4
```

You should see:

```text
332 partner cells
PartnerClass
(no class)    230
AC             72
yAC Ai          4
GAC Aii         3
yAC SAC         3
GC?             3
GC              3
GAC             2
yAC             2
GC ON           2
Name: count, dtype: int64
```

`partner_links` keeps the edges that touch cell 180 and turns each into a row of a pandas table: the partner's ID and
class, the link type, and the direction.

```{literalinclude} ../../media/scripts/analyze_cell_network.py
:language: python
:pyobject: partner_links
```

The classes are the labels annotators gave each cell. In the lab's naming, AC is an amacrine cell, GAC a
glycine-positive amacrine cell and yAC a GABA-positive one (γAC, typed with a y)
([Lauritzen et al. 2013](https://doi.org/10.1002/cne.23244)); GC is a ganglion cell, "GAC Aii" the AII amacrine cell
and "yAC SAC" a starburst amacrine cell. "yAC Ai" is an AI amacrine cell, a GABAergic amacrine cell that receives
rod bipolar cell ribbons and synapses back onto them (the cell called A17 in cat); CBb6 cells such as cell 180 drive
AI cells too (Lauritzen et al. 2019, [PMID 27447117](https://pubmed.ncbi.nlm.nih.gov/27447117/)). ON after a class means its processes lie in the
inner, ON part of the {term}`IPL` ({term}`IPL depth`), where ON cone bipolar cells drive it: "GC ON" is an ON
ganglion cell and "yAC ON" an ON GABAergic amacrine cell (Marc et al. 2018,
[PMID 30487737](https://pubmed.ncbi.nlm.nih.gov/30487737/)). The {term}`label` entry in the glossary says how labels
are written. A trailing `?` marks a class the annotator was not sure of. Most partners have no class yet: annotators
have not classified them. So a table of partners by class describes fewer than a third of cell 180's partners, and
a class-level conclusion needs the checks in
[Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md).

## 4. List the partners by link type

% check: run
```{literalinclude} ../../media/scripts/analyze_cell_network.py
:language: python
:start-after: "# [link-types]"
:end-before: "# [/link-types]"
:dedent: 4
```

You should see the number of partner cells per link type and direction:

```text
LinkType                 Direction
BC conventional synapse  out           24
conventional synapse     both           1
                         in           143
gap junction             both           5
other contact            both          84
                         in             1
                         out            3
ribbon synapse           out          154
Name: PartnerID, dtype: int64
```

`out` means cell 180 is the presynaptic side, `in` that the partner is, `both` that the link has no direction. The
types say what cell 180 does in the circuit:

- **ribbon synapse, out:** cell 180's output. Bipolar cells release glutamate at {term}`ribbon synapse`s onto
  amacrine and ganglion cells.
- **conventional synapse, in:** input to cell 180. Amacrine cells make only conventional synapses (no ribbon)
  ([Lauritzen et al. 2013](https://doi.org/10.1002/cne.23244)); these are synapses onto cell 180.
- **BC conventional synapse, out:** a bipolar cell synapse without a ribbon, a type Lauritzen et al. (2013) describe.
- **gap junction, both:** an electrical synapse, which passes current both ways.
- **other contact:** adherens junctions, touches and links of unknown type. They are contacts, not synapses, and the
  rest of this tutorial leaves them out.

The one `conventional synapse, both` is a single link stored without a direction: an annotation detail you could
check in Viking.

## 5. Count synapses per partner

The GraphML file has one edge per partner and link type, so it can't say how many synapses each partner has. The
OData service can: `export_cell` from `export_rc1_example.py` writes one row per {term}`structure link`, and
`synapse_links` reads that file and names each link by its presynaptic half.

% check: run
```{literalinclude} ../../media/scripts/analyze_cell_network.py
:language: python
:start-after: "# [count]"
:end-before: "# [/count]"
:dedent: 4
```

It takes a few seconds. You should see the export's summary first:

```text
Cell 180 (CBb6): 586 child structures, 537 links
ChildType
Postsynapse                186
Ribbon Synapse             170
...
Gap Junction                23
...
Ribbon cluster              12
...
```

Two of these counts don't match the link table below, for annotation reasons:

- **23 Gap Junction children, 21 gap junction links.** Every gap junction has one link, but two of them (132865 and
  132866) are linked to each other: both halves are on cell 180, and links from a cell to itself are left out.
- **12 Ribbon cluster children, no links.** A ribbon cluster is ribbon material inside the terminal, away from a
  release site; it is not a synapse and is never linked
  ([Mark ribbon material that is not a synapse](../how-to/mark-ribbon-clusters-and-loops.md)).

then the number of links per type, and the ten partners with the most synapses:

```text
LinkType                 Direction
BC conventional synapse  out           26
conventional synapse     both           1
                         in           155
gap junction             both          21
other contact            both         107
                         in             1
                         out            3
ribbon synapse           out          219
dtype: int64
LinkType                        BC conventional synapse  conventional synapse  gap junction  ribbon synapse  total
PartnerCellID PartnerCellLabel
6169          GAC Aii                                 0                     0            13               1     14
8579          yAC SAC                                 0                     0             0               7      7
8577          yAC SAC                                 1                     0             0               5      6
29277         AC                                      1                     0             0               5      6
94633                                                 3                     1             0               2      6
3679          GAC Aii                                 0                     0             4               1      5
4890          yAC SAC                                 0                     0             0               5      5
5280          GAC                                     0                     4             0               1      5
8720          GC                                      0                     0             0               4      4
94664         AC                                      0                     3             0               1      4
```

There are more ribbon synapse links (219) than ribbon synapses on cell 180 (170 in the summary) because one ribbon
can feed two partners, a dyad, and then counts once for each. Links from cell 180 to itself are left out.

Cell 6169 is the AII amacrine cell you met in Viking, with 13 gap junctions to cell 180. Another AII cell, 3679,
has 4, and a third outside the top ten has 2 (step 6 adds them up).
That matches what Sigulinsky et al. found across the CBb6 class in RC1: CBb6 cells couple with AII amacrine cells
by gap junctions, never with each other, and rarely with other bipolar cells
([Sigulinsky et al. 2020](https://doi.org/10.1523/JNEUROSCI.1810-19.2020)); they also drive AII cells through ribbon
synapses (Lauritzen et al. 2019, [PMID 27447117](https://pubmed.ncbi.nlm.nih.gov/27447117/)).

`synapses_per_partner` is one pandas cross-tabulation:

```{literalinclude} ../../media/scripts/analyze_cell_network.py
:language: python
:pyobject: synapses_per_partner
```

## 6. Total the synapses by partner class

% check: run
```{literalinclude} ../../media/scripts/analyze_cell_network.py
:language: python
:start-after: "# [by-class]"
:end-before: "# [/by-class]"
:dedent: 4
```

You should see:

```text
LinkType          BC conventional synapse  conventional synapse  gap junction  ribbon synapse  total
PartnerCellLabel
(no class)                             21                    91             0             144    256
AC                                      2                    60             0              29     91
GAC Aii                                 0                     0            19               2     21
yAC SAC                                 1                     0             0              17     18
GAC                                     0                     4             0               4      8
GC                                      0                     0             0               6      6
GC?                                     2                     0             0               4      6
GC ON                                   0                     0             0               4      4
yAC ON                                  0                     0             0               3      3
yAC Ai                                  0                     1             0               2      3
```

Among the classified partners, most of cell 180's ribbon output goes to amacrine cells and less to ganglion cells,
its conventional input comes from amacrine cells, and 19 of its 21 gap junctions are with AII amacrine cells. The
`(no class)` row is the largest, so these totals describe only the classified part of the network.

## 7. Draw the strongest partners

% check: run
```{literalinclude} ../../media/scripts/analyze_cell_network.py
:language: python
:start-after: "# [draw]"
:end-before: "# [/draw]"
:dedent: 4
```

You should see `Wrote rc1_cell180_partners.png`. Open the file:

```{figure} ../_static/figures/cell-network/rc1_cell180_partners.png
:alt: Graph of cell 180 (CBb6) and its strongest partners, top to bottom. Top row, cells with conventional synapses onto it, dashed orange arrows pointing down. Middle row, cell 180 flanked by two AII amacrine cells joined by dotted teal lines without arrows (gap junctions). Bottom row, cells receiving ribbon synapses from it, solid blue arrows pointing down. Labels give cell type, ID and count. Numbers in the text version below.
:width: 100%

Cell 180's five strongest inputs (top), its two main gap junction partners (middle) and five strongest outputs
(bottom). The number on each line is the synapse count; where counts tie, the lower cell IDs are shown. Line style
and arrows, as well as colour, tell the link types apart.
```

Text version: Graph of cell 180 (CBb6) and its strongest partners, top to bottom. Top row, five cells with conventional synapses onto cell 180, drawn as dashed orange arrows pointing down to it, labelled GAC 5280 (4 synapses), AC 94664 (3), AC 34601, AC 65963 and AC 90969 (2 each). Middle row, cell 180 with two AII amacrine cells joined by dotted teal lines without arrows: GAC Aii 6169 (13 gap junctions) and GAC Aii 3679 (4). Bottom row, five cells receiving ribbon synapses from cell 180, drawn as solid blue arrows pointing down: yAC SAC 8579 (7), yAC SAC 4890 (5), yAC SAC 8577 (5), AC 29277 (5) and GC 8720 (4). A legend names the three line styles.

The picture shows the circuit role in one view: cell 180 (a bipolar cell) sends ribbon output to amacrine and
ganglion cells, receives conventional synapses from amacrine cells, and is electrically coupled to two AII cells.

`draw_partner_graph` places the partners in rows and draws them with NetworkX on a Matplotlib figure. Read it in
the script to change the layout or the number of partners per row (`per_row`).

## Explore cell 410's partners

The movie on the [home page](../index.md) ends with RC1 cell 410, an AII amacrine cell like cell 180's strongest
partner, 6169. The explorer below shows cell 410's partners grouped by class: inputs above the cell, gap junction
partners beside it, outputs and the rest below. Select a partner (click, tap, or Tab to it and press Enter or Space) to see its contacts with
cell 410 and a `viking://` link or Ctrl+G position that opens it in Viking
([Share a location](../how-to/share-a-location.md)). The check boxes show or hide each contact type.

```{raw} html
<link rel="stylesheet" href="../_static/interactive/cell-network.css">
<div class="cnx" data-src="../_static/interactive/rc1_cell410_network.json"
     data-fallback="../_static/figures/cell-network/rc1_cell410_partners.png"
     data-alt="Cell 410 (AII amacrine) in the middle, its partner cells grouped by class around it: rod bipolar and other amacrine cells above, AII amacrine and ON cone bipolar cells beside it, OFF cone bipolar cells and cells of other or no class below. Each group gives its number of cells and of each contact type, joined to cell 410 by one line per contact type: solid arrows for ribbon synapses, dashed arrows for conventional synapses, dash-dot arrows for BC conventional synapses, and dotted lines without arrows for gap junctions. A legend names each line style.">
  <noscript><img class="cnx-still" src="../_static/figures/cell-network/rc1_cell410_partners.png" alt="Cell 410 (AII amacrine) in the middle, its partner cells grouped by class around it: rod bipolar and other amacrine cells above, AII amacrine and ON cone bipolar cells beside it, OFF cone bipolar cells and cells of other or no class below. Each group gives its number of cells and of each contact type, joined to cell 410 by one line per contact type: solid arrows for ribbon synapses, dashed arrows for conventional synapses, dash-dot arrows for BC conventional synapses, and dotted lines without arrows for gap junctions. A legend names each line style."></noscript>
</div>
<script src="../_static/interactive/cell-network.js" defer></script>
```

The counts are links as in step 5, without the other contacts. The explorer's data come from
{download}`cell_network_json.py <../../media/scripts/cell_network_json.py>`, which uses `synapse_links` from this
tutorial's script and adds one annotation point per partner from the OData `Locations` table. Run
`python analyze_cell_network.py --cell 410` for the same tables in Python.

## Read the numbers with care

- The counts are what annotators have traced so far. Tracing continues, so they grow, and a partner with few
  synapses may have more that are not yet annotated.
- A count is a number of annotated links, not a measure of synapse strength. The children file
  (`rc1_cell180_children.csv`) has each synapse's area if you need size.
- Classes are annotators' labels. Check a surprising partner in Viking (F11, its ID) before you rely on it.

## What you did

You downloaded cell 180's network as GraphML, loaded it with NetworkX, tabulated its partners by class and link type
with pandas, counted its synapses per partner from the OData links, and drew its strongest partners. Run
`python analyze_cell_network.py --cell <ID>` to repeat all of it for another RC1 cell.

## Where next

- [Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md): what
  changes when you go from one cell to a whole class.
- [Export annotations](../how-to/export-annotations.md): the other export formats ({term}`TLP`, DOT) and the OData tables.
- [Structure types and links](../reference/structure-types-and-links.md): how synapses and links are stored.
- [Glossary](../reference/glossary.md): the terms used on this page.
- [Webvision](https://www.webvision.pitt.edu/): the retina's cell classes and circuits.
