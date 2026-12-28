---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (keys and default shapes: V multivesicular body circle (open curve before f5c4f5514 and in RC1's fallback file), M Mitochondria curved polygon, Ctrl+D Dense Core Vesicle circle, I Cilium circle (likewise), E Endocytosis, J Caveola, N Nucleolus, O Bubbles and Swirls circle; StartVaricosity action with no key; Ctrl+Shift+M Toggle Marker Tag, Study Specific Marker)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/ParentStructureRule.cs (allowed parent types)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/Extensions.cs (an action with no AnnotationType places a circle)"
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (network edges come only from structure links)"
  - "wired-em:src/sbfsem/core/types.py (a colour per type; is_synapse is reached only from tests)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes with Notes and ParentID; Structures of types 81, 183, 220, 225, 226, 232, 245-250, 252, 255, 259, 261, 262, 264-266, 269, 270 with parents, Locations, links and LocationLinks; Structures 15559, 87459, 4567, 115; 2026-12-06)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Mark organelles and markers

How to annotate an organelle (multivesicular body, Golgi, mitochondrion, dense-core vesicle, cilium and the like) or
a marker type in a cell, which parent to give it, and what {term}`RC1` does and does not settle. What five of them look like
in the tissue: [Recognise organelles in the tissue](../explanation/recognise-organelles.md).

Why it matters: an organelle is a child {term}`structure` of the cell it lies in, not a connection. Marked under the
right cell and left unlinked, it shows in that cell's **Child Structures** tab, in OData queries and in exports as a
part of that cell. Linked to another structure, it would turn into an edge of the network export
([Network export fields](../reference/network-export-fields.md)), a connection that does not exist.

## What RC1 does

RC1's annotators drew these types the same way, and the script in [Check a volume](#check-a-volume) shows it:

1. **Parent: the cell** the organelle lies in, never a synapse or another organelle.
2. **Shape: a circle**, sized to the organelle, on each section where it shows.
3. **Several sections:** one circle per section, joined by {term}`location link`s.
4. **No structure links.** Not one of these structures in RC1 is linked to another structure.

Example: multivesicular body 15559 in cell 4567 (`CBa1w`), circles on sections 72 to 75. Press **F12**
(**Go to Location ID**) and enter `289692`, its circle on section 73.

% check: odata Structures(15559)
```json
{"ID": 15559, "TypeID": 225, "ParentID": 4567}
```

% check: odata Locations(289692)
```json
{"ID": 289692, "ParentID": 15559, "Z": 73, "TypeCode": 1}
```

## Place one

1. Put the mouse on the middle of the organelle and press its key, if it has one (table below). Without a key, use
   the **Structure Types** tab or your favourites ([Place a structure type that has no key](place-a-structure-type-that-has-no-key.md)).
2. Draw the shape the key starts, and finish it.
3. When "Select Parent Structure" follows the mouse, click the cell.
4. If your volume draws organelles as circles (RC1 does) and the shape is not one, put the mouse on it and press **1**
   (**Convert Annotation To Circle**), size the circle and click.
5. On each further section where the organelle shows, continue it (**Enter**, or drag from its arrow circle;
   [Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)). Look one section
   past the last one.

Do not link it to anything. If you see that an organelle matters for a synapse (vesicles at a release site, a
mitochondrion at a ribbon), write it in the cell's or the synapse's notes ([Label, tag and add notes](label-tag-and-note-a-structure.md)).

## Which type

The default keys and shapes come from Viking's `UserSettings.xml`; a volume can ship its own
([Keyboard shortcuts](../reference/viking/client/shortcuts.md)). RC1's type notes are quoted where it has one; most
of these types have none. The table is RC1's type list, as an example: your volume's list and its notes decide
([Structure types belong to the volume](../explanation/annotation-conventions.md#structure-types-belong-to-the-volume)).

| Type (ID) | Key, shape it starts | Parent | In RC1 |
| --- | --- | --- | --- |
| multivesicular body (225) | **V**, circle (on RC1: line, [RC1's keys](https://github.com/jamesra/Viking/blob/dev/guides/explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md#rc1s-keys-that-differ-from-the-repo-file)) | Cell | Common; circles under the cell. |
| Dense Core Vesicle (264) | **Ctrl+D**, circle | Cell | Common. Note: added in 2020 as "a new child type across our volumes". |
| Cilium (183) | **I**, circle (on RC1: line) | Cell | Common; circles on several sections. |
| Basal Body (270) | none | Cell | A few. |
| Rootlet (255) | none | Cell | None. |
| Endocytosis (220) | **E**, circle | Cell | Common. |
| Caveola (247) | **J**, circle | Cell | Common, often in Müller cells (`MC`). |
| Caveola String (261) | none | Cell | None. |
| Coated Pits (262) | none | Cell | Common. Note: "resemble caveola in their size >50nm with a max diameter of 200nm. There is a small invagination of the neighboring cell and a density around it that resembles that of clathrin." |
| Extracellular Vesicle (269) | none | Cell | A few, by Müller cells. Note: "created to track extracellular vesicles relative to Muller cells. Please note the link is not an indication of originating cell." |
| Golgi Plaque (249), Golgi Normal (250) | none | Cell | Almost none; no note says how the two differ. |
| Mitochondria (246) | **M**, outline | Golgi Plaque or Cell (below) | None. |
| Lysosome (252) | none | Cell | Almost none. |
| Nucleolus (245) | **N**, circle | Cell | None. |
| Nuclear filament (248), Ribosome patch (226), Polysomes (232), Organized SER (81) | none | Cell | Almost none. |
| Bubbles/Swirls (259) | **O**, circle | Cell | A few. |
| StartVaricosity (265), EndVaricosity (266) | none | Cell | None (below). |

Ask your lab lead before you use a type that your volume has almost none of (in RC1, those marked "None" or "Almost
none"): no convention for it exists yet.

### Mitochondria

RC1's type list puts Mitochondria under **Golgi Plaque**, not directly under Cell, and RC1 has no mitochondria. The parent
may be a Golgi Plaque or a Cell; put it under the cell. The **M** key starts an outline (click points round it, double-click the last); RC1 has no
convention for outline or circle, so ask your lab lead which your study wants.

### StartVaricosity and EndVaricosity

These two types have no note, no key and no structure in RC1, and no analysis on this site reads them. To show that a
process ends in a varicosity, Viking's own mark is the **Varicosity Cap** tag on the last location (**Shift+V**;
[Mark the ends of a cell](mark-the-ends-of-a-cell.md)), and the swelling itself is traced with circles of the right
size ([Trace a varicosity and a rapidly narrowing process](trace-a-varicosity-and-a-rapidly-narrowing-process.md)).
If your study wants start and end markers along a process, ask your lab lead how to place them before you begin.

### Markers that are not organelles

- **Marker (234)**: RC1 note "Non-biological locations". No parent; Viking saves it at once.
- **Depth (233)**: an older RC1 type that no current analysis reads. No parent.
- **INL-IPL Boundary (224)** and **IPL-GCL Boundary (235)**: RC1's layer borders, **Ctrl+I** and **Ctrl+Shift+I**
  (on RC1: no key for IPL-GCL). These are boundary markers, a special kind of annotation:
  [Boundary markers](../explanation/boundary-markers.md).
- **Study Specific Marker**: a tag on a location, not a structure (**Ctrl+Shift+M**, **Toggle Marker Tag**; on RC1: no key). What it
  marks is up to each study: ask your lab lead.

## Which analyses use them

- **Child Structures tab, OData, morphology export:** list them as children of the cell
  ([Query annotations with OData](query-annotations-with-odata.md),
  [Morphology export fields](../reference/morphology-export-fields.md)).
- **Network export:** only structure links make edges, so unlinked organelles never appear there.
- **Wired** (sbfsem-tools): knows each of these types and gives it a colour; it does not count or measure them.

No page on this site counts or measures organelles yet. To count them for a cell class, query them by type and
parent ([List the structures of a type](list-structures-by-type.md)).

(check-a-volume)=
## Check a volume

This script reads the volume's public OData service; it needs no account and changes nothing. For each type it prints
how many structures there are, the share of their locations that are circles, how many are not under a cell, and how
many are linked to another structure.

% check: run
```python
import json
import urllib.parse
import urllib.request

odata = "https://websvc.codepharm.net/RC1/OData"

def get(path, condition=None):
    url = f"{odata}/{path}"
    if condition:
        url += "?" + urllib.parse.urlencode({"$filter": condition})
    with urllib.request.urlopen(url, timeout=300) as response:
        return response.read().decode("utf-8-sig")

def count(entity, condition):
    return int(get(f"{entity}/$count", condition))

names = {t["ID"]: t["Name"].strip()
         for t in json.loads(get("StructureTypes?$select=ID,Name"))["value"]}

wanted = [225, 264, 183, 270, 255, 220, 247, 261, 262, 269, 249, 250, 246,
          252, 245, 248, 226, 232, 81, 259, 265, 266]
print(f"{'type':<24}{'structures':>11}{'circles':>9}{'not under a cell':>18}{'linked':>8}")
for tid in wanted:
    n = count("Structures", f"TypeID eq {tid}")
    if n == 0:
        print(f"{names[tid]:<24}{0:>11}")
        continue
    locations = count("Locations", f"Parent/TypeID eq {tid}")
    circles = count("Locations", f"Parent/TypeID eq {tid} and TypeCode eq 1")
    not_cell = count("Structures", f"TypeID eq {tid} and Parent/TypeID ne 1")
    linked = count("Structures", f"TypeID eq {tid} and (SourceOfLinks/any() or TargetOfLinks/any())")
    print(f"{names[tid]:<24}{n:>11}{circles / locations:>9.0%}{not_cell:>18}{linked:>8}")
```

For another volume, change `RC1` in `odata`. A structure not under a cell, or one that is linked, is worth a look: in
RC1 one Endocytosis sits under a gap junction and one Caveola under a postsynapse. Fix the parent with **Change
Parent...** ([Choose the parent](place-a-structure-type-that-has-no-key.md#choose-the-parent)), and
if you are not sure, write it in the cell's notes and ask your lab lead.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| **V** or **I** draws a line, not a circle | Your volume's keys start a line for them (RC1's do; Viking's default keys start a circle). | Finish the line, then press **1** on it. |
| `Cannot be the parent: a Mitochondria goes under a Golgi Plaque or Cell, not a ...` | The pointer is over another structure. | Click the cell. |
| The organelle is missing from the cell's **Child Structures** tab | Its parent is another structure (a synapse, another cell). | **Change Parent...** to the cell. |
| Pressing **M** with **Ctrl** tags the cell Stressed | **Ctrl+M** is **Toggle Stressed Tag**; **M** alone places Mitochondria. | Press **Ctrl+M** again to remove the tag. |
