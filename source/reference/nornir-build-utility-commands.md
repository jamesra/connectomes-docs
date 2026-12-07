---
page-kind: reference
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/build.py (RecoverNotes, call_recover_import_meta_data, help command)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/shared.py (TryAddNotes, RecoverNotesFromImportDir, _NOTES_SKIP_FILENAMES)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (CleanupStos, RepairStosAngles, SyncValidationTimes, ListStosGroups, ListGroupSectionMappings, ListFilterContrast, ListMissingTilesets, ExportMetadata, StosReport, CalculateStosGroupWarpMetrics, ReportVolumeBounds, GenerateMosaicLayoutSVG)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/migration.py (ReverseRigidTransformAngles, reverse_angle_for_rigid_transforms: cutoff 2023-11-28 by file time; SyncValidationTimes)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (ValidateSectionMappingPipeline, CalculateStosGroupWarpMeasurementImages)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosgroup.py (ListStosGroups, ListGroupSectionMappings)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/diagnostics.py (PrintContrastValues, PrintIfMissingTileset, PlotMosaicOverlaps returns when headless)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/general.py (SaveVolumeDataToSingleFile)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py (Notes copied into the VikingXML)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.34 (sha256:49d1418d27a5), run on copies of the Nornir tutorial volume"
  - "nornir:nornir-buildmanager (release 1.7.35 fixes: c9b15c3 warp metrics keep .stos, eb38c23 -MaxAngle help, c42a916 RemoveTransform -IgnoreLock, d53bcc0 RemoveStosGroup, 09918d9 CopyStosGroup and ListGroupSectionMappings, e00fe34 AddToStosMap, c68dca0 SetFilterMaskName, 7f22013 ReportVolumeBounds, 07a4e90 RepairStosAngles, 00c0e40 RecoverNotes dry run, 57af6ea console encoding, fbab37b and 6b85388 layout SVG headless)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/views/transformwarp.py (degrees, section orientation; 71c4e50)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), run on copies of the Nornir tutorial volume, 2026-12-06"
  - "nornir:nornir-buildmanager (release 1.7.36: 1632307 per-pipeline help, 94ac10d and 5bc7625 warp histogram in degrees); nornir-imageregistration 6845c87 (120 bins over 0..pi/12)"
---

# nornir-build utility commands

The small `nornir-build` commands that list, report on or repair a volume's metadata, what each one changes, and
a tested example of each.

They are not part of `TEMBuild` or `TEMAlign`. None of them changes a tile, a mosaic or an assembled image. Run them
in the build appliance with the volume folder in `VOL`, as in [Build a volume](../how-to/build-a-volume.md), and
with no other pipeline running on the volume. `nornir-build help <Command>` prints a command's options; from Nornir
1.7.36 it also prints what the command does for commands such as `LinearizeVolume` and `ScoreStosGroupQuality`, whose
help was blank before.

## Which command

