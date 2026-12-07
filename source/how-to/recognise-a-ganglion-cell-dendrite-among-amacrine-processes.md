---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (S Annotate Conventional Synapse, Ctrl+S Annotate Conventional Post-Synaptic Density with preset tag Conventional, Ctrl+R Annotate Ribbon Post-Synaptic Density with preset tags Bipolar;Ribbon;Glutamate, Shift+Q Toggle Questionable Tag)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; nothing is deleted; GoToLocation: F12 and Ctrl+G clear the last edited location; Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "Viking:AnnotationInterfaces/LocationType.cs; Viking stores no axon, dendrite or cell-class field on a structure: the class is the volume's label"
  - "connectomes-docs:source/how-to/recognise-and-trace-an-amacrine-cell.md, tell-an-axon-from-a-dendrite-on-a-section.md, tell-a-displaced-amacrine-cell-from-a-ganglion-cell-in-the-gcl.md, trace-a-ganglion-cell-axon-to-the-edge-of-the-volume.md, tell-an-amacrine-varicosity-from-a-bipolar-cell-terminal-in-the-ipl.md, tell-a-crossing-or-touching-process-from-a-branch.md, trace-a-dyad-or-triad.md, view-molecular-channels.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(5150) Label 'GC', children 125 Postsynapse (35), 13 Gap Junction (28), 2 Adherens (85), 2 Conventional (34): 131207 on section 132 and 131208 on section 129, one location each, unlinked; Postsynapse 5172 on 5150, sections 128 to 134, Locations(70251) on 132, linked from Conventional 1304 on cell 514 'GAC Aii'; checked 2026-12-07)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Mol Vis: certain OFF ganglion cell dendrites, e.g. cell 5150, collect numerous large AII amacrine synapses; Fig. 18: a ganglion cell dendrite apposed over many sections to an amacrine process with no synapse)"
  - "PubMed:4382694 (Dowling and Boycott 1966, Proc R Soc Lond B 166:80-111: ganglion cell dendrites are postsynaptic to bipolar ribbons, as one partner of a dyad, and to amacrine processes; amacrine processes are both pre- and postsynaptic)"
  - "PubMed:11784786 (Marc and Jones 2002, J Neurosci 22:413-427: some ganglion cells are coupled to GABAergic or glycinergic amacrine cells and carry their signal)"
  - "Peters A, Palay SL, Webster HdeF (1991) The Fine Structure of the Nervous System, 3rd ed., Oxford University Press (dendrites: microtubules, gradual taper, ribosomes near the soma, postsynaptic sites)"
---

# Recognise a ganglion cell dendrite among amacrine processes

How to tell a {term}`ganglion cell` dendrite from an {term}`amacrine cell` process in the {term}`IPL`, from the side of
its synapses, the absence of vesicle clouds, its width, and where it leads, before you link it to a cell.

Why it matters: a ganglion cell dendrite only receives; an amacrine process receives and releases. Joining a stretch
of amacrine process to a ganglion cell gives the retina's output neuron inhibitory outputs it doesn't have, and
joining a ganglion cell dendrite to an amacrine cell hides inputs to an output neuron among an interneuron's. In the
IPL the two run side by side, often touching for many sections without any synapse between them
([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/), Fig. 18).

