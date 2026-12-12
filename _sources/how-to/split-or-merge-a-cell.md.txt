---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLink_ContextMenuView.cs (Split structure: SplitID = link's lower location ID, KeepID = higher; from fa5be4d5c / 1.2.157 swapped when the lower end's side has more locations, unless the boxes were edited)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/SplitSides.cs (fa5be4d5c: side with more locations kept; tie or missing end keeps the higher ID; LinkRemovedMessage and LinkNotRemovedMessage, when another chain between the ends means only the chosen link is removed)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/SplitStructuresForm.cs (FindOtherPath, Store.LocationLinks.DeleteLink, "Link removed, structure not split")
  - Viking-Net4.8:AnnotationInterfaces/Keys/LocationLinkKey.cs (A is the lower ID)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/SplitStructuresForm.cs, SplitStructuresForm.Designer.cs, SplitStructuresForm.resx
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/MergeStructuresForm.cs, MergeStructuresForm.Designer.cs, MergeStructuresForm.resx
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs (Annotation > Merge Structures)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/ServerErrorText.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Copy Location ID, Delete, Change Parent...)
  - Viking-Net4.8:Clients/WebAnnotationModel/Store/StructureStore.cs (Merge, SplitAtLocationLink)
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs (Merge and SplitAtLocationLink demand Review)
  - Viking-Net4.8:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql (MergeStructures, DBVersion 66; SplitStructure and SplitStructureAtLocationLink, DBVersion 67)
  - Viking-Net4.8:VikingChangelog.md (1.2.157: Change Parent..., Merge Structures names shared links)
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures with Notes containing 'BEGIN MERGE FROM', e.g. 168; 2026-12-06)"
  - "viking-net48:Clients/Viking/WebAnnotation/ViewModel/LocationLinksMenu.cs at 6f2b4887a"
---

# Fix a cell traced into its neighbour, or join two pieces of one cell

How to separate the part of a trace that went into another cell (split), and how to join two structure numbers that
are one cell (merge).

Why it matters: a cell traced into its neighbour takes the neighbour's synapses as its own, so its partners, its
length and its branching are all wrong in every export. A cell under two numbers is counted as two cells, each with
part of the synapses.

Split and merge need **Review** rights on the volume, and neither can be undone with **Ctrl+Z**. Without Review
rights, write the fix in the cell's notes (the location numbers and what should happen), tag the cell **Needs Work**
and ask a reviewer ([Review a finished cell](review-a-finished-cell.md), "Fixes that need Review rights").

## Choose the fix

