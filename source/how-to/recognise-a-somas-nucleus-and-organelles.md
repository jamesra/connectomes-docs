---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (C Annotate Cell with Circle, Shift+C Annotate Cell with Closed Curve, N Annotate Nucleolus)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; nothing is deleted)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation: F12 and Ctrl+G clear the last edited location; ReturnToLastEditedLocation: Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete removes the location and its links; neighbours are not relinked)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (a position refresh keeps Last Editor)"
  - "connectomes-docs:source/how-to/measure-soma-volume-and-how-much-circles-inflate-it.md, measure-how-consistently-annotators-draw-soma-circles.md, mark-organelles-and-markers.md, explanation/recognise-organelles.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes: no nucleus type, Nucleolus 245 and Nuclear filament 248 children of Cell with empty notes; Nucleolus has no structures; Golgi Plaque 87459 in cell 115 (yAC), Locations 992489 to 992494 on sections 58 to 63; checked 2026-12-07)"
  - "Peters A, Palay SL, Webster HdeF (1991) The Fine Structure of the Nervous System, 3rd ed., Oxford University Press (nucleus, nuclear envelope and pores, chromatin, nucleolus, rough and smooth ER, Nissl bodies, Golgi apparatus, mitochondria, lysosomes)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Recognise a soma's nucleus and organelles

How to recognise a cell body (soma) on a section by its nucleus and the organelles round it, outline it in Viking,
and decide what to mark inside it.

Why it matters: the soma is where a cell is most surely itself. A process can be lost or confused with a neighbour,
but a nucleus is unmistakable, so a trace that reaches a soma is anchored. The soma's size, the look of its nucleus
and its organelles help tell cell classes apart, and soma size and volume are measured from the shapes you draw
([Measure soma volume and how much circles inflate it](measure-soma-volume-and-how-much-circles-inflate-it.md)).
A soma outline that strays onto the nucleus of a neighbour, or onto a glial sheet, joins two cells into one.

The cues below are general to central nervous system tissue in TEM. How dark each part looks depends on fixation and
staining, so learn them on a known cell of your own volume. Which structure types a volume has for a nucleus or
organelles, and whether a study marks them at all, belong to the volume
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)). RC1 is used
below only as an example.

(soma-what-you-see)=
## What you see in the tissue

Zoom in to full resolution first ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).

| Part | What it is | How it looks on a section |
| --- | --- | --- |
| Nucleus | The cell's DNA store | The largest round or oval body in the cell, several micrometres across, bounded by the nuclear envelope |
| Nuclear envelope | Two membranes round the nucleus | Two thin parallel lines with a narrow pale space between; small gaps where the two lines join are nuclear pores. Cut at a slant, the envelope looks grey and blurred, and pores show as pale dots |
| Euchromatin | Loosely packed DNA, in use | Pale, fine-grained nucleoplasm |
| Heterochromatin | Tightly packed DNA | Dark clumps, often in a band just inside the envelope and round the nucleolus. Much heterochromatin makes a nucleus look dark |
| Nucleolus | Where ribosomes are made | A dense, round body inside the nucleus, about 1 to 2 µm across, with no membrane; a granular part and darker fibrous patches. Many neurons have one large nucleolus; a section may miss it |
| Rough endoplasmic reticulum (ER) | Membrane sacs that make proteins | Flat sacs (cisternae) studded with ribosomes, the dark dots on their outer face. In large neurons they lie in parallel stacks with free ribosomes between them (Nissl bodies) |
| Smooth ER | Membrane tubes without ribosomes | Pale, branching tubes and small sacs, smooth on both faces |
| Free ribosomes and polysomes | Protein factories not on ER | Dark granules about 20 nm across, alone or in small rosettes and spirals (polysomes) |
| Golgi apparatus | Sorts and packs proteins | A stack of curved, smooth, flat sacs with small vesicles at the ends, usually close to the nucleus |
| Mitochondria | Energy supply | Round or long profiles, a few hundred nanometres wide, with a double membrane and inner folds (cristae) across them |
| Lysosomes | Digestive bodies | Dark, membrane-bound bodies with mixed contents; older cells hold dense, irregular pigment bodies |
| Centriole, basal body, cilium | Microtubule organisers | Short cylinders of microtubules near the nucleus; a cilium may leave from one ([Recognise organelles in the tissue](../explanation/recognise-organelles.md)) |

What sets the soma apart from its processes:

- **Only the soma holds the nucleus.** A profile with a nucleus is a soma; follow it through the sections before you
  decide where it ends.
- **The soma runs past the nucleus.** Above and below the nucleus, the soma goes on for several sections as cytoplasm
  full of ER, Golgi and ribosomes, then narrows into its processes.
- **Neurons and glia differ.** Most neurons have a large, pale nucleus with a clear nucleolus and a wide rim of
  cytoplasm with stacked rough ER. Glial nuclei are usually smaller and darker with more heterochromatin, and glial
  cytoplasm holds {term}`glycogen` or filaments
  ([Tell glial from neuronal profiles by their contents](tell-glial-from-neuronal-profiles-by-their-contents.md);
  [Recognise microglia](recognise-microglia-and-trace-their-processes.md)).
- **Neighbouring somata press together.** In a cell layer, somata touch along thin membranes or have thin glial sheets
  between them. Find each soma's own membrane on every section.

Example, RC1: the somata of the inner nuclear layer and ganglion cell layer. Golgi Plaque 87459 is marked in amacrine
cell 115 on sections 58 to 63; press **F12** (**Go to Location ID**) and enter `992489` to see it on section 58.

