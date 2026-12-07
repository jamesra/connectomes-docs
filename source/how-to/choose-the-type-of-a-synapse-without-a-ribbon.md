---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (S, Ctrl+S, B, Ctrl+B, H, W, K, L, Q and their preset tags)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (same-type links are two-way, others run from the source)"
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (one network edge per source cell, target cell and source child type)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (PRE: Ribbon Synapse, Conventional, BC Conventional Synapse)"
  - "connectomes-docs:source/reference/viking/client/VikingUsage_MarshakLab2014.pdf (page 15: conventional, bipolar conventional, ribbon and cistern links are directional)"
  - "Papers:24016532.pdf (Marc et al. 2013, Prog Retin Eye Res 37:141-162, sections 3.11.1-3.11.3, Fig. 17-18: cistern contacts, RER contacts, BC conventional synapses)"
  - "Papers:23042441.pdf (Lauritzen et al. 2013, J Comp Neurol 521:977-1000: axonal cisterns and post-cisternal densities; AC 20537 and cells 176, 5283)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes 34, 35, 181, 182, 189, 219, 236, 240, 241 with Notes; Structures of these types with Parent labels, Notes and links; Structures 5836, 23509, 24053, 24134, 159931, 159932, 9292, 45499; 2026-12-06)"
---

# Choose the type of a synapse without a ribbon

How to choose between Conventional, BC Conventional Synapse, the Cistern pair and the Plaque-like pair for a chemical
contact with no ribbon, and which key draws each half.

Why it matters: a network export makes a separate edge for each presynaptic type
([Network export fields](../reference/network-export-fields.md)), and analyses choose which types count. The
analyses on this site count Ribbon Synapse, Conventional and BC Conventional Synapse as outputs and leave the Cistern
and Plaque-like types out ([Build a connectivity matrix](../tutorials/build-a-connectivity-matrix.md)). A bipolar cell
contact typed Conventional reads as an amacrine-style output; a cistern contact typed Conventional enters every
synapse count.

