---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (no CreateStructureCommandAction or Hotkey for types 227 and 230; L is Annotate Plaque-like Post; 1 is Convert Annotation To Circle)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (a type chosen in the Structure Types list places an open curve on the next left click; OnCreateStructure queues Select Parent Structure when the type has a parent type; OnChangeLocationAnnotationType)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/ParentStructureRule.cs (a Ribbon cluster may go under a Ribbon Synapse or a Cell)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotationTests/ParentStructureRuleTests.cs (RC1 puts every ribbon cluster under a cell)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureListODataQuery.cs (Child Structures tab lists direct children: ParentID filter)"
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (one network edge per source cell, target cell and source child type)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes 73, 227, 230 with Notes, Code, HotKey; Structures of type 227 with parents, Notes, links and Locations; Structures 142, 35574, 180, 22338, 16026, 167179; 2026-12-06)"
  - "RC2, RPC1, RPC2 OData:https://websvc.codepharm.net/<volume>/OData/ (StructureTypes 227 and 230; Structures of type 230; 2026-12-06)"
---

# Mark ribbon material that is not a synapse

How to recognise {term}`ribbon synapse` material that is not at a release site, and how to place it: as a child of
the cell it lies in, with no link.

Why it matters: ribbon material inside a terminal is not a synapse. Marked as a ribbon synapse, or linked to a
postsynaptic half, it adds a connection that does not exist. What it looks like:
[Recognise structures](../explanation/recognise-structures.md), "Ribbon cluster".

## Recognise it

Look at the sections above and below before you choose.

| What you see | What it is |
| --- | --- |
| A ribbon standing at the membrane, vesicles round it, one or more postsynaptic processes across the cleft | A ribbon synapse ([Trace a dyad or triad](trace-a-dyad-or-triad.md)). |
| Dark ribbon material inside the terminal, away from the membrane, with no partner across it on any section | Ribbon material away from a release site (this page). |
| Vesicles at a dark membrane and no ribbon on any section | Not a ribbon ([Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md)). |

## Find your volume's type

Read the candidate types' notes (**F7**) or list them from OData
([Structure types belong to the volume](../explanation/annotation-conventions.md#structure-types-belong-to-the-volume)).
If the volume has no type for it, ask your lab lead, or note it on the cell
([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). If the notes ask for
more (a count of ribbons, for example), add it as a note on the structure.

## Place it

1. Place the type with its key, or, if it has none, from the **Structure Types** tab or your favourites
   ([Place a structure type that has no key](place-a-structure-type-that-has-no-key.md)).
2. When "Select Parent Structure" follows the mouse, click the **cell** the material lies in (see
   [Which parent](#which-parent)).
3. Change the shape if your volume draws these as circles or outlines (**1** makes a circle:
   [Change the shape](place-a-structure-type-that-has-no-key.md#change-the-shape)).
4. On each further section where it shows, continue it with a linked location
   ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)).

Do not link it to anything. It has no partner; linked to a postsynaptic half it shows in network exports as an edge
of its own type ([Network export fields](../reference/network-export-fields.md)), not ignored.

(which-parent)=
## Which parent

Put it under the cell it lies in, so it shows in that cell's **Child Structures** tab, which lists only the cell's own
children, and is counted for that cell. The type list may also allow a ribbon synapse as parent; where it does, the
project chooses ([Child structures](../explanation/annotation-conventions.md#child-structures)). If your project puts
it under the ribbon, follow that.

To move it to another parent (1.2.157 and later, [not yet released](install-viking.md#viking-versions)): right
double-click it, **Change Parent...**, click the cell
([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)).

## Check a volume's ribbon material

This script reads a volume's public OData service; it needs no account and changes nothing. Set `odata` to your
volume and `type_id` to your volume's type. It prints the structures of that type whose parent is not a cell, and
those with a {term}`structure link`.

% check: run
```python
import json
import urllib.parse
import urllib.request

odata = "https://websvc.codepharm.net/RC1/OData"
type_id = 227  # RC1's Ribbon cluster

def get(path):
    url = f"{odata}/{urllib.parse.quote(path, safe='?$=&(),;/')}"
    with urllib.request.urlopen(url, timeout=300) as r:
        return json.load(r)["value"]

found = get(f"Structures?$filter=TypeID eq {type_id}&$select=ID,ParentID"
            "&$expand=Parent($select=TypeID),"
            "SourceOfLinks($select=TargetID),TargetOfLinks($select=SourceID)")
print("structures of the type:", len(found))
print("not under a cell:", [c["ID"] for c in found if c["Parent"]["TypeID"] != 1])
for c in found:
    linked = [l["TargetID"] for l in c["SourceOfLinks"]] + [l["SourceID"] for l in c["TargetOfLinks"]]
    if linked:
        print(f"  {c['ID']} in cell {c['ParentID']} is linked to {linked}")
```

Each linked one is either a ribbon synapse given the wrong type or a link made by mistake: look at it on every
section, then change its type ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Change a
structure's type") or delete the link. If you are not sure, write it in the cell's notes and ask your lab lead.

## Example: RC1

RC1's type for this is **Ribbon cluster** (ID 227, code `RibCl`, parent type Ribbon Synapse, note "Transport"). It
has no key: in the Structure Types tab it sits under **Cell**, then **Ribbon Synapse**. Every RC1 ribbon cluster sits
under a cell, most are circles, and some carry a note with the number of ribbons in them.

Ribbon cluster 35574 lies in cell 142 (`CBb3n`, an OFF cone bipolar cell), on sections 190 to 198, one circle per
section. Press **F12** (**Goto Location**) and enter `543494`, its circle on section 193. Cell 180 (`CBb6`) has
several, among them 133046 on sections 231 and 232, the one shown in
[Recognise structures](../explanation/recognise-structures.md). A few RC1 clusters are linked to a postsynaptic half,
for example cluster 22338 in cell 16026 to Postsynapse 167179.

% check: odata Structures(35574)
```json
{"ID": 35574, "TypeID": 227, "ParentID": 142, "Notes": "12 ribbons"}
```

% check: odata Locations(543494)
```json
{"ID": 543494, "ParentID": 35574, "Z": 193}
```

RC1's type list also has a **Loop** type (ID 230, code `L`) under Ribbon Synapse, with no note and, on 2026-12-06,
no structures in RC1, RC2, RPC1 or RPC2. It is not the reciprocal loop between two cells in
[Find reciprocal and serial motifs](find-reciprocal-and-serial-motifs.md). A type's code is only a label: in RC1
**L** places a Plaque-like Post, not a Loop.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| A key letter places a different type | The letter in a type's **Code** is not its key (RC1: **L** places a Plaque-like Post). | Press **Esc**; place it from the **Structure Types** tab. |
| `Cannot be the parent: ...` beside a red line (1.2.157 and later) | The pointer is over another structure, not the cell. | Click the cell's circle or outline. |
| It is missing from the cell's **Child Structures** tab | Its parent is a ribbon synapse or another cell. | **Change Parent...** to the cell (above). |
| The review script lists it under "children with no structure link" | Expected: it has no partner. | Nothing ([Review a finished cell](review-a-finished-cell.md)). |
| A click in the section after choosing the type starts no new line | Each placement clears the selected type. | Click the type in the **Structure Types** tab again. |
