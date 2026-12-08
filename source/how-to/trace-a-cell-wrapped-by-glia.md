---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/CellOverlap/CellOverlapIndex.cs (checkerboard: outlines of any two structures on a section, holes included; a structure and its own child or parent are skipped; circles are not compared)"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Objects/LocationObj.cs (AllowsInteriorHoles: polygon and curve polygon)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/CellOverlap/AssignOverlapAction.cs (Give overlap to: the area is cut out of the other cell's outline)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AutoPolygonize/AutoPolygonizeSelection.cs (proposals clipped against other structures' outlines and circle discs; IsRelatedStructure)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/CutHoleAction.cs and Commands/CutHoleWithPenCommand.cs (Cut hole)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation: F12 and Ctrl+G clear the last edited location, Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete removes the location and its links; neighbours are not relinked)"
  - "connectomes-docs:source/how-to/draw-outlines-pen-and-segmentation.md (pen strokes, Cut hole, pen outlines not clipped; linked)"
  - "connectomes-docs:source/how-to/find-circles-larger-than-their-membrane.md and find-two-cells-traced-through-one-profile.md (their scripts read outlines with their holes; linked)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(9025): type 1, label MC, mostly curve-polygon outlines, many with holes; Locations(1474340) on section 289 has holes, one holding a circle of cell 25466; checked 2026-12-07)"
---

# Trace a cell wrapped by glia

How to keep a neuron's circles and outlines on the neuron where glia wraps it, how to draw the glial cell around
it, and what each choice does to Viking's overlap checks.

Why it matters: glial processes wrap somata, axons and synaptic terminals in thin sheets. On a section the sheet is
a narrow rim of glial cytoplasm between the neuron and everything around it. A circle or outline that takes in the
rim makes the process thicker than it is, which changes its measured size, its volume and its axial resistance in a
model. An outline of the glial cell drawn round the outside of everything it wraps claims the neuron's area for the
glia: Viking and the check scripts then report the neuron as overlapping another cell on every section.

The rules here are general. Which structure type a volume uses for glia, and how its glial classes are labelled,
belong to the volume
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)); RC1 is
used below only as an example.

## 1. Find the neuron's own membrane

1. Zoom in until you see two membranes where the neuron meets the glia: the neuron's plasma membrane, and the glial
   membrane just outside it, with the glial cytoplasm beyond
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
2. Step up and down with **+** and **-**. The neuron's profile keeps its contents (vesicles, mitochondria,
   microtubules) from section to section; the glial rim changes thickness and often has none of them.
3. Where an axon has a myelin sheath (in volumes of tissue that has myelin), the sheath is glia. The axon's
   membrane is the innermost one, inside the sheath.

## 2. Keep the neuron's shapes inside that membrane

- **A circle:** centre in the middle of the neuron's {term}`profile`, edge on the neuron's membrane, never on the
  glial one ([Annotation conventions](../explanation/annotation-conventions.md), "Where to place a disc"). With
  Pen Mode off, drag the edge to resize; move it rather than delete it.
- **An outline:** draw along the neuron's membrane ([Draw outlines](draw-outlines-pen-and-segmentation.md)). Where a
  profile is long, bent or flat, use an outline rather than a circle that would spill into the glia.
- **A segmentation proposal:** look at its edge before you accept it. A thin glial rim is easy to include. Correct
  it with a pen stroke along the neuron's membrane, **Replace boundary**.
- **Contacts with the glia** are not synapses: mark them with the volume's types for glia beside a synapse and for
  neuron–glia adherens, never a postsynaptic half on the glia
  ([Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md)).

## 3. Draw the glial cell as a region with holes

The glial cell is a cell of its own: a separate structure, with its own number, label and outlines. Draw its outline
along the glial membrane, so that it covers glial cytoplasm only. Where a neuron passes through the glia, the neuron's
profile is a hole in the glial outline.

1. Draw the glial outline along its outer membrane ([Draw outlines](draw-outlines-pen-and-segmentation.md)).
2. In Pen Mode, hold **Ctrl** and draw a loop along the neuron's membrane inside the glial outline, or draw the loop
   and click **Cut hole**. Repeat for each wrapped profile.
