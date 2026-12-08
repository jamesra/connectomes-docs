---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh (the chain and options copied below)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh"
  - "nornir:nornir-buildmanager/nornir_buildmanager/build.py (ExecuteChain: each --then segment is parsed with its own pipeline's options; 'unknown pipeline in chain segment')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (-Sections on Prune, Mosaic, Assemble, AdjustAssembledContrast, AssembleTiles, CreateBlobFilter; none on CreateVikingXML, MosaicReport, AlignSections, RefineSectionAlignment, SliceToVolume, MosaicToVolume)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py (_WriteStageTimings)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py (AssembleTiles: 'Input Transform was created after the existing optimized tileset')"
  - "Rehearsal 2026-12-07, image nornir:prod-1.7.38, CPU, a copy of the two-section Nornir tutorial volume (RC2 sections 695 and 696): TEMBuild; RemoveTransform -Sections 696 -Transform Grid, then the chain below with -Sections 696 (StageTimings.json and file times: nothing of section 695 rewritten except its VolumeData.xml); a nonexistent -Sections 9999 (exit 0, no stage); ComputeCodeHistograms -Sections 696 -Force, AdjustAssembledContrast -Sections 696, then TEMAlign (695's Blob reused, the 696-695 pair recomputed, every section's volume images rebuilt); the parse errors quoted below"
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
| The display range of a crushed section (`ComputeCodeHistograms ... -Force`) | `AdjustAssembledContrast` |

## 2. Run those steps for the section

Copy each step from the script unchanged and add `-Sections` to each one that takes it. Each step after `--then`
is parsed on its own, so every step needs its own `-Sections`. For section 696, starting at `Mosaic`:

```bash
START=$(date -u '+%F %T')
nornir-build \
  Mosaic "$VOL" -InputFilter Quantized -RegistrationDownsample 4 -InputTransform Prune -OutputTransform Grid -Channels TEM -Sections 696 \
  --then Assemble -Channels TEM -Filters Quantized -Downsample 16,32 -NoInterlace -Transform Grid -Sections 696 \
  --then AdjustAssembledContrast -InputFilter Quantized -OutputFilter Leveled -Downsample 16,32 -Channels TEM -Sections 696 \
  --then AssembleTiles -Filters Quantized -Transform Grid -Channels TEM -Shape 512,512 -Sections 696 \
  --then BuildTilePyramids -Channels TEM -Filters Quantized -Downsample 32 -Sections 696 \
  --then CreateVikingXML -OutputFile Mosaic
```

- `Assemble` and `AssembleTiles` write the section's flat images and the tiles Viking pages through, so annotators
  see the new tile placement; `BuildTilePyramids` makes the coarser tile level (32) from them, as the script does
  before `CreateVikingXML`. Leave it out and the next `TEMAlign` adds that level and rewrites `Mosaic.VikingXML`.
- Keep the script's options. With the same options the result is the one the full script would make, and its next
  run reuses it.
- `CreateVikingXML` and `MosaicReport` take no `-Sections`: they cover the whole volume. `CreateVikingXML` rewrites
  `Mosaic.VikingXML` so Viking lists the section's new mosaic. Leave `MosaicReport` out, or run it last to refresh the
  [mosaic report](read-the-mosaic-report.md).
- If the script has steps between these (your copy may), keep them in the same order.
- One step alone works the same way:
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
| `Buildscript: error: unrecognized arguments: -Sections 696` | A step that covers the whole volume (`CreateVikingXML`, `MosaicReport`, and `TEMAlign`'s pair and volume steps) was given `-Sections`. | Remove `-Sections` from that step. Nothing ran: every step is checked first. |
| `Buildscript: error: unknown pipeline in chain segment: Asemble` | A typo in a step name. | Copy the name from the script. |
| The run ends at once with exit 0, and step 3 lists nothing | No section has the number you gave. | `ls "$VOL/TEM"`: section folders are four-digit numbers (`0696`); pass the number (`696`). |
| Other sections are listed in step 3 | A step without `-Sections` ran over the whole volume. | Check every step of the command for its `-Sections`. |

## Less common

- **A whole range:** `-Sections` takes lists and ranges, `-Sections 690-697,701`.
- **Make Nornir rebuild one output it would reuse:** [Remove or re-run one transform or StosGroup](remove-or-re-run-a-transform-or-stosgroup.md).
- **The step names `-start-at` and `-stop-after` take:** [TEMImport, TEMBuild and TEMAlign step names](../reference/tem-script-step-names.md).
