---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking/LocalBookmarks/FolderUIObj.cs at 42aea291e"
  - "viking-net48:Clients/Viking/MeasurementExtension/MeasurementMenu.cs at 42aea291e"
  - Viking-Net4.8:Clients/Viking/LocalBookmarks/Global.cs (BookmarkPath, Save, Undo, RecursivelyUpdateVolumePositions, TargetFolderForNewBookmark)
  - Viking-Net4.8:Clients/Viking/LocalBookmarks/BookmarkMenu.cs
  - Viking-Net4.8:Clients/Viking/LocalBookmarks/CreateBookmarkCommand.cs
  - Viking-Net4.8:Clients/Viking/LocalBookmarks/FolderTreeControl.cs
  - Viking-Net4.8:Clients/Viking/LocalBookmarks/FolderUIObj.cs (ContextMenu, Shape, Color, Delete)
  - Viking-Net4.8:Clients/Viking/LocalBookmarks/BookmarkUIObj.cs
  - Viking-Net4.8:Clients/Viking/LocalBookmarks/BookmarkTreeNode.cs (OnDoubleClick)
  - Viking-Net4.8:Clients/Viking/LocalBookmarks/BookmarkOverlay.cs
  - Viking-Net4.8:Clients/Viking/LocalBookmarks/BookmarkGeneralPage.Designer.cs
  - Viking-Net4.8:Clients/Viking/LocalBookmarks/FolderGeneralPage.Designer.cs
  - Viking-Net4.8:Clients/Viking/LocalBookmarks/UIObjTemplate.cs (Properties..., Delete, SetParent)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/ObjectTreeView.cs (drag to a folder)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Command/DefaultCommand.cs (right double-click menu)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/State.cs (VolumeCachePath; VolumeUserDataPath from dd98fbd22)
  - Viking-Net4.8:Clients/Common/UserDataPaths.cs (BookmarksFolder, from 1.2.157)
  - Viking-Net4.8:Clients/Viking/MeasurementExtension/MeasurementMenu.cs
  - Viking-Net4.8:Clients/Viking/MeasurementExtension/MeasureCommand.cs
  - Viking-Net4.8:Clients/Viking/MeasurementExtension/MeasureOverlay.cs (Show Scale Bar)
  - Viking-Net4.8:Clients/Viking/MeasurementExtension/MeasureAxisLock.cs
  - Viking-Net4.8:Clients/Viking/MeasurementExtension/ScaleForm.cs
  - Viking-Net4.8:Clients/Viking/MeasurementExtension/ScaleForm.Designer.cs
  - Viking-Net4.8:Clients/Viking/MeasurementExtension/Global.cs (GetScaleFromXML)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs (DefaultKeyTable: Esc cancels)
  - Viking-Net4.8:SIMeasurement/LengthMeasurement.cs (ConvertToReadableUnits, ToString)
---

# Bookmarks and measuring

How to keep your own named spots in a volume, and how to measure a distance on a section in Viking.

Bookmarks are yours: they are kept on your PC, not on the annotation server, and nobody else sees them unless you
send them. Measurements are not saved at all. To send a spot to someone, or to open bookmarks someone sent you, see
[Share a location](share-a-location.md). For a scale bar in a figure, see
[Make figures from a volume](capture-images-and-frames.md).

## Bookmarks

### Place a bookmark

1. Open the **Bookmarks** tab in the panel on the left (next to **Sections**).
2. Right-click the folder to put it in, or empty space for the top level, and choose **Place Bookmark...**. A blinking
   star follows the mouse in the viewer.
3. Click the spot. Viking saves the bookmark at once, on the section you are viewing and at your current
   magnification, and names it after its position, for example `X:64047 Y:51001 Z:3`.
4. The name is ready to edit in the tree: type a name and press **Enter**.

**Esc** cancels the placing.

The star is drawn on that section only, with the bookmark's name beside it.

### Go to, rename and annotate

| To | Do this |
| --- | --- |
| Go to a bookmark | Double-click it in the tree. Viking opens its section at its position and magnification. |
| Rename it | Click the selected bookmark's name once more and type; or right-click it, **Properties...**, **Name:**. |
| Add a note | Right-click it, **Properties...**, **Comment:**. The comment shows as a tooltip in the tree. |
| Open it from the viewer | Right double-click its star: **Properties...** and **Delete**. |
| Hide all stars | **Bookmarks → Hide Bookmarks**; **Show Bookmarks** brings them back. |

### Organise them in folders

- **New folder:** right-click empty space and choose **New Folder**, or right-click a folder and choose
  **New Folder**.
- **Move:** drag a bookmark or folder onto another folder.
- **Colour and shape:** right-click a folder, **Properties...**. **Color:** and **Shape:** (**Star**, **Arrow**,
  **Ring**, or **Inherit**) set how its bookmarks are drawn. **Inherit**, and a folder with no colour, take the
  parent folder's; the top level draws gold stars.

Use a folder per task, for example one for the spots you want a reviewer to look at, then export that folder
([Share a location](share-a-location.md)).

### Delete and undo

