---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureDeletePrompt.cs (MayDelete, Question, RefusalMessage, LastLocationRefusalMessage)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationActions.cs (UpdateCircleLocationCallback undo step)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Structure.cs (Delete)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete, Change Parent...)
  - Viking-Net4.8:Clients/WebAnnotationModel/Store/StructureStore.cs (CheckForOrphan)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/StructureLink_ContextMenuView.cs (Delete)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLink_ContextMenuView.cs (Delete Link)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/LinkStructureToParentCommand.cs (Change Parent)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/VolumeAccessRoles.cs (HasReviewAccess)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UndoManager.cs
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs (DemandWritePermissions, Merge, Split)
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/StructureExtensions.cs (Sync sets Username)
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (Sync sets Username)
  - Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Location_delete trigger)
  - Viking-Net4.8:VikingChangelog.md (1.2.142, 1.2.157)
  - viking-net48:Clients/Viking/WebAnnotation/ViewModel/LocationLinksMenu.cs at 6f2b4887a
  - viking-net48:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs at 6f2b4887a
---

# Move or delete an annotation another annotator made

When to fix someone else's location, link or structure yourself, when to ask them or a reviewer, and how to leave the
request where they will see it.

Viking does not lock annotations to the person who made them. Anyone with **Annotate** rights on the volume can move,
reshape or delete any location and any link; only deleting a whole structure, and splitting or merging, are kept for
the structure's last editor or a reviewer. The rules below are what keeps a team's tracing consistent.

Why it matters: the other annotator may know something you don't (a branch they are halfway through, a contact they
checked on the adjacent sections). A change they don't see can be undone by their next save, or can quietly cut a
cell or a synapse out of every analysis that reads the links.

## Decide: fix it, or ask

| What is wrong | Fix it yourself | Ask first |
| --- | --- | --- |
| A location sits a little off the process, or its circle is the wrong size | Yes: move or resize it. | The cell is tagged `In Progress` by someone else. |
| A location link that skips into a neighbouring cell | Delete the link if you are sure. | The wrong part has many locations: it needs a split, which needs Review rights. |
| A synapse or gap junction half on the wrong cell | **Change Parent...**, if you are sure which cell it belongs to. | You are not sure which cell it belongs to. |
| A child structure of the wrong type | Only if you last edited it, or you have Review rights: the fix is a new structure, then a delete of the old one ({ref}`change-a-structures-type`). | Otherwise: someone else last edited it. |
| A structure link the wrong way round, or one-way where it should be two-way | Yes: **Flip Direction** or **Bidirectional**. | You are not sure which side is presynaptic. |
| A whole structure that should not exist (a duplicate, a mistaken cell) | Only if you are its **Last Editor**, or you have Review rights. | Otherwise. |
| Two pieces that are one cell, or one cell that is two | Only with Review rights. | Otherwise. |
| You disagree with how something was classified | No. | Always: write a note (below). |

When in doubt, ask. A note costs nothing; an annotation deleted by mistake can't be undone in Viking
([Undo an edit or get back a deleted annotation](undo-an-edit-or-get-back-a-deleted-annotation.md)).

## 1. Find out who made it and whether they are still on it

1. Look at the tags under the cell's number. `In Progress: <user name>` means that person is tracing it now
   ([Work alongside other annotators](work-alongside-other-annotators.md)).
2. Right (or middle) double-click a location of the structure, **Properties**:
   - **Locations** tab, **Last Editor** and **Modified (UTC)**: who last changed each location, and when. A server-side
     position refresh also changes **Modified (UTC)** without changing **Last Editor**.
   - For a child structure: the cell's **Child Structures** tab, **Last Editor** column.
3. Read the cell's **Notes** tab: the person may already have written why it looks this way.

A structure records only its last editor, not who created it. The server sets **Last Editor** to you whenever you
save a change to the structure (label, tags, notes, parent) or to a location (shape, position, tags, **Terminal**,
**Off Edge**). Refreshing positions does not change it.

## 2. Ask, or leave a note

If the person is reachable, ask them directly, with the cell number or a position (press **Ctrl+C** with the mouse
on the spot; [Share a location](share-a-location.md)).

If not, leave the request on the cell itself:

1. Right double-click a location of the cell, **Properties**, tab **Notes**.
2. Add a line at the end, with the date, your user name, the position and what you think is wrong, for example
   `<date> <your initials>: X: 64047.3 Y: 51000.9 Z: 3 DS: 2.00 location link jumps into the neighbouring cell; split here?`
   (the position pasted with **Ctrl+V** after **Ctrl+C**, or a location number).
3. Click **OK**.
4. Press **F9** for `Needs Work: <your user name>` so the cell shows up in a reviewer's list
   ([Label, tag and add notes](label-tag-and-note-a-structure.md), "Write notes" and "Add or remove tags").

