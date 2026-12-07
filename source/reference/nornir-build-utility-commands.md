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
---

# nornir-build utility commands

The small `nornir-build` commands that list, report on or repair a volume's metadata, what each one changes, and
a tested example of each.

They are not part of `TEMBuild` or `TEMAlign`. None of them changes a tile, a mosaic or an assembled image. Run them
in the build appliance with the volume folder in `VOL`, as in [Build a volume](../how-to/build-a-volume.md), and
with no other pipeline running on the volume. `nornir-build help <Command>` prints a command's options.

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
| [`CalculateStosGroupWarpMetrics`](#calculatestosgroupwarpmetrics) | Writes images; adds them to the group. In 1.7.34 a re-run without `-no-delete` deletes the group's `.stos` files. | See where each pair changes the section's shape. |
| [`RecoverNotes`](#recovernotes) | Notes files and their entries | Bring changed capture notes into the volume. |
| [`CleanupStos`](#cleanupstos) | Entries in `StosBrute64` | Drop brute-force pair entries whose files are gone. |
| [`RepairStosAngles`](#repairstosangles) | `.stos` files made before 28 November 2023 | Fix the rotation sign in old rigid pairs, once. |
| `SyncValidationTimes` | `ValidationTime` entries | After a copy: [Copy or move a volume](../how-to/copy-or-move-a-volume.md). |
| `RepairXML`, `RecoverLinks`, `Cleanup`, `RenameFilter`, `SetFilterMaskName` | Metadata | [Repair a volume's VolumeData.xml](../how-to/repair-a-volumes-volumedata-xml.md). |
| `ForceUpdateInputTransform` | One checksum | [Remove or re-run one transform or StosGroup](../how-to/remove-or-re-run-a-transform-or-stosgroup.md). |
| `CreateStosGroup`, `AddStos`, `RemoveStosGroup` | StosGroups | [Try registration settings side by side](../how-to/try-registration-settings-side-by-side.md). |

[Not working in 1.7.34](#not-working-in-1734) lists the commands that fail or do nothing.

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

## StosReport

```bash
nornir-build StosReport "$VOL" -StosGroup Grid32
```

Writes `$VOL/StosReport.html` (and a `StosReport` folder), a table with one row per pair of the group: its overlay
and difference images and its transform. `-Output Grid32Report.html` picks another name. Open it in a browser from
the volume folder. [Find bad section pairs](../how-to/find-bad-section-pairs.md) says what to look for.

## CalculateStosGroupWarpMetrics

```bash
nornir-build -no-delete CalculateStosGroupWarpMetrics "$VOL" -StosGroup Grid -Downsample 32 -StosMap FinalStosMap
```

```{warning}
In 1.7.34, running it again on a group without `-no-delete` deletes that group's `.stos` pair files. Always pass
`-no-delete`. If pairs were lost, run `TEMAlign` again to refine them.
```

For each pair in the map, writes two images into the group folder: `warp_<pair>.png`, a heat map of how much the
{term}`slice-to-slice transform` changes the shape of each part of the section (moving or turning scores zero), and `warpHistogram_<pair>.png`. A part turned much
more than the rest shows up as a hot spot: look there for a fold or a bad pair. `-MaxAngle 20` (degrees) uses the
same colour scale for every pair, so pairs can be compared. How to read the maps: [Read the stos warp-metric heat maps](../how-to/read-the-stos-warp-metric-heat-maps.md).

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
- **Without `-save` the notes files are still copied** (`Removing outdated file: <volume copy>, outdated compared to
  <capture copy>`), but the metadata is not: it prints `Save flag not set, recovered notes, but not saved.` Run it
  with `-save`.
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
one Nornir reads now, so the mapped section starts turned the wrong way round its centre. `RepairStosAngles` negates the angle in those files:

```bash
nornir-build RepairStosAngles "$VOL" -StosGroup StosBrute64
```

- It picks files by their **modification time**: only `.stos` files last changed before 28 November 2023 are
  rewritten. Each one rewritten gets a new time, so a second run leaves it alone.
- **Give `-StosGroup` with the full name.** Without it (default `*`) it matched no group on the tutorial volume and
  exited 0 having changed nothing.
- `-Type` (default `Brute`) picks the transform type; only rigid transforms are changed.
- It points the refined pairs that were built from a changed file at the new file. The next `TEMAlign` then sees
  them as stale (`stale (input transform file is newer than refine output)`) and refines `Grid32` and `Grid16`
  again from the corrected start.

Run it once, on volumes registered before December 2023, and never on a volume whose files were restored with old
times from a backup after they were already repaired: it would turn them back. On a copy of the tutorial volume
with the file's time set to June 2023, the angle went from `1.6689...` to `-1.6689...`; setting the old time again
and re-running turned it back.

(not-working-in-1734)=

## Not working in 1.7.34

| Command | What happens | Instead |
|---|---|---|
| `ListGroupSectionMappings` | `AttributeError: SourceSectionNumber. Did you mean: 'MappedSectionNumber'?`, exit 1. | `ls "$VOL/TEM/Grid32"`, or `ListStosMap`. |
| `CopyStosGroup` | Same error on any group with pairs. | Copy the folder outside the volume ([Try registration settings side by side](../how-to/try-registration-settings-side-by-side.md)). |
| `ReportVolumeBounds` | `XPath variable not defined. XPath: StosBrute#StosBruteDownsample`, exit 2. | Nothing yet. |
| `GenerateMosaicLayoutSVG` | Exits 0 and writes nothing in the build appliance: it draws only with a display. | Read the mosaic report ([Read the mosaic report](../how-to/read-the-mosaic-report.md)). |
| `RepairStosAngles` with the default `-StosGroup *` | Matches no group and exits 0, changing nothing. It also picks files by modification time, so `.stos` files restored with old times would be flipped back. | Name the group (`-StosGroup StosBrute64`); don't run it on restored files. Being fixed by the Nornir owner. |
