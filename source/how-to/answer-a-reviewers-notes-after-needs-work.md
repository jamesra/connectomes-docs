---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (In Progress, Check, Done, Needs Work tags and keys)
  - Viking-Net4.8:Clients/WebAnnotationModel/Extensions.cs (ToggleAttribute)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/ToggleTagCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureGeneralPage.cs (Tags table, blank names dropped)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureNotesPage.cs (Notes saved on OK)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/PropertySheetControl.cs (OK saves the shown object)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Structure.cs (Save)
  - "connectomes-docs:source/how-to/review-a-finished-cell.md (the reviewer's checklist and 'Finish the review', linked, not repeated)"
  - "connectomes-docs:source/how-to/work-alongside-other-annotators.md (last save wins; Properties shows Viking's own copy)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/Structures(180)?$select=ID,Label,Tags,Notes (2026-12-07)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
  - viking-net48:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs at 1a5191e21
---

# Answer a reviewer's notes after Needs Work

How to work through a cell a reviewer sent back with `Needs Work`, answer each note, and hand the cell back for
another review.

A reviewer who finds problems in a cell tags it `Needs Work: <reviewer>` and writes in the cell's **Notes** what they
found, with positions ([Review a finished cell](review-a-finished-cell.md), "Finish the review"). Your answer goes in
the same notes, and the tags tell the reviewer the cell is ready again. Why it matters: a review note left
unanswered, or answered only in a chat, is lost to the next person who opens the cell, and the cell may go into an
analysis with the error still in it.

Which tags your team uses for "ready for review" and "finished" is the team's choice
([Work alongside other annotators](work-alongside-other-annotators.md)). The steps below use `Check` for "ready for
review again"; use your team's tag if it differs.

## 1. Find the cells sent back to you

1. List the **Cell** type and sort by **Attributes** ([List the structures of a type](list-structures-by-type.md)).
   A cell sent back shows `Needs Work:` followed by the reviewer's user name.
2. Pick the ones you traced: your name is usually still on them as `Check: <your user name>` or `Done: <your user
   name>`, or you are named in the notes.

Use Viking's list for this step: OData can't filter on tags (`Tags` is stored as XML, and a `contains(Tags, ...)`
filter returns a server error).

## 2. Read the reviewer's notes from the server

