---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (RemoveTransform, RemoveStosGroup, ForceUpdateInputTransform, ListStosGroups)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/general.py (RemoveChannelChildNode; 5df38da, from 1.7.34)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/xresourceelementwrapper.py (Clean refuses locked)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py (Iterate validates each element before RequireMatch)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosgroup.py, volumemanager/blocknode.py (RemoveStosGroup removes the XML element only)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/setters.py (ForceUpdateInputTransformNode)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/inputtransformhandler.py (SetTransform, InputTransformIsValid)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosgroup_workers.py (output transform file missing: refine)"
  - "nornir:nornir-buildmanager/scripts/TEMBuild.sh, TEMAlign.sh"
  - "image:nornir:prod-1.7.32 behaviour (a local pre-release build) and nornir-buildmanager 1.7.34, run on copies of the Nornir tutorial volume"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), copies of the Nornir tutorial volume, 2026-12-06: RemoveTransform -IgnoreLock removes a locked Grid (c42a916); RemoveStosGroup on a missing group fails (d53bcc0); Grid32 and Grid16 re-refined byte for byte the same three times (nornir-imageregistration 7c89cac)"
---

# Remove or re-run one transform or StosGroup

Make Nornir build one mosaic, one section pair or one whole {term}`StosGroup` again, when changing an input is not
the way to do it.

The normal way to rebuild is to change an input and re-run the script; Nornir then rebuilds only what depends on it
([Re-run a build after a change](re-run-a-build-after-a-change.md)). The tools here are for the rare cases that
does not cover: a mosaic you want made again with the same inputs, a group of pairs to throw away, or a mosaic that
Nornir would rebuild for a checksum change that did not change its content.

Read first: a section's mosaic places its tiles, and Viking's annotations are stored on it. Rebuilding the mosaic of
an annotated section moves the tissue under its annotations
([Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md)). Pairs and
StosGroups only change the registration; annotations then need **Update Volume Positions** once
([Update volume positions](update-volume-positions.md)).

## Before you start

- A shell in the build appliance with the volume folder in `VOL` ([Build a volume](build-a-volume.md)).
- No pipeline running on the volume.
- A backup of what you remove: [Back up and restore one section](back-up-and-restore-a-section.md) for a mosaic,
  [Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md) for pairs and groups.

| You want to | Use |
|---|---|
| Rebuild one mosaic of one section | `RemoveTransform`, then `TEMBuild` |
| Register one pair again | Move its `.stos` file aside, then `TEMAlign` |
| Throw away a whole group of pairs and build it again | `RemoveStosGroup`, then `TEMAlign` |
| Keep a mosaic that would be rebuilt for a checksum change only | `ForceUpdateInputTransform` |

## Rebuild one mosaic: RemoveTransform

