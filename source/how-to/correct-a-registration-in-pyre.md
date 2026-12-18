---
page-kind: how-to
sources:
  - "nornir:nornir-pyre/pyre/README.txt"
  - "nornir:nornir-pyre/pyre/ui/windows/stoswindow.py"
  - "nornir:nornir-pyre/pyre/ui/windows/stosfilebrowser.py"
  - "nornir:nornir-pyre/pyre/commands/navigationcommandbase.py"
  - "nornir:nornir-pyre/pyre/stos_manual_paths.py"
  - "nornir:nornir-pyre/pyre/open_request.py"
  - "nornir:nornir-pyre/pyre/review_session.py"
  - "nornir:nornir-pyre/pyre/image_contrast.py (per-image contrast, file stamp, Auto)"
  - "nornir:nornir-pyre/pyre/settings/app.py (SavedImageContrast, ImageFileStamp)"
  - "nornir:nornir-pyre/pyre/ui/windows/contrast_adjustment_window.py"
  - "nornir:nornir-pyre/pyre/frozen_paths.py (settings and log folders)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/stosgroupnode.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh"
  - "nornir:nornir-pyre/pyre/stos_manual_paths.py (find_volume_root: nearest VolumeData.xml; Automatic rows)"
  - "Checked 2026-12-08 against tag pyre-1.8.18 (nornir-pyre e76122d): README.txt, menus and dialogs in stoswindow.py, frozen_paths.py, image_contrast.py, CHANGELOG.user.md"
  - "Local walk 2026-12-08: nornir-pyre 9c68e06 (the 1.7.43 pin) from source on Windows, real key presses, on a volume built with ghcr.io/jamesra/nornir:prod-1.7.43 from a fresh copy of RC2_4Square sections 691, 693-696; Grid32 listed a _Blob_ row per pair, the save into Grid32\\Manual asked Save STOS to another volume?, and the refine re-run logged Copy manual override stos file to output"
---

# Correct a registration in Pyre

Fix a pair of neighbouring sections that Nornir registered wrongly, by hand in {term}`Pyre`, so that the next
{term}`TEMAlign` run uses your {term}`registration`.

Each pair's registration is a {term}`slice-to-slice transform` (`.stos` file) that maps the mapped section onto its
neighbour, the control section ({term}`control section`). A wrong pair shows as a section rotated or shifted against
its neighbours, or membranes that do not continue across sections. Why it matters: a tracer follows a neurite from
section to section, so a wrong pair becomes a wrong connection. Background:
[Alignment theory](../explanation/alignment-theory.md).

## Before you start

