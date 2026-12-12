---
page-kind: how-to
sources:
  - "nornir:.cursor/rules/Self-updating-pipelines.mdc"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (SetPruneCutoff, SetMosaicLock)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/setters.py (SetPruneThreshold unlocks the filter)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/pruneobj.py (UserRequestedCutoff wins over -DefaultThreshold)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/registration.py (ManualOffsetsChecksum; Skipping locked transform)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/validation/transforms.py (LoadOrCleanExistingTransformForInputTransform)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/transformnode.py (IsValid: locked, missing file unlocks)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/stosgroupnode.py (AreStosInputImagesOutdated)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (Input Images are Outdated)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/xelementwrapper.py (Cleaning message)"
---

# Re-run a build after a change

Change one input of a built volume, re-run the same script, and let Nornir rebuild what depends on it. Never delete
derived files by hand.

Every output in a Nornir volume records what it was made from: the checksum of its input {term}`transform`, the
images it read, and its settings. On the next run, each stage compares those records with the inputs as they are now.
An output whose inputs changed is removed and made again; an output whose inputs did not change is reused. So a
re-run costs only what the change touched, apart from the volume-wide steps
([run time](../reference/volume-disk-space-and-run-time.md)).

## What depends on what

A change rebuilds everything after it in this chain, for the sections it touches:

1. `Stage` mosaic (the import)
2. `Prune` mosaic
3. `Translated_Prune` mosaic
4. `Grid` mosaic
5. Assembled images and Viking tiles
6. Section pairs ({term}`slice-to-slice transform`s)
7. {term}`Slice-to-volume transform <slice-to-volume transform>`s

- The `Prune`, `Translated_Prune` and `Grid` mosaics place the tiles in the section. Changing them moves the tissue under any annotations on that
  section: read [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md)
  first.
- A pair is rebuilt when either section's images changed (the log says `Input Images are Outdated`), and the
  volume transforms when any pair changed.
- A {ref}`locked <lock-what-a-transform-lock-does>` mosaic is kept, and the images and pairs below it are rebuilt
  only if they are out of date for another reason.

## Before you start

- A shell in the build appliance with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md).
- No other pipeline running on the volume ([one pipeline per volume](../explanation/keeping-annotations-safe-while-rebuilding.md)).
- If the volume has annotations and the change touches mosaics: lock the mosaics of every annotated section you are
  not changing ([Lock and no-delete pipelines](../reference/nornir-locks-and-no-delete.md)).

## 1. Make the change

Change the input, not the outputs. The common changes:

| Change | How | Then run |
|---|---|---|
| Prune cutoff for some sections | `nornir-build SetPruneCutoff "$VOL" -Value 300 -Sections 12,40` | `TEMBuild`, then `TEMAlign` |
| A misjoined tile block | A manual offset beside the mosaic ([Build a volume](build-a-volume.md), step 3) | `TEMBuild`, then `TEMAlign` |
| A wrong section pair | A hand fix in Pyre ([Correct a registration in Pyre](correct-a-registration-in-pyre.md)) | `TEMAlign` from the refines |
| A damaged or missing section | [Handle damaged and missing sections](handle-damaged-and-missing-sections.md) | `TEMAlign` |
| Import settings (`-CrushK`, `-NoCrush`) | Re-import ([Run the TEM scripts](run-the-tem-scripts.md), import options) | `TEMBuild`, then `TEMAlign` |
| A repaired mosaic from the rescue tools | [Replace a section's mosaic](replace-a-section-mosaic.md) | as that page says |

`SetPruneCutoff` only records the cutoff (and unlocks the section's filters); nothing changes until the next
`TEMBuild` runs `Prune`. The recorded cutoff wins over the script's `-DefaultThreshold`.

## 2. Re-run the script

Run the same script as for the first build, on the whole volume:

```bash
TEMBuild "$VOL"
TEMAlign "$VOL" -stop-after RefineSectionAlignment#2
```

There is no need to name the changed sections: unchanged ones are reused. Check the pairs
([Build a volume](build-a-volume.md), step 5), then build the volume:

```bash
TEMAlign "$VOL" -start-at SliceToVolume
```

## 3. Read what was rebuilt

Each output that is thrown away is logged with its reason, for example:

```text
 --- Cleaning <path to the transform>.
  --- <path>/Translated_Prune_ManualOffsets.csv manual offsets changed
```

A locked mosaic that was kept logs `Skipping locked transform <path>`. Other messages are in
[Nornir build messages](../reference/nornir-build-messages.md).

## 4. Refresh the annotation positions

If the run changed any section pair, the volume positions of annotations are out of date. A reviewer runs
**Annotation → Update Volume Positions…** in Viking once, after the last registration fix
([Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md)).

## Do not delete derived data

Leave stale outputs where they are; the stage that owns them replaces them. Deleting by hand:

- hides a stage that missed a change, which is a bug to report, not to work around;
- can undo a lock: a locked mosaic whose file is missing is unlocked and rebuilt, which moves the tissue under that
  section's annotations;
- leaves {term}`VolumeData.xml` naming files that are gone.

Keep the volume in its normal layout: no copies of filters, extra {term}`VikingXML` files or backups inside the
volume folder. Put backups and experiments outside it.

A file that is missing or half-written (a run stopped part way) is rebuilt on the next run without help.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| You changed an input and nothing was rebuilt | The output is locked (`Skipping locked transform`), or the stage does not check that input. | Unlock it if you mean to rebuild it ([Lock and no-delete pipelines](../reference/nornir-locks-and-no-delete.md)); otherwise report the stage as a bug. |
| `Could not delete resource with locked flag set: <path>` | A stage wanted to replace a locked mosaic or filter. | Expected for a hand-fixed or installed mosaic. |
| Annotations on a section sit off the tissue after a re-run | Its mosaic was rebuilt. | [Replace a section's mosaic](replace-a-section-mosaic.md) moves annotations with a new mosaic. |
| `write lock <path> still held by another writer after <n> s` (`WriteLockTimeout`), or `BlockingIOError` on a CIFS share | Two pipelines on one volume. | Run one at a time. |
