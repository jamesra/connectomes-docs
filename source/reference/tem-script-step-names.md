---
page-kind: reference
sources:
  - "nornir:nornir-buildmanager/scripts/TEMImport.sh"
  - "nornir:nornir-buildmanager/scripts/TEMBuild.sh"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh (dev: AssembleTiles before MosaicReport, commit e385a29)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildLegacy.sh"
  - "nornir:nornir-buildmanager/scripts/TEMBuild-import.sh"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh"
  - "nornir:nornir-buildmanager/nornir_buildmanager/build.py (_resolve_chain_step, _resolve_chain_range, _skip_chain_segments, ExecuteChain)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (Help and defaults of each pipeline named here)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py (_stos_group_zip_relpath)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.34 (sha256:49d1418d27a5): step lists printed by each script, run on copies of the Nornir tutorial volume"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358): TEMBuild step list (5=AssembleTiles, 6=MosaicReport), 2026-12-06"
  - "nornir:nornir-buildmanager 54349fd, release 1.7.38 (TEMAlign.sh: both CreateVikingXML steps after AdjustAssembledContrast); image:ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), TEMAlign -start-at list, 2026-12-07"
---

# TEMImport, TEMBuild and TEMAlign step names

Every step name that `-start-at` and `-stop-after` accept in the TEM scripts, in order, with what each step reads and
what it writes.

How to run part of a script, and the error messages, are in [Run the TEM scripts](../how-to/run-the-tem-scripts.md).
What each step does to the tissue images is in
[What the Nornir TEM pipeline does to the images](../explanation/nornir-tem-pipeline.md), and where the folders are
in [How a Nornir volume folder is organised](../explanation/nornir-volume-structure.md).

## How a step is named

- **Its name**, when it occurs once in the script. Names ignore case (`slicetovolume` works).
- **`Name#k`**, the k-th time a name occurs. In `TEMAlign` that is `AssembleStosOverlays#1` and `#2`,
  `RefineSectionAlignment#1` and `#2`, and `CreateVikingXML#1` and `#2`. A bare name that occurs twice is refused.
- **Its number**, the step column below.

Prefer names: numbers move when a script changes. The `TEMBuild` numbers below are from Nornir 1.7.35; in the
`prod-1.7.34` image and earlier, `MosaicReport` is step 5 and `AssembleTiles` step 6.

To print the list a script actually runs, give it a name that does not exist. Nothing runs; the error lists every
step:

% check: skip the unknown step name is the point: it makes the script print its step list
```bash
TEMAlign "$VOL" -start-at list
```

```text
Buildscript: error: -start-at list: no pipeline named "list" in the chain (1=CreateBlobFilter, 2=AlignSections, ...)
```

A step that has nothing to do (its outputs are newer than its inputs) finishes quickly, so `-start-at` saves time
mainly on the steps before it. Skipped steps are logged as `Skipping 1/17 CreateBlobFilter (start-at 8)` (`-start-at SliceToVolume` from Nornir 1.7.38).

In the tables, `<sec>` is a section folder such as `TEM/0695`, and image levels are {term}`downsample` levels.

## TEMImport

| Step | Name | Reads | Writes |
|---|---|---|---|
| 1 | `ImportIDoc` | SerialEM `.idoc` files, tiles and `*_Notes.txt` in the capture folder | `<sec>/TEM/Quantized` tiles (`Raw8` with `-NoCrush`), the `Stage` {term}`transform` (`Stage.mosaic`), the notes, `VolumeData.xml` |

`TEMImport` has one step, so `-start-at` and `-stop-after` change nothing.

## TEMBuild (crushed sections)

`TEMBuild` runs `TEMBuildQuantized`. It skips sections that have no `Quantized` filter.

| Step | Name | Reads | Writes |
|---|---|---|---|
| 1 | `Prune` | `Quantized` tiles at level 4, `Stage` | `Prune_Thr400.0.mosaic` (the `Prune` transform), `PruneScores_*` in `Quantized` |
| 2 | `Mosaic` | `Quantized` tiles at level 4, `Prune` | `Translated_Prune_*.mosaic`, then the `Grid` transform (`Grid_*.mosaic`), the Translate report |
| 3 | `Assemble` | `Quantized` tiles, `Grid` | `Quantized` and `Mask` assembled images at levels 16 and 32 |
| 4 | `AdjustAssembledContrast` | `Quantized` assembled images | `Leveled` assembled images at levels 16 and 32 (no tiles) |
| 5 | `AssembleTiles` | `Quantized` tiles, `Grid` | `Quantized/Tileset`, the {term}`tileset` Viking draws |
| 6 | `MosaicReport` | Prune scores, contrast, `Leveled` at level 16 | `MosaicReport.html` and `MosaicReport/` in the volume folder |
| 7 | `CreateVikingXML` | the volume's metadata | `Mosaic.VikingXML` |

## TEMBuildLegacy (Raw8 sections)