1. Check that the mosaic is not locked (a lock is what keeps an annotated section's mosaic):

   ```bash
   grep -o '<Transform [^>]*Name="Grid"[^>]*>' "$VOL/TEM/0696/TEM/VolumeData.xml" | grep -o 'Locked="[01]"'
   ```

   No output or `Locked="0"`: not locked. To unlock on purpose, see
   [Lock and unlock a mosaic or section by hand](lock-and-unlock-a-mosaic-or-section.md), step 5.

2. Remove it:

   ```bash
   nornir-build RemoveTransform "$VOL" -Sections 696 -Transform Grid
   ```

   Before Nornir 1.7.34, add `-IgnoreLock` (it is required there, and does not remove a locked transform; see the
   risks below). The log says `Removing <path to the .mosaic>`; the file and its entry in {term}`VolumeData.xml` are gone. Other
  mosaics of the section stay.

3. Build again:

   ```bash
   TEMBuild "$VOL"
   ```

   `TEMBuild` makes the mosaic again from its input, and everything after it in the chain
   ([Re-run a build after a change](re-run-a-build-after-a-change.md), "What depends on what"): images, tiles, and the section's
   pairs when its images change.

`-Sections` takes `1,3,5-7`; `-Transform` is a regular expression matched from the start of the name (`Translated`
matches `Translated_Prune`); `-Channels` limits the channels (default all).

### Risks

- **Every unlocked match is removed.** Check `-Sections` and `-Transform` before you run it. `-Transform Grid` with
  `-Sections 1-9999` removes every section's `Grid`.
- **Locks.** From Nornir 1.7.34 a locked transform is kept and logged as `Node Locked. Ignoring: <path>`.
- **`-IgnoreLock` removes a locked transform** from Nornir 1.7.35: the log says `Node Locked, removing anyway
  (-IgnoreLock): <path>`, then `Removing <path>`, and the file and its entry are gone. On an annotated section that
  moves the tissue under the annotations when the mosaic is rebuilt; unlock on purpose instead (step 1). If you do use
  it, [back up the section](back-up-and-restore-a-section.md) first. In 1.7.34
  and earlier, `-IgnoreLock` skips only the pipeline's check: the transform's own lock still refuses the delete
  (`Could not delete resource with locked flag set: <path>`), and the log says `Removing <path>` although the file and
  its entry stay.
- From 1.7.35 the transforms are not checked (and so never cleaned) before they are removed.
- **A removed mosaic is rebuilt, not restored.** On the tutorial volume a removed `Grid` came back byte for byte the
  same, because its inputs had not changed; with any changed input or Nornir version it can differ. Rebuild an
  annotated section's mosaic only as in [Replace a section's mosaic](replace-a-section-mosaic.md).

The lock rules and messages are in [Lock and no-delete pipelines](../reference/nornir-locks-and-no-delete.md).

## Register one pair again

There is no pipeline for one pair. Move its file out of the group folder, outside the volume, and re-run the refines;
a pair whose file is missing is registered again:

```bash
PAIR=696-695_ctrl-TEM_Leveled_map-TEM_Leveled.stos
mkdir -p "$VOL/../set-aside"
mv "$VOL/TEM/Grid32/$PAIR" "$VOL/../set-aside/"
TEMAlign "$VOL" -start-at RefineSectionAlignment#1 -stop-after RefineSectionAlignment#2
```

The log says `Refining <group>/Automatic/<pair> to <group>/<pair>` for the pair, and the next group's file is
refined again from it (`Refine output exists but is stale (input transform file is newer than refine output)`). Other
pairs are reused. From Nornir 1.7.35 a refine is reproducible: the same input pair and images give the same file (tested with
one image, `prod-1.7.35`; the `cupy` image was not compared with it).
On the tutorial volume the `Grid32` pair came back byte for byte the same, and so did the `Grid16` pair refined from
it, run after run. A pair refined by an earlier Nornir can still come back different the first time, and so can a
pair whose images changed, so look at the pair again afterwards
([Find bad section pairs](find-bad-section-pairs.md)). In 1.7.34 and earlier the `Grid16` pair came back different
on every re-run.

This is the one place to move a derived file by hand; keep it outside the volume so you can put it back.

- A file of the same name in the group's `Manual` folder wins over any re-run: move that aside too, or the pair
  comes back as it was ([Protect a slice-to-slice pair](protect-a-slice-to-slice-pair.md)).
- For the brute-force pose of one pair, `StosBrutePair` registers it again
  ([Handle damaged and missing sections](handle-damaged-and-missing-sections.md)).
- Then build the volume: `TEMAlign "$VOL" -start-at SliceToVolume`.

## Throw away a StosGroup: RemoveStosGroup

```bash
nornir-build ListStosGroups "$VOL"
nornir-build RemoveStosGroup "$VOL" -StosGroup Grid -Downsample 16
```

