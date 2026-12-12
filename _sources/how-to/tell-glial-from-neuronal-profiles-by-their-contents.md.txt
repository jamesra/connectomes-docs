---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation: F12 and Ctrl+G clear the last edited location; Backspace keeps it when this session has an edit)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete removes the location and its links; neighbours are not relinked)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (Sync: Username kept when only the volume shape changes, so a position refresh keeps Last Editor)"
  - "connectomes-docs:source/how-to/check-your-cells-after-a-section-was-rebuilt-or-remapped.md (a remap saves moved locations under the operator's name)"
  - "connectomes-docs:source/how-to/trace-a-cell-wrapped-by-glia.md and mark-contacts-that-carry-no-signal.md (drawing glia, contact types; linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes 1, 81, 243, 244, 267; Structures with label MC (type Cell) and uG (type Cell; 5016 'microglial cell with two nuclei'); Locations(326822) of 5016 on section 213 and Locations(1474340) of Müller cell 9025 on section 289; checked 2026-12-07)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Mol Vis: RC1 holds Müller glia and microglia; GABA-negative elements such as glia; CMP channels)"
  - "Papers:24016532.pdf (Marc et al. 2013, Prog Retin Eye Res: Müller cells sheath bipolar cell axons; endfeet with a filament-rich matrix and OSER organelles; microglia 5016; glutamine synthetase marks Müller cells)"
  - "Peters A, Palay SL, Webster HdeF (1991) The Fine Structure of the Nervous System, 3rd ed., Oxford University Press (glycogen, glial filaments, shapes of glial processes)"
---

# Tell glial from neuronal profiles by their contents

How to decide, on one section and its neighbours, whether a profile belongs to a glial cell or to a neuron, and
which kind of structure to give it in Viking.

Why it matters: glial processes fill the spaces between neurons and wrap them, so a thin glial process often lies
between two neuronal ones. A trace that runs from a neuron into a glial process joins two cells into one; a glial
profile marked as a neuron's synaptic partner puts a cell into the circuit that carries no signal there. Resolving
fine glial processes between neurons is one of the reasons for imaging at about 2 nm per pixel
([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).

The cues below are general to central nervous system tissue in TEM. How dark each kind of cytoplasm looks depends on
the fixation and staining, so learn them on a known glial cell in your own volume. Which structure type and label a
volume uses for glia belongs to the volume; RC1 is used below only as an example.

## 1. Read the profile's contents

Zoom in to full resolution ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md))
and look for these cues. No one cue decides; two or three together usually do.

| Cue | Glial profile | Neuronal profile |
| --- | --- | --- |
| Glycogen | Dark granules a little larger and darker than ribosomes, alone or in small clusters, free in the cytoplasm; common in astrocytes and in radial glia such as Müller cells, if your staining shows it | Rare |
| Filaments | Loose bundles of intermediate filaments, thinner than microtubules (astrocytes, Müller cell endfeet) | Microtubules in parallel arrays in dendrites and axons; neurofilaments in axons |
| Vesicles | No synaptic vesicle cloud | Vesicle clouds at release sites in axon terminals and many amacrine cell processes |
| Junctions | Adherens-like contacts with neurons; gap junctions with other glia | Synapses (vesicles on one side, a postsynaptic density on the other), gap junctions with neurons |
| Organelles | Smooth endoplasmic reticulum; few mitochondria in thin processes | Mitochondria common; in the retina, ribbons in photoreceptor and bipolar cell terminals |
| Cytoplasm | Often uniformly paler or darker than the neurons nearby, and the same in every process of one cell | Varies by cell class; similar to other processes of the same cell |
| Shape | Thin sheets and wedges with flat or concave sides that fit round their neighbours; shape changes from section to section | Round or oval, with convex sides; keeps its size and shape over several sections |

