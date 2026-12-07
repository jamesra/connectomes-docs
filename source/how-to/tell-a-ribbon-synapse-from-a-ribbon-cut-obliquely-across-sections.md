---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (R Annotate Ribbon Synapse, Ctrl+R Annotate Ribbon Post-Synaptic Density with preset tags Bipolar;Ribbon;Glutamate, Shift+Q Toggle Questionable Tag)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/AnnotationViewFactory.cs (CreateAdjacent: a line on the adjacent section is drawn as an arrow circle)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnContinueLastTrace: Enter and F3; Del hides the annotation under the mouse for a while, Insert brings it back; GoToLocation: F12 and Ctrl+G clear the last edited location; Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking-Net4.8:Clients/Viking/NGVV/Util/SectionStepper.cs (Plus and Minus skip section numbers the volume lacks)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "connectomes-docs:source/how-to/trace-a-synapse-that-spans-several-sections.md, find-and-clean-up-duplicate-synapse-halves.md, mark-ribbon-clusters-and-loops.md, trace-a-dyad-or-triad.md, tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md, judge-a-small-structure-zoom-contrast-and-adjacent-sections.md, recognise-damaged-and-missing-sections-while-tracing.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(6060), Ribbon Synapse on cell 180, lines on sections 248 to 252, Locations(466091) on 250; Structures(125188) lines on 248 and 249, Locations(1267256) on 248; Structures(125190) lines on 250 and 251, Locations(1267259) on 250; both Ribbon Synapse on cell 595; checked 2026-12-07)"
  - "PubMed:21045860 (Matthews and Fuchs 2010, Nat Rev Neurosci 11:812-822: the ribbon extends into the cytoplasm at the active zone and tethers a pool of vesicles)"
---

# Tell a ribbon synapse from a ribbon cut obliquely across sections

How to tell, from the sections on either side, whether the ribbon profiles you see belong to one ribbon cut at a slant
or to two ribbons, and how to give each ribbon exactly one presynaptic half so it is counted once.

