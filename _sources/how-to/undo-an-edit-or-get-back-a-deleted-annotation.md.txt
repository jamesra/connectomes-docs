---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UndoManager.cs (MaxEntries, only in-place location edits)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (UndoLastEditIfIdle, Ctrl+Z key binding)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationActions.cs (Move and Edit Shape undo for outlines; UpdateCircleLocationCallback pushes "Move"/"Resize" from 365c359f9; UpdateLineLocationCallback pushes "Move"/"Edit Shape" for lines, 91034b3ca)
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs, LocationShapeUpdate.cs, UI/AnnotationOverlay.cs SaveReshape (undo steps 'Convert to Circle', 'Convert to Polygon', 'Segment to Polygon', 'Resegment', 'Change Shape'; e50157dd5)"
  - Viking-Net4.8:VikingChangelog.md (1.2.157)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/ChangeContourAction.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/ChangeTypeAction.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Actions/CutHoleAction.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/CellOverlap/AssignOverlapAction.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/RetraceAndReplacePathCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/ToggleLocationIsTerminalCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Delete, Terminal, Off Edge)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureDeletePrompt.cs (Question)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/StructureLink_ContextMenuView.cs (Delete, Flip Direction)
  - Viking-Net4.8:Clients/WebAnnotationModel/Store/StructureStore.cs (CheckForOrphan)
  - Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Location_delete trigger)
  - Viking:Servers/AnnotationDatabase/dbo/Tables/DeletedLocations.sql
---

# Undo an edit or get back a deleted annotation

What **Ctrl+Z** puts back, how to redo by hand what it doesn't, and what to report when a structure was deleted.

Every edit in Viking is saved to the volume's database at once; there is no "discard changes". **Ctrl+Z** reverts
only changes to an existing location's shape and marks. Anything created or deleted (a location, a link, a structure)
stays created or deleted until someone puts it back.

Why it matters: a lost location link splits a cell's skeleton in two, and a lost structure link removes a synapse
from every connectivity count. Put it back before you move on, while you still know where it was.

## 1. Try Ctrl+Z first

Press **Ctrl+Z** with no other command running (no drag, no pen stroke in progress). Each press reverts the newest
recorded edit, up to 50, in this Viking session.

| Ctrl+Z reverts | Ctrl+Z does not revert |
| --- | --- |
| Pen and control-point edits of an outline, retracing its boundary, redrawing a line with the pen (**Replace line**), and mouse edits of a line's points, width or position ([Reshape a synapse line](reshape-a-synapse-line-points-and-width.md)) | Creating or deleting a location |
| Moving an outline | Creating or deleting a location link or structure link |
| Moving or resizing a circle | **Flip Direction**, **Bidirectional** |
| Converting a location's shape: a pen loop or stroke (**Convert <ID> to polygon**, **Convert <ID> to line**), **Change Shape > Circle**, **Convert to Polygon**, **Segment to Polygon...**, **Resegment...** and the shape keys ([Convert a location's shape](convert-a-locations-shape-circle-outline-line-and-what-it-keeps.md)) | Creating or deleting a structure |
| Cutting a hole in an outline | **Change Parent...**, split, merge |
| **Terminal** and **Off Edge** marks | Labels, tags, notes, confidence, verified |
| **Give overlap to** | |

The history is lost when Viking closes. Paint mode and the pen keep their own **Ctrl+Z** while they run
([Draw outlines](draw-outlines-pen-and-segmentation.md)).

**Ctrl+Z** puts back the shape you saw before your edit, even if someone else has changed the location since. Check
**Last Editor** on the cell's **Locations** tab first when you share the cell
([Work alongside other annotators](work-alongside-other-annotators.md)).

## 2. Redo by hand what Ctrl+Z can't

| What went wrong | Put it back |
| --- | --- |
| Deleted a location link | Link the two locations again ([Trace a cell and its connections](trace-a-cell-and-its-connections.md), "Link locations"). |
| Deleted a location | Place it again on that section and link it to the locations above and below. Its own links went with it. |
| Deleted a structure link | Drag the link again, from the presynaptic half to the postsynaptic one ({ref}`which-types-may-link`). |
| **Flip Direction** or **Bidirectional** by mistake | Right double-click the link and choose it again, or the other one. |
| **Change Parent...** to the wrong cell | **Change Parent...** again and click the right cell ([Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)). |
| Removed a tag or overwrote notes | Add the tag or the text again ([Label, tag and add notes](label-tag-and-note-a-structure.md)). |
| A split or a merge | [Split or merge a cell](split-or-merge-a-cell.md), "Undo a split or a merge". |

A location put back by hand gets a new location number. Bookmarks and notes that named the old number no longer go
to it.

## 3. A whole structure was deleted

Deleting a structure erases it and every location of it on every section, with its links. It happens through
**Delete** on the structure, or by deleting its last location (a structure with child structures is kept then).
Viking cannot bring it back. Deleting a location or a
link is saved at once, without a question. Deleting a structure's last location needs the same
rights as deleting the structure
([Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md), step 4).

1. **A child structure with a few locations** (a synapse half, a gap junction half): place it again on its cell, on
   each section, and link it to its partner
   ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)). It gets a new number.
2. **A cell, or anything too large to redraw**: stop editing near it, and report it at once to the volume's
   operator, in one message:
   - the volume, for example `RC1`;
   - the structure number and type (the delete question named them: `Delete {type} #{number} and its {n} locations?`);
   - the time of the delete, with your time zone;
   - your user name;
   - a position near it ([Share a location](share-a-location.md)).

   The database owner may be able to read the structure back from the database's change history or from a backup
   ([Recover annotation history from change data capture](recover-annotation-history-from-change-data-capture.md),
   [Restore one volume's annotation database after a bad edit](restore-a-volume-annotation-database.md)). Neither is
   quick, and later edits near it make it harder, so report it the same day.

Before you delete anything large, check the number in the delete question. If you didn't make the structure, read
[Move or delete an annotation another annotator made](move-or-delete-an-annotation-another-annotator-made.md) first.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| **Ctrl+Z** does nothing | The last edit is not one it records (see the table in step 1), the history is empty, or a command is running. | Press **Esc** to end the command; otherwise redo it by hand (step 2). |
| **Ctrl+Z** undid a different edit from the one you meant | It reverts the newest recorded edit first; edits it doesn't record are skipped. | Press **Ctrl+Z** again for the earlier one; redo the rest by hand. |
| **Ctrl+Z** brought back an old shape over someone else's newer one | It restores the shape from before your edit. | Ask them; redraw their shape. |
| Orange numbers (loose ends) on both sides of a gap in a cell, after a delete | A location in the middle was deleted, and its links went with it. | Place the missing location and link both sides (step 2). |
| A structure is gone after you deleted one location | It was the structure's last location. | Step 3. |

More messages: [Viking error messages](../reference/viking-error-messages.md).