| Command | Changes | Use it to |
|---|---|---|
| [`ListStosGroups`](#liststosgroups) | Nothing | See the {term}`StosGroups <StosGroup>` in the block. |
| `ListBlockStosMaps`, `ListStosMap` | Nothing | See the {term}`StosMaps <StosMap>`: [Edit a StosMap](../how-to/edit-a-stosmap.md). |
| `ListDamagedSections` | Nothing | See damaged sections: [Handle damaged and missing sections](../how-to/handle-damaged-and-missing-sections.md). |
| [`ListFilterContrast`](#listfiltercontrast) | Nothing | See every filter's contrast cutoffs at once. |
| `PrintContrast` | Nothing | One filter's contrast: [Change the contrast or prune cutoff](../how-to/change-contrast-or-prune-cutoff.md). |
| [`ListMissingTilesets`](#listmissingtilesets) | Nothing | Find filters Viking cannot show (no {term}`tileset`). |
| [`ExportMetadata`](#exportmetadata) | Writes one file | Snapshot all the metadata in one file. |
| [`StosReport`](#stosreport) | Writes a web page | Page through a StosGroup's pairs in a browser. |
| [`CalculateStosGroupWarpMetrics`](#calculatestosgroupwarpmetrics) | Writes images; adds them to the group. Before 1.7.35 a re-run without `-no-delete` deletes the group's `.stos` files. | See where each pair changes the section's shape. |
| [`RecoverNotes`](#recovernotes) | Notes files and their entries | Bring changed capture notes into the volume. |
| [`CleanupStos`](#cleanupstos) | Entries in `StosBrute64` | Drop brute-force pair entries whose files are gone. |
| [`RepairStosAngles`](#repairstosangles) | From 1.7.35 nothing (it lists the files and refuses); before, `.stos` files made before 28 November 2023 | Find old rigid pairs whose rotation sign may be wrong. |
| `SyncValidationTimes` | `ValidationTime` entries | After a copy: [Copy or move a volume](../how-to/copy-or-move-a-volume.md). |
| `RepairXML`, `RecoverLinks`, `Cleanup`, `RenameFilter`, `SetFilterMaskName` | Metadata | [Repair a volume's VolumeData.xml](../how-to/repair-a-volumes-volumedata-xml.md). |
| `ForceUpdateInputTransform` | One checksum | [Remove or re-run one transform or StosGroup](../how-to/remove-or-re-run-a-transform-or-stosgroup.md). |
| `CreateStosGroup`, `AddStos`, `CopyStosGroup`, `RemoveStosGroup` | StosGroups | [Try registration settings side by side](../how-to/try-registration-settings-side-by-side.md). |
| [`ListGroupSectionMappings`](#listgroupsectionmappings) | Nothing | List the pairs in one StosGroup. |
| [`ReportVolumeBounds`](#reportvolumebounds) | Nothing | Print the area the sections' mosaics cover together. |

[Not working in 1.7.36](#not-working) lists the commands that still fail or do nothing, and
[Fixed in 1.7.35](#fixed-in-1735) the ones that did in 1.7.34.

## ListStosGroups

```bash
nornir-build ListStosGroups "$VOL"
```

Prints each StosGroup and its {term}`downsample`. On the tutorial volume:

```text
Grid16                16
Grid32                32
SliceToVolume1         1
SliceToVolume16       16
SliceToVolumeLinear1   1
StosBrute64           64
```

The name in the first column is the folder under `$VOL/TEM`. Pipelines that take `-StosGroup` with `-Downsample`
want the name without the number (`-StosGroup Grid -Downsample 32`); `StosReport` and `RepairStosAngles` want the
full name (`Grid32`).

## ListGroupSectionMappings

```bash
nornir-build ListGroupSectionMappings "$VOL" -StosGroup Grid -Downsample 32
```

From Nornir 1.7.35 (in 1.7.34 it stops with `AttributeError: SourceSectionNumber`). Prints one line per pair in the
group: the mapped section, channel and filter, then the control section, channel and filter, and the transform type.
From 1.7.36 a row whose `.stos` file is gone ends in `MISSING FILE <path>`. On the tutorial volume:

```text
696       TEM       Leveled   695       TEM       Leveled   Grid
```

## ListFilterContrast

```bash
nornir-build ListFilterContrast "$VOL" -Filters Leveled
```

Prints each filter's folder, then its minimum and maximum cutoff and gamma (`None` where the filter has none).
Without `-Filters` it lists every filter except masks; `-Sections` and `-Channels` narrow it. On the tutorial
volume (copied to `/tmp/v`):

```text
/tmp/v/TEM/0695/Registered_TEM/Leveled   12      33       1
/tmp/v/TEM/0695/TEM/Leveled        12      33       1
/tmp/v/TEM/0696/Registered_TEM/Leveled   15      35       1
/tmp/v/TEM/0696/TEM/Leveled        15      35       1
```

The cutoffs are the grey levels mapped to black and white in that filter's images. A section whose numbers are far
from its neighbours' will look darker or lighter than them in Viking. The output is mixed with `Meta:` progress
lines; add `| grep -v Meta:`.

## ListMissingTilesets

```bash
nornir-build ListMissingTilesets "$VOL" -Sections 695
```

Prints section, channel and filter for each filter that has no {term}`tileset`, the tiles Viking draws. On the
tutorial volume only `TEM/Quantized` has one, so every other filter is listed:

```text
0695	Registered_TEM	Leveled
0695	Registered_TEM	Mask
0695	Registered_TEM	Quantized
0695	TEM	Blob
0695	TEM	Leveled
0695	TEM	Mask
```

A filter you expect Viking to show (normally `Quantized`) must not be in the list. If it is, run `TEMBuild` again.

## ExportMetadata

```bash
nornir-build ExportMetadata "$VOL" -Output /storage4/_nornir_backups/MyVolume-meta.xml
```

Writes the volume's whole metadata tree, every `VolumeData.xml` merged, into one XML file (40 kB for the tutorial
volume). Without `-Output` it writes `VolumeData.SingleFileBackup.xml` in the volume folder. Nothing reads the file
back: it is for comparing or searching, not for restoring
([Back up and roll back a whole volume](../how-to/back-up-and-roll-back-a-volume.md)).

## ReportVolumeBounds

```bash
nornir-build ReportVolumeBounds "$VOL" -Channels TEM -Transforms Grid -StosMap FinalStosMap
```

From Nornir 1.7.35. Prints the bounding box that the mosaics of the StosMap's sections cover together, in
full-resolution pixels of each section's own {term}`mosaic space`; the slice-to-volume transforms are not applied. `-Channels` and `-Transforms` are
regular expressions; all three options are required. On the tutorial volume:

```text
FinalStosMap (2 sections) volume bounds: MinX: 0 MinY: 0 MaxX: 7766.53 MaxY: 7798.61
```

## StosReport

```bash
nornir-build StosReport "$VOL" -StosGroup Grid32
```

Writes `$VOL/StosReport.html` (and a `StosReport` folder), a table with one row per pair of the group: its overlay
and difference images and its transform. `-Output Grid32Report.html` picks another name. Open it in a browser from
the volume folder. [Find bad section pairs](../how-to/find-bad-section-pairs.md) says what to look for.

## CalculateStosGroupWarpMetrics

```bash
nornir-build CalculateStosGroupWarpMetrics "$VOL" -StosGroup Grid -Downsample 32 -StosMap FinalStosMap
```

```{warning}
Before Nornir 1.7.35, running it again on a group without `-no-delete` deletes that group's `.stos` pair files: put
`-no-delete` before the command name. If pairs were lost, run `TEMAlign` again to refine them. From 1.7.35 a re-run
keeps them.
```

For each pair in the map, writes two images into the group folder: `warp_<pair>.png`, a heat map of how much the
{term}`slice-to-slice transform` changes the shape of each part of the section (moving or turning scores zero), and `warpHistogram_<pair>.png`. A part turned much
more than the rest shows up as a hot spot: look there for a fold or a bad pair. `-MaxAngle 20` (degrees) uses the
same colour scale for every pair, so pairs can be compared. Images are drawn only when missing: delete the group's
`warp_*` files before a run with a new `-MaxAngle`. From 1.7.35 the colour bar is in degrees and the map is the same
way up as the section; older images are in radians and upside down. From 1.7.36 the histogram is in degrees too, in
bins of 1/8 degree from 0 to 15 degrees; the next run redraws histograms an older image wrote. How to read the maps:
[Read the stos warp-metric heat maps](../how-to/read-the-stos-warp-metric-heat-maps.md).

## RecoverNotes

The `*_Notes.txt` file SerialEM's operator writes next to each capture (knife marks, drift, beam settings) is
copied into the section at import. It goes into the {term}`VikingXML` and the mosaic report. `RecoverNotes` copies a
note that changed after import:

```bash
nornir-build RecoverNotes "$VOL" /storage4/capture/MyVolume -save
```

- The second argument is the capture folder, laid out as `ImportIDoc` reads it (one folder per section). For each
  section it replaces the volume's copy of a notes file that is older than, or differs from, the capture's, and
  updates the note in every channel of that section. A section that is not in the volume is created.
- **Without `-save` it is a dry run** (from Nornir 1.7.35): nothing is written, and it lists what `-save` would do
  (`Would copy <file> to <volume copy>`, `Would add <Notes> from <file> to <path>`, `Would update <Notes> ...`), then
  `Dry run, nothing was written: run again with -save to copy the notes and save the metadata.` In 1.7.34 and
  earlier, a run without `-save` still copies the notes files but not the metadata, which leaves the two out of step;
  there, always give `-save`.
- Without a capture folder it reads `*.txt` in the volume folder itself (except `Timing.txt` and
  `ContrastOverrides.txt`) into a volume-level note, and prints `No notes recovered from <volume>.` when there are
  none.

On the tutorial volume, a line added to section 695's notes in a copy of the capture folder reached the section's
two channels, and the next `CreateVikingXML` wrote it into the VikingXML. Run `TEMAlign "$VOL" -start-at
SliceToVolume` to write the note into the published VikingXML.

## CleanupStos

```bash
nornir-build CleanupStos "$VOL"
```

Checks every brute-force pair in `StosBrute64` and removes the entries whose files are missing or invalid: the
`.stos` (`Cleaning invalid transform <pair>.stos. IsValid returned false`) and its overlay, difference and warped
images (`--- File not found <image>`). Files are not touched. It works on `StosBrute64` only and takes no options.

On a clean volume it changes nothing. After deleting the brute-force pair's `.stos` from a copy of the tutorial
volume, it removed the entry, and the next `TEMAlign` registered the pair again. A normal `TEMAlign` run makes the
same checks, so you need `CleanupStos` only to see what is stale before a run.

## RepairStosAngles

Rigid (brute-force) `.stos` files written before 28 November 2023 store the rotation with the opposite sign to the
one Nornir reads now, so the mapped section starts turned the wrong way round its centre. `RepairStosAngles` was
made to negate the angle in those files:

```bash
nornir-build RepairStosAngles "$VOL" -StosGroup StosBrute64
```

**From Nornir 1.7.35 it changes no file; it finds them.** Nothing in a `.stos` file or its metadata records whether
its angle was already negated, so a repaired file restored from a backup with its old time would be turned back.
1.7.35 therefore refuses whenever it would rewrite a file:

- A pair whose metadata entry was created on or after 28 November 2023 is skipped, whatever its file's time: it was
  written the current way. On the tutorial volume (built in 2026) it changed nothing, even with the file's time set
  to June 2023.
- If a group holds a rigid `.stos` created before that date and last changed before it, it stops with
  `RepairStosAngles refused, nothing was changed: <n> rigid .stos file(s) in stos group <group> were last modified
  before 2023-11-28, but nothing records whether their angle was already negated ...` and lists the files. Open each
  listed pair's overlay ([StosReport](#stosreport)); a section turned the wrong way needs its pair registered again.
- `-StosGroup` is a regular expression; the default `*` means every group. A pattern that matches no group stops
  with `No stos group in block TEM matches '<pattern>'. Existing groups: ...`.
- `-Type` (default `Brute`) picks the transform type; only rigid transforms are considered.

In 1.7.34 and earlier it does rewrite such files, picked by **modification time** alone, and points the refined pairs
built from them at the new file, so the next `TEMAlign` refines `Grid32` and `Grid16` again. There the default
`-StosGroup *` matches no group and changes nothing, so name the group; and never run it on files restored with
old times after they were repaired: on a copy of the tutorial volume with the file's time set to June 2023, the
angle went from `1.6689...` to `-1.6689...`, and setting the old time again and re-running turned it back.

(not-working)=

## Not working in 1.7.36

| Command | What happens | Instead |
|---|---|---|
| `RepairStosAngles` | Changes no file: when a group holds a rigid `.stos` it would rewrite, it lists the files and refuses, because nothing records whether a file was already repaired ([RepairStosAngles](#repairstosangles)). | Check each listed pair's overlay; register a wrongly turned pair again. |

(fixed-in-1735)=

## Fixed in 1.7.35

These did not work in Nornir 1.7.34 and earlier. Each was run on a copy of the tutorial volume with `prod-1.7.35`,
except `RecoverNotes` with a capture folder and the Windows console, which are taken from the code.

| Command | In 1.7.34 and earlier | From 1.7.35 |
|---|---|---|
| `ListGroupSectionMappings`, `CopyStosGroup` | `AttributeError: SourceSectionNumber. Did you mean: 'MappedSectionNumber'?`, exit 1, on any group with pairs; there, use `ls "$VOL/TEM/Grid32"` and copy the folder outside the volume. | Work ([ListGroupSectionMappings](#listgroupsectionmappings), [Try registration settings side by side](../how-to/try-registration-settings-side-by-side.md)). A missing source group fails and lists the groups. |
| `ReportVolumeBounds` | `XPath variable not defined. XPath: StosBrute#StosBruteDownsample`, exit 2. | Works; `-StosMap` is required ([ReportVolumeBounds](#reportvolumebounds)). |
| `GenerateMosaicLayoutSVG` | Exits 0 and writes nothing in the build appliance: it draws only with a display. | Writes `Layout_<transform>.svg` in each section's channel folder, also without a display. |
| `RepairStosAngles` | The default `-StosGroup *` matches no group and changes nothing; with a group named, it picks files by modification time, so restored files can be flipped back. | `*` is every group and a pattern must match; it refuses instead of flipping (above). |
| `RemoveStosGroup` | A missing group (often `-Downsample` left out) prints `Stos group Grid1 did not exist` and exits 0. | Fails and lists the groups ([Remove or re-run one transform or StosGroup](../how-to/remove-or-re-run-a-transform-or-stosgroup.md)). |
| `RemoveTransform -IgnoreLock` | Logs `Removing <path>` but the locked transform stays. | Removes it ([Lock and no-delete pipelines](nornir-locks-and-no-delete.md)). |
| `AddToStosMap` | Accepts sections the block does not have, and loops. | Refuses both ([Edit a StosMap](../how-to/edit-a-stosmap.md)). |
| `SetFilterMaskName` | Accepts a mask filter that does not exist; later refines use a full-frame mask. | Refuses it ([Repair a volume's VolumeData.xml](../how-to/repair-a-volumes-volumedata-xml.md)). |
| `RecoverNotes` without `-save` | Copies the notes files but not the metadata. | A dry run ([RecoverNotes](#recovernotes)). |
| `CalculateStosGroupWarpMetrics` | A re-run without `-no-delete` deletes the group's `.stos` files; colour bar in radians; map upside down. | Keeps them; degrees; the section's orientation ([CalculateStosGroupWarpMetrics](#calculatestosgroupwarpmetrics)). |
| Any command, output redirected on Windows | `UnicodeEncodeError` on the `→` in stage labels unless `PYTHONIOENCODING=utf-8` is set. | Characters the console cannot show are escaped. |
