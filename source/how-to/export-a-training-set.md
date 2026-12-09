---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ExportTrainingData)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/segmentationtraining/training_set.py (CheckTrainingSet, WriteTrainingSetInfo, error messages)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/segmentationtraining/pipeline.py (-Update/-Force/-Repair checks, _resolve_tileset, volume name)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/segmentationtraining/ingest.py (-OData/-Geometries, $filter size)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/build.py (_DEFAULT_OUTPUT_FOLDER)"
  - "nornir:nornir-buildmanager/annotation_crops/crush_display.py"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh (AssembleTiles -Filters Quantized)"
  - "nornir:.cursor/skills/segmentation-training-export/SKILL.md (manifest.jsonl questionableIds)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/segmentationtraining/records.py (LocationRecord.questionable)"
  - "Sam2Trainer:sam2_segmentation_trainer/data/manifest.py (_index_manifest skips questionableIds)"
  - "nornir:.cursor/rules/Training-set-naming.mdc"
  - "Tutorial build D:/Docker/Data/connectomes-docs/nornir-tutorial-1732/volume (Tileset only under Quantized; 2026-12-06)"
---

# Export a training set for segmentation

Export a volume's traced outlines as image crops and masks that the SAM2 trainer reads, as a new
{term}`training set` or as a revision of one.

The export is Nornir's `ExportTrainingData` pipeline. It reads the closed outlines (polygon {term}`location`s) from
the volume's {term}`OData` service and cuts the matching pieces out of the volume's {term}`tileset`: one lossless PNG
crop per window, one 1-bit mask per outline, and the circle annotations and links between sections that the trainer
uses as prompts. Geometry is written as drawn: circle radii are true, windows over the mosaic edge keep their
negative origin, nothing is clipped or rescaled. Scaling and augmentation are the trainer's job. What the trainer
then does is [Train a segmentation model](train-a-segmentation-model.md).

## Before you start

- A shell in the build appliance with the volume's share mounted, and the volume folder in `VOL`, as in
  [Build a volume](build-a-volume.md).
- The volume's annotation OData root, for example `https://websvc.codepharm.net/RC1/OData`. The export sends no
  credentials, so the OData service must answer without a sign-in.
- The set number. A set is `v<SET>`, and a revision of it `v<SET>.<REVISION>` (`v4`, `v4.1`):
  - **Same creation rules, newer annotations:** a revision (`v4.1`).
  - **Any creation rule changed** (`-Downsample`, `-Exporter`, `-Pad`, `-MaxTexture`, `-MinProcessPixels`,
    `-IncludeOffEdge`, `-Channels`, `-Filters`, `-StructureTypeId`, `-ODataFilter`): a new set number (`v5`).
  - A published set is never overwritten. Set numbers and model numbers are separate: set `v4` has nothing to do
    with model `v4.1`.
- The filter that holds the volume's Viking tiles, for `-Filters`. A volume built by today's `TEMBuild` keeps its
  tileset under `Quantized`; volumes built before the noise-step import keep it under `Leveled` (the default). Look
  for `Tileset` in the section's channel folder: `ls "$VOL"/TEM/*/TEM/*/Tileset -d | head`. Crops from `Quantized`
  tiles are written with the same display gray Viking shows by default.

## 1. Export a new set

```bash
nornir-build ExportTrainingData "$VOL" -OData https://websvc.codepharm.net/RC1/OData -SetVersion v5 -Channels TEM -Filters Leveled -StructureTypeId 1,3
```

- Without `-Output` the export goes to `$VOL/AnnotationCrops`. Keep that folder: later revisions update it.
- `-StructureTypeId` lists exact structure type ids, with no subtypes (`1,3`). Leave it out to take Cell and all
  its subtypes.
- `-Sections 100-200` exports part of the volume; leave it out for every section with outlines.
- `-SetDescription "<text>"` stores a note about the set in `training_set.json`.

The first step, `CheckTrainingSet`, refuses a bad set number or changed creation rules within seconds, before any
work. It also refuses a `-Filters` that has no Viking tiles in sections where another filter
does, and names the filter to pass. The last step writes `training_set.json`; a folder without it is an export that did not finish.

## 2. Check the export

1. `training_set.json` in `$VOL/AnnotationCrops` names the set you asked for (`"set_version": "v5"`).
2. `manifest.jsonl` has one line per crop; `images/` and `masks/` hold the PNGs. A row's `questionableIds` (left out
   when empty) lists its locations that carry Viking's **Questionable** tag, whatever its value. Their crops and masks
   are exported, but training, validation and the card scorer all skip them, so a trace the annotator doubted neither
   teaches nor grades the model. Removing the
   tag in Viking returns the location to training at the next `-Update` export.
