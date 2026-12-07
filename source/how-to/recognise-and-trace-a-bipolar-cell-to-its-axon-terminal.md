---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (C Annotate Cell with Circle, Shift+C Annotate Cell with Closed Curve, R Annotate Ribbon Synapse, Ctrl+R Annotate Ribbon Post-Synaptic Density with preset tags Bipolar;Ribbon;Glutamate, S and Ctrl+S conventional synapse halves, G Annotate Gap Junction)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Shift+Plus steps ten sections)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; nothing is deleted; GoToLocation: F12 and Ctrl+G clear the last edited location; ReturnToLastEditedLocation: Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "connectomes-docs:source/how-to/trace-a-photoreceptor-terminal.md, trace-a-dyad-or-triad.md, trace-a-synapse-that-spans-several-sections.md, mark-ribbon-clusters-and-loops.md, choose-the-type-of-a-synapse-without-a-ribbon.md, trace-a-process-through-a-bundle-of-same-size-neighbours.md, tell-an-axon-from-a-dendrite-on-a-section.md, place-cells-by-depth-in-the-retina.md, recognise-and-trace-an-amacrine-cell.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(180) Label CBb6 and Structures(172) Label CBa2, both type Cell; their children of types Ribbon Synapse, Postsynapse, BC Conventional Synapse and Gap Junction; their locations start on section 1; checked 2026-12-07)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Mol Vis: RC1 sectioned from the inner nuclear layer to the ganglion cell layer)"
  - "PubMed:25158357 (Euler, Haverkamp, Schubert and Baden 2014, Nat Rev Neurosci 15:507-519: bipolar cells relay all photoreceptor signals to the inner retina; at least 13 types)"
  - "PubMed:959847 (Famiglietti and Kolb 1976, Science 194:193-195: cone bipolar terminals in sublamina a carry OFF, in sublamina b ON)"
  - "PubMed:19605625 (Hoshi, Liu, Massey and Mills 2009, J Neurosci 29:8875-8883: some rabbit ON cone bipolar axons make ribbon synapses as they pass through the OFF layers)"
  - "PubMed:4382694 (Dowling and Boycott 1966, Proc R Soc Lond B 166:80-111: dyads at bipolar ribbons and reciprocal amacrine synapses)"
---

# Recognise and trace a bipolar cell to its axon terminal

How to recognise a {term}`bipolar cell` on a section and trace it from its dendrites in the {term}`OPL`, through its
soma in the {term}`INL` and its axon, to its {term}`axon terminal` in the {term}`IPL`, with the ribbons it releases
from and the synapses it receives back.

