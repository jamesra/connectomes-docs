---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (R Annotate Ribbon Synapse, Ctrl+R Annotate Ribbon Post-Synaptic Density with preset tags Bipolar;Ribbon;Glutamate, Shift+C Annotate Cell with Closed Curve)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation: F12 and Ctrl+G clear the last edited location; ReturnToLastEditedLocation: Backspace keeps it; Del hides, Insert restores)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete removes the location and its links; neighbours are not relinked)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (a position refresh keeps Last Editor)"
  - "connectomes-docs:source/how-to/trace-a-dyad-or-triad.md, trace-a-synapse-that-spans-several-sections.md, trace-a-cell-wrapped-by-glia.md, mark-contacts-that-carry-no-signal.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes 257 Distal Junction and 258 Flat Contact, children of Cell, notes citing Haverkamp et al. 2000; no structures of either; no cell labelled as a rod or cone photoreceptor; checked 2026-12-07)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Mol Vis: RC1 sectioned from the mid-INL to the ganglion cell layer)"
  - "PubMed:10939333 (Haverkamp, Grünert and Wässle 2000, Neuron 27:85-95: the cone pedicle, laminated bipolar and horizontal cell processes beneath it, desmosome-like junctions)"
  - "PubMed:7695902 (Rao-Mirotznik et al. 1995, Neuron 14:561-569: the mammalian rod terminal, one active zone with a ribbon, four invaginating processes)"
---

# Trace a photoreceptor terminal

How to recognise a rod spherule and a cone pedicle, trace the terminal, and annotate its ribbon synapses onto the
horizontal and bipolar cell processes that enter it.

Why it matters: the photoreceptor terminal is the first synapse of vision. Every signal that reaches the inner retina
passes through it, and which bipolar and horizontal cells receive from which rods and cones sets the pathways the
rest of the retina works with. The partner processes lie inside the terminal, crowded together, so a partner given to
the wrong cell or a ribbon counted twice changes the circuit at its source.

The anatomy here is general to mammalian retina; species differ in the numbers. Which structure types a volume has
for these contacts, and how its project marks them, belong to the volume
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

RC1 as an example: RC1 was sectioned from the middle of the inner nuclear layer down
([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)), so it holds no photoreceptor terminals.
Its type list still has **Distal Junction** and **Flat Contact**, whose notes cite the cone pedicle paper by
Haverkamp et al. (2000), with no structures of either (checked 2026-12-07). Other volumes that reach the outer
plexiform layer have them.

(photoreceptor-terminal-what-you-see)=
## What you see in the tissue

Photoreceptor terminals lie in a row in the outer plexiform layer, at the ends of the photoreceptor axons that come
down from the outer nuclear layer. [Webvision](https://www.webvision.pitt.edu/) explains the anatomy.

| | Rod spherule | Cone pedicle |
| --- | --- | --- |
| Size and shape | Small and round, a few micrometres across | Larger and flat-based, wider than a spherule |
| Invaginations | One, a pocket in the base | Many, side by side along the base |
| Ribbons | Usually one, curved round the pocket (sometimes two) | One per invagination |
| Lateral processes at each ribbon | Two horizontal cell processes, close to the ribbon | Two horizontal cell processes, close to the ribbon |
| Central processes | Rod bipolar cell dendrites, deeper in the pocket | ON cone bipolar cell dendrites, below the ribbon |
| Contacts outside the invaginations | Few | OFF cone bipolar cell dendrites on the flat base (flat, or basal, contacts); desmosome-like junctions on horizontal cell dendrites |
| Gap junctions | With neighbouring terminals, through fine processes (telodendria) | With neighbouring cones and rods, through telodendria |

The mammalian rod terminal has one active zone with its ribbon, and four processes in the pocket: two lateral, near
the ribbon, and two central, farther from it ([Rao-Mirotznik et al. 1995](https://doi.org/10.1016/0896-6273(95)90312-7)).
Under a cone pedicle, bipolar and horizontal cell processes lie in layers, and a primate pedicle is contacted by
several hundred postsynaptic dendrites ([Haverkamp et al. 2000](https://doi.org/10.1016/s0896-6273(00)00011-8)).

On a section:

- **The ribbon** is a dark bar standing at the tip of a ridge of the terminal's membrane, ringed by vesicles, as in a
  bipolar cell terminal ([Recognise structures in the tissue](../explanation/recognise-structures.md)). Cut across,
  a curved ribbon can show as two bars on one section; follow them through the sections before you decide they are
  two ribbons.
- **The invagination** shows as partner processes lying inside the terminal's outline: round or oval profiles,
  surrounded by the terminal's cytoplasm and vesicles. Each is a process of another cell that you can follow up out
  of the pocket.
- **Lateral and central:** the two lateral processes sit either side of the ridge, close to the ribbon; the central
  ones lie deeper, below its tip.
- **Flat contacts** at a pedicle's base have no ribbon: a short stretch of thickened membrane where a dendrite meets
  the base.

<!-- media wanted: a rod spherule and a cone pedicle cut through an invagination, ribbon, lateral horizontal cell processes and central bipolar dendrites labelled; only from a volume listed in reference/example-volumes.md, so none until a listed volume that reaches the outer plexiform layer is added. -->

## 1. Settle what your volume records

From the volume's type notes, or from whoever leads its annotation, find out:

- **Are photoreceptors traced as cells,** and with which labels for rods and cones?
- **Which types mark the ribbon and its partners?** Usually the same ribbon synapse and postsynapse types as in the
  inner retina ([Structure types and links](../reference/structure-types-and-links.md)).
- **Are flat contacts, desmosome-like junctions or other contacts at the base recorded,** with which types, and are
  they linked? In the RC1 example, Flat Contact and Distal Junction exist but are unused, so ask.

## 2. Trace the terminal

1. Make one structure of the volume's cell type for the photoreceptor, with its label
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).
2. Draw the terminal with an outline along its own membrane (**Shift+C**, **Annotate Cell with Closed Curve**). A
   circle would cover the partner processes inside the pocket.
3. Where partner processes lie inside the terminal, leave each out as a hole in the outline, the same way as a cell
   wrapped by glia ([Trace a cell wrapped by glia](trace-a-cell-wrapped-by-glia.md), step 3). Otherwise the overlap
   checks report the terminal and its partners as two cells in one profile
   ([Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md)).
4. Draw one location on each section through the terminal, linked section to section, and follow the axon up towards
   the outer nuclear layer. Where it leaves the volume, mark the end **Off Edge**
   ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)).
5. Follow each telodendrion from the base to its tip or to the terminal it touches. Mark gap junctions there as on
   any cell ([Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md)).

## 3. Annotate each ribbon and its partners

Each ribbon is one release site onto several partners: one presynaptic half on the terminal, one postsynaptic half on
each partner, and a {term}`structure link` from the ribbon to each. That is the dyad and triad pattern; follow
[Trace a dyad or triad](trace-a-dyad-or-triad.md) for the keys and steps.

1. Put the mouse on the ridge and press **R** (**Annotate Ribbon Synapse**). Draw one line along the active zone
   that the partners face, and click the terminal as parent.
2. Continue it on each section where the ribbon shows
   ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)). A curved ribbon
   that shows as two bars is still one ribbon and one structure; how to draw it on such a section is up to your
   volume's convention.