3. Look at the masks before anyone trains on them:
   [Review masks in the segmentation gallery](review-masks-in-the-segmentation-gallery.md). Masks rejected there are
   moved to `ignored/` on the next export run.

## 3. Copy it into the set

Copy the contents of `$VOL/AnnotationCrops` into the set's folder on the training-data share,
`SAM2TrainingData/TEM/v5/<volume>/` (`SEM` for SEM volumes; TEM and SEM sets are numbered separately). Copy only that
folder: the re-run cache beside it, `$VOL/_work_cache/AnnotationCrops`, stays with the volume and must not be deleted
before the next update.

## 4. Export a revision after more tracing

When annotators have added, deleted or edited outlines, update the same export folder and give it the revision
number:

```bash
nornir-build ExportTrainingData "$VOL" -OData https://websvc.codepharm.net/RC1/OData -SetVersion v5.1 -Channels TEM -Filters Leveled -StructureTypeId 1,3 -Update
```

`-Update` compares each section's location ids and newest `LastModified` with the last run. Outlines that were
deleted lose their masks; new ones get a mask in an existing crop or a new crop; edited ones are re-masked in place.
Other crops are not touched. Pass the same creation rules as the set; `-OData` is needed on every run. Then copy the
folder into `SAM2TrainingData/TEM/v5.1/<volume>/` (step 3).

## Which re-run to use

| Situation | Add |
|---|---|
| Outlines added, deleted or edited | `-Update` |
| Edits that did not change `LastModified`, or links between sections look stale | `-Update -RefreshOData` (refetches every section's shapes; restitches only crops whose window moved) |
| The section's tiles were rebuilt | Nothing: a plain run restitches the crops whose tiles changed |
| Crop PNGs lost in a copy | `-Repair` (restitches only missing crops; no OData) |
| Half-written or corrupt files after a crash | `-Cleanup` |
| Nothing else works | `-Force` (refetches and restitches everything; hours for a large volume) |

`-Update` and `-Force` cannot be combined; `-Repair` runs alone.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `The creation rules changed since set v5 was started in <folder> (fingerprint ..., now ...). A set number keeps one set of rules; use a new set number (-SetVersion v6) or restore the rules.` | A creation-rule option differs from the one the set was made with. | Pass the set's original options, or start a new set number. |
| `<folder> already holds set v5; a set number only goes forward, so v4 cannot be written there` | `-SetVersion` is older than the set already in the folder. | Use a newer number, or another `-Output`. |
| `set version 'v5b' must look like v2 or v2.1 (v<SET> or v<SET>.<REVISION>, the revision starting at 1)` | Malformed set name. | Use `v5` or `v5.1`. |
| `-ParentSet needs -SetVersion: a parent is the set that one revises` | `-ParentSet` given alone. | Add `-SetVersion`. |
| `ExportTrainingData requires exactly one of -OData or -Geometries` | No annotation source (also on `-Update` runs), or both. | Add `-OData <root>`. |
| `ExportTrainingData -Update cannot be combined with -Force` | Both flags given. | Drop one. |
| `ExportTrainingData -Repair cannot be combined with -Force, -Update, -RefreshOData, or -Cleanup` | `-Repair` with another mode. | Run `-Repair` on its own. |
| `No Tileset on filter TEM/Leveled in section 12; filters with a Tileset: Quantized. Pass -Filters Quantized.` (from `CheckTrainingSet` before any export) | `-Filters` names a filter without Viking tiles where another filter of the channel has them (the default `Leveled` on a crushed volume). | Pass the filter it names. |
| `No Tileset on filter <path>` in the log, and few or no crops | Unbuilt sections, where no filter has tiles; the export skips each such section. | Build the sections. `-FailMissingTileset` turns this into an error. |
| `ExportTrainingData cannot tell what the volume is called: ... Pass -VolumeName.` | Neither the VikingXML nor the OData root names the volume. | Add `-VolumeName <name>`. |
| `OData $filter exceeds the server MaxNodeCount of ...; shorten -ODataFilter.` | A long custom `-ODataFilter`. | Shorten it, or use `-StructureTypeId`. |
| `OData request failed: <url>` | The OData service did not answer. | Open the URL in a browser; check the volume name in it. |

Every option, including the ones for volumes on another lab's server (`-VikingXML`, `-TileHost`, `-TileCache`), is in
the pipeline's help: `nornir-build help ExportTrainingData`. For a volume on another lab's server, see
[export a training set from another lab's volume](export-a-training-set-from-another-labs-volume.md).
