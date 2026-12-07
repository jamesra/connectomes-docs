---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (G Annotate Gap Junction, A Annotate Adherens, Ctrl+A Annotate Peri GJ Adherens, C, F4; open-curve shapes)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkAnnotationsCommand.cs (a link between two structures of one type is two-way)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/StructureLink_ContextMenuView.cs (Flip Direction only on one-way links, Bidirectional checked, Delete)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnContinueLastTrace)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/TranslateLocationCommand.cs (Ctrl copies another curve's shape)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/Pen/AnnotationOverlayPenFreeDrawCommandV2.cs (PossibleActions)
  - "Papers:32332119.pdf (Sigulinsky et al. 2020, J Neurosci: gap junction appearance, oblique gap junctions look like adherens, adherens junctions immediately adjacent to gap junctions, Fig. 2H and 6)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures 59670, 59671, 95288, 95289, 160650 to 160653 with Locations and StructureLinks; Structures of TypeID 260 and their links; 2026-12-06)"
---

# Trace a gap-junction partner from start to finish

How to take a gap junction on your cell to a finished pair: the partner's half on every section, one two-way link,
and the adherens junctions beside it.

A {term}`gap junction` is two Gap Junction structures, one on each cell, joined by a two-way {term}`structure link`.
This page goes through the whole junction. Its sister page,
[Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md), covers
finding unlinked halves and starting a new partner cell for any synapse type; the line on each section is in
[Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md).

Why it matters: current flows both ways through a gap junction, so the coupled cells act on each other. Only a linked
junction has a known partner cell; an unlinked half is left out of every coupling network
([Map a gap-junction coupling network](map-a-gap-junction-coupling-network.md)). A one-way link lets the analysis pass
signals in one direction only, and an adherens junction marked as a gap junction adds a coupling that does not exist.

## The example: cell 180 and AII cell 6169

RC1 cell 180 (`CBb6`) is coupled to AII amacrine cell 6169 (`GAC Aii`) by gap junction 59671 / 59670, with an
adherens junction 95288 / 95289 next to it (checked 2026-12-06):

| Structure | Type | Cell | Sections |
| --- | --- | --- | --- |
| 59671 | Gap Junction | 180 | 295 to 300 |
| 59670 | Gap Junction | 6169 | 295 to 300 |
| 95288 | Adherens | 180 | 297 to 301 |
| 95289 | Adherens | 6169 | 297 to 301 |

Each pair has one two-way link, and each half has one line on every section of its pair. **Goto Location** (**F12**),
`784061`, opens cell 180's half on section 299. Its record in the volume's OData service:

% check: odata Locations(784061)
```json
{"ID": 784061, "ParentID": 59671, "Z": 299}
```

## 1. Make sure it is a gap junction

Step through the sections of the contact (**+**, **-**). Where the junction is cut straight across, the two membranes
pinch together into one thin dark band with no space between the cells. Cut at a slant, a gap junction looks like an
adherens junction, so call it a gap junction only where at least one section shows it cut straight across
([Recognise structures in the tissue](../explanation/recognise-structures.md), "Gap junction" and "Adherens";
[Sigulinsky et al. 2020](https://pubmed.ncbi.nlm.nih.gov/32332119/)).

Note the first and last section where the junction shows. Both halves go on all of them.

## 2. Find the partner cell

Look across the junction at the profile on the other side. If it has a circle or outline with a number, that cell is
the partner. If not, follow the profile a few sections up and down; if no number appears, start the partner cell as
in [Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md), "Is
the partner already traced?" and "Start the partner and link it", step 1.

## 3. Place your cell's half on every section

1. On the first section of the junction, put the mouse at one end of it and press **G** (**Annotate Gap Junction**).
2. Click points along your cell's membrane at the junction; double-click the last one.
3. When the line labelled "Select Parent Structure" follows the mouse, click your cell.
4. Press **+** to the next section, put the mouse on the junction and press **Enter**. Fit the copy (left drag moves,
   right drag turns, the wheel changes the length) and release to place it
   ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md), "Continue a half
   onto the next section").
5. Repeat to the last section of the junction.

## 4. Place the partner's half on the same sections

Go back to the first section and place the partner's half with **G**, clicking the **partner** cell as parent. Then
continue it section by section as in
[Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md#put-the-partner-half-on-the-same-sections)
(**Ctrl** copies the shape of your cell's half). Unlike a chemical synapse, both halves of a gap junction go on every
section of the junction.

The parent click decides which cell the half belongs to. A half on the wrong cell is moved with **Change Parent...**
(right double-click the line; Viking 1.2.157, [not yet released](install-viking.md#viking-versions)) or deleted and placed again
([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Fix mistakes").

## 5. Link the two halves once

1. Turn Pen Mode off (`*` on the keypad, or **Shift+8**).
2. On any section, drag from your half's line (off its control points) to the partner's line and release. Both are
   Gap Junctions, so Viking makes the link two-way; it does not matter which way you drag.
3. Check it: right double-click the link. **Bidirectional** is checked and there is no **Flip Direction**. If
   **Flip Direction** is there, the link is one-way: click **Bidirectional**.

One structure link joins the two halves on every section. Don't link them again on other sections: from Viking 1.2.157 it answers
`Cannot link: these structures are already linked` (before, the line stays white and nothing is said).

## 6. Mark the adherens junctions beside it

Adherens junctions often sit right next to a gap junction, sometimes on the same sections
([Sigulinsky et al. 2020](https://pubmed.ncbi.nlm.nih.gov/32332119/), Fig. 2H). They hold the membranes together and
carry no current, so they are marked as their own pair, not as part of the gap junction.

Use the adherens type your volume defines ([Structure types belong to the volume](../explanation/annotation-conventions.md#structure-types-belong-to-the-volume)).
For example, RC1 has two, and annotators have used both beside gap junctions:

| RC1 type | Key | RC1 example (checked 2026-12-06) |
| --- | --- | --- |
| Adherens | **A** (**Annotate Adherens**) | 95288 (cell 180) and 95289 (cell 6169), sections 297 to 301, beside gap junction 59671 / 59670 |
| Peri GJ Adherens | **Ctrl+A** (**Annotate Peri GJ Adherens**) | 160652 (cell 5501, `CBb3`) and 160653 (cell 108856), sections 236 to 240, around gap junction 160650 / 160651 on sections 237 and 238 |

Place and link them as in steps 3 to 5, with the adherens key instead of **G**. Two halves of the same type also get
a two-way link.

## 7. Check the pair

Run the script in [Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md),
"Check the sections of a synapse", with `synapse = 59671` (or your half's number). For the example it prints:

```text
59671 on cell 180: sections [295, 296, 297, 298, 299, 300]
59670 on cell 6169: sections [295, 296, 297, 298, 299, 300]
  two-way link 59670 -> 59671; both halves on [295, 296, 297, 298, 299, 300]
```

A finished pair shows `two-way`, the same sections for both halves, and no `none on [...]`. For a whole cell, the
script in [Find and fix common tracing mistakes](find-and-fix-common-tracing-mistakes.md) lists every gap junction
linked one way and every link with both halves on one cell.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `Cannot be the parent: {reason}` on the red "Select Parent Structure" line (Viking 1.2.157 and later) | You clicked the other half or another child structure. | Click the cell's circle or outline. |
| `Cannot link: these structures are already linked` beside a red line (Viking 1.2.157 and later) | The halves are linked already, perhaps one way. | Right double-click the link and check **Bidirectional**. |
| The link's menu shows **Flip Direction** | The link is one-way, often from older tracing. | Click **Bidirectional**. |
| **Link refused**: `No link was made: {reason}.` (Viking 1.2.157 and later) | Often one half has the wrong parent, so both halves are on one cell. | Read the reason; see [Refusals](../reference/structure-types-and-links.md#refusals). |
| **Enter** continued your cell's half when you meant the partner's | **Enter** continues the location you placed last. | Right double-click the wrong line, **Delete**; drag from the partner half's arrow circle instead. |
| The script prints `none on [...]` for one half | That half has no line on those sections. | Go to each listed section and add the line, or check for damage ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)). |

<!-- media wanted: RC1 gap junction 59671 / 59670 between cell 180 and AII cell 6169 on section 299 (location 784061),
then stepping to 297 where adherens 95288 / 95289 sits beside it; the opening frames can reuse the
gap-junction-sections clip pattern (open by location_id, section steps). -->
