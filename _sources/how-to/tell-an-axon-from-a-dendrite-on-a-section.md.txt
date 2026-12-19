---
page-kind: how-to
sources:
  - "Viking:AnnotationInterfaces/LocationType.cs; Viking stores no axon or dendrite field on a location or structure"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation: F12 and Ctrl+G clear the last edited location; ReturnToLastEditedLocation: Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs (Del hides the annotation under the mouse for a while, Insert brings it back; nothing is deleted)"
  - "connectomes-docs:source/how-to/label-axon-and-dendrite-in-a-skeleton.md, trace-a-myelinated-axon-and-its-nodes.md, trace-a-varicosity-and-a-rapidly-narrowing-process.md, tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md, tell-glial-from-neuronal-profiles-by-their-contents.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureType 237 'axon', a Point child of Cell with no key and empty notes, on a few cells; Structures(59898) on ganglion cell 5107, Locations 785546 to 811190 on sections 308 to 329; checked 2026-12-07)"
  - "Peters A, Palay SL, Webster HdeF (1991) The Fine Structure of the Nervous System, 3rd ed., Oxford University Press (dendrites: ribosomes and rough ER near the soma, microtubules, taper, spines, postsynaptic sites; axons: initial segment, even calibre, neurofilaments, no ribosomes beyond the initial segment, presynaptic vesicles)"
  - "PubMed:6181232 (Dacheux and Raviola 1982, J Neurosci 2:1486-1493: horizontal cell axon and axon terminal)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Tell an axon from a dendrite on a section

How to decide whether a neuronal process is an axon or a dendrite from what one section and its neighbours show:
{term}`microtubule`s and {term}`neurofilament`s, ribosomes, vesicles, where the synapses sit, and how its width
changes.

Why it matters: an axon carries a cell's output and a dendrite its input. Which processes are which sets the
direction signals flow through a circuit, which synapses you expect to find where, and how a cell is modelled. Viking
does not record it: there is no axon or dendrite field on a location or structure, so what you see is kept only in
the shapes, the synapses and the notes. A process judged wrongly sends a search for synapses in the wrong direction,
and joining an axon to the wrong soma swaps a cell's output.

The cues are general to central nervous system tissue in TEM (Peters, Palay and Webster 1991).
No single cue decides; read several, on several sections. How a volume records axons, if at all, belongs to the
volume ([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

(axon-dendrite-cues)=
## What you see in the tissue

Zoom in to full resolution first ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).

| Cue | Dendrite | Axon |
| --- | --- | --- |
| Width along its length | Wide at the soma, tapers with distance and at each branch point | Even over long distances; widens only at swellings and terminals |
| Ribosomes and rough ER | Present near the soma, in the thick proximal dendrite | Absent beyond the first stretch (the initial segment) |
| Cytoskeleton | Many {term}`microtubule`s, loosely spaced; few neurofilaments | Microtubules, often in bundles near the soma, with {term}`neurofilament`s between them in larger axons |
| Synaptic vesicles | Usually none, except in cells whose dendrites release (see below) | A cloud of vesicles at each release site, in terminals and swellings along the way |
| Synapses on it | Mostly postsynaptic: a thickened membrane facing another cell's vesicles; spines in many brain regions | Mostly presynaptic: its vesicles face the partner's thickened membrane |
| Wrapping | Never myelinated | May be myelinated ([Trace a myelinated axon](trace-a-myelinated-axon-and-its-nodes.md)) |
| Branching | Branches often, at wide angles, near the soma | Few branches until the terminal arbor; branches keep the parent's width |

How to tell which side of a synapse a profile is on:
[Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md).
How a glial process differs from both:
[Tell glial from neuronal profiles by their contents](tell-glial-from-neuronal-profiles-by-their-contents.md).

Where the rule breaks, in the retina for example:

- **Amacrine cells:** most have no separate axon. Their processes both receive and release, so one process holds
  vesicle clouds and postsynaptic sites side by side. Call them processes, not axons or dendrites.
- **Bipolar cell axon terminals** release from ribbons, and also receive synapses from amacrine cells. A postsynaptic
  site on a process does not make it a dendrite.
- **Horizontal cells:** where there is an axon, it is long and very thin and ends in an axon terminal arbor with its
  own contacts ([Dacheux and Raviola 1982](https://doi.org/10.1523/JNEUROSCI.02-10-01486.1982);
  [Recognise and trace a horizontal cell](recognise-and-trace-a-horizontal-cell.md)).
- **Photoreceptors:** the axon runs from the soma to a terminal that releases onto bipolar and horizontal cells
  ([Trace a photoreceptor terminal](trace-a-photoreceptor-terminal.md)).

<!-- media wanted: a pair (tissue / annotated) from an example volume, a dendrite and an axon cut across on one section, microtubules, neurofilaments, a vesicle cloud and a postsynaptic density labelled; captioned still at 1280 px, made like the structure gallery (media/scripts/structure_gallery.py). -->

## 1. Read the profile

1. Find the cues in the table on this section: width, ribosomes, vesicles, the cytoskeleton, and any synapse on its
   membrane.
2. Step up and down with **=** and **-** for several sections. A single section can mislead: a dendrite between two
   branch points can look even, and an axon can be cut at a swelling.
3. Note which side of each synapse the process is on. Many presynaptic sites and no postsynaptic ones point to an
   axon; the reverse to a dendrite. Both on one process: see the exceptions above.

## 2. Follow it to the soma

1. Follow the process back towards its soma. The process that leaves the soma thin and even, with no ribosomes after
   its first stretch, is the axon; the thick, tapering ones with ribosomes near the soma are dendrites.
2. Where you can't reach the soma, decide from the cues over as many sections as you can, and say how sure you are in
   the notes.
3. A process that changes character, for example from even and vesicle-free to a branched arbor full of vesicles,
   may be an axon reaching its terminal. Keep tracing it as one cell.

## 3. Record what you found

1. Trace the process as part of its cell, the same whether it is an axon or a dendrite
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)). Its synapses, as halves with their
   links, record its polarity.
