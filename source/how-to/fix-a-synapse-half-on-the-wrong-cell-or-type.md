---
page-kind: how-to
sources:
  - 'Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (_AddChangeParentMenu: shown when the structure has a parent or its type needs one; Delete)'
  - 'Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs (Change Parent mode: "Select New Parent", Parent refused, Parent not changed; saves at once)'
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/ParentStructureRule.cs (which types may be the parent)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UndoManager.cs (no undo entry for a parent change)
  - 'Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureGeneralPage.Designer.cs (Type: read-only)'
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Structure.cs (Delete on a structure's menu)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureDeletePrompt.cs (question and Review refusal)
  - 'Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs (Update(Structure[]): write rights; a deleted structure''s links are removed)'
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/TranslateLocationCommand.cs (Ctrl copies another line's shape)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (structure keys and preset tags; Shift+R, Shift+S, Shift+B, Shift+E tag keys)
  - 'Viking-Net4.8:VikingChangelog.md (1.2.157, not yet released: Change Parent..., parent type check)'
---

# Fix a synapse half on the wrong cell or of the wrong type

How to move a synapse or gap junction half to the cell it really sits on, and how to replace a half of the wrong
type, on every section it covers.

A half is one {term}`structure` with one line per section. Its parent (the cell) and its type belong to the
structure, not to each line, so a fix to either applies to all its sections at once. To spot these mistakes, see
[Find and fix common tracing mistakes](find-and-fix-common-tracing-mistakes.md); what each type looks like is in
[Recognise structures in the tissue](../explanation/recognise-structures.md).

Why it matters: the parent says which cell sends or receives the signal, and the type says how the analyses count
the contact. A half on the wrong cell moves a connection to another cell in every export; a ribbon synapse typed as a
conventional one changes the cell's output.

## Move a half to another cell (Viking 1.2.157 and later)

1. Right double-click any line of the half, on any section, and choose **Change Parent...**.
2. A line labelled "Select New Parent" follows the mouse. Move onto the right cell's circle or outline (on this
   section or the next) and click.

Viking saves the new parent at once. Every line of the half moves with it, on every section; its links to partner
halves, its tags and its notes stay. **Ctrl+Z** does not undo it: to go back, use **Change Parent...** again and click
the old cell.

Then check the link: run the script in [Find and fix common tracing mistakes](find-and-fix-common-tracing-mistakes.md)
for both cells. Moving a half often fixes a `both on one cell` line there.

**Change Parent...** is on the menu only for a structure that has a parent, or whose type needs one; a cell has none.
The parent must be of the type the half's type sits under (for synapse halves, a Cell), so another synapse half is
refused ([Structure types and links](../reference/structure-types-and-links.md)).

## Move a half to another cell (before Viking 1.2.157)

Older Viking cannot change a parent. Delete the half and draw it again:

1. Note the half's sections and partners: run the script in
   [Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md), "Check the sections
   of a synapse", with `synapse` set to its number. Note its tags and notes (right double-click a line,
   **Properties**).
2. Draw the half again on the right cell, on the same sections, and link it to the same partners (below, "Replace a
   half of the wrong type", steps 2 to 5, with the same type).
3. Delete the old half (below, "Delete the old half").

## Replace a half of the wrong type

Viking cannot change the type of a saved structure: **Type:** on its **Properties** page is read-only, and no menu
changes it. Place a new half of the right type and delete the old one.

1. **Note what the old half has.** Run the script in
   [Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md), "Check the sections
   of a synapse", with `synapse` set to the old half's number. It lists its sections and every linked partner. Copy
   its tags and notes from **Properties**.
2. **Place the new half on its first section.** Put the mouse on the membrane, press the key of the right type
   ([Keyboard shortcuts](../reference/viking/client/shortcuts.md)), for example **R** for Ribbon Synapse or **S** for
   Conventional. Click points along the density, double-click the last one, and click the cell as parent.
3. **Continue it on the old half's other sections.** Press **+** (or **-**), put the mouse on the density and press
   **Enter**. While the copy follows the mouse, hold **Ctrl** with the pointer on the old half's line: the copy takes
   that line's shape. Click to place it. Repeat on each section
   ([Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md)).
4. **Link the new half to each partner** the script listed, from the presynaptic side
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Annotate a synapse"). The old half's
   links don't carry over.
5. **Put back the tags and notes** from step 1, in **Properties**. If you changed a presynaptic half between ribbon
   and conventional, the partner's postsynaptic half may carry the tags its key preset: **Ctrl+R** presets `Bipolar`,
   `Ribbon`, `Glutamate`; **Ctrl+S** presets `Conventional`; **Ctrl+B** presets `Bipolar`, `Conventional`,
   `Glutamate`. With the mouse on the partner's line, **Shift+R**, **Shift+S**, **Shift+B** and **Shift+E** toggle
   `Ribbon`, `Conventional`, `Bipolar` and `Glutamate`. Whether your project keeps these tags in step is a convention:
   ask your lab lead.
6. **Delete the old half** (next section).
7. **Check** the new half with the script from step 1: the same sections and partners as before, and each link
   `one-way` from the presynaptic half (`two-way` for a gap junction or adherens).

## Delete the old half

1. Right double-click the cell's circle or outline, **Properties**, tab **Child Structures**. Click the **Name**
   header to sort by number.
2. Right-click the old half's row and choose **Delete**.
3. Viking asks `Delete {type} #{number} and its {n} locations?`. Check the number and click **Yes**.

Viking deletes the half, its line on every section and its links. This can't be undone. If someone else last edited
the half, Viking refuses with `Deleting a structure that is not yours needs Review access to this volume.`: tag the
cell **Needs Work**, write in its notes which half to delete and why, and ask a reviewer
([Work alongside other annotators](work-alongside-other-annotators.md)).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| No **Change Parent...** on the menu | Viking older than 1.2.157, or you right double-clicked a cell's circle, which has no parent. | Update Viking, or delete and redraw (above). Right double-click the half's line, not the cell. |
| `Cannot be the parent: {reason}` on the red line, then **Parent refused**: `That structure cannot be the parent: {reason}.` | The structure under the mouse is not of a type the half may sit under, for example another synapse half. | Move onto the cell's circle or outline. |
| The line does not snap to anything | The pointer is over a line of the half itself, or over no annotation. | Move onto the cell, on this section or the next. |
| **Parent not changed**: `The server did not confirm the new parent of structure {number}, so it was probably not changed (it was #{old}).` | The connection failed, or you have no write rights on the volume. | Check your connection and sign-in, then try again. |
| **Delete structure**: `... was last edited by {user}. Deleting a structure that is not yours needs Review access to this volume.` | The half is someone else's. | Ask a reviewer (above). |
| The new half has no partners in a network export | Its links were not drawn again (step 4). | Run the check script and link each partner. |

<!-- media wanted: RC1 Change Parent... on a half placed on the wrong cell, the "Select New Parent" line, a red refusal
over another synapse half, then the click on the right cell; needs runner op menu and Viking 1.2.157 (record mode saves
nothing). -->
