---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (DefaultKeyTable at d85995699 and aa5cd8a09: = and - step one section, Shift ten; PgUp and PgDn zoom in and out; Home rounds it; arrows move the view a quarter of the screen; Esc cancels)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OverlayKeyTable: Enter and F3 continue the last trace, only onto another section; F11 Goto Structure, F12 Goto Location; Backspace returns to the last edited location and keeps it, else the server's last modified location; GoToLocation and NextLastEditedAnnotationID: F12, Ctrl+G and the other jumps clear the last edited location; Del hides for a while, Insert restores)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureGoTo.cs (Go to Structure picks the location nearest the last mouse-down point)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (Copy Location ID: {ID}; Delete removes the location's links and does not relink its neighbours)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Structure.cs (Unmarked process terminals)"
  - "Viking-Net4.8:Clients/Viking/LocalBookmarks/Global.cs (bookmarks are kept on your PC)"
  - "connectomes-docs:source/reference/viking/client/shortcuts.md (Space hides annotations while held; Ctrl+Space shows only annotations)"
  - "connectomes-docs:source/how-to/trace-across-a-branch-point-and-a-tangential-process.md, split-one-cells-tracing-between-two-annotators-by-branch.md, hand-a-half-traced-cell-to-another-annotator.md, resume-your-own-cell-after-weeks-away.md, mark-the-ends-of-a-cell.md, bookmarks-and-measuring.md, pick-a-cell-and-hand-it-on.md, find-which-of-your-edits-did-not-save.md (linked, not repeated)"
  - "connectomes-docs:source/how-to/recognise-and-trace-an-amacrine-cell.md (wide-field and narrow-field cells)"
  - "viking-net48:Clients/Viking/WebAnnotation/ViewModel/LocationLinksMenu.cs at 6f2b4887a"
---

# Trace a wide-field process across many sections efficiently

How to follow one long process of a {term}`wide-field cell` through many sections quickly without losing accuracy:
moving and jumping in Viking, keeping your own waypoints, and leaving a record that lets you or another annotator
carry on.

Why it matters: a wide-field cell's processes run hundreds of micrometres, across many sections and often along them.
Most of the time goes into finding the process again, not into placing locations. The shortcuts that save that time
also make the two costly mistakes on long processes: a link that skips sections and joins the wrong places, and a
trace that slips onto a neighbour of the same size. Each puts a wrong connection into the cell. This page keeps the
speed and avoids both.

The steps are general; how a volume divides and labels work belongs to the volume and its team.

## Before you start

1. **Claim the cell** and read its notes
   ([Pick a cell to trace and hand it on](pick-a-cell-and-hand-it-on.md)).
2. **See where it goes, without editing.** From the soma, step ten sections at a time (**Shift+=**,
   **Shift+Minus**) and zoom out (**PgDn**) to see roughly where each primary process heads. Come back to where you
   started before you place anything (step 1 below explains why).
3. **Decide whether one person can do it.** A cell with several long primary processes is quicker split between
   annotators by branch ([Split one cell's tracing between two annotators by branch](split-one-cells-tracing-between-two-annotators-by-branch.md)).
   Divide at branch points near the soma, so each person owns whole processes.

## 1. Keep one chain going

Viking links each new location to the one you placed last. Using that well is most of the speed.

1. On the next section, put the mouse on the process and press **Enter** (or **F3**). Step on with **=** or **-**,
   and repeat ([Trace a cell and its connections](trace-a-cell-and-its-connections.md)).
2. Step **one section at a time** while you place locations. After **Shift+=**, **Enter** links across all ten
   sections at once: one long link that passes any branch, synapse or neighbour on the sections between. Look ahead
   with **Shift+=**, then come back and trace each section.
3. Where the process runs along the section, draw one outline round the whole long profile on each section, linked
   section to section ([Trace a tangential process](trace-across-a-branch-point-and-a-tangential-process.md)). On a
   stratified wide-field process this is most of the work.
4. At a branch point, continue the second branch with a drag from the branch point's arrow, not **Enter**
   ([Trace across a branch point](trace-across-a-branch-point-and-a-tangential-process.md)).
5. A section that is damaged or missing is the one place a link may skip a section
   ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)).

## 2. Move without losing the process

| To | Press |
| --- | --- |
| Zoom in or out | **PgUp**, **PgDn**; **Home** rounds to the nearest power of 2 |
| Move along the process | Arrow keys: a quarter of the screen each press |
| See the membrane under your circles | Hold **Space** (annotations hidden while held) |
| See only the annotations, to find the trace's direction | Hold **Ctrl+Space** |
| Reach a small location under a large outline | **Del** over the outline hides it for a while; **Insert** brings it back. Nothing is deleted. |