Example, RC1: Müller cell processes sheath bipolar cell axons, and their endfeet hold a filament-rich matrix and
large aggregates of organised smooth endoplasmic reticulum
([Marc et al. 2013](https://pubmed.ncbi.nlm.nih.gov/24016532/)). Press **F12** and enter `1474340` to see Müller cell
9025 on section 289, drawn with outlines that have holes where neurons pass through.

## 2. Follow it before you decide

1. Step up and down with **=** and **-** for several sections. A neuronal process keeps its contents; a glial
   process changes shape and may open into a sheet.
2. Follow it to a larger profile. Where it joins a soma, the soma decides: glial somata have their own look in each
   tissue (for example, Müller cell somata in the inner nuclear layer of the retina, the small dark nucleus of a
   microglial cell).
3. If your volume has molecular channels, compare the profile with a known glial cell on the nearest section that has
   them ([View molecular channels](view-molecular-channels.md)). On RC1, glia are GABA-negative, and Müller cells
   are marked by glutamine synthetase ([Marc et al. 2013](https://pubmed.ncbi.nlm.nih.gov/24016532/)).
4. Still unsure after that: mark it with the volume's type for an unknown structure, or tag the location
   Questionable, and say why in the notes
   ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).

## 3. Give it the right structure

- **A glial cell is a cell:** a structure of its own, with the volume's cell type, a number, and a label naming its
  class. Never add a glial profile to a neuron's structure.
- **Draw it along its own membrane,** with the neurons it wraps as holes
  ([Trace a cell wrapped by glia](trace-a-cell-wrapped-by-glia.md)).
- **Contacts between a neuron and glia carry no signal.** Mark them with the volume's types for glia beside a synapse
  and for neuron–glia adherens, never with a postsynaptic half on the glia
  ([Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md)).

Example, RC1: glia are type Cell. Müller cells are labelled `MC`, microglia `uG`. Microglial cell 5016 has two
nuclei; press **F12** and enter `326822` to see it on section 213.

% check: odata Locations(326822)
```json
{"ID": 326822, "ParentID": 5016, "Z": 213}
```

RC1's types for the contacts are Glial Adjacency
(`GA`) and Neuroglial adherens (`NGadh`), and for an unsure profile Unknown (`U`). Another volume may name these
differently ([Annotation conventions](../explanation/annotation-conventions.md)).

## 4. Fix a profile traced as the wrong kind

If a neuron's trace ran into a glial process, or a glial profile carries a neuron's locations:

1. Find where the trace left the neuron ([Find where a trace left its cell](find-where-a-trace-left-its-cell.md)).
2. For one or two locations, move them back onto the neuron's profile. Don't delete and replace them: deleting a
   location removes its links, and Viking does not link its neighbours to each other, so the cell falls into pieces.
   If one must go, link the locations on either side by hand.
3. For a longer stretch, split it off and give it to the glial cell, or leave it as a new structure with a note
   ([Split or merge a cell](split-or-merge-a-cell.md)).
4. Synapse halves on the glial stretch: move them to the right cell or replace them with the contact types above
   ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)).
5. If the trace is someone else's, ask its tracer first
   ([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).
   **Last Editor** shows who saved each location last: a position refresh keeps it, but a remap of the section sets
   it to the operator who ran the move
   ([Check your cells after a section was rebuilt or remapped](check-your-cells-after-a-section-was-rebuilt-or-remapped.md)).
   To find who traced it, [read the cell's history](read-a-cells-history-who-changed-what-and-when.md).

After you jump to a location with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag one: the
jump clears the location Viking continues from. **Backspace** returns to your last edit in this session and keeps it.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A neuron's trace widens into a thin sheet that wraps other processes | It ran into a glial process | Step 4. |
| A "synapse" with no vesicle cloud on either side | A neuron–glia contact or an oblique membrane | Check the sections above and below ([Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md)); if one side is glia, use the contact types (step 3). |
| Dark granules in a profile, and you can't tell glycogen from ribosomes | Both are small dark particles | Ribosomes sit on endoplasmic reticulum or in small spirals; glycogen lies free. Use the other cues in step 1. |
| Two profiles of one cell look different in darkness | Uneven section thickness or staining, or two cells | Compare with the profiles around them; follow both (step 2). |
| **Last Editor** on a glial cell's locations is an operator you don't know | A section remap saved them under the operator's name | Read the cell's history to find who traced it. |

<!-- media wanted: RC1 pairs (tissue / annotated) of a Müller cell process beside a bipolar cell axon, and microglial cell 5016 on section 213 (location 326822), with the cues of step 1 labelled; captioned stills at 1280 px, made like the structure gallery. -->
