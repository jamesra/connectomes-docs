---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/reporting.py (HTMLFromFilterNode: Optimized/Unoptimized, Locked/Unlocked, contrast; RowReport columns; HTMLFromIDocDataNode; HTMLFromLogDataNode; __ValueToTableRow bgcolor)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (MosaicReport ColumnXPaths)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh (MosaicReport -AssembleFilter Leveled -AssembleDownsample 16 -Output MosaicReport; after AssembleTiles from 1571db6, release 1.7.35)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (MosaicReport -Output VolumeReport)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py (PlotDefocusSurface)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/serialemlog.py (PlotDriftSettleTime, PlotDriftGrid)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/registration.py (_SaveTranslateReport, NeedsReview)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/translate_report.py (check_joins review_reasons)"
  - "connectomes-docs:media/scripts/nornir_mosaic_report_figures.py"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.34 (sha256:49d1418d27a5), the Nornir tutorial volume (figures)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358): TEMBuild runs MosaicReport after AssembleTiles (step list, 2026-12-06)"
---

# Read the mosaic report and decide what to fix

Go through `MosaicReport.html` one section at a time, and decide for each section whether to keep it, rebuild it
with other settings, or fix it by hand before registering.

A mosaic error becomes a broken membrane or a doubled structure that a tracer can follow into the wrong cell, and a
pruned tile becomes a hole where a neurite or synapse can no longer be followed. The report is the quickest place to
catch both, before `TEMAlign` builds on them. Where the report sits in the order of the work is
[Build a volume](build-a-volume.md), step 3.

## Open the report

`TEMBuild` writes `MosaicReport.html` in the volume folder, with its thumbnails in `MosaicReport/`. `TEMAlign` writes
`VolumeReport.html` beside it: the same rows with the registered image of each section added. Open the file from the
volume share in any browser; the thumbnails and links are relative to the volume folder.

The report has one row per section, highest section number first, 50 rows to a page.

```{figure} ../_static/figures/mosaic-report/mosaic-report-row.png
:alt: One row of a Nornir mosaic report, for section 696. From left: the assembled section image with an Unoptimized (Quantized) and an Unlocked label and the range 15 - 35; a 3D plot of defocus deviation from a plane with the microscope settings below it; a plot of stage drift against dwell time and a grid of capture positions, with capture times and drift figures below; links to the manual offsets, translate settings and translate report; a histogram of tile prune scores with the threshold 400 marked. A grey notes bar runs along the bottom.

One row of the report. Nornir test data, RC2 section 696 (the test data keep 4 of the 813 tiles the capture log
records), built with Nornir 1.7.34 and shown as written. In 1.7.34 `TEMBuild` wrote this report just before it
made the Viking tiles, so the label reads `Unoptimized (Quantized)`. From Nornir 1.7.35 it writes the report after
the tiles, so the label reads `Optimized (Quantized)`, as in the volume report `TEMAlign` writes later.
```

## Read each column

### The assembled section

```{figure} ../_static/figures/mosaic-report/mosaic-report-image-defocus.png
:alt: Left part of a mosaic report row for section 696: the assembled section image, grey tissue full of cell profiles, with a thin dark strip along the bottom-left edge where no tile covers; below it the labels Unoptimized (Quantized), Unlocked, 15 - 35 and Gamma 1. To the right a 3D surface titled Defocus deviation from planar fit, mostly flat with a few spikes, and the settings Exposure Time 0.5 sec, Magnification 5000 X, Pixel Spacing 21.76, Spot Size 2, Target Defocus -0.5.

The assembled section and the defocus column. RC2 section 696.
```

The image is the section's `Leveled` image at {term}`downsample` 16; click it for the finest assembled image. Look
for:

- **Seams:** a straight line where membranes break, step sideways or show twice. The tiles on one side were placed
  wrong.
- **Holes or missing corners** inside the tissue: tiles were pruned, or never captured.
- **Uneven brightness** from tile to tile, or a section much darker or flatter than its neighbours.

The labels under it:

| Label | Meaning |
|---|---|
| `Optimized` / `Unoptimized` | Whether this filter has Viking tiles (a {term}`tileset`). A crushed section's tiles are in its `Quantized` filter. From Nornir 1.7.34 its `Leveled` filter shows `Optimized (Quantized)` or `Unoptimized (Quantized)`, the state of those tiles. Before 1.7.34 it always shows `Unoptimized`; that is not a problem. In the mosaic report from 1.7.35 on, `Unoptimized (Quantized)` means the section's Viking tiles were not made. |
| `Locked` / `Unlocked` | Whether the filter is {term}`locked`: a later build keeps it as it is. |
| `15 - 35`, `Gamma 1` | The display range, in stored codes, that maps to black and white in the `Leveled` image ([Change the contrast or prune cutoff](change-contrast-or-prune-cutoff.md)). |

### Defocus and microscope settings

From the section's SerialEM `.idoc`. The surface is each tile's recorded defocus, in µm, minus a plane fitted to
all of them, over the stage position. A flat surface means focus followed the section. A spike is a tile whose
autofocus missed: look at that part of the assembled image for blur, where membranes and synaptic vesicles cannot be
told apart. Below it are the capture settings (`Pixel Spacing` is in Å per pixel, as SerialEM records it).

### Stage drift

