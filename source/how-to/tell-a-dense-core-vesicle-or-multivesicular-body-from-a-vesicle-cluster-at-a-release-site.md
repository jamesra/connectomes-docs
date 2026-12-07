---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Ctrl+D Dense Core Vesicle circle, V Annotate Multivesicular Body circle, Ctrl+R Annotate Ribbon Post-Synaptic Density with preset tags Bipolar;Ribbon;Glutamate, Shift+Q Toggle Questionable Tag)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; nothing is deleted; GoToLocation: F12 and Ctrl+G clear the last edited location; Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (network edges come only from structure links)"
  - "connectomes-docs:source/explanation/recognise-organelles.md, recognise-structures.md, source/how-to/mark-organelles-and-markers.md, judge-a-small-structure-zoom-contrast-and-adjacent-sections.md, tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md, choose-the-type-of-a-synapse-without-a-ribbon.md, trace-a-dyad-or-triad.md, use-unknown-structure-the-questionable-tag-or-a-note.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes 225 multivesicular body and 264 Dense Core Vesicle with Notes; Structure 48284, Postsynapse on cell 5468 'CBb4w', unlinked, one location 690570 on section 234, note: may be a density beside a fusing dense core vesicle; checked 2026-12-07)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Mol Vis 17:355-379: processes rich in dense-core vesicles contact AII amacrine cells at two kinds of site, one where dense-core vesicles appear to fuse, one with small clear vesicles at a classical presynaptic apposition)"
---

# Tell a dense-core vesicle or multivesicular body from a vesicle cluster at a release site

How to decide whether a group of vesicles near a membrane is a release site (a synapse), a {term}`multivesicular body`
or a {term}`dense-core vesicle`, by reading the adjacent sections, and what to mark for each.

Why it matters: a release site is a connection. Its two halves are linked, and every connectivity analysis counts it
as an edge between two cells. A multivesicular body or a dense-core vesicle is an organelle: a child of the cell it
lies in, never linked, and never a connection
([Mark organelles and markers](mark-organelles-and-markers.md)). A multivesicular body pressed against the membrane
and marked as a synapse adds a connection the tissue doesn't have; a dense-core vesicle marked while the clear
vesicle cluster beside it is missed drops one.