It skips sections that have no `Raw8` filter ([Legacy sections](../how-to/run-the-tem-scripts.md#tem-legacy-sections)).

| Step | Name | Reads | Writes |
|---|---|---|---|
| 1 | `Prune` | `Raw8` tiles at level 4, `Stage` | the `Prune` transform, prune scores |
| 2 | `Histogram` | `Raw8` tiles at level 4, `Prune` | the section's intensity histogram |
| 3 | `AdjustContrast` | `Raw8` tiles, the histogram | `Leveled` tiles, contrast-stretched |
| 4 | `Mosaic` | `Leveled` tiles at level 4, `Prune` | Translate, then the `Grid` transform |
| 5 | `Assemble` | `Leveled` tiles, `Grid` | `Leveled` and `Mask` assembled images at levels 8, 16 and 32 |
| 6 | `MosaicReport` | as above, from `Raw8` | `MosaicReport.html` |
| 7 | `CreateVikingXML` | the volume's metadata | `Mosaic.VikingXML` |

## TEMBuild-import

`TEMBuild-import` runs `TEMImport` in full, then `TEMBuild`. Its `-start-at` and `-stop-after` go to `TEMBuild` only,
so they take the `TEMBuild` names above.

## TEMAlign

Folders without `<sec>` are under `TEM/`, the {term}`block`. A {term}`StosGroup` folder is the group name plus its
downsample (`Grid32`).

| Step | Name | Reads | Writes |
|---|---|---|---|
| 1 | `CreateBlobFilter` | `Leveled` assembled images | `Blob` images at levels 16, 32 and 64 ({term}`blob filter`) |
| 2 | `AlignSections` | `Blob` at level 64, the {term}`damaged sections <damaged section>` | `StosBrute64` rigid pairs, the {term}`StosMap` `PotentialRegistrationChain` |
| 3 | `AssembleStosOverlays#1` | `StosBrute64` pairs | `overlay_`, `diff_` and `warped_` images in `StosBrute64` |
| 4 | `SelectBestRegistrationChain` | the `StosBrute64` overlays | the StosMap `FinalStosMap`: one neighbour per section |
| 5 | `RefineSectionAlignment#1` | `StosBrute64` pairs, `Leveled` at level 32 | `Grid32` pairs |
| 6 | `AssembleStosOverlays#2` | `Grid32` pairs | overlay images in `Grid32` |
| 7 | `RefineSectionAlignment#2` | `Grid32` pairs, `Leveled` at level 16 | `Grid16` pairs |
| 8 | `SliceToVolume` | `Grid16`, `FinalStosMap` | `SliceToVolume16`, the StosMap `SliceToVolume` ({term}`slice-to-volume transform`) |
| 9 | `ScaleVolumeTransforms` | `SliceToVolume16` | `SliceToVolume1`, the same transforms at full resolution |
| 10 | `LinearizeVolume` | `SliceToVolume1` | `SliceToVolumeLinear1` |
| 11 | `MosaicToVolume` | each section's `Grid` mosaic, `SliceToVolume1` | `<sec>/TEM/ChannelToVolume.mosaic` |
| 12 | `Assemble` | `Leveled` or `Quantized` tiles, `ChannelToVolume` | `<sec>/Registered_TEM` assembled images at level 32 |
| 13 | `AdjustAssembledContrast` | `Registered_TEM` `Quantized` images | `Registered_TEM` `Leveled` images at level 32 |
| 14 | `CreateVikingXML#1` | `Grid32`, `FinalStosMap` | `Grid32.VikingXML`, `TEM/Grid32.zip` |
| 15 | `CreateVikingXML#2` | `SliceToVolume1`, `SliceToVolumeLinear1` | `SliceToVolume.VikingXML` and a `.zip` per group |
| 16 | `MosaicReport` | the section and registered images | `VolumeReport.html` and `VolumeReport/` |
| 17 | `ExportImages` | `Registered_TEM` `Leveled` at level 32 | `Registered/<sec>_Registered_TEM_Leveled.png` in the volume folder |

From Nornir 1.7.38 both `CreateVikingXML` steps run after `Assemble`, because each VikingXML lists every section's
`ChannelToVolume` transforms and tile pyramid levels, which `MosaicToVolume` and `Assemble` write. In 1.7.37 and
earlier, `CreateVikingXML#1` was step 7 (after `AssembleStosOverlays#2`) and `CreateVikingXML#2` step 12 (after
`LinearizeVolume`), so `-stop-after CreateVikingXML#1` stopped before the volume steps; on 1.7.38 it runs them all.

Common ranges:

| To | Run |
|---|---|
| Register pairs only, stop before the volume | `TEMAlign "$VOL" -stop-after RefineSectionAlignment#2` (writes no `Grid32.VikingXML`) |
| Rebuild the volume after a pair changed in `Grid16` | `TEMAlign "$VOL" -start-at SliceToVolume` |
| Redo only the registered images and report | `TEMAlign "$VOL" -start-at MosaicToVolume` |

Which step reads a hand-fixed pair is in [Correct a registration in Pyre](../how-to/correct-a-registration-in-pyre.md).