- Pyre installed on Windows: [Installing Pyre on Windows](https://nornir.github.io/packages/pyre_install.html)
  (Nornir site).
- The volume folder reachable from the PC, by drive letter or network path.
- `TEMAlign` has run at least through the grid refines
  ([Build a volume](build-a-volume.md), step 4), and you know the pair, written `<mapped>-<control>` (for example
  `565-566`).
- A pair a build session asked you about on the review site opens differently: see
  {ref}`pairs-from-the-review-site` below.

## 1. Open the pair from its group folder

1. In Pyre, choose **File → Open STOS Folder Browser…**. In the **Stos Directory** window, click **Open Folder…**
   and choose the volume's `Grid32` folder, for example `Y:\Volumes\MyVolume\TEM\Grid32`.
2. Find the pair's row (`565-566_ctrl-TEM_Leveled_map-TEM_Leveled.stos`). The Quality column scores how well each
   pair matches (ZNCC); low scores are tinted magenta and are the first to check. Each pair also has a row ending
   `_Blob_map-TEM_Blob.stos`, with no score: the refine's starting pose from the group's `Automatic` folder. Open
   the `Leveled` row.
3. Double-click the row. Pyre opens the Source (mapped section), Target (control section) and Composite (both)
   windows.

`Grid32` holds the first grid refine, on `Leveled` images at {term}`downsample` 32, where membranes are visible.
Rows marked `[Manual]` already have a hand fix.

## 2. Look at the pair

In the Composite window, zoom with the mouse wheel, pan with a right-drag or W, A, S, D. Press **M** to match the
Source and Target windows to the Composite view, and **L** to show or hide the mesh lines.

If an image looks nearly black or washed out, set its contrast: **View → Contrast…** opens the Contrast Adjustment
window, with a Source and a Target tab. **Auto** clips the darkest and brightest 0.5% of the tissue pixels (the black
masked border is left out) and sets the gamma; **Reset** goes back to Min 0, Max 255, gamma 1. The contrast changes
what you see and what **Space** aligns on; it is not written into the `.stos` file.

Pyre remembers the contrast of each image file. A noise-quantized (`Quantized`) image you have not adjusted opens at
Auto, any other at Min 0, Max 255, gamma 1. The saved contrast is stamped with the file's modification time and size,
and for a quantized image its noise step. When Nornir rebuilds the image at the same path (a re-import, a re-quantization),
the stamp no longer matches, so Pyre drops your old setting and opens the image at Auto (or Min 0, Max 255) again;
set it again by hand if you need to. The contrasts are kept in the installed Pyre's settings file,
`%APPDATA%\Nornir\Pyre\settings.json`.

The Composite window draws the mapped section (Source) in magenta over the control section (Target) in green. Where
they are in register the overlay is gray and each membrane appears once. Where they are not, each membrane appears
twice, once in each colour, side by side.

```{figure} ../_static/figures/pyre-correction/01-wrong-pair.jpg
:alt: Pyre's Composite window showing sections 695 (magenta) and 694 (green) overlaid. The magenta section is rotated and shifted against the green one, so every membrane appears twice, once in each colour; yellow circles mark the grid of control points.

A wrong pair in Pyre's Composite window: section 695 (magenta) is rotated and shifted against section 694 (green),
so membranes appear twice. Check that membranes continue from one section into the next; a tracer following a
neurite across this pair would jump to a different cell. The yellow circles are the control points. Drawn by Pyre
from Nornir's test data (RC2 sections 695 and 694, downsample 8); the error was introduced for this demonstration.
```

## 3. Get the pose roughly right

For a section that is rotated, shifted or flipped against its neighbour, start from a rigid transform:

1. **Transform → Convert Transform Type → Rigid**.
2. Drag in the Composite window to move the mapped section. **Ctrl+scroll** rotates it about the cursor
   (**Ctrl+Shift+scroll** in finer steps). **F** flips it.
3. Press **Shift+Space** to search the angle (±7.5° in 1° steps), translation and scale from there, or **Space** to
   refine translation and scale at the current angle. Both are also in the **Registration** menu.

For a section that is far off, **Registration → Estimate Rotation and Translation → Brute Force (Slow)** asks which
angles, scales and flips to search, then keeps the best.

## 4. Refine the detail

For a pair that is close but wrong in places, keep (or convert to) a grid or mesh transform and move control points:

- Drag a point to move it. **Space** auto-aligns the selected points and the point under the cursor; **Shift+Space**
  on a mesh auto-aligns every point.
- On a grid transform, **Shift+Space** runs one grid-refine pass; **Registration → Refine w/ Grid…** runs several.
- **Esc** cancels running alignments. **Ctrl+Z** undoes; **Ctrl+Y** (or **Ctrl+X**) redoes. **Tab** cycles the view mode in the current window.

Zoom in until you can see single membranes, then move the points nearest to where they appear twice. A selected
point is drawn with a blue ring, the others with a yellow one. If yellow points are hard to tell from the green
image, turn on **Registration → Transform Settings… → Point / Mesh → Colour-blind display** (white points, selected
ones black, white mesh lines).

```{figure} ../_static/figures/pyre-correction/02-move-points.jpg
:alt: Pyre's Composite window zoomed in on one grid cell after the rough pose is right. One control point, drawn as a blue ring among the yellow rings of the other control points, is selected and has been moved into place; around the three corners not yet moved, membranes still appear twice, in magenta and green, offset from each other.

The same pair after the rough pose, zoomed in. The selected point (blue) is in place; around the other corners of
its grid cell, membranes still appear twice.
```

```{figure} ../_static/figures/pyre-correction/03-registered.jpg
:alt: The same zoomed view after the four control points are back in place. The overlay is mostly gray and each membrane appears once, running continuously from section 695 into 694.

After the points are moved: each membrane appears once and continues from section 695 into 694. This is what to
check before saving: a membrane that still appears twice can send a traced neurite into the wrong cell.
```

The whole correction, from the wrong pair to registered:

```{raw} html
<video controls muted playsinline preload="none" width="900" style="width:100%;height:auto" aria-label="Pyre correction movie: control points are moved in Pyre's Composite window until RC2 sections 695 and 694 are registered. Text version below." poster="../_static/figures/pyre-correction/correction-poster.jpg">
  <source src="../_static/figures/pyre-correction/correction.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/pyre-correction/correction.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Pyre's Composite window, drawn by Pyre from Nornir's test data (RC2 sections 695 and 694, {term}`downsample` 8). The
error was introduced for this demonstration, and a script moves the points along straight paths; in Pyre you drag
them or press **Space**.

Text version of the movie: the wrong pair from the first figure is rotated and shifted into rough register (step 3).
The view then zooms in on a grid cell where membranes still appear twice, and its four control points are selected
and moved one at a time until each membrane appears once and continues from one section into the next.

Every binding: **Help → Mouse and Keyboard Controls** (F1) in Pyre.

## 5. Save it as the pair's hand fix

1. **File → Save STOS File…** (Ctrl+S). Opened from the folder browser, the dialog starts in the group's `Manual`
   folder (`Grid32\Manual`) with the pair's file name.
2. Keep that folder and name. Nornir uses a file in `Manual` only when its name is the same as the pair's file in the
   group folder.
3. Pyre then asks `Save STOS to another volume?`, even for a pair opened from this volume. Read the paths it lists:
   when **Saving to volume** is this volume's group folder (`...\TEM\Grid32`) and every image is in this volume's
   section folders (`...\TEM\0565\...`), click **Save anyway**. When an image is in another volume, click
   **Cancel**.

A file in `Grid32\Manual` replaces that pair's `Grid32` result; the second refine then refines it at downsample 16.

## 6. Re-run the refines

In the {term}`build appliance` shell:

```bash
TEMAlign /storage4/Volumes/MyVolume -start-at RefineSectionAlignment#1 -stop-after RefineSectionAlignment#2
```

The log says `Copy manual override stos file to output: <file name>` for each hand fix. Other pairs are reused
unchanged. Check the pair again, then fix the next one. When every pair is right, build the volume
([Build a volume](build-a-volume.md), step 6).

(pairs-from-the-review-site)=

## Pairs from the review site

A build session can ask for a hand registration on the review site. Its **Open in Pyre** button starts Pyre, which
downloads the pair's `.stos`, images and masks. Fix the pair as in steps 2 to 4, then choose
**File → Submit to Review…**; the session installs your registration as the pair's hand fix.
Use the newest Pyre installer. More: [Answer volume review questions](answer-review-questions.md).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| The fix is ignored; no `Copy manual override stos file to output` line in the log | The file is not in the group's `Manual` folder, or its name differs from the pair's file. | Save it again as step 5. |
| `Manual override <path> is ignored: StosGroup <group> uses Manual/<file name> for section pair <pair>` | The file in `Manual` is for the right pair but has another name (for example a filter or channel name from before a rename), so Nornir does not use it. The warning appears once per file per run. | Rename the file to the name in the message, or save the fix again as step 5. |
| An older hand fix wins over a new one | A file in `Grid32\Manual` always wins. | Replace that file with the new fix. |
| `Save STOS to another volume?` | Pyre asks on every save into a volume's group folder; it is a real problem only when an image path it lists is in another volume. | Images all in this volume: **Save anyway** (step 5). An image in another volume: **Cancel**, and open the pair from this volume's group folder. |
| `STOS not found`: `No auto STOS file exists for <mapped>-<control>_ctrl-TEM_Blob_map-TEM_Blob.stos.` | You opened or stepped onto a `_Blob_` row: the refine's starting pose in `Automatic`, which opens only with **File Source** set to **Input**. | **OK**, then open the pair's `Leveled` row. |
| `The STOS file does not exist or cannot be reached:` | A `pyre://open` link or a double-clicked file names a path this PC cannot reach. | Map the drive or use the network path. |
| `Download failed (HTTP 404):` | A review link's file is no longer on the review site. | Reload the review page and open it again. |
| `The review site refused the .stos (HTTP ...)` | The review question was answered or closed. | Reload the review page. |
| One image nearly black or washed out; the other looks normal | Its contrast does not suit it. | **View → Contrast…**, that image's tab, **Auto** (step 2). |
| Blank or black windows | Graphics driver. | Update the driver ([Installing Pyre on Windows](https://nornir.github.io/packages/pyre_install.html), troubleshooting). |

Pyre's session logs are in `%LOCALAPPDATA%\Nornir\Pyre\logs`; send that folder, zipped, with a problem report.

## Less common

- **Fix the brute-force result instead.** A file saved in `StosBrute64\Manual` (on the {term}`blob filter` images
  at downsample 64) replaces the brute-force pose, and both grid refines then improve it. Re-run with
  `TEMAlign <volume> -start-at AlignSections -stop-after RefineSectionAlignment#2`.
- **Register two images from scratch:** **File → Open Source Image…** and **File → Open Target Image…**, then the
  steps above, then **File → Save STOS File…**.
- **Open a `.stos` from outside Pyre:** double-click it in Explorer (when the installer registered Pyre for `.stos`),
  run `pyre.exe <path>.stos`, or follow a link `pyre://open?stos=<path>`, where `<path>` is the percent-encoded full
  drive or network path (JavaScript `encodeURIComponent(path)`, Python `urllib.parse.quote(path, safe='')`). Pyre
  refuses any other link and says why.

Tissue images on this page: RC2 ([Marc et al. 2013](https://pubmed.ncbi.nlm.nih.gov/24016532/)).
