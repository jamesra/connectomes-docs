---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (R, Ctrl+R and their preset tags; Shift+A, Shift+M, Shift+N triad tags)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkAnnotationsCommand.cs (Cannot link label, Link refused dialog)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (StructureLinkRefusal; one link per structure pair)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs (Select Parent Structure)
  - Viking-Net4.8:AnnotationVizLib/Graph/Neurons/NeuronGraph.cs (NeuronEdge.Links: one entry per structure link)
  - "connectomes-docs:source/reference/viking/client/VikingUsage_MarshakLab2014.pdf (pages 14-15; no rule for several partners)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureLinks with Source/TypeID 73 and their Postsynapse targets; Structures 16369, 40654, 125090, 1639 with Locations; 2026-12-06)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Trace a dyad or triad

How to annotate one release site that feeds two or three postsynaptic cells at once: one presynaptic half, one
postsynaptic half on each partner, and one {term}`structure link` from the presynaptic half to each.

At a bipolar cell's {term}`ribbon synapse` the ribbon usually faces two processes across the cleft (a dyad), sometimes
three (a triad). Each partner receives the same release, so each is a separate connection in the circuit. This page
builds on [Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Annotate a synapse", and
[Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md), which shows dyad 6060
of cell 180.

## One presynaptic half or several

Both halves of a synapse are annotated on every section, and the link runs from the presynaptic side
([Annotation conventions](../explanation/annotation-conventions.md)). That concept sets no rule for a release site
with several partners, so it is a project convention. In RC1, as an example, the usual way is **one presynaptic
half, linked once to each partner's postsynaptic half**; that is what this page shows. A few RC1 ribbons are drawn as
two presynaptic halves side by side instead. If your project wants something else, ask your lab lead.

Why it matters: a network export counts one connection per structure link
([Network export fields](../reference/network-export-fields.md)), and a synapse's size is measured from its own lines
([Measure synapse size and position](measure-synapse-size-and-position.md)). With one presynaptic half the ribbon's
size is counted once and each partner gets its own link. A second presynaptic half over the same ribbon counts the
ribbon twice, and if both halves are linked to the same partners, every partner gets two connections from one
release site.

## The example: triad 16369

RC1 rod bipolar cell 10959 (`RodBC`) has ribbon synapse 16369 on sections 191 to 196, facing three cells. Checked
2026-12-06:

| Half | Cell | Sections |
| --- | --- | --- |
| Ribbon Synapse 16369 | 10959 (`RodBC`) | 191 to 196 |
| Postsynapse 16370 | 3257 (`GAC Aii`) | 193 to 196 |
| Postsynapse 86750 | 86747 (`AC`) | 192 to 195 |
| Postsynapse 86755 | 86751 (no label) | 193 to 196 |

To see it, press **F12** (**Go to Location ID**) and enter `301961`, the ribbon's line on section 194, where all four
halves are present.

% check: odata Locations(301961)
```json
{"ID": 301961, "ParentID": 16369, "Z": 194}
```

## Annotate the presynaptic half

1. On the first section where the ribbon shows, put the mouse on the presynaptic membrane and press **R**
   (**Annotate Ribbon Synapse**). Click points along the release site; double-click the last one.
2. When the line labelled "Select Parent Structure" follows the mouse, click the presynaptic cell.
3. Continue the line on each section where the ribbon shows
   ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)).

Draw one line along the active zone that all the partners face, not one line per partner.

## Annotate each partner

Do one partner at a time, on all of its sections, before you start the next, so that **Enter** continues the half you
are working on.

1. On the first section where this partner's density shows, put the mouse on it and press **Ctrl+R**
   (**Annotate Ribbon Post-Synaptic Density**). It presets the tags `Bipolar`, `Ribbon` and `Glutamate`. Click points
   along the density; double-click the last one.
2. Click the partner cell as parent. If the partner has no cell yet, place one first
   ([Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md)).
3. Continue the line on each section where this partner's density shows. A partner may cover fewer sections than the
   ribbon, as 86750 does; give it a line only where its own density is.
