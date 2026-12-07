---
page-kind: how-to
sources:
  - "nornir:nornir-docker/agent/skills/nornir-volume-backup/SKILL.md (file list, outside the volume, mtimes, once a week)"
  - "nornir:nornir-docker/agent/skills/nornir-volume-rollback/SKILL.md (preview, orphans, ValidationTime, SyncValidationTimes)"
  - "nornir:nornir-docker/prod/Dockerfile (rsync from 1.7.34, cc6d131; tar, cp, cmp in every version)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ListStosGroups, SyncValidationTimes, ExportMetadata, SetPruneCutoff)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/metadata/shadow_write.py (VolumeData.db)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (StosGrid: refine output stale, input images outdated)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.34 (sha256:49d1418d27a5, rsync 3.5.0), every step run on a copy of the Nornir tutorial volume"
---

# Back up and roll back a whole volume's metadata

Copy a {term}`volume`'s metadata and {term}`transform`s out of the volume before a big rebuild, and put them back if
the rebuild goes wrong.

A rebuild that changes many sections (a new prune cutoff for every section, a re-registration, a new Nornir version)
rewrites {term}`mosaic`s and section pairs that annotators traced on. The tiles, assembled images and Viking tiles can
all be made again from the mosaics and pairs, so the backup holds only the small files that decide where the tissue
sits: every {term}`VolumeData.xml`, `.mosaic` and `.stos` file, and the settings beside them. On the tutorial volume
that is 72 paths and 376 KB. Restoring them, then rebuilding, puts every section and pair back where it was.

For one section, use [Back up and restore one section](back-up-and-restore-a-section.md) instead: it is faster and
also keeps the assembled images.

## Before you start

- A shell in the build appliance with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md).
- A backup folder **outside** the volume folder, on the same share. A copy inside the volume is read as part of the
  volume ([Re-run a build after a change](re-run-a-build-after-a-change.md), "Do not delete derived data").
- No pipeline running on the volume, during the backup and during the rollback (`tmux ls`; the
  [dashboard](watch-builds-on-the-dashboard.md)).

```bash
VOL=/storage4/Volumes/MyVolume
BACKUPS=/storage4/_nornir_backups
```

## Back up

1. Look for a recent backup:

   ```bash
   ls -d "$BACKUPS/$(basename "$VOL")"/*/
   ```

   If one is less than 7 days old and nothing has changed the volume since, keep it and skip to the rebuild. A
   rollback returns the volume to the moment of the backup, so work done after an old backup is lost.

2. List the files. The globs name the known places, block by block, section by section; a `find` across a whole
   volume on the NAS takes more than 10 minutes.

   ```bash
   DEST="$BACKUPS/$(basename "$VOL")/$(date -u +%F)"
   mkdir -p "$DEST"
   cd "$VOL"
   shopt -s nullglob
   printf '%s\n' VolumeData.xml VolumeData.db About.xml *.VikingXML Timing.txt StageTimings.json \
     */VolumeData.xml */*.zip \
     */[!0-9]*/VolumeData.xml */[!0-9]*/*.stos */[!0-9]*/*.json \
     */[!0-9]*/Manual */[!0-9]*/Automatic */[!0-9]*/Originals \
     */[0-9]*/VolumeData.xml \
     */[0-9]*/*/VolumeData.xml */[0-9]*/*/*.mosaic */[0-9]*/*/Translated_*.json */[0-9]*/*/Translated_*.csv \
     */[0-9]*/*/*/VolumeData.xml */[0-9]*/*/*/PruneScores_* */[0-9]*/*/*/Histogram*.xml \
     | while read -r f; do [ -e "$f" ] && echo "$f"; done > "$DEST.files"
   ```

   The lines are, in order: the volume's own files; each {term}`block`; each {term}`StosGroup` (a folder whose name
   does not start with a digit), with its pairs and its `Manual` corrections; each {term}`section`; each
   {term}`channel`'s mosaics, translate settings and manual offsets; each {term}`filter`'s metadata and prune scores.

3. Copy them. `rsync -a` keeps the modification times, which Nornir's checks use; `-r` is needed because with
   `--files-from` `-a` does not copy the folders in the list (`Manual`, `Automatic`, `Originals`) with their contents.

   ```bash
   rsync -a -r --files-from="$DEST.files" "$VOL/" "$DEST/"
   wc -l < "$DEST.files"
   du -sh "$DEST"
   ```

   The build appliance image has `rsync` from Nornir 1.7.34. Before 1.7.34, copy with
   `tar -cf - -T "$DEST.files" | tar -xpf - -C "$DEST"` instead; it gives the same files and times.

4. Write down what you are about to change, beside the backup:

   ```bash
   echo "Before: new prune cutoff for every section, then TEMAlign" > "$DEST.txt"
   ```