1. Right-click a bookmark or folder and choose **Delete**. A bookmark and an empty folder go at once. A folder with
   something in it asks `Delete the folder "X" and the N bookmarks and M folders in it?` and names **Bookmarks →
   Undo Bookmark Change**; the default answer is **No**. On **Yes** the folder goes with everything in it.
2. To bring it back: **Bookmarks → Undo Bookmark Change**. It undoes one change to your own bookmarks. Choosing it
   again redoes that change.

### Where they are kept

Your bookmarks for a volume are in one file on your PC, `Bookmarks.xml`, in a `Bookmarks` folder for that volume.
Where it is:
[Your own files](../reference/vikings-local-files.md#your-own-files).

The previous version, which **Undo Bookmark Change** uses, is `BookmarksUndo01.xml` beside it. They are not on the
server: a new PC starts with none. To keep a copy, right-click the top folder and choose **Export → XML...**. To take
them to another PC with your other settings:
[Move your Viking bookmarks and settings to a new computer](move-viking-to-a-new-computer.md).

A bookmark remembers its spot in the section's own mosaic. When the volume's registration changes, the star moves with
the tissue, as annotations do ([How Viking is used to trace circuits](../explanation/viking.md)).

## Measuring

### Check the volume's scale

**Measurement → Set Scale** shows **Units of Measure:** and **Units per pixel:**, read from the volume when it opens.
RC1 opens with 2.176 nm per pixel, the same value its OData service gives (`Scale()`). Check it before you measure:
every length Viking shows is pixels times this number.

Close it with **Cancel**. Change it only if the volume's value is wrong:

1. Pick the unit and type the number.
2. Click **OK**. The new scale lasts until Viking closes; it is not saved, and it changes nothing for anyone else.

Changing only **Units of Measure:** keeps the number: 2.176 nm becomes 2.176 um, a thousand times larger. Change
the number with it.

### Show or hide the viewer's scale bar

**Measurement → Show Scale Bar** turns the bar at the lower right of the viewer on or off. The item has a check mark
while the bar is shown; the bar is on at first, and Viking remembers your choice. The bar uses the scale above, so it is not drawn when the volume gives no scale and you
have not set one. It does not change what a capture draws: figures have their own check boxes
([Make figures from a volume](capture-images-and-frames.md#add-a-scale-bar)).

### Measure a distance

1. Choose **Measurement → Measure Line**. The cursor becomes a cross.
2. Click the start point. A yellow line follows the mouse, with the length beside the cursor.
3. Hold **Shift** to keep the line horizontal, or **Ctrl** to keep it vertical.
4. Read the length. Click again to start a new line from another point.
5. Right-click to finish, or press **Esc**. The line disappears; nothing is saved.

Viking picks the unit that puts the number between 1 and 999, with three decimals, for example `303.000 nm` or
`1.250 um`. Set the scale before you choose **Measure Line**: the tool keeps the scale it was started with until you finish.

The line measures on the section in view. It has no depth: to measure along a process across sections, add the
section thickness yourself (70 nm on RC1), or use the cell's skeleton
([Get a cell's skeleton in Python](get-a-cell-skeleton.md)).

### Mosaic or Volume length

When you view a registered volume, the label shows two lengths, for example:

```text
303.000 nm Mosaic
305.000 nm Volume
```

- **Mosaic** is the length on the section's own stitched image, before registration bent it to fit its neighbours.
  Use it for sizes in the tissue: a synapse's length, a process's width.
- **Volume** is the length on the screen, after registration. It can differ from Mosaic by the registration's local
  stretch, usually a few per cent.

Why it matters: registration stretches each section a little to line it up with the next. A size measured on the
registered image carries that stretch; the mosaic length does not
([Mosaic space and volume space](../explanation/annotation-data-model.md#mosaic-space-and-volume-space)).

When only one length shows, the view has no registration, and that length is the mosaic length.

<!-- media wanted: a still of Measure Line across a synapse in RC1 with the two-line Mosaic / Volume label; needs a write-free recording (runner op menu + drag). -->

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `"{unit}" is not a unit of measure Viking knows. ...` | See [Viking error messages](../reference/viking-error-messages.md#settings-bookmarks-and-graphics). | |
| The scale bar is not in the viewer | **Measurement → Show Scale Bar** was switched off, or the volume gives no scale | Choose **Show Scale Bar** again; set the scale with **Set Scale** |
| Measure shows `<n> px (no scale: use Set Scale)` and no scale bar | The volume gives no scale. | Set the scale with **Measurement → Set Scale**; tell the volume's administrator. |
| Lengths are a thousand times too large or small | The unit was changed in **Set Scale** without the number. | Restart Viking, or set both again. |
| A bookmark's star is not in the viewer | It is on another section, or bookmarks are hidden. | Double-click it in the tree; **Bookmarks → Show Bookmarks**. |
| `Viking could not save your bookmarks, so the last change is not saved.` or `Could not read the bookmark file {path}: {reason}` | See [Viking error messages](../reference/viking-error-messages.md#settings-bookmarks-and-graphics). | |
| Your bookmarks are gone after moving to another PC | They are kept per PC. | Export them on the old PC and open or import them on the new one ([Share a location](share-a-location.md)). |
