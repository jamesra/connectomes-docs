---
page-kind: reference
sources:
  - "Viking:Servers/DataExport/Controllers/NetworkController.cs (routes dot/tlp/gml/json, GET and POST; GetGraphWithSpatialDataAsync for TLP, GraphML and JSON, not DOT; file name nw-<ids>_hops_<n> <date>)"
  - "Viking:Servers/DataExport/Utils/RequestVariables.cs (GetNumHops: default 1)"
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (Network, NetworkChildStructures, NetworkLinks; one edge per source cell, target cell and source child type)"
  - "Viking:AnnotationVizLibODataClient/ODataSpatialDataFactory.cs (Area, Volume, MaxDimension, MinZ, MaxZ; TotalSourceArea, TotalTargetArea per cell side)"
  - "Viking:AnnotationVizLib/Graph/Neurons/NeuronGraph.cs (NeuronEdge, Weight = number of links)"
  - "Viking:AnnotationVizLib/Graph/Neurons/NeuronJSONView.cs (nodes and edges fields; null spatial fields)"
  - "Viking:AnnotationVizLib/Graph/Neurons/NeuronGMLView.cs (Label, StructureURL, edgeType, Directional; reverse edge for non-directional edges)"
  - "Viking:AnnotationVizLib/Graph/Neurons/NeuronTLPView.cs (ID, Tags, StructureURL, Source, Target, LinkedStructures, IsLoop, Directional; reverse edge)"
  - "Viking:AnnotationVizLib/Graph/Neurons/NeuronDOTView.cs (label, tooltip, w, invisible reverse edge)"
  - "Viking:AnnotationVizLib/AttributeMapping/TLPAttributes.cs and GMLAttributes.cs (property types)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (UpdateStructureSpatialCache: MaxDimension = largest STDimension)"
  - "RC1 Export:https://websvc.codepharm.net/RC1/Export/Network/json?ids=180&hops=1 and the gml, tlp, dot formats (2026-12-06: fields as listed; spatial fields absent or placeholders)"
---

# Network export fields

Every field of the Network export (cells and the connections between them, as JSON, GraphML, TLP or DOT), its
units, and how to read it with Python's standard library.

The Network export turns each cell into a node and groups the {term}`structure link`s between two cells into edges.
It has no positions: for a cell's shape use the [Morphology export](morphology-export-fields.md). How to download it,
and other ways to get a cell's synapses, is in [Export annotations](../how-to/export-annotations.md).

## Request

| Part | Value |
|---|---|
| URL | `https://websvc.codepharm.net/RC1/Export/Network/<format>?ids=180&hops=1`, format `json`, `gml`, `tlp` or `dot` |
| `ids` | Structure IDs of cells, separated by semicolons: `ids=180;476`. For long lists, POST them ([Long lists](viking/server/export/files.rst)). No `ids` means the whole volume: don't do that on RC1 |
| `hops` | `0`: only the listed cells. `1` (the default): also every cell linked to them. Each hop adds the cells linked to the last ones |
| File name | `nw-<ids>_hops_<hops> <date>.json`, `.graphml`, `.tlp` or `.dot` |

## What is in the graph

- **Nodes are cells**: the listed cells and every cell within `hops` links of them. Every link between any two of
  those cells is included, not only links to the listed cells. RC1 cell 180 at `hops=1`: 333 cells and 551 edges, of
  which 128 join two of its partners (2026-12-06).
- **An edge is a cell pair and a link type.** All structure links from cell A's children to cell B's children whose
  source child has the same {term}`structure type` make one edge. The edge's type is that source child's type name, for
  example `Ribbon Synapse` on an edge from a bipolar cell to an amacrine cell, or `Conventional` on the edge back.
  Two cells joined by ribbon synapses and by gap junctions have two edges.
- **Direction.** For a directional edge (a synapse), the source cell is presynaptic. A non-directional edge (gap
  junction, adherens junction, touch) has no direction; its source is the cell whose child was drawn as the link's
  source.
- **Loops.** An edge whose two ends are the same cell (`IsLoop` true) is a link between two parts of one cell.
- **Child structures are not nodes.** Their IDs appear only in each edge's list of links.

### How the formats differ

| | JSON | GraphML | TLP | DOT |
|---|---|---|---|---|
| Node ID in the file | `StructureID` | `0`, `1`, `2`, ... | `0`, `1`, `2`, ... | Structure ID |
| Structure ID of a node | `StructureID` | Last line of `Label`; end of `StructureURL` | `ID` | Node name |
| A non-directional edge | Once | Twice, once each way, same fields | Twice, `Source` and `Target` swapped | Once, plus an invisible reverse edge for layout |
| Links of an edge | `Links` (IDs and direction) | Not written | `LinkedStructures` (text) | In `tooltip`, cut at 250 characters |
| Cell tags | Raw XML | Not written | `name=value;name=value` | Not written |
| Areas and section ranges | Yes (below) | Yes | Yes | No |

