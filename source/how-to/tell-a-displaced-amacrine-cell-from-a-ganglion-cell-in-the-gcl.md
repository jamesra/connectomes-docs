---
page-kind: how-to
sources:
  - "connectomes-docs:source/how-to/recognise-and-trace-an-amacrine-cell.md and trace-a-ganglion-cell-axon-to-the-edge-of-the-volume.md (tracing each class; linked, not repeated)"
  - "connectomes-docs:source/how-to/tell-an-axon-from-a-dendrite-on-a-section.md, choose-the-type-of-a-synapse-without-a-ribbon.md, view-molecular-channels.md, export-cmp-channel-intensities-per-cell.md, measure-soma-size-per-class.md, match-an-unlabelled-cell-to-a-class.md, use-unknown-structure-the-questionable-tag-or-a-note.md (linked, not repeated)"
  - "Viking:AnnotationInterfaces/LocationType.cs (TypeCode 1 is a circle); Viking stores no axon or cell-class field on a structure: the class is the volume's label"
  - "connectomes-docs:source/how-to/bookmarks-and-measuring.md (RC1 scale 2.176 nm per pixel)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(5117) 'yAC SAC': locations on sections 201 to 371, largest circle Locations(69212) on section 366, radius 2656.685 px; children 1 Conventional (34), 78 Postsynapse (35), 1 Gap Junction (28). Structures(5118) 'GC': largest circle Locations(69326) on section 371, radius 4123.548 px; children 0 Conventional, 136 Postsynapse, 3 Gap Junction; checked 2026-12-07)"
  - "PubMed:11784786 (Marc and Jones 2002, J Neurosci 22:413-427: rabbit GCL; ganglion cells are two-thirds to three-quarters of its cells; metabolic signatures tell ganglion from amacrine cells; some ganglion cells are coupled to GABAergic or glycinergic amacrine cells)"
  - "PubMed:22416289 (Masland 2012, Vis Neurosci 29:3-9: amacrine cell types, field sizes and strata)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Mol Vis: RC1 sectioned from the inner nuclear layer to the ganglion cell layer; CMP channels)"
---

# Tell a displaced amacrine cell from a ganglion cell in the GCL

How to decide whether a soma in the {term}`GCL` belongs to a {term}`ganglion cell` or a
{term}`displaced amacrine cell`, from the axon, the synapses on its processes, its molecular signal and its size.

