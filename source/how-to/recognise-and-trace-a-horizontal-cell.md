---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (C Annotate Cell with Circle, Shift+C Annotate Cell with Closed Curve, G Annotate Gap Junction, S and Ctrl+S conventional synapse halves, R Annotate Ribbon Synapse, Ctrl+R Annotate Ribbon Post-Synaptic Density with preset tags Bipolar;Ribbon;Glutamate)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; nothing is deleted)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation: F12 and Ctrl+G clear the last edited location; ReturnToLastEditedLocation: Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete removes the location and its links; neighbours are not relinked)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (a position refresh keeps Last Editor)"
  - "connectomes-docs:source/how-to/trace-a-photoreceptor-terminal.md, trace-a-dyad-or-triad.md, trace-a-gap-junction-partner-from-start-to-finish.md, tell-an-axon-from-a-dendrite-on-a-section.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures of type Cell labelled HC, e.g. 144 with the note 'Horizontal Cell'; their locations start on the first sections of the volume; StructureType 268 'horizontal cell' is a Point child of Cell with no structures; checked 2026-12-07)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Mol Vis: RC1 sectioned from the inner nuclear layer to the ganglion cell layer)"
  - "PubMed:6181232 (Dacheux and Raviola 1982, J Neurosci 2:1486-1493: rabbit axonless and axon-bearing horizontal cells; both connect to cones; the axon terminal connects to rods; only axonless cells pass dye to neighbours)"
  - "PubMed:4836060 (Kolb 1974, J Comp Neurol 155:1-14: cat horizontal cell dendrites and axon terminals as lateral elements in cone pedicles and rod spherules)"
  - "PubMed:10939333 (Haverkamp, Grünert and Wässle 2000, Neuron 27:85-95: lateral elements and desmosome-like junctions under the cone pedicle)"
---

# Recognise and trace a horizontal cell

How to recognise a {term}`horizontal cell` on a section, tell its dendrites from its axon terminal, and trace both to
the {term}`lateral element`s they form at photoreceptor terminals.

Why it matters: horizontal cells are the interneurons of the outer retina. They collect from many photoreceptors and
feed back onto them, which shapes the surround of every bipolar cell's receptive field. In most mammals one cell has
two separate parts: dendrites that contact cones, and a thin axon that ends far away in an axon terminal that contacts
rods. Traced as two cells, or with the axon terminal joined to the wrong soma, the rod and cone pathways get mixed at
their first synapse.

The anatomy here is general to mammalian retina; species differ in how many types there are and which have an axon.
How a volume labels horizontal cells, and which types it uses for their contacts, belong to the volume
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

(horizontal-cell-what-you-see)=
## What you see in the tissue

