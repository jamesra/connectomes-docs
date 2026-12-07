---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (GoToLocation: F12 and Ctrl+G clear the last edited location; ReturnToLastEditedLocation: Backspace keeps it when this session has an edit)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete removes the location and its links; neighbours are not relinked)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (Sync: Username kept when only the volume shape changes, so a position refresh keeps Last Editor)"
  - "connectomes-docs:source/how-to/check-your-cells-after-a-section-was-rebuilt-or-remapped.md (a remap saves moved locations under the operator's name)"
  - "connectomes-docs:source/how-to/tell-glial-from-neuronal-profiles-by-their-contents.md, trace-a-cell-wrapped-by-glia.md, mark-contacts-that-carry-no-signal.md (glial cues, outlines with holes, contact types; linked, not repeated)"
  - "connectomes-docs:source/how-to/measure-soma-volume-and-how-much-circles-inflate-it.md (microglial somata and circles; linked)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures of type Cell labelled uG and uG?; 5016 and 18999 traced mostly with outlines; Locations(331544) of 18999 on section 306; child structure types of each; checked 2026-12-07)"
  - "Papers:24016532.pdf (Marc et al. 2013, Prog Retin Eye Res: microglia in RC1, cell 5016)"
  - "Peters A, Palay SL, Webster HdeF (1991) The Fine Structure of the Nervous System, 3rd ed., Oxford University Press (microglia: small dense nucleus with clumped chromatin, long ER cisternae, lysosomes and inclusions, thin branched processes)"
---

# Recognise microglia and trace their processes

How to tell a microglial cell from neurons and from other glia on a section, trace its soma and processes, and mark
what its processes touch.

Why it matters: microglia are the resident immune cells of the central nervous system. Their fine processes reach
between neurons and touch synapses, so a microglial process is easy to trace by mistake as part of a neuron, which
joins two cells into one and adds contacts that carry no signal. Microglia are sparse and their processes are thin,
so each one missed or misread changes the count. Their shape and contents also change with injury and disease, which
makes them worth tracing in their own right.

The cues below are general to central nervous system tissue in TEM. How dark each kind of cytoplasm and nucleus looks
depends on fixation and staining, so learn them on a known microglial cell in your own volume. Which structure type
and label a volume uses for microglia belongs to the volume
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)); RC1 is
used below only as an example.

(microglia-what-you-see)=
## What you see in the tissue

No one cue decides; two or three together usually do. Zoom in to full resolution first
([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).

| Cue | Microglia | Other glia (astrocytes, Müller cells, oligodendrocytes) | Neurons |
| --- | --- | --- | --- |
| Nucleus | Small, often long or bean-shaped, with dense chromatin in clumps under the nuclear envelope: usually the darkest nucleus nearby | Astrocytes and Müller cells: paler, more even; oligodendrocytes: round and dark, in dark cytoplasm | Larger and paler in most classes, with a nucleolus |
| Cytoplasm round the nucleus | A thin rim | Astrocytes and Müller cells: filaments, glycogen | Varies by class; often a wide rim with many organelles |
| Organelles | Long, narrow cisternae of rough endoplasmic reticulum; lysosomes, dense inclusions, lipid droplets and vacuoles with engulfed material | Astrocytes and Müller cells: glycogen and loose bundles of filaments; oligodendrocytes: many microtubules | Mitochondria common; microtubules in parallel in processes |
| Processes | Thin, irregular and branching, often with small swellings and fine tips; few or no filaments or glycogen | Astrocytes and Müller cells: flat sheets and wedges that fit round neighbours | Round or oval in cross-section, keeping their size over several sections |
| Contacts | Touch synapses and neurons, with no vesicle cloud and no density | Adherens-like contacts with neurons; gap junctions with other glia | Synapses and gap junctions |
| Where | Scattered, each cell covering its own patch; in the retina, mostly in the plexiform layers and the ganglion cell layer | Throughout | By layer and class |

Activated microglia, near damage, have larger somata, fewer and thicker processes, and more inclusions.

Example, RC1: microglia are type Cell, labelled `uG`, and `uG?` where the annotator was unsure. Microglial cell 18999
is traced with outlines; press **F12** and enter `331544` to see it on section 306. Microglial cell 5016 has two
nuclei ([Marc et al. 2013](https://pubmed.ncbi.nlm.nih.gov/24016532/)).

% check: odata Locations(331544)?$select=ID,ParentID,Z
```json
{"ID": 331544, "ParentID": 18999, "Z": 306}
```

<!-- media wanted: RC1 pair (tissue / annotated) of microglial cell 18999 on section 306 (location 331544): the dark clumped nucleus, the thin rim of cytoplasm, an inclusion and a fine process between neurons labelled; captioned still at 1280 px, made like the structure gallery. -->

## 1. Decide it is a microglial cell

1. Start from the soma if you can: it decides more surely than any process. Look for the small dark nucleus with
   clumped chromatin and the thin rim of cytoplasm.
2. Step up and down with **+** and **-** through the soma. A microglial soma is small and irregular, and processes
   leave it in several directions.
3. Starting from a process instead: follow it back to a soma before you decide. A thin process with no vesicle cloud
   and no glycogen or filaments, ending in fine tips, is a candidate.
4. If your volume has molecular channels, compare with a known glial cell on the nearest section that has them
   ([View molecular channels](view-molecular-channels.md)).
5. Still unsure: give the cell the volume's label with a question mark, or tag a location Questionable, and say why
   in the notes ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).

## 2. Trace the soma

1. Make one structure of the volume's cell type for the cell, with the label your volume uses for microglia
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)).
2. Draw the soma with an outline along its membrane, not a circle: the soma is irregular, and a circle that covers
   it reaches into the neighbours ([Draw outlines](draw-outlines-pen-and-segmentation.md);
   [Measure soma volume and how much circles inflate it](measure-soma-volume-and-how-much-circles-inflate-it.md)).
