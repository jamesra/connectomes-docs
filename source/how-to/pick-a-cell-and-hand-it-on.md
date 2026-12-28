---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (In Progress, Check, Done, Needs Work tags and keys)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/ToggleTagCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureRow.cs (Last Editor)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureLocationRow.cs (Last Editor, Modified (UTC), IsUnverifiedTerminal)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureChildStructuresPage.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureTypeStructuresPage.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (ReturnToLastEditedLocation)
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(180) Notes; status tags on Cell structures; 2026-12-06)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
  - viking-net48:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs at 1a5191e21
---

# Pick a cell to trace and hand it on

How to choose a cell nobody else is working on, claim it, and leave it so the next annotator (or a reviewer) can
carry on without guessing what you did.

The keys, what each status tag means, and what happens when two people edit one cell are in
[Work alongside other annotators](work-alongside-other-annotators.md). This page is the order to use them in, at the
start and at the end of your work on a cell.

Why it matters: a cell two people trace at once can end up with a branch traced twice or links that undo each
other. A cell left with no notes has ends nobody can tell apart: stopped for the day, lost in a damaged section, or
really the end of the process. Every analysis downstream reads those ends as data
([Mark the ends of a cell](mark-the-ends-of-a-cell.md)).

## Choose a cell

Pick from one of these, in the order your project gives:

| Where the work comes from | How to find it |
| --- | --- |
| A cell your project names by number | **Annotation → Go to Structure ID** (**F11**) ([Find a cell](find-a-cell.md)). |
| The partner of a synapse or gap junction on a traced cell | On the traced cell's **Properties**, **Child Structures** tab, sort by **Num Links**. A synapse or gap junction half with `0` has no partner yet. Double-click the row, and trace the cell across the membrane ([List a cell's child structures](list-structures-by-type.md)). |
| A cell with unfinished branches | Its **Properties**, **Locations** tab, sort by **IsUnverifiedTerminal**; or right double-click a location, **Unmarked process terminals** ({ref}`find-unfinished-branches`). |
| Cells of a type with no label, or tagged `Needs Work` or `Check` | **Structure Types** tab, right-click **Cell**, **Properties**, **Structures** tab; sort by **Label** or **Attributes** ([List the structures of a type](list-structures-by-type.md)). |

## Check that nobody is working on it

1. Go to the cell and read the tags under its number. `In Progress: <user name>` means someone has claimed it.
2. Open the cell's **Properties** (right double-click any of its locations, **Properties**) and read the **Notes**
   tab. The last annotator may say what is left, or that they are still on it.
3. Open the **Locations** tab and click **Modified (UTC)** to sort (click again to reverse), so the newest change is at
   the top. **Last Editor** on that row is the last person to change the tracing, and the time says when.
4. If someone else has it `In Progress`, or changed it in the last few days, ask them before you start.

No status tag does not mean nobody is on the cell. In RC1 most cells were traced before these tags were used and
carry none (checked 2026-12-06), so step 3 is the check that counts.

A structure stores only its last editor, and tagging a cell makes you its **Last Editor**
([See who changed a cell last](work-alongside-other-annotators.md)).

## Claim it

1. Put the mouse on any location of the cell and press **F4** (on RC1: no key works; add the tag under
   **Properties**, see [RC1's keys](https://github.com/jamesra/Viking/blob/dev/guides/explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md#rc1s-keys-that-differ-from-the-repo-file)). The tag `In Progress: <your user name>` appears under
   the cell's number and is saved at once.
2. If the tag that appears is not yours (someone else's was there and **F4** removed it), press **F4** again only
   after that person agrees. **F4** removes any `In Progress` tag, whoever set it.
3. In the **Notes** tab, add a line with the date and what you are going to do, for example "tracing the axon
   below section 300".

## Hand it on

Do this when you stop for more than a day, when you finish, or when someone else takes over.

1. **Mark the ends you are sure of.** Terminal, Off Edge, Untraceable or Varicosity Cap, on the last location of
   each branch ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)). Leave the ends you did not finish unmarked:
   their numbers stay orange and they are listed under **Unmarked process terminals**, which is how the next person
   finds them.
2. **Tag doubtful spots.** Put the mouse on a location you are unsure of and press **Shift+Q** for `Questionable`
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)).
3. **Write the notes.** In the **Notes** tab, say what you traced, what is left, and why you stopped where you
   stopped. For each place, point at it, press **Ctrl+C** and paste the position. RC1 cell 180's notes do this:

   ```text
   lost over 305/306 here:
   X: 71282.0	Y: 59445.6	Z: 305	DS: 2.30
   ```

   Anyone can paste that line into **Go to X, Y, Z** (**Ctrl+G**) ([Share a location](share-a-location.md)).
4. **Change the status tag.** Press **F4** (on RC1: no key) to remove your `In Progress`, then one of:

   | The cell is | Press | Tag |
   | --- | --- | --- |
   | Traced as far as you can and ready for a reviewer | **Shift+F4** (on RC1: no key) | `Check: <your user name>` |
   | Not finished, or has errors you could not fix | **F9** | `Needs Work: <your user name>` |

   A reviewer sets `Done` ([Review a finished cell](review-a-finished-cell.md)).
5. **Tell the next person.** Send them the cell number, or a position from **Ctrl+C**.

## Take over a cell from someone

1. Ask the person named in the `In Progress` tag, or the **Last Editor**, that they have stopped.
2. Read the **Notes** from the bottom up, and go to each position they list.
3. Right double-click any location, **Unmarked process terminals**: these are the ends they left open.
4. Claim the cell (above). If their `In Progress` tag is still there, **F4** removes it; press **F4** again for yours.

**Backspace** goes back to the location you last placed in this session; with none, to the last one you
modified on the server. Use it to find your own place again after looking around.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| **F4** removed a tag instead of adding yours | The cell already had someone's `In Progress` tag. | Ask them; then press **F4** again to add yours. |
| Your notes are gone, or someone's notes vanished after you saved | Two people saved the cell's notes; the later save replaced the earlier. | **Properties** shows Viking's own copy, not the server's latest. Agree in the notes who edits them, and add dated lines at the end ([What happens when two people edit the same thing](work-alongside-other-annotators.md)). |
| The cell has no status tag but **Modified (UTC)** shows a change today | Someone is working on it without a tag. | Ask the **Last Editor** before you start. |
| An end you left open is no longer orange | Someone marked it, or continued the tracing. | Check **Last Editor** on that location's row in the **Locations** tab. |
| `Could not load the {rows}: {reason}.` on the **Locations** or **Child Structures** tab | The volume's OData service did not answer. | Click **Retry** ([List the structures of a type](list-structures-by-type.md)). |
