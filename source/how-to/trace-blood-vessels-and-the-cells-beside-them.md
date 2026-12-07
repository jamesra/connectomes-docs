---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation: F12 and Ctrl+G clear the last edited location; ReturnToLastEditedLocation: Backspace keeps it when this session has an edit)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete removes the location and its links; neighbours are not relinked)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (Sync: Username kept when only the volume shape changes, so a position refresh keeps Last Editor)"
  - "connectomes-docs:source/how-to/check-your-cells-after-a-section-was-rebuilt-or-remapped.md (a remap saves moved locations under the operator's name)"
  - "connectomes-docs:source/how-to/trace-a-cell-wrapped-by-glia.md, tell-glial-from-neuronal-profiles-by-their-contents.md, mark-contacts-that-carry-no-signal.md (glia, outlines with holes, contact types; linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes 3 Vessel and 254 Vessel Adjacency, parent Vessel, both with empty notes; no structures of type 3 or 254; no Cell label or note naming vessels, endothelium or pericytes; checked 2026-12-07)"
  - "Peters A, Palay SL, Webster HdeF (1991) The Fine Structure of the Nervous System, 3rd ed., Oxford University Press (capillary endothelium, basal lamina, pericytes, perivascular glial endfeet)"
---

# Trace blood vessels and the cells beside them

How to recognise a blood vessel and the cells of its wall on a section, trace the vessel and those cells as separate
structures, and record where other cells touch the vessel.

Why it matters: a capillary is a tube of thin cells wrapped in more thin cells and in glial endfeet. Those sheets lie
right beside neurons. A neuron's trace that slips into an endfoot or a pericyte process joins two cells into one, and
a vessel-wall cell marked as a synaptic partner puts a cell into the circuit that carries no signal. Traced as their
own structures, vessels show where blood supply meets the circuit, and the cells beside them can be counted and
measured.

The rules here are general central nervous system anatomy. Which structure types a volume has for vessels, and what
each one marks, belong to the volume
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)). RC1 is used
below only as an example. RC1 has the types **Vessel** (code `Vessel`) and **Vessel Adjacency** (code `VAdj`, a child
of Vessel), both with empty notes, and no structures of either type (checked 2026-12-07); the rabbit retina's own
blood vessels run only along the medullary rays, the bands of myelinated axons beside the optic nerve head, so most of
the rabbit retina has none.

(trace-vessels-what-you-see)=
## What you see in the tissue

From the inside of a capillary outwards:

| Part | What it is | How it looks on a section |
| --- | --- | --- |
| Lumen | The inside of the tube | A round or oval space, empty or holding blood cells |
| Red blood cell | A blood cell, not part of the tissue | A uniformly dark, smooth profile with no nucleus and no organelles, often curved or cup-shaped |
| Endothelial cell | The thin cell that lines the lumen | A sheet often only a few hundred nanometres thick, with many small pits (caveolae); its nucleus is long and bulges into the lumen. Where two endothelial cells meet, a short dense junction runs through the wall |
| Basal lamina | Extracellular matrix round the endothelium | A thin, even, grey layer with no membrane, just outside the endothelium |
| Pericyte | A contractile cell inside the basal lamina | A cell with a dense nucleus and thin processes that wrap the endothelium; the basal lamina splits to pass on both sides of it |
| Glial endfeet | The ends of glial processes | Pale or dark glial cytoplasm in a near-continuous layer outside the basal lamina, often with filaments or glycogen ([Tell glial from neuronal profiles](tell-glial-from-neuronal-profiles-by-their-contents.md)) |
| Smooth muscle | Only in larger vessels (arterioles) | One or more layers of spindle-shaped cells full of filaments, outside the endothelium |

Capillaries are about 4 to 8 µm across, so a vessel cut across fills only part of the view at full resolution, and a
red blood cell nearly fills the lumen. Larger vessels have more layers. Caveolae look like those of other cells
([Recognise organelles in the tissue](../explanation/recognise-organelles.md)).

<!-- media wanted: a capillary cut across, with lumen, red blood cell, endothelial nucleus, basal lamina, pericyte and glial endfeet labelled; only from a volume listed in reference/example-volumes.md, so none until a vessel is found and traced in RC1 or another listed volume. -->

## 1. Settle what your volume records

Before you start, find out from the volume's type notes, or from whoever leads its annotation:

- **Is there a vessel type,** and does its shape mark the lumen, or the outside of the wall?
- **Are wall cells traced as cells?** Endothelial cells and pericytes are cells: if they are traced, each is a
  structure of the volume's cell type with a label naming its class.
- **Is there a child type for contacts with a vessel,** what does it mark, and is it linked to anything? In the RC1
  example, Vessel Adjacency is a child of Vessel and its notes are empty, so ask.

## 2. Find the vessel and follow it

1. Look for a round or oval space lined by a thin sheet, with a nucleus bulging into it or a dark red blood cell
   inside.
2. Step up and down with **+** and **-**. A vessel cut across stays round and keeps its size; one running along the
   section shows as a long channel, and its next part is on the sections above or below
   ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)).
