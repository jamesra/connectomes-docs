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

How to recognise a chemical contact that has no ribbon, find the type your volume uses for it, and place and link its
two halves.

Why it matters: a network export makes a separate edge for each presynaptic type
([Network export fields](../reference/network-export-fields.md)), and each analysis chooses which types count as
connections ([Build a connectivity matrix](../tutorials/build-a-connectivity-matrix.md)). A contact given a type the
analysis counts adds a connection; one given a type it leaves out drops one. Which types exist, and what each means,
is the volume's choice, not Viking's
([Structure types belong to the volume](../explanation/annotation-conventions.md#structure-types-belong-to-the-volume)).

What these contacts look like, with pictures: [Recognise structures in the tissue](../explanation/recognise-structures.md).

## Recognise the contact

Look at the sections above and below before you decide: a ribbon or a vesicle cluster may show on only some of them.
Small or slanted profiles: [Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)
and [Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md).

| What you see | What it is |
| --- | --- |
| A ribbon at the membrane on this section or a neighbouring one | A ribbon synapse, not a contact on this page ([Trace a dyad or triad](trace-a-dyad-or-triad.md)). |
| Small vesicles gathered at a dark stretch of membrane, a cleft, and a density on the other cell; no ribbon on any section | A conventional chemical synapse. Some volumes split it into several types by the class of the presynaptic cell. |
| No vesicle cluster; a flattened cistern of smooth endoplasmic reticulum just under the membrane, a cleft like a synaptic cleft, and a postsynaptic-like density on the other cell | A cistern contact ([Marc et al. 2013](https://doi.org/10.1016/j.preteyeres.2013.08.002)). |
| A density you can't place | Record the doubt: [Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md). |

## Find your volume's type

1. Press **F7** (Structure Type Manager) and read the **Notes** of the candidate types; or list them from the
   volume's OData service: `<volume>/OData/StructureTypes?$select=ID,Name,Code,ParentID,Notes`
   ([Query annotations with OData](query-annotations-with-odata.md)).
2. If the volume splits conventional synapses by cell class, the class of the presynaptic cell decides: look at its
   **Label** ([Label, tag and add notes](label-tag-and-note-a-structure.md)). An unlabelled cell: ask your lab lead,
   or note the doubt.
3. If no type fits, or the notes don't say, ask whoever leads the annotation of the volume before you use a type
   nobody uses.

Each presynaptic type usually has a partner type or a partner key that places the postsynaptic half, sometimes with
preset tags that say what kind of synapse it is ([Keyboard shortcuts](../reference/viking/client/shortcuts.md)).

## Place and link the halves

1. On the presynaptic cell, put the mouse on the membrane at the release site and press the type's key (or pick the
   type: [Place a structure type that has no key](place-a-structure-type-that-has-no-key.md)). Draw along the
   membrane; click the presynaptic cell as parent.
2. On the other cell, place the postsynaptic half along its density, with the partner key or type; click that cell
   as parent.
3. With Pen Mode off, drag from the presynaptic half to the postsynaptic half. A chemical contact carries the signal
   one way, so the link must run from the presynaptic half. Viking makes a link between two different types one-way
   from the half you drag from, and a link between two halves of the same type two-way
   ([Links](../explanation/annotation-conventions.md#links)).
4. Continue both halves on each section where the contact shows
   ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)).

Placing and linking in general: [Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Annotate a
synapse".

## Check for a type that doesn't fit the cell

When a volume splits a contact by cell class, a type on a cell of the other class is either a wrong type or a wrong
cell label. List the halves of one type whose parent's label starts with a given class name (this changes nothing):

```text
<volume>/OData/Structures?$filter=TypeID eq <type ID> and startswith(Parent/Label,'<class>')&$select=ID,ParentID&$expand=Parent($select=Label)&$count=true
```

Look at each one in Viking. If the type is wrong, replace the half
([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md),
"Replace a half of the wrong type"), and change the partner's preset tags as that page says. If the label is wrong,
fix the label.

## Example: RC1's types for contacts without a ribbon

These are {term}`RC1`'s types and keys, with what RC1's notes and the Marc lab papers say about them. Other volumes may have
other types for the same contacts. The analyses on this site count RC1's Ribbon Synapse, Conventional and BC
Conventional Synapse as outputs and leave the Cistern and Plaque-like types out.

| Type (RC1 ID) | Used for | Key | Partner half and key | Link |
| --- | --- | --- | --- | --- |
| Conventional (34) | Output of an amacrine cell or any non-bipolar cell | **S** | Postsynapse, tagged `Conventional`: **Ctrl+S** | from the Conventional |
| BC Conventional Synapse (189) | Ribbon-free output of a bipolar cell | **B** | Postsynapse, tagged `Bipolar`, `Conventional`, `Glutamate`: **Ctrl+B** | from the BC Conventional Synapse |
| Cistern Pre (181) | Cistern side of a cistern contact | **H** | Cistern Post (182): **W** | from the Cistern Pre |
| Plaque-like Pre (240) | No notes; ask the lab lead | **K** | Plaque-like Post (241): **L** | from the Plaque-like Pre |

**Conventional and BC Conventional Synapse.** Example Conventional: 96012 of amacrine cell 96011 onto cell 180;
example BC Conventional Synapse: 95352 of cell 180 (both in [Recognise structures](../explanation/recognise-structures.md)).
Marc et al. (2013) describe RC1's BC conventional synapses as large, with no ribbon, vesicles docked at the membrane,
and an unusually large postsynaptic density (over 300 nm across, where ribbon partners' densities are usually under
200 nm), found on cone bipolar cells, more often wide-field ones. RC1's notes add a tag for one with larger vesicles
(50 to 60 nm): `large vesicles`, value `1.0`. Marc et al. (2013) and
[Lauritzen et al. (2013)](https://doi.org/10.1002/cne.23244) report them from cone bipolar cells only, so one on a cell
labelled as a rod bipolar cell is worth a second look: a missed ribbon on an adjacent section
([Tell a bipolar cell's ribbonless synapse from a ribbon synapse whose ribbon was missed](tell-a-bipolar-cells-ribbonless-synapse-from-a-ribbon-synapse-whose-ribbon-was-missed.md)),
a wrong type, or a wrong label. RC1 example to check: BC Conventional Synapse 9292 on cell 519 (`RodBC`), sections 197
to 199 (location 199933).

% check: odata Locations(199933)
```json
{"ID": 199933, "ParentID": 9292, "Z": 198}
```

RC1's class check uses label prefixes `CB` and `RodBC` for bipolar cells:
[Conventional halves on bipolar cells](https://websvc.codepharm.net/RC1/OData/Structures?$filter=TypeID%20eq%2034%20and%20(startswith(Parent/Label,%27CB%27)%20or%20startswith(Parent/Label,%27RodBC%27))&$select=ID,ParentID&$expand=Parent($select=Label)&$count=true),
[BC Conventional Synapse halves on cells not labelled `CB...`](https://websvc.codepharm.net/RC1/OData/Structures?$filter=TypeID%20eq%20189%20and%20not%20startswith(Parent/Label,%27CB%27)&$select=ID,ParentID&$expand=Parent($select=Label)&$count=true)
(rod bipolar cells and unlabelled cells show here too).

**Cistern contacts.** Marc et al. (2013) found most from ON cone bipolar cells onto amacrine cells, with Müller glia
pulled back at the contact. The direction is not proven; the post-cisternal density suggests the cistern side is the
source, so RC1 marks it as the presynaptic half. Amacrine cell 20537 (`yAC`) receives cistern contacts from cell 176
(`CBb3n`, Cistern Pre 5836 onto Cistern Post 23509, sections 122 to 125, location 84228) and from cell 5283
(`CBbwf`, Cistern Pre 24053 onto Cistern Post 24134), the cells in
[Lauritzen et al. (2013)](https://doi.org/10.1002/cne.23244). Which cells carry Cistern Pre halves:
[`Structures?$apply=filter(TypeID eq 181)/groupby((Parent/Label),aggregate($count as N))`](https://websvc.codepharm.net/RC1/OData/Structures?$apply=filter(TypeID%20eq%20181)/groupby((Parent/Label),aggregate($count%20as%20N))).

% check: odata Locations(84228)
```json
{"ID": 84228, "ParentID": 5836, "Z": 123}
```

Marc et al. (2013) also describe RER contacts (two or three flattened cisterns capped by rough endoplasmic reticulum,
opposite a postsynaptic-like density). For these, follow your volume's type notes; RC1 used Cistern Pre for RER
contacts (for example 45499, whose note says the density was associated with rough ER).

**Plaque-like.** RC1's Plaque-like types have no notes and the lab papers used for this site don't describe them.
They are rare, most on AII amacrine cells: Plaque-like Pre 159931 on cell 3679 (`GAC Aii`), linked to Plaque-like Post
159932 on cell 591 (`yAC Ai`), sections 61 and 62 (location 1378896). Two RC1 types with similar names are not contact
pairs: **Plaque** (236, key **Q**, note "Calcium hot spot", one unlinked half) and **Multi Plaque-like** (219, child
of a multivesicular body).

% check: odata Locations(1378896)
```json
{"ID": 1378896, "ParentID": 159931, "Z": 61}
```

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| The link's menu shows **Bidirectional** checked on a link between a presynaptic and a postsynaptic half | Made two-way by hand, or in older tracing. | Click **Bidirectional** to make it one-way, then **Flip Direction** if it points to the presynaptic half. |
| The link runs from the postsynaptic half to the presynaptic one | The drag started on the postsynaptic half. | Right double-click the link, **Flip Direction**. |
| `Cannot be the parent: {reason}` on the red "Select Parent Structure" line | The pointer is over another synapse half, not the cell. | Click the cell's circle or outline. |
| The partner's preset tags contradict the type of its presynaptic half (RC1: a Postsynapse tagged `Ribbon` opposite a Conventional) | The wrong partner key was used. | With the mouse on the partner's line, toggle the tags (default keys **Shift+R**, **Shift+S**, **Shift+B**, **Shift+E** for `Ribbon`, `Conventional`, `Bipolar`, `Glutamate`). |
| A type's key draws nothing, or another type | Your keys were changed, or the volume's settings file differs. | Check [Keyboard shortcuts](../reference/viking/client/shortcuts.md). |

<!-- media wanted: RC1 section 123 at location 84228: Cistern Pre 5836 of cell 176 and Cistern Post 23509 on AC 20537,
annotated and plain, structure-gallery style, to add a Cistern pair to Recognise structures in the tissue. -->
