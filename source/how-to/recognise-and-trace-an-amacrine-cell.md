---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (C Annotate Cell with Circle, Shift+C Annotate Cell with Closed Curve, S Annotate Conventional Synapse, Ctrl+S Annotate Conventional Post-Synaptic Density with preset tag Conventional, G Annotate Gap Junction, R Annotate Ribbon Synapse, Ctrl+R Annotate Ribbon Post-Synaptic Density with preset tags Bipolar;Ribbon;Glutamate)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; nothing is deleted)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation: F12 and Ctrl+G clear the last edited location; ReturnToLastEditedLocation: Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete removes the location and its links; neighbours are not relinked; _AddTerminalOffEdgeMenus)"
  - "Viking:AnnotationInterfaces/LocationType.cs; Viking stores no axon, dendrite or field-size field on a location or structure"
  - "connectomes-docs:source/how-to/tell-an-axon-from-a-dendrite-on-a-section.md, choose-the-type-of-a-synapse-without-a-ribbon.md, trace-a-dyad-or-triad.md, find-reciprocal-and-serial-motifs.md, recognise-and-trace-a-horizontal-cell.md (linked, not repeated)"
  - "connectomes-docs:source/how-to/check-how-truncation-at-the-top-and-bottom-of-the-volume-biases-per-cell-measures.md (RC1 sections 1 to 371, INL to GCL)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures of type Cell labelled GAC and yAC; Structures(223) 'GAC Aii' with children of types Conventional 34, Postsynapse 35 and Gap Junction 28; checked 2026-12-07)"
  - "PubMed:9620701 (MacNeil and Masland 1998, Neuron 20:971-982: rabbit amacrine cells: four known types and at least 22 others of very different field size and stratification)"
  - "PubMed:22416289 (Masland 2012, Vis Neurosci 29:3-9: narrow-field and wide-field amacrine cells, their sizes, strata and tasks)"
  - "PubMed:4382694 (Dowling and Boycott 1966, Proc R Soc Lond B 166:80-111: amacrine processes at bipolar dyads, reciprocal and serial synapses)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Mol Vis: RC1 sectioned from the inner nuclear layer to the ganglion cell layer; GABA and glycine CMP signals)"
---

# Recognise and trace an amacrine cell

How to recognise an {term}`amacrine cell` on a section, follow its processes through the {term}`IPL`, and mark its
synapses, which it both receives and makes along the same processes.

