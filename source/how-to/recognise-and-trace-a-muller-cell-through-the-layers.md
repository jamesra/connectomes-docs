---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (C Annotate Cell with Circle, Shift+C Annotate Cell with Closed Curve)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; nothing is deleted; GoToLocation: F12 and Ctrl+G clear the last edited location; Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "Viking-Net4.8:AnnotationInterfaces/LocationType.cs (TypeCode 1 circle, 4 polygon, 6 curve polygon)"
  - "connectomes-docs:source/how-to/trace-a-cell-wrapped-by-glia.md, tell-glial-from-neuronal-profiles-by-their-contents.md, mark-contacts-that-carry-no-signal.md, trace-blood-vessels-and-the-cells-beside-them.md, tell-a-crossing-or-touching-process-from-a-branch.md, recognise-and-trace-a-bipolar-cell-to-its-axon-terminal.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures with Label MC, type Cell; Structures(153): circles on sections 1 to 371, tag Soma, locations 923628 on 150 and 923803 on 340; Structures(9025): outlines on sections 1 to 371, children of types Glial Adjacency, Neuroglial adherens, Adherens, Caveola, Coated Pits, Extracellular Vesicle; Locations(1474340) on 289; StructureTypes(269) Extracellular Vesicle notes; checked 2026-12-07)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Mol Vis: RC1 cut in the horizontal plane from the mid-INL through the IPL to the GCL; radial fibres of Müller cells; Müller cell sheets pull back where neurites meet and at cistern contacts)"
  - "Papers:24016532.pdf (Marc et al. 2013, Prog Retin Eye Res: Müller cells sheath bipolar cell axons; endfeet at the retina-vitreous border hold a filament-rich matrix and large OSER organelles)"
  - "PubMed:16839797 (Bringmann et al. 2006, Prog Retin Eye Res 25:397-424: Müller cells span the whole thickness of the retina and ensheath all retinal neurons)"
---

# Recognise and trace a Müller cell through the layers

How to recognise a {term}`Müller cell` on a section, follow its stalk across the retina from its soma in the
{term}`INL` to its {term}`endfoot` at the {term}`inner limiting membrane`, and decide what to outline: the glial
cytoplasm, not the neurons its sheets wrap.