Horizontal cell somata lie in a row at the outer edge of the {term}`INL`, next to the {term}`OPL`. Their processes
run sideways in the OPL, parallel to the layers, for long distances.
[Webvision](https://www.webvision.pitt.edu/) explains the anatomy.

| Part | Where | How it looks on a section |
| --- | --- | --- |
| Soma | Outermost row of the INL | Large and flattened along the layer, with a pale nucleus; wider than the bipolar cell somata below it |
| Dendrites | OPL, round the soma | Several thick primary dendrites that branch and thin; their tips rise into cone {term}`pedicle`s |
| Axon | OPL, from the soma or a primary dendrite | One thin, even process with few branches, running a long way; easy to lose where it is thinnest |
| Axon terminal | OPL, far from the soma | A wide, branched arbor at the axon's end; its tips rise into rod {term}`spherule`s |
| Lateral elements | Inside photoreceptor terminals | The two processes either side of a ribbon, in the invagination ([Trace a photoreceptor terminal](trace-a-photoreceptor-terminal.md)) |

What sets a horizontal cell apart from its neighbours in the OPL:

- **Direction:** horizontal cell processes run sideways along the OPL. Bipolar cell dendrites rise from the INL
  towards the photoreceptors and stay narrow.
- **Position at the ribbon:** inside a photoreceptor terminal, horizontal cell tips are the lateral elements, either
  side of the ribbon and close to it. Bipolar dendrites are the central elements, deeper in the pocket.
- **Coupling:** neighbouring horizontal cells of one type are often joined by gap junctions. Where axon terminals
  couple, they do so with other axon terminals, in a network separate from the dendrites'.
- **Two types in many mammals:** in rabbit, for example, an axonless type and an axon-bearing type both contact cones,
  and the axon terminal of the axon-bearing type contacts rods
  ([Dacheux and Raviola 1982](https://doi.org/10.1523/JNEUROSCI.02-10-01486.1982)). In cat, both the dendrites and the
  axon terminals end as lateral elements ([Kolb 1974](https://doi.org/10.1002/cne.901550102)).

How a horizontal cell's axon looks next to its dendrites, on one section: see
[Tell an axon from a dendrite on a section](tell-an-axon-from-a-dendrite-on-a-section.md).

RC1 as an example: RC1 begins in the inner nuclear layer
([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)), so it has horizontal cell somata at its
top but not their contacts in the OPL. Its horizontal cells are structures of type Cell with the label `HC`, for
example cell 144, whose locations start on the first sections. RC1 also has an unused point type called
**horizontal cell**; its cells do not use it.

% check: odata Structures(144)?$select=ID,TypeID,Label
```json
{"ID": 144, "TypeID": 1, "Label": "HC"}
```

<!-- media wanted: a horizontal cell soma in the outer INL, with a primary dendrite and the thin axon leaving it, and a cone pedicle with two lateral elements; only from a volume listed in reference/example-volumes.md that reaches the OPL, so none until one is added. -->

## 1. Settle what your volume records

From the volume's type notes, or from whoever leads its annotation, find out:

- **The label** for horizontal cells, and whether types are told apart (for example, axonless and axon-bearing).
- **Whether the axon terminal is traced** as part of its cell, or started as its own structure until the axon joins
  it. A terminal whose soma is out of the volume has no other choice.
- **Which types mark the contacts:** the lateral element's postsynaptic half, gap junctions between horizontal cells,
  and any conventional synapse or desmosome-like junction under the pedicle.

## 2. Trace the soma and dendrites

1. Make one structure of the volume's cell type for the horizontal cell, with its label
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).
2. Draw the soma on each section, along its own membrane. It is flat and wide, so an outline (**Shift+C**,
   **Annotate Cell with Closed Curve**) fits it better than a circle (**C**)
   ([Recognise a soma's nucleus and organelles](recognise-a-somas-nucleus-and-organelles.md)).
3. Follow each primary dendrite out of the soma. Dendrites run along the section for long stretches; use outlines
   where they do ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)).
4. Link all branches at each branch point.
5. Follow each dendrite tip up into its photoreceptor terminal. Where the tip ends as a lateral element, mark it
   (step 4).

## 3. Find and follow the axon

1. Look for one process, thinner than the dendrites and even in width, that leaves the soma or a primary dendrite and
   does not branch near it. That is the axon. An axonless cell has none; don't force one.
2. Follow it section by section. It is thin and runs mostly within the section, so zoom in to full resolution and
   draw its outline where it runs sideways
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
3. Where it widens and branches far from the soma, that is the axon terminal. Keep tracing it as the same cell, linked
   to the axon, and follow its tips into the rod spherules.
4. Where the axon leaves the volume, or you lose it, mark the end with the volume's end marks
   ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)). If you meet an axon terminal first and
   cannot reach its soma, trace it as its own cell with a note; it can be merged when the axon is found
   ([Split or merge a cell](split-or-merge-a-cell.md)).

## 4. Mark the lateral elements and other contacts

1. **At a ribbon:** the photoreceptor's ribbon is the presynaptic half; the horizontal cell tip gets a postsynaptic
   half on its membrane facing the ribbon, with the horizontal cell as parent, linked from the ribbon. Follow
   [Trace a photoreceptor terminal](trace-a-photoreceptor-terminal.md), step 3, and
   [Trace a dyad or triad](trace-a-dyad-or-triad.md) for the keys. **Ctrl+R** presets the tags `Bipolar`, `Ribbon`
   and `Glutamate`; check them against your volume's convention
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)).
2. **Gap junctions** between horizontal cells: mark both halves and one link
   ([Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md)).
   Dendrites and axon terminals couple in separate networks, so before you keep a gap junction between a dendrite
   and an axon terminal, follow both back to their cells.
3. **Conventional synapses:** mark one only where you see a vesicle cloud and a thickened membrane on the other side
   ([Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md)).
4. **Desmosome-like junctions** under a cone pedicle: only with the type your volume chooses; if it has none, write
   what you saw in the cell's notes ([Trace a photoreceptor terminal](trace-a-photoreceptor-terminal.md), step 4).

## 5. Fix a mistake

1. **A location that must go:** right double-click it and choose **Delete**. Deleting removes the location's links,
   and Viking does not link its neighbours to each other, so link the locations on either side by hand.
2. **Can't reach a dendrite under a soma or pedicle outline:** point at the outline and press **Del**. It hides for a
   while, it is not deleted; **Insert** over the spot brings it back early
   ([Hide and show structure types](hide-and-show-structure-types.md)).
3. **Axon terminal joined to the wrong soma,** or a neighbour's dendrite joined in at a crossing: split it
   ([Split or merge a cell](split-or-merge-a-cell.md)).
4. **Someone else's trace:** ask its tracer first
   ([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md)).
   **Last Editor** is who saved each location last; a position refresh keeps it, but a remap of a section sets it to
   the operator who ran the move. To find who traced it,
   [read the cell's history](read-a-cells-history-who-changed-what-and-when.md).

Horizontal cells are wide, so you often jump with **F12** or **Ctrl+G** to another part of the cell. After the jump,
**Enter** places nothing until you place or drag a location: the jump clears the location Viking continues from.
**Backspace** returns to the location you placed last in this session and keeps it.

Dendritic field size and axon length span many sections and use volume positions; check they are current before you
measure ([Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md)).
On RC1 they are stale at the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A process in a photoreceptor pocket was traced as a bipolar dendrite, but it runs sideways out of the pocket | It is a lateral element of a horizontal cell | Follow it out; give the postsynaptic half to the horizontal cell (step 4). |
| An axon terminal has no soma | The axon leaves the volume, or was lost where it is thinnest | Search along the axon's direction at full zoom; otherwise trace the terminal as its own cell with a note (step 3). |
| One horizontal cell has two somata | Two cells joined at a dendrite crossing or a gap junction | Find the membrane between them and split (step 5). |
| A gap junction joins a dendrite to an axon terminal | The terminal or dendrite belongs to another cell than you thought | Follow both back to their somata before you keep it (step 4). |
| A lateral element's half has the tag `Bipolar` | **Ctrl+R** preset it | Check the tags against your volume's convention (step 4). |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
| The cell is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand (step 5). |
