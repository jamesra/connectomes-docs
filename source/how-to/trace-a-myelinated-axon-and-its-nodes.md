---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation: F12 and Ctrl+G clear the last edited location; ReturnToLastEditedLocation: Backspace keeps it when this session has an edit, else asks the server for the last modified location)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete removes the location and its links; neighbours are not relinked)"
  - "connectomes-docs:source/how-to/label-tag-and-note-a-structure.md (location tags only by hotkey; Ctrl+C position into notes; linked)"
  - "connectomes-docs:source/how-to/trace-a-cell-wrapped-by-glia.md (drawing the glial cell with holes; overlap checks; linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes: no type for myelin or nodes; type 237 axon, child of Cell; Structures: no label or note containing 'myel' or 'node'; checked 2026-12-07)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Mol Vis: RC1 70 nm sections)"
  - "Peters A, Palay SL, Webster HdeF (1991) The Fine Structure of the Nervous System, 3rd ed., Oxford University Press (myelin, nodes, paranodes, axon initial segment in TEM)"
---

# Trace a myelinated axon and its nodes

How to keep an axon's circles and outlines on the axon inside its myelin sheath, how to recognise and record a node,
and where along a myelinated axon to look for synapses.

Why it matters: the myelin sheath is glia, not part of the neuron. A circle drawn to the outside of the sheath makes
the axon two or three times its real width, which changes its measured diameter, its volume and its conduction in a
model. Synapses are only where the axon's membrane is bare, so knowing which stretch is myelinated tells you where a
missing synapse could be and where one cannot be.

The rules here are general central nervous system anatomy. **RC1 has few myelinated axons**: in most mammals the
ganglion cell axons are unmyelinated inside the retina, and no RC1 structure type, label or note names myelin or nodes
(checked 2026-12-07). Use this page for volumes of other tissue, such as cortex, optic nerve or spinal cord, and
for the rare myelinated axon in a retinal volume. Which types a volume uses belongs to the volume
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

(myelinated-axon-what-you-see)=
## What you see in the tissue

| Part | What it is | How it looks on a section |
| --- | --- | --- |
| Axon | The neuron's process | A pale profile with microtubules and neurofilaments running along it, often a mitochondrion or smooth endoplasmic reticulum; no vesicle cloud |
| Periaxonal space | A thin gap between the axon and the sheath | A narrow pale line just outside the axon's membrane |
| Inner tongue | A thin rim of glial cytoplasm | A sliver of cytoplasm between the axon and the dark layers, often only on one side |
| Compact myelin | Glial membrane wrapped many times round the axon and pressed together | A ring of tightly packed dark lines; wide where the axon is large or cut at a slant |
| Outer tongue | The outer end of the wrap | A small loop of glial cytoplasm on the outside of the ring |
| Node | A short gap between two sheaths, about 1 µm long, where the axon's membrane is bare | No dark ring; the axon is narrower, and a dense layer lines the inside of its membrane |
| Paranode | Each end of a sheath, next to a node | The dark layers open into a row of small cytoplasm-filled loops that sit on the axon |

In the central nervous system the sheath is made by oligodendrocytes; one oligodendrocyte makes the sheaths of
several axons, so the sheaths on either side of a node usually belong to different glial cells. A sheath runs for
tens to hundreds of micrometres between nodes, so an axon may show one node, or none, in a volume a few tens of
micrometres across.

<!-- media wanted: a myelinated axon cut across and along, with the axon, inner tongue, compact myelin, outer tongue, paranodal loops and the node labelled; only from a volume listed in reference/example-volumes.md, so none until a myelinated axon in RC1 (or another listed volume) is found. -->

## 1. Find the axon's own membrane

1. Zoom in until you can count the dark layers of the sheath
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
2. The axon's membrane is the innermost membrane: inside the inner tongue and the periaxonal space, never on the
   dark layers.
3. Step up and down with **+** and **-**. The axon keeps its contents and roughly its size from section to section;
   the inner and outer tongues move round the ring.

## 2. Trace the axon inside the sheath

1. Trace the axon as part of its neuron, with the volume's cell type, like any other process
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).
2. **Circle:** centre in the middle of the axon, edge on the axon's membrane. The sheath stays outside the circle.
3. **Outline:** use one where the axon is cut at a slant and looks oval, or where the profile is not round
   ([Draw outlines](draw-outlines-pen-and-segmentation.md)). A segmentation proposal may take in the inner tongue or
   the whole ring; check its edge, and correct it with a pen stroke along the axon's membrane, **Replace boundary**.
