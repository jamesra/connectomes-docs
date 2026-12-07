---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (R Annotate Ribbon Synapse, S Annotate Conventional Synapse, Ctrl+S Annotate Conventional Post-Synaptic Density with preset tag Conventional, Ctrl+R Annotate Ribbon Post-Synaptic Density with preset tags Bipolar;Ribbon;Glutamate, Shift+Q Toggle Questionable Tag)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; nothing is deleted; GoToLocation: F12 and Ctrl+G clear the last edited location; Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "connectomes-docs:source/how-to/recognise-and-trace-a-bipolar-cell-to-its-axon-terminal.md, recognise-and-trace-an-amacrine-cell.md, tell-a-ribbon-synapse-from-a-ribbon-cut-obliquely-across-sections.md, mark-ribbon-clusters-and-loops.md, choose-the-type-of-a-synapse-without-a-ribbon.md, trace-a-dyad-or-triad.md, trace-a-varicosity-and-a-rapidly-narrowing-process.md, tell-an-axon-from-a-dendrite-on-a-section.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(2610) Label GAC Aii; Structures(2627) type Conventional on 2610, Locations on sections 96 to 99, Locations(36783) on 97, linked to Postsynapse 40395 on Structures(8485) Label CBa1; Structures(6060) Ribbon Synapse on cell 180, Locations(466091) on 250; checked 2026-12-07)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Mol Vis: amacrine intervaricosity neurites can be under 100 nm across)"
  - "PubMed:4382694 (Dowling and Boycott 1966, Proc R Soc Lond B 166:80-111: ribbons in bipolar terminals; amacrine processes make conventional synapses; dyads and reciprocal synapses)"
  - "PubMed:1460111 (Strettoi, Raviola and Dacheux 1992, J Comp Neurol 325:152-168: AII amacrine lobular appendages in the outer IPL make chemical synapses onto cone bipolar axon terminals)"
---

# Tell an amacrine varicosity from a bipolar cell terminal in the IPL

How to decide whether a swollen, vesicle-filled profile in the {term}`IPL` is a {term}`bipolar cell` {term}`axon
terminal` or a {term}`varicosity` of an {term}`amacrine cell`, before you link it to a cell or mark its synapses.

Why it matters: both profiles are full of small clear vesicles, both make chemical synapses, and both receive them.
They carry opposite signs: a bipolar terminal releases glutamate onto its partners, most amacrine varicosities release
GABA or glycine. A varicosity joined to a bipolar cell gives that cell inhibitory outputs it doesn't have; a bipolar
terminal joined to an amacrine cell gives it ribbons and turns its excitatory partners into inhibitory ones. Every
network export and every class comparison built on the two cells carries the error.

This page is about the decision. Tracing each cell is in
[Recognise and trace a bipolar cell to its axon terminal](recognise-and-trace-a-bipolar-cell-to-its-axon-terminal.md)
and [Recognise and trace an amacrine cell](recognise-and-trace-an-amacrine-cell.md); sizing circles on a swelling is in
[Trace a varicosity and a rapidly narrowing process](trace-a-varicosity-and-a-rapidly-narrowing-process.md). The cues
are general to the mammalian retina; RC1 appears only as an example. How your volume labels the two classes and which
structure types it uses for their contacts belong to the volume
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

(varicosity-or-terminal-cues)=
## The cues

