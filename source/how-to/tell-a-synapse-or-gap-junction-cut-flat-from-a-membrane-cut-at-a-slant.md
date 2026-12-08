---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (S Annotate Conventional Synapse, Ctrl+S Annotate Conventional Post-Synaptic Density, R Annotate Ribbon Synapse, Ctrl+R Annotate Ribbon Post-Synaptic Density with preset tags Bipolar;Ribbon;Glutamate, G Annotate Gap Junction, U Annotate Unknown Structure, Shift+Q Toggle Questionable Tag)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking-Net4.8:Clients/Viking/NGVV/Util/SectionStepper.cs (Plus and Minus skip section numbers the volume lacks)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; nothing is deleted; GoToLocation: F12 and Ctrl+G clear the last edited location; Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "connectomes-docs:source/how-to/tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md, tell-an-oblique-gap-junction-from-an-adherens-junction.md, tell-a-ribbon-synapse-from-a-ribbon-cut-obliquely-across-sections.md, trace-a-synapse-that-spans-several-sections.md, judge-a-small-structure-zoom-contrast-and-adjacent-sections.md, measure-synapse-size-and-position.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures 133740 on cell 483 CBb5 and 133741 on cell 476 GAC Aii, type Gap Junction, Notes 'en face', one location each on section 274, Locations(1321470) and (1321471), one two-way link; Structures(16026) Notes on an en face conventional synapse annotated as ribbons; checked 2026-12-07)"
  - "Papers:32332119.pdf (Sigulinsky et al. 2020, J Neurosci: in oblique and en face views, gap junction annotations were centred in the middle of the density and extended the length of its darkest continuous portion; area from line length times section thickness)"
---

# Tell a synapse or gap junction cut flat from a membrane cut at a slant

How to recognise a synapse or gap junction whose contact lies flat in the section ({term}`en face`), tell it from a
plain membrane cut at a slant, and draw it so it is neither missed nor counted twice.

Why it matters: a contact cut straight across shows its signs side by side, the two membranes, the cleft, the
density and the vesicles. Cut flat, the section holds a slab of the contact seen from above: a grey patch with no
edge, much like a plain membrane cut at a slant (an {term}`oblique cut`). Read a flat contact as a slanted membrane and
the connection is lost from the network; read a slanted membrane as a flat contact and a connection is added that the
tissue doesn't have. A flat contact also shows on only one or two sections, so the area computed from its lines is
smaller than the contact itself ([Measure synapse size and position](measure-synapse-size-and-position.md), "How the
area is measured, and its limits").

This page covers any contact, with or without a ribbon. A slanted membrane against a conventional synapse cut across
is in [Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md);
a ribbon lying flat is in [Tell a ribbon synapse from a ribbon cut obliquely across sections](tell-a-ribbon-synapse-from-a-ribbon-cut-obliquely-across-sections.md);
a gap junction against an adherens junction in [Tell an oblique gap junction from an adherens junction](tell-an-oblique-gap-junction-from-an-adherens-junction.md).
The cues are general; RC1 appears only as an example.

(flat-or-slanted-cues)=
## What each looks like

A membrane always meets the section at some angle. Where it lies flat, or nearly, in a stretch of the section, that
stretch shows as a patch instead of a line. The question is what the patch carries.

| Cue | Synapse cut flat | Gap junction cut flat | Plain membrane cut at a slant |
| --- | --- | --- | --- |
| The patch | A grey or dark disc or band, darker in its middle than a plain membrane slab; the {term}`postsynaptic density` seen from above | A dense, even plaque, darker than the membranes round it | A grey band, the same density as other membrane slabs nearby, fading at its edges |
| Vesicles | Small vesicles crowded over one side of the patch, on this section or the next, as a cluster seen from above | None gathered at it | None gathered; vesicles near it lie at random |
| Its edges | On the sections on either side the contact appears at the patch's rim, cut more steeply: dark membrane, a cleft, and vesicles on one side | On the sections on either side the rim shows the two membranes pinched into one thin band, where any section cuts it steeply enough | On the sections on either side the same membrane is a sharp line that has moved sideways, with nothing at it |
| How far it reaches | Bounded: a patch about the size of a synapse, between two processes | Bounded, often small | Follows the whole curve of the process, wherever its membrane turns flat |

No single cue decides. A flat contact needs the patch and either the vesicle cluster (a synapse) or a dense plaque
with a pinched rim (a gap junction), on the section or its neighbours. A patch with neither is a slanted membrane.

<!-- media wanted: two strips of five adjacent sections from a volume listed in reference/example-volumes.md: a conventional synapse whose contact turns flat (cleft and vesicles at the rim, grey patch with a vesicle cluster over it in the middle) and a plain membrane at the end of a process turning flat (grey band, no cluster, sharp membrane on the neighbours); yellow ticks at the same place on every section; captioned stills at 1280 px, made like media/scripts/synapse_or_artifact_figures.py. -->

## 1. Step through the sections

1. Zoom to full resolution and hold **Space** to hide the annotations while you look
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
2. Step one section at a time (**+**, **-**) through every section where the patch shows, and two beyond each end.
   Never **Shift+Plus** here: it jumps over the sections that decide the question.
3. On each section note where the two cells' membranes are sharp, where they are grey, and on which side vesicles
   gather.
4. Compare with the table above. Judge the contact from the sections where its rim is cut steeply; the flat sections
   only tell you how far it reaches.

Raising the contrast does not turn a slab into a line; judge at the default contrast. A damaged or missing section in
the run is not an end: **Plus** and **Minus** skip section numbers the volume lacks
([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)).

## 2. Decide which side is which

1. **A synapse:** the side with the vesicle cluster is presynaptic. A ribbon on any section makes it a ribbon
   synapse; a vesicle cluster seen from above can look like a ribbon cut flat, so look for the bar on the steeply cut
   sections before you choose a ribbon type.
2. **A gap junction:** the two sides are equal; one two-way link.
3. **Neither, or both kinds of patch next to each other:** a gap junction is often flanked by adherens junctions, and
   a flat adherens patch looks like a gap junction plaque
   ([Tell an oblique gap junction from an adherens junction](tell-an-oblique-gap-junction-from-an-adherens-junction.md)).

## 3. Draw it

A flat contact is drawn with the same types as one cut across, on every section where it shows.

1. On each section, draw the half as a line through the middle of the patch, along its longest dark stretch. That is
   how one published RC1 study drew gap junctions in oblique and en face views: centred in the middle of the density
   and as long as its darkest continuous part ([Sigulinsky et al. 2020](https://pubmed.ncbi.nlm.nih.gov/32332119/)).
   Follow your volume's convention if it says otherwise.
2. Draw the partner's half on the same sections, parallel to it, and link them once
   ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md);
   [Trace a gap-junction partner from start to finish](trace-a-gap-junction-partner-from-start-to-finish.md)).
   For a ribbon partner, **Ctrl+R** presets the tags `Bipolar`, `Ribbon` and `Glutamate`; check them against your
   volume's convention.
3. Carry the halves onto the steeply cut sections at the rim, so the contact is one structure from its first section
   to its last, not a flat half and a separate rim half.
4. Write `en face` in the notes of both halves. Anyone measuring sizes can then leave out or weigh these contacts,
   whose area is underestimated.
5. **Can't tell** whether it is a contact: mark your best guess and press **Shift+Q** over it (the Questionable tag),
   or mark it Unknown (**U**), with a note of the sections and what you saw
   ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)). Only a re-imaging
   with the specimen tilted shows a contact that is flat on every section edge-on.

