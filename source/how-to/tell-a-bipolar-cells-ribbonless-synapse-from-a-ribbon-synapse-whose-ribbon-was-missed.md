---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (R Annotate Ribbon Synapse, Ctrl+R Annotate Ribbon Post-Synaptic Density with preset tags Bipolar;Ribbon;Glutamate, B Annotate Bipolar Cell Conventional Synapse, Ctrl+B its post-synaptic density with preset tags, Shift+Q Toggle Questionable Tag)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (Plus and Minus step one section, Shift+Plus ten)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/TemporarilyHiddenAnnotations.cs and UI/AnnotationOverlay.cs (Del hides the annotation under the mouse for a while, Insert brings it back; nothing is deleted; GoToLocation: F12 and Ctrl+G clear the last edited location; Backspace keeps it)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete on the right double-click menu removes the location and its links; neighbours are not relinked)"
  - "Viking-Net4.8:Clients/Viking/MeasurementExtension/MeasureCommand.cs (Measurement, Measure Line)"
  - "connectomes-docs:source/how-to/choose-the-type-of-a-synapse-without-a-ribbon.md, tell-a-ribbon-synapse-from-a-ribbon-cut-obliquely-across-sections.md, tell-a-cistern-contact-from-a-conventional-synapse-across-sections.md, trace-a-dyad-or-triad.md, trace-a-synapse-that-spans-several-sections.md, bookmarks-and-measuring.md, fix-a-synapse-half-on-the-wrong-cell-or-type.md, find-and-clean-up-duplicate-synapse-halves.md (linked, not repeated)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Postsynapse 55133 on AC 55132, sections 228 to 231, Locations(745116) on 229, note: confirmed to a ribbon on an adjacent section; linked from Ribbon Synapse 113066 on cell 5284 'CBb3n', sections 227 and 228; BC Conventional Synapse 16141 on cell 5283 'CBbwf' and its Postsynapse 80406, StructureSpatialCaches MinZ 280, MaxZ 286, line lengths up to about 560 nm, Locations(934363) on 282; BC Conventional Synapse 55925 note: confirmed by re-imaging with a tilt series; checked 2026-12-07)"
  - "Papers:24016532.pdf (Marc et al. 2013, Prog Retin Eye Res 37:141-162, section 3.11.3 and Fig. 17C, 18C: BC conventional synapses lack ribbons, have vesicles docked at the membrane and very large PSDs over 300 nm, where nearby ribbon partners' PSDs are usually under 200 nm; made by cone bipolar cells)"
  - "Papers:23042441.pdf (Lauritzen et al. 2013, J Comp Neurol 521:977-1000: CBa and CBb terminals, never rod bipolar cells, make contacts lacking ribbons, in terminals with many ribbons elsewhere)"
  - "Papers:32332119.pdf (Sigulinsky et al. 2020, J Neurosci 40:4483-4511, Fig. 2D: a bipolar conventional presynapse has the features of a ribbon synapse, vesicles at the membrane, but no ribbon; contacts checked by re-imaging at 0.27 nm per pixel with goniometric tilt)"
  - "Papers:30487737.pdf (Marc et al. 2018, Front Neural Circuits 12:90: a ganglion cell forms PSDs up to 600 nm across at ribbon sites)"
---

# Tell a bipolar cell's ribbonless synapse from a ribbon synapse whose ribbon was missed

How to decide whether a bipolar cell output with vesicles and no ribbon on this section is a synapse without a ribbon
(a {term}`bipolar cell conventional synapse`) or a ribbon synapse whose ribbon lies on a neighbouring section, by
reading the adjacent sections and the size of the {term}`postsynaptic density` across them.

