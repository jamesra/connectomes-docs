---
page-kind: reference
sources:
  - "Viking:Servers/DataExport/Controllers/MorphologyController.cs (routes tlp/json, GET and POST, stick, GetGraphAsync include_children (true from 6b8a28d3), ApplyPublishedResidualFieldAsync, output file name)"
  - "Viking:AnnotationVizLib/Graph/Morphology/MorphologyTLPView.cs (CreateTLPNode: every node property; NodeLayout, NodeSize, NodeVikingLocation; subgraph label)"
  - "Viking:AnnotationVizLib/Graph/Morphology/MorphologyJSONView.cs (StructureID, Nodes ID/Shape, Edges A/B, Children)"
  - "Viking:AnnotationVizLib/AttributeMapping/TLPAttributes.cs (DefaultForMorphologyAttribute)"
  - "Viking:AnnotationVizLib/Attribute.cs (AttributesToString)"
  - "Viking:AnnotationVizLibODataClient/ODataLocationAdapter.cs (volume shape times Scale(); Z = section times Scale().Z)"
  - "Viking:AnnotationVizLibODataClient/ODataLocationExtensions.cs (Untraceable, Vericosity Cap tag names)"
  - "Viking:AnnotationVizLib/Graph/Morphology/MorphologyAlgorithms.cs (TranslateNodeAndAttachedSubgraphs)"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Objects/LocationObj.cs (Viking writes the tag Varicosity Cap)"
  - "RC1 Export:https://websvc.codepharm.net/RC1/Export/Morphology/tlp?ids=180 (2026-12-06: every property listed here; viewLayout equals OData VolumeX, VolumeY times 2.176 nm; JSON returns empty objects)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/Scale() (2.176 nm per pixel in X and Y, 70 nm per section)"
  - "tulip-python 6.1.0 on PyPI (tlp.loadGraph read the RC1 file, 2026-12-06)"
---

# Morphology export fields