RC1 as an example: gap junction 133740 on cell 483 (`CBb5`) and 133741 on cell 476 (`GAC Aii`) are one pair with
one two-way link, each drawn as a single line on section 274 and noted `en face`. Press **F12** and enter
`1321470`, then step two sections each way. Another RC1 cell's notes record vesicle clusters that "appear more or
less like vesicles from an en face conventional synapse" but had been annotated as ribbons, and were corrected: the
mistake in step 2, item 1. Those types and labels are RC1's, not a rule.

% check: odata Locations(1321470)?$select=ID,ParentID,Z
```json
{"ID": 1321470, "ParentID": 133740, "Z": 274}
```

% check: odata Locations(1321471)?$select=ID,ParentID,Z
```json
{"ID": 1321471, "ParentID": 133741, "Z": 274}
```

## 4. Fix a mistake

1. **A synapse or gap junction marked on a slanted membrane:** right double-click each of its lines and choose
   **Delete**. Delete removes the line's links and does not link its neighbours to each other; if the half had lines
   on other sections, link those by hand.
2. **One contact drawn as two structures** (a flat half and a rim half): merge them
   ([Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md)). Merging needs
   **Review** rights; without them, write both numbers and "merge" in the cell's notes and ask a reviewer.
3. **A flat synapse given a ribbon type:** replace the half and its link
   ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)).
4. **A cell's outline hides the half:** point at the outline and press **Del**. It hides for a while; nothing is
   deleted. **Insert** over the spot brings it back early.

After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump clears
the location Viking continues from. **Backspace** returns to the location you placed last in this session and keeps
it.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A grey patch between two cells on one section, sharp membranes with nothing at them on the neighbours | A plain membrane cut at a slant | Mark nothing (step 1). |
| A grey patch with a vesicle cluster over it, and a cleft at its rim on the next section | A synapse cut flat | Mark both halves on every section, flat and rim (step 3). |
| A synapse's halves stop at the section where the contact turns flat, and a second pair starts after it | One contact drawn as two | Merge (step 4). |
| A contact marked on one section only, with no `en face` note | A flat contact, or a slanted membrane taken for one | Step through the sections (step 1); add the note or delete it. |
| A vesicle cluster seen from above was marked as a ribbon | A flat conventional synapse | Look for the bar on the steeply cut sections; replace the half (step 4). |
| A class's median synapse area is far below another's | Many of its contacts lie flat in the sections | Compare only contacts that face the same way ([Measure synapse size and position](measure-synapse-size-and-position.md)). |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