4. Through a paranode and node the axon narrows. Resize each circle to the profile on that section; don't carry the
   internode's size across
   ([Trace a varicosity and a rapidly narrowing process](trace-a-varicosity-and-a-rapidly-narrowing-process.md)).
5. Leave the sheath out of the axon's structure. If your project traces glia, the sheath belongs to the
   oligodendrocyte's own structure: draw it as an outline with the axon as a hole
   ([Trace a cell wrapped by glia](trace-a-cell-wrapped-by-glia.md), step 3).

A volume may have a child type to mark that a process is the axon; RC1, as an example, has type `axon` (key `X`,
a child of Cell). Use it only if your volume's notes say so.

## 3. Recognise and record a node

Signs of a node, in the order you meet them along the axon:

1. The dark layers stop and open into paranodal loops, one loop after another along the axon.
2. The axon narrows, and its membrane is bare: no sheath, only the extracellular space and neighbouring processes.
3. A dense layer lines the inside of the bare membrane.
4. Loops again on the far side, then the next sheath.

How many sections a node covers depends on how the axon runs:

- **Axon running across the sections:** a node about 1 µm long spans about 14 sections of 70 nm, and the paranodes
  on either side a few more. You see a ring, then a ring of loops, then a bare axon, then loops and a ring again.
- **Axon running along the section:** the whole node can lie on one section, as a gap in the sheath with loops
  on either side. Check the sections above and below for the rest of the axon
  ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)).

To record it:

1. If your volume has a type for nodes, place it as a child of the cell
   ([Place a structure type that has no key](place-a-structure-type-that-has-no-key.md)).
2. Otherwise put the mouse on the node, press **Ctrl+C**, and paste the position into the cell's notes with a word
   saying what it is ([Label, tag and add notes](label-tag-and-note-a-structure.md)). Don't use a synapse or
   organelle type to stand for a node: analyses would count it as one.
3. If the axon branches at the node, which is where collaterals usually leave a myelinated axon, follow both
   branches ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)).

(myelinated-axon-where-synapses-are)=
## 4. Where synapses can be

| Stretch of the axon | Synapses? | What to do |
| --- | --- | --- |
| Initial segment, between the soma and the first sheath | Inputs onto the axon are possible (in cortex, from specialised interneurons) | Look for vesicle clouds in the processes that touch it. |
| Internode, under compact myelin | None: the membrane is covered | A "synapse" here is a misread; check the sections above and below. |
| Node | Rare | Look, but expect none. |
| Unmyelinated terminal branches, after the last sheath | The axon's outputs | Trace each branch to its terminals and mark each release site. |

A contact between the axon's bare membrane and glia at a node or paranode is not a synapse; mark it, if at all,
with the volume's types for contacts that carry no signal
([Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md)).

## 5. Measure along the axon

- **Diameter:** measure the axon on one section, inside the sheath. One section's own (mosaic) positions are
  correct even when volume positions are not.
- **Internode length, distance between nodes, distance along the axon:** these cross sections and use volume
  positions ([Measure distance along the cable](measure-distance-along-the-cable.md)). Check they are current first
  ([Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md)).
  On RC1 they are stale at the moment, by up to about 1 µm ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## 6. Fix a trace that ran onto the sheath

If some circles reach the outside of the sheath, or a stretch follows the glial cell instead of the axon:

1. Move or resize each location onto the axon. Don't delete and replace it: deleting a location removes its links,
   and Viking does not link its neighbours to each other, so the cell falls into pieces there.
2. If a location must go, delete it, then link the locations on either side by hand
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).
3. If the trace followed the glia for many sections, split that stretch off
   ([Find where a trace left its cell](find-where-a-trace-left-its-cell.md),
   [Split or merge a cell](split-or-merge-a-cell.md)).

A myelinated axon is long, so you often jump to a far location with **F12** or **Ctrl+G** to continue. After the
jump, **Enter** places nothing until you place or drag a location: the jump clears the location Viking continues
from. **Backspace** goes back to the location you edited last in this session and keeps it.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| The axon's circles are two or three times wider than the profiles beside it | Circles drawn to the outside of the sheath | Resize them to the axon's membrane (step 2). |
| The axon's size jumps up and down from section to section | Some circles on the axon, some on the sheath; or the axon passed a node | Check each one; at a node the axon really is narrower (step 3). |
| The axon seems to end inside a ring of dark layers | A paranode or node on the next sections, or the axon turned into the section plane | Step through the next sections; look for loops and a bare axon. |
| A synapse half sits on a myelinated stretch | A misread contact | Check the sections above and below; delete it if there is no vesicle cloud on bare membrane (step 4). |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace** to return to your last edit. |
| The cell is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand (step 6). |