Add to the notes; don't replace them. Viking saves the whole notes field from its own copy, so if the other person is
editing the same notes at the same time, the later save wins
([Work alongside other annotators](work-alongside-other-annotators.md), "What happens when two people edit the same
thing").

For a doubt about what a contact *is* rather than who should fix it, use the Unknown type or the Questionable tag
instead: [Unknown, Questionable or a note](use-unknown-structure-the-questionable-tag-or-a-note.md).

## 3. Move or reshape a location

Anyone with Annotate rights can do this, on any location.

1. Drag the centre of the circle to move it, or its edge to resize it. Redraw an outline or line with the pen
   ([Draw outlines](draw-outlines-pen-and-segmentation.md)).
2. If you changed someone else's location on a cell they are tracing, add a note saying what you changed.

**Ctrl+Z** undoes your edits and moves of an outline or line, and moving or resizing a circle
([Undo an edit or get back a deleted annotation](undo-an-edit-or-get-back-a-deleted-annotation.md)).

To move a whole child structure (a synapse half) to another cell, see
[Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md):
**Change Parent...**.

## 4. Delete a location or a link

Anyone with Annotate rights can delete any location or link, except a structure's last location (below). Viking does
not ask first: the delete is saved at once, and Viking does not keep them.

| To delete | Do this | What else goes |
| --- | --- | --- |
| A location | Right double-click it, **Delete**. | Its location links. If it was the structure's last location, the structure too, unless the structure has child structures. |
| A location link | Right double-click a location the link joins, point at **Links**, choose the partner's row, then **Delete Link**. | Nothing. |
| A structure link | Right double-click the link, **Delete**. | Nothing; both halves stay. |

A location with links has a **Links (section: location)** submenu. It has one row per linked location, labelled `<section>: <ID>` and sorted by section, then ID. Each row has **Go to** and **Delete Link**. A partner Viking cannot read shows as `?: <ID>` with **Go to** greyed out; **Delete Link** still works.

Example, RC1: right double-click location 883595 on section 0, point at **Links**, then at `170: 883594`, and choose **Delete Link**. The submenu also lists links to far sections, which Viking never draws.

Less common: right double-click the link's line, or the arrow inside a location, and choose **Delete Link**.

Deleting a structure's last location deletes the structure too; a structure that still has child structures (a
cell with synapses, for example) is kept, with its children and no locations. Viking runs the same check as in
step 5 first: if you are not the structure's **Last Editor** and have no Review rights, it refuses with
`This is the last location of {type} #{number}; deleting it would delete the structure. {type} #{number} was last edited by {user}. Deleting a structure that is not yours needs Review access to this volume; ask a reviewer of this volume to delete it.`
Leave a note and ask instead (step 2). The annotation server
checks only Annotate (write) rights on this delete, so another program can still do it: don't use
it to get around step 5.

## 5. Delete a whole structure

1. Right double-click a location of the structure, or right-click its row in a **Child Structures** or **Structures**
   list, and choose **Delete** on the structure.
2. If you are its **Last Editor**, or you have Review rights on the volume, Viking asks
   `Delete {type} #{number} and its {n} locations?` and says that it cannot be undone. Check the number and click
   **Yes**.
3. Otherwise Viking refuses with
   `{type} #{number} was last edited by {user}. Deleting a structure that is not yours needs Review access to this volume; ask a reviewer of this volume to delete it.`
   Leave a note and the **Needs Work** tag (step 2), and ask that user or a reviewer.

The structure, every location of it on every section, and its links are erased.

## 6. Split or merge

Both need Review rights; the server refuses them without. How: [Split or merge a cell](split-or-merge-a-cell.md).
Without Review rights, write the split point or the two numbers in the cell's notes and tag it **Needs Work**.

## For reviewers

With Review rights you can do every step above on anyone's work. Before you change another annotator's cell:

1. Read its notes and tags, as in step 1.
2. Make the change, and say in the notes what you changed and why, so the annotator learns from it.
3. Follow up on the annotator's later work in the **Review Changes** tab
   ([Watch others' edits with the review feed](watch-others-edits-with-the-review-feed.md)).

Who has which rights: [Manage users and permissions](manage-users-and-permissions.md).

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `{type} #{number} was last edited by {user}. Deleting a structure that is not yours needs Review access to this volume; ask a reviewer of this volume to delete it.` | Someone else saved the structure last. | Ask that user or a reviewer (step 2). |
| `{type} #{number} has no recorded user. Deleting a structure that is not yours needs Review access to this volume; ask a reviewer of this volume to delete it.` | The structure has no **Last Editor** (old data). | Ask a reviewer. |
| `This is the last location of {type} #{number}; deleting it would delete the structure. ...` | You deleted a structure's only location, and you may not delete the structure (step 4). | Ask its **Last Editor** or a reviewer (step 2). |
| Your move or reshape is back as it was | The other annotator saved the same location from an older copy. | Check **Last Editor** on the **Locations** tab, talk to them, then fix it again. |
| A whole structure disappeared after you deleted one location | It was the structure's last location. | It can't be restored in Viking; see [Undo an edit or get back a deleted annotation](undo-an-edit-or-get-back-a-deleted-annotation.md). |
| No **Review Changes** tab, Split and Merge refused | Your session has no Review rights on this volume. | Ask the volume's administrator. |

More: [Work alongside other annotators](work-alongside-other-annotators.md),
[Viking error messages](../reference/viking-error-messages.md).