Why it matters: bipolar cells carry every signal from the photoreceptors to the inner retina, and each type passes on
a different version of it ([Euler et al. 2014](https://doi.org/10.1038/nrn3783)). Whether a cone bipolar cell is ON
or OFF is read from the depth of its axon terminal in the IPL: OFF terminals branch in the outer part, ON terminals
in the inner part ([Famiglietti and Kolb 1976](https://doi.org/10.1126/science.959847)). A terminal joined to the
wrong axon, or an axon that slips onto a neighbour on its way down, gives the cell another cell's partners and can
move it into the other pathway.

The anatomy here is general to the mammalian retina; species differ in how many types there are. How a volume labels
bipolar cells, and which structure types it uses for their contacts, belong to the volume
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

(bipolar-cell-what-you-see)=
## What you see in the tissue

A bipolar cell runs across the layers, from the OPL down to the IPL, not along them.
[Webvision](https://www.webvision.pitt.edu/) explains the anatomy.

| Part | Where | How it looks on a section |
| --- | --- | --- |
| Dendrites | OPL | A few thin processes that rise from the soma to the photoreceptor terminals. Rod and ON cone bipolar tips end deep in the pocket under the ribbon (the {term}`central element`s); OFF cone bipolar tips mostly touch the flat base of a cone {term}`pedicle` ([Trace a photoreceptor terminal](trace-a-photoreceptor-terminal.md)) |
| Soma | Middle rows of the INL | Small and oval, longer across the layers than along them; the nucleus fills most of it, with a thin rim of cytoplasm |
| Axon | From the soma's inner end, down through the INL into the IPL | One process of even width, running straight across the layers, with few or no branches until the terminal |
| Axon terminal | IPL, at one depth for each type | Branched and swollen, full of small round vesicles, with ribbons at the membrane |
| Ribbon | At the terminal's membrane | A dark bar ringed by vesicles, facing two processes across the cleft (a {term}`dyad`) ([Recognise structures in the tissue](../explanation/recognise-structures.md)) |
| Input back onto the terminal | On the terminal, often next to a ribbon | Another cell's vesicle cloud, with no ribbon, facing a thickened stretch of the terminal's membrane: mostly amacrine cell synapses, many of them {term}`reciprocal synapse`s ([Dowling and Boycott 1966](https://doi.org/10.1098/rspb.1966.0086)) |
| Gap junction | On the terminal or axon, in some types | A short, straight, very dark contact with no vesicles |

What sets a bipolar cell apart from its neighbours:

- **Ribbons in the IPL.** In the IPL only bipolar cell terminals have ribbons. An amacrine cell process has vesicles
  but no ribbon ([Recognise and trace an amacrine cell](recognise-and-trace-an-amacrine-cell.md)).
- **Direction.** The axon runs straight across the layers. Horizontal cell processes run sideways in the OPL, and
  amacrine processes run along the IPL.
- **One axon, one terminal.** No process leaves for the {term}`NFL`; a ganglion cell has one
  ([Trace a ganglion cell axon to the edge of the volume](trace-a-ganglion-cell-axon-to-the-edge-of-the-volume.md)).
- **The terminal also receives.** Postsynaptic sites on a terminal do not make it a dendrite
  ({ref}`Tell an axon from a dendrite on a section <axon-dendrite-cues>`).
- **Ribbons on the way down.** Some ON cone bipolar axons make a few ribbon synapses as they pass through the OFF
  part of the IPL, before their terminal ([Hoshi et al. 2009](https://doi.org/10.1523/JNEUROSCI.0912-09.2009)). A
  ribbon on the axon does not mark where the terminal is.

RC1 as an example: RC1 begins in the inner nuclear layer
([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)), so its bipolar cells have their somata
and axon terminals in the volume but not their dendrites in the OPL. Its labels say the pathway: `CBa` for OFF cone
bipolar cells, `CBb` for ON cone bipolar cells, `RodBC` for rod bipolar cells, followed by a type number, such as
cell 180 (`CBb6`) and cell 172 (`CBa2`). Those labels are RC1's, not a rule
([Which labels to trust](../explanation/which-labels-to-trust.md)). Find either by its number
([Find a cell](find-a-cell.md)).

% check: odata Structures(180)?$select=ID,TypeID,Label
```json
{"ID": 180, "TypeID": 1, "Label": "CBb6"}
```

% check: odata Structures(172)?$select=ID,TypeID,Label
```json
{"ID": 172, "TypeID": 1, "Label": "CBa2"}
```

<!-- media wanted: one RC1 bipolar cell from soma to axon terminal as a 3D render (render-a-cell-in-3d.md) with the INL-IPL and IPL-GCL boundary surfaces, next to a section through its terminal with a ribbon, its two partners and an amacrine synapse back onto it; captioned still at 1280 px, made like the structure gallery (media/scripts/structure_gallery.py). -->

## 1. Settle what your volume records

From the volume's type notes, or from whoever leads its annotation, find out:

- **The label** for bipolar cells, and whether it records the pathway (ON, OFF, rod) and the type.
- **Which types mark each contact:** the ribbon (presynaptic), the partner's postsynaptic half at a ribbon, an
  amacrine synapse onto the terminal (both halves), and gap junctions. Some volumes have a type of their own for a
  bipolar cell output with no ribbon; RC1, for example, has **BC Conventional Synapse**
  ([Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md)).
- **Whether the IPL borders are marked,** so the terminal's depth can be read later
  ([Place boundary markers for a layer](place-boundary-markers-for-a-layer.md)).

## 2. Trace the dendrites and soma

1. Make one structure of the volume's cell type, with its label if known
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).
2. Draw the soma on each section along its own membrane: a circle (**C**) where it is round, an outline (**Shift+C**)
   where it is not ([Recognise a soma's nucleus and organelles](recognise-a-somas-nucleus-and-organelles.md)).
   Bipolar somata lie packed together in the INL; check the membrane between neighbours on each section.
3. If the volume holds the OPL, follow each dendrite up from the soma to its photoreceptor terminal. At a ribbon, the
   photoreceptor gets the presynaptic half and the bipolar dendrite the postsynaptic half
   ([Trace a photoreceptor terminal](trace-a-photoreceptor-terminal.md), steps 3 and 5). Where the dendrite ends on
   the flat base of a pedicle, mark the contact with the type your volume chooses.
4. If the volume starts below the OPL, mark the dendrites' ends at the volume's top with the volume's end mark
   ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)).

## 3. Follow the axon down

1. Find the axon where it leaves the soma's inner end, towards the IPL.
2. Step one section at a time (**+** or **-**) and place one location on each. Never **Shift+Plus** here: **Enter**
   after it makes one link across all ten sections, past every place where the trace could have slipped.
3. Bipolar axons run down side by side with others of the same size. Keep yours by its position among its neighbours
   and by landmarks ([Trace a process through a bundle of same-size neighbours](trace-a-process-through-a-bundle-of-same-size-neighbours.md)).
4. Where another process meets yours, decide on the adjacent sections whether it is a branch or a process passing by
   ([Tell a crossing or touching process from a branch](tell-a-crossing-or-touching-process-from-a-branch.md)).
5. If you see a ribbon on the axon before it branches, mark it (step 5) and trace on: the terminal is where the axon
   branches, not where the first ribbon is.

## 4. Trace the axon terminal

1. Where the axon widens and branches at one depth, you are in the terminal. Link all branches at each
   {term}`branch point`; where a branch runs along the section, step along it between two sections
   ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)).
2. Size each circle to the membrane at swellings and between them
   ([Trace a varicosity and a rapidly narrowing process](trace-a-varicosity-and-a-rapidly-narrowing-process.md)).
3. Mark each end as you reach it: **Terminal** where the tip is visible, **Off Edge** where it leaves the volume
   ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)).
4. Terminals of neighbouring cells of one type sit side by side at the same depth. Where two terminals touch, check
   the membrane between them on every section; joined terminals give one cell another's ribbons
   ([Find two cells traced through one profile](find-two-cells-traced-through-one-profile.md)).

## 5. Mark the ribbons and their partners

1. **Each ribbon at the membrane:** the presynaptic half on the bipolar terminal (**R**, **Annotate Ribbon
   Synapse**), drawn along the membrane under the ribbon.
2. **Each partner across the cleft:** a postsynaptic half on the partner's cell (**Ctrl+R**, **Annotate Ribbon
   Post-Synaptic Density**), linked from the ribbon. A dyad has two partners and two links
   ([Trace a dyad or triad](trace-a-dyad-or-triad.md)). **Ctrl+R** presets the tags `Bipolar`, `Ribbon` and
   `Glutamate`; check them against your volume's convention
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)).
3. **A ribbon over several sections:** carry both halves from section to section
   ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)).