- `-StosGroup` is the name without the {term}`downsample`; `-Downsample` adds it (`Grid` + `16` = `Grid16`). Without
  `-Downsample` it means 1. From Nornir 1.7.35 a group that does not exist stops the run (exit 1) with `Stos group
  Grid1 with downsample 1 does not exist in block TEM. The group name is -StosGroup followed by -Downsample ...`,
  then each existing group with its `-Downsample`;
  1.7.34 and earlier print `Stos group Grid1 did not exist`, exit 0 and change nothing.
- It prints `Removed Stos group Grid16 with transforms downsampled by 16`. It removes the group from the block's
  `VolumeData.xml` only. **The folder stays on disk**, with its `.stos` files and its `Manual` folder. On the next
  run the group is made again in the same folder: each pair is refined again
  (`Refine output exists but is stale (InputTransformChecksum attribute is required ...)`), except pairs with a file
  in `Manual`, which are kept. To drop the hand fixes too, move the `Manual` folder out of the volume first.
- Re-run the stage that builds the group. For `Grid16`:

  ```bash
  TEMAlign "$VOL" -start-at RefineSectionAlignment#2
  ```

  For `Grid32` use `-start-at RefineSectionAlignment#1`; for `StosBrute64`, `-start-at AlignSections`. Every group
  built from it is rebuilt too.

`-Block` (default `TEM`) names the block.

## Keep a mosaic after a checksum-only change: ForceUpdateInputTransform

Each mosaic records the checksum of the mosaic it was made from (`InputTransformChecksum`). When that input is
rewritten without a real change (for example re-saved with other number formatting), the checksums no longer match
and the next build would rebuild the mosaic and everything after it.

```bash
nornir-build ForceUpdateInputTransform "$VOL" -Sections 696 -Transform Grid
```

It sets the recorded input checksum of each matching mosaic to its input's current checksum, and logs
`Updated input transform for <path> to <checksum>`. The next `TEMBuild` then keeps the mosaic. On the tutorial
volume, with section 696's `Grid` given a wrong recorded input checksum, `TEMBuild` cleaned and rebuilt `Grid` and
its tiles; after `ForceUpdateInputTransform` it cleaned nothing.

- **Use it only when you know the input's content did not change.** Nornir does not check: a mosaic marked up to date
  this way is kept even if its input moved tiles, and the volume then mixes placements that do not fit together.
- It acts on section mosaics only, not on pairs. `-Transform` defaults to every transform of the section, so name
  the one you mean.
- For an annotated section, a lock is the better tool
  ([Lock and unlock a mosaic or section by hand](lock-and-unlock-a-mosaic-or-section.md)).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `error: the following arguments are required: -IgnoreLock` | Nornir before 1.7.34. | Add `-IgnoreLock`; locked transforms are still kept. |
| `Node Locked. Ignoring: <path>` | Nornir 1.7.34 and later: the transform is locked. | Unlock it first if you mean to rebuild it. |
| `Node Locked, removing anyway (-IgnoreLock): <path>` | Nornir 1.7.35 and later with `-IgnoreLock`: the locked transform is removed. | Nothing, if you meant it; otherwise restore it from the backup. |
| `Could not delete resource with locked flag set: <path>` | Nornir 1.7.34 or earlier: the transform is locked, and `-IgnoreLock` does not override that there. | Unlock it first if you mean to rebuild it. |
| `Stos group Grid1 with downsample 1 does not exist in block TEM` (1.7.35 and later), or `Stos group Grid1 did not exist` | `-Downsample` was left out, or the group name is wrong. | Add `-Downsample 16` (or 32, 64); the 1.7.35 message lists the groups. |
| No `Removing` line; nothing removed | `-Sections` or `-Transform` matched nothing. | Check the names: `ls "$VOL/TEM/0696/TEM/"*.mosaic`. |
| A re-run pair or group comes back unchanged | A file in that group's `Manual` folder. | Move it aside ([Protect a slice-to-slice pair](protect-a-slice-to-slice-pair.md)). |
| `BlockingIOError` | Another pipeline is running on the volume. | Run one at a time. |
