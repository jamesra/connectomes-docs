---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (_AddTerminalOffEdgeMenus, ContextMenu_OnOffEdge: Off Edge on the right double-click menu, toggled; Delete removes the location and its links, neighbours are not relinked)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (OffEdge bit: 'set if the structure leaves the volume at this location')"
  - "Viking:AnnotationInterfaces/LocationType.cs; Viking stores no axon field on a location or structure"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; nothing is deleted)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation: F12 and Ctrl+G clear the last edited location; ReturnToLastEditedLocation: Backspace keeps it)"
  - "connectomes-docs:source/how-to/choose-off-edge-or-untraceable.md, mark-the-ends-of-a-cell.md, tell-an-axon-from-a-dendrite-on-a-section.md, trace-a-myelinated-axon-and-its-nodes.md, check-how-truncation-at-the-top-and-bottom-of-the-volume-biases-per-cell-measures.md (linked, not repeated)"
  - "connectomes-docs:source/reference/morphology-export-fields.md and annotation-records.md (OffEdge field)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (last section 371; checked 2026-12-07)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Locations(785703): soma of ganglion cell 5107 on section 371, OffEdge false; no Location with OffEdge true above section 360; checked 2026-12-07)"
  - "Peters A, Palay SL, Webster HdeF (1991) The Fine Structure of the Nervous System, 3rd ed., Oxford University Press (axon initial segment: dense undercoat, fascicles of microtubules, no ribosomes beyond it)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Mol Vis: RC1 sectioned from the inner nuclear layer to the ganglion cell layer)"
---

# Trace a ganglion cell axon to the edge of the volume

How to find a {term}`ganglion cell`'s axon at its soma, follow it into the {term}`NFL`, and record where it leaves
the volume.

Why it matters: the axon carries everything the retina sends to the brain, and each ganglion cell has exactly one. An
axon that runs into the NFL is what tells a ganglion cell from a displaced amacrine cell in the {term}`GCL`, which is
the difference between an output neuron and an interneuron in every circuit the cell is part of. Inside the retina
the axon makes no synapses in most mammals, so the place it leaves the volume is the last thing to record about it. That mark says
the cell goes on, so analyses know its axon length is cut and don't read the end as a real tip.

The anatomy here is general to the mammalian retina. How a volume marks an axon, and which way its sections lie
through the layers, belong to the volume
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

(ganglion-axon-what-you-see)=
## What you see in the tissue

[Webvision](https://www.webvision.pitt.edu/) explains the anatomy.

| Part | Where | How it looks on a section |
| --- | --- | --- |
| Axon hillock and initial segment | Leaves the soma, usually on the side away from the IPL, sometimes from a primary dendrite | Tapers to an even, thin process; no ribosomes after the first stretch; a dense layer under the membrane and bundled microtubules (Peters, Palay and Webster 1991) |
| Axon in the GCL | Between ganglion cell somata, heading for the inner surface | Even width, no vesicle clouds, no synapses |
| Axon in the NFL | Just inside the inner surface of the retina | Turns to run along the layer, towards the optic disc, among many parallel axons of the same size, in bundles separated by glial processes |
| Myelin | Usually none inside the retina | Some species have myelinated stretches ([Trace a myelinated axon](trace-a-myelinated-axon-and-its-nodes.md)) |

What sets the axon apart from the cell's other processes, and from its neighbours:

- **Its own direction.** The dendrites go up into the IPL; the axon goes the other way, towards the inner surface.
- **Even width and no synapses.** A dendrite tapers and carries postsynaptic sites; the axon keeps its width and
  carries none. The general cues are in
  {ref}`Tell an axon from a dendrite on a section <axon-dendrite-cues>`.
- **In the NFL every neighbour looks the same.** Axons of the same size run side by side; you keep the right one by
  its position among its neighbours, not by its shape. Glial processes between the bundles look different
  ([Tell glial from neuronal profiles by their contents](tell-glial-from-neuronal-profiles-by-their-contents.md)).

<!-- media wanted: a ganglion cell soma in the GCL with its axon leaving towards the inner surface and turning into the NFL among other axons; only from a volume listed in reference/example-volumes.md that includes the NFL, so none until one is added. -->

## 1. Settle what your volume records

From the volume's type notes, or from whoever leads its annotation, find out:

- **Which side is the inner surface,** and how the sections lie through the layers. In a volume cut parallel to the
  layers, the NFL is the first or last few sections, and the axon runs along each section there. In a volume cut
  across the layers, the NFL is a band across each section, and the axon runs through the sections.
- **Whether the volume reaches the NFL at all.** If it stops in the GCL, the axon leaves through the volume's first
  or last section soon after the soma.
- **Whether there is a type for marking an axon,** and where it goes. If not, the notes carry it.

## 2. Find the axon at the soma

1. Trace the soma first ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).
2. Step through the soma's sections (**+**, **-**) and look for one process that leaves on the side away from the
   IPL, or from the base of a primary dendrite, and thins to an even width.