What each looks like, with RC1 pictures: [Recognise organelles in the tissue](../explanation/recognise-organelles.md)
(multivesicular body, dense-core vesicle) and [Recognise structures in the tissue](../explanation/recognise-structures.md)
(synapses). This page is the decision between them. Telling a synapse from a slanted membrane or a fold is in
[Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md).
The cues are general; RC1 appears only as an example. Which types your volume has for these belongs to the volume
([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

(dcv-mvb-cluster-cues)=
## The cues

| Cue | Vesicle cluster at a release site | Multivesicular body | Dense-core vesicle |
| --- | --- | --- | --- |
| A membrane round the group | None: the vesicles lie loose in the cytoplasm | One membrane encloses all the small vesicles | Each vesicle alone |
| The vesicles | Many, small, clear and of one size | Small, inside the body | Larger than the clear vesicles, with a dark core and a pale rim |
| Where | Gathered against a stretch of the cell's own membrane | Anywhere in the cytoplasm; it may touch the membrane | Alone or a few, anywhere; sometimes among clear vesicles at a release site |
| Across the membrane | A cleft and a {term}`postsynaptic density` on the other cell; at a ribbon synapse, a ribbon on this or a nearby section | Nothing | Usually nothing; see "A dense-core vesicle at the membrane" below |
| On the adjacent sections | Stays against the same membrane, with the density opposite, for several sections | A round body that closes within a few sections | Gone within one to three sections |

A group of clear vesicles that never reaches the membrane, on any section, is a vesicle cloud inside a process (often
a {term}`varicosity`), not a release site.

<!-- media wanted: three short strips of adjacent sections from a volume listed in reference/example-volumes.md: a
multivesicular body touching a membrane, a dense-core vesicle among clear vesicles at a release site, and a clear
vesicle cluster at a conventional synapse; yellow ticks at the same place on every section; captioned stills at
1280 px, made like media/scripts/small_structure_figures.py. -->

## 1. Read the sections

1. Zoom past your tracing zoom, hold **Space** to hide the annotations, and change the contrast if the membranes are
   faint ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
2. Step one section at a time (**+**, **-**) two or three sections each way past where the group shows. Never
   **Shift+Plus** here: a dense-core vesicle may show on one section only.
3. On each section note: is there a membrane round the group, does the group touch the cell's membrane, is there a
   density on the other cell, and are any vesicles dark-cored.

## 2. Decide

1. **One membrane round the whole group, closing on the adjacent sections:** a multivesicular body. Mark it as an
   organelle under the cell, on each section where it shows, and link it to nothing
   ([Mark organelles and markers](mark-organelles-and-markers.md)). Then look along the membrane next to it: a
   release site can sit beside it.
2. **One or a few dark-cored vesicles, no membrane round them:** dense-core vesicles. Mark each the same way. If they
   lie among clear vesicles at a release site, the release site is a synapse in its own right: mark it too (item 3).
   The two are separate structures; don't link the vesicle to the synapse.
3. **Loose clear vesicles against the membrane, a cleft and a density on the other cell:** a release site. Mark the
   synapse and link its halves. With a ribbon on this or a nearby section: [Trace a dyad or triad](trace-a-dyad-or-triad.md);
   in many volumes **Ctrl+R** places the postsynaptic half with the preset tags `Bipolar`, `Ribbon` and `Glutamate`:
   check them against your volume's convention. With no ribbon on any section:
   [Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md).
4. **Clear vesicles that never reach the membrane, and no density anywhere:** not a release site. Mark nothing for the
   vesicles; trace the process as usual.
5. **You can't tell** (the membrane round the group is cut at a slant, or a section is damaged): mark your best guess,
   press **Shift+Q** over it (the Questionable tag) and write what you saw in a note
   ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).

## A dense-core vesicle at the membrane

Dense-core vesicles carry peptides and other modulators. Anderson et al. (2011) describe processes rich in dense-core
vesicles contacting AII amacrine cells at two kinds of site: one where dense-core vesicles appear to fuse with the
membrane, and one with small clear vesicles at an ordinary presynaptic contact
([Anderson et al. 2011](https://pubmed.ncbi.nlm.nih.gov/21311605/)). The second is a conventional synapse (item 3).
For the first, a dark-cored vesicle open to the membrane with a density across from it, follow your volume's type
notes. If no type fits, record it as a doubt rather than as a conventional synapse: an analysis would count it as a
fast chemical connection
([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).

RC1 as an example: Postsynapse 48284 on cell 5468 (`CBb4w`), section 234, is unlinked, and its note says it may be a
density next to a fusing dense-core vesicle. Press **F12**, enter `690570`, and step from 232 to 236. The label and
the habit of leaving such a half unlinked with a note are RC1's, not a rule
([Which labels to trust](../explanation/which-labels-to-trust.md)).

% check: odata Locations(690570)?$select=ID,ParentID,Z
```json
{"ID": 690570, "ParentID": 48284, "Z": 234}
```

Compare positions in Viking, not from exported volume positions, unless they are current; on RC1 they are stale at
the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## 3. Fix one marked wrong

1. **A multivesicular body or dense-core vesicle marked as a synapse half:** replace the half with the organelle type
   and remove the link ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md),
   "Replace a half of the wrong type").
2. **A location that must go:** right double-click it and choose **Delete**. Delete removes the location's links and
   does not link its neighbours to each other; link the locations on either side by hand.
3. **A small circle hidden under a larger annotation:** point at the larger one and press **Del**. It hides for a
   while; nothing is deleted. **Insert** over the spot brings it back early.

After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump clears
the location Viking continues from. **Backspace** returns to the location you edited last in this session and keeps
it.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A synapse half with no partner, at a round body full of small vesicles | A multivesicular body against the membrane was marked as a release site | Look for a membrane round the vesicles (step 1); fix as in step 3. |
| An organelle shows as a connection in a network export | It was linked to another structure | Remove the link; organelles are never linked ([Mark organelles and markers](mark-organelles-and-markers.md)). |
| A dense-core vesicle is marked but no synapse beside it, though clear vesicles touch the membrane there | The release site was missed | Read the sections (step 1) and mark the synapse (step 2, item 3). |
| The circle you place disappears on the next section | A dense-core vesicle often shows on one to three sections only | Mark only the sections where it shows. |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