Why it matters: the two are different outputs. They reach partly different partners, and Marc et al. (2013)
propose that ribbon synapses carry sustained, high-gain signals and the ribbonless ones transient signals of
moderate gain ([Marc et al. 2013](https://doi.org/10.1016/j.preteyeres.2013.08.002), section 3.11.3). A volume that types them
separately lets an analysis count them separately; a missed ribbon moves a synapse from one count to the other, and
a ribbonless synapse typed as a ribbon does the reverse.

This page is about that one decision. Recognising any contact without a ribbon and finding your volume's types for it
is in [Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md); a ribbon that
looks different on each section is in
[Tell a ribbon synapse from a ribbon cut obliquely across sections](tell-a-ribbon-synapse-from-a-ribbon-cut-obliquely-across-sections.md);
a contact with a sac of ER instead of vesicles is in
[Tell a cistern contact from a conventional synapse across sections](tell-a-cistern-contact-from-a-conventional-synapse-across-sections.md).
The cues are general; RC1 appears only as an example, and the sizes below were measured in rabbit retina.

(ribbonless-or-missed-cues)=
## The cues

| Cue | Ribbon synapse, ribbon on another section | Bipolar cell conventional synapse | Does it decide? |
| --- | --- | --- | --- |
| A ribbon at the same stretch of membrane on any section of the density, or on the section just beyond either end | Yes | None on any section | Yes |
| The density from section to section | Continues, with no break, to the sections that show the ribbon | A separate density; a ribbon nearby is separated from it by at least one section of plain membrane | Yes, once every section is read |
| Size of the postsynaptic density | Usually under 200 nm across, so a few sections and short lines | Very large, over 300 nm across: more sections, and longer lines on the middle ones | Supports only: some ribbon partners make large densities too ([Marc et al. 2018](https://doi.org/10.3389/fncir.2018.00090)) |
| Vesicles | A cloud round the ribbon, some touching the membrane | Vesicles docked along the membrane, no ribbon in the cloud | No: both have vesicles at the membrane ([Sigulinsky et al. 2020](https://pubmed.ncbi.nlm.nih.gov/32332119/), Fig. 2D) |
| The sending cell | Any bipolar cell | Reported from cone bipolar cells, not rod bipolar cells, in terminals that have many ribbons elsewhere ([Lauritzen et al. 2013](https://doi.org/10.1002/cne.23244)) | Supports only |
| A damaged or missing section next to the density | Can hide the ribbon | Looks the same as a ribbon synapse with its ribbon on that section | Leaves the question open |

Sizes: Marc et al. (2013) found ribbon partners' densities usually under 200 nm across and those opposite bipolar cell
conventional synapses over 300 nm. With sections about 70 nm thick, a density cut across shows on about one section
per 70 nm of its size, so a 300 nm density spans four or more sections; one cut at a slant spans more, with shorter
lines.

<!-- media wanted: two strips of adjacent sections from a volume listed in reference/example-volumes.md, the same scale: a ribbon synapse whose ribbon shows only on its first sections while the density runs on, and a bipolar cell conventional synapse with a long density and no ribbon on any section; yellow ticks at the same place on every section; captioned stills at 1280 px, made like media/scripts/synapse_or_artifact_figures.py. -->

## 1. Read every section of the density

1. Zoom to full resolution and hold **Space** to hide the annotations while you look
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
2. Step one section at a time (**+**, **-**) from two sections before the density first shows to two after it ends.
   Never **Shift+Plus** here: the ribbon may be on one section only.
3. On each section note: the density (yes or no), a ribbon at the same membrane, and a ribbon cut flat or floating
   near the membrane ([Tell a ribbon synapse from a ribbon cut obliquely across sections](tell-a-ribbon-synapse-from-a-ribbon-cut-obliquely-across-sections.md)).
4. Note any damaged or missing section in the run
   ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)).

## 2. Size the density

1. Count the sections the density shows on.
2. On the section where it is longest, measure it: **Measurement → Measure Line**, from one end of the density to the
   other ([Bookmarks and measuring](bookmarks-and-measuring.md); check the scale first, as that page says).
3. If the halves are already drawn, the volume's OData service gives the sections each half spans, for example
   `<volume>/OData/StructureSpatialCaches(<structure ID>)?$select=ID,MinZ,MaxZ`
   ([Query annotations with OData](query-annotations-with-odata.md)).

## 3. Decide

1. **A ribbon at the same stretch of membrane on any section of the density, or just beyond it, with the density
   continuous to it:** a ribbon synapse. The ribbonless sections are its edge.
2. **No ribbon on any section, from two before to two after, no damaged section in the run, and a large density:** a
   bipolar cell conventional synapse.
3. **No ribbon, but a small density:** read the sections again for a ribbon cut flat or at a slant. If none, record it
   as ribbonless with the Questionable tag and a note (step 4, item 4): a small density makes a missed ribbon more
   likely, but does not prove one.
4. **A damaged or missing section next to the density:** you can't rule out a ribbon. Record your best guess with the
   Questionable tag and a note naming the section.
5. **A ribbon synapse a short way along the membrane, with plain membrane between:** two contacts. Ribbonless
   contacts often sit beside ribbon synapses (Marc et al. 2013); the ribbon nearby does not change the type of this
   one.

## 4. Record it

1. **Find your volume's types**: whether it has a type of its own for a ribbonless bipolar cell output, and which
   partner type goes with it ([Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md),
   "Find your volume's type").
2. **A ribbon synapse:** the presynaptic half with the ribbon type (**R** in many volumes), each partner with the
   ribbon partner type (**Ctrl+R** in many volumes; it presets the tags `Bipolar`, `Ribbon` and `Glutamate`; check them
   against your volume's convention), linked from the ribbon
   ([Trace a dyad or triad](trace-a-dyad-or-triad.md)). Whether the presynaptic half goes on the sections where only
   the density shows is the volume's convention; ask, or look at how finished cells in it are drawn.
3. **A bipolar cell conventional synapse:** the volume's type for it, its partner type, and a link from the presynaptic
   half. Its partner key may preset tags too; check them against your volume's convention.
4. **Not sure:** mark your best guess, press **Shift+Q** over it (the Questionable tag), and write in its notes the
   sections you read, what you saw on each, and the density's size. If your lab can re-image a section at higher
   magnification with a tilt series, a reviewer may ask for it; RC1's lab confirmed some such contacts that way
   ([Sigulinsky et al. 2020](https://pubmed.ncbi.nlm.nih.gov/32332119/)).
5. **Carry the halves** to each section of the contact
   ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)).

RC1 as an example of a ribbon on an adjacent section: Postsynapse 55133 on amacrine cell 55132 (`AC`) runs over
sections 228 to 231, and its ribbon, Ribbon Synapse 113066 of cell 5284 (`CBb3n`), shows on 227 and 228 only. Press
**F12**, enter `745116` (section 229), and step down to 226: the density on 229 to 231 has no ribbon over it. The
half's note records that the lab checked it against the ribbon on the adjacent section. A large ribbonless one: BC
Conventional Synapse 16141 of cell 5283 (`CBbwf`) and its partner Postsynapse 80406 span sections 280 to 286, with
lines up to about 560 nm: **F12**, `934363` (section 282). Those types and labels are RC1's, not a rule
([Which labels to trust](../explanation/which-labels-to-trust.md)).

% check: odata Locations(745116)?$select=ID,ParentID,Z
```json
{"ID": 745116, "ParentID": 55133, "Z": 229}
```

% check: odata StructureSpatialCaches(113066)?$select=ID,MinZ,MaxZ
```json
{"ID": 113066, "MinZ": 227, "MaxZ": 228}
```

% check: odata StructureSpatialCaches(80406)?$select=ID,MinZ,MaxZ
```json
{"ID": 80406, "MinZ": 280, "MaxZ": 286}
```

% check: odata Locations(934363)?$select=ID,ParentID,Z
```json
{"ID": 934363, "ParentID": 80406, "Z": 282}
```

Compare positions in Viking, not from exported volume positions, unless they are current; on RC1 they are stale at
the moment ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).

## 5. Fix a synapse of the wrong kind

1. **A ribbonless type where a ribbon shows on an adjacent section:** if the ribbon already has its own half linked
   to the same partner, the ribbonless half is a duplicate
   ([Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md)). If not, replace it
   with the ribbon type and change the partner's tags
   ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md),
   "Replace a half of the wrong type").
2. **A ribbon type with no ribbon on any section:** replace it with the volume's ribbonless type the same way.
3. **A location that must go:** right double-click it and choose **Delete**. Delete removes the location's links and
   does not link its neighbours to each other; link the locations on either side by hand.
4. **A half hidden under a cell's outline:** point at the outline and press **Del**. It hides for a while; nothing is
   deleted. **Insert** over the spot brings it back early.

After a jump with **F12** or **Ctrl+G**, **Enter** places nothing until you place or drag a location: the jump clears
the location Viking continues from. **Backspace** returns to the location you edited last in this session and keeps
it. **Enter** after **Shift+Plus** makes one link across all ten sections; step one section at a time while you place
halves.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A ribbonless half on the section next to a ribbon half of the same cell, linked to the same partner | One ribbon synapse drawn as two | Step 5, item 1. |
| A bipolar cell's ribbonless synapse with a density on two sections only | A small density: perhaps a missed ribbon | Read two sections either side (step 1); if no ribbon, tag it Questionable (step 3). |
| A ribbonless synapse on a rod bipolar cell | Unusual: reported from cone bipolar cells only | Read the sections again; if it stands, add a note. |
| The partner's tags say `Ribbon` but the presynaptic half is ribbonless, or the reverse | The wrong partner key was used, or the type was changed later | Change the tags ([Choose the type of a synapse without a ribbon](choose-the-type-of-a-synapse-without-a-ribbon.md), troubleshooting). |
| **Enter** after **F12** adds nothing | The jump cleared the location Viking continues from | Place or drag a location first, or press **Backspace**. |
| The cell is in pieces after you deleted a location | Delete does not relink the neighbours | Link the locations on either side by hand (step 5). |
