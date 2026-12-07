---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (no CreateStructureCommandAction or Hotkey for types 227 and 230; L is Annotate Plaque-like Post; 1 is Convert Annotation To Circle)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (a type chosen in the Structure Types list places an open curve on the next left click; OnCreateStructure queues Select Parent Structure when the type has a parent type; OnChangeLocationAnnotationType)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/ObjectTreeView.cs (left click in the tree selects the type)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/ParentStructureRule.cs (a Ribbon cluster may go under a Ribbon Synapse or a Cell)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotationTests/ParentStructureRuleTests.cs (RC1 puts every ribbon cluster under a cell)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureListODataQuery.cs (Child Structures tab lists direct children: ParentID filter)"
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (one network edge per source cell, target cell and source child type)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes 73, 227, 230 with Notes, Code, HotKey; Structures of type 227 with parents, Notes, links and Locations; Structures 142, 35574, 180, 22338, 16026, 167179; 2026-12-06)"
  - "RC2, RPC1, RPC2 OData:https://websvc.codepharm.net/<volume>/OData/ (StructureTypes 227 and 230; Structures of type 230; 2026-12-06)"
---

# Mark ribbon clusters and loops

How to mark a {term}`ribbon synapse`'s ribbon material that is not at a release site (a **Ribbon cluster**), which
parent to give it, and what to do about the **Loop** type.

Why it matters: a ribbon cluster is ribbon material inside a terminal, not a synapse. Marked as its own type it is kept
out of synapse counts; marked as a Ribbon Synapse, or linked to a postsynaptic half, it adds a connection that does
not exist. What a ribbon cluster looks like: [Recognise structures](../explanation/recognise-structures.md), "Ribbon
cluster".

## Ribbon cluster or ribbon synapse?

Look at the sections above and below before you choose.

| What you see | Type | Key |
| --- | --- | --- |
| A ribbon standing at the membrane, vesicles round it, one or more postsynaptic processes across the cleft | Ribbon Synapse | **R** ([Trace a dyad or triad](trace-a-dyad-or-triad.md)) |
| Dark ribbon material inside the terminal, away from the membrane, with no partner across it on any section | Ribbon cluster | none (below) |
| Vesicles at a dark membrane and no ribbon on any section | not a ribbon type | [Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md) |

RC1's note for the type reads "Transport": presumably ribbon material moving through the terminal. Some RC1 clusters
carry a note with the number of ribbons in them (`12 ribbons` on 35574 below). If you can count them, do the same.

## The example: ribbon cluster 35574

RC1 ribbon cluster 35574 lies in cell 142 (`CBb3n`, an OFF cone bipolar cell), on sections 190 to 198, one circle per
section, joined by location links. Press **F12** (**Goto Location**) and enter `543494`, its circle on section 193.

% check: odata Structures(35574)
```json
{"ID": 35574, "TypeID": 227, "ParentID": 142, "Notes": "12 ribbons"}
```

% check: odata Locations(543494)
```json
{"ID": 543494, "ParentID": 35574, "Z": 193}
```

Cell 180 (`CBb6`) has several, among them 133046 on sections 231 and 232, the one shown in
[Recognise structures](../explanation/recognise-structures.md).

## Place a ribbon cluster

Neither Ribbon cluster nor Loop has a key. Their codes (`RibCl`, `L`) are only labels: **L** draws a Plaque-like Post
([Keyboard shortcuts](../reference/viking/client/shortcuts.md)).

1. In the panel on the left of the Viking window, open the **Structure Types** tab. Ribbon cluster sits under
   **Cell**, then **Ribbon Synapse**.
2. Click **Ribbon cluster** once.
3. In the section, click points across the cluster; double-click the last one. Viking draws a line.
4. The line labelled "Select Parent Structure" follows the mouse. Click the **cell**'s circle or outline (see
   [Which parent](#which-parent)).
5. Most RC1 clusters are circles. To make yours one, put the mouse on the line, press **1** (**Convert Annotation To
   Circle**), move the mouse to size the circle to the cluster, and click.
6. On each further section where the cluster shows, continue it with a linked location, as for a synapse half
   ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)).

