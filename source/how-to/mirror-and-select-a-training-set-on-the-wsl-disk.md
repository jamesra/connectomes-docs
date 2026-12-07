---
page-kind: how-to
sources:
  - "Sam2Trainer:scripts/WSL/sync_training_data.sh (flags, messages, -clone-from, -noselect, location_scores and review lists kept)"
  - "Sam2Trainer:scripts/WSL/select_training_data.sh"
  - "Sam2Trainer:scripts/WSL/sem-sync_training_data.sh, scripts/WSL/sem-select_training_data.sh"
  - "Sam2Trainer:scripts/WSL/training_data_common.sh (resolve_training_dest, link_current, clone_version_hardlinked, SYNC_NEVER_COPY, error messages)"
  - "Sam2Trainer:scripts/WSL/wsl-training.README (layout, hardlink caveat, what to check afterwards, problems)"
  - "Sam2Trainer:README.md (Local version mirrors)"
  - "Sam2Trainer:docker/compose.cursor-dev.yaml (SAM2_LOCAL_DATA_HOST*, /data-local, SAM2_DATA_ROOT default /data-local/current, GALLERY_VOLUME_DIR)"
  - "Sam2Trainer:docker/example.TEM.env, docker/example.SEM.env"
  - "Sam2Trainer:sam2_segmentation_trainer/paths.py (data_root)"
  - "Sam2Trainer:annotation-gallery/server.py (list_training_sets, resolve_training_set)"
  - "Sam2Trainer:docs/status.md (set v4 mirror, 2026-11-21)"
---

# Mirror and select a training set on the WSL disk

