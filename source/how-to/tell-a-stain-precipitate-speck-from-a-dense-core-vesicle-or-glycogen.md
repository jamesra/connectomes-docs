---
page-kind: how-to
sources:
  - "James Anderson, 2026-12-07 (annotation pages explain general concepts; a project's cells and types appear only as examples)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Ctrl+D Dense Core Vesicle, TypeID 264; Shift+Q Toggle Questionable Tag, a location tag)"
  - "Viking-Net4.8:Clients/Viking/NGVV/Util/SectionStepper.cs (Plus and Minus step to the next section the volume has)"
  - "connectomes-docs:source/how-to/judge-a-small-structure-zoom-contrast-and-adjacent-sections.md, tell-a-dense-core-vesicle-or-multivesicular-body-from-a-vesicle-cluster-at-a-release-site.md, tell-glial-from-neuronal-profiles-by-their-contents.md, recognise-damaged-and-missing-sections-while-tracing.md, mark-organelles-and-markers.md, use-unknown-structure-the-questionable-tag-or-a-note.md (linked, not repeated)"
  - "connectomes-docs:source/explanation/recognise-organelles.md (dense core vesicle 164992, with RC1 pictures; linked)"
  - "Peters A, Palay SL, Webster HdeF (1991) The Fine Structure of the Nervous System, 3rd ed., Oxford University Press (glycogen granules, free in glial cytoplasm)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes: none named or noted glycogen or precipitate; Structures with 'precipitate' in Notes: Adherens 54538 and 54539, Touch 131386 and 131387; Structure 54538 TypeID 85, ParentID 5531, Location 737103 on section 229; checked 2026-12-07)"
---

# Tell a stain-precipitate speck from a dense-core vesicle or glycogen

How to decide, at tracing zoom, whether a small dark dot is stain precipitate on the section, a
{term}`dense-core vesicle` or {term}`glycogen`, and what to mark for each.

Why it matters: a dense-core vesicle is an organelle of the cell it lies in, and glycogen is one of the best signs
that a profile is glial. A speck of stain precipitate is neither: it is lead or uranium salt that settled on the
section while it was stained, so it belongs to no cell. Marked as a vesicle it adds an organelle the tissue doesn't
have; read as glycogen it can turn a neuron's process into a glial one. Over a membrane it can also hide, or fake,
the density of a synapse or gap junction.

What a dense-core vesicle looks like, with RC1 pictures, is in
[Recognise organelles in the tissue](../explanation/recognise-organelles.md); glycogen among the other contents of
glial profiles is in [Tell glial from neuronal profiles by their contents](tell-glial-from-neuronal-profiles-by-their-contents.md).
Telling a dense-core vesicle from a vesicle cluster at a release site is in
[Tell a dense-core vesicle or multivesicular body from a vesicle cluster at a release site](tell-a-dense-core-vesicle-or-multivesicular-body-from-a-vesicle-cluster-at-a-release-site.md).
A whole section covered in specks and haze is in
[Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md).
This page is the decision for one dot, or a few.

<!-- media wanted: one row per kind, each a strip of three adjacent sections at the same place and zoom, yellow ticks
at the same spot: a precipitate speck that shows on one section only (RC1 notes record precipitate at Adherens 54538,
section 229, and Touch 131386, sections 258 and 259: look there for a candidate); dense core vesicle 164992 on
sections 237 to 241; and glycogen in a Müller cell process (no RC1 structure or note names glycogen, so the place
must be found by eye and checked by a second annotator). Volume orientation, Viking's default contrast, scale bar,
captioned stills at 1280 px, made like media/scripts/small_structure_figures.py. -->

## The signs

| Sign | Stain-precipitate speck | Dense-core vesicle | Glycogen |
| --- | --- | --- | --- |
| Darkness | Black, darker than any membrane, ribosome or vesicle core on the section | A dark core, about as dark as a membrane | Dark grey to black, like a ribosome or a little darker |
| Edge | Sharp, often angular, needle-like or irregular | Round | Round |
| Halo and membrane | None | A pale rim between the core and the vesicle's own membrane | None; the granule lies free in the cytoplasm |
| Size | Anything from a dot to a blot larger than a vesicle; specks near each other differ in size | Larger than the clear synaptic vesicles near it; a few of one size | Smaller than a vesicle, a little larger than a ribosome; granules of one size |
| Where | Anywhere: over cytoplasm, a membrane, the space between cells or a blood vessel, ignoring cell borders | Inside a process or soma, never across a membrane | Inside a profile, scattered or in small clusters; common in glia, rare in neurons |
| How many | One, or a scatter over a patch of the section, often with haze | One or a few | Many, through the profile's cytoplasm |
| On the adjacent sections | Gone: the same place shows clean tissue on the section above and below | Shows on one to three sections, at the same place in the same process | The single granule is gone, but the same profile holds granules again on each section |