Why it matters: Müller cells span the whole thickness of the retina and wrap every retinal neuron
([Bringmann et al. 2006](https://doi.org/10.1016/j.preteyeres.2006.05.003)). On a section their thin sheets lie
between almost every pair of neurons. A neuron's trace that slips into a Müller sheet takes in a glial cell; a Müller
outline drawn round the neurons it wraps claims their area. Where Müller sheets pull back, two neurons touch
directly, and that is where their contacts can be
([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).

The anatomy here is general to vertebrate retina. Which structure type a volume uses for glia, how it labels Müller
cells, and how much of each Müller cell it traces belong to the volume
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)). RC1 appears
below only as an example. Telling a glial profile from a neuronal one by its contents is in
[Tell glial from neuronal profiles by their contents](tell-glial-from-neuronal-profiles-by-their-contents.md); drawing
an outline with holes is in [Trace a cell wrapped by glia](trace-a-cell-wrapped-by-glia.md).

(muller-cell-what-you-see)=
## What you see in the tissue

A Müller cell is radial: one stalk runs across the layers, with thin side sheets in every layer.
[Webvision](https://www.webvision.pitt.edu/) explains the anatomy.

| Part | Where | How it looks on a section |
| --- | --- | --- |
| Soma | INL, among the bipolar and amacrine somata | Irregular, squeezed into the space between neuronal somata, with thin flanges between them; nucleus irregular or elongated, with more {term}`heterochromatin` ([Recognise a soma's nucleus and organelles](recognise-a-somas-nucleus-and-organelles.md)) |
| Outer stalk | From the soma outwards, through the outer INL and OPL | One radial process with sheets that wrap the somata and synaptic terminals around it |
| Inner stalk | From the soma inwards, through the IPL | A radial trunk of uneven outline, with thin side sheets between the neurites |
| Sheets | Every layer | Thin rims of glial cytoplasm round neuronal somata, axons and terminals |
| Endfoot | GCL and NFL, at the inner surface of the retina | The stalk widens into a cone; endfeet of neighbouring Müller cells lie side by side and together cover the inner surface, on the {term}`basal lamina` of the inner limiting membrane |

Cues that it is a Müller cell and not a neuron:

- **Contents.** Glycogen and loose filaments, no vesicle cloud, no microtubules in parallel arrays
  ([Tell glial from neuronal profiles](tell-glial-from-neuronal-profiles-by-their-contents.md)). Endfeet hold a
  filament-rich matrix; in rabbit some also hold large stacks of smooth ER
  ([Marc et al. 2013](https://pubmed.ncbi.nlm.nih.gov/24016532/)).
- **Shape.** A neuron's process is round or oval and keeps its width; a Müller process is flat, angular and fills
  whatever space the neurons leave. Its outline is concave where it wraps a neighbour.
- **Course.** The stalk runs straight across the layers, like a bipolar cell axon. A bipolar axon is round and even,
  with microtubules; the Müller stalk is uneven, with sheets leaving it ([Recognise and trace a bipolar cell to its
  axon terminal](recognise-and-trace-a-bipolar-cell-to-its-axon-terminal.md)).
- **No synapses of its own.** A Müller cell has no ribbon and no vesicle cloud at a membrane density. Where it lies
  beside a synapse it is a neighbour, not a partner
  ([Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md)).
- **Molecular signal**, where the volume has small-molecule channels: Müller cells have their own signature
  ([View molecular channels](view-molecular-channels.md)).

How the stalk shows depends on how the volume was cut. In a volume cut parallel to the retina's layers, the stalk
crosses each section as one profile, and each section shows one depth. In a volume cut across the layers, the stalk
runs along the section: trace it as a {term}`tangential process`
([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)).

RC1 as an example: RC1 is cut parallel to the layers, from the middle of the INL through the IPL to the GCL
([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)), so its Müller cells have their somata
and inner stalks in the volume, but not their outer stalks. RC1 traces glial cells as type Cell with the label `MC`
for Müller cells, and traces them to different extents:

- Cell 153 is traced as one circle per section on sections 1 to 371, small in the IPL (section 150, location
  `923628`) and wide near the volume's inner end (section 340, location `923803`), with adherens contacts and a few
  other children.
- Cell 9025 is traced with outlines that follow its sheets, holes and all, on sections 1 to 371 (location `1474340`
  on section 289), with its glial adjacencies, adherens, caveolae and other child structures.
- Many other `MC` cells have circles on only a few sections at the soma.

Those are RC1's choices, not a rule. Press **F12** and enter a location number to see one
([Find a cell](find-a-cell.md)).

% check: odata Structures(153)?$select=ID,TypeID,Label
```json
{"ID": 153, "TypeID": 1, "Label": "MC"}
```

% check: odata Locations(1474340)?$select=ID,ParentID,Z
```json
{"ID": 1474340, "ParentID": 9025, "Z": 289}
```

<!-- media wanted: RC1 Müller cell 9025 at location 1474340 (section 289): tissue and annotated pair showing a stalk with sheets round neighbouring profiles, the holes in the outline; and cell 153 at 923628 (IPL) and 923803 (near the inner end), the stalk narrow and then widening; captioned stills at 1280 px, made like media/scripts/structure_gallery.py. -->

## 1. Settle how much of the cell your volume traces

Tracing every sheet of a Müller cell on every section is a large job; a stalk alone is much less. From the volume's
type notes, or from whoever leads its annotation, find out:

- **The structure type and label** for Müller cells.
- **Stalk or sheets.** Whether Müller cells are traced as a stalk of circles (one per section), or as outlines that
  follow the sheets, with holes for the neurons inside.
- **Which contacts are marked:** glia beside a synapse, neuron–glia adherens, and any other glial child types
  ([Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md)).

Write the choice in the cell's notes when you start it, so the next person knows what a finished cell holds
([Label, tag and add notes](label-tag-and-note-a-structure.md)).

## 2. Find and draw the soma

1. In the INL, look for an irregular profile wedged between neuronal somata, with glial contents. Step up and down a few sections (**+**, **-**): a Müller soma sends thin flanges between its neighbours
   on every section, where a neuronal soma stays round.
2. Make one structure of the volume's type for it, with its label
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).
3. Draw the soma on each section along its own membrane: an outline (**Shift+C**) is usually better than a circle,
   since the soma is not round. A circle over an irregular soma takes in the neurons beside it.

## 3. Follow the stalk across the layers

1. Find where the stalk leaves the soma towards the IPL (and, if the volume holds the outer retina, towards the OPL).
2. Step one section at a time and place one location on each. Never **Shift+Plus** here: **Enter** after it makes
   one link across all ten sections, past every place where the trace could have slipped onto a neighbour.
3. **Stalk only:** centre each circle on the stalk and size it to the trunk, not to the sheets that leave it. The
   circle marks where the stalk is, not its full extent.
4. **With sheets:** draw the outline along the glial membrane. Each neuron inside the Müller cell's outline is a hole
   (in Pen Mode, hold **Ctrl** and draw a loop along the neuron's membrane, or draw the loop and click **Cut hole**)
   ([Trace a cell wrapped by glia](trace-a-cell-wrapped-by-glia.md), step 3).
5. Neighbouring Müller cells lie close together, and their sheets meet. Keep yours by the membrane between them on
   each section; where you can't see one, decide on the adjacent sections as for any two processes
   ([Tell a crossing or touching process from a branch](tell-a-crossing-or-touching-process-from-a-branch.md)).
6. A side branch that leaves the stalk and runs along the layer is part of the cell: link it at its
   {term}`branch point` like a neuron's branch.

## 4. Trace the endfoot at the inner limiting membrane

1. As the stalk nears the inner surface of the retina, it widens into the endfoot. Keep one location per section;
   the profile grows quickly over a few sections.
2. Draw the endfoot along its own membrane. On its inner side, the membrane lies on the basal lamina of the inner
   limiting membrane: a thin, even, grey band outside the cell. Leave the basal lamina out; it belongs to no cell.
3. Endfeet of neighbouring Müller cells touch side to side. Find the membrane between them on each section, as in
   step 3.
4. Leave out what lies beside the endfoot: ganglion cell axons in the {term}`NFL`, blood vessels and their cells
   ([Trace blood vessels and the cells beside them](trace-blood-vessels-and-the-cells-beside-them.md)), and, in
   species that have them, astrocyte processes, which also form endfeet there.
5. Where the volume stops before the inner surface, mark the stalk's end with the volume's end mark
   ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)).

## 5. What to outline and what not

| Outline (part of the Müller cell) | Leave out |
| --- | --- |
| Soma, along its own membrane | Neuronal somata it wraps: holes, or nothing |
| Stalk and side branches | Neuronal processes beside or inside the sheets |
| Sheets, if your volume traces them | Extracellular space and any gap between cells |
| Endfoot, up to its membrane on the basal lamina | The basal lamina of the inner limiting membrane, the vitreous side, blood vessels |

Contacts: mark them with the volume's types for glia beside a synapse and for neuron–glia adherens, as children of
the Müller cell, never as a postsynaptic half
([Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md)). Some volumes have further glial types;
RC1, for example, has one for extracellular vesicles near Müller cells, whose notes say its link does not mark the
cell they came from. Read the type's notes before you use it.

## 6. Fix a mistake

1. **A location that must go:** right double-click it and choose **Delete**. Delete removes the location's links and
   does not link its neighbours to each other, so link the locations on either side by hand.
2. **The Müller outline hides a neuron you need to click:** point at the outline and press **Del**. It hides for a
   while; nothing is deleted. **Insert** over the spot brings it back early.
3. **A neuron's trace ran into the Müller cell, or the Müller trace into a neuron:** move the wrong locations onto
   their own cell; if the trace followed the wrong cell for many sections, split it
   ([Find where a trace left its cell](find-where-a-trace-left-its-cell.md),
   [Split or merge a cell](split-or-merge-a-cell.md)).
4. **The Müller outline covers a neuron's outline:** cut the hole, or **Give overlap to** the neuron
   ([Trace a cell wrapped by glia](trace-a-cell-wrapped-by-glia.md), step 4).

After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump clears
the location Viking continues from. **Backspace** returns to the location you placed last in this session and keeps
it.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A "bipolar axon" has glycogen and flat flanges between its neighbours | It is a Müller stalk | Check the contents ([Tell glial from neuronal profiles](tell-glial-from-neuronal-profiles-by-their-contents.md)); move the locations to a Müller cell. |
| The Müller cell gains a soma in the GCL or a vesicle-filled terminal | The trace slipped onto a neuron where a sheet pulled back | Find the first wrong link (step 6). |
| A checkerboard over every neuron in the Müller cell's sheets | The outline was drawn round the region, not along the glial membrane | Cut holes (step 3) or **Give overlap to** the neurons ([Trace a cell wrapped by glia](trace-a-cell-wrapped-by-glia.md)). |
| Two Müller cells end in one endfoot | The traces crossed at the inner surface where the endfeet touch | Find the membrane between the endfeet (step 4) and split. |
| A network export lists a Müller cell as a synaptic partner | Glial membrane was drawn as a postsynaptic half | Replace it with the volume's type for glia beside a synapse ([Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md)). |
| A long link line crosses the IPL | **Enter** after **Shift+Plus** | Delete the link and place one location on each section (step 3). |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
| The cell is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand (step 6). |