3. If the neuron's outline is already there and the glial outline covers it, use the checkerboard instead (step 4).

Example: on RC1, glial cells are traced as type Cell with a label naming the class, such as `MC` for Müller cells.
Müller cell 9025 is drawn with outlines; its location 1474340 on section 289 has holes, and one of them holds a
circle of cell 25466. Press **F12** and type `1474340` to see it.

An outline drawn round the outside of the whole wrapped region, holes left out, is a rough mark of where the glial
cell is, not its profile. Leave such an outline for whoever traces the glial cell, and note it in that cell's notes
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).

## 4. What a region outline does to the overlap checks

| Check | A glial outline drawn along membranes, with holes | A glial outline drawn round the whole region |
| --- | --- | --- |
| Viking's checkerboard (outlines of any two structures, on the section you see) | Nothing to show: the neuron lies in a hole. | A checkerboard over every neuron outline inside it. Circles get none: the checkerboard compares outlines only. |
| **Give overlap to** the neuron (right double-click the checkerboard) | Not needed. | Cuts the area out of the glial outline, which leaves a hole there. **Ctrl+Z** undoes it. |
| A segmentation proposal for the neuron | Fills the hole. | Clipped against the glial outline, which existing outlines win: little or nothing of it is left, except where you placed a foreground point ([Draw outlines](draw-outlines-pen-and-segmentation.md), "Outlines of different cells"). Cut the hole first, then segment. |
| A pen outline for the neuron | Drawn as you draw it. | Drawn as you draw it (pen outlines are not clipped), then shown as a checkerboard. |
| [Find circles larger than their membrane](find-circles-larger-than-their-membrane.md) | The neuron's circles are listed only where they really cross into the glia. | Every circle of the neuron inside the outline is listed **under an outline**. |
| [Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md) | No pair, unless a shape crosses a membrane. | A pair on every section: a small location inside a large one (when the glia's type is in `cell_types`). |

The checkerboard and **Give overlap to** work between outlines of any two structures that are not each other's
parent or child. The two scripts compare only the structure types listed in their `cell_types`.

## 5. Fix a trace that ran into the glia

If a few of the neuron's locations sit on the glial rim, or in a glial process beside it:

1. Move or resize each one onto the neuron's profile. Don't delete and replace it: deleting a location removes its
   links, and Viking does not link its neighbours to each other, so the cell falls into pieces there.
2. If a location must go, delete it, then link the locations on either side by hand
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).
3. If the trace followed the glia for many sections, the stretch belongs to another cell: split it off
   ([Find where a trace left its cell](find-where-a-trace-left-its-cell.md),
   [Split or merge a cell](split-or-merge-a-cell.md)).

After you jump to a location with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag one: the
jump clears the location Viking continues from. **Backspace**, which goes back to the location you placed last,
keeps it.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A checkerboard over the whole of the neuron's outline on many sections | A glial outline is drawn round the region | Step 4: **Give overlap to** the neuron if the glial outline is yours; otherwise note it for its tracer. |
| A segmentation proposal for the neuron shrinks to a sliver or disappears | It was clipped against a glial outline that covers the neuron | Cut a hole in the glial outline first (step 3), then segment again. |
| A proposal takes in a dark rim around the neuron | The model included the glial sheath | Pen stroke along the neuron's membrane, **Replace boundary**. |
| The neuron's circles grow and shrink from section to section with no change in the process | Some circles reach the glial membrane, some the neuron's | Resize them to the neuron's membrane (step 2). |
| `Cannot be the parent: a Glial Adjacency goes under a Cell, not a {type}` | The pointer was over a synapse half when choosing the parent | Click the glial cell's own circle or outline ([Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md)). |
| `The other outline cannot be mapped on this section, so it was not changed.` in the status bar after **Give overlap to** | Viking cannot map the glial outline exactly on this section | Cut the hole with the pen (step 3) instead. |
| `The overlap covers all of structure ... here, so nothing would be left of it. Delete that annotation instead.` | You gave the area to the glial cell, and the neuron's outline lies wholly inside it; nothing was changed | Give the area to the neuron instead. |

<!-- media wanted: RC1 section 289 at location 1474340: Müller cell 9025's outline with holes, one around a circle of cell 25466; captioned still at 1280 px. -->
