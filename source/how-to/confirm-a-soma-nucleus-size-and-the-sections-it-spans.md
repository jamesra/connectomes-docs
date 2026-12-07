---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (C Annotate Cell with Circle, Shift+C Annotate Cell with Closed Curve; F2 Toggle Soma Tag: a structure tag, Tag Soma, Value 1.0)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnToggleStructureTag: the tag goes on the structure under the mouse, the cell, not on the location; F12 and Ctrl+G clear the last edited location, Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs (Del hides the annotation under the mouse for a while, Insert brings it back)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked; Off Edge on the same menu)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Radius: circle radius, or sqrt(area / pi) of an outline)"
  - "connectomes-docs:source/how-to/recognise-a-somas-nucleus-and-organelles.md, measure-soma-size-per-class.md, estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md, choose-off-edge-or-untraceable.md, find-cells-merged-from-two-cells.md, tell-a-displaced-amacrine-cell-from-a-ganglion-cell-in-the-gcl.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures with TypeID 1 and their Tags: Soma tag values 1.0 on most, 0 on a few, some of whose notes say the cell leaves the west edge; Structures(180) Tags CLS DONE, Soma 1.0; Structures(17527) notes say no soma, off the west edge; checked 2026-12-07)"
---

# Confirm a soma: nucleus, size and the sections it spans

How to decide that a large profile is a cell's {term}`soma`, that it is this cell's and only this cell's, and how far it
runs through the sections; and what to record when the soma is not in the volume.

Why it matters: a soma anchors a cell. Its size and position help decide the cell's class, soma size and height are
measured from the shapes you draw ([Measure soma size per class](measure-soma-size-per-class.md)), and a cell
whose soma is wrong (a swelling taken for a soma, two somata in one cell, or a soma that is not there) carries the
error into every export. Recording that a soma is outside the volume tells everyone measuring the cell that it is a
fragment.

What a soma's nucleus and organelles look like, and how to outline one, are on
[Recognise a soma's nucleus and organelles](recognise-a-somas-nucleus-and-organelles.md); this page doesn't repeat
them. The checks are general; which tag or note a volume uses to record a soma is that volume's convention, and RC1
appears below only as an example.

(confirm-soma-checks)=
## The four checks

| Check | A soma | Not a soma, or not yet confirmed |
| --- | --- | --- |
| Nucleus | A nucleus inside the profile on at least one section | No nucleus on any section of the swelling: a varicosity, a terminal or a large process ([Trace a varicosity and a rapidly narrowing process](trace-a-varicosity-and-a-rapidly-narrowing-process.md)) |
| Membrane | The cell's own plasma membrane closes round the nucleus on every section | A membrane runs between the nucleus and the profile you traced: the nucleus belongs to a neighbour |
| Size | Wider than the cell's processes, and in the range of somata of its layer | As narrow as its processes, or far outside the range of its neighbours: look again at the membrane |
| Sections it spans | Widens over many sections, holds the nucleus, then narrows into processes at both ends | Appears wide on one or two sections only: a process running along the section ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)) |

All four must hold. One that fails is a reason to step through the sections again before you decide.

## 1. Find the nucleus and check the membrane

1. Zoom in on the profile at full resolution
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
2. Step with **+** and **-** until the nucleus shows. A soma cut near its top or bottom shows cytoplasm only; the
   nucleus appears a few sections further in.
3. On each section through the nucleus, follow the plasma membrane all the way round. Where two somata press
   together, the line between them is two membranes (or a thin glial sheet). If that line runs between your profile
   and the nucleus on any section, the nucleus is the neighbour's.
4. If the profile holds two nuclei, step through: two cells show a membrane between the nuclei on every section
   ([Find cells merged from two cells](find-cells-merged-from-two-cells.md)).

## 2. Check the size

1. On the section where the soma is widest, measure it: **Measurement → Measure Line** across the narrow and the wide
   axis ([Bookmarks and measuring](bookmarks-and-measuring.md)). Viking measures on the section itself, so the result
   doesn't depend on the volume's stored positions.
2. Compare it with the somata round it in the same layer, and with whole cells of the class you expect
   ([Measure soma size per class](measure-soma-size-per-class.md)). Size helps tell classes apart that share a
   layer, for example a displaced amacrine cell from a ganglion cell
   ([Tell a displaced amacrine cell from a ganglion cell in the GCL](tell-a-displaced-amacrine-cell-from-a-ganglion-cell-in-the-gcl.md)).
3. A soma well outside the range of its class is a reason to recheck the membrane (step 1) and the label, not proof
   of a new class.

## 3. Find the sections it spans

1. From the widest section, step down with **-** one section at a time until the profile has narrowed into its
   processes; then up with **+** past the other end. Note the first and last section.