Why it matters: amacrine cells are the inhibitory interneurons of the inner retina. Most release GABA or glycine onto
bipolar cell terminals, ganglion cell dendrites and other amacrine cells, and so shape what each ganglion cell reports
to the brain. There are many types, which differ in field size and depth more than any other retinal class
([MacNeil and Masland 1998](https://doi.org/10.1016/s0896-6273(00)80478-x)). Most have no axon: inputs and outputs sit
side by side on one process. A synapse marked on the wrong side, or a link pointing the wrong way, turns an inhibitory
output into an input and reverses that part of the circuit.

The anatomy here is general to the mammalian retina; species differ in which types they have. How a volume labels
amacrine cells, and which structure types it uses for their contacts, belong to the volume
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

(amacrine-cell-what-you-see)=
## What you see in the tissue

[Webvision](https://www.webvision.pitt.edu/) explains the anatomy.

| Part | Where | How it looks on a section |
| --- | --- | --- |
| Soma | Inner row of the {term}`INL`, next to the IPL; some types are displaced to the {term}`GCL` | Round, often with more cytoplasm round the nucleus than the bipolar cell somata above it |
| Primary process | From the side of the soma facing the IPL | One process, or a few, that leaves the soma and enters the IPL |
| Processes in the IPL | Along the IPL, at one depth or across several | Branch, swell and narrow; swellings often hold vesicles |
| Output synapse | On a process, anywhere along it | A cloud of small vesicles against the membrane, with a thin density on the partner's side and no ribbon ([Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md)) |
| Input from a bipolar cell | On a process facing a bipolar terminal | A ribbon in the bipolar terminal; the amacrine process is one of the partners of the dyad ([Trace a dyad or triad](trace-a-dyad-or-triad.md)) |
| Input from another amacrine cell | On a process | The other cell's vesicle cloud faces it |
| Gap junction | Some types, on processes or the soma | A short, straight, very dark contact with no vesicles |

What sets an amacrine process apart in the IPL:

- **No ribbons.** A process with ribbons is a bipolar cell terminal.
- **Vesicles and postsynaptic sites on one process.** A bipolar terminal also receives amacrine synapses, but it has
  ribbons; a ganglion cell dendrite has postsynaptic sites and no vesicle clouds. Why most amacrine processes are
  neither axon nor dendrite: {ref}`Tell an axon from a dendrite on a section <axon-dendrite-cues>`.
- **No process leaves for the optic fibre layer.** A soma in the GCL whose processes stay in the IPL is a displaced
  amacrine cell; a ganglion cell also has an axon that runs into the {term}`NFL`
  ([Trace a ganglion cell axon to the edge of the volume](trace-a-ganglion-cell-axon-to-the-edge-of-the-volume.md)).

(amacrine-cell-synapses)=
### Where its synapses sit

- **Inputs and outputs are mixed.** One stretch of process can receive a ribbon from a bipolar terminal and, a
  short way along, release onto another cell. In some types outputs gather on the far parts of the processes and
  inputs nearer the soma; don't assume either until you have marked several.
- **Reciprocal synapses.** At a bipolar terminal, the amacrine process that receives the ribbon often releases back
  onto the same terminal close by ([Dowling and Boycott 1966](https://doi.org/10.1098/rspb.1966.0086)). These are two
  synapses with opposite directions: two pairs of halves and two links.
- **Serial synapses.** One amacrine process releases onto another, which releases onto a third cell.
- **Targets:** bipolar cell terminals, ganglion cell dendrites and other amacrine cells. Finding these motifs
  afterwards: [Find reciprocal and serial motifs](find-reciprocal-and-serial-motifs.md).

(amacrine-cell-field-size)=
### Wide-field and narrow-field

Amacrine cells span a range of field sizes. Two broad groups help while tracing
([Masland 2012](https://doi.org/10.1017/s0952523811000344)):

| | Narrow-field | Wide-field |
| --- | --- | --- |
| Field | Processes stay within about a hundred micrometres of the soma | Processes run hundreds of micrometres or more |
| Depth | Often cross several IPL strata | Often stay in one or two strata |
| Transmitter | Most glycine | Most GABA |
| In a volume | Often fits whole: every end can be a real **Terminal** | Usually leaves the volume: expect many **Off Edge** ends |
| Tracing | Many short branches; varicosities | Long, thin processes along the IPL; some types have long axon-like processes |

These are tendencies, not rules. The class of a cell is decided later from its whole shape, depth, partners and
molecular signal ([Match an unlabelled cell to a class](match-an-unlabelled-cell-to-a-class.md)); while tracing, trace
what is there.

RC1 as an example: RC1 runs from the INL to the GCL, so it holds the whole depth of the IPL
([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)). It labels many amacrine cells after
their {term}`CMP` signal, such as `GAC` (glycine) and `yAC` (GABA); those labels are RC1's, not a rule. Cell 223,
labelled `GAC Aii`, has presynaptic Conventional halves, Postsynapse halves and gap junctions on its processes. Find it by its
number ([Find a cell](find-a-cell.md)).

% check: odata Structures(223)?$select=ID,TypeID,Label
```json
{"ID": 223, "TypeID": 1, "Label": "GAC Aii"}
```

<!-- media wanted: an amacrine cell process in the IPL of RC1 that receives a ribbon from a bipolar terminal and releases back onto it a short way along, tissue and annotated pair; captioned still at 1280 px, made like the structure gallery (media/scripts/structure_gallery.py). -->

## 1. Settle what your volume records

From the volume's type notes, or from whoever leads its annotation, find out:

- **The label** for amacrine cells, and whether it records the transmitter or a type.
- **Which types mark each contact:** the presynaptic and postsynaptic halves of a conventional synapse, the
  postsynaptic half at a ribbon, and gap junctions
  ([Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md)).
- **Whether IPL borders are marked,** so the depth of each process can be read later
  ([Place boundary markers for a layer](place-boundary-markers-for-a-layer.md)).

## 2. Trace the soma and primary process

1. Make one structure of the volume's cell type, with its label if known
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).
2. Draw the soma on each section along its own membrane: a circle (**C**) where it is round, an outline (**Shift+C**)
   where it is not ([Recognise a soma's nucleus and organelles](recognise-a-somas-nucleus-and-organelles.md)).
3. Find the primary process where it leaves the soma towards the IPL, and follow it in.

## 3. Follow each process through the IPL

1. Follow the process section by section. Where it branches, link all branches at the branch point; where it runs
   along the section, draw an outline
   ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)).
2. Size circles to the membrane at swellings and thin stretches
   ([Trace a varicosity and a rapidly narrowing process](trace-a-varicosity-and-a-rapidly-narrowing-process.md)).
   Thin amacrine processes are easy to lose between swellings: zoom to full resolution
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
3. Where a process touches a neighbour along a long stretch, check the membrane between them on each section; two
   amacrine processes running together are easy to join by mistake
   ([Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md)).
4. Mark each end as you reach it ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)). A wide-field cell leaves
   the volume on many branches ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)).

## 4. Mark its synapses

At each contact, decide first which side has the vesicles
([Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md)).

1. **Output** (the vesicles are in the amacrine process): the presynaptic half on the amacrine process (**S**,
   **Annotate Conventional Synapse**), the postsynaptic half on the partner (**Ctrl+S**), linked from the presynaptic
   half ([Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md)).
2. **Input from a bipolar cell** (a ribbon in the partner): the ribbon is the bipolar cell's presynaptic half
   (**R**); the amacrine process gets a postsynaptic half (**Ctrl+R**), linked from the ribbon
   ([Trace a dyad or triad](trace-a-dyad-or-triad.md)). **Ctrl+R** presets the tags `Bipolar`, `Ribbon` and
   `Glutamate`; check them against your volume's convention
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)).
3. **Input from another amacrine cell:** as an output, the other way round: the presynaptic half on the other cell,
   the postsynaptic half on yours.