3. For each partner, the two lateral processes and each central one, place a postsynaptic half on its membrane
   facing the ribbon, with the partner's cell as parent. **Ctrl+R** presets the tags `Bipolar`, `Ribbon` and
   `Glutamate`, which are meant for a bipolar cell's ribbon: check them against your volume's convention and change
   them if needed ([Label, tag and add notes](label-tag-and-note-a-structure.md)).
4. Link the ribbon to each partner's half, from the ribbon to the partner.
5. A partner with no cell yet: place the cell first, at least where it leaves the pocket
   ([Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md)).

## 4. Mark the contacts on the base

1. A flat contact has no ribbon. Mark it only if your volume has a type for it (step 1), as a pair of halves linked as
   the type's rules say. Do not use the ribbon synapse type for it.
2. A desmosome-like junction on a horizontal cell dendrite is not a ribbon synapse, but glutamate receptors cluster
   there ([Haverkamp et al. 2000](https://doi.org/10.1016/s0896-6273(00)00011-8)), so it may receive signal. Mark it
   only with the type your volume chooses for it; if it has none, ask, and write what you saw in the cell's notes.
   Never use the gap junction type for it.

## 5. Follow the partners out

1. Follow each partner process up out of the pocket and through the outer plexiform layer to its own cell.
   Horizontal cell processes run sideways a long way; bipolar dendrites run down towards the inner nuclear layer.
2. At each branch point, link all the branches
   ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)).
3. Check each partner's half sits on the cell it belongs to
   ([Find child structures on the wrong cell](find-child-structures-on-the-wrong-cell.md)).

## 6. Fix a mistake

1. **A half on the wrong partner:** from Viking 1.2.157 right double-click it and choose **Change Parent...**
   ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)).
2. **A location that must go:** right double-click it and choose **Delete**. Deleting removes the location's links,
   and Viking does not link its neighbours to each other, so link the locations on either side by hand.
3. **Can't reach a half under the terminal's outline:** point at the outline and press **Del**. It hides for a while,
   it is not deleted; **Insert** over the spot brings it back early
   ([Hide and show structure types](hide-and-show-structure-types.md)).
4. **Someone else's trace:** ask its tracer first
   ([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).
   **Last Editor** is who saved each location last; a position refresh keeps it, but a remap of a section sets it to
   the operator who ran the move. To find who traced it,
   [read the cell's history](read-a-cells-history-who-changed-what-and-when.md).

Terminals sit side by side, so you often jump with **F12** or **Ctrl+G** to the next one. After the jump, **Enter**
places nothing until you place or drag a location: the jump clears the location Viking continues from. **Backspace**
returns to the location you edited last in this session and keeps it.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| Two ribbon synapses on one spherule, a few hundred nanometres apart on one section | One curved ribbon cut twice | Follow both bars through the sections; if they join, keep one ribbon synapse and move its partners' links to it (step 3). |
| The overlap check reports the terminal and a bipolar or horizontal cell in one profile | The terminal is drawn as a circle or outline that covers the invaginating processes | Redraw it as an outline with the processes as holes (step 2). |
| A partner's half at a photoreceptor ribbon carries the tags `Bipolar`, `Ribbon`, `Glutamate` | **Ctrl+R** presets them on every ribbon partner | Change the tags to your volume's convention (step 3). |
| A contact at a pedicle's base has a ribbon synapse but no ribbon on any section | A flat contact marked as a ribbon synapse | Replace it with the volume's flat-contact type, or ask (step 4). |
| A horizontal cell process in the pocket was traced as a bipolar dendrite, or the other way round | Lateral and central processes look alike in the pocket | Follow the process out: horizontal cell processes run sideways, bipolar dendrites down (step 5). |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
| The terminal is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand (step 6). |