This page is about telling the two apart on a process in the IPL. Deciding at a soma in the {term}`GCL` is in
[Tell a displaced amacrine cell from a ganglion cell in the GCL](tell-a-displaced-amacrine-cell-from-a-ganglion-cell-in-the-gcl.md);
the axon is in [Trace a ganglion cell axon to the edge of the volume](trace-a-ganglion-cell-axon-to-the-edge-of-the-volume.md);
amacrine processes are in [Recognise and trace an amacrine cell](recognise-and-trace-an-amacrine-cell.md). The cues
are general to the mammalian retina; RC1 appears only as an example. How your volume labels the two classes belongs
to the volume ([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

(ganglion-dendrite-cues)=
## The cues

| Cue | Ganglion cell dendrite | Amacrine process | Does it decide? |
| --- | --- | --- | --- |
| Its side of each synapse | Postsynaptic only: it faces ribbons in bipolar terminals and vesicle clouds in amacrine processes | Both: it faces ribbons and vesicle clouds, and has vesicle clouds of its own facing other cells | One output decides: amacrine. Inputs only shift the odds |
| Vesicle clouds in it | None | At its release sites, often in swellings | Yes, when the cloud faces a partner's density |
| At a ribbon {term}`dyad` | One partner; never releases back onto the terminal | Often the partner that releases back onto the terminal close by ({term}`reciprocal synapse`) | A release back decides: amacrine |
| Width | Wide near the soma, tapering slowly and evenly; smooth outline | Often thin, beaded with {term}`varicosity` swellings, narrowing fast between them | Supports only: some amacrine types are thick, some ganglion cell types fine |
| Contents | {term}`Microtubule`s along it; mitochondria; ribosomes near the soma | Vesicles in swellings; microtubules in thicker stretches | Supports only |
| Where it leads | Down to a soma in the GCL that has an axon into the {term}`NFL` | Up to a soma in the {term}`INL`, or to a displaced amacrine soma in the GCL with no axon | Yes, when you reach the soma |
| Molecular signal ({term}`CMP`), if the volume has it | Little GABA or glycine | Strong GABA or glycine in most types | Strong support; some ganglion cells carry amacrine signals through gap junctions ([Marc and Jones 2002](https://doi.org/10.1523/JNEUROSCI.22-02-00413.2002)) |
| Gap junctions | In some types | In some types | No |

The synapse cue comes from the classic picture of the IPL: ganglion cell dendrites receive from bipolar ribbons and
amacrine processes and make no synapses of their own, while amacrine processes do both
([Dowling and Boycott 1966](https://doi.org/10.1098/rspb.1966.0086)). How width and contents differ between axons and
dendrites in general: {ref}`Tell an axon from a dendrite on a section <axon-dendrite-cues>`.

<!-- media wanted: a strip of adjacent sections from a volume listed in reference/example-volumes.md where a ganglion cell dendrite runs beside an amacrine process: the dendrite smooth and wider with postsynaptic densities only, the amacrine process beaded with a vesicle cloud facing a partner; yellow ticks at the same place on every section; captioned stills at 1280 px, made like media/scripts/synapse_or_artifact_figures.py. -->

## 1. Read the synapses along a stretch

1. Zoom to full resolution and hold **Space** to hide the annotations while you look
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
2. Step one section at a time (**+**, **-**) along the process for as many sections as it takes to pass several
   contacts. Never **Shift+Plus** while you read: it jumps over the sections where a vesicle cloud shows.
3. At each contact decide which side holds the vesicles or the ribbon
   ([Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md)).
   A vesicle cluster seen from above on a flat-cut contact counts too
   ([Tell a synapse or gap junction cut flat from a membrane cut at a slant](tell-a-synapse-or-gap-junction-cut-flat-from-a-membrane-cut-at-a-slant.md)).
4. **One vesicle cloud in your process, facing a partner's density:** an amacrine process. Stop here.
5. **Only inputs:** likely a ganglion cell dendrite, but not yet proof. Some amacrine types receive along the inner
   part of their processes and release only farther out, so a short stretch with inputs only proves little. Go on to
   step 2.

## 2. Look at width and swellings

1. Compare the process's width over the sections you read. A smooth, slowly tapering process that is wider than its
   neighbours points to a ganglion cell dendrite; a string of swellings joined by thin stretches points to an amacrine
   process ([Trace a varicosity and a rapidly narrowing process](trace-a-varicosity-and-a-rapidly-narrowing-process.md)).
2. A swollen profile full of vesicles is not a ganglion cell dendrite. Decide whether it is an amacrine varicosity or
   a bipolar terminal ([Tell an amacrine varicosity from a bipolar cell terminal in the IPL](tell-an-amacrine-varicosity-from-a-bipolar-cell-terminal-in-the-ipl.md)).
3. Width only shifts the odds. Don't decide from it alone.

## 3. Follow it to the soma

1. Follow the process towards the thicker end, section by section. Where another process meets yours, decide whether
   it is a branch or one passing by before you follow it
   ([Tell a crossing or touching process from a branch](tell-a-crossing-or-touching-process-from-a-branch.md)).
2. **It descends into the GCL to a soma with an axon:** a ganglion cell. Check the axon as in
   [Trace a ganglion cell axon to the edge of the volume](trace-a-ganglion-cell-axon-to-the-edge-of-the-volume.md).
3. **It rises to a soma in the INL:** an amacrine cell (bipolar cells, the other INL neurons in the IPL, have ribbons).
4. **It reaches a soma in the GCL with no axon seen:** decide at the soma
   ([Tell a displaced amacrine cell from a ganglion cell in the GCL](tell-a-displaced-amacrine-cell-from-a-ganglion-cell-in-the-gcl.md)).
5. **It leaves the volume first:** decide from steps 1 and 2 and, if the volume has molecular channels, from its
   signal on a wide stretch ([View the molecular channels of RC1](view-molecular-channels.md) shows how they look).
   Say how sure you are in the notes.

## 4. Record what you found

- **A ganglion cell dendrite:** trace it as part of its cell. Mark each input as a postsynaptic half linked from the
  sender's half: from a ribbon with your volume's ribbon partner type (**Ctrl+R** in many volumes; it presets the tags
  `Bipolar`, `Ribbon` and `Glutamate`; check them against your volume's convention), from an amacrine output with
  its partner type (**Ctrl+S** in many volumes) ([Trace a dyad or triad](trace-a-dyad-or-triad.md),
  [Trace a cell and its connections](trace-a-cell-and-its-connections.md)). Never give a ganglion cell dendrite a
  presynaptic half.
- **An amacrine process:** trace it as part of its amacrine cell and mark its outputs and inputs
  ([Recognise and trace an amacrine cell](recognise-and-trace-an-amacrine-cell.md), step 4).
- **Not decided, cell not reached:** trace the stretch as its own structure, unlinked to either cell, press
  **Shift+Q** over it (the Questionable tag), and write in its notes the sections you read and what you saw
  ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). A separate piece is
  easy to join later; a wrong join is not.

RC1 as an example: cell 5150 (`GC`) is an OFF ganglion cell whose dendrites collect many large synapses from AII
amacrine cells ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)). Its Postsynapse 5172
receives Conventional 1304 of AII amacrine cell 514 (`GAC Aii`) over sections 128 to 134: press **F12**, enter
`70251` (section 132), and compare the two processes on each section. Among the cell's child structures are
inputs, gap junctions and adherens, and also two `Conventional` halves, 131207 and 131208, unlinked, one section each
(132 and 129). Presynaptic halves on a ganglion cell are what step 1 tells you to check before you count them as
outputs. Those labels and types are RC1's, not a rule
([Which labels to trust](../explanation/which-labels-to-trust.md)).

% check: odata Locations(70251)?$select=ID,ParentID,Z
```json
{"ID": 70251, "ParentID": 5172, "Z": 132}
```

% check: odata Structures(5150)?$select=ID,TypeID,Label
```json
{"ID": 5150, "TypeID": 1, "Label": "GC"}
```

Compare depths and distances in Viking, not from exported volume positions, unless they are current; on RC1 they are
stale at the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## 5. Fix a process on the wrong cell

1. **An amacrine stretch traced into a ganglion cell, or the reverse:** split the cell at the first wrong link
   ([Split or merge a cell](split-or-merge-a-cell.md)), then join the piece to its own cell.
2. **A presynaptic half on a ganglion cell:** read the contact again (step 1). If the ganglion cell is the receiving
   side, replace the half with a postsynaptic one and link it from the sender
   ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md);
   [Find synapse halves whose link points the wrong way](find-synapse-halves-whose-link-points-the-wrong-way.md)).
   If it is someone else's annotation, see
   [Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md).
3. **A location that must go:** right double-click it and choose **Delete**. Delete removes the location's links and
   does not link its neighbours to each other; link the locations on either side by hand.
4. **A small half hidden under the dendrite's outline:** point at the outline and press **Del**. It hides for a
   while; nothing is deleted. **Insert** over the spot brings it back early.

After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump clears
the location Viking continues from. **Backspace** returns to the location you edited last in this session and keeps
it. **Enter** after **Shift+Plus** makes one link across all ten sections; step one section at a time while you
place locations.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A ganglion cell has a presynaptic half on a dendrite | An amacrine process joined to it, or a receiving half given a sending type | Read the contact (step 1); split or replace (step 5). |
| An amacrine cell has a long smooth process with inputs only, leading down to the GCL | A ganglion cell dendrite joined at a crossing | Follow it to its soma (step 3); split if it leads to another cell. |
| A process has inputs only for many sections, then a vesicle cloud | An amacrine process that releases farther out | Keep it on the amacrine cell (step 1, item 5). |
| Two processes touch for many sections with no synapse | Neighbours that only touch | Don't link them; keep each on its own cell. |
| A long link line crosses the view | **Enter** after **Shift+Plus** | Delete the link and place the locations one section at a time. |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
| The cell is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand (step 5). |