Then run the rebuild. Keep the backup until annotators have checked the result.

`nornir-build ExportMetadata` writes all the metadata to one file. That is a snapshot to compare against, not
something you can roll back from.

## Roll back

Roll back only to a backup you have chosen by date. If annotations were moved onto new mosaics after the backup
(a mosaic install), move them back first, while the new mosaics are still installed:
[Back up and restore one section](back-up-and-restore-a-section.md), "Undo a mosaic install". Restoring the files
without moving the annotations back leaves those annotations on the wrong tissue.

1. Choose the backup and preview what the restore changes:

   ```bash
   B="$BACKUPS/$(basename "$VOL")/2026-12-06"
   rsync -ain "$B/" "$VOL/" | grep -v '^\.d'
   ```

   `-n` only lists; nothing is copied. Every file listed is one the restore will write back: `>f.st` the rebuild
   changed it, `>f..t` only its time changed, `>f+++++++++` the rebuild removed it. (The `grep` hides folders whose
   time changed.) Check that the list matches what you expect to undo.

2. Move aside the mosaics and pairs the rebuild made that the backup does not have:

   ```bash
   O="$(dirname "$B")/_rollback_orphans/$(date -u +%F)"
   mkdir -p "$O"
   cd "$VOL"
   shopt -s nullglob
   printf '%s\n' */[0-9]*/*/*.mosaic */[!0-9]*/*.stos */[!0-9]*/Manual/* */[!0-9]*/Automatic/* \
     | while read -r f; do [ -e "$B/$f" ] || echo "$f"; done > "$O.txt"
   cat "$O.txt"
   while read -r f; do mkdir -p "$O/$(dirname "$f")" && mv "$VOL/$f" "$O/$f"; done < "$O.txt"
   ```

   This matters most for `Manual/`: a `.stos` file there is applied as a correction on the next `TEMAlign` just
   because it exists. A stray `.mosaic` (for example `Prune_Thr620.0.mosaic` after a new cutoff) is easy to mistake
   for new output.

3. Restore, keeping the times, and check that nothing is left to restore (the second command prints nothing):

   ```bash
   rsync -a "$B/" "$VOL/"
   rsync -ain "$B/" "$VOL/"
   ```

   Before Nornir 1.7.34 use `cp -rp "$B/." "$VOL/"`.

   Do not run `nornir-build SyncValidationTimes` afterwards: the restored files carry the times Nornir recorded for
   them, and resetting the times would hide a real mismatch.

4. Rebuild what the rolled-back change touched:

   ```bash
   TEMBuild "$VOL"
   TEMAlign "$VOL"
   nornir-build ListStosGroups "$VOL"
   ```

   `TEMBuild` re-makes the assembled images and Viking tiles of each changed section from the restored mosaics.
   `TEMAlign` logs `Input Images are Outdated` for the pairs of those sections and registers them again; corrections
   in `Manual/` are applied as before. On the tutorial volume (a prune cutoff of 620 on section 695, then this
   rollback) the mosaics, the assembled images, the Viking tiles and the pairs came back byte-for-byte as they were.

5. If any pair or volume transform changed, refresh the annotation volume positions:
   [Re-run a build after a change](re-run-a-build-after-a-change.md), step 4.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `bash: rsync: command not found` | The build appliance image before Nornir 1.7.34 has no `rsync`. | Use the `tar` and `cp -rp` commands given under the steps. |
| The backup has empty `Manual` or `Automatic` folders | `rsync --files-from` ran without `-r`. | Copy again with `rsync -a -r --files-from=...`. |
| `mv: cannot stat '.../*/[!0-9]*/Manual/*'` in step 2 | `shopt -s nullglob` was not set in this shell, so a pattern with no match was listed as a file. | Harmless (nothing matched); set it and run the step again. |
| `rsync: [sender] link_stat "<path>" failed: No such file or directory (2)` (or, with `tar`, `Cannot stat`) | A file was removed between listing and copying (a pipeline is running). | Wait for the pipeline to end; make the backup again. |
| After the rollback `TEMBuild` rebuilds sections you did not change | Files were copied without their times (`rsync` without `-a`, `cp` without `-p`). | Restore again with `rsync -a`. |
| `TEMAlign` applies a correction you did not expect | A `Manual/` `.stos` made after the backup was left in place. | Step 2; move it to the orphans folder. |
| Annotations sit off the tissue after the rollback | They were moved for the new mosaics and not moved back. | Move them back ([Replace a section's mosaic](replace-a-section-mosaic.md), Undo), then check a few in Viking. |
| `BlockingIOError` | A pipeline ran on the volume during the restore. | Wait for it to end, then restore again. |