3. A cell with two nuclei is still one cell; note it in the cell's notes.

## 3. Trace the processes

1. Follow each process from the soma through the sections, one location per section, linked section to section
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).
2. **Circle** where the process is round; **outline** where it is flat, cut at a slant, or squeezed between
   neighbours. Keep the shape on the microglial membrane only.
3. Processes branch often. At each branch point, link all the branches and follow each one
   ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)).
4. Processes narrow to fine tips and swell along the way. Resize each circle to the profile on that section
   ([Trace a varicosity and a rapidly narrowing process](trace-a-varicosity-and-a-rapidly-narrowing-process.md)).
5. Where a tip becomes too thin to follow, mark the end and why
   ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)).
6. Where a process wraps a neuron, draw it as an outline with the neuron as a hole
   ([Trace a cell wrapped by glia](trace-a-cell-wrapped-by-glia.md)).

## 4. Mark what the processes touch

1. A microglial process touching a synapse or a neuron carries no signal. Mark it, if your project records such
   contacts, with the volume's types for glia beside a synapse
   ([Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md)). Never place a synapse or gap
   junction half on a microglial cell.
2. Engulfed material inside a microglial cell (debris, membrane fragments, what looks like vesicles) belongs to the
   microglial cell. Don't trace it as a neuron's process or mark it as a neuron's organelle. If your volume marks
   inclusions, use its organelle types as children of the microglial cell
   ([Mark organelles and markers](mark-organelles-and-markers.md)).

## 5. Check a volume's microglia for wrong children

This read-only script lists each cell with a given label and the types of its child structures. A synapse half or
a presynaptic type in the list is a contact to check. Set `volume` and `label` to your volume's; RC1 and `uG` are the
example (`startswith` also finds `uG?`).

% check: run
```python
import json
import urllib.parse
import urllib.request

volume = "https://websvc.codepharm.net/RC1"
label = "uG"  # the label your volume gives microglia


def get(path):
    url = volume + "/OData/" + urllib.parse.quote(path, safe="/?$=&(),'")
    with urllib.request.urlopen(url, timeout=120) as response:
        return json.load(response)["value"]


types = {t["ID"]: t["Name"].strip() for t in get("StructureTypes?$select=ID,Name")}
cells = get(f"Structures?$filter=startswith(Label,'{label}')&$select=ID,Label")
for cell in sorted(cells, key=lambda c: c["ID"]):
    children = get(f"Structures?$filter=ParentID eq {cell['ID']}&$select=TypeID")
    names = sorted({types.get(c["TypeID"], str(c["TypeID"])) for c in children})
    print(cell["ID"], cell["Label"].strip(), ", ".join(names) or "-")
```

One line per cell: ID, label, and its child types (`-` for none). Organelle and glial contact types are expected; a
synapse type means either the cell is not a microglial cell, or the half sits on the wrong cell
([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)).

## 6. Fix a trace that ran into a microglial process

If a neuron's trace ran into a microglial process, or a microglial cell's trace ran into a neuron:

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

To continue a process far away, you often jump with **F12** or **Ctrl+G**. After the jump, **Enter** places nothing
until you place or drag a location: the jump clears the location Viking continues from. **Backspace** goes back to
the location you edited last in this session and keeps it.

Distances along a microglial process, or from it to a synapse on another section, use volume positions; check they
are current first
([Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md)).
On RC1 they are stale at the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A neuron's trace becomes thin, tortuous and branches often, with dark inclusions | It ran into a microglial process | Step 6. |
| A small dark nucleus, and you can't tell microglia from an oligodendrocyte | Both have dark nuclei | Look at the cytoplasm: thin rim with long ER cisternae and inclusions (microglia), or dark cytoplasm with many microtubules round processes that make myelin (oligodendrocyte). |
| A thin process beside a vessel, and you can't tell microglia from a pericyte | Both lie near capillaries | A pericyte is inside the vessel's basal lamina ([Trace blood vessels and the cells beside them](trace-blood-vessels-and-the-cells-beside-them.md)). |
| The script lists a synapse type on a microglial cell | A synapse half on the wrong cell, or a cell given the wrong label | Check the half and the cell (step 5). |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace** to return to your last edit. |
| The cell is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand (step 6). |
