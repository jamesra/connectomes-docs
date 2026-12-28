---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (create actions and hotkeys C, R, S, B, G, Ctrl+R, Ctrl+S, Ctrl+B, F4)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/CreateNewStructureCommand.cs (LastEditedAnnotationID)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/CreateNewLinkedLocationCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs (LastEditedAnnotationID, CanContinueLastTrace)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnContinueLastTrace, OnMouseDown, ReturnToLastEditedLocation, key table)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/StructureLabelsBase.cs (IsLastEditedAnnotation pulse)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationActions.cs (CREATELINKEDLOCATION for circles and lines)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/RotateTranslateScaleCommand.cs (right drag rotates)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkAnnotationsCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureChildStructuresPage.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureRow.cs (NumLinks)
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(180)/Children with SourceOfLinks and TargetOfLinks; Structures(31273); Locations(469672); 2026-12-06)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Start a partner cell from an unlinked synapse half

How to go from a synapse or gap junction half that has no partner to a new, linked partner cell you can trace.

A synapse is two child {term}`structure`s, one on each cell, joined by a {term}`structure link`. When only one cell
is traced, its half has no link: the synapse is in the database but in no network export. This page finishes the
synapse by starting the partner cell. When the partner cell is already traced, you only add its half and the link
([Review a finished cell](review-a-finished-cell.md), check 5).

Why it matters: the link is what puts the synapse in the circuit. An unlinked half says "this cell makes a synapse
here" without saying onto what, so every partner count and every motif search skips it
([Find the partner classes of a cell class](find-the-partner-classes-of-a-cell-class.md)).

You need annotation rights on the volume. Before you start a new cell, check that nobody else is starting it from the
same synapse ([Pick a cell to trace and hand it on](pick-a-cell-and-hand-it-on.md)).

## Find an unlinked half

1. Right double-click any location of the traced cell and click **Properties**.
2. Open the **Child Structures** tab and click **Num Links** to sort. Rows with `0` are halves with no structure link.
   The **Type** column says which kind each is.
3. Double-click a row of a synapse or gap junction type. Viking goes to that half.

Example: RC1 cell 180 (`CBb6`) has ribbon synapse 31273 on sections 277 and 278 with no link (checked
2026-12-06). Its location on section 278 is 469672: **Go to Location ID** (**F12**), `469672`. The
ribbon's record in the volume's OData service:

% check: odata Structures(31273)
```json
{"ID": 31273, "ParentID": 180, "TypeID": 73}
```

Many child types never link (organelles, boundaries, markers); skip those rows
({ref}`Structure types and links, "Which types may link" <which-types-may-link>`).

## Is the partner already traced?

Look across the membrane from the half, at the profile on the other side of the synapse.

| What you see in the partner profile | What to do |
| --- | --- |
| A circle or outline with a number | The partner is traced here. Add its half and the link: steps 2 to 4 below, with that cell as parent. |
| No annotation, but a circle with an arrow | The partner is traced on the next section. Drag from the arrow into the profile to place its location here, then steps 2 to 4. |
| Nothing | Press **=** and **-** a few sections each way, following the profile. If a number appears, that cell is the partner: trace it back to the synapse from there. If none appears, start a new cell (step 1). |

Starting a new cell on a process that is already traced elsewhere makes one cell under two numbers; it is fixed by a
merge, which needs Review rights ([Split or merge a cell](split-or-merge-a-cell.md)).

## Start the partner and link it

Do this on the section where the synapse is clearest.

1. **Place the partner cell.** Put the mouse on the middle of the partner profile and press **C**. Size the circle to
   the largest that fits inside the membrane (move the mouse), then click. Viking gives the new cell a number. Or use
   **Tab** or a Pen Mode loop ([Draw and correct cell outlines](draw-outlines-pen-and-segmentation.md)).