To count connections, read JSON, or count each non-directional edge once in GraphML and TLP.

## Units

| Field | Unit | Holds |
|---|---|---|
| `Area` (node) | nm² | The cell's summed outline lengths × section thickness. For a cell drawn with circles it is the summed circumferences, not the membrane area ([Structure sizes](annotation-records.md#structure-cache)) |
| `Volume` (node) | see note | Summed shape areas × section thickness. Not nm³ until the volume's database has DBVersion 105; see [Structure sizes](annotation-records.md#structure-cache) |
| `MaxDimension` (node) | none | The largest shape dimension among the cell's locations: 0 point, 1 line, 2 circle or polygon |
| `MinZ`, `MaxZ` (node) | section number | First and last section the cell has a location on |
| `TotalSourceArea`, `TotalTargetArea` (edge) | nm² | Summed `Area` of the edge's linked children on the source cell and on the target cell. Each child counts once. For a synapse drawn as a line on each section this is the contact's area |
| `MinZ`, `MaxZ` (edge) | section number | First and last section of the edge's children on the source cell |

Sections are 70 nm thick on RC1 (`https://websvc.codepharm.net/RC1/OData/Scale()`).

**On RC1 today** (checked 2026-12-06) these spatial fields are not filled: JSON prints `0.0` areas and
`±1.7976931348623157E+308` section ranges on edges and no spatial fields on nodes, and GraphML and TLP leave them out.
Take areas and section ranges from OData `StructureSpatialCaches` until the fixed server is deployed. What changes
then is in "Areas, volumes and section ranges in Network exports" in [Export annotations](../how-to/export-annotations.md).
When filled, a value the cache doesn't have is `null` in JSON, absent in GraphML, and 0 in TLP.

## JSON

`{"nodes": [...], "edges": [...]}`.

### Nodes

