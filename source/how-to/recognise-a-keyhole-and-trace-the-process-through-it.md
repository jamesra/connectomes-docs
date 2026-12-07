---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (G Annotate Gap Junction, C Annotate Cell with Circle, Shift+C Annotate Cell with Closed Curve, U Annotate Unknown Structure, Shift+Q Toggle Questionable Tag)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs (StructureLinkRefusal: children of one parent may always link, so two gap junction halves on one cell can be linked; a link between two halves of the same type is two-way)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; nothing is deleted; GoToLocation: F12 and Ctrl+G clear the last edited location; Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "Viking-Net4.8:.cursor/rules/cell-boundaries-never-overlap.mdc (outlines of two cells never overlap on a section; existing outlines win)"
  - "connectomes-docs:source/how-to/trace-a-gap-junction-partner-from-start-to-finish.md, trace-a-cell-wrapped-by-glia.md, trace-a-varicosity-and-a-rapidly-narrowing-process.md, tell-a-crossing-or-touching-process-from-a-branch.md, recognise-and-trace-a-bipolar-cell-to-its-axon-terminal.md, tell-an-oblique-gap-junction-from-an-adherens-junction.md, judge-a-small-structure-zoom-contrast-and-adjacent-sections.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(5729) Label CBb4w, Notes mark a keyhole near section 268; Gap Junction 64474 linked to Gap Junction 64473, both on cell 5729, sections 265 to 267, Locations(828194) on 267; AC 112727, one location per section 267 to 274, radius growing from about 24 to 100 px, child Conventional 112728, Locations(1173035) on 267; Structures(6162) Label CBb4, keyhole in its Notes, self gap junction 120749/120750 on section 268; no RC1 structure type for a keyhole; checked 2026-12-07)"
  - "Papers:24016532.pdf (Marc et al. 2013, Prog Retin Eye Res 37:141-162, section 3.11.4, Fig. 17D and 18D: keyholes, a cone bipolar terminal tendril that curls back and makes a gap junction with its own terminal, trapping an amacrine process 30 to 60 nm across; no empty keyholes found; AII amacrine cells never form them)"
  - "Papers:32332119.pdf (Sigulinsky et al. 2020, J Neurosci 40:4483-4511: self gap junctions between sister branches of one cell; frequent in CBb4 and CBb4w)"
---

# Recognise a keyhole and trace the process through it

How to recognise a {term}`keyhole`, where a {term}`bipolar cell` terminal closes round a thin amacrine process with a
gap junction to itself, and how to annotate the self-contact and carry the trapped process through it.