2. Roughly, a soma about as tall as it is wide spans its width divided by the section thickness. The thickness is in
   the volume's scale (`Scale()` in the volume's OData service). A soma that spans far fewer sections than that is
   either flattened, cut by the end of the volume, or not a soma.
3. If the soma is still wide on the volume's first or last section, it goes on beyond it: the end section cuts it
   ([Estimate how much of a cell lies outside the volume](estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md)).
4. Check there is one location on every section between the first and the last. **Shift+Plus** jumps ten sections,
   and **Enter** after it places one location linked straight across the ten, with nothing on the nine between: soma
   height and volume then miss those sections. Step one section at a time through a soma.

Soma heights and volumes across sections use volume positions; check they are current first
([Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md)).
On RC1 they are stale at the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`). Widths on one
section are sound.

## 4. Record the soma

1. Outline it on every section it spans
   ([Recognise a soma's nucleus and organelles](recognise-a-somas-nucleus-and-organelles.md), "Outline the soma").
2. If your volume records "this cell has its soma" with a tag, set it. In the RC1 example this is the **Soma**
   structure tag: put the mouse on any location of the cell and press **F2** (**Toggle Soma Tag**); it sets
   `Soma` to `1.0` on the cell, not on the location. Press it again and the tag is removed. Check the tag and its
   values against your volume's convention ([Label, tag and add notes](label-tag-and-note-a-structure.md)).
3. In the cell's notes, write what the shapes don't show: two nuclei, an unusual nucleus, a soma cut by an end
   section ("soma still wide on section 371, the last section").

The **Soma** tag on cell 180, in the RC1 OData service:

% check: odata Structures(180)?$select=ID,Tags
```json
{"ID": 180, "Tags": "<Structure><Attrib Name=\"CLS\" Value=\"DONE\" /><Attrib Name=\"Soma\" Value=\"1.0\" /></Structure>"}
```

(soma-outside-the-volume)=
## When the soma is outside the volume

A process can enter the volume from a cell whose soma lies beyond a side or an end. Its trace is a fragment: it shows
connections, but every size and count is a lower bound or meaningless.

1. **Make sure.** Follow every branch to its end. Only when each one ends in a tip, an Off Edge end or an
   Untraceable end, and none reaches a nucleus, is the soma outside.
2. **Mark the ends at the edge.** Each process that leaves the volume gets **Off Edge** (right double-click the
   location, **Off Edge**; [Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)). The marks show where
   the cell went; nothing else in the record does.
3. **Write it in the cell's notes.** Say that the soma is not in the volume, and where the cell leaves it: the
   side or the end section, and a location number. For example "no soma in the volume; leaves the west edge at
   location 1457679, section 112". RC1 cell 17527's notes say this in their own words.
4. **Don't set the soma tag**, if your volume has one. RC1 has a few cells with **Soma** set to `0` instead of no
   tag, some of them cells whose notes say they leave the west edge. No key sets `0`, so that value is a habit, not
   a rule; follow your volume's convention and say it in the notes as well.
5. **Label only as far as you know.** If the class can't be told without the soma, use your volume's way of marking
   an uncertain label, and say why in the notes
   ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).

Analyses then leave the cell out of size statistics and use it for the connections it shows
([Estimate how much of a cell lies outside the volume](estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md),
"Decide and record").

## Keys you need while you check

- An organelle circle inside the soma is hard to click past. **Del** over the soma hides it for a while; nothing is
  deleted, and **Insert** over the spot brings it back early.
- A location that must go: right double-click it and choose **Delete**. Viking does not link the locations on either
  side to each other; link them by hand.
- After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump
  clears the location Viking continues from. **Backspace** returns to the location you edited last and keeps it.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A wide profile with no nucleus on any section | A varicosity, terminal or tangential process | Step further both ways; a soma's nucleus shows somewhere in it. Trace it as a process. |
| The soma appears on only a few sections | A process running along the section, or a soma cut by an end section | Step past both ends; check whether the volume ends there (step 3). |
| The soma's height jumps by ten sections with no shapes between | **Enter** after **Shift+Plus** linked across ten sections | Place the missing locations one section at a time and link them. |
| The nucleus sits inside the cell's circle, but a membrane crosses between them | The circle reaches into a neighbour | Redraw the soma as an outline on its own membrane ([Draw outlines](draw-outlines-pen-and-segmentation.md)). |
| **F2** seems to do nothing | The mouse was not on one of the cell's locations, or the tag was already set and was removed | Put the mouse on a location of the cell and press **F2** again; check the tags in the properties window. |
| A cell has no soma location, and nobody wrote why | Unfinished, or the soma is outside the volume | Follow its branches ("When the soma is outside the volume", step 1), then write the reason in the notes. |