3. Follow it a few sections. No ribosomes after the first stretch, no synapses, heading for the inner surface: that is
   the axon. A cell with no such process may be a displaced amacrine cell
   ([Recognise and trace an amacrine cell](recognise-and-trace-an-amacrine-cell.md)); write that in the notes rather
   than forcing an axon.

## 3. Follow it into the NFL

1. Trace the axon as part of its cell, with circles sized to its membrane.
2. Where it turns to run along the NFL, and so along the section in a volume cut parallel to the layers, draw it as an
   outline on each section it runs along
   ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)).
3. In a bundle, zoom to full resolution and step one section at a time. Before each new location, check the profile
   has the same neighbours on each side as on the last section
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
4. If you can't tell which of several profiles it is, stop: mark the last sure location **Untraceable** and say why
   in the notes. A guess here joins another cell's axon to this soma.

## 4. Mark where it leaves the volume

1. Follow the axon to the last section where you can still see it inside the image.
2. Before you mark it, make the checks in [Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md): that it
   is the real edge and not missing tiles, and that it doesn't come back in on the next section.
3. Right double-click that last location and click **Off Edge**
   ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)). It is stored with the location and every export reads it
   ([Morphology export fields](../reference/morphology-export-fields.md)).
4. If the axon leaves through the first or last section of the volume, mark its last location there the same way.
5. Add a note to the cell: the location number, which edge (side, or first or last section), and that this is the
   axon, for example "axon leaves the last section at location <number>, heading for the NFL"
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)).

## 5. Record that it is the axon

1. If your volume has a type for marking an axon, place it on the axon where your volume's convention says
   ([Place a structure type that has no key](place-a-structure-type-that-has-no-key.md)).
2. Otherwise the note from step 4 is the record. Viking has no axon field; later analyses infer the axon from
   synapses, and an axon with none can't be inferred
   ([Label axon and dendrite in an exported skeleton](label-axon-and-dendrite-in-a-skeleton.md)).

RC1 as an example: RC1's sections run parallel to the layers, from section 1 in the INL to section 371 in the GCL
([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)). It has no NFL, so its ganglion cell
axons leave through section 371 near their somata, and many somata are cut there too
([Check how truncation at the top and bottom of the volume biases per-cell measures](check-how-truncation-at-the-top-and-bottom-of-the-volume-biases-per-cell-measures.md)).
RC1 has no Off Edge mark above section 360; for example, the soma of ganglion cell 5107 is on section 371 with no
mark. On RC1, find cells cut at the bottom by their last section, not by the mark.

% check: odata Locations(785703)?$select=ID,ParentID,Z,OffEdge
```json
{"ID": 785703, "ParentID": 5107, "Z": 371, "OffEdge": false}
```

## Fix a mistake

1. **A location that must go:** right double-click it and choose **Delete**. Delete removes the location's links and
   does not link its neighbours to each other, so link the locations on either side by hand.
2. **Can't reach the axon under the soma outline:** point at the outline and press **Del**. It hides for a while;
   nothing is deleted. **Insert** over the spot brings it back early
   ([Hide and show structure types](hide-and-show-structure-types.md)).
3. **The trace jumped to a neighbouring axon in a bundle:**
   [Find where a trace left its cell](find-where-a-trace-left-its-cell.md), then
   [Split or merge a cell](split-or-merge-a-cell.md).
4. **Off Edge set on the wrong location:** do the same again on it to turn it off, then set it on the right one.

After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump clears
the location Viking continues from. **Backspace** returns to the location you edited last in this session and keeps
it.

Axon length and direction use volume positions; check they are current before you measure
([Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md)).
On RC1 they are stale at the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A ganglion cell seems to have two axons | One is a dendrite with no synapses marked yet, or another cell's axon joined at a crossing | Follow both; split the one that belongs to another cell (Fix a mistake). |
| The axon has a synapse half on it | A neighbour's synapse placed on the wrong cell, or the trace jumped to another process | Check the half's parent ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)). |
| A cell in the GCL has no process heading for the inner surface | A displaced amacrine cell, or the axon leaves the volume before it can be seen | Note it; don't label it a ganglion cell on the soma alone. |
| An analysis treats the axon's end as a real tip | The last location has no **Off Edge** mark | Mark it (step 4). |
| The axon disappears on one section and is back on the next | Missing tiles or a damaged section, not the edge | Trace across the gap ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)). |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