4. **Ribbon material away from the membrane:** it is not a release site; see
   [Mark ribbon material that is not a synapse](mark-ribbon-clusters-and-loops.md).
5. **A partner with no cell yet:** leave its half unlinked with a note, or start the partner
   ([Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md)).

## 6. Mark the input the terminal gets back

1. **An amacrine synapse onto the terminal** (the vesicles are in the other process, no ribbon): the presynaptic half
   on the amacrine cell (**S**), the postsynaptic half on the bipolar terminal (**Ctrl+S**), linked from the
   presynaptic half ([Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md)).
2. **Reciprocal synapse:** an amacrine process that receives from a ribbon and releases back onto the same terminal
   close by has two synapses: the ribbon's link to it (step 5) and its own synapse back, with its own halves and link.
   Don't make one link do for both.
3. **Gap junction:** both halves and one link
   ([Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md)).
4. **An output with vesicles and no ribbon:** mark it with the type your volume chooses
   ([Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md)).

## 7. Read the terminal's depth

The pathway and type are decided from the whole traced terminal, not from one section.

1. With the IPL borders marked, measure the depth of the cell's ribbons and cable
   ([Place cells by depth in the retina](place-cells-by-depth-in-the-retina.md),
   [Measure a cell's stratification profile](measure-a-cells-stratification-profile.md)).
2. Compare with the classes the volume already has
   ([Match an unlabelled cell to a class](match-an-unlabelled-cell-to-a-class.md)).

Depths use volume positions; check they are current before you measure
([Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md)).
On RC1 they are stale at the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## 8. Fix a mistake

1. **A location that must go:** right double-click it and choose **Delete**. Delete removes the location's links and
   does not link its neighbours to each other, so link the locations on either side by hand.
2. **Can't reach a ribbon half under the terminal's outline:** point at the outline and press **Del**. It hides for
   a while; nothing is deleted. **Insert** over the spot brings it back early
   ([Hide and show structure types](hide-and-show-structure-types.md)).
3. **A neighbour's axon or terminal joined in:** split the cell at the first wrong link
   ([Split or merge a cell](split-or-merge-a-cell.md)).
4. **A half on the wrong cell or with its link the wrong way:**
   [Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md),
   [Find synapse halves whose link points the wrong way](find-synapse-halves-whose-link-points-the-wrong-way.md).

After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump clears
the location Viking continues from. **Backspace** returns to the location you edited last in this session and keeps
it.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| The cell has ribbons at two depths far apart | A neighbour's terminal was joined in, or the axon has ribbons on its way down | Follow both to the axon. If both belong, keep them (section 3); if not, split (step 8). |
| An IPL process with ribbons runs sideways and joins no axon | A terminal branch whose axon was not found yet, or a terminal whose cell lies outside the volume | Follow it to its axon; otherwise trace it as its own cell with a note. |
| The axon reaches the IPL as two profiles | A branch, or another axon running beside it | [Tell a crossing or touching process from a branch](tell-a-crossing-or-touching-process-from-a-branch.md). |
| A postsynaptic half on the bipolar terminal has the tag `Bipolar` | **Ctrl+R** preset it, or a ribbon's partner half was put on the wrong cell | Check which side has the ribbon; check the tags against your volume's convention (step 5). |
| An exported network shows the bipolar cell and an amacrine cell joined by one link only, where the tissue shows a reciprocal pair | The synapse back was not marked | Mark it with its own halves and link (step 6). |
| A long link line crosses the IPL | **Enter** after **Shift+Plus**, or after tracing another branch | Delete the link and place one location on each section (step 3). |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
| The cell is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand (step 8). |
