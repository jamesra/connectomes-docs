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
  - Viking-Net4.8:Clients/Viking/NGVV/Util/CaptureFiles.cs (typed name, name_r<row>c<col> pieces, name.txt, SingleImageMaxPixels 16384, .tif/.tiff)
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

**Ctrl+Shift+C** copies the view, as shown (annotations and scale bar included), to the clipboard as an image at the
window's size, ready to paste into a document or message. **Ctrl+C** copies the
position as text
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
   | **Include overlays:** | Draw annotations and bookmarks into the image | Checked |
   | **Scale bar (bottom-right image)** | One scale bar for the whole image in its lower-right corner ([Add a scale bar](#add-a-scale-bar)) | Checked |
   | **Scale bar as a separate transparent file** | Also save the bar on its own as `<File>_scalebar.png` | Cleared |
   | **Save as a single image** | Shown only when the image is wider or taller than 16,384 pixels: save it as one file instead of a grid of pieces ([Large images](#large-images)) | Cleared |

   Changing the downsample keeps the same area and changes the number of pixels: a smaller downsample gives a larger,
   more detailed image. At downsample 1 each image pixel is one pixel of the microscope image; below 1 Viking only
   enlarges pixels.
5. For a clean figure, clear **Include overlays:** (see [Leave the annotations off](#leave-the-annotations-off)).
6. Click **Capture**. Viking writes two files to the folder:
   - the image, with exactly the name in **File**, for example `ScreenShot_001.png`. A name ending in `.tif` or
     `.tiff` saves a TIFF; any other name saves a PNG;
   - `ScreenShot_001.txt`, giving the image's file name, the section (Z), the centre and the width and height in
     volume pixels, the image size, the downsample and the image's pixel size.

   The number in **File** goes up by one after each capture, so the next one does not overwrite this one. A file of
   the same name is drawn again and replaced, as the note in the dialog says.

(large-images)=
### Large images

An image up to 16,384 pixels on each side is saved as one file. A larger one is saved as a grid of pieces named
`ScreenShot_001_r1c1.png`, `ScreenShot_001_r1c2.png`, ... (row 1 at the top), each at most 4096 pixels on a side
(2048 on older graphics cards), unless you check **Save as a single image**. For a single very large image, give
**File** a `.tif` name: Viking writes a tiled TIFF, which Fiji, QuPath and napari open quickly at any size.

```{figure} ../_static/figures/viking-clips/capture-clean-figure-still.png
:alt: An electron micrograph of RC1 section 3 at downsample 8 with no annotations, labels or scale bar drawn over it: a cluster of cell bodies with large round nuclei, in grey.
:width: 100%

RC1 section 3 at downsample 8 with overlays off, as a capture without **Include overlays:** looks. Each pixel is
17.4 nm.
```

## Know the size of a pixel

An image pixel is the volume's pixel size times the downsample you captured at. The `.txt` beside the image gives both, and the image's pixel size.

- RC1: 2.176 nm per pixel at downsample 1, so 4.352 nm at downsample 2 and 17.408 nm at downsample 8. Sections are
  70 nm thick.
- Any volume: **Measurement → Set Scale** shows the volume's **Units per pixel** and **Units of Measure**, read from
  the volume when it opens. Close it with **Cancel**; a change there alters only your scale bar and measurements.

## Add a scale bar

**Capture Screen** and **Export Frames** each have two check boxes for the scale bar,
independent of the overlays, and remembered for next time:

- **Scale bar (bottom-right image)** (checked at first): draws one bar, sized for the whole image, in its lower-right
  corner: a black bar with its length written in white inside it. When a large capture is saved as a
  grid of pieces, only the bottom-right piece gets the bar.
- **Scale bar as a separate transparent file** (cleared at first): saves the same bar alone, black on a transparent
  background, as `<name>_scalebar.png` beside the image (`ScreenShot_001_scalebar.png`, or
  `<File Prefix><frame number>_scalebar.png` for a frame), to place anywhere in your figure. It has the image's
  scale, so keep it at the same size as the image when you lay them out.

Viking picks the bar's length the way it does for the viewer's own bar. If the volume's scale is unknown (no scale in
the volume and none set in **Measurement → Set Scale**), no bar is added.

To draw the bar in your figure software instead:

1. Choose the bar's length, for example 1 µm.
2. Divide it by the image's nm per pixel: on RC1 at downsample 2, 1000 nm / 4.352 nm = 230 pixels.
3. Draw a bar that many image pixels long. Scale the bar with the image if you resize it.

To check a distance in Viking, use **Measurement → Measure Line**.

## Leave the annotations off

- In **Screenshot Parameters** or **Frame Capture Setup**, clear **Include overlays:** / **Include Overlays**. The
  image then has only the section: no annotations, labels, links or bookmark stars (the **Scale bar** check boxes
  decide the scale bar on their own). The section number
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
   columns separated by tabs. You can also paste the text **Ctrl+C** copies in the viewer
   (`X: 64047.3 Y: ...`): it fills X, Y, Z and the downsample and leaves the size at its default.
3. Set **Path** (the folder; **...** picks one), **File Prefix** and **1st Frame #**. Check or clear **Include
   Overlays** and the two scale bar boxes ([Add a scale bar](#add-a-scale-bar)); they apply to
   every frame.
4. Click **Export**. A progress window shows each frame; cancel stops after the frame in progress. Rows on sections
   the volume does not have are skipped. The viewer goes back to your section when the export ends.

Each image is named `<File Prefix><frame number>.png`, for example `cell180_1.png` for prefix `cell180_`, with
`cell180_1.txt` beside it as for a capture. Images of the same name in **Path** are drawn again and replaced. The
first time, **Path** is your Pictures folder; set it to a folder of your own.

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
| Several files `_r1c1`, `_r1c2`, ... instead of one | The image is wider or taller than 16,384 pixels and **Save as a single image** was cleared. | Capture again with it checked (a `.tif` name for very large images), or at a larger downsample. |
| Message box **Screen capture**: `Could not save the screenshot: {reason}` | The image or the `.txt` beside it could not be written: disk full, folder missing, file locked or read-only. The `.txt` is written last, so the image may be saved without it. | Pick another folder with **...** and capture again. |
| Message box **Export frames**: `Could not export frames: {reason}` | A frame could not be drawn or written. | Check the folder and free space; frames already written are kept. |
| `Row {n} of the frame list could not be read: X, Y and Z must be filled in, and every cell must be a number.` | A row has an empty X, Y or Z, or a cell with text in it. | **Cancel** to fix the row, or **OK** to skip it and export the others. |
| Message box **Export Tiles**: `Could not export tiles: {reason}` | A tile could not be drawn or written; the export stopped. The section that failed has no `.xml`. | Fix the cause and run it again; tiles already on disk are not redone. |

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
