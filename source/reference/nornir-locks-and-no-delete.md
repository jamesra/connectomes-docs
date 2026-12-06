---
page-kind: reference
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (SetMosaicLock, SetTransformLock, SetFilterLock, SetPruneCutoff, SetContrast, RemoveTransform, AdoptVikingVolume, ExportTrainingData NoDelete)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/setters.py (SetLocked, SetFilterLock, SetPruneThreshold, SetContrastRange, SetFilterContrastLocked)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/lockable.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/transformnode.py (IsValid)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/imagesetbasenode.py, tilesetnode.py (missing file unlocks)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/xresourceelementwrapper.py (Clean refuses locked)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/xelementwrapper.py (CleanIfInvalid, no-delete)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/channelnode.py, contrasthandler.py (locked filter contrast and bpp)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/shared.py, idoc.py (locked filter crush and gains; locked Stage)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py (AutolevelTiles: locked filter)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/registration.py, pruneobj.py (Skipping locked transform)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/general.py (RemoveChannelChildNode)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py (Iterate Validate, locked elements not cleaned, NoDelete)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/build.py (-no-delete)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/no_delete.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/vikingvolume.py (locks on adopt)"
---

# Lock and no-delete pipelines

The `nornir-build` pipelines and flags that stop Nornir from rebuilding or deleting parts of a volume: what each
one takes, what it protects, and what it does not.

Why and when to lock is in [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md);
the rebuild rules are in [Re-run a build after a change](../how-to/re-run-a-build-after-a-change.md).

## The lock pipelines

Each sets or clears `Locked="1"` on elements in the sections' {term}`VolumeData.xml`. All three walk
`Block/Section/Channel` and change nothing else.

| Pipeline | Acts on | Arguments |
|---|---|---|
| `SetMosaicLock` | {term}`Transform <transform>`s (mosaics) of the channel | `-Locked 0\|1` (required), `-Sections` (required), `-Transforms <regex>` (required), `-Channels <regex>` (default all) |
| `SetTransformLock` | The same transforms | `-Locked 0\|1` (required), `-Sections` (required), `-Transform <regex>` (default all), `-Channels <regex>` (default all) |
| `SetFilterLock` | {term}`Filter <filter>`s of the channel | `-Locked 0\|1` (required), `-Sections` (required), `-Filters <regex>` (default all), `-Channels <regex>` (default all) |

```bash
nornir-build SetMosaicLock "$VOL" -Locked 1 -Sections 512 -Transforms "Grid|Translated"
nornir-build SetTransformLock "$VOL" -Locked 1 -Sections 100-140
nornir-build SetFilterLock "$VOL" -Locked 0 -Sections 512 -Filters Leveled
```

- `-Sections` takes `1,3,5-7`.
- A regular expression matches from the start of the name: `Translated` matches `Translated_Prune`, and `Grid`
  matches `Grid`. A section's mosaics are `Stage`, `Prune`, `Translated_Prune` and `Grid`.
- The flag is `-Transforms` on `SetMosaicLock` and `-Transform` on `SetTransformLock`.
- **`SetMosaicLock` checks each transform before locking it.** An out-of-date, unlocked transform is cleaned (deleted)
  instead of locked. `SetTransformLock` does not check the transforms, so it locks whatever is there. Lock before you change an
  input; to lock a mosaic that is already out of date, use `SetTransformLock`.
- None of them reaches the {term}`slice-to-slice transform`s in a block's StosGroups.

To list what is locked:

```bash
grep -rl 'Locked="1"' "$VOL" --include=VolumeData.xml
```

(lock-what-a-transform-lock-does)=

## What a transform lock does

- The transform counts as valid whatever its inputs say, so it is never cleaned. Prune, Translate and grid refine
  log `Skipping locked transform <path>` and keep the file.
- A re-import keeps a locked `Stage` mosaic: `Stage transform is locked, keeping <path>: ...`.
- Images, tiles and pairs built from a locked mosaic are still checked against it, and rebuilt if they are out of
  date.
- **Exception:** a locked transform whose file is missing from disk is unlocked and rebuilt.

## What a filter lock does

The lock is on the filter element. In code it means:

- The filter folder is never deleted: a contrast or bits-per-pixel mismatch is logged
  (`Locked filter cannot be removed for contrast mismatch.`, `Contrast mismatch ignored due to lock on <path>`)
  and the filter is kept.
- A re-import keeps its crush step and its tiles made with other gains
  (`Locked filter keeps its crush parameters (step <n>): <path>`).
- Tile contrast is not recomputed on a locked filter that already has tiles
  (`Skipping contrast on existing locked filter <path>`).

The images, {term}`tile pyramid`s and {term}`tileset`s inside a locked filter keep their own checks: they are rebuilt
when the mosaic they were assembled from changes. Lock the mosaic, not only the filter, to keep a section's images
where they are.

## What unlocks

| Action | Unlocks |
|---|---|
| `-Locked 0` on any lock pipeline | What it matches. |
| `SetPruneCutoff` | Every filter in the section's channel. Its mosaics stay locked. |
| `SetContrast` | Its input filter (for example `Raw8`), not `Leveled`. It does not take effect today: see [change contrast or prune cutoff](../how-to/change-contrast-or-prune-cutoff.md). |
| A missing file | That transform, image set or tileset; it is then rebuilt. |

## What locks without asking

- The rescue tools' install of a repaired mosaic locks `Translated` and `Grid`
  ([Replace a section's mosaic](../how-to/replace-a-section-mosaic.md)).
- `AdoptVikingVolume` locks the mosaics, pairs and filters it adopts from an old Viking-layout volume.

## Removing a locked element

`RemoveTransform` removes a transform from the volume. Its `-IgnoreLock` flag is marked required, so every run
removes locked transforms too: check `-Sections` and `-Transform` before running it.

## No-delete

| Where | Effect |
|---|---|
| `nornir-build -no-delete <Pipeline> ...` (global flag; the TEM scripts pass it through) | For this run, nothing is deleted. Stages still run and still create missing outputs. Each clean is logged instead. |
| `NoDelete="True"` on a pipeline in `Pipelines.xml` | The same, always, for that pipeline. Only `ExportTrainingData` has it; it logs `NO-DELETE: ExportTrainingData does not delete volume inputs`. |

`-no-delete` is not a dry run. A stage that finds an out-of-date output keeps it and may run against it, so the
result of a `-no-delete` run can mix old and new outputs. Use it to see what a run would throw away, then run again
without it.

```bash
TEMBuild "$VOL" -no-delete
```

## Messages

| Message | Meaning |
|---|---|
| `Skipping locked transform <path>` | A locked mosaic was kept. |
| `Could not delete resource with locked flag set: <path>` | A stage asked to delete a locked transform or filter; it was kept. |
| `Did not clean locked element <path>` | An out-of-date locked element was selected and kept. |
| `Transform is locked` | The validity reason given for a locked transform. |
| ` --- NO-DELETE: Would clean <element> (<reason>); keeping.` | `-no-delete`: what a normal run would have removed. |
| `NO-DELETE: Would remove <path> (<reason>); keeping.` | The same, for a file. |
| `NO-DELETE WOULD_HAVE_REGENERATED: <path> (...)` | `-no-delete`: an out-of-date pair kept. |