4. Repeat for the next partner.

## Link the presynaptic half to each partner

1. Turn Pen Mode off (`*` on the keypad, or **Shift+8**).
2. Drag from the ribbon's line (off its control points) to the first partner's line and release. The line snaps and
   turns green over a valid target.
3. Drag again from the ribbon's line to the second partner's line, and to the third. Each drag makes its own link.
4. Right double-click each link and check that it has **Flip Direction** (a one-way link). If it runs from the
   partner to the ribbon, click **Flip Direction**.

Link each pair once, on any section; the link joins the halves on every section. In Pen Mode, scribble from the
ribbon to each partner instead ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Annotate a
synapse").

## Check the release site

1. Right double-click the presynaptic cell's circle or outline, **Properties**, tab **Child Structures**. The
   ribbon's **Num Links** is its number of partners, Glial Adjacency links included
   ([Locations and Child Structures tab columns](../reference/locations-and-child-structures-columns.md)).
2. Run the script in [Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md),
   "Check the sections of a synapse", with `synapse = 16369` (or your ribbon's number). For the example it prints:

```text
16369 on cell 10959: sections [191, 192, 193, 194, 195, 196]
16370 on cell 3257: sections [193, 194, 195, 196]
  one-way link 16369 -> 16370; both halves on [193, 194, 195, 196]
86750 on cell 86747: sections [192, 193, 194, 195]
  one-way link 16369 -> 86750; both halves on [192, 193, 194, 195]
86755 on cell 86751: sections [193, 194, 195, 196]
  one-way link 16369 -> 86755; both halves on [193, 194, 195, 196]
```

A finished dyad or triad shows one `one-way link` per partner, each on a different cell, and each partner sharing
sections with the ribbon. A partner with `both halves on []` lies on sections where the ribbon has no line: look at
those sections for a ribbon you have not drawn.

## What is not a partner

- **Glia.** Glial membrane next to the ribbon is not a postsynaptic half; mark it on the glial cell with the type
  your volume uses for glia beside a synapse, if it has one (RC1: Glial Adjacency;
  [Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md)). RC1 ribbon 1639
  (cell 1637, `CBb3`) has one neuronal partner and three Glial Adjacency links to Müller cell 9025; it is not a
  tetrad.
- **A second ribbon.** Two ribbons of one terminal close together are two synapses. Give each its own presynaptic half
  and its own partners.
- **Triad tags.** **Shift+A**, **Shift+M** and **Shift+N** toggle the `TA`, `mNTA` and `NTA` (triad associated,
  marginal and non-triad associated) tags. When to use them is a project convention: ask your lab lead.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `Cannot link: these structures are already linked` beside a red line | This partner is already linked to the ribbon, in either direction. | Right double-click the existing link to check its direction. |
| **Link refused**: `No link was made: these structures are already linked.` | You released over an already linked partner. | Drag to the next partner's line instead. |
| The link snaps to the wrong partner's line | The partners' lines lie close together, and the link snaps to the nearest one. | Zoom in until the lines are apart, then drag again. Delete a wrong link: right double-click it, **Delete**. |
| `Cannot be the parent: {reason}` on the red "Select Parent Structure" line | The pointer is over another synapse half, not the partner cell. | Move onto the partner cell's circle or outline and click. |
| Two presynaptic halves of one cell on the same sections, linked to the same partners (RC1 ribbons 40654 and 125090 of cell 595, both linked to Postsynapses 167259, 167260 and 167262 on section 248) | One ribbon drawn twice, or two ribbons at one site. Each partner is counted twice in network exports. | Look at the ribbon on every section. If it is one ribbon, delete one presynaptic half ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md), "Delete the old half"). |
| **Enter** continues the wrong partner's half | **Enter** continues the location you placed last. | Press **Esc**, then drag from the right half's arrow circle on the section you left. |

<!-- media wanted: RC1 section 194 at location 301961: ribbon 16369 of RodBC 10959 with its three postsynaptic lines and
three link lines, annotated and plain, as in the structure gallery (media/scripts structure-gallery style). -->