| Cue | Bipolar cell terminal | Amacrine varicosity | Does it decide? |
| --- | --- | --- | --- |
| Ribbons | One or more dark bars at the membrane, ringed by vesicles, on some sections of the swelling | None on any section | Yes, once you have stepped through every section of the swelling. One section without a ribbon decides nothing |
| Its side of a ribbon synapse | Holds the ribbon | Across the cleft from a ribbon, as one partner of a {term}`dyad` | Yes, for that contact ([Trace a dyad or triad](trace-a-dyad-or-triad.md)) |
| Synapses it makes without a ribbon | A few, in some types | Every synapse it makes | No: a vesicle cluster at a membrane with no ribbon is found on both ([Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md)) |
| Synapses it receives | Amacrine synapses, often next to a ribbon ({term}`reciprocal synapse`) | Ribbon input from bipolar cells and synapses from other amacrine cells | No: both receive |
| Vesicles | Fill most of the terminal | Often gathered in the swelling, near its release sites | A tendency only |
| What it is attached to | Part of a branched terminal at one depth, joined to one axon that runs straight across the layers from the {term}`INL` | One of a string of swellings on a thin process that runs along the IPL; the stretch between swellings can be under 100 nm across ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)) | Yes, when you follow it far enough to see |
| Gap junctions | In some types | In some types | No |

