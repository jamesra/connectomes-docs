---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (In Progress, Check, Done, Needs Work tags and keys)
  - Viking-Net4.8:Clients/WebAnnotationModel/Extensions.cs (ToggleAttribute)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/ToggleTagCommand.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureRow.cs (Last Editor)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureLocationRow.cs (Last Editor, Modified)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/VolumeAccessRoles.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Structure.cs (Delete)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureDeletePrompt.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs (Update Volume Positions, Merge Structures, Open Last Modified Location)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/MergeStructuresForm.Designer.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ReviewFeed/ReviewChangeFeedTab.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ReviewFeed/ReviewChangeFeedView.xaml
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ReviewFeed/ReviewChangeFeedView.xaml.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ReviewFeed/ReviewChangeFeedFilter.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (StartSectionLocationPollTimer, PollSectionLocations)
  - Viking-Net4.8:Clients/WebAnnotationModel/RegionLoader/SectionLocationPollPolicy.cs
  - Viking-Net4.8:Clients/WebAnnotationModel/RegionLoader/RegionLoader.cs (RegionUpdateInterval)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs (AutoPolygonizeCircles)
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs (DemandWritePermissions, Update, Merge, Split, SplitAtLocationLink, GetLastModifiedLocation)
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/StructureExtensions.cs (Sync)
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (Sync)
---

# Work alongside other annotators

How to tell others which cells you are working on, see who changed what, and avoid overwriting each other's work
when several people trace the same volume.

Many annotators trace one volume at once through the same annotation database
([Viking: how annotators trace circuits](../explanation/viking.md)). Viking has no locks: anyone with annotation
rights can change any cell, and the last save wins. The status tags and the **Last Editor** columns are how a team
keeps out of each other's way.

Why it matters: two people tracing the same cell at once can each undo the other's links, tags or notes without
seeing it, and a branch traced twice gives the cell a wrong skeleton.

## Mark the cells you are working on

Put the mouse on any location of the cell and press the key. Each adds a tag with your user name as its value, for
example `In Progress: <user name>`, and saves at once.