| Field | Holds |
|---|---|
| `StructureID` | The cell's structure ID |
| `TypeID` | Its structure type ID (`1` is Cell on RC1; names from OData `StructureTypes`) |
| `Label` | The cell's label, for example `CBb6`; `null` when unlabelled |
| `Tags` | The cell's tags as XML: `<Structure><Attrib Name="Soma" Value="1.0" />...</Structure>`; empty when none |
| `Area`, `Volume`, `MaxDimension`, `MinZ`, `MaxZ` | See [Units](#units) |

### Edges

| Field | Holds |
|---|---|
| `ID` | A number inside the file only |
| `SourceStructureID`, `TargetStructureID` | The two cells |
| `Type` | The link type: the source child's structure type name, padded with spaces (strip it) |
| `Directional` | `true` for a synapse, `false` for a gap junction or other contact without direction |
| `IsLoop` | `true` when both ends are the same cell |
| `Links` | One entry per structure link: `SourceID` and `TargetID` (child structure IDs) and `Directional`. Its length is the number of links |
| `Label` | `<source>-<target> via <type> from <links>`, a readable summary |
| `TotalSourceArea`, `TotalTargetArea`, `MinZ`, `MaxZ` | See [Units](#units) |

## GraphML

XML in the [GraphML](http://graphml.graphdrawing.org/) format, `edgedefault="directed"`. Reads in NetworkX
(`networkx.read_graphml`), Gephi and Cytoscape.

| Key | For | Type | Holds |
|---|---|---|---|
| `Label` | node | string | `<label>` and `<structure ID>` on two lines, or the structure ID alone when unlabelled |
| `StructureURL` | node | string | The cell's OData address, for example `https://websvc.codepharm.net/RC1/OData/Structures(180)` |
| `Area`, `Volume`, `MinZ`, `MaxZ` | node | double | See [Units](#units). `MinZ` and `MaxZ` are also edge keys |
| `MaxDimension` | node | int | See [Units](#units) |
| `edgeType` | edge | string | The link type, padded with spaces (strip it) |
| `Directional` | edge | string | `True` or `False` |
| `TotalSourceArea`, `TotalTargetArea` | edge | double | See [Units](#units) |

A key is declared only when some node or edge in the file has it.

## TLP

A [Tulip](https://tulip.labri.fr/) graph file. Open it in Tulip; nodes have no position, so apply a layout
(**Algorithm → Layout**).

### Node properties

| Property | Tulip type | Holds |
|---|---|---|
| `ID` | string | The cell's structure ID |
| `Tags` | string | The cell's tags as `name=value;name=value`, for example `<initials>=DONE;Soma=1.0` |
| `StructureURL` | string | The cell's OData address |
| `viewLabel` | string | `<label>` and `<ID>` on two lines |
| `viewColor` | color | A colour per cell label from the export's colour map; grey for other labels |
| `Area`, `Volume`, `MaxDimension`, `MinZ`, `MaxZ` | double | See [Units](#units) |

### Edge properties

| Property | Tulip type | Holds |
|---|---|---|
| `Source`, `Target` | int | Structure IDs of the two cells, as drawn on this copy of the edge |
| `edgeType`, `viewLabel` | string | The link type, padded with spaces |
| `Directional` | string | `True` or `False` |
| `IsLoop` | bool | Both ends are the same cell |
| `LinkedStructures` | string | One line per link, `<source child ID> -> <target child ID>`, each starting with a tab |
| `viewColor` | color | A colour per link type |
| `viewSrcAnchorShape`, `viewTgtAnchorShape` | int | Arrow heads: synapses have one, gap junctions both |
| `TotalSourceArea`, `TotalTargetArea`, `MinZ`, `MaxZ` | double | See [Units](#units) |

`viewBorderColor`, `viewSelection`, `viewShape` and `viewSize` hold Tulip's display defaults.

## DOT

A [Graphviz](https://graphviz.org/) file for drawing, not analysis: nodes are named by structure ID with the label
`<ID> <label>`; edges carry colour, arrows, `w` (number of links), a `penwidth` that grows with it and a `tooltip`
naming the links. It has no areas or section ranges.

## Read it with Python's standard library

Download cell 180's network from RC1 and count the links to each partner by type and direction:

% check: run
```python
import json
import urllib.request
from collections import Counter

url = "https://websvc.codepharm.net/RC1/Export/Network/json?ids=180&hops=1"
network = json.load(urllib.request.urlopen(url, timeout=300))

labels = {node["StructureID"]: (node["Label"] or "") for node in network["nodes"]}
print(len(network["nodes"]), "cells,", len(network["edges"]), "edges")

links_per_partner = Counter()
for edge in network["edges"]:
    ends = (edge["SourceStructureID"], edge["TargetStructureID"])
    if 180 not in ends or edge["IsLoop"]:
        continue
    partner = ends[1] if ends[0] == 180 else ends[0]
    direction = "bidirectional" if not edge["Directional"] else ("out" if ends[0] == 180 else "in")
    links_per_partner[(partner, labels[partner], edge["Type"].strip(), direction)] += len(edge["Links"])

for (partner, label, kind, direction), n in links_per_partner.most_common(5):
    print(f"{partner:>6} {label:<10} {kind:<16} {direction:<13} {n} links")
```

On 2026-12-06 the first line was `6169 GAC Aii Gap Junction bidirectional 13 links`: cell 180 and the AII amacrine
cell 6169 share 13 gap-junction links. `out` means cell 180 is presynaptic.

The same from GraphML, where node IDs are file numbers and the structure ID is the last line of `Label`:

% check: run
```python
import xml.etree.ElementTree as ET

url = "https://websvc.codepharm.net/RC1/Export/Network/gml?ids=180&hops=1"
root = ET.fromstring(urllib.request.urlopen(url, timeout=300).read())
ns = {"g": "http://graphml.graphdrawing.org/xmlns"}

def data(element):
    """Return {key: text} for the <data> children of a GraphML node or edge."""
    return {d.get("key"): d.text for d in element.findall("g:data", ns)}

cells = {}
for node in root.iterfind(".//g:node", ns):
    *label, structure_id = data(node)["Label"].split("\n")
    cells[node.get("id")] = (int(structure_id), label[0] if label else "")

edges = [(cells[e.get("source")], cells[e.get("target")], data(e)) for e in root.iterfind(".//g:edge", ns)]
print(len(cells), "cells,", len(edges), "GraphML edges (non-directional ones twice)")
```

For NetworkX and pandas, follow [Analyse a cell's network](../tutorials/analyze-a-cell-network.md).

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| More GraphML or TLP edges than JSON edges | Non-directional edges are written once each way | Count them once, or use JSON |
| One edge for many synapses | An edge groups every link of one type between two cells | Count `Links` (JSON) or the lines of `LinkedStructures` (TLP) |
| `Type` or `edgeType` compares unequal to `"Gap Junction"` | The name is padded with spaces | `.strip()` it |
| Edge areas `0.0` and `MinZ` `1.7976931348623157E+308` in JSON | Placeholders on RC1 today, not data | Use OData `StructureSpatialCaches` ([Units](#units)) |
| `Label` is `null` | The cell has no label | Use `StructureID` |
| A web page titled "Instructions for file export" | The report or format in the URL is misspelled | Use `Network/json`, `gml`, `tlp` or `dot` |
| The file is huge or the request runs for minutes | `hops` too large, or no `ids` | Use `hops=0` or `1`; always give `ids` |