What a ribbon synapse, a conventional synapse and a BC conventional synapse look like is in
[Recognise structures in the tissue](../explanation/recognise-structures.md). Placing and linking the halves is in
[Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Annotate a synapse".

## Choose the type

Look at the sections above and below before you decide: a ribbon or a vesicle cluster may show on only some of them.

1. **A ribbon on this section or a neighbouring one?** It is a Ribbon Synapse (**R**), not a type on this page.
2. **Small vesicles gathered at a dark stretch of membrane, no ribbon.** Who is presynaptic?
   - A bipolar cell: **BC Conventional Synapse**.
   - An amacrine cell or any other cell: **Conventional**.
3. **No vesicle cluster; one flattened cistern of smooth endoplasmic reticulum just under the membrane, and a
   postsynaptic-like density on the other cell:** the **Cistern** pair.
4. **None of these**, or a density you can't place: ask your lab lead. RC1 also has a **Plaque-like** pair (below)
   and an **Unknown** type (**U**, **Annotate Unknown Structure**); a note on the half says what you saw.

| Type (RC1 ID) | Key | Partner half and key | Link |
| --- | --- | --- | --- |
| Conventional (34) | **S** | Postsynapse, tagged `Conventional`: **Ctrl+S** | from the Conventional |
| BC Conventional Synapse (189) | **B** | Postsynapse, tagged `Bipolar`, `Conventional`, `Glutamate`: **Ctrl+B** | from the BC Conventional Synapse |
| Cistern Pre (181) | **H** | Cistern Post (182): **W** | from the Cistern Pre |
| Plaque-like Pre (240) | **K** | Plaque-like Post (241): **L** | from the Plaque-like Pre |

Drag the link from the presynaptic half. Two halves of different types get a one-way link from the half you drag
from ([Structure types and links](../reference/structure-types-and-links.md)); the 2014 annotation guide lists
conventional, bipolar conventional and cistern contacts as directional.

## Conventional and BC conventional synapses

Both are vesicles at a membrane density with no ribbon; the presynaptic cell decides the type.

- **Conventional (S)** is the output of amacrine cells, which make no ribbons. Example: conventional synapse 96012 of
  amacrine cell 96011 onto cell 180, in [Recognise structures](../explanation/recognise-structures.md), "Conventional synapse".
- **BC Conventional Synapse (B)** is a ribbon-free output of a bipolar cell.
  [Marc et al. (2013)](https://doi.org/10.1016/j.preteyeres.2013.08.002) describe these in RC1
  as large synapses with no ribbon, vesicles docked at the membrane, and an unusually large postsynaptic density
  (over 300 nm across, where ribbon partners' densities are usually under 200 nm); they found them on cone bipolar
  cells, more often on wide-field ones, and report that CBa1w cells make almost only these. Example: 95352 of cell 180
  in [Recognise structures](../explanation/recognise-structures.md), "BC conventional synapse".

RC1's notes for BC Conventional Synapse add a tag: `large vesicles` with value `1.0` for one with larger vesicles
(50 to 60 nm), first seen in rod bipolar cells. Add it on the half's **Properties**, **General** tab
([Label, tag and add notes](label-tag-and-note-a-structure.md)). RC1 rod bipolar cell 519 (`RodBC`) has BC
Conventional Synapse 9292 on sections 197 to 199 (location 199933); on 2026-12-06 no RC1 half carried the tag.

% check: odata Locations(199933)
```json
{"ID": 199933, "ParentID": 9292, "Z": 198}
```

### Check a cell class for the wrong one

Each address lists halves to look at in Viking; it changes nothing.

- **Conventional halves on cells labelled as bipolar cells** (candidates for BC Conventional Synapse):
  [`Structures?$filter=TypeID eq 34 and (startswith(Parent/Label,'CB') or startswith(Parent/Label,'RodBC'))&$select=ID,ParentID&$expand=Parent($select=Label)&$count=true`](https://websvc.codepharm.net/RC1/OData/Structures?$filter=TypeID%20eq%2034%20and%20(startswith(Parent/Label,%27CB%27)%20or%20startswith(Parent/Label,%27RodBC%27))&$select=ID,ParentID&$expand=Parent($select=Label)&$count=true).
- **BC Conventional Synapse halves on cells not labelled `CB...`**:
  [`Structures?$filter=TypeID eq 189 and not startswith(Parent/Label,'CB')&$select=ID,ParentID&$expand=Parent($select=Label)&$count=true`](https://websvc.codepharm.net/RC1/OData/Structures?$filter=TypeID%20eq%20189%20and%20not%20startswith(Parent/Label,%27CB%27)&$select=ID,ParentID&$expand=Parent($select=Label)&$count=true).
  Rod bipolar cells (`RodBC`) and unlabelled cells show here too.

Either may be a wrong type or a wrong cell label. If the type is wrong, replace the half
([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md),
"Replace a half of the wrong type"), and change the partner's preset tags as that page says.

## Cistern contacts

Marc et al. (2013) describe a cistern contact as a single loop of smooth endoplasmic reticulum in the presynaptic
process, a cleft of about 20 nm like a synaptic cleft, and a post-cisternal density on the other cell that looks like
a classical postsynaptic density. There are no vesicle clusters. Müller glia that sheath bipolar cell axons are pulled
back at the contact. They found most from ON cone bipolar cells onto amacrine cells, often near axonal ribbons. The direction
is not proven; the post-cisternal density suggests the cistern side is the source, so Viking marks it as the
presynaptic half.

1. On the cistern side, put the mouse on the membrane and press **H** (**Annotate Cistern Pre**). Draw along the
   membrane over the cistern; click the cell as parent.
2. On the other cell, press **W** (**Annotate Cistern Post**) and draw along its density; click that cell as parent.
3. With Pen Mode off, drag from the Cistern Pre line to the Cistern Post line.
4. Continue both halves on each section where the contact shows
   ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)).

Examples in RC1, checked 2026-12-06: amacrine cell 20537 (`yAC`) receives cistern contacts from cell 176 (`CBb3n`,
Cistern Pre 5836 onto Cistern Post 23509, sections 122 to 125, location 84228) and from wide-field cone bipolar cell
5283 (`CBbwf`, Cistern Pre 24053 onto Cistern Post 24134, sections 68 to 71), the cells shown in
[Lauritzen et al. (2013)](https://doi.org/10.1002/cne.23244).

% check: odata Locations(84228)
```json
{"ID": 84228, "ParentID": 5836, "Z": 123}
```

Marc et al. (2013) also describe RER contacts: two or three flattened cisterns capped by a loop of rough endoplasmic
reticulum, opposite a postsynaptic-like density. RC1 has no type for them; a few RC1 Cistern Pre halves carry a note
that the density was associated with rough ER (for example 45499). Ask your lab lead how your project marks them.

To see which cells carry Cistern Pre halves in the volume today:
[`Structures?$apply=filter(TypeID eq 181)/groupby((Parent/Label),aggregate($count as N))`](https://websvc.codepharm.net/RC1/OData/Structures?$apply=filter(TypeID%20eq%20181)/groupby((Parent/Label),aggregate($count%20as%20N)))

## Plaque-like contacts

RC1's Plaque-like Pre (240) and Plaque-like Post (241) have no type notes, and the lab papers used for this site do
not describe them. They are rare in RC1, most of them on AII amacrine cells, and few are linked. Example, checked
2026-12-06: Plaque-like Pre 159931 on AII amacrine cell 3679 (`GAC Aii`), linked to Plaque-like Post 159932 on cell
591 (`yAC Ai`), sections 61 and 62 (location 1378896). Ask your lab lead before you use these types.

% check: odata Locations(1378896)
```json
{"ID": 1378896, "ParentID": 159931, "Z": 61}
```

Two types with similar names are not contact pairs:

- **Plaque** (236, key **Q**): RC1's note reads "Calcium hot spot". It is a single half on one cell, mostly ganglion
  cells, and is not linked.
- **Multi Plaque-like** (219, no key): its parent is a multivesicular body, not a cell.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| The link's menu shows **Bidirectional** checked on a Cistern or Plaque-like link | Made two-way by hand, or in older tracing. | Click **Bidirectional** to make it one-way, then **Flip Direction** if it points to the presynaptic half. |
| The link runs from the Cistern Post (or Plaque-like Post) to the Pre | The drag started on the postsynaptic half. | Right double-click the link, **Flip Direction**. |
| `Cannot be the parent: {reason}` on the red "Select Parent Structure" line | The pointer is over another synapse half, not the cell. | Click the cell's circle or outline. |
| The partner's Postsynapse is tagged `Ribbon` or `Conventional` against the type of its presynaptic half | The partner key did not match (**Ctrl+R**, **Ctrl+S**, **Ctrl+B**). | With the mouse on the partner's line, **Shift+R**, **Shift+S**, **Shift+B**, **Shift+E** toggle `Ribbon`, `Conventional`, `Bipolar`, `Glutamate`. |
| **H**, **W**, **K** or **L** draws nothing, or another type | Your keys were changed, or the volume's hotkey file differs. | Check [Keyboard shortcuts](../reference/viking/client/shortcuts.md). |

<!-- media wanted: RC1 section 123 at location 84228: Cistern Pre 5836 of cell 176 and Cistern Post 23509 on AC 20537,
annotated and plain, structure-gallery style, to add a Cistern pair to Recognise structures in the tissue. -->