2. If your volume has a type for marking an axon, place it where your volume's convention says (example below). A
   type with no key is placed from the Structure Types tab
   ([Place a structure type that has no key](place-a-structure-type-that-has-no-key.md)).
3. Otherwise write it in the cell's notes: which branch is the axon, from which section, and why
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)).
4. Analyses that need axon and dendrite labels infer them later from the synapses on each process
   ([Label axon and dendrite in an exported skeleton](label-axon-and-dendrite-in-a-skeleton.md)). That inference is
   only as good as the synapses you marked and linked.

Example, RC1: it has a point type **axon** (child of Cell, no key) on a few cells. Ganglion cell 5107 has one on
sections 308 to 329; press **F12** (**Go to Location ID**) and enter `785546` to see it.

% check: odata Structures(59898)?$select=ID,TypeID,ParentID
```json
{"ID": 59898, "TypeID": 237, "ParentID": 5107}
```

After a jump (**F12**, **Ctrl+G**), [Where Enter and F3 continue from](../reference/viking/client/shortcuts.md#where-enter-and-f3-continue-from) says what **Enter**, **F3**, a click on empty tissue and **Backspace** do. A synapse half under the process's outline can be hard to click: **Del** over the outline hides it for a while
and deletes nothing; **Insert** over the spot brings it back early.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A process has vesicle clouds and postsynaptic sites | An amacrine cell process, a bipolar cell axon terminal, or two cells traced as one | Follow it to its soma; check at each synapse that both sides stay in one membrane ([Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md)). |
| An even, thin process stops where it meets a wide one | An axon joining a dendrite of another cell at a crossing | Find the membrane between them on each section; split if they were joined ([Split or merge a cell](split-or-merge-a-cell.md)). |
| A process suddenly swells and narrows again | A varicosity on an axon, or a dendrite at a branch point | Step through the sections: a branch point gives two processes; a varicosity gives one ([Trace a varicosity and a rapidly narrowing process](trace-a-varicosity-and-a-rapidly-narrowing-process.md)). |
| A cell seems to have two axons | One is a dendrite with no synapses marked yet, or a branch of the axon | Follow both to the soma or to their first branch; record what you find in the notes (step 3). |
| An exported skeleton labels a dendrite as axon | Presynaptic halves placed on it, or links pointing the wrong way | Check the halves' parents and link directions ([Find synapse halves whose link points the wrong way](find-synapse-halves-whose-link-points-the-wrong-way.md)). |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