```{figure} ../_static/figures/mosaic-report/mosaic-report-drift.png
:alt: Middle part of a mosaic report row for section 696: a line plot titled Stage settle time, max drift 5.42, drift in nm per second against dwell time in seconds, one line per tile, falling to about 2 to 4 nm per second; a grid of grey squares, one per capture position, in a circle; below, tables of capture timing (813 tiles, total time 5:17:14) and tile drift (average 2.22, min 0.8, max 5.42 nm per second).

Stage drift and capture times from the SerialEM log. RC2 section 696.
```

From the SerialEM log. The line plot shows, for each tile, the stage drift in nm/s while the microscope waited
before taking it. A tile taken while the stage still moved is smeared along the drift. The grid has one square per
capture position: the larger the square, the more the stage still drifted when that tile was taken. From Nornir
1.7.34 its title says so: "Last drift reading at each capture position in mosaic, square area grows with sqrt(last
drift)". (Before 1.7.34 the title reads "radius = dwell time ^ 2, color = # of tries"; the squares are sized the
same way and all grey.) The tables give the tile count, capture times and the average, lowest and highest drift. Compare `Max` with
other sections of the same run.

### Translate links and prune scores

```{figure} ../_static/figures/mosaic-report/mosaic-report-prune.png
:alt: Right part of a mosaic report row for section 696: links Manual Offsets, Translate Mosaic Settings and Translate Report, and a histogram titled Threshold 400.0 of tile prune scores (counts against intensity 400 to 700), with a green line at 400 and every bar to the right of it, near 650 and 700.

The translate files and the prune scores. RC2 section 696.
```

- **Manual Offsets**, **Translate Mosaic Settings**, **Translate Report**: the files beside the section's mosaic
  (below).
- **The histogram** counts the tiles at each prune score (the axis reads "Intensity"); the green line is the cutoff.
  Tiles left of the line were left out of the mosaic. The full chart with every tile is
  `Quantized/PruneScores_*.svg` in the section's channel folder.

The grey bar under the row is the section's capture notes.

## Find the sections flagged for review

The report does not show it, but `Mosaic` checks every section's tile layout after Translate and marks a section whose
blocks of tiles may be joined in the wrong place. List them:

```bash
grep -rl 'NeedsReview="1"' "$VOL" --include=VolumeData.xml
```

For each one, open its **Translate Report** link (`Translated_Prune_TranslateReport.json`) and read
`review_reasons`. Each reason is one of:

| Reason in the report | What it means |
|---|---|
| `Besides its main block of <n> tiles, the mosaic has blocks of <m> tiles that no matching overlap connects to it.` | A block was placed only by its stage position. |
| `The mosaic splits into blocks that overlap only where their texture does not continue ...` | Two blocks overlap, but membranes do not continue across the join: one is probably misplaced. |
| `<n> overlaps along <k> line(s) do not match although both of their tiles match the tiles around them, ...` | A row or column of tiles is shifted against its neighbours. |
| `A group of <n> tiles overlaps no other tile, so only its stage position placed it and nothing can check it.` | Nothing in the images confirms where that group sits. |

Look at the join in the assembled image. If it is wrong, fix it with a manual offset:
[Fix a section's tile placement with manual offsets](fix-tile-placement-with-manual-offsets.md).

## Decide what to fix

| What you see | Likely cause | What to do |
|---|---|---|
| A seam, broken or doubled membranes; `NeedsReview="1"` | Tiles joined in the wrong place. | A manual offset (above), then `TEMBuild`. |
| A hole inside the tissue; bars just left of the prune line | Tiles of real tissue scored below the cutoff. | Lower the cutoff for that section: [Change the contrast or prune cutoff](change-contrast-or-prune-cutoff.md). |
| Blank resin or a fold inside the mosaic; bars far right of the line that are not tissue | Tiles without texture scored above the cutoff. | Raise the cutoff for that section (same page). |
| The section is much darker, brighter or flatter than its neighbours | Its display range. | Change its contrast (same page). |
| Blur in part of the section; spikes in the defocus surface | Autofocus missed on those tiles. | Nornir cannot sharpen it. Note it for annotators, or recapture. |
| Smearing; a high `Max` drift | Tiles taken while the stage moved. | As for blur. |
| A torn, folded or mostly missing section | Damage in the section itself. | [Handle damaged and missing sections](handle-damaged-and-missing-sections.md). |
| In `VolumeReport.html`, a registered section shifted or rotated against its neighbours | A wrong section pair. | [Correct a registration in Pyre](correct-a-registration-in-pyre.md). |

After a fix, `TEMBuild "$VOL"` rebuilds only the sections that changed and writes the report again. On an annotated
volume, read [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md)
first: a rebuilt mosaic moves the tissue under its annotations. For many sections at once,
[back up the volume's metadata](back-up-and-roll-back-a-volume.md) first.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| The report's cells are black and the text cannot be read | Nornir before 1.7.34 writes `bgcolor="None"` on the table cells, which browsers draw nearly black. | Select the text, or use the browser's reader view. From Nornir 1.7.34 the next `TEMBuild` writes the report without it. |
| No thumbnails; the log says `Missing image file: <path>` | An assembled image is missing. | Run `TEMBuild "$VOL"` again. |
| No defocus or drift plots for a section | The section has no `.idoc` or SerialEM log in the volume. | Expected for sections imported without them. |
| A crushed section shows no contrast histogram | Crushed sections have a code histogram instead, which the report does not draw. | See it in Viking's contrast window. |