Why it matters: the process in a keyhole can be as thin as 30 to 60 nm, completely ringed by bipolar cell membrane,
and it is the link between two swellings of a beaded {term}`amacrine cell` process
([Marc et al. 2013](https://doi.org/10.1016/j.preteyeres.2013.08.002), section 3.11.4). Lose it and the amacrine
cell stops at the keyhole, so every synapse beyond it lands on a fragment or on no cell. Read the ring as part of the
bipolar cell and the amacrine profile gets swallowed into it; read the gap junction as one to another cell and the
bipolar cell gains a coupling partner it does not have.

This page is about the decision and the annotation at one keyhole. Gap junctions in general are in
[Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md); the bipolar
terminal is in [Recognise and trace a bipolar cell to its axon terminal](recognise-and-trace-a-bipolar-cell-to-its-axon-terminal.md).
The cues are general; RC1 appears only as an example. Whether your volume has a type or a tag for keyholes belongs to
the volume ([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

(keyhole-what-you-see)=
## What a keyhole looks like

Marc et al. (2013) describe keyholes on rabbit cone bipolar cells: a small tendril at the edge of a terminal lobe curls
back and makes a gap junction with its own terminal, closing a tunnel of bipolar cell membrane round a fine amacrine
process. They found no empty keyhole, and none on AII amacrine cells, which also couple to their own kind. Whether
keyholes do anything is not known. Gap junctions between branches of one bipolar cell are common in some types
({term}`self gap junction`s, [Sigulinsky et al. 2020](https://pubmed.ncbi.nlm.nih.gov/32332119/)); a keyhole is the
case where the loop traps a process.

| Section | What you see |
| --- | --- |
| Through the closed ring | A small round profile, light and often under 60 nm across, fully ringed by the bipolar terminal's membrane. On one side of the ring, two stretches of the same cell's membrane meet in a short, straight, dark contact with no vesicles: the gap junction. |
| Through the tendril | The ring is open: a thin arm of the terminal curves round the small profile but does not reach the terminal yet. |
| Beyond the ring | The small profile is outside the terminal and widens, within a few sections, into a swelling with vesicles: an amacrine {term}`varicosity`. |

| Cue | Keyhole | Look-alike |
| --- | --- | --- |
| The small profile in the ring | Continues on the sections on either side, out of the ring, to a swelling | An organelle (a vesicle, an ER sac, a microtubule) stays inside the cell on the adjacent sections and never leads out to a swelling |
| The contact closing the ring | Both sides belong to the same cell on the adjacent sections | A gap junction between two neighbouring bipolar cells: follow each side back and they reach two somata |
| The ring | The same cell's membrane all round | A crossing: two processes touch round the small profile but part again ([Tell a crossing or touching process from a branch](tell-a-crossing-or-touching-process-from-a-branch.md)) |
| The closing contact, cut at a slant | Judge it as any gap junction | An adherens junction ([Tell an oblique gap junction from an adherens junction](tell-an-oblique-gap-junction-from-an-adherens-junction.md)) |

<!-- media wanted: a strip of adjacent sections from a volume listed in reference/example-volumes.md through one keyhole: the open tendril, the closed ring with the self gap junction, the trapped process leaving the ring and widening into a varicosity; yellow ticks at the same place on every section; captioned stills at 1280 px, made like media/scripts/synapse_or_artifact_figures.py. -->

## 1. Read the sections through the ring

1. Zoom to full resolution and hold **Space** to hide the annotations while you look
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
2. Step one section at a time (**+**, **-**) from where the tendril first shows to a few sections past where the
   small profile leaves the ring. Never **Shift+Plus** here: the ring may be closed on one or two sections only.
3. On each section note: is the ring closed or open, where is the dark contact, and where is the small profile.
4. Follow the small profile out of the ring both ways until it reaches a swelling or a larger process you can name.

## 2. Decide

1. **The ring closes with a contact between two stretches of one cell, and the small profile continues out of it on
   both sides:** a keyhole. Go on to step 3.
2. **The two sides of the contact lead to two cells:** an ordinary gap junction between neighbours, with a process
   passing between them. Trace it as in
   [Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md).
3. **The small profile never leaves the cell:** an organelle, not a process. Mark nothing for it.
4. **You can't follow the small profile out on one side** (a damaged section, or too thin to see): carry on as in
   step 4, item 4.

## 3. Annotate the self gap junction

1. On each section where the ring is closed, place a gap junction half (**G** in many volumes) along the contact on
   the bipolar cell, and a second half along the other side of the same contact, also on the bipolar cell. Both
   halves have the bipolar cell as parent.
2. Drag from one half to the other. Viking lets two children of one cell link, and a link between two halves of the
   same type is two-way, as a gap junction's should be
   ([Links](../explanation/annotation-conventions.md#links)).
3. Carry both halves to each section where the contact shows
   ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)).
4. If your volume has a type or tag for a keyhole or a self-contact, use it. If not, write a note on the bipolar cell
   with the word `keyhole` and the location number, so others can find it and analyses can leave it out
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)). A coupling analysis that counts links between
   cells should skip a link whose two halves share a parent.

## 4. Trace the process through the ring

1. Give the small profile its own annotation on every section where it is inside the ring: a circle sized to its own
   membrane (**C**), however small ([Trace a varicosity and a rapidly narrowing process](trace-a-varicosity-and-a-rapidly-narrowing-process.md)).
2. Link it to the amacrine process on the sections either side, as one cell. If you don't know the amacrine cell yet,
   trace it as its own structure and join it later ([Split or merge a cell](split-or-merge-a-cell.md)).
3. **If the bipolar terminal is drawn as an outline round the ring,** the amacrine profile should lie in a hole in
   it: an area of a section belongs to one cell only, and Viking clips a segmentation proposal for the small profile
   against the outline already there
   ([Draw outlines](draw-outlines-pen-and-segmentation.md), "Outlines of different cells"). Cut a hole as in
   [Trace a cell wrapped by glia](trace-a-cell-wrapped-by-glia.md) (step 3). If the outline is someone else's, see
   [Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md).
4. **Can't follow it on a section:** link across that section only if the profile is in the same place on the
   sections either side, and write the section in a note. If you can't tell, stop the trace there, press **Shift+Q**
   over the last location (the Questionable tag) and write what you saw
   ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).

RC1 as an example: bipolar cell 5729 (`CBb4w`) has a keyhole noted near section 268. Its Gap Junction 64474 is linked
to Gap Junction 64473 on the same cell, sections 265 to 267: press **F12**, enter `828194` (section 267) and step
from 264 to 270. Amacrine fragment 112727 (`AC`) starts on section 267 next to it, thin, and widens to a swelling with
a Conventional synapse by section 272; it is traced no further than 267. Judge on the sections whether it is the
process through the ring. Bipolar cell 6162 (`CBb4`) has another self gap junction (120749 and 120750, section 268)
with a keyhole in its notes. RC1 has no keyhole type; its tracers wrote keyholes in the cell's notes. Those labels and
that habit are RC1's, not a rule ([Which labels to trust](../explanation/which-labels-to-trust.md)).

% check: odata Locations(828194)?$select=ID,ParentID,Z
```json
{"ID": 828194, "ParentID": 64473, "Z": 267}
```

% check: odata Locations(1173035)?$select=ID,ParentID,Z
```json
{"ID": 1173035, "ParentID": 112727, "Z": 267}
```

Compare positions in Viking, not from exported volume positions, unless they are current; on RC1 they are stale at
the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## 5. Fix a keyhole traced wrong

1. **The gap junction is linked to another cell:** follow both sides back; if both are the bipolar cell, delete the
   link and the half on the other cell, and place the second half on the bipolar cell (step 3)
   ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)).
2. **The amacrine profile was traced into the bipolar cell:** split the cell at the first wrong link
   ([Split or merge a cell](split-or-merge-a-cell.md)), then link the piece to the amacrine process.
3. **A location that must go:** right double-click it and choose **Delete**. Delete removes the location's links and
   does not link its neighbours to each other; link the locations on either side by hand.
4. **The small circle is hidden under the terminal's outline:** point at the outline and press **Del**. It hides for
   a while; nothing is deleted. **Insert** over the spot brings it back early.

After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump clears
the location Viking continues from. **Backspace** returns to the location you edited last in this session and keeps
it. **Enter** after **Shift+Plus** makes one link across all ten sections; step one section at a time here.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| An amacrine process ends at a bipolar terminal with no end mark | The trace stopped at a keyhole | Read the sections (step 1) and carry it through (step 4). |
| A bipolar cell has a gap junction to itself with nothing noted | A keyhole, or a self gap junction between two branches | Look for a profile inside the loop (step 1); note it if it is a keyhole (step 3). |
| A coupling count shows a bipolar cell coupled to its own class more than expected | Self gap junctions counted as links between cells | Leave out links whose two halves share a parent (step 3). |
| A segmentation proposal for the small profile disappears | Clipped against the bipolar cell's outline round the ring | Cut a hole in the outline first (step 4). |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
| The cell is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand (step 5). |