3. Where it branches, follow both branches.
4. Blood cells in the lumen are not part of the tissue's circuit. Don't trace them as cells, and don't let them
   decide the size of the lumen.

## 3. Trace the vessel

1. Make one structure of the volume's vessel type for the whole vessel, and add a location on each section
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).
2. **Circle:** centre in the middle of the lumen, edge on the boundary your volume chose in step 1: the
   endothelium's inner membrane for the lumen, the outer edge of the basal lamina for the whole wall. Use the same
   boundary on every section.
3. **Outline:** use one where the vessel is cut at a slant, is not round, or runs along the section
   ([Draw outlines](draw-outlines-pen-and-segmentation.md)). A segmentation proposal may stop at a red blood cell or
   take in an endfoot; correct its edge with a pen stroke, **Replace boundary**.
4. Link the locations section to section, and at a branch point link all the branches
   ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)).

## 4. Trace the wall cells as cells

Only if your volume traces them (step 1):

1. **Endothelial cell:** a cell structure, drawn along its own membranes. Where one endothelial cell wraps the whole
   lumen, its outline is a ring: draw it as an outline with the lumen as a hole
   ([Trace a cell wrapped by glia](trace-a-cell-wrapped-by-glia.md), step 3, works the same way).
2. **Pericyte:** a cell structure. Find its soma by the nucleus inside the basal lamina, then follow each thin
   process along the vessel through the sections. A pericyte process is always inside the basal lamina; a sheet
   outside it is glia.
3. Tell the two apart by where they sit: the endothelium faces the lumen, the pericyte has basal lamina on both sides.
4. Keep both out of the vessel's own structure. The vessel is the tube; the cells are cells.

## 5. Give the endfeet to their glial cell

1. A glial endfoot on a vessel is part of a glial cell. Follow it back through the sections to its stem, and from
   there to its soma: in the retina, usually a Müller cell or an astrocyte; in brain, an astrocyte.
2. Draw it with that glial cell, as an outline with holes where it wraps
   ([Trace a cell wrapped by glia](trace-a-cell-wrapped-by-glia.md)).
3. If you can't reach the soma, leave the endfoot as a structure of its own with a label and a note saying where it
   went ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).

## 6. Record where cells touch the vessel

1. A contact between a cell and the vessel wall carries no signal. Never mark it with a synapse or gap junction type
   ([Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md)).
2. If your volume has a contact type for vessels, place it as a child of the vessel where the contact is
   ([Place a structure type that has no key](place-a-structure-type-that-has-no-key.md)). Whether it is linked, and
   in which direction, follows the type's notes and the volume's link rules
   ([Structure types and links](../reference/structure-types-and-links.md)).
3. If the contact child went on the wrong parent, from Viking 1.2.157 right double-click it and choose
   **Change Parent...** ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)).

## 7. Measure a vessel

- **Diameter:** measure on one section, at a place where the vessel is cut straight across. One section's own
  (mosaic) positions are correct even when volume positions are not.
- **Length, and distance from a vessel to a cell on other sections:** these use volume positions
  ([Measure distance along the cable](measure-distance-along-the-cable.md)). Check they are current first
  ([Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md)).
  On RC1 they are stale at the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## 8. Fix a trace that ran into the vessel wall

If a neuron's trace ran into an endfoot or a pericyte process, or the vessel's trace took in a cell:

1. Find where the trace left its cell ([Find where a trace left its cell](find-where-a-trace-left-its-cell.md)).
2. Move or resize each wrong location onto the right profile. Don't delete and replace it: deleting a location
   removes its links, and Viking does not link its neighbours to each other, so the cell falls into pieces there. If
   one must go, link the locations on either side by hand.
3. For a longer stretch, split it off and give it to the right cell ([Split or merge a cell](split-or-merge-a-cell.md)).
4. If the trace is someone else's, ask its tracer first
   ([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).
   **Last Editor** is who saved each location last: a position refresh keeps it, but a remap of the section sets it
   to the operator who ran the move
   ([Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md)).
   To find who traced it, [read the cell's history](read-a-cells-history-who-changed-what-and-when.md).

A vessel runs a long way, so you often jump to a far location with **F12** or **Ctrl+G** to continue. After the
jump, **Enter** places nothing until you place or drag a location: the jump clears the location Viking continues
from. **Backspace** goes back to the location you edited last in this session and keeps it.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A neuron's trace widens into a sheet that wraps a round space | It ran into a glial endfoot or a pericyte on a vessel | Step 8; give the sheet to its own cell (steps 4 and 5). |
| The vessel's size jumps from section to section | Some locations on the lumen, some on the outside of the wall; or a red blood cell taken as the edge | Use one boundary on every section (step 3). |
| A dark profile inside the vessel was traced as a cell | A red blood cell | Delete that structure, if it is yours; blood cells are not traced (step 2). |
| You can't tell a pericyte process from an endfoot | Both are thin sheets on the vessel | Find the basal lamina: inside it is pericyte, outside it is glia (step 4). |
| A synapse half sits on a vessel-wall cell | A contact read as a synapse | Check the sections above and below; replace it with a contact type (step 6). |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace** to return to your last edit. |
| The vessel or a cell is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand (step 8). |
