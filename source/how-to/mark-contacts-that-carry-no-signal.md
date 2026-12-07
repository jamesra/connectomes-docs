---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (F Annotate Glial Adjacency, D Annotate Neuroglial Adherens, T Annotate Touch; Shift+R and Shift+S tag keys)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (same type links both ways; refusals)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/ParentStructureRule.cs (Glial Adjacency goes under a Cell)
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes 267, 243, 258, 229 Notes; Structures of types 267 and 243 with parents and links; Structures 1639, 174101, 174710, 174711; 2026-12-06)"
---

# Mark contacts that carry no signal

How to mark glial membrane beside a synapse (Glial Adjacency) and adherent contacts between a neuron and glia
(Neuroglial adherens), so they are recorded without being counted as synaptic partners.

Why it matters: a network export reads a postsynaptic half as a cell that receives the synapse. Glial membrane
marked as a postsynaptic half would make the glial cell a partner of the neuron. The types on this page keep the
contact in the data, on the right cell, with a type the analyses can leave out
([Build a connectivity matrix](../tutorials/build-a-connectivity-matrix.md) leaves out Glial Adjacency links).

The types, keys and notes below are RC1's, as an example; your volume's type list may name or define these contacts
differently ([Annotation conventions](../explanation/annotation-conventions.md#structure-types-belong-to-the-volume)).
In RC1 the glial cells are Müller cells, labelled `MC`.

## Glial Adjacency: glia beside a synapse

RC1's type notes for Glial Adjacency (type 267): a marker for glial membrane near or next to a chemical synapse; a
child of the glial cell; linked as the post side of the presynaptic structure; tagged with the presynaptic type.

Example, checked 2026-12-06: ribbon synapse 1639 of cell 1637 (`CBb3`) feeds Postsynapse 23698 on cell 13154, and
is linked to Glial Adjacency 174101 on Müller cell 9025, sections 51 to 53, tagged `Ribbon`. To see it, press
**F12** and enter `1522577` (174101 on section 51).

% check: odata Locations(1522577)
```json
{"ID": 1522577, "ParentID": 174101, "Z": 51}
```

1. Annotate the synapse first: its presynaptic half and its neuronal partners
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Annotate a synapse").
2. On the glial membrane next to the release site, press **F** (**Annotate Glial Adjacency**). Click points along the
   glial membrane; double-click the last one.
3. When "Select Parent Structure" follows the mouse, click the glial cell. If it has no cell yet, place one with
   **C** first.
4. Continue the line on each section where the glial membrane lies next to the synapse
   ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)).
5. With Pen Mode off, drag from the presynaptic half's line to the Glial Adjacency line. The link runs one way, from
   the presynaptic half.
6. With the mouse on the Glial Adjacency line, tag it with the presynaptic type: **Shift+R** for `Ribbon`,
   **Shift+S** for `Conventional`.

Do not draw a postsynaptic half (**Ctrl+R**, **Ctrl+S**) on glia. If a ribbon faces glia on one side and a neuron
on the other, it is not a dyad: one Postsynapse, one Glial Adjacency
([Trace a dyad or triad](trace-a-dyad-or-triad.md)).

## Neuroglial adherens: an adherent contact between a neuron and glia

Neuroglial adherens (type 243) marks an adherens-like contact between a neuron and a glial cell. RC1's type has no
notes; in RC1 most are on AII amacrine cells. Example, checked 2026-12-06: 174711 on cell 476 (`GAC Aii`) and 174710
on Müller cell 9025, section 266, linked both ways.

1. On the neuron's side of the contact, press **D** (**Annotate Neuroglial Adherens**), draw along the membrane, and
   click the neuron as parent.
2. On the glial side, press **D** again, draw, and click the glial cell as parent.
3. Drag from one line to the other. Two halves of the same type get a two-way link.
4. Continue both halves on each section where the contact shows.

Many RC1 Neuroglial adherens have only the neuron's half, unlinked. Whether to draw and link the glial half is a
project convention: ask your lab lead. Adherens junctions between two neurons use **A** (Adherens) instead
([Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md), step 6).

## Other contact types

| Type | Key | What to do |
| --- | --- | --- |
| Touch (229) | **T** (**Annotate Touch**) | Two neurons that meet with no junction or synapse: a half on each cell, linked both ways. RC1's type has no notes, and analyses leave it out of connection counts ([Links](../explanation/annotation-conventions.md#links)). |
| Flat Contact (258) | None by default; add it to your favourite structure types (**F6**), and its button shows after a Pen Mode loop | Not a contact without signal: RC1's type notes cite the cone pedicle paper (Haverkamp et al., *Neuron* 27:85-95, 2000), where flat contacts are the basal synapses of bipolar cell dendrites at cone terminals. RC1 has none. Ask your lab lead before using it. |

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `Cannot be the parent: a Glial Adjacency goes under a Cell, not a {type}` on the red line (Viking 1.2.157 and later) | The pointer is over a synapse half, not the glial cell. | Move onto the glial cell's circle or outline and click. |
| The drag from the presynaptic half to the Glial Adjacency does not snap (before Viking 1.2.157) | The Glial Adjacency was placed under the synapse half, not the glial cell. | Fix its parent ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)). |
| The Glial Adjacency link runs from the Glial Adjacency to the synapse | The drag started on the Glial Adjacency. | Right double-click the link, **Flip Direction**. |
| A Müller cell appears as a partner in a network export | Glial membrane was drawn as a postsynaptic half, or a Glial Adjacency is counted by the export. | Replace a postsynaptic half on glia with a Glial Adjacency ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)); in your analysis, leave out links to Glial Adjacency. |

<!-- media wanted: RC1 section 51 at location 1522577: ribbon 1639, its Postsynapse 23698 and Glial Adjacency 174101 on
Müller cell 9025, annotated and plain, structure-gallery style. -->
