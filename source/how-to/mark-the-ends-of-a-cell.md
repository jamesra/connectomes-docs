---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (_AddTerminalOffEdgeMenus, ContextMenu_OnTerminal, ContextMenu_OnOffEdge)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/Location_ContextMenuView.cs
  - viking-net48:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs at 6f2b4887a
  - viking-net48:Clients/Viking/WebAnnotation/ViewModel/Structure.cs at 6f2b4887a
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Structure.cs (ContextMenu_AddUnverifiedBranchTerminals)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/ToggleLocationIsTerminalCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/ToggleTagCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/FlagFeedbackAnimation.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationCircleView.cs (AdjacentLocationCircleView.IsVisible)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/StructureLabelsBase.cs (IDColor)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureLocationsPage.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureLocationRow.cs (IsUnverifiedTerminal)
  - Viking-Net4.8:Clients/WebAnnotationModel/Objects/LocationObj.cs (IsUnverifiedTerminal, IsVerifiedTerminal)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml
  - Viking-Net4.8:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql (SelectUnfinishedStructureBranchesWithPosition)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UndoManager.cs
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Locations of structure 180 with Terminal or OffEdge; 2026-12-06)"
---

# Mark the ends of a cell and find unfinished branches

How to record where each branch of a traced cell really ends, and how to find the branches nobody has finished.

A traced cell is a chain of {term}`location`s joined by {term}`location link`s
([Trace a cell and its connections](trace-a-cell-and-its-connections.md)). A location with one link, or none, is the
end of a branch. Viking cannot tell a real end from a branch someone stopped tracing, so you mark the real ones. The
marks are stored with the location ([Annotation records](../reference/annotation-records.md)) and every export reads
them.

Why it matters: a cell's length, branching and the synapses it makes are counted from its traced skeleton. An
unmarked end means "not finished": the cell may be longer, and may make synapses nobody has found yet.

## Choose the mark

A right double-click on a location opens its menu. A middle double-click does the same (on a pen, a side button set to
**Middle Click**: [Set up a pen tablet](set-up-a-pen-tablet.md)).

The same menu opens on the image and from the structure's location list. Lines separate its groups, in this order:

1. **Properties**, **Copy Location ID**
2. **Change Parent** (or **Remove Parent**), **Links**
3. **Terminal**, **Off Edge**, **Unmarked process terminals**
4. **Change Shape**, **Simplify Shape**, **Random Color**
5. **Export**, **Open in SBFSEM-tools**
6. **Delete**

**Accept segmentation** stays at the top when a proposal is offered. **Links** appears only when the location has
links ([Delete a location or a link](move-or-delete-an-annotation-another-annotator-made.md)). The structure's own menu
has **Properties**; **New Color** (cells only); **Export Morphology To Tulip** and **Open in SBFSEM-tools**; and
**Delete**.

| The process | Mark | How |
| --- | --- | --- |
| Ends in the tissue: you can see the tip | **Terminal** | Right double-click the location, **Terminal**; or put the mouse on it and press **Shift+X** |
| Leaves the volume: it reaches the edge of the imaged area or of the section | **Off Edge** | Right double-click the location, **Off Edge** |
| Cannot be followed further: damaged, folded or missing sections, or too faint to tell | **Untraceable** tag | Put the mouse on the location and press **Shift+U** |
| Ends in a varicosity (a swelling) | **Varicosity Cap** tag | Put the mouse on the location and press **Shift+V** |

The keys are the defaults; a volume can ship its own hotkeys ([Keyboard shortcuts](../reference/viking/client/shortcuts.md)).
The hotkeys act on the location under the mouse and work only while no other command runs.

Mark the last location of the branch, on the section where the process ends, not the one before it.

Use **Untraceable** rather than **Terminal** when you did not see the end: Terminal says the process stops there,
which a later analysis will take as fact. To say why it is untraceable, add a note to the cell
([Label, tag and add notes](label-tag-and-note-a-structure.md)).

## Mark an end

1. Go to the last location of the branch.
2. Right double-click the location and click **Terminal** (or **Off Edge**). The menu item shows a check mark while it is on.
3. Viking saves it at once. A short animation confirms it: confetti from the location for **Terminal**, a frown
   that slides down and fades for **Off Edge**.

To remove a mark, do the same again: each item and each hotkey turns its mark on and off.

**Ctrl+Z** undoes a **Terminal** or **Off Edge** mark.

## See which ends are finished

| What you see | Meaning |
| --- | --- |
| The location's number is drawn in **orange**, and a ` ?` follows the ID in its label | One link or none, and no end mark: tracing may have stopped here by mistake. |
| The number is drawn in black (or white on a dark cell), with no ` ?` after the ID | The location has two or more links, or a mark. |
| On the next section, no circle with an arrow for this location | It has a mark (Terminal, Off Edge, Untraceable or Varicosity Cap), so there is nothing to continue. |
| The tag text under the number, for example `Untraceable: <user name>` | The tag and the user who set it. |

(find-unfinished-branches)=
## Find the unfinished branches of a cell

**From the right double-click menu:**

1. Right double-click any location of the cell and point at **Unmarked process terminals**.
2. The submenu lists the unfinished ends by section number, each as `<section> - Radius: <r> X: <x> Y: <y>`; a
   section with several ends opens a further submenu. The item is greyed out when there are none.
3. Click an entry. Viking goes to that location.
4. Continue the tracing there, or mark the end.

This list comes from the server and counts **Terminal** and **Off Edge** only: a location with the **Untraceable**
or **Varicosity Cap** tag still appears in it, although its number is not orange and has no ` ?`.

**From the Locations tab:**

1. Right double-click any location of the cell and click **Properties**.
2. Open the **Locations** tab. Rows arrive a page at a time; the line above the table says how far the load got.
3. Click the **IsUnverifiedTerminal** column header to sort, so the `True` rows come together. This column uses the
   same rule as the orange number and the ` ?`: all four marks count.
4. Double-click a row to go to that location.

<!-- media wanted: a still of a cell with one orange (unmarked) end and one marked end, the right double-click menu open on
Unmarked process terminals; RC1, needs a write-free recording (runner op menu). -->

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| **Shift+X**, **Shift+U** or **Shift+V** does nothing | The mouse was not over a location, or another command (a drag, a pen stroke, a placement) was running. | Press **Esc**, put the mouse on the location's circle or line, and press the key again. |
| A branch you tagged **Untraceable** is still listed under **Unmarked process terminals** | That list counts only **Terminal** and **Off Edge**. | Nothing is wrong with the tag; skip the entry, or use the Locations tab, which counts the tags. |
| **Unmarked process terminals** is greyed out on a cell you know is unfinished | The cell's only unfinished location has no links at all (a single circle). The server lists only locations with exactly one link. | Use the Locations tab: the location shows `True` under **IsUnverifiedTerminal**. |
| An error box when you set a mark, and the mark is not set | The server refused the save, for example because your session has no annotation rights on the volume. | Read the message; see [Viking error messages](../reference/viking-error-messages.md) and [Accounts and tokens](https://github.com/jamesra/connectomes-deploy/blob/main/guides/how-to/accounts-and-tokens.md). |