| Key | Tag | Use it for |
| --- | --- | --- |
| **F4** (on RC1: no key, [RC1's keys](https://github.com/jamesra/Viking/blob/dev/guides/explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md#rc1s-keys-that-differ-from-the-repo-file)) | `In Progress: <your user name>` | You are tracing this cell now. |
| **Shift+F4** (on RC1: no key) | `Check: <your user name>` | You want someone to check it. |
| **F8** | `Done: <your user name>` | You have finished it. |
| **F9** | `Needs Work: <your user name>` | It has errors or unfinished parts. |

These are the default keys; a volume can ship its own ([Keyboard shortcuts](../reference/viking/client/shortcuts.md)).
How tags are drawn and edited: [Label, tag and add notes](label-tag-and-note-a-structure.md).

1. Before you start on a cell, look at the tags under its number. If it shows `In Progress:` with another name,
   pick another cell or ask that person.
2. Press **F4** on the cell you start.
3. When you finish, press **F4** again to remove `In Progress`, then **F8** for `Done` (or **Shift+F4** for
   `Check`).
4. Say what is left in the cell's **Notes** ([Write notes](label-tag-and-note-a-structure.md)).

A key removes **any** tag of that name, whoever set it. If someone else's `In Progress: alice` is on the cell, **F4**
removes it rather than adding yours. Press the key again to add your own.

To find cells by status, list the **Cell** type and sort by **Attributes**
([List the structures of a type](list-structures-by-type.md)).

## See who changed a cell last

| Where | Column | What it holds |
| --- | --- | --- |
| **Structure Types** tab, a type's **Properties**, **Structures** tab; or a cell's **Child Structures** tab | **Last Editor** | The user who last saved any change to the structure: label, tags, notes, type, confidence, verified. |
| A cell's **Properties**, **Locations** tab | **Last Editor**, **Modified (UTC)** | Per location: who last changed its shape, position, tags, Terminal or Off Edge mark, and when. |

A structure records only its last editor, not who created it. Tagging someone else's cell (even with **F4**) makes
you its **Last Editor**.

**Annotation > Open Last Modified Location** goes to the location still under your name with the newest
**Modified** time. That is usually the one you changed last, but a server-side position refresh also updates
**Modified**, so after one it can be any of your locations
([Resume your own cell after weeks away](resume-your-own-cell-after-weeks-away.md)). If someone changed a location
after you, it is no longer under your name.

## See other people's changes

Viking asks the server every 30 seconds for locations changed on the section you are viewing and the sections
shown above and below it. Others' new, moved and deleted locations appear without any action. Annotations in the
rest of the region you view, and changes to cells' labels, tags and notes, are re-read when the view loads that
region again, at most about every 3 minutes.

You see someone's new or moved location up to 30 seconds after they make it. Changes on sections you are not
viewing arrive when you go there.

## What happens when two people edit the same thing

The server keeps the last save. It does not compare your copy with what is in the database.

| Situation | Result |
| --- | --- |
| Two people change the same location (move it, resize it, tag it) | The later save replaces the whole location: shape, tags, Terminal and Off Edge. A tag the other person added in between is lost if your copy had not yet received it. |
| Two people edit the same cell's label, tags or notes | The later save replaces all of them. Notes typed in the **Properties** window while someone else edits the same notes overwrite theirs. |
| You change a location or structure someone else has just deleted | The server ignores the change; the item disappears from your view at the next refresh. |
| You add a location to a cell someone else is tracing | Both locations are kept; the skeleton may get a duplicate branch. Check the cell's links ([Link locations](trace-a-cell-and-its-connections.md)). |

To avoid it:

1. Tag the cell **In Progress** before you start.
2. Agree in the cell's notes who edits its label, tags and notes. Opening **Properties** shows Viking's own copy;
   it does not ask the server for the latest values first.
3. Work on different cells, or on different branches that you agree on in the notes.

## What needs Review rights

Annotate rights let you create, change and delete annotations. A few actions also need **Review** (or Admin) rights
on the volume ([Manage users and permissions](manage-users-and-permissions.md)):

| Action | Where | Without Review |
| --- | --- | --- |
| Delete a structure whose **Last Editor** is someone else | Right (or middle) double-click a location, **Delete** on the structure | `{structure} was last edited by {user}. Deleting a structure that is not yours needs Review access to this volume; ask a reviewer of this volume to delete it.` |
| Merge two structures | **Annotation > Merge Structures** (the window is titled "Administrators Only") | The server refuses ([Viking error messages](../reference/viking-error-messages.md)). |
| Split a structure | Right double-click a location link, **Split structure** | The server refuses. |
| {term}`Update Volume Positions` | **Annotation > Update Volume Positions…** | The menu item is hidden. See [Replace a section mosaic](replace-a-section-mosaic.md). |
| Review Changes tab | Left panel | The tab is removed. |

Deleting a structure erases it and all its locations, with no undo. Viking asks first, naming the structure and its
location count.

Locations are not protected: anyone with Annotate rights can delete any location, with no question asked. The
exception is a structure's last location, which takes the structure with it: that needs the same
rights as deleting the structure.

**Auto Polygonize Circles** starts on for Review and Admin sessions and off for others, until you change it
([Draw outlines](draw-outlines-pen-and-segmentation.md)).

## Review recent changes (Review rights)

The **Review Changes** tab in the left panel lists the newest location changes in the volume, newest first, each as a
card with the time, the user and the location.

1. Open the **Review Changes** tab.
2. Double-click a card, or select it and press **Enter**, to go to that location. Deleted locations cannot be
   opened.
3. To narrow the list, click **Filter**, set any of the following, and click **Apply**:
   - **Hide deleted locations** (on by default)
   - **Hide my own changes**
   - **Watch users**: user names separated by commas; empty means everyone
   - **Structure ID or label**
   - **Sections**, for example `1-100, 250, 400-410`; blank means the whole volume
4. **Clear** resets the filter.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `{structure} was last edited by {user}. Deleting a structure that is not yours needs Review access to this volume; ask a reviewer of this volume to delete it.` | Someone else saved the structure last. | Ask a reviewer to delete it, or ask that user. |
| A tag you added has gone | Someone saved the same cell or location from an older copy, or pressed the same tag key. | Check **Last Editor**; add the tag again. |
| Someone else's edit does not appear | It is on a section you are not viewing, or less than 30 seconds old. | Wait, or go to that section. |
| **F4** removed a tag instead of adding yours | The cell already had an `In Progress` tag from someone else. | Press **F4** again to add yours, after checking with that person. |
| No **Review Changes** tab, no **Update Volume Positions…** | Your session has no Review rights on this volume. | Ask the volume's administrator. |