Every field of the Morphology export (a cell's 3D skeleton as TLP or JSON), its units, and how to load it in Python
and Tulip.

The Morphology export turns each {term}`location` of a {term}`structure` into a node at its position in
{term}`volume space`, and each {term}`location link` into an edge. The result is the cell's skeleton in nanometres,
with the outline size and end marks of every location. To download one, see
[Export annotations](../how-to/export-annotations.md); this page says what is in the file.

## Request

| Part | Value |
|---|---|
| URL | `https://websvc.codepharm.net/RC1/Export/Morphology/tlp?ids=180` (TLP) or `.../Morphology/json?ids=180` (JSON) |
| `ids` | Structure IDs, separated by semicolons: `ids=180;476`. For long lists, POST them ([Long lists](viking/server/export/files.rst)) |
| `stick` | `stick=1` keeps only branch points and ends; the locations along unbranched stretches are dropped |
| File name | `morph-<ids> <date>.tlp` or `.json` |

What a request includes:

- Only the structures you list. The deployed export leaves child structures (synapses, gap junctions) out; Viking
  `6b8a28d3` includes them once the export service is redeployed (a request takes a little longer). Until then get a
  cell's synapses and partners from
  [Query annotations with OData](../how-to/query-annotations-with-odata.md) or the Network export.
- Every location of each listed structure, whichever section it is on.

## Units and positions

| Quantity | Unit | How it is made |
|---|---|---|
| X, Y in `viewLayout`, `viewSize` and JSON `Shape` | nm | Volume pixel coordinate × the volume's `Scale()` X and Y (RC1: 2.176 nm per pixel) |
| Z in `viewLayout` | nm | Section number × `Scale()` Z (RC1: 70 nm per section) |
| X, Y in `LocationInViking` | volume pixels | As Viking shows them; paste into **Ctrl+G** |
| Z in `LocationInViking` | section number | As Viking shows it |

Positions are **registered**, not corrected, on RC1 today: `viewLayout` equals OData `VolumeX` and `VolumeY` times
2.176 nm (checked on cell 180, 2026-12-06). A fix (Viking `bf104e6b`) makes `viewLayout` and the JSON `Shape` use corrected
positions once the export service is redeployed; `LocationInViking` stays at the stored position, where Viking shows
the annotation. Registered or corrected, and which you need for lengths and 3D
renderings, is explained in [Corrected positions in exports](../explanation/corrected-positions-in-exports.md).

## TLP file

A [Tulip](https://tulip.labri.fr/) graph file in plain text. The node number **is the location ID**, so a node can be
looked up in OData as `Locations(<node number>)`.

### Graph layout

| Item | Holds |
|---|---|
| `(nodes ...)` | Every location ID in the file |
| `(edge <n> <location ID> <location ID>)` | One per location link. `<n>` is a number inside the file only |
| `(cluster <n> "<ID> #<label>" ...)` | One subgraph per requested structure, named by its ID and label, for example `"180 #CBb6"`; without a label, `"<type ID> #<ID>"` |
| `(property ...)` | One block per property below, with a value per node |

### Node properties

| Property | Tulip type | Holds |
|---|---|---|
| `LocationID` | int | The location's ID (same as the node number) |
| `ParentID` | int | The structure the location belongs to |
| `Type` | string | The structure type's name, padded with spaces on the right (strip it) |
| `viewLayout` | layout | `(x,y,z)`: the centre of the location's outline in nm, Z = section × section thickness |
| `viewSize` | size | `(width,height,depth)`: the outline's bounding box in nm; depth is the section thickness (RC1: 70) |
| `LocationInViking` | string | `X:<x> Y:<y> Z:<section>`: the centre in volume pixels and the section number, for **Ctrl+G** in Viking ([Share a location](../how-to/share-a-location.md)) |
| `Terminal` | bool | The location is marked **Terminal** ([Mark the ends of a cell](../how-to/mark-the-ends-of-a-cell.md)) |
| `OffEdge` | string `"true"`/`"false"` | The location is marked **Off Edge**: the process leaves the volume here |
| `Untraceable` | bool | The location has an `Untraceable` tag |
| `Vericosity Cap` | bool | The location has a varicosity-cap tag. Until the export service is redeployed with Viking `85e06aef` it matches only the misspelling `Vericosity Cap`, so it is false for tags Viking writes (`Varicosity Cap`); read the `Tags` column instead. |
| `Tags` | string | The location's tags as `name=value;name=value` (empty when none) |
| `StructureTags` | string | The structure's tags in the same form, for example `<initials>=DONE;Soma=1.0` |
| `StructureURL` | string | The OData address of the **location** (not the structure): `.../RC1/OData/Locations(<ID>)` |
| `viewColor` | color | `(r,g,b,a)`: the structure's colour from the export's colour map (grey when it has none); edges get the same colour |
| `viewShape` | int | Tulip's node shape. Nodes of a structure with structure links are drawn as glowing spheres; the rest use the default |
| `NumLinkedStructures` | string | Number of structure links of the structure. Present only when some structure in the file has structure links (cells usually have none) |
| `viewBorderColor`, `viewLabel`, `viewSelection` | | Tulip display defaults (clear border, no label, not selected) |

## JSON file

On RC1 today the JSON export returns one empty object per structure (`{"Morphology":[{}]}`). Use TLP until the fixed
server is deployed. The fixed layout, with an example, is in the export reference
([Morphology](viking/server/export/files.rst)):

| Field | Holds |
|---|---|
| `Morphology` | One entry per requested structure |
| `StructureID` | The structure's ID |
| `Nodes[].ID` | Location ID (a number) |
| `Nodes[].Shape` | The outline in volume space as well-known text (WKT), X and Y in nm. No Z: read the section from OData `Locations(<ID>)` |
| `Edges[].A`, `Edges[].B` | The two location IDs of a link, as strings |
| `Children` | Child structures in the same layout. Empty from the deployed export service until it is redeployed with Viking `6b8a28d3` (see Request) |

## Load it in Python

Without extra packages: download cell 180 from RC1, read each location's position and the links, and add up the
link lengths.

% check: run
```python
import math
import re
import urllib.request

url = "https://websvc.codepharm.net/RC1/Export/Morphology/tlp?ids=180"
text = urllib.request.urlopen(url, timeout=120).read().decode("utf-8")

# Edges: (edge <edge number> <location ID> <location ID>)
edges = [(int(a), int(b)) for a, b in re.findall(r"^\(edge \d+ (\d+) (\d+)\)", text, re.M)]

def node_values(name):
    """Return {location ID: value text} for one node property of the TLP file."""
    start = text.index(f'"{name}"')
    end = text.find("(property", start)
    block = text[start:end if end > 0 else None]
    return {int(k): v for k, v in re.findall(r'\(node (\d+) "([^"]*)"\)', block)}

xyz = {k: tuple(float(c) for c in v.strip("()").split(","))
       for k, v in node_values("viewLayout").items()}
terminal = node_values("Terminal")

print(len(xyz), "locations,", len(edges), "links")
print("location 6735 at", xyz[6735], "nm")
length_um = sum(math.dist(xyz[a], xyz[b]) for a, b in edges) / 1000
print(f"summed link length {length_um:.0f} um")
print("marked Terminal:", sorted(k for k, v in terminal.items() if v == "true"))
```

The summed length counts every link, including the many links between the soma's outlines and the sideways jog
that registration leaves between sections, so it overestimates the cable length. For lengths, use corrected
positions ([Corrected positions in exports](../explanation/corrected-positions-in-exports.md)) or the skeleton in
[Get a cell's skeleton](../how-to/get-a-cell-skeleton.md).

With Tulip's own Python package, which reads every property with its type:

% check: run
```console
python -m pip install tulip-python
```

% check: run
```python
from pathlib import Path
from tulip import tlp

Path("morph-180.tlp").write_text(text, encoding="utf-8")
graph = tlp.loadGraph("morph-180.tlp")
layout, location_id = graph["viewLayout"], graph["LocationID"]
node = next(iter(graph.getNodes()))
print(graph.numberOfNodes(), "nodes,", graph.numberOfEdges(), "edges")
print(location_id[node], layout[node], graph["Type"][node].strip())
print([sub.getName() for sub in graph.getSubGraphs()])
```

Tulip stores layout and size as single-precision numbers: at RC1's coordinates they are rounded to about 0.01 nm,
far below the 2.176 nm pixel. Read the text yourself (first example) if you need the digits as written.

## Open it in Tulip

1. Install [Tulip](https://tulip.labri.fr/) and open the `.tlp` file. The nodes are placed by `viewLayout`, so the
   cell appears in 3D in volume space.
2. To go from a node to Viking: copy its `LocationInViking` value, then press **Ctrl+G** in Viking and paste.
3. To go from Viking to a node: in Viking, right double-click the annotation and choose
   **Copy Location ID: \<ID\>**, then search Tulip's `LocationID` column for that number.

<!-- media wanted: Tulip screenshot of RC1 cell 180 (morph-180.tlp) in the 3D node-link view, with the LocationID
column open, at 1280 px. -->

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| `{"Morphology":[{}]}` | The JSON export on RC1 returns empty objects (fixed in the source, not yet deployed) | Use `Morphology/tlp` |
| No synapses or gap junctions in the file | The deployed export leaves child structures out (fixed in Viking `6b8a28d3`, live after the next redeploy) | Get them from OData ([Query annotations with OData](../how-to/query-annotations-with-odata.md)) |
| A web page titled "Instructions for file export" instead of a file | The report or format in the URL is misspelled | Use `Morphology/tlp` or `Morphology/json` ([Export annotations](../how-to/export-annotations.md)) |
| `Type` values compare unequal to `"Cell"` | The name is padded with spaces | `.strip()` it |
| `Vericosity Cap` is false where Viking shows a varicosity cap | The deployed export matches only the misspelling (fixed in Viking `85e06aef`, live after the next redeploy) | Look for `Varicosity Cap` in `Tags` |
| Processes step sideways from section to section in 3D | Registered positions keep the registration's leftover error | See [Corrected positions in exports](../explanation/corrected-positions-in-exports.md) |