% check: odata Structures(87459)?$select=ID,TypeID,ParentID
```json
{"ID": 87459, "TypeID": 249, "ParentID": 115}
```

<!-- media wanted: RC1 pair (tissue / annotated) of a soma at full resolution, cut through its nucleus: nuclear envelope with a pore, heterochromatin, nucleolus, stacked rough ER, Golgi and a mitochondrion labelled; captioned still at 1280 px, made like the structure gallery (media/scripts/structure_gallery.py). -->

## 1. Find the soma's extent

1. Find the nucleus, and the cell's membrane round it.
2. Step down with **-** until the cell has narrowed into its processes, then up with **+** past the other end. The
   soma starts and ends there, not where the nucleus does.
3. Note the processes that leave the soma on each section: each is a branch you follow later.

## 2. Outline the soma

1. Make the cell, or continue it if it exists
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)). **C** starts a circle
   (**Annotate Cell with Circle**), **Shift+C** an outline (**Annotate Cell with Closed Curve**).
2. Draw along the cell's own membrane, the plasma membrane, not the nuclear envelope. The soma is the whole cell
   body: nucleus and cytoplasm.
3. Use an outline where the soma is not round, or where neighbours press on it. A circle that covers an irregular
   soma reaches into its neighbours and inflates its size
   ([Measure soma volume and how much circles inflate it](measure-soma-volume-and-how-much-circles-inflate-it.md);
   [Draw outlines](draw-outlines-pen-and-segmentation.md)). Your volume's convention decides; RC1's somata are almost
   all circles ([Measure how consistently annotators draw soma circles](measure-how-consistently-annotators-draw-soma-circles.md)).
4. Draw one location on each section through the soma, linked section to section. A section drawn and the next
   skipped leaves a gap in every soma measure.
5. Where a glial sheet wraps the soma, keep the sheet out of it
   ([Trace a cell wrapped by glia](trace-a-cell-wrapped-by-glia.md)).
6. Where a process leaves the soma, continue it as a branch
   ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)).

## 3. Decide what to mark inside

1. **The nucleus:** usually nothing. The nucleus is part of the cell and is not a structure of its own unless your
   volume has a type for it. RC1, for example, has no nucleus type.
2. **Organelles:** mark them only if your study records them. Each one is a {term}`child structure` of the cell,
   placed and never linked ([Mark organelles and markers](mark-organelles-and-markers.md)). In the RC1 example,
   **Nucleolus** has the key **N** and no structures; Golgi and nuclear filament types have a few.
3. **Notes:** write in the cell's notes what a reviewer cannot see from the shapes: two nuclei, an unusual nucleus,
   inclusions, a soma cut by the edge or the end of the volume
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)).
4. **Class:** if your volume has molecular channels, read them over the soma, where the cytoplasm is widest
   ([View molecular channels](view-molecular-channels.md)).

An organelle circle inside a soma circle is hard to click. Point at the soma's shape and press **Del**: it hides for
a while so you can reach the one beneath. **Del** does not delete anything; **Insert** over the spot brings it back
early ([Hide and show structure types](hide-and-show-structure-types.md)).

## 4. Fix a soma outline that went wrong

1. **Wrong size or place:** drag the circle's edge or centre, or redraw the outline with the pen
   ([Draw outlines](draw-outlines-pen-and-segmentation.md)). Prefer this to deleting.
2. **A location that must go:** right double-click it and choose **Delete**. Deleting a location removes its links,
   and Viking does not link its neighbours to each other, so link the locations on either side by hand afterwards.
3. **Two somata traced as one cell:** split it ([Split or merge a cell](split-or-merge-a-cell.md)).
4. **Someone else's soma:** ask its tracer first
   ([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).
   **Last Editor** is who saved each location last; a position refresh keeps it, but a remap of a section sets it to
   the operator who ran the move. To find who traced it,
   [read the cell's history](read-a-cells-history-who-changed-what-and-when.md).

To come back to a soma far away, you may jump with **F12** or **Ctrl+G**. After the jump, **Enter** places nothing
until you place or drag a location: the jump clears the location Viking continues from. **Backspace** returns to the
location you placed last in this session and keeps it.

Soma diameters within one section use that section's own positions and are sound. Heights and volumes across
sections use volume positions; check they are current first
([Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md)).
On RC1 they are stale at the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| The soma's outline jumps in size between two sections | One section drawn on the nuclear envelope, the next on the plasma membrane | Draw every section on the plasma membrane (step 2). |
| A soma seems to have two nuclei | Two touching somata, or one cell with two nuclei | Step through the sections: two cells have a membrane between the nuclei on every section. One cell with two nuclei is one structure; say so in the notes. |
| A dark round body in the nucleus looks like an organelle to mark | The nucleolus, or a clump of heterochromatin | A nucleolus is round and keeps its shape over many sections; heterochromatin is irregular and lies against the envelope. Mark either only if your study asks (step 3). |
| You can't tell rough ER from a Golgi stack | Both are flat sacs | Rough ER has ribosomes (dark dots) on its sacs; Golgi sacs are smooth and curved, with vesicles at their ends. |
| A soma has no nucleus on any section you looked at | The soma's end, or a large process or swelling | Step further: a soma's nucleus shows somewhere in it. A swelling with no nucleus is a process ([Trace a varicosity and a rapidly narrowing process](trace-a-varicosity-and-a-rapidly-narrowing-process.md)). |
| The organelle you want to click is under the soma's circle | The soma is drawn on top | **Del** over the soma hides it for a while; **Insert** brings it back (step 3). |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
| The cell is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand (step 4). |