The adjacent sections decide most cases. Each section is stained on its own, so a speck sits on one section's
surface only. Tissue continues: a vesicle or a glycogen-rich profile shows again at the same place.

## 1. Look at the dot

1. Stay at your tracing zoom first, and look where the dot lies: inside one profile, on a membrane, or between cells.
   A dot that crosses a membrane, or lies in the space between cells, is precipitate.
2. Zoom in past your tracing zoom and hold **Space** to hide the annotations. If the dot is hard to read, brighten
   the image a step or two ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md),
   steps 1 and 2).
3. Read the dot against the table: darkness, edge, halo, size. Compare it with the clear vesicles and ribosomes
   around it on the same section; they are your scale.

## 2. Step through the adjacent sections

1. Press **+** and **-** one section at a time, two sections each way. Never **Shift+Plus** here: a vesicle may show
   on one or two sections only.
2. On each section, look at the same place in the same process:

   | On the sections above and below | It is |
   | --- | --- |
   | Clean tissue at that place, the process's membranes unchanged | Precipitate |
   | A round dark-cored profile in the same process, shrinking and then gone | A dense-core vesicle |
   | The same profile, again with free granules of one size through its cytoplasm | Glycogen |
   | A hole, fold or tear on a neighbour, so it can't tell | Read the next section the volume has; see [Recognise damaged and missing sections](recognise-damaged-and-missing-sections-while-tracing.md) |

3. Press **Ctrl+Shift+0** to set the contrast back before you trace on, if you changed it.

## 3. Mark it

1. **Precipitate:** mark nothing. It is not part of the tissue. Trace the cell as if the speck were not there, using
   the sections above and below where it hides a membrane.
2. **Precipitate over a synapse or gap junction:** don't judge the contact from this section. Read it on the
   neighbours. If the speck covers the contact on every section that shows it, mark your best reading, tag the
   location **Questionable** (**Shift+Q** over it, in many volumes) and say in a note that precipitate covers it
   ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).
3. **Dense-core vesicle:** mark it as an organelle under the cell, on each section where it shows, and link it to
   nothing ([Mark organelles and markers](mark-organelles-and-markers.md)). The type to use is your volume's
   ([Read a volume's structure types before you start](read-a-volumes-structure-types-before-you-start.md)); in many
   volumes **Ctrl+D** places one.
4. **Glycogen:** mark nothing for the granules. Use them as a sign when you decide whether the profile is glial or
   neuronal ([Tell glial from neuronal profiles by their contents](tell-glial-from-neuronal-profiles-by-their-contents.md)),
   and check that the profile belongs to the cell you are tracing.
5. **You can't tell:** leave the dot unmarked if it changes nothing you trace. If it does (a vesicle that would make
   a process a {term}`varicosity`, granules that would make it glial), mark your best guess, tag it Questionable and
   write what you saw in a note.

## An example from RC1

The notes of a few RC1 contacts record that precipitate partly covers them, and that the contact was imaged again at
higher magnification to judge it. One is Adherens 54538 on cell 5531, with one location on section 229. In Viking,
press **F12**, enter `737103`, and step from 227 to 231. The notes and the re-imaging are RC1's way of settling such a
contact, shown as an example, not a rule.

% check: odata Structures(54538)?$select=ID,TypeID,ParentID
```json
{"ID": 54538, "TypeID": 85, "ParentID": 5531}
```

% check: odata Locations(737103)?$select=ID,ParentID
```json
{"ID": 737103, "ParentID": 54538}
```

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| A dense-core vesicle on one section only, nothing above or below | Precipitate, or a small vesicle cut once | Look for the pale rim and the vesicle's membrane (step 1); with neither, mark nothing. |
| Many black specks of different sizes over a patch, with haze | Dirt or precipitate over that part of the section | Trace from the neighbours ([Recognise damaged and missing sections](recognise-damaged-and-missing-sections-while-tracing.md)). |
| A "glycogen" profile in a cell you traced as a neuron | Precipitate specks, or a glial process joined to the cell by a wrong link | Step through the sections (step 2); if the granules repeat, check the link ([Tell a crossing or touching process from a branch](tell-a-crossing-or-touching-process-from-a-branch.md)). |
| Dark granules, and you can't tell glycogen from ribosomes | Both are small dark particles | Ribosomes sit on endoplasmic reticulum or in small spirals; glycogen lies free. |
| **+** skips a section number | The volume has no section with that number | Nothing; read the section it stepped to. |
