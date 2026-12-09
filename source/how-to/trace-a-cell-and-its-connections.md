---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnCreateStructure, OnContinueLastTrace, key table)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Pen/ActionSelectionCanvasControl.cs (LabelFor)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/Pen/PenInteractionLogExtensions.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/Pen/AnnotationOverlayPenFreeDrawCommandV2.cs (PossibleActions)
  - Viking-Net4.8:VikingChangelog.md (1.2.157)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/CreateStructureAction.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/PlaceOpenCurveCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/ResizeCircleCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkAnnotationsCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationActions.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationCircleView.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLineView.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLink_ContextMenuView.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/StructureLink_ContextMenuView.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Structure.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureGeneralPage.Designer.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/MergeStructuresForm.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/SplitStructuresForm.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UndoManager.cs
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Locations, LocationLinks, StructureLinks; 2026-12-06)"
  - "connectomes-docs:media/scripts/viking_clips/clips/continue-pen-linked-location.yaml"
  - "viking-net48:Clients/Viking/WebAnnotation/ViewModel/LocationLinksMenu.cs at 6f2b4887a"
---

# Trace a cell and its connections

How to place a cell in Viking, follow it from section to section, mark its synapses and gap junctions, link them to
the partner cells, and fix mistakes.

Saving anything you draw needs an account with annotation rights on the volume; an anonymous session can only look.
Ask the lab that runs the volume for one ([Connect to a volume and log in](connect-to-a-volume.md)); an
administrator grants the rights ([Manage users and permissions](manage-users-and-permissions.md)). If Viking is new to you, do [Your first Viking session](../tutorials/first-viking-session.md)
first: it shows what circles, arrows and links look like. Press **F1** at any time for the keys of the tool you are
in. The keys below are the defaults; a volume can ship its own hotkeys ([Keyboard shortcuts](../reference/viking/client/shortcuts.md)).

The traced cell is a chain of {term}`location`s joined by {term}`location link`s; its synapses and gap junctions are
{term}`child structure`s (each belongs to the cell it sits on, its {term}`parent structure`) joined to the partner
cell's by {term}`structure link`s. Every analysis of the circuit
reads those links ([How Viking is used to trace circuits](../explanation/viking.md)).

## Place a cell

1. Zoom in until you can see the cell's membrane.
2. Turn {term}`Pen Mode` on (strokes then draw outlines and links instead of panning: [Draw and correct cell outlines with Pen Mode](draw-outlines-pen-and-segmentation.md)): `*` on the keypad, **Shift+8**, or **Annotation → Pen Mode**. The status bar under the image
   reads **Pen On**.
3. Drag a closed loop along the cell's membrane, ending across its own start.
4. Release. A column of buttons appears on the right, one per favourite {term}`structure type` (the types you chose to
   keep as buttons: **F6**, or **Annotation → Choose Favorited Structure Types**). Click **Cell** (a favourite by
   default).

Other ways, in [Draw and correct cell outlines with Pen Mode](draw-outlines-pen-and-segmentation.md) and
[Get and accept a segmentation proposal](get-and-accept-a-segmentation-proposal.md): press **Tab** to let the
segmentation service outline a new structure from a brush mark, or, with Pen Mode off, press **C** (**Annotate Cell
with Circle**) over the middle of the cell, move the mouse to size the circle, and click.

Why it matters: the outline is where the cell is on this section, and its shape is the measured profile of the
process there. A circle records only a centre and a radius.

## Continue onto the next section

1. Press **=** (up) or **-** (down) to move to the next section. The cell's location on the section you left shows as
   a circle with an arrow.
2. In Pen Mode, draw a closed loop round the cell's profile, ending across its own start, and draw it through the
   arrow: start the stroke on the arrow, or let the loop run over it. A loop that only encloses the arrow offers
   nothing. Click **Linked location**: the outline is saved as a new location linked to the arrow's location.
   This works over the arrow of a circle as well as of an outline.
3. Or put the mouse on the cell's middle on this section and press **Enter** (or **F3**). A copy of the location you
   placed last (a circle of the same size, or the same outline or line) appears centred on the pointer; click to
   place it there (a left-drag moves it first). Viking links it to that location; moving or reshaping a location
   doesn't make it the last one. After a jump (**F11**, **F12**, a bookmark), [Where Enter and F3 continue from](../reference/viking/client/shortcuts.md#where-enter-and-f3-continue-from)
   says what **Enter**, **F3**, a click on empty tissue and **Backspace** do.
4. Or, with Pen Mode off, drag from the arrow circle to the cell's middle on this section and release: Viking places
   a circle there, linked to the arrow's location.

Repeat on every section. At a {term}`branch point` (where the process forks), continue each branch from the same location ([Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)).