2. **Place the partner half.** Choose the key by the half you started from. The types and keys below are RC1's, as
   an example; your volume's type list decides which partner type goes with which
   ([Structure types belong to the volume](../explanation/annotation-conventions.md#structure-types-belong-to-the-volume)).

   | The unlinked half is | Partner half | Key on the partner |
   | --- | --- | --- |
   | Ribbon Synapse | Postsynapse, tagged `Bipolar`, `Ribbon`, `Glutamate` | **Ctrl+R** |
   | Conventional | Postsynapse, tagged `Conventional` | **Ctrl+S** |
   | BC Conventional Synapse | Postsynapse, tagged `Bipolar`, `Conventional`, `Glutamate` | **Ctrl+B** |
   | Postsynapse, from a ribbon | Ribbon Synapse | **R** |
   | Postsynapse, from a conventional synapse | Conventional | **S** (**B** if the partner is a bipolar cell) |
   | Gap Junction | Gap Junction | **G** |

   Click points along the partner's membrane opposite the half you started from; double-click the last point. When the
   line labelled "Select Parent Structure" follows the mouse, click the new cell.
3. **Link the two halves.** With Pen Mode off, drag from the presynaptic half to the postsynaptic half and release.
   The link runs from the half you drag from, so always drag from the presynaptic side. For a gap junction the link is
   two-way, whichever way you drag. In Pen Mode, scribble across instead
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Annotate a synapse").
4. **Check it.** Right double-click the link: **Flip Direction** if it points from the postsynaptic half; for a gap
   junction, **Bidirectional** if it shows one-way.

## Add the half on the other sections

If the half you started from spans several sections, give the partner half a line on each section where its own
density is. The partner half is the location you placed last, so **Enter** on the next section continues it; do this
before you trace the new cell (below). The steps, including **Ctrl** to copy the shape of the half already there:
[Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md#put-the-partner-half-on-the-same-sections).
The structure link from step 3 already joins the halves on every section.

## Trace the new cell away from the synapse

The trap here: **Enter**, **F3** and a left click on empty tissue continue the location you placed last, and after
you place the partner half that is a location of the **half**, not of the cell. Pressing **Enter** in the partner profile
on the next section would add a location to the synapse half, not to the cell. The number of the location **Enter**
will continue pulses; check it before you press.

1. Go to a section next to the cell's first location.
2. Drag from the cell's arrow circle into its profile and release. Viking places a circle there, linked to the cell,
   and that circle is now the location you placed last.
3. Go on with **=** or **-** and **Enter** as usual ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).
4. Claim the cell: mouse on a location, **F4** for `In Progress` (on RC1: no key, [RC1's keys](https://github.com/jamesra/Viking/blob/dev/guides/explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md#rc1s-keys-that-differ-from-the-repo-file)), and write in the **Notes** tab which synapse you
   started it from, for example "started from ribbon 31273 of cell 180"
   ([Pick a cell to trace and hand it on](pick-a-cell-and-hand-it-on.md)).

If you added a location to the half by mistake, right double-click it and **Delete** it.

**Backspace** goes back to the location you placed last, wherever it is.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `Cannot be the parent: {reason}` on the red "Select Parent Structure" line | You clicked something that cannot be the parent, such as the half itself or another child. | Click the new cell's circle. |
| **Enter** in the partner profile placed a line, not a circle | The location you placed last is the partner half. | Right double-click the line, **Delete**; drag from the cell's arrow instead. |
| `Cannot link: these structures are already linked` beside a red line | The two halves are linked already, perhaps the other way round. | Right double-click the link: **Flip Direction** or **Bidirectional**. |
| **Link refused**: `No link was made: {reason}.` | Often the partner half was given the wrong parent, for example the first cell instead of the new one. | Read the reason; see [Refusals](../reference/structure-types-and-links.md#refusals). |
| **Num Links** still shows `0` | The tab may have loaded before the link was made. | Close and reopen **Properties**. |
| Two numbers on one profile a few sections away | The partner was traced already under another number. | Ask a reviewer to merge them ([Split or merge a cell](split-or-merge-a-cell.md)). |

<!-- media wanted: RC1 ribbon 31273 of cell 180 on section 278 (location 469672): the unlinked ribbon, then the partner profile across the cleft; a write-free recording needs runner ops for C, Ctrl+R and the link drag (not in viking_clips yet). -->