Check there is room, copy a training set from the NAS to the [dev box](../reference/host-layout.md#dev-box)'s WSL disk, and point `current` at it
without pulling the data out from under a run or a reviewer.

The trainer and both mask galleries read training sets from a local copy on the WSL disk, because reading
hundreds of thousands of image crops over the network would starve the GPU. The copy is a mirror: the NAS keeps the
set, the WSL disk holds the versions in use. `current` is a link that says which version the galleries, and any run
started without its own `data.root`, read. Exporting a set: [Export a training set](export-a-training-set.md).
The containers: [Operate the training container and the galleries](operate-the-training-container-and-the-galleries.md).

```{warning}
Only the checks in steps 1 and 2 were run for this page (read-only, on the dev box, 2026-12-06). The mirror and
select steps follow the scripts and the Sam2Trainer README and were **not run** for this page. Moving `current`
changes what reviewers see and what a default run trains on: ask the run owner first.
```

## Where things are

| What | WSL path | In the containers |
|---|---|---|
| TEM mirror | `~/sam2-training/<set>/<volume>/` | `/data-local/<set>/` |
| SEM mirror | `~/sam2-training-sem/<set>/<volume>/` | `/data-local/<set>/` in a SEM container |
| The selected set | `~/sam2-training/current` → `v3` (a relative link) | `/data-local/current` |
| NAS source | `/mnt/y/SAM2TrainingData/TEM/<set>` (CIFS mount, read-only) | not mounted |

Each set is one folder per volume (`RC1`, `RC2`, `RPC1`, `RPC2`) with `manifest.jsonl`, `annotation_crops.sqlite`,
`images/`, `masks/`, and the gallery's review lists (`approved.json`, `ignore.json`, `ignored/`). The review lists
and the trainer's per-location scores exist only on this disk, not on the NAS; the mirror keeps them.

Set names: `v<SET>` or `v<SET>.<REVISION>` (`v4`, `v4.1`). They are not model numbers
([Train a segmentation model](train-a-segmentation-model.md), **Names first**).

## 1. Check the space

A WSL disk is a virtual disk file (`ext4.vhdx`) on a Windows drive. WSL's own free space is only real while the
Windows drive under it has room, so check both and count on the smaller.

1. In WSL (Ubuntu), the space inside and what each set takes. List the sets in one `du` command, because sets cloned
   with hardlinks share files and `du` counts a shared file once per command:

   ```bash
   df -h ~
   du -sh ~/sam2-training/v*
   ```

2. In Windows PowerShell, the drive that holds the virtual disk, and its free space:

   ```powershell
   Get-ChildItem HKCU:\Software\Microsoft\Windows\CurrentVersion\Lxss | ForEach-Object { $p = Get-ItemProperty $_.PSPath; "{0}`t{1}" -f $p.DistributionName, $p.BasePath }
   Get-PSDrive -PSProvider FileSystem | Select-Object Name, @{n='FreeGB';e={[math]::Round($_.Free/1GB)}}
   ```

   The first line prints each distribution's folder (the one with `ext4.vhdx`); look up that drive's `FreeGB`.

3. Estimate what the new set needs:

   | Mirror | Needs |
   |---|---|
   | `-clone-from <older set>` (normal for a new set) | Only the changed files, plus a real copy of each volume's catalog and review files. Set v4 from v3: about 55 GB, against 463 GB for v3 alone. |
   | A new set without `-clone-from` | Its full size: copies on WSL's ext4 share nothing. |
   | A refresh of an existing set | The changed files. |

   Not copied: the exporter's `_work/` cache, full-size overlay renders, and root folders whose names start with `_`.

When the 2026-12-06 check ran, WSL reported 254 GB free while the Windows drive under it had 151 GB free: the
usable room was 151 GB. If the space is short, [Free disk space on a host](free-disk-space-on-a-host.md) first;
remove an old set only after its owner agrees (step 5).

## 2. Check what is selected and who reads it

```bash
readlink ~/sam2-training/current
readlink ~/sam2-training-sem/current
mount | grep /mnt/y
```

The first two print the selected sets. The last shows the NAS share is mounted; without it the mirror fails with
`missing source`.

A running training run reads `current` only if it was started without `data.root`. Check its settings (on Windows):

```powershell
docker exec sam2-trainer-cursor-dev-1 pgrep -af '[b]in/sam2-em-train'
```

A command line with `data.root=/data-local/v4` reads that set and ignores `current`. No `data.root` means it reads
`/data-local/current`: don't move `current` while it runs. The galleries always offer `current` first, and
reviewers can pick the other sets beside it.

## 3. Mirror a set

In the WSL Ubuntu shell (not in a container), from the Sam2Trainer checkout. The scripts read the NAS sets under
`/mnt/y/SAM2TrainingData/<TEM|SEM>/<set>` (the default from Sam2Trainer 432c54f; `TRAINING_DATA_SRC` overrides it); the Sam2Trainer
[WSL README](https://github.com/jamesra/Sam2SegmentationTrainer/blob/master/scripts/WSL/wsl-training.README) has the
one-time mount and variables.

1. Back up the review state (the README's command; it only reads the sets):

   ```bash
   cd ~/sam2-training
   tar czf ~/review-backup-$(date +%Y%m%d-%H%M).tgz $(find . -maxdepth 3 \( -name approved.json -o -name ignore.json -o -name ignored -o -name annotation_crops.sqlite \) -not -path './current/*')
   ```

2. Dry run. A new set, cloned from the set before it, leaving `current` alone:

   ```bash
   cd /mnt/d/src/git/Sam2Trainer
   scripts/WSL/sync_training_data.sh -n -noselect -clone-from v3 v4
   ```

   It prints `dry run: nothing will be changed`, the clone it would make, and one line per changed file. To
   refresh a set that is already mirrored (it was re-exported on the NAS), leave out `-clone-from`.

3. The real run (untested here), the same line without `-n`:

   ```bash
   scripts/WSL/sync_training_data.sh -noselect -clone-from v3 v4
   ```

   Per volume it prints `synced <volume>: <n> file(s) copied`, `restored location_scores for <volume>: <n> row(s)
   now` and `kept reject list <volume>: <n> location(s), <m> mask(s) moved`. Compare the counts with the set it was
   cloned from.

For SEM, use `sem-sync_training_data.sh` with the same arguments; it reads `.../SEM` and writes
`~/sam2-training-sem`, never the TEM mirror.

```{important}
Sets cloned with `-clone-from` share unchanged files. A file edited in place inside one set (an editor, a tool that
opens it for writing) changes every set that shares it. The scripts copy the catalog and review files for real for
this reason; don't edit images or masks inside a mirror.
```

## 4. Select it

Only when the run owner agrees, and no run reads `current` (step 2). Untested here:

```bash
scripts/WSL/select_training_data.sh v4
readlink ~/sam2-training/current
```

It prints `current -> v4 (...)`; nothing is copied. SEM: `sem-select_training_data.sh`. Without `-noselect`, step 3
selects the set itself when the mirror succeeds.

Then restart the gallery of that modality so it reads the new set from the start (the README asks for it):

```powershell
docker restart sam2-trainer-annotation-gallery-tem-1
```

Tell reviewers which set the gallery now shows ([Tell users about a change](tell-users-about-a-change.md)).

## 5. Remove an old set

Only after the owner of every model trained on it agrees: a model's evaluation needs the set it was trained and
validated on. Sets cloned from it keep their shared files, so removing it frees less than `du` showed for it alone.
Remove it by its exact path in WSL (`rm -r ~/sam2-training/<set>`), never `current`. The NAS copy stays.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `no TEM folder under /mnt/y/SAM2TrainingData (is the NAS share mounted? ls /mnt/y/SAM2TrainingData)` (from Sam2Trainer 5679a3b; older scripts say `missing source /mnt/y/SAM2TrainingData/<set>`) | The NAS share is not mounted (NAS off or the network was not up when WSL started). | [Mount the NAS](mount-the-nas-in-wsl-for-the-training-mirror.md): `sudo mount /mnt/y`, then `ls /mnt/y/SAM2TrainingData/TEM`. |
| `missing source /mnt/y/SAM2TrainingData/TEM/<set>` | The share is mounted, but the set is not on the NAS. | Check the set name with `ls /mnt/y/SAM2TrainingData/TEM`. |
| `clone: .../<set> already exists; -clone-from builds a new version` | The set is already mirrored. | Refresh it without `-clone-from`. |
| `missing seed version .../<set>` | The set named in `-clone-from` or `-seed-from` is not on this disk. | Name a set `du -sh ~/sam2-training/v*` lists. |
| `layout mismatch for <volume>: source is flat, destination is nested` and `refusing to mirror` | One side still has the old `<volume>/AnnotationCrops/` layout. | Flatten the NAS set; `-force-layout` only if you mean to replace the local layout. |
| `version must look like v2 or v2.1, or the old v1b (got ...)` | A typo, or a model name (`v7.3` is a model if 7 is a run). | Use the set's name. |
| `cannot find the Sam2Trainer checkout (no annotation_crops/scores.py).` | The script was copied, not linked, outside the checkout. | `export SAM2_TRAINER_REPO=/mnt/d/src/git/Sam2Trainer`. |
| `$'\r': command not found` | Windows line endings in the scripts. | The WSL README, **One-time setup**. |
| The mirror failed partway, `location_scores copy kept at /tmp/...` | rsync or the NAS failed. | Fix the cause and run the same line again; mirroring the same set twice is safe. |
| `No training data selected for TEM: ...\current is missing.` when a container starts | The mirror has no `current` link. | Step 4. |
| The gallery restarts over and over: `annotation-gallery: no volumes in GALLERY_VOLUME_DIR=/data-local/current; the data bind is missing or empty, exiting` | `current` points at a set that is missing or empty. | Step 2; select a complete set. |
| WSL reports free space but the copy fails with write errors (not tried) | The Windows drive under the virtual disk is full. | Step 1, item 2. |