Viking's **Properties** window shows Viking's own copy of the notes, which can be older than the reviewer's last
save ([Work alongside other annotators](work-alongside-other-annotators.md), "What happens when two people edit the
same thing"). If you type into an old copy and click **OK**, your save replaces the reviewer's notes.

Read the server's copy first. Open the cell's record in a browser, for example cell 180 in RC1:

<https://websvc.codepharm.net/RC1/OData/Structures(180)?$select=ID,Label,Tags,Notes>

Change `180` to your cell, and `RC1` to your volume. If the `Notes` there hold text that Viking's **Notes** tab does
not, close and reopen the volume before you edit the notes (Viking keeps no annotations on disk, so reopening reads
everything afresh).

## 3. Claim the cell while you work on it

Press **F4** over the cell for `In Progress: <your user name>` (on RC1: no key, [RC1's keys](https://github.com/jamesra/Viking/blob/dev/guides/explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md#rc1s-keys-that-differ-from-the-repo-file); add the
tag in the **Properties** window as in [Label, tag and add notes](label-tag-and-note-a-structure.md)). The reviewer
then knows not to start a second pass while you fix the first.

## 4. Work through each note

For each item in the reviewer's notes:

1. Go to the place it names: paste the position into **Go to X, Y, Z** (**Ctrl+G**), or type a location number into
   **Go to Location ID** (**F12**) ([Share a location](share-a-location.md)).
2. Look at the spot and the sections above and below it. Decide whether you agree.
3. Fix it with the page for that kind of problem:

   | The note says | Page |
   | --- | --- |
   | An end is not marked, or a branch stops without a reason | [Mark the ends of a cell](mark-the-ends-of-a-cell.md) |
   | A missed link, a second piece, or a jump across sections | [Review a finished cell](review-a-finished-cell.md), "3 and 4. Pieces and jumps between sections" |
   | A synapse or gap junction half has no partner | [Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md) |
   | A half is on the wrong cell, or of the wrong type | [Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md) |
   | A link points the wrong way | [Find and fix common tracing mistakes](find-and-fix-common-tracing-mistakes.md) |
   | One synapse is annotated twice | [Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md) |
   | Two outlines overlap | [Draw outlines](draw-outlines-pen-and-segmentation.md) |
   | The label or class is wrong | [Label, tag and add notes](label-tag-and-note-a-structure.md) |
   | The cell runs into a neighbour, or two pieces are one cell | [Split or merge a cell](split-or-merge-a-cell.md); this needs Review rights |

4. If you do not agree, change nothing there and write why (step 5). The reviewer decides on the next pass.
5. If the fix needs Review rights (a split, a merge, deleting a structure someone else last edited) and you don't
   have them, leave it for the reviewer and say so in your answer
   ([Work alongside other annotators](work-alongside-other-annotators.md), "What needs Review rights").

## 5. Write your answer in the notes

1. Open the cell's **Properties** (right double-click a location of the cell, **Properties**) and the **Notes** tab.
2. Leave the reviewer's text as it is. Below it, add a line with the date and your user name, then one line per item
   in the reviewer's order, for example:

   ```text
   2026-12-07 <your user name>, answers to the review above:
   1. Fixed: linked the branch on section 257 to the main piece.
   2. Not changed: the end at X 63213, Y 49702, Z 4 leaves the volume; tagged Off Edge.
   3. For the reviewer: cell 4321 is part of this cell; merge needs Review rights.
   ```

   Positions copied with **Ctrl+C** over a spot paste as values anyone can paste into **Go to X, Y, Z**.
   If your team keeps a fixed format for notes, use that.
3. Click **OK**.

## 6. Check that your fixes saved

Viking does not always say when a save fails. Before you hand the cell back, check that the server has your fixes:
[Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). Then run the reviewer's checklist
on the cell yourself ([Check your own cell before you tag it Done](check-your-own-cell-before-you-tag-it-done.md),
step 2).

## 7. Hand the cell back

Put the mouse over the cell and:

1. Press **F4** to remove your `In Progress`.
2. Press **F9** to remove `Needs Work`. A status key removes a tag of that name whoever set it, so the reviewer's tag
   goes. If the cell still shows a `Needs Work` tag afterwards, your copy was out of date and **F9** added a new one:
   press **F9** again, then reopen the volume and check the tags.
3. Press **Shift+F4** for `Check: <your user name>` if the cell does not already have a `Check` tag (on RC1: no key;
   add **Name** `Check`, **Value** your user name in the **Properties** window's **Tags:** table). If a `Check` tag is
   already there, leave it: pressing **Shift+F4** would remove it.

Viking sends no notice to the reviewer. The reviewer finds the cell again in the list of cells tagged `Check`
([Review a finished cell](review-a-finished-cell.md), "Before you start"). If your team also tells reviewers in a chat
channel, send the cell number there.

Leave the cell alone until the reviewer has looked again. Their second pass starts from your answers.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| The reviewer's notes are gone after you clicked **OK** | Your **Properties** window held an older copy of the notes, and your save replaced the reviewer's. | Ask the reviewer for their text and paste it back above your answer. Next time read the server's copy first (step 2). |
| `Duplicate tag names are not allowed` under the **Tags:** table | You typed `Check` while a `Check` row was already there. | Delete one row. |
| A tag key added a second tag or removed the wrong one | The key toggles a tag by name: it removes the tag if Viking's copy has it, and adds it otherwise. | Press the key again; see [Work alongside other annotators](work-alongside-other-annotators.md). |
| **Change not saved** after a fix or after **OK** | The server did not confirm the change. | [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md). |
| The reviewer asks for a change you think is wrong for your lab's conventions | The note and your lab's rules disagree. | Answer with the rule you followed and where it is written; the reviewer or the lab lead decides. |