Click the type in the **Structure Types** tab again for each new cluster. If you use Pen Mode, add Ribbon cluster to
your favourite types (**F6**) and draw a loop round the cluster instead
([Draw outlines](draw-outlines-pen-and-segmentation.md)).

Do not link a ribbon cluster to anything. A cluster linked to a postsynaptic half shows in network exports as an edge
of type "Ribbon cluster" ([Network export fields](../reference/network-export-fields.md)): not counted with the ribbon
synapses, and not ignored either.

(which-parent)=
## Which parent

Put a ribbon cluster under the **cell** it lies in.

The type list makes Ribbon Synapse its parent type, so from Viking 1.2.157
([not yet released](install-viking.md#viking-versions)) the "Select Parent Structure" line accepts a Ribbon Synapse
or a Cell ([Structure types and links](../reference/structure-types-and-links.md)). In RC1 every ribbon cluster sits
under a cell, and a cluster under a Ribbon Synapse would be missing from the cell's **Child Structures** tab, which
lists only the cell's own children. If your project wants clusters under a ribbon, ask your lab lead first.

To move a cluster to another parent (1.2.157 and later): right double-click it, **Change Parent...**, click the cell
([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)).

## The Loop type

The type list has a **Loop** (code `L`) under Ribbon Synapse, with no note. No structure of this type exists in RC1,
RC2, RPC1 or RPC2 (the script below re-checks), and no annotation guide defines it. Don't use it; ask your lab lead
what it was meant for. It is not the reciprocal loop between two cells in
[Find reciprocal and serial motifs](find-reciprocal-and-serial-motifs.md).

## Check a volume's ribbon clusters

This script reads the volume's public OData service; it needs no account and changes nothing. It prints the
ribbon clusters whose parent is not a cell, those with a {term}`structure link`, and how many Loop structures exist.

% check: run
```python
import json
import urllib.parse
import urllib.request

odata = "https://websvc.codepharm.net/RC1/OData"

def get(path):
    url = f"{odata}/{urllib.parse.quote(path, safe='?$=&(),;/')}"
    with urllib.request.urlopen(url, timeout=300) as r:
        return json.load(r)["value"]

clusters = get("Structures?$filter=TypeID eq 227&$select=ID,ParentID"
               "&$expand=Parent($select=TypeID),"
               "SourceOfLinks($select=TargetID),TargetOfLinks($select=SourceID)")
print("ribbon clusters:", len(clusters))
print("not under a cell:", [c["ID"] for c in clusters if c["Parent"]["TypeID"] != 1])
for c in clusters:
    linked = [l["TargetID"] for l in c["SourceOfLinks"]] + [l["SourceID"] for l in c["TargetOfLinks"]]
    if linked:
        print(f"  cluster {c['ID']} in cell {c['ParentID']} is linked to {linked}")
print("Loop structures:", len(get("Structures?$filter=TypeID eq 230&$select=ID")))
```

For another volume, change `RC1` in `odata`. In RC1 a few clusters are linked to a postsynaptic half, for example
cluster 22338 in cell 16026 to Postsynapse 167179. Each is either a ribbon synapse typed as a cluster or a link made by
mistake: look at it on every section, then change its type
([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Change a structure's type") or delete the
link. If you are not sure, write it in the cell's notes and ask your lab lead.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| Pressing **L** draws a Plaque-like Post | **L** is that type's key; `L` is only the Loop type's code. | Press **Esc**; place the cluster from the **Structure Types** tab. |
| `Cannot be the parent: a Ribbon cluster goes under a Ribbon Synapse or Cell, not a Postsynapse` beside a red line (1.2.157 and later) | The pointer is over another structure, not the cell. | Click the cell's circle or outline. |
| The cluster is missing from the cell's **Child Structures** tab | Its parent is a Ribbon Synapse (or another cell). | **Change Parent...** to the cell (above). |
| The review script lists the cluster under "children with no structure link" | Expected: a cluster has no partner. | Nothing ([Review a finished cell](review-a-finished-cell.md)). |
| A click in the section after choosing the type starts no new line | The type was no longer selected: each placement clears it. | Click **Ribbon cluster** in the **Structure Types** tab again. |