| What you see | Fix | Rights |
| --- | --- | --- |
| The last few locations of a branch are on the neighbour, and nobody else traced there | Delete those locations: right double-click each, **Delete**. | Annotate |
| A longer stretch, or a branch, is the neighbour's, perhaps with synapses on it | [Split the cell](#split-cell) at the first wrong link. | Review |
| One cell has two structure numbers | [Merge the two](#merge-cells), then link them. | Review |
| A synapse or gap junction half sits on the wrong cell | Right double-click it, {term}`Change Parent`, click the right cell. | Annotate |

A right double-click opens the menu of the annotation under the pointer; a middle double-click does the same.

## Find where the trace went wrong

1. Go to the cell ([Find a cell](find-a-cell.md)) and step through the sections with **=** and **-** along the
   doubtful stretch.
2. Find the first location that is not on the cell: the circle or outline lies across a membrane, or in a profile
   that does not continue from the one below.
3. Right double-click the last location that is right. Its menu shows **Copy Location ID: {ID}**; note the number
   (clicking it copies the number).
4. Note the number of the first wrong location the same way. The two are joined by the {term}`location link` you
   will split at.

<!-- media wanted: RC1 still of a trace jumping from one process into a neighbouring one between two sections; needs an annotator-chosen example (no known merge error in RC1 is documented). -->

(split-cell)=
## Split the cell

1. Check that the wrong part joins the cell only through that one link. If it rejoins the cell anywhere else, for
   example because tracing came back to the right cell later, right double-click a location the other link joins, point at **Links**, choose the partner's row and then
   **Delete Link** first ([how](move-or-delete-an-annotation-another-annotator-made.md)). Don't delete the link you split at: the split needs it. If you miss one, Viking removes
   only the link you chose, leaves the cell as it is, and lists the other chain of links (**Link removed, structure
   not split**). Split at the link on that chain that should not be there.
2. Right double-click the link between the last right location and the first wrong one (its line, or the arrow inside
   the location), and choose **Split structure**. The **Split Structures** window opens.
3. **Keep ID:** and **Split ID:** hold the two location numbers. The location in **Keep ID:** keeps the cell's
   number; the side of **Split ID:** becomes a new structure. Viking puts in **Keep ID:** the end of the link with
   more locations once the link is cut, so splitting a small wrong branch off a big cell usually needs no change.
   Viking counts the locations just after the window opens and may swap the boxes then, unless you have already
   changed them (typed or clicked **Flip**). On a tie, or when the count fails, the higher number is in **Keep ID:**.

   If **Keep ID:** holds the wrong location, click the square picture button between the boxes (**Flip**) to swap
   them.
4. Click **Split**.

What the split does:

- It deletes the link, and gives every location connected to **Split ID:** a new structure number.
- The new structure gets a copy of the cell's label, tags, notes and confidence, including status tags such as
  `Done` or `In Progress`.
- Each synapse, gap junction and other child structure goes to the part with the nearest location on one section:
  the child's average section, rounded down. A child with no location of either part on that section stays with the
  kept part, wherever it sits
  ([Check a cell after someone else merged or split it](check-a-cell-after-someone-else-merged-or-split-it.md)).

Then:

1. Go to the new structure (its number shows on the split part) and open its **Properties**. Correct the label, and
   remove the tags and notes that belong to the other cell ([Label, tag and add notes](label-tag-and-note-a-structure.md)).
2. On the **Child Structures** tab of both cells, check that each child is on the cell whose membrane it lies on.
   Move any that are not with **Change Parent...**.
3. If the split part belongs to a cell that already has its own number, merge it into that cell (below), with that
   cell's number as **Keep Structure ID:**.
4. Write in both cells' notes what you split and why.

<!-- media wanted: clip of right double-click on a location link, Split structure, the Split Structures window and Flip; needs runner op menu (record mode saves nothing). -->

(merge-cells)=
## Merge two structures that are one cell

1. Choose the number to keep: the one other people use, such as the labelled one, the one in a paper, or the one with
   most of the tracing.
2. Read the other structure's label and tags on its **Properties**. The merge keeps only its notes; copy anything
   else you need into the kept cell's notes.
3. Choose **Annotation > Merge Structures**. Review rights are enough.
4. Enter **Keep Structure ID:** and **Merge Structure ID:**, and click **Merge**. Both must be of the same type.

What the merge does:

- All locations and child structures of the merged number move to the kept one, with their links.
- A structure link directly between the two is deleted.
- The merged number's notes are added to the kept cell's notes between `*****BEGIN MERGE FROM {ID}*****` and
  `*****END MERGE FROM {ID}*****`. Cell 168 in RC1 has such a block, from structure 92738.
- The merged number is deleted. It is not reused, and links to it in old exports or papers no longer resolve.

Then:

1. The merge does not link the two pieces. Go to where they meet and link a location of one to the nearest location
   of the other on the next section ([Trace a cell and its connections](trace-a-cell-and-its-connections.md),
   "Link locations").
2. Check that the cell is one piece: the review script's `pieces` line reads 1
   ([Review a finished cell](review-a-finished-cell.md)).

The same window merges any two structures of one type, for example a postsynaptic density annotated twice.

## Undo a split or a merge

Neither is in Viking's undo history.

- **A split:** merge the new structure back, with the original number as **Keep Structure ID:**, then link the two
  locations the split separated. Remove the duplicated notes the merge appends.
- **A merge:** split the cell at the link you made in "Then" step 1. The split-off part gets a new number, not its old
  one, and the label and tags the merge dropped do not come back.

## Troubleshooting

The **Split error** and **Merge error** dialogs end with `Server's reason: {text}`; the table quotes that reason.

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| **Link removed, structure not split**: `The link between locations #{keep} and #{split} was removed, but the structure was not split. The two locations are still joined by another chain of {n} locations, ...` | The two ends of the link still join through the locations listed. Viking removed only the link you chose. | Right-click the link on that chain that should not be there and choose **Split structure**. |
| **Split error**: `Nothing was changed. The structure was not split, and the link between locations #{keep} and #{split} could not be removed. ...` | Another chain joins the two ends, and the link could not be deleted on the server. | Check that you are connected, then try again. |
| **Split error**, reason `The split structure is connected to the entire keep cell.  Break a location link to create two subgraphs and try again` | The split part still joins the cell through another link. | Delete that other link (**Links**, the partner's row, **Delete Link**), then split again. |
| **Split error** or **Merge error** with any other reason, right after you click | Most often no Review rights on this volume. <!-- not checked: the server's reason text for a missing role --> | Ask a reviewer; see the top of this page. |
| `Location IDs must be from the same structure. Structure {A} not equal to {B}` in **Split Structures** | The two locations belong to different structures. | Right double-click a link of the cell you want to split. |
| `Location ID's must not be equal` or `No Location found` | A box holds the same number twice, or a number that is not a location. | Open the window from the link's menu so both boxes are filled. |
| `Merged structures must have the same type. Merged {type} is not a {type}` | Merge joins only structures of one type. | Check the two numbers. To change a type, see {ref}`Trace a cell and its connections, "Change a structure's type" <change-a-structures-type>`. |
| `Structures #{KeepID} and #{MergeID} are both linked to #{ID}, .... ... Delete #{MergeID}'s link to each of them, then merge again.` in **Merge Structures** | Both structures link to the same partners; the database allows one link per pair. | Delete the merged structure's link to each partner named, then merge again. |
| `Cannot merge structure to itself` or `No structure matches Keep ID` | The two numbers are the same, or one does not exist. | Check the numbers with **F11** ([Find a cell](find-a-cell.md)). |
| After a split, a synapse stays on the wrong part | The split judged it on its average section only, where the wrong part was nearer or neither part had a location. | Right double-click it, **Change Parent...**. |

More messages: [Viking error messages](../reference/viking-error-messages.md).