Why it matters: each link says "the same cell continues here". A missed link splits the cell's skeleton in two, so
its length, branching and the synapses past the gap are no longer counted as one cell.

The pen route over a circle's arrow, then **Linked location** (12 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Linked location movie: a pen stroke from the arrow of cell 143's circle traces its membrane on RC1 section 43, then Linked location is chosen. Text version below." poster="../_static/figures/viking-clips/continue-pen-linked-location-still.png">
  <source src="../_static/figures/viking-clips/continue-pen-linked-location.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/continue-pen-linked-location.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/continue-pen-linked-location.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: RC1 section 43 over the soma of cell 143. The cell has a circle on section 42 and nothing yet on
section 43, so its location on 42 shows here as a purple circle with an arrow. In Pen Mode a thin stroke starts on
the arrow, runs straight up to the cell's membrane, follows the membrane all the way round and ends across the start
of the loop. When the pen lifts, a column of round buttons appears on the right: one per favourite structure type,
**New structure**, and **Linked location**. Choosing **Linked location** previews the loop, filled in blue, as cell
143's new location on section 43, linked to its circle on section 42. The recording saves nothing.

<!-- clip wanted: continue a cell onto the next section with Enter or the arrow drag; needs runner op key|drag. -->

## Link locations

When a cell was traced from two sides, or a link was missed, join two of its locations on neighbouring sections:

1. Turn Pen Mode off (`*` on the keypad, or **Shift+8**).
2. Drag from the location's link ring (between the centre and the edge of the circle) to the arrow of the other
   location, on the section above or below, and release. Over a valid target the line snaps and turns green.
3. In Pen Mode instead: start a stroke on the location, cross the other location's arrow, release, and click
   **Link {A} and {B}**, where A and B are the two location IDs.

The pen offers the link only for two locations of the same structure on different sections that are not linked
yet, and offers each link once.

