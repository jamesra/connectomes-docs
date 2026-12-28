---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureGeneralPage.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureGeneralPage.Designer.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureNotesPage.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureExtendedPropertiesPage.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureExtendedPropertiesPage.Designer.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/BaseClasses/PropertyPageBase.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/PropertySheetForm.Designer.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/Location_ViewModelBase.cs (ContextMenu_OnProperties)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnToggleStructureTag, OnToggleLocationTag, TryConvertTagValue)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/ToggleTagCommand.cs
  - Viking-Net4.8:Clients/WebAnnotationModel/Extensions.cs (ToggleAttribute)
  - Viking-Net4.8:Clients/WebAnnotationModel/Objects/Attribute.cs (ToString)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/StructureLabelsBase.cs (TagLabel, StructureLabel)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/Structures(180) (Label, Notes, Tags, Confidence, Verified; 2026-12-06)"
  - viking-net48:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs at 1a5191e21
---

# Label, tag and add notes to a cell

How to give a cell its class label, tag it or one of its locations, and leave notes for the next annotator.

Every {term}`structure` has a **Label**, **Tags**, **Notes**, a **Confidence** and a **Verified** flag; each
location has tags of its own ([Annotation records](../reference/annotation-records.md)). Cell 180 in RC1, for
example, has the label `CBb6`, the tags `<initials>: DONE` and `Soma: 1.0`, and notes with the positions where its tracer
started and where the process was lost.

Why it matters: the label is the cell class that network exports and analyses group partners by
([Analyse a cell's network](../tutorials/analyze-a-cell-network.md)). A cell with no label is counted as
unclassified. Tags and notes are how annotators tell each other what is done, what is doubtful and why.

## Open a structure's properties

1. Right double-click any location of the cell (or of a synapse or other child structure) and click **Properties**. The
   window shows the structure the location belongs to, titled with the structure. A middle double-click opens the
   same menu (on a pen, a side button set to **Middle Click**: [Set up a pen tablet](set-up-a-pen-tablet.md)).
2. Or choose **Annotation → Open Structure** and type the structure number ({ref}`find-a-cell-open-structure`).

The window has the tabs **General**, **Child Structures**, **Notes**, **Locations** and **Misc**. Changes are saved
when you click **OK** or **Apply**; **Cancel** drops them.

## Set the label

1. On the **General** tab, type the class in **Label:**, for example `CBb6`.
2. Click **OK**.

The label is drawn under the structure's number on every location. **ID:** and **Type:** on the same tab cannot be
changed; to fix a wrong type see {ref}`Change a structure's type <change-a-structures-type>` in Trace a cell and its connections.

## Add or remove tags

A tag is a name and an optional value. Tags are drawn as a line of text under the label, as `Name: Value`, or just
`Name` when there is no value: the structure's tags first, then the location's.

**With a hotkey** (structure or location under the mouse; no other command running):

| Key | Tag | On |
| --- | --- | --- |
| **F4** (on RC1: no key, [RC1's keys](https://github.com/jamesra/Viking/blob/dev/guides/explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md#rc1s-keys-that-differ-from-the-repo-file); use the properties window below) | `In Progress: <your user name>` | Structure |
| **Shift+F4** (on RC1: no key) | `Check: <your user name>` | Structure |
| **F8** | `Done: <your user name>` | Structure |
| **F9** | `Needs Work: <your user name>` | Structure |
| **Shift+Q** | `Questionable: <your user name>` | Location |
| **Shift+U** | `Untraceable: <your user name>` | Location |

Each key adds the tag, or removes it if the structure or location already has a tag of that name. The other tag
keys (cell classes, transmitters, triad association, **F2** for `Soma`) are in
[Keyboard shortcuts](../reference/viking/client/shortcuts.md); a volume can ship its own set. Viking saves at once.

To change a key for yourself, choose **Annotation → Edit Hotkeys...**. It lists the volume's annotation hotkeys. Press a
new key combination to rebind one, turn one off, or add your own. To change what a hotkey does (for example to leave
out a tag), choose **Copy as my action**, edit the copy's tags or structure type, and the hotkey uses the copy. The list
warns about keys Viking already uses and keys that would never fire. Changes work as soon as you save and are kept
for each volume on your computer; **Restore volume default** undoes them. Other annotators' keys do not change.

**In the properties window** (structure tags only):

1. On the **General** tab, click the empty row of the **Tags:** table and type the **Name**, then the **Value** if
   it needs one.
2. To remove tags, select their cells and press **Delete**.
3. Click **OK**.

Rows with an empty name are dropped when you save. Location tags can be set only with the hotkeys.

Use **Questionable** on the location you are unsure of (a doubtful link, a synapse you are not certain of), and say
why in the cell's notes. Use **Untraceable** on the last location of a branch you could not follow
([Mark the ends of a cell](mark-the-ends-of-a-cell.md)).

## Write notes

1. Open the **Notes** tab and type. Notes are free text.
2. Click **OK**.

To point to a spot, put the mouse on it, press **Ctrl+C**, and paste into the notes: the position is pasted as
`X`, `Y`, `Z` and `DS` values that anyone can paste into **Go to X, Y, Z**
([Share a location](share-a-location.md)).

## Set confidence and verified

On the **Misc** tab, **Confidence:** takes a number from 0 to 1 in steps of 0.1 (a new structure starts at 0.5), and
**Verified** is a check box. Click **OK** to save. Viking stores both but does not use them itself; follow your
lab's practice for them.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `Duplicate tag names are not allowed` under the **Tags:** table | Two rows have the same name (names are compared without case). | Change or delete one row. |
| A tag hotkey does nothing | The mouse was not over a location, or another command was running. | Press **Esc**, put the mouse on the location, press the key again. |
| `Unknown custom value mapping {value} found in server's webannotationsettings.xml.  Please contact an admin to update the hotkey mapping on the server.` | The volume's hotkey file gives a tag a value starting with `@` that Viking does not know (only `@Username` is known). | Tell the volume's administrator; the message names the value. |
| The label or tags do not show on the image | The labels are hidden at this zoom, or the annotations are hidden. | Zoom in; release **Space** if you are holding it. |
