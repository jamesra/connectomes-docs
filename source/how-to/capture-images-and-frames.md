---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Command/ScreenCaptureCommand.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Command/RectangleCommand.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/ScreenshotForm*.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/FrameCapturesForm*.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/TileExportForm*.cs
  - Viking-Net4.8:Clients/Viking/NGVV/Util/FrameExportPlan.cs
  - Viking-Net4.8:Clients/Viking/NGVV/Properties/Settings.Designer.cs
  - Viking-Net4.8:Clients/Viking/MeasurementExtension/MeasurementMenu.cs
  - Viking-Net4.8:Clients/Viking/MeasurementExtension/MeasureOverlay.cs
  - Viking-Net4.8:Clients/Viking/MeasurementExtension/Global.cs
  - Viking-Net4.8:Clients/Viking/MeasurementExtension/CaptureScaleBar.cs
  - Viking-Net4.8:Clients/Viking/MeasurementExtension/ScaleBarLayout.cs
  - Viking-Net4.8:Clients/Viking/NGVV/Util/CaptureScaleBarOptions.cs
  - Viking-Net4.8:VikingChangelog.md
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/Scale() (2.176 nm per pixel in X and Y, 70 nm in Z)"
  - "connectomes-docs:media/scripts/viking_clips/clips/capture-clean-figure.yaml"
  - "connectomes-docs:media/scripts/viking_clips/clips/hide-overlays.yaml"
---

# Make figures from a volume

How to save an image of a volume from Viking for a paper or a talk, know its size in nanometres, add a scale bar,
leave the annotations off, and cite the volume.

Viking has three image exports, all on the **Commands** menu:

| Export | Gives you | Use it for |
|---|---|---|
| **Capture Screen** (or press **Z**) | One PNG of a rectangle you drag on the section, plus a `.txt` with its position | A single figure panel |
| **Export Frames** | One PNG per row of a table of positions | A series: the same cell on several sections, or several cells |
| **Export Tiles** | The whole section (or a range of sections) as 512 x 512 pixel PNG tiles | Your own image pyramid or analysis software, not a figure |

