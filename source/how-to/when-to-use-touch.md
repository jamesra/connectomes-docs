---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/gap_junction_children_figures.py (the Touch strip: volume-oriented views fitted from OData circles, Viking's Auto contrast)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (T Annotate Touch, TypeID 229, OpenCurve; G Annotate Gap Junction; A Annotate Adherens; U Annotate Unknown Structure)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkAnnotationsCommand.cs (a link between two structures of one type is two-way)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes(229) Touch: code Y, no Notes, created 2011; every Structure of type 229 with Notes, Username, Created, parent cell Label, Locations (shape) and StructureLinks; distance from each Touch to the nearest Gap Junction, Adherens and Peri GJ Adherens on the same cell; Structures 121216, 121217, 124062, 124063, 55938, 32764, 32765; 2026-12-06)"
  - "Papers:32332119.pdf (Sigulinsky et al. 2020, J Neurosci: gap junctions confirmed by re-imaging at 0.27 nm/pixel with goniometric tilt; oblique gap junctions and adherens look alike)"
  - "Papers:24016532.pdf (Marc et al. 2013, Front Neural Circuits: non-connections despite opportunity, where cells touch but never synapse)"
  - "Review site:q000978 (when to mark a Touch in RC1; asked 2026-12-06, open)"
---

# When to use Touch

When to mark a contact between two neurons as a Touch, a place where their membranes meet with no gap junction,
adherens junction or synapse, and how to mark it.

Why it matters: a Touch records that two cells meet but don't connect there. Two uses show in RC1. A contact that
looked like a gap junction but has no junction density, marked as a {term}`gap junction`, adds a coupling the tissue
doesn't have; marked as a Touch, it keeps the evidence that someone checked. And a place where two cells meet without
a synapse is evidence for a *non-connection*: the cells had the chance to connect and didn't, which says more about
the wiring than simply finding no synapse ([Marc et al. 2013](https://pubmed.ncbi.nlm.nih.gov/24016532/)).

```{admonition} Not settled for RC1
:class: warning

RC1's Touch type has no description, and no Touch has been added since 2020. Whether annotators should still mark
Touch, and for which of the two uses below, was asked on the review site on 2026-12-06 and is not yet answered.
Until it is, follow your project's rule, or ask your lab lead.
```

## What RC1's Touches are

| Use | Who and when | Typical cells | Example |
| --- | --- | --- | --- |
| A gap-junction or adherens candidate that has no density | The gap-junction study, 2015 to 2017 | Cone bipolar cells, AII amacrine cells | Touch 121216 / 121217, noted "Touch confirmed, no GJ, and no obvious density nor structure for adherens" after re-imaging with goniometric tilt |
| Two cells that meet where you might expect a synapse | 2011 to 2017 | Rod bipolar cells beside ganglion and amacrine cells | Touch 32764 / 32765 between rod bipolar cell 11044 and ganglion cell 15796 |

In both, each cell gets a Touch half, drawn as a line along its membrane, and the two halves are linked two-way.
Some are circles. Few Touches lie beside a gap junction on the same cell: a Touch marks a contact on its own, not a
part of a junction.

```{image} ../_static/figures/gap-junction-children/touch.jpg
:alt: Six electron micrographs from RC1 in two rows of three, yellow ticks pointing at the centre. Top row, sections 218 to 220: where three vesicle-filled processes meet, the membranes at the centre run close together and, on 219, labelled Y, look a little darker, like a junction seen at a slant. Bottom row, sections 188 to 190: two processes run side by side and their membranes stay close along a long stretch, labelled Y on 189, as thin lines without a dark plaque.
:target: ../_static/figures/gap-junction-children/touch.jpg
```

Top: Touch 121216 on `CBb5` cell 485 and 121217 on `CBb3n` cell 6155, section 219. Bottom: Touch 124062 on `CBb3` cell
57353 and 124063 on AII cell 5464, section 189, noted "Touch confirmed - no gap junction". Both were re-imaged at
high magnification with a tilted stage, which showed no junction density. `Y` is the type's code in RC1. Press
**F12** (**Goto Location**) and enter `1229322` to see the first.

% check: odata Locations(1229322)
```json
{"ID": 1229322, "ParentID": 121216, "Z": 219}
```

## Choose

1. Step through the sections of the contact with **Plus** and **Minus**, and one beyond each end, at high zoom
   ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).
2. A synapse on any section (vesicles at the membrane, a ribbon, a postsynaptic density): mark the synapse, not a
   Touch ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).
3. A thin, dark, single band where the membranes pinch together on a section cut straight across: a gap junction,
   **G**. A fuzzy density with a visible gap between the cells: an adherens junction, **A**. A slanted cut that could
   be either: [Tell an oblique gap junction from an adherens junction](tell-an-oblique-gap-junction-from-an-adherens-junction.md).
4. One of the two cells is glia: not a Touch
   ([Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md)).
5. The membranes meet, or run very close, on every section, with no density on either side: a Touch, if your project
   records such contacts (the warning above).
6. You can't tell whether there is density: **U** (Unknown) with a note saying what you saw, so that a reviewer, or a
   re-imaging, can settle it ([Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md)).

## Mark a Touch

1. Put the mouse on the contact and press **T** (**Annotate Touch**). Click points along your cell's membrane where
   it meets the other cell; double-click the last one.
2. When "Select Parent Structure" follows the mouse, click your cell.
3. Do the same on the other cell's membrane, and click that cell as parent.
4. Drag from one Touch line to the other. Two halves of the same type get a two-way link.
5. Continue both halves on each section where the contact shows (**Enter** with the mouse on a half)
   ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)).
6. If a re-imaging or a closer look decided it, say so in the structure's notes
   ([Label, tag and note a structure](label-tag-and-note-a-structure.md)).

**T** is the key in the repository's settings file. If **T** places nothing, or another type, find **Touch** under
**Cell** in the **Structure Types** tab ([Place a structure type that has no key](place-a-structure-type-that-has-no-key.md)).

## When you analyse contacts

- A Touch is not a connection. [Build a connectivity matrix](../tutorials/build-a-connectivity-matrix.md) leaves
  out links between Touch halves; if you count synapses or couplings from the structure links yourself, leave out
  type 229 too.
- The absence of a Touch doesn't mean two cells never meet: few annotators marked them, and none since 2020.
- To list them: `Structures?$filter=TypeID eq 229` ([Query annotations with OData](query-annotations-with-odata.md)).

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| **T** places nothing, or a different type | Your volume's settings file binds **T** to something else | Use the **Structure Types** tab |
| The drag from one Touch to the other doesn't snap | One half is a different type, or you dragged onto the cell | Drag from line to line; check both halves are Touch |
| A pair of cells shows as connected in your own count | Links between Touch halves were counted | Leave out type 229 |
