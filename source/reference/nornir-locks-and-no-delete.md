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
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/general.py (RemoveChannelChildNode; 5df38da, from 1.7.34; -IgnoreLock clears the lock first, c42a916, from 1.7.35; tested on prod-1.7.35 sha256:d1072b325358)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/registration.py (CompressTransforms, TransformNodeToZeroOrigin skip locked; fe005d2, from 1.7.34)"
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
- **From Nornir 1.7.34, neither `SetMosaicLock` nor `SetTransformLock` checks the transforms**: both lock whatever is
  there. Before 1.7.34, `SetMosaicLock` let the transforms be validated as it walked them, so in the code an
  out-of-date, unlocked mosaic could be cleaned (deleted) instead of locked. A test on 1.7.32 did not show this (an
  out-of-date `Grid` was kept), so don't rely on it either way: lock before you change an input, and before 1.7.34
  use `SetTransformLock` to lock a mosaic that may already be out of date.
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
- **Before Nornir 1.7.34:** `Prune` and `Mosaic` compress (rewrite, to six significant digits) a locked mosaic that
  has no `Compressed` mark, such as an adopted Viking volume's. From 1.7.34 they skip locked transforms.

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
| `SetContrast` | From Nornir 1.7.34: the locked filters built from the histogram it changed (for example `Leveled`), so the next `AdjustContrast` rebuilds them; the input filter keeps its lock. Before 1.7.34: its input filter (for example `Raw8`), not `Leveled`, and the change did not take effect. See [change contrast or prune cutoff](../how-to/change-contrast-or-prune-cutoff.md). |
| A missing file | That transform, image set or tileset; it is then rebuilt. |

## What locks without asking

- The rescue tools' install of a repaired mosaic locks `Translated` and `Grid`
  ([Replace a section's mosaic](../how-to/replace-a-section-mosaic.md)).
- `AdoptVikingVolume` locks the mosaics, pairs and filters it adopts from an old Viking-layout volume.

## Removing a locked element

`RemoveTransform` removes the transforms that `-Transform <regex>` matches in `-Sections` (both required). Without
`-IgnoreLock` a locked transform is never removed:

- From Nornir 1.7.34, `-IgnoreLock` is optional and locks hold without it: a locked transform is logged as
  `Node Locked. Ignoring: <path>`.
- From Nornir 1.7.35, **`-IgnoreLock` removes a locked transform**: it clears the transform's lock and deletes it,
  logging `Node Locked, removing anyway (-IgnoreLock): <path>`. The transforms are not validated before they are
  removed. [Back up the section](../how-to/back-up-and-restore-a-section.md) first.
- In 1.7.34 `-IgnoreLock` skips only the pipeline's check: the transform's own lock still refuses the delete
  (`Could not delete resource with locked flag set: <path>`). Before 1.7.34, `-IgnoreLock` is marked required, so
  every run skips the pipeline's lock check, and the transform's own lock refuses the delete in the same way.

To remove a locked transform on purpose, unlock it first (`SetTransformLock -Locked 0`) rather than using
`-IgnoreLock`, so the change is visible in its metadata. Check `-Sections` and `-Transform` before running: every
unlocked match (and, with `-IgnoreLock`, every locked one) is deleted.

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
| `Skipping compression of locked transform: <path>` | Nornir 1.7.34 and later: `Prune` or `Mosaic` left a locked mosaic file unchanged. |
| `Node Locked. Ignoring: <path>` | Nornir 1.7.34 and later: `RemoveTransform` kept a locked transform. |
| `Node Locked, removing anyway (-IgnoreLock): <path>` | Nornir 1.7.35 and later: `RemoveTransform -IgnoreLock` removed a locked transform. |
| ` --- NO-DELETE: Would clean <element> (<reason>); keeping.` | `-no-delete`: what a normal run would have removed. |
| `NO-DELETE: Would remove <path> (<reason>); keeping.` | The same, for a file. |
| `NO-DELETE WOULD_HAVE_REGENERATED: <path> (...)` | `-no-delete`: an out-of-date pair kept. |
