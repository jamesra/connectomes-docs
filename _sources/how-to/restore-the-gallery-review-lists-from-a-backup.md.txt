---
page-kind: how-to
sources:
  - "Sam2Trainer:scripts/WSL/wsl-training.README (Back up the review state first; Review state that must survive a mirror)"
  - "Sam2Trainer:scripts/WSL/training_data_common.sh (clone_version_hardlinked: catalog and review files copied for real, masks hardlinked)"
  - "Sam2Trainer:annotation-gallery/catalog.py (approved.json, ignore.json, ignored/, locations.ignored, review lock, atomic writes, ignore_location, restore_location)"
  - "Sam2Trainer:annotation-gallery/server.py (catalog_stamp: the catalog is rebuilt when the review files change)"
  - "Sam2Trainer:sam2_segmentation_trainer/train.py (record_location_scores writes into each volume's annotation_crops.sqlite during a run)"
  - "Sam2Trainer:docker/compose.cursor-dev.yaml (gallery containers, /data-local, GALLERY_GOLD_ROOT)"
---

# Restore the gallery review lists from a backup

Put one volume's approve and reject lists back from a review backup (`review-backup-<date>.tgz`) after they were
lost or damaged, without touching the masks other training sets share.

Reviewers' decisions in the [segmentation gallery](review-masks-in-the-segmentation-gallery.md) live only on the
[dev box](../reference/host-layout.md#dev-box)'s WSL disk, beside the training set; the NAS has no copy. They decide which traced masks the model
trains on, so losing them puts rejected (wrong) masks back into training. The backup is the `tar` file made before
each mirror ([Mirror and select a training set on the WSL disk](mirror-and-select-a-training-set-on-the-wsl-disk.md),
step 3).

```{warning}
**Untested.** Only the read-only checks in steps 1 and 2 were run for this page (on the dev box, 2026-12-06).
The restore steps follow the gallery code and were never run on the live system. A restore replaces reviewers' work
done since the backup: agree it with the run owner and the reviewers first, and try it on a copy of the set if you
can.
```

## What a backup holds

Per training set (`~/sam2-training/<set>/`) and per volume (`RC1`, `RC2`, ...):

| File | What it records | Also read by |
|---|---|---|
| `approved.json` | Approved masks (location id and image window) | The trainer's approved-mask validation row |
| `ignore.json` | Rejected location ids | The trainer, which leaves them out |
| `ignored/` | The rejected mask images, moved out of `masks/` | The gallery's **Rejected** view |
| `annotation_crops.sqlite` | The catalog: each card's `ignored` flag and the trainer's per-location scores | Gallery and trainer |

Not in it: the mask and image files (`masks/`, `images/`; the NAS export rebuilds them), the SEM mirror
(`~/sam2-training-sem`), and the gold sets and converter (`~/sam2-training/gold`, `converter`; their files sit
deeper than the backup command looks).

The four items must agree. A reject moves the mask from `masks/` to `ignored/`, lists the id in `ignore.json` and
sets the card's flag in the catalog; restoring only some of them leaves cards with no mask or a reject that
still trains.

## 1. Find the backups

In WSL (Ubuntu):

```bash
ls -lt ~/review-backup-*.tgz
tar tzf ~/review-backup-<date>.tgz | grep -v '/ignored/.' | head -n 40
```

The listing shows which sets and volumes the backup holds (`./v4/RC1/approved.json`, ...). A backup only holds the
sets that were mirrored when it was made. If no backup holds your set, stop here: there is nothing to restore from.

## 2. Unpack it beside the mirror and compare

Unpack into a new folder, never into the mirror:

```bash
mkdir ~/review-restore-<date>
tar xzf ~/review-backup-<date>.tgz -C ~/review-restore-<date> ./<set>/<volume>
```

Compare the number of entries in each list, then and now:

```bash
for d in ~/review-restore-<date>/<set>/<volume> ~/sam2-training/<set>/<volume>; do
  echo "$d"
  python3 -c 'import json,sys; print(" approved", len(json.load(open(sys.argv[1]))))' "$d/approved.json"
  python3 -c 'import json,sys; print(" rejected", len(json.load(open(sys.argv[1]))))' "$d/ignore.json"
  ls "$d/ignored" | wc -l
done
```

Then choose:

| What you see | Do |
|---|---|
| A few locations differ, and the current lists open fine | Undo those cards in the gallery: tick **Rejected** under **View** and press **+** to undo a reject, or approve and reject again ([Review masks in the segmentation gallery](review-masks-in-the-segmentation-gallery.md)). No file restore. |
| The current lists are missing, empty, or `python3` fails to read them | Restore the volume (steps 3 to 6). |
| The current lists hold more decisions than the backup | Keep them. A restore would throw that review work away. |

A damaged `approved.json` blocks every approve and reject on that volume: the gallery refuses to replace an
unreadable list rather than overwrite it with a single entry.

## 3. Stop what writes the lists

1. Ask the run owner to pause any training run that reads this set
   ([Run training and serving on one GPU safely](run-training-and-serving-on-one-gpu.md)): a run writes its
   per-location scores into the volume's catalog at each validation.
2. Tell reviewers ([Tell users about a change](tell-users-about-a-change.md)), then stop the gallery of that
   modality (in Windows PowerShell):

   ```powershell
   docker stop sam2-trainer-annotation-gallery-tem-1
   ```

3. In WSL, check that the catalog has no open write-ahead log:

   ```bash
   ls ~/sam2-training/<set>/<volume>/annotation_crops.sqlite-wal
   ```

   `No such file or directory` is what you want. If the file is there with the gallery and the run stopped, stop
   and ask the Sam2Trainer owner: putting an older catalog under it would mix the two.

## 4. Save the current state

Even a damaged state is evidence; keep it until the restore is checked:

```bash
cd ~/sam2-training/<set>/<volume>
tar czf ~/review-before-restore-$(date +%Y%m%d-%H%M).tgz approved.json ignore.json ignored annotation_crops.sqlite
```

## 5. Restore the volume

In the volume folder (`cd ~/sam2-training/<set>/<volume>`), with `B=~/review-restore-<date>/<set>/<volume>`:

1. Put back the masks rejected only after the backup, so they train again:

   ```bash
   for f in ignored/*.png; do [ -e "$B/$f" ] || mv "$f" masks/; done
   ```

2. Move out the masks the backup had rejected, using the copy in `masks/` if there is one and the backup's copy if
   not:

   ```bash
   for f in "$B"/ignored/*.png; do
     n=$(basename "$f")
     if [ -e "masks/$n" ]; then mv "masks/$n" ignored/; else cp --remove-destination "$f" ignored/; fi
   done
   ```

   `mv` keeps the file other training sets share; never copy over a file in `masks/`, which sets cloned with
   hardlinks share ([Mirror and select a training set on the WSL disk](mirror-and-select-a-training-set-on-the-wsl-disk.md),
   step 3).

3. Put back the two lists and the catalog. These are this set's own copies, so `cp` is safe here:

   ```bash
   cp --remove-destination "$B/approved.json" "$B/ignore.json" "$B/annotation_crops.sqlite" .
   ```

The catalog comes back as it was at the backup, so the trainer's per-location scores since then are gone; the
next validation writes new ones.

## 6. Start and check

1. Start the gallery: `docker start sam2-trainer-annotation-gallery-tem-1`, and check it answers `{"ok": true}`
   ([Operate the training container and the galleries](operate-the-training-container-and-the-galleries.md),
   **Check them**).
2. In the gallery, open the set and volume: the **Rejected** and approved counts match step 2's backup numbers, and
   a few rejected cards show their mask.
3. Ask the run owner to resume the run. It reads the restored reject list at its next epoch.
4. When reviewers have checked it, delete `~/review-restore-<date>` (`rm -r` that exact path). Keep the
   `review-before-restore-*.tgz` until the next mirror's backup.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `tar: ./<set>/<volume>: Not found in archive` | The backup was made before that set was mirrored. | Pick a later backup (step 1). |
| Cards show no mask after the restore | A rejected mask was in neither `ignored/` nor the backup, or step 5.1 was skipped. | **Refresh mask** on the card redraws it from the annotation database. |
| A card is rejected in the grid but its mask is still in `masks/` | Steps 5.2 and 5.3 disagree (the restore stopped partway). | Run step 5 again from the start; it is safe to repeat. |
| The gallery shows the old lists | The gallery was not stopped, and wrote over the restore. | Steps 3 to 6 again. |
| A gallery click fails after the restore | `approved.json` or `ignore.json` is still unreadable. | Check them with the `python3` lines in step 2; restore from an earlier backup. |