From Viking 1.2.157 ([not yet released](install-viking.md#viking-versions)), **Ctrl+Shift+C** copies the view, as shown, to the clipboard as an image at the window's size;
before that Viking has no "copy image" command. **Ctrl+C** copies the position as text
([Share a location](share-a-location.md)). A Windows screenshot (**Win+Shift+S**) works for a quick look, but it is limited to your screen's pixels and
includes whatever is drawn over the image.

## Which volumes you may publish

The documentation shows only the volumes in [Example volumes](../reference/example-volumes.md), each listed with the
paper that made it public. For any other volume, ask the lab that owns it before you publish a figure.

## Capture one figure panel

1. Go to the section and spot you want ([Find a cell](find-a-cell.md), **Ctrl+G**). Set the channels and contrast
   you want in the picture first ([View molecular channels](view-molecular-channels.md)); the capture draws the
   section as the viewer draws it.
2. Choose **Commands → Capture Screen**, or press **Z**. The pointer becomes a cross.
3. Left-click one corner of the area, drag to the opposite corner and release. The **Screenshot Parameters**
   dialog opens.
4. Check the fields:

   | Field | Meaning | Default |
   |---|---|---|
   | **Center X**, **Center Y** | Centre of the area, in {term}`volume space` pixels | The rectangle you dragged |
   | **Image Width**, **Image Height** | Size of the saved image, in image pixels | The rectangle at the chosen downsample |
   | **Use Viewer's Current Downsample Level** | Save at the zoom you are viewing | Checked |
   | **Downsample Factor** | Clear the box above to set the {term}`downsample` yourself | 1 |
   | **Folder**, **File** | Where the image goes; **...** opens a file picker | `%UserProfile%\Pictures`, `ScreenShot_001.png` |
   | **Include overlays:** | Draw annotations and bookmarks into the image (before Viking 1.2.157, also the viewer's scale bar) | Checked |
   | **Scale bar (bottom-right image)** | From Viking 1.2.157: one scale bar for the whole image in its lower-right corner ([Add a scale bar](#add-a-scale-bar)) | Checked |
   | **Scale bar as a separate transparent file** | From Viking 1.2.157: also save the bar on its own as `<File>_scalebar.png` | Cleared |

   Changing the downsample keeps the same area and changes the number of pixels: a smaller downsample gives a larger,
   more detailed image. At downsample 1 each image pixel is one pixel of the microscope image; below 1 Viking only
   enlarges pixels.
5. For a clean figure, clear **Include overlays:** (see [Leave the annotations off](#leave-the-annotations-off)).
6. Click **Capture**. Viking writes two files to the folder:
   - the image, named from **File** with the section, centre, viewer size and downsample appended, for example
     `ScreenShot_001_Z3_X64047_Y51001_W1600_H900_DS2.png` (`W` and `H` are the size of Viking's viewer window, not of
     the image);
   - `ScreenShot_001.txt`, with the file name, the X and Y of the area's lower-left corner, Z, the area's width and
     height in volume pixels, and the downsample.

   The number in **File** goes up by one after each capture, so the next one does not overwrite this one.

An image wider or taller than 2048 pixels is saved as a grid of PNGs, each at most 4096 pixels on a side (2048 on
older graphics cards). Each file name carries that tile's centre; join them in your image software.

```{figure} ../_static/figures/viking-clips/capture-clean-figure-still.png
:alt: An electron micrograph of RC1 section 3 at downsample 8 with no annotations, labels or scale bar drawn over it: a cluster of cell bodies with large round nuclei, in grey.
:width: 100%

RC1 section 3 at downsample 8 with overlays off, as a capture without **Include overlays:** looks. Each pixel is
17.4 nm.
```

## Know the size of a pixel

An image pixel is the volume's pixel size times the downsample you captured at (in the `.txt`, and in the `DS` part
of the file name).

- RC1: 2.176 nm per pixel at downsample 1, so 4.352 nm at downsample 2 and 17.408 nm at downsample 8. Sections are
  70 nm thick.
- Any volume: **Measurement → Set Scale** shows the volume's **Units per pixel** and **Units of Measure**, read from
  the volume when it opens. Close it with **Cancel**; a change there alters only your scale bar and measurements.

## Add a scale bar

From Viking 1.2.157, **Capture Screen** and **Export Frames** each have two check boxes for the scale bar,
independent of the overlays, and remembered for next time:

- **Scale bar (bottom-right image)** (checked at first): draws one bar, sized for the whole image, in its lower-right
  corner: a black bar with its length written in white inside it. When a large capture is saved as a
  grid of PNGs, only the bottom-right PNG gets the bar.
- **Scale bar as a separate transparent file** (cleared at first): saves the same bar alone, black on a transparent
  background, as `<name>_scalebar.png` beside the image (`ScreenShot_001_scalebar.png`, or
  `<File Prefix><frame number>_scalebar.png` for a frame), to place anywhere in your figure. It has the image's
  scale, so keep it at the same size as the image when you lay them out.

Viking picks the bar's length the way it does for the viewer's own bar. If the volume's scale is unknown (no scale in
the volume and none set in **Measurement → Set Scale**), no bar is added.

Before 1.2.157 there are no such check boxes. The bar is the viewer's overlay, which **Measurement → Show Scale Bar**
turns on and off: it is in a capture only when **Include overlays:** is checked, which also draws the annotations,
and in an image saved as a grid, each PNG has its own bar.

To draw the bar in your figure software instead:

1. Choose the bar's length, for example 1 µm.
2. Divide it by the image's nm per pixel: on RC1 at downsample 2, 1000 nm / 4.352 nm = 230 pixels.
3. Draw a bar that many image pixels long. Scale the bar with the image if you resize it.

To check a distance in Viking, use **Measurement → Measure Line**.

## Leave the annotations off

- In **Screenshot Parameters** or **Frame Capture Setup**, clear **Include overlays:** / **Include Overlays**. The
  image then has only the section: no annotations, labels, links or bookmark stars (and, before Viking 1.2.157, no
  scale bar; from 1.2.157 the **Scale bar** check boxes decide that on their own). The section number
  shown in the viewer is never drawn into a capture.
- To see the clean view before you capture, hold **Space**: Viking hides every overlay while it is held.
- With overlays on, **Bookmarks → Hide Bookmarks** keeps the bookmark stars out of the image.

Holding **Space** and letting go (8 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Hide overlays movie: holding Space hides the annotations on RC1 section 3, leaving the grey micrograph. Text version below." poster="../_static/figures/viking-clips/hide-overlays-still.png">
  <source src="../_static/figures/viking-clips/hide-overlays.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/hide-overlays.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/hide-overlays.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: RC1 section 3 around cell 180, with coloured discs, labels and section links drawn over the tissue.
The annotations disappear, leaving only the grey micrograph with its membranes and nuclei, as a capture without
overlays shows it; then they come back.

## Export a series of frames

1. Choose **Commands → Export Frames**. The **Frame Capture Setup** dialog opens.
2. Fill one row per image:

   | Column | Meaning | Blank means |
   |---|---|---|
   | **X**, **Y** | Centre of the frame, in volume space | Required |
   | **Z** | Section number | Required |
   | **Image Width**, **Image Height** | Image size in pixels | 512 |
   | **Down Sample** | Downsample of the image | 1 |

   To paste rows from a spreadsheet, select the first row and press **Ctrl+V**. Paste numbers only, one row per line,
   columns separated by tabs. From Viking 1.2.157 you can also paste the text **Ctrl+C** copies in the viewer
   (`X: 64047.3 Y: ...`): it fills X, Y, Z and the downsample and leaves the size at its default. Before 1.2.157 that
   text does not paste here; type its numbers into the row.
3. Set **Path** (the folder; **...** picks one), **File Prefix** and **1st Frame #**. Check or clear **Include
   Overlays**, and from Viking 1.2.157 the two scale bar boxes ([Add a scale bar](#add-a-scale-bar)); they apply to
   every frame.
4. Click **Export**. A progress window shows each frame; cancel stops after the frame in progress. Rows on sections
   the volume does not have are skipped. The viewer goes back to your section when the export ends.

Each image is named `<File Prefix><frame number>` plus the same `_Z..._DS...` ending as a capture, for example
`cell180_1_Z3_X64047_Y51001_W1600_H900_DS1.png` for prefix `cell180_`. The first time, **Path** is your Pictures
folder from Viking 1.2.157 (before: Viking's own working folder); set it to a folder of your own.

## Export whole sections as tiles

**Export Tiles** writes the whole section, without overlays, as 512 x 512 pixel PNG tiles at one downsample.

1. Choose **Commands → Export Tiles**. The **Export Tiles Configuration** dialog opens.
2. Set **Output Directory** with **...** (pick a real folder; see Troubleshooting), **Downsample Level** (a whole
   number), and either **Export Tiles for all sections** or **First Section in Range** and **Last Section in Range**.
3. Click **OK**.

Tiles go to `<Output Directory>\<volume name>\<section, 3 digits>\Tiles\<downsample, 3 digits>\X000_Y000.png`, with
one `<section, 4 digits>.xml` per section giving the grid size and downsample. Tiles already on disk are kept, so
running the export again finishes an interrupted one.

## Cite the volume

Cite the paper listed for the volume in [Example volumes](../reference/example-volumes.md), and say which sections,
downsample and channels the figure shows.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| A capture shows old overlays or an older version of the annotations | Before Viking 1.2.157, a file with the same name already in the folder was reused instead of drawn again; the name does not record whether overlays were on. From 1.2.157 Viking always draws again and overwrites it. | Use Viking 1.2.157 or later, or choose a new or empty folder or a new **File** name and capture again. |
| Several PNGs instead of one | The image is wider or taller than 2048 pixels. | Join the tiles, or capture at a larger downsample. |
| Message box **Screen capture**: `Could not save the screenshot: {reason}` | The PNG could not be written: disk full, folder missing, file locked or read-only. | Pick another folder with **...** and capture again. |
| `Error creating meta-data file for screen capture:` and a reason | The `.txt` beside the image could not be written. | The image may still be saved; check the folder, or pick a writable one. |
| Message box **Export frames**: `Could not export frames: {reason}` | A frame could not be drawn or written. | Check the folder and free space; frames already written are kept. |
| `Row {n} of the frame list could not be read: X, Y and Z must be filled in, and every cell must be a number.` | A row has an empty X, Y or Z, or a cell with text in it. | **Cancel** to fix the row, or **OK** to skip it and export the others. From Viking 1.2.157; before, the message was `Could not parse row #{n} skipping`, counting rows from 0. |
| Message box **Export Tiles**: `Could not export tiles: {reason}` | A tile could not be drawn or written; the export stopped. The section that failed has no `.xml`. | Fix the cause and run it again; tiles already on disk are not redone. |
| A folder named `%UserProfile%` appears in an odd place after **Export Tiles** | Before Viking 1.2.157, the dialog's starting **Output Directory** is the text `%UserProfile%`, which Export Tiles does not expand. From 1.2.157 it starts in your user folder. | Pick the folder with **...** before **OK**. |
| Export Tiles stops with an error on a volume with molecular channels | Before Viking 1.2.155, a channel missing at one of the sections stopped the export. | Use Viking Test 1.2.155 or later; the signed Viking has the fix from its next release ([Viking versions](install-viking.md#viking-versions)). |
