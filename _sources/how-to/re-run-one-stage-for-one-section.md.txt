---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh, TEMBuild.sh, TEMBuildQuantized.cmd, _nornir_tem_common.sh split_sections_args (-Sections passed to every step; CreateVikingXML and MosaicReport accept it and cover the whole volume; buildmanager 091a5f2, first released in nornir 1.7.50)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh"
  - "nornir:nornir-buildmanager/nornir_buildmanager/build.py (ExecuteChain: each --then segment is parsed with its own pipeline's options; 'unknown pipeline in chain segment')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (-Sections on Prune, Mosaic, Assemble, AdjustAssembledContrast, AssembleTiles, CreateBlobFilter; none on CreateVikingXML, MosaicReport, AlignSections, RefineSectionAlignment, SliceToVolume, MosaicToVolume)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py (_WriteStageTimings)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py (AssembleTiles: 'Input Transform was created after the existing optimized tileset')"
  - "Rehearsal 2026-12-07, image nornir:prod-1.7.38, CPU, a copy of the two-section Nornir tutorial volume (RC2 sections 695 and 696): TEMBuild; RemoveTransform -Sections 696 -Transform Grid, then the Mosaic-to-CreateVikingXML chain with -Sections 696 on each step (StageTimings.json and file times: nothing of section 695 rewritten except its VolumeData.xml); a nonexistent -Sections 9999 (exit 0, no stage); ComputeCodeHistograms -Sections 696 -Force, AdjustAssembledContrast -Sections 696, then TEMAlign (695's Blob reused, the 696-695 pair recomputed, every section's volume images rebuilt)"
---

# Re-run one stage for one section

Rebuild one {term}`section` through the {term}`stage`s you choose, without the script visiting every other section
of the {term}`volume`.

The safe default is to re-run the whole script ([Re-run a build after a change](re-run-a-build-after-a-change.md)):
it reuses every result whose inputs did not change. But it still opens and checks every section, which takes a
while on a volume of many hundred sections. When you changed one section and want its new images in Viking quickly,
run the same {term}`pipeline`s yourself with `-Sections`.

## Before you start

- A shell in the build appliance with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md):

  ```bash
  VOL=/storage4/Volumes/MyVolume
  ```

- No other pipeline running on the volume: two pipelines writing one volume collide.
- The change already made, as in [Re-run a build after a change](re-run-a-build-after-a-change.md), step 1 (a prune
  cutoff, a manual offset, a removed transform, new contrast).
- If the section has annotations and the change touches its mosaic, read
  [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md) first:
  a new mosaic moves the tissue under them.

## 1. Find the steps your change affects

List the steps of the script that builds the section, with their options:

```bash
grep -n -- '--then' "$(command -v TEMBuildQuantized)"
```

(Legacy `Raw8` sections: `TEMBuildLegacy`.) The first step, `Prune`, is on the line before the first `--then`.
Pick the first step your change affects; you run it and every step after it.

| You changed | Start at |
|---|---|
| The prune cutoff | `Prune` |
| A manual offset, or removed the `Grid` or `Translated_Prune` mosaic | `Mosaic` |
| The display range of a quantized section (`ComputeCodeHistograms ... -Force`) | `AdjustAssembledContrast` |

## 2. Run those steps for the section

Run the build script with `-Sections` and `-start-at`. For section 696, starting at `Mosaic`:

```bash
START=$(date -u '+%F %T')
TEMBuild "$VOL" -Sections 696 -start-at Mosaic
```

- The script passes `-Sections` to every step it runs, with the script's own options, so the result is the one the
  full script would make and its next run reuses it.
- `CreateVikingXML` and `MosaicReport` accept `-Sections` and still cover the whole volume: `CreateVikingXML`
  rewrites `Mosaic.VikingXML` so Viking lists the section's new mosaic, and `MosaicReport` refreshes the
  [mosaic report](read-the-mosaic-report.md).
- `TEMBuild.cmd` on Windows takes `-Sections` the same way; quote a list with commas there: `-Sections "690-697,701"`.
- One step alone: copy it from the script with its options and add `-Sections`, e.g.
  `nornir-build Assemble "$VOL" -Channels TEM -Filters Quantized -Downsample 16,32 -NoInterlace -Transform Grid -Sections 696`.

## 3. Check that only the section changed

List the build files written since `START`, per section (each section's `VolumeData.xml` is left out: a run rewrites
those for every section it loads):

```bash
find "$VOL/TEM" -type f -newermt "$START UTC" ! -name 'VolumeData.xml*' | grep -o '/TEM/[0-9]\{4\}/' | sort | uniq -c
```

Only your section should be listed. The newest records in `StageTimings.json` name the section in every stage too
([Find the slow stage of a build](find-the-slow-stage-of-a-build-from-its-timing-logs.md)). Then look at the
section's new images: page to it in `Mosaic.VikingXML` in Viking, or read its row in the mosaic report.

## 4. Register it again

A section with new images needs its section pairs and the volume transforms rebuilt. Run `TEMAlign` on the whole
volume; there is no faster route:

```bash
TEMAlign "$VOL"
```

It rebuilds the section's `Blob` images and the pairs the section is in; the other sections' `Blob` images and
pairs are reused. The steps from `SliceToVolume` on always cover the whole volume, and once a pair changed they
rebuild every section's volume transforms and volume images, so expect them to take their full time. To check the
new pairs before the volume is rebuilt, stop after the refines and start again from `SliceToVolume`
([Run the TEM scripts](run-the-tem-scripts.md), step 2).

Annotators who opened the volume before have the old images cached:
[Check that annotators' Viking caches match the server](check-annotators-viking-caches-after-a-registration-change.md).

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| The run ends at once with exit 0, and step 3 lists nothing | No section has the number you gave. | `ls "$VOL/TEM"`: section folders are four-digit numbers (`0696`); pass the number (`696`). |
| Other sections are listed in step 3 | `-Sections` was missing, or a hand-run step lacked it. | Add `-Sections` to the command, and to each step you ran by hand. |

## Less common

- **A whole range:** `-Sections` takes lists and ranges, `-Sections 690-697,701`.
- **Make Nornir rebuild one output it would reuse:** [Remove or re-run one transform or StosGroup](remove-or-re-run-a-transform-or-stosgroup.md).
- **The step names `-start-at` and `-stop-after` take:** [TEMImport, TEMBuild and TEMAlign step names](../reference/tem-script-step-names.md).