Why it matters: a ganglion cell is an output neuron; a displaced amacrine cell is an inhibitory interneuron whose
processes both receive and release. Calling one the other puts an interneuron among the retina's outputs, or an
output neuron among its inhibitory inputs, in every circuit and class statistic that uses the cell. The two sit side
by side: in the rabbit, ganglion cells are two-thirds to three-quarters of the cells in the GCL, and most of the rest
are displaced amacrine cells ([Marc and Jones 2002](https://doi.org/10.1523/JNEUROSCI.22-02-00413.2002)). A soma in
the GCL is not a ganglion cell until you have checked.

The cues are general to the mammalian retina; species differ in which types are displaced. How a volume labels the
two classes belongs to the volume
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

(displaced-amacrine-cues)=
## The cues, strongest first

| Cue | Ganglion cell | Displaced amacrine cell | How sure |
| --- | --- | --- | --- |
| Axon | One process leaves the soma towards the inner surface and runs into the {term}`NFL` | No such process; every process goes up into the {term}`IPL` | Decides, when the volume shows it |
| Synapses on its IPL processes | Postsynaptic only: it receives ribbons and conventional synapses | Postsynaptic **and** presynaptic: vesicle clouds facing a partner on its own processes | An output synapse decides; no output proves nothing yet |
| Molecular signal ({term}`CMP`), if the volume has it | A metabolic signature without the strong GABA or glycine of amacrine cells | Strong GABA or glycine | Strong evidence; some ganglion cells carry GABA or glycine through gap junctions with amacrine cells |
| Soma size | Small to very large | Usually small to medium | Supports only: the ranges overlap |
| Stratification and field | Any | Often like an amacrine type in the INL, for example the ON starburst | Weak while tracing; used later for the class |

Gap junctions don't separate the two: both classes make them.

The axon and the synapse cues come from the tissue on the sections in front of you. The molecular cue comes from
separate light-microscope sections registered to the TEM sections, so it only exists in volumes built with them.

```{mermaid}
flowchart TB
  accTitle: Ganglion cell or displaced amacrine cell
  accDescr: For a soma in the GCL, first ask whether a process runs into the NFL. Yes means a ganglion cell. No, with the NFL in view, means a displaced amacrine cell. If you can't see, ask whether its processes make output synapses: yes means a displaced amacrine cell. If not yet, ask whether it has a GABA or glycine signal: a strong signal means likely amacrine, note it; no signal or no CMP means undecided, note it and trace on.
  A[Soma in the GCL] --> B{Process into<br/>the NFL?}
  B -- yes --> GC[Ganglion cell]
  B -- "can't see" --> C{Output synapse<br/>on its processes?}
  B -- "no, NFL in view" --> AC[Displaced amacrine]
  C -- yes --> AC
  C -- "not yet" --> D{GABA or glycine<br/>signal?}
  D -- strong --> AC2[Likely amacrine:<br/>note it]
  D -- "none / no CMP" --> U[Undecided:<br/>note it, trace on]
```

## 1. Settle what your volume can show

From the volume's type notes, or from whoever leads its annotation, find out:

- **Whether the volume reaches the NFL.** If it stops in the GCL, the axon leaves the volume near the soma or before
  it can be seen, and the axon cue may be missing.
- **Whether it has molecular channels**, and which molecules they are
  ([View the molecular channels of RC1](view-molecular-channels.md) shows how they look in Viking).
- **The labels** for ganglion cells and amacrine cells, and whether your volume has one for an undecided cell.

## 2. Look for the axon

1. Trace the soma first ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).
2. Step through the soma's sections (**+**, **-**) and look for one process on the side away from the IPL, or from
   the base of a primary dendrite, that thins to an even width with no synapses.
3. Follow it as in
   [Trace a ganglion cell axon to the edge of the volume](trace-a-ganglion-cell-axon-to-the-edge-of-the-volume.md).
   If it runs into the NFL, it is a ganglion cell; you are done.
4. If the volume shows the NFL near this soma and no process goes there, it is a displaced amacrine cell.
5. If the volume ends before you can tell, go on to step 3.

## 3. Look for an output synapse on its processes

1. Trace the primary processes up into the IPL
   ([Recognise and trace an amacrine cell](recognise-and-trace-an-amacrine-cell.md), steps 2 and 3, work for both
   classes).
2. At each contact, decide which side holds the vesicles
   ([Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md)).
3. One clear vesicle cloud in this cell's process, against a partner's membrane, marks it as an amacrine cell. Mark
   the synapse as usual
   ([Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md)).
4. Many postsynaptic sites and no output is not yet a ganglion cell. Some amacrine types release only on the far
   parts of their processes, so a cell traced only near its soma can look like a ganglion cell.

Tell a ribbon from a conventional synapse before you count it: a ribbon in a bipolar terminal facing this process is
an input, not an output ([Trace a dyad or triad](trace-a-dyad-or-triad.md)).

## 4. Check the molecular signal, if the volume has one

1. Show the channels over the soma and compare its GABA and glycine signal with somata you know: an amacrine cell
   in the INL and a ganglion cell with a seen axon
   ([View the molecular channels of RC1](view-molecular-channels.md)).
2. For a number rather than a look, export the channel strengths in each soma and compare
   ([Export molecular (CMP) channel intensities per cell](export-cmp-channel-intensities-per-cell.md)).
3. A strong GABA or glycine signal points to an amacrine cell. It is not proof: ganglion cells coupled by gap
   junctions to amacrine cells pick up their signal
   ([Marc and Jones 2002](https://doi.org/10.1523/JNEUROSCI.22-02-00413.2002)).

## 5. Use soma size as support only

Measure the soma's widest section ([Bookmarks and measuring](bookmarks-and-measuring.md)), or the class
([Measure soma size per class](measure-soma-size-per-class.md)). A very large soma is almost always a ganglion cell.
A small one can be either. A soma cut by the end of the volume looks smaller than it is.

RC1 as an example: RC1 runs from the INL to the GCL and stops there, so most ganglion cell axons leave the volume at
its last section, section 371
([Trace a ganglion cell axon to the edge of the volume](trace-a-ganglion-cell-axon-to-the-edge-of-the-volume.md)).
Cell 5117, labelled `yAC SAC` (a GABA starburst amacrine cell in RC1's labels), has its soma at the bottom of RC1:
its largest circle is on section 366, radius 2656.685 pixels, about 11.6 µm across at 2.176 nm per pixel. Among its
child structures are one presynaptic `Conventional` half, 78 `Postsynapse` halves and one gap junction: a single
output decides it. Cell 5118, labelled `GC`, has its largest circle on section 371, about 17.9 µm across and cut by
the volume's end, with 136 `Postsynapse` halves and no `Conventional` half. The labels and types are RC1's; use your
volume's. Counts grow as annotators trace.

% check: odata Locations(69212)?$select=ID,ParentID,Z,Radius,TypeCode
```json
{"ID": 69212, "ParentID": 5117, "Z": 366, "Radius": 2656.685, "TypeCode": 1}
```

% check: odata Locations(69326)?$select=ID,ParentID,Z,Radius,TypeCode
```json
{"ID": 69326, "ParentID": 5118, "Z": 371, "Radius": 4123.548, "TypeCode": 1}
```

Diameters here use the radius in the section's own mosaic, not volume positions; volume positions on RC1 are stale
at the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

<!-- media wanted: RC1 sections near 366-371 with the soma of cell 5117 and of cell 5118 side by side at the same scale, and one output synapse on a 5117 process; captioned still at 1280 px, made like the structure gallery (media/scripts/structure_gallery.py). -->

## 6. Record what you decided, and on what

1. **Decided:** give the cell your volume's label for the class
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)).
2. **Add one line to the cell's notes** with the cue that decided it, for example "amacrine: output synapse at
   location <number>" or "ganglion cell: axon into the NFL at location <number>". The next reader can check the
   evidence instead of trusting the label.
3. **Not decided:** leave the class out of the label, or use your volume's label for an undecided cell, and write
   in the cell's notes which cues you checked and what each showed
   ([Record a cell's class when it is uncertain](record-a-cells-class-when-the-soma-is-outside-the-volume-or-the-class-is-uncertain.md)).
   `Questionable` (Shift+Q) is a location tag: put it only on the one location that carries the doubt. Never label a
   ganglion cell on the soma alone.
4. Trace on. The class can be settled later from the whole cell, its partners and its molecular signal
   ([Match an unlabelled cell to a class](match-an-unlabelled-cell-to-a-class.md)).

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A process from the soma heads for the inner surface but has a vesicle cloud | A neighbour's process crossing the soma, or an amacrine process | Follow it a few sections; check its membrane joins this soma ([Find where a trace left its cell](find-where-a-trace-left-its-cell.md)). |
| The cell has only postsynaptic halves after many sections | A ganglion cell, or an amacrine cell whose outputs lie farther out | Trace on; don't label it on this alone (step 3). |
| A cell labelled as a ganglion cell has a presynaptic half on its process | The half belongs to a partner, or the cell is a displaced amacrine cell | Check which side holds the vesicles; [Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md), or change the label with a note. |
| A ganglion cell shows a GABA or glycine signal | Coupling to amacrine cells through gap junctions | Look for its axon; keep the class the axon gives. |
| The soma seems small for a ganglion cell | Cut by the end of the volume, or a small ganglion cell type | Check whether the soma reaches the first or last section; don't use size alone. |
| Two somata touch and their processes are hard to assign | Somata in the GCL often lie in contact | Draw each along its own membrane ([Recognise a soma's nucleus and organelles](recognise-a-somas-nucleus-and-organelles.md)). |