Why it matters: a {term}`synaptic ribbon` is a plate that stands up from the membrane at the release site and holds
vesicles on its faces ([Matthews and Fuchs 2010](https://doi.org/10.1038/nrn2924)). It is usually longer, along the
membrane, than one section is thick, so it shows on several sections. Cut at a slant, it looks different on each:
a bar at the membrane on one, a bar floating in the cytoplasm on the next, a grey patch on a third. Read each of those
as a new ribbon and one synapse becomes two or three, each linked to the same partners. A network export makes one
entry per link, so every extra half adds a connection that is not in the tissue, and the synapse's size is split
between them ([Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md)).

This page is about the decision. Carrying a half from section to section is in
[Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md); what a ribbon synapse
looks like on one section is in [Recognise structures in the tissue](../explanation/recognise-structures.md). The
cues are general to ribbon synapses in any volume; RC1 appears only as an example.

(ribbon-oblique-cues)=
## How one ribbon looks at each angle

| How the section cuts the ribbon | What you see on each section | Over the adjacent sections |
| --- | --- | --- |
| Across its length (the section is perpendicular to both the ribbon's plane and the membrane) | A dark bar standing on the membrane, ringed by vesicles, facing its partners across the cleft | The same bar on each section, in nearly the same place, until it ends |
| At a slant | A bar that is shorter, fuzzier, or apart from the membrane, with the base or the tip missing | The bar slides along the membrane from section to section; the missing base or tip shows on the section next to it |
| Flat (the ribbon's plane lies in the section) | A grey patch or sheet with vesicles dotted over it, no bar, often with no sharp membrane beside it | One or two sections; the sections on either side show the ribbon edge-on at the same membrane |

A bar floating in the cytoplasm is the most common trap. Step to the next section and the one before: if its base
reaches the membrane there, it is the same ribbon cut at a slant. If it never reaches a membrane on any section, it is
ribbon material that is not a release site
([Mark ribbon material that is not a synapse](mark-ribbon-clusters-and-loops.md)).

(one-ribbon-or-two)=
## One ribbon or two

| Cue | One ribbon cut obliquely | Two ribbons |
| --- | --- | --- |
| On one section | One profile | Two profiles on the same section, each with its own ring of vesicles: this alone decides |
| Sequence over the sections | Ribbon material on every section from first to last | At least one section, cut cleanly, with the membrane and no ribbon between them |
| Position | Moves steadily along one stretch of membrane | Two places, each fairly still |
| Base at the membrane | One continuous density along the membrane under it | Two densities, with plain membrane between |
| Partners | The same partners throughout | Often the same partners too: a long postsynaptic density can face several ribbons, so this does not decide |

A damaged or missing section in the run is not a gap: **Plus** and **Minus** skip section numbers the volume lacks,
and a damaged section may hide the ribbon
([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)).

<!-- media wanted: two strips of five adjacent sections from a volume listed in reference/example-volumes.md: one ribbon cut at a slant (bar at the membrane, bar floating, grey patch, bar at the membrane again) and two ribbons side by side on one terminal with a clean section between them; yellow ticks at the same place on every section; captioned stills at 1280 px, made like media/scripts/synapse_or_artifact_figures.py. -->

## 1. Read the sections before you place anything

1. Zoom to full resolution and hold **Space** to hide the annotations while you look
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
2. Step one section at a time (**+**, **-**) from the first section where ribbon material shows to one past the last.
   Never **Shift+Plus** here: it jumps over the sections that decide the question.
3. On each section note where the ribbon touches the membrane, if it does, and which processes face it.
4. Compare with the two tables above.

## 2. Look for a half that is already there

Before you press **R** (**Annotate Ribbon Synapse**) on a section, look on the same terminal for an arrow circle in
the ribbon half's colour: Viking draws a line on the adjacent section that way. If one sits on this ribbon, the
ribbon already has a half. Continue it (press **Enter** with the pointer on the ribbon, or drag from the arrow circle)
instead of starting a new one
([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)).

**Enter** continues the location you placed last, which may be another ribbon or a cell's circle. Check the number
that pulses before you press it.

## 3. Record what you found

- **One ribbon cut at a slant:** one presynaptic half, with one line on every section where the ribbon shows,
  including the sections where it floats or lies flat. Draw each line along the membrane under the ribbon, or where
  the base will meet the membrane on the next section.
- **Two ribbons:** two presynaptic halves, each on its own sections, each linked to its own partners. Where a partner
  faces both ribbons, it has one postsynaptic half linked from each ribbon, or one long half linked from both, as your
  volume's convention says. Whether two ribbons at one active zone are drawn as one half or two is the volume's
  convention ([Trace a dyad or triad](trace-a-dyad-or-triad.md)).
- **Each partner:** a postsynaptic half on the sections where its density faces the ribbon (**Ctrl+R**), linked once
  from each ribbon half it faces, never twice from the same one. **Ctrl+R** presets the tags `Bipolar`, `Ribbon` and
  `Glutamate`; check them against your volume's convention.
- **Can't decide:** keep one half, press **Shift+Q** over it (the Questionable tag) and write in the cell's notes
  the sections and what you saw
  ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).

## 4. Check that each ribbon is counted once

1. Run the script in [Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md),
   "Check the sections of a synapse", for the half. It lists the sections of the half and of each partner, and the
   sections in between that have no line.
2. Run [Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md) on the cell. Two
   presynaptic halves on neighbouring sections, linked to the same partners, are the pattern of one ribbon split into
   two structures.
3. Decide each candidate in the tissue with the tables above.

RC1 as an example: ribbon 6060 of cell 180 is one structure with a line on each of sections 248 to 252
(location `466091` on section 250). Ribbons 125188 (sections 248 and 249) and 125190 (sections 250 and 251) of cell
595 are two structures that follow each other, both linked to the same partners: either one ribbon split in two, or
two ribbons in a row. Press **F12** and enter `1267256` (125188 on 248), then step through to 251 and compare with
the tables.

% check: odata Locations(1267256)?$select=ID,ParentID,Z
```json
{"ID": 1267256, "ParentID": 125188, "Z": 248}
```

% check: odata Locations(1267259)?$select=ID,ParentID,Z
```json
{"ID": 1267259, "ParentID": 125190, "Z": 250}
```

Compare positions in Viking, not from exported volume positions, unless they are current; on RC1 they are stale at
the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## 5. Fix a ribbon counted twice

1. **Two halves on one ribbon, on different sections:** merge them into one
   ([Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md), "Merge two halves
   of one synapse"). Merging needs **Review** rights; without them, write both numbers and "merge" in the cell's
   notes and ask a reviewer.
2. **Two halves on one ribbon, on the same sections:** remove the extra half
   ([Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md), "Remove an extra
   half").
3. **A line that must go:** right double-click it and choose **Delete**. Delete removes the line's links and does
   not link its neighbours to each other, so link the lines on either side by hand.
4. **A partner's half hides the ribbon line:** point at it and press **Del**. It hides for a while; nothing is
   deleted. **Insert** over the spot brings it back early.

After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump clears
the location Viking continues from. **Backspace** returns to the location you edited last in this session and keeps
it.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A cell has two ribbon halves on neighbouring sections, both linked to the same partners | One ribbon split into two structures, or two ribbons in a row | Step through the sections (step 1); merge if it is one ribbon (step 5). |
| A ribbon half has a line on sections 1 and 3 of a run, none on 2 | A floating or flat profile on section 2 was taken for something else | Add the line on section 2 (step 3). |
| A ribbon half sits on a bar that never touches a membrane | Ribbon material that is not a release site | [Mark ribbon material that is not a synapse](mark-ribbon-clusters-and-loops.md). |
| Each partner appears twice for one ribbon in a network export | Two presynaptic halves on one ribbon, both linked | Step 5. |
| **Enter** continues a different ribbon | **Enter** continues the location you placed last | Delete the wrong line (step 5) and drag from the right half's arrow circle. |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
