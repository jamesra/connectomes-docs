---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (H Annotate Cistern Pre, W Annotate Cistern Post, S Annotate Conventional Synapse, Ctrl+S Annotate Conventional Post-Synaptic Density with preset tag Conventional, B and Ctrl+B Bipolar Cell Conventional, Ctrl+R Annotate Ribbon Post-Synaptic Density with preset tags Bipolar;Ribbon;Glutamate, U Annotate Unknown Structure, Shift+Q Toggle Questionable Tag)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; nothing is deleted; GoToLocation: F12 and Ctrl+G clear the last edited location; Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "connectomes-docs:source/how-to/choose-the-type-of-a-synapse-without-a-ribbon.md, tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md, tell-a-synapse-or-gap-junction-cut-flat-from-a-membrane-cut-at-a-slant.md, trace-a-synapse-that-spans-several-sections.md, judge-a-small-structure-zoom-contrast-and-adjacent-sections.md, mark-contacts-that-carry-no-signal.md, fix-a-synapse-half-on-the-wrong-cell-or-type.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(24053) Cistern Pre (181) on cell 5283 'CBbwf', Locations on sections 68 to 71, Locations(395120) on 70, one-way link to Cistern Post 24134 (182) on cell 20537 'yAC', sections 68 to 71; Structures(16141) BC Conventional Synapse (189) on cell 5283, sections 280 to 286, Locations(299565) on 282, linked to Postsynapse 80406 on cell 68463 'AC'; StructureTypes 181 and 182 have empty Notes; Cistern Pre 45499, 45505, 45506 noted as ambiguous densities associated with ER; checked 2026-12-07)"
  - "Papers:24016532.pdf (Marc et al. 2013, Prog Retin Eye Res 37:141-162, sections 3.11.1-3.11.3, Fig. 17-18: a single cistern of smooth ER, a cleft of about 20 nm with periodic densities, a post-cisternal density like a PSD; Müller processes withdrawn; polarity not proven; RER contacts with 1-3 flattened cisterns capped by RER)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Mol Vis: cistern contacts on ON cone bipolar cell axons: Müller cell processes withdrawn, a single cistern next to the membrane, a postcistern density like an excitatory PSD)"
  - "Papers:23042441.pdf (Lauritzen et al. 2013, J Comp Neurol: axonal cisterns: cistern next to the membrane, desheathed glia, evenly spaced cleft, post-cisternal density; often near axonal ribbon synapses)"
  - "PubMed:1203962 (Fisher and Goldman 1975, Cell Tissue Res 164:473-480: subsurface cisterns in amacrine, bipolar and ganglion cells, connected with rough ER; none in Müller cells)"
---

# Tell a cistern contact from a conventional synapse across sections

How to decide, by stepping through the sections, whether a contact with a density on the receiving side is a
conventional chemical synapse or a {term}`cistern contact`, and how to record each.