Ribbons decide because in the IPL only bipolar cells have them; amacrine cells make only ribbonless synapses
([Dowling and Boycott 1966](https://doi.org/10.1098/rspb.1966.0086)). The other cues only shift the odds, and a few
amacrine cells make large swellings packed with vesicles that sit against bipolar terminals. The AII amacrine
cell's lobular appendages in the outer IPL are the best-known example: they are amacrine varicosities whose main
targets are cone bipolar terminals ([Strettoi et al. 1992](https://doi.org/10.1002/cne.903250203)). Two vesicle-filled
profiles side by side are therefore not two bipolar terminals until each shows a ribbon.

<!-- media wanted: a strip of adjacent sections from a volume listed in reference/example-volumes.md through one amacrine varicosity pressed against a bipolar terminal: the terminal's ribbon on some sections, the varicosity's vesicle cluster and no ribbon on any, the thin process leaving the varicosity; yellow ticks at the same place on every section; captioned stills at 1280 px, made like media/scripts/synapse_or_artifact_figures.py. -->

## 1. Read every section of the swelling

1. Zoom to full resolution and hold **Space** to hide the annotations while you look
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
2. Step one section at a time (**+**, **-**) from the first section where the swelling shows to one past the last.
   Never **Shift+Plus** here: it jumps over the sections where a ribbon may be.
3. On each section look for a ribbon at the membrane. A ribbon cut at a slant may float in the cytoplasm or lie flat
   as a grey patch ([Tell a ribbon synapse from a ribbon cut obliquely across sections](tell-a-ribbon-synapse-from-a-ribbon-cut-obliquely-across-sections.md)).
   Ribbon material away from the membrane on every section still counts as a ribbon for this decision
   ([Mark ribbon material that is not a synapse](mark-ribbon-clusters-and-loops.md)).
4. At each contact note which side holds the vesicles or the ribbon. A profile that only ever sits across the cleft
   from a ribbon is a partner, not the terminal.

A ribbon on any section settles it: a bipolar terminal. No ribbon on any section makes an amacrine varicosity
likely; go to step 2 to confirm it.

## 2. Follow the profile to what it hangs from

1. Follow the profile out of the swelling on both sides, section by section, until you see where it goes.
2. **A thin process running along the IPL** with more swellings on it: an amacrine process. Thin stretches between
   swellings are easy to lose; zoom in
   ([Trace a varicosity and a rapidly narrowing process](trace-a-varicosity-and-a-rapidly-narrowing-process.md)).
3. **A thick branch that joins other branches at one depth and leads to one axon rising towards the INL:** a bipolar
   terminal, even if this swelling has no ribbon.
4. Where another process meets yours, decide on the adjacent sections whether it is a branch or a process passing by
   before you follow it ([Tell a crossing or touching process from a branch](tell-a-crossing-or-touching-process-from-a-branch.md)).

Which way a process runs, and why amacrine processes are neither axon nor dendrite:
{ref}`Tell an axon from a dendrite on a section <axon-dendrite-cues>`.

## 3. Record what you found

- **A bipolar terminal:** trace it as part of its bipolar cell; mark each ribbon (**R**) and its partners
  (**Ctrl+R**) ([Recognise and trace a bipolar cell to its axon terminal](recognise-and-trace-a-bipolar-cell-to-its-axon-terminal.md), step 5).
  **Ctrl+R** presets the tags `Bipolar`, `Ribbon` and `Glutamate`; check them against your volume's convention.
- **An amacrine varicosity:** trace it as part of its amacrine cell; mark its outputs with your volume's
  conventional synapse type (**S** and **Ctrl+S** in many volumes), and its ribbon inputs as postsynaptic halves
  linked from the bipolar cell's ribbon
  ([Recognise and trace an amacrine cell](recognise-and-trace-an-amacrine-cell.md), step 4).
- **Not decided:** trace the profile as its own structure, unlinked to either cell, press **Shift+Q** over it (the
  Questionable tag), and write in its notes the sections you read and what you saw
  ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). Linking it to a cell
  on a guess is the costly mistake; a separate piece is easy to join later.

RC1 as an example: conventional synapse 2627 of AII amacrine cell 2610 (`GAC Aii`) releases onto cell 8485
(`CBa1`, an OFF cone bipolar cell) on sections 96 to 99, in the outer IPL where AII lobular appendages sit. Press
**F12** and enter `36783` (section 97) and step through 96 to 99: look for the ribbons on the bipolar side and their
absence on the amacrine side. Compare with ribbon 6060 of cell 180 (`CBb6`): **F12**, `466091`, section 250. Those
labels and types are RC1's, not a rule ([Which labels to trust](../explanation/which-labels-to-trust.md)).

% check: odata Locations(36783)?$select=ID,ParentID,Z
```json
{"ID": 36783, "ParentID": 2627, "Z": 97}
```

% check: odata Structures(8485)?$select=ID,TypeID,Label
```json
{"ID": 8485, "TypeID": 1, "Label": "CBa1"}
```

Compare depths and distances in Viking, not from exported volume positions, unless they are current; on RC1 they are
stale at the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## 4. Fix a profile on the wrong cell

1. **A varicosity traced into a bipolar cell, or a terminal into an amacrine cell:** split the cell at the first wrong
   link ([Split or merge a cell](split-or-merge-a-cell.md)), then join the piece to its own cell.
2. **Synapses on the moved piece:** their halves move with it, but check each one's type and link direction. An
   amacrine output marked as a ribbon, or a ribbon partner marked as the ribbon, must be replaced
   ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md),
   [Find synapse halves whose link points the wrong way](find-synapse-halves-whose-link-points-the-wrong-way.md)).
3. **A location that must go:** right double-click it and choose **Delete**. Delete removes the location's links and
   does not link its neighbours to each other, so link the locations on either side by hand.
4. **Can't reach a small half under the swelling's outline:** point at the outline and press **Del**. It hides for a
   while; nothing is deleted. **Insert** over the spot brings it back early.

After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump clears
the location Viking continues from. **Backspace** returns to the location you edited last in this session and keeps
it.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A bipolar cell has an output with no ribbon on any section, on a swelling joined by a thin process | An amacrine varicosity joined to the bipolar cell | Follow the thin process (step 2); split if it leads away (step 4). |
| An amacrine cell has a ribbon synapse | A bipolar terminal joined to the amacrine cell, or a ribbon partner half placed as the ribbon | Read every section (step 1); split, or replace the half (step 4). |
| Two vesicle-filled profiles touch, both traced as bipolar terminals | One is an amacrine varicosity pressed against the terminal | Look for a ribbon in each (step 1). |
| A swelling has no ribbon on the sections you read, but it lies on a bipolar cell's branched terminal | Not every swelling of a terminal holds a ribbon | Keep it on the bipolar cell (step 2, item 3). |
| A ribbon half sits on a profile that only faces ribbons from across the cleft | The partner was given the ribbon | Replace it with a postsynaptic half linked from the ribbon (step 4). |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
| The cell is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand (step 4). |