4. **Reciprocal synapse:** mark the input and the output separately, each with its own halves and link. Don't make
   one link do for both.
5. **Gap junction:** both halves and one link
   ([Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md)).
6. A partner that has no cell yet: leave the half unlinked with a note, or start the partner
   ([Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md)).

## 5. Fix a mistake

1. **A location that must go:** right double-click it and choose **Delete**. Delete removes the location's links and
   does not link its neighbours to each other, so link the locations on either side by hand.
2. **Can't reach a small half under a process outline:** point at the outline and press **Del**. It hides for a
   while; nothing is deleted. **Insert** over the spot brings it back early
   ([Hide and show structure types](hide-and-show-structure-types.md)).
3. **A half on the wrong side or the wrong cell:**
   [Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md);
   link directions: [Find synapse halves whose link points the wrong way](find-synapse-halves-whose-link-points-the-wrong-way.md).
4. **Two cells joined at a crossing:** [Split or merge a cell](split-or-merge-a-cell.md).

A wide-field cell takes many jumps with **F12** or **Ctrl+G**. After a jump, **Enter** places nothing until you place
or drag a location: the jump clears the location Viking continues from. **Backspace** returns to the location you
placed last in this session and keeps it.

Field size, IPL depth and the distances between synapses use volume positions; check they are current before you
measure ([Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md)).
On RC1 they are stale at the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A process has a ribbon | It is a bipolar cell terminal, not an amacrine process | Follow it back; split if it was joined to the amacrine cell (step 5). |
| A process has postsynaptic sites only, over many sections | A ganglion cell dendrite, or an amacrine stretch whose outputs lie farther out | Follow it on; if it reaches a soma with an axon into the NFL, it is a ganglion cell. |
| An exported network shows the amacrine cell driving a bipolar cell that drives it, with one link | A reciprocal pair marked as one synapse | Mark the two synapses separately (step 4). |
| An amacrine cell's output points into it | The link runs from the postsynaptic half | Fix the direction ([Find synapse halves whose link points the wrong way](find-synapse-halves-whose-link-points-the-wrong-way.md)). |
| A postsynaptic half on an amacrine process has the tag `Bipolar` | **Ctrl+R** preset it | Check the tags against your volume's convention (step 4). |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
| The cell is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand (step 5). |
