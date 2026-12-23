---
page-kind: how-to
sources:
  - "nornir:.cursor/skills/rescue-damaged-section/scripts/backup_section.sh"
  - "nornir:.cursor/skills/rescue-damaged-section/SKILL.md (Install in production, backup)"
  - "nornir:.cursor/skills/rescue-damaged-section/scripts/install_rescue.py"
  - "nornir:nornir-docker/agent/skills/nornir-volume-backup/SKILL.md"
  - "nornir:nornir-docker/agent/skills/nornir-volume-rollback/SKILL.md (orphans, mtimes, ValidationTime)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/container_storage.py (VolumeData.xml.backup.xml)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/pruneobj.py (Prune_Thr<cutoff>.mosaic)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/stosgroupnode.py (AreStosInputImagesOutdated)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh"
  - "Viking:.cursor/skills/mosaic-annotation-remap/SKILL.md (Afterwards and undo)"
---

# Back up and restore one section

Copy one {term}`section`'s mosaics and metadata out of the volume before you change it, and put them back to undo
the change, including a mosaic install.

The tile images never change during a rebuild, so they need no backup. What a change replaces is small: the
section's {term}`mosaic` files, its {term}`VolumeData.xml` files (cutoffs, contrast, locks, checksums) and the
assembled images built from the mosaic. Restoring those puts the tissue back exactly where annotators traced it.
A copy of a few megabytes per section is enough.

## Before you start

- A shell in the build appliance with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md).
- A backup folder **outside** the volume folder, on the same share, for example `/mnt/volumes/<backup folder>`. A copy
  inside the volume folder is read as part of the volume
  ([Re-run a build after a change](re-run-a-build-after-a-change.md), "Do not delete derived data").
- No pipeline running on the volume, during the backup and the restore.

The section's channel folder is `$VOL/TEM/<NNNN>/TEM` (block `TEM`, section number with four digits, channel `TEM`;
see [How a volume folder is organised](../explanation/nornir-volume-structure.md)).

## 1. Back up the section

Copy the channel folder's own files (mosaics, `VolumeData.xml`, settings and manual offsets) and, for each
{term}`filter`, its own files and its `Images` folder (the assembled images). Leave out `TilePyramid` and `Tileset`:
those are the tiles, which a change does not touch. `cp -p` keeps the modification times, which Nornir's checks use.

```bash
N=0695
SRC="$VOL/TEM/$N/TEM"
B="/mnt/volumes/<backup folder>/$(basename "$VOL")/$(date -u +%F)-section$N/TEM/$N/TEM"
mkdir -p "$B"
find "$SRC" -maxdepth 1 -type f -exec cp -p {} "$B/" \;
for f in Quantized Raw8 Leveled Mask Blob; do
  [ -d "$SRC/$f" ] || continue
  mkdir -p "$B/$f"; find "$SRC/$f" -maxdepth 1 -type f -exec cp -p {} "$B/$f/" \;
  [ -d "$SRC/$f/Images" ] && cp -rp "$SRC/$f/Images" "$B/$f/"
done
du -sh "$B"
```

The backup is a few megabytes; `du -sh` prints its size. `Quantized` holds a quantized section's prune cutoff and
display range, so it is in the list.

% check: skip-inline backup_section.sh is in the Nornir umbrella repo's .cursor/skills, which the checker does not search
Keep a note beside the backup of what you are about to change. Nornir's rescue tools have the same copy as
`backup_section.sh` (in `.cursor/skills/rescue-damaged-section/scripts` of the Nornir repository): it also refuses to
overwrite an existing backup and compares every copied file's size with its source.

Every save of a `VolumeData.xml` also keeps the previous file as `VolumeData.xml.backup.xml` beside it. That is one
step of undo for the metadata only, and the next save replaces it: it is not a backup.

## 2. Make the change

For example a new prune cutoff ([Change the contrast or prune cutoff](change-contrast-or-prune-cutoff.md)) or a
mosaic install ([Replace a section's mosaic](replace-a-section-mosaic.md)), then the rebuild.

## 3. Restore the section

1. Copy the backup back over the channel folder, keeping the times:

   ```bash
   cp -rp "$B/." "$VOL/TEM/$N/TEM/"
   ```

2. Move aside the mosaics the change created and the backup does not have, for example
   `Prune_Thr620.0.mosaic` after a new cutoff. Compare the two lists:

   ```bash
   diff <(cd "$B" && ls *.mosaic) <(cd "$VOL/TEM/$N/TEM" && ls *.mosaic)
   ```

   Move each file only in the second list to a folder beside the backup, not inside the volume. The restored
   `VolumeData.xml` no longer names them, but a stray `.mosaic` is easy to mistake for a new output.

3. Rebuild, which should now reuse everything:

   ```bash
   TEMBuild "$VOL"
   ```

   The restored mosaics and images are the originals with their times, so the run should rebuild nothing.

4. If `TEMAlign` ran after the change, the section's pairs were rebuilt from the changed images. They are now out of
   date again and are rebuilt on the next run: `TEMAlign` as in
   [Re-run a build after a change](re-run-a-build-after-a-change.md), step 2. Then refresh the annotation volume
   positions (same page, step 4).

## Undo a mosaic install

A mosaic install changes two things: the mosaic files, and the annotations moved onto them. Undo both, in this order:

1. **Move the annotations back first**, while the new mosaic is still installed: export through the new mosaic and
   move through the old one ([Replace a section's mosaic](replace-a-section-mosaic.md), Undo). The old mosaic it
   needs is in the backup.
2. **Restore the section** (step 3 above). The restored channel `VolumeData.xml` brings back the old lock state; the
   install had locked `Translated` and `Grid`.
3. Re-register the section's pairs and refresh the volume positions, as in step 3.4.

Restoring the files without moving the annotations back leaves every annotation of the section on the wrong tissue.

## What this means for the tissue, and what it cannot show

The backup puts the section's mosaic, and so the place every tile sits in the section, back where the annotators
traced their cells. It cannot show whether the old or the new mosaic is the more faithful one: that is judged from the
images ([Replace a section's mosaic](replace-a-section-mosaic.md)). It also holds no annotations; an annotation database
is backed up separately ([Back up the server data](back-up-the-server-data.md)). Tile images are not copied, so
if a change damaged tiles, this backup cannot bring them back.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| After the restore, `TEMBuild` rebuilds the section's mosaics | A file was copied without its time (`cp` without `-p`), or a filter folder was missed. | Copy again from the backup with `cp -rp`; check `Quantized` (or `Raw8`) was in the backup. |
| Annotations sit off the tissue after the restore | The annotations were moved for the new mosaic and not moved back. | Undo the move (above), then check a few locations in Viking. |
| `write lock <path> still held by another writer after <n> s` (`WriteLockTimeout`), or `BlockingIOError` on a CIFS share | A pipeline ran on the volume during the restore. | Wait for it to end, then restore again ([Nornir build messages](../reference/nornir-build-messages.md)). |