<!-- clip wanted: Link locations between two unlinked locations of one cell; needs an unlinked pair checked by an annotator (cell 180's location 5785 is linked on both sides, so Viking offers nothing there), or runner op drag. -->

## Annotate a synapse

A chemical synapse is two child structures, one on each cell, joined by a structure link from the presynaptic side
to the postsynaptic side.

1. On the presynaptic cell, press the hotkey of the presynaptic type: **R** (**Annotate Ribbon Synapse**) at a ribbon,
   **S** (**Annotate Conventional Synapse**) at a conventional synapse.
2. Click points along the membrane of the release site; double-click to place the last point.
3. A line labelled "Select Parent Structure" follows the mouse. Click the presynaptic cell: the cell a synapse half
   sits on is its parent.
4. On the partner cell, press **Ctrl+R** (**Annotate Ribbon Post-Synaptic Density**) or **Ctrl+S**
   (**Annotate Conventional Post-Synaptic Density**), draw the line along its postsynaptic density, and click the
   partner cell as parent.
5. With Pen Mode off, drag from the presynaptic line (off its control points) to the postsynaptic line and release.
   The link runs from the structure you dragged from to the one you released on.
6. In Pen Mode instead: start on the presynaptic structure and scribble across to the postsynaptic one and back,
   crossing into it three times, then click **Link #{presynaptic} to #{postsynaptic}** (the two structure IDs).
   The pen offers only a link that dragging would accept: nothing for a pair already linked either way, and nothing
   to the structure itself, its parent, or a structure above that.

Check the direction before you go on: a link made the wrong way round is reversed by right double-clicking it and
choosing **Flip Direction** (it swaps which end is presynaptic). A middle double-click opens the same menu (on a pen, a side button set to **Middle
Click**: [Set up a pen tablet](set-up-a-pen-tablet.md)).

Why it matters: the direction is the direction of signal flow. A link drawn backwards makes the analysis read the
synapse as the partner driving this cell.

<!-- clip wanted: link a ribbon to its PSD; needs an unlinked, annotator-checked pair (R 847 is already linked to PSD 94623 at location 1058962, so Viking offers no one-way Link structures there), or runner op drag. -->

## Annotate a gap junction

A gap junction is two Gap Junction structures, one on each cell, joined by a two-way structure link.

1. On the first cell, press **G** (**Annotate Gap Junction**), click points along the junction, double-click the
   last one, and click the cell as parent.
2. Do the same on the partner cell.
3. With Pen Mode off, drag from one gap junction line to the other. Two structures of the same type get a two-way
   link.
4. In Pen Mode instead: scribble between them crossing into the other one four times (four passes make a two-way
   link, three a one-way link), then click **Link #{A} and #{B}** ("and" for a two-way link, "to" for one-way).

If the link shows one-way, right double-click it and choose **Bidirectional**.

Why it matters: current flows both ways through a gap junction. A one-way link would let the analysis pass signals
in one direction only.

<!-- clip wanted: link two gap junction halves; needs an unlinked, annotator-checked pair (G 11942 and G 11949 are already linked both ways), or runner op drag. -->

(change-a-structures-type)=
## Change a structure's type

Viking cannot change the type of a structure that is already saved: the **Type:** on a structure's **Properties**
page is read-only, and the type buttons the pen offers make a new structure, not a new type for the one under the
stroke.

Draw a new structure of the right type, link it, then delete the wrong structure in one step from the **Child
Structures** tab: [Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md).

To change only the shape of a location (circle, line, outline), right double-click it and use **Change Shape**, or see
[Draw and correct cell outlines](draw-outlines-pen-and-segmentation.md).

<!-- clip wanted: changing a structure's type; needs a Viking feature (no UI changes StructureObj.Type) -->

Why it matters: the type decides how analyses count a structure: a ribbon synapse counted as a conventional one
changes the cell's output in every export.

## Fix mistakes

| To | Do this |
| --- | --- |
| Delete a location | Right double-click it, **Delete**. Deleting a structure's last location deletes the structure, unless it has child structures. |
| Delete a location link | Right double-click a location the link joins, **Links**, the partner's row, **Delete Link**; **Go to** on the same row jumps to the partner ([how](move-or-delete-an-annotation-another-annotator-made.md)). |
| Delete a structure link | Right double-click the link, **Delete**. |
| Reverse a synapse link | Right double-click the link, **Flip Direction**. |
| Make a link two-way | Right double-click the link, **Bidirectional**. |
| Split a cell traced into a neighbour | Right double-click the location link where the wrong part starts, **Split structure**. In **Split Structures**, check the numbers in **Keep ID:** (keeps the cell's number) and **Split ID:** (becomes a new structure); swap them if the wrong side is in **Keep ID:**, then **Split**. Needs Review rights; without them, ask a reviewer. |
| Merge two structures that are one cell | **Annotation > Merge Structures**. Enter **Keep Structure ID:** and **Merge Structure ID:**, then **Merge**. The merge ID is lost. Review rights are enough. Details and undo: [Split or merge a cell](split-or-merge-a-cell.md). |
| Move a child to the right cell | Right double-click its location, **Change Parent...**, click the cell. |
| Undo | **Ctrl+Z**, while no other command runs. |

<!-- clip wanted: delete a location link and split; needs runner op menu -->
<!-- clip wanted: Ctrl+Z after a shape edit; needs runner op undo -->

**Ctrl+Z** undoes the last 50 edits of an existing location: shape changes (pen, control points), moves, shape
conversions, **Terminal** and **Off Edge**, **Give overlap to**, and moving or resizing a circle. It cannot undo creating or deleting a location,
a link or a structure, a merge or a split; those are saved at once. Undo history is lost when Viking closes.

Why it matters: a wrong merge joins two cells into one, so each inherits the other's synapses; a wrong split leaves
part of a cell, and its synapses, out of the cell's network.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `Cannot be the parent: {reason}` on the red "Select Parent Structure" line | The structure under the mouse cannot be the parent of this type, for example `a Glial Adjacency goes under a Cell, not a Conventional`. | Click the cell, not another child structure. |
| `Cannot link: these structures are already linked` beside a red line | The two structures are linked, in either direction. | Right double-click the existing link to flip it or make it two-way. |
| `Cannot link: these annotations are already linked` | The two locations are linked. | Nothing to do. |
| **Link refused**: `No link was made: {reason}.` | You released over a refused target. | Read the reason; see [Refusals](../reference/structure-types-and-links.md#refusals). |
| The pen offers no **Linked location** | The stroke does not cross the arrow (a loop that only encloses it offers nothing), or the loop is not closed. | Start the stroke on the arrow or run the loop over it, and end the stroke across its start. |
| The pen offers no structure link (**Link #{A} to #{B}** or **Link #{A} and #{B}**) | Fewer than three passes, the pair is already linked (either way), or dragging the link would be refused ([Refusals](../reference/structure-types-and-links.md#refusals)). | Scribble across again: three passes for one-way, four for two-way. For a linked pair, right double-click the link to flip it or make it two-way. |
| **Merge error**: `Merged structures must have the same type. Merged {B} is not a {A}` | Merge joins only structures of one type. | Check the two IDs. |
| `Location IDs must be from the same structure. Structure {A} not equal to {B}` in **Split Structures** | The two locations belong to different structures. | Right double-click a link of the structure you want to split. |
| **Delete structure**: `Deleting a structure that is not yours needs Review access to this volume; ask a reviewer of this volume to delete it.` | Someone else last edited the structure. | Ask a reviewer to delete it. |

More messages: [Viking error messages](../reference/viking-error-messages.md) and
[Structure types and links](../reference/structure-types-and-links.md#refusals).

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