Why it matters: both contacts have an even cleft and a dark density on the receiving cell, and on one section they
can look alike. A conventional synapse releases transmitter from vesicles; a cistern contact has no vesicle cluster,
and what it signals, if anything, is not known ([Marc et al. 2013](https://doi.org/10.1016/j.preteyeres.2013.08.002)).
Each analysis chooses which types count as connections
([Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md)), so a cistern
contact typed as a conventional synapse adds a chemical connection the tissue may not have, and a conventional
synapse typed as a cistern contact can drop one.

This page is about the decision across sections. What each contact looks like with pictures is in
[Recognise structures in the tissue](../explanation/recognise-structures.md); placing and linking halves of a contact
without a ribbon is in [Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md).
The cues are general; RC1 appears only as an example. Which types your volume has for these contacts, if any, belongs
to the volume ([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)).

(cistern-or-conventional-cues)=
## The cues

| Cue | Conventional synapse | Cistern contact | Does it decide? |
| --- | --- | --- | --- |
| Vesicles at the contact | A cluster of small clear vesicles against the membrane, on at least some sections of the contact | No cluster on any section | Yes, once you have read every section of the contact |
| Under the sending membrane | Vesicles; sometimes a thin dense band | One flat sac of smooth endoplasmic reticulum running parallel to the membrane, close under it, on each section of the contact | Yes, together with the vesicle cue |
| Cleft | Even, about the width of a synaptic cleft | Even, about 20 nm, with faint periodic densities in it | No |
| Receiving side | A {term}`postsynaptic density` | A density much like a postsynaptic density (the post-cisternal density) | No: they look alike |
| Glia | Any | Glial processes that sheath the sending process pull back to expose a patch of its membrane | Supports only |
| Where | Any process that releases: amacrine processes, some bipolar cell axons and terminals | Reported mostly on ON cone bipolar cell axons onto amacrine cells, often near small axonal ribbons | Supports only |

Sources: [Marc et al. 2013](https://doi.org/10.1016/j.preteyeres.2013.08.002) (sections 3.11.1 and 3.11.2),
[Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/) and
[Lauritzen et al. 2013](https://doi.org/10.1002/cne.23244).

Three look-alikes:

- **A cistern with nothing opposite.** Flat sacs of ER close under the membrane are common in retinal neurons
  ([Fisher and Goldman 1975](https://doi.org/10.1007/BF00219939) called them {term}`subsurface cistern`s). It is a contact
  only where the other cell shows a density opposite it, across an even cleft.
- **Several stacked sacs capped by rough ER** (with ribosomes) opposite a density: what Marc et al. (2013) call an
  RER contact. Follow your volume's type notes; RC1 used Cistern Pre for RER contacts. See step 3.
- **A conventional synapse cut at the edge of its active zone.** On the first or last section of the synapse the
  cleft and the density show but the vesicle cluster is thin or missing, and a sac of ER nearby can pass for a
  cistern. The neighbouring sections show the cluster.

<!-- media wanted: two strips of adjacent sections from a volume listed in reference/example-volumes.md, the same scale: a cistern contact (one smooth-ER sac under the membrane on every section, no vesicle cluster, density opposite) and a conventional synapse whose first section shows the density but no cluster; yellow ticks at the same place on every section; captioned stills at 1280 px, made like media/scripts/synapse_or_artifact_figures.py. -->

## 1. Read every section of the contact

1. Zoom to full resolution and hold **Space** to hide the annotations while you look
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
2. Step one section at a time (**+**, **-**) from one section before the density first shows to one after it ends.
   Never **Shift+Plus** here: it jumps over the sections that decide the question.
3. On each section note three things on the sending side: a vesicle cluster at the membrane, a flat sac under the
   membrane, or neither.
4. If the contact lies flat on some sections, judge it from the sections where it is cut steeply
   ([Tell a synapse or gap junction cut flat from a membrane cut at a slant](tell-a-synapse-or-gap-junction-cut-flat-from-a-membrane-cut-at-a-slant.md)).

## 2. Decide

1. **A vesicle cluster at the density on any section:** a conventional synapse, even if other sections of it show a
   sac of ER as well. The side with the vesicles is presynaptic.
2. **A single smooth sac under the membrane on the sections of the density, no vesicle cluster on any of them, and a
   density opposite:** a cistern contact.
3. **Stacked sacs capped by rough ER, opposite a density:** an RER contact.
4. **A sac with no density opposite, or a density with neither sac nor vesicles:** not a contact you can type yet.
   Check for a slanted membrane or a fold
   ([Tell a conventional synapse from an oblique membrane cut or a fold](tell-a-conventional-synapse-from-an-oblique-membrane-cut-or-a-fold.md)).
5. **A ribbon at the same membrane on any section:** a ribbon synapse
   ([Trace a dyad or triad](trace-a-dyad-or-triad.md)). A ribbon or a conventional synapse a short way along the same
   membrane is a separate contact: its vesicles don't make the cistern beside it a synapse, and the cistern doesn't
   change its type.

## 3. Record it

1. **Find your volume's types.** Press **F7** and read the type notes, or ask whoever leads the annotation of the
   volume. A volume may have one type for a cistern contact, a pair of types (a sending half and a receiving half), or
   none. For an RER contact, follow your volume's type notes; RC1 used Cistern Pre for RER contacts. If the volume
   has no type for the contact, record it as Unknown (**U** in many volumes) with a note that names what you saw,
   rather than giving it a synapse type
   ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).
2. **Place the halves on every section** where the contact shows, the sending half along the membrane over the sac,
   the receiving half along the density ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)).
3. **Link from the cistern side.** Whether the cistern side sends a signal is not proven; the receiving density
   suggests it does, which is why volumes that type these contacts draw the link from the cistern half
   ([Marc et al. 2013](https://doi.org/10.1016/j.preteyeres.2013.08.002)). Follow your volume's convention.
4. **Glia that pulled back** carry no signal; if your volume marks glia beside synapses, see
   [Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md).
5. **Can't tell:** mark your best guess, press **Shift+Q** over it (the Questionable tag), and write in its notes the
   sections you read and what you saw on each.

A conventional synapse is placed and linked as in
[Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md). On a bipolar cell,
some volumes have a separate type for a ribbonless bipolar cell synapse; its partner key may preset tags such as
`Bipolar`, `Conventional` and `Glutamate`, and a ribbon partner (**Ctrl+R**) presets `Bipolar`, `Ribbon` and
`Glutamate`. Check them against your volume's convention.

RC1 as an example: wide-field cone bipolar cell 5283 (`CBbwf`) makes both kinds. Its Cistern Pre 24053 (key **H**)
is linked to Cistern Post 24134 (key **W**) on amacrine cell 20537 (`yAC`), sections 68 to 71: press **F12**, enter
`395120` (section 70) and step from 67 to 72. Its BC Conventional Synapse 16141 onto cell 68463 (`AC`) runs over
sections 280 to 286: **F12**, `299565` (section 282). Compare what lies under the membrane on each section. RC1's
Cistern types have no notes; a few Cistern Pre halves carry notes that call them ambiguous densities near ER. Those
types, keys and labels are RC1's, not a rule ([Which labels to trust](../explanation/which-labels-to-trust.md)).

% check: odata Locations(395120)?$select=ID,ParentID,Z
```json
{"ID": 395120, "ParentID": 24053, "Z": 70}
```

% check: odata Locations(299565)?$select=ID,ParentID,Z
```json
{"ID": 299565, "ParentID": 16141, "Z": 282}
```

Compare positions in Viking, not from exported volume positions, unless they are current; on RC1 they are stale at
the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## 4. Fix a contact of the wrong kind

1. **Wrong type:** replace both halves and their link with the right types
   ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md),
   "Replace a half of the wrong type").
2. **A location that must go:** right double-click it and choose **Delete**. Delete removes the location's links and
   does not link its neighbours to each other; link the locations on either side by hand.
3. **A half hidden under a cell's outline:** point at the outline and press **Del**. It hides for a while; nothing is
   deleted. **Insert** over the spot brings it back early.

After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump clears
the location Viking continues from. **Backspace** returns to the location you placed last in this session and keeps
it. **Enter** after **Shift+Plus** makes one link across all ten sections; step one section at a time while you place
halves.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A cistern contact whose first section has a vesicle cluster at the density | A conventional synapse with ER beside it | Retype it (step 4). |
| A conventional synapse marked on one section only, with a sac under the membrane and no vesicles there | A cistern contact, or the edge of a synapse | Read the neighbouring sections (step 1). |
| A sac under the membrane, nothing opposite | A subsurface cistern, not a contact | Mark nothing. |
| Your volume has no type for the contact | The volume's choice | Record it as Unknown with a note (step 3). |
| A cistern contact's link runs from the receiving half | Dragged the wrong way | Delete the link and drag from the cistern half. |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
| The cell is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand (step 4). |