Every key is in the [keyboard shortcuts](../reference/viking/client/shortcuts.md).

Zoom out to see where the process goes; zoom in to full resolution before each location. On long thin stretches,
check before each new location that the profile has the same neighbours as on the last section; that is how a trace
stays on its own process ([Judge a small structure](judge-a-small-structure-zoom-contrast-and-adjacent-sections.md)).

## 3. Jump to where the work is

| To go to | Do this | Then |
| --- | --- | --- |
| Your last edit in this session | **Backspace** | **Enter** carries on from it |
| A cell, at the part nearest a spot | Click near the spot, then **F11** and the cell number ([Find a cell](find-a-cell.md)) | Drag from a location's arrow for the first new location |
| A location by number | **F12** and the number | Drag from its arrow |
| A position someone sent | **Ctrl+G** ([Share a location](share-a-location.md)) | Drag from an arrow |
| The cell's open ends | Right double-click a location, **Unmarked process terminals** ([Find the unfinished branches](mark-the-ends-of-a-cell.md)) | Drag from its arrow |

Every jump except **Backspace** clears the location Viking continues from, so **Enter** places nothing until you
place a location by a drag from an arrow. That is deliberate: it keeps a jump from linking two distant parts of the
cell.

## 4. Keep your own waypoints

On a long process you pass branches you will come back to.

1. Make a bookmark folder for the cell, and place a bookmark at each branch you skip
   ([Bookmarks and measuring](bookmarks-and-measuring.md)). Name it after the branch point's location number:
   right double-click the location, **Copy Location ID: {ID}**.
2. Delete a bookmark when you have traced its branch.

Bookmarks are on your PC only. Nobody else sees them, and the server's open ends (step 3) are the record of what is
unfinished. Bookmarks only save you a search.

## 5. Leave a record others can continue from

At the end of each sitting, before you close Viking:

1. **Leave unfinished ends unmarked.** An end with no mark is what **Unmarked process terminals** lists; a wrong
   **Terminal** hides open work ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)).
2. **Mark the ends you are sure of** as you reach them: **Terminal**, **Off Edge** where the process leaves the
   volume ([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)).
3. **Add one dated line to the cell's notes**: which process you traced, to which section, the location numbers of
   its open ends, and the branch points you skipped. Location numbers, not positions: they don't change when the
   volume's registration does. For example:

   ```text
   2026-12-07: process through location <number> traced to section <n>; open at location <number>.
     Skipped branches at locations <number>, <number>.
   ```

4. **Check your edits reached the server**
   ([Find which of your edits did not save](find-which-of-your-edits-did-not-save.md)).

When someone else takes over, write the full handover note instead
([Hand a half-traced cell to another annotator](hand-a-half-traced-cell-to-another-annotator.md)). When you come back
yourself: [Resume your own cell after weeks away](resume-your-own-cell-after-weeks-away.md).

## 6. Check the long links

Speed mistakes on long processes show as links that skip sections and traces that move sideways onto a neighbour.

1. Run the branch-point check, which names any link that jumps more than two sections
   ([Check your work](trace-across-a-branch-point-and-a-tangential-process.md)).
2. Run [Find where a trace left its cell](find-where-a-trace-left-its-cell.md) for sideways jumps.
3. Fix a wrong link: right double-click a location it joins, **Links**, the partner's row, **Delete Link** ([how](move-or-delete-an-annotation-another-annotator-made.md)), and place the location again with a drag. To remove a
   location, right double-click it and choose **Delete**; Delete removes its links and does not link its neighbours
   to each other, so link the locations on either side by hand.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| **Enter** places nothing | You jumped (**F11**, **F12**, **Ctrl+G**, a menu), or the location you placed last is on this section | Drag from the arrow of the location to continue from, or press **Backspace**. |
| A long link line crosses the view | **Enter** after **Shift+=**, or after tracing another branch | Delete the link and place the location again (step 6). |
| **Backspace** goes somewhere unexpected | In a new session it goes to your newest location on the server | Go by location number (**F12**). |
| The process is lost between two sections | A damaged section, or the process runs along the section | Check the neighbouring sections; outline the long profile on each section (step 1). |
| Another annotator's new locations don't show where you are | Viking shows them on the section you view and those next to it, after a delay | [Work alongside other annotators](work-alongside-other-annotators.md). |
| Your bookmarks are not on the other PC | Bookmarks are kept per PC | Put location numbers in the cell's notes (step 5). |
