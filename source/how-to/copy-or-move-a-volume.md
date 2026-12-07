---
page-kind: how-to
sources:
  - "nornir:nornir-shared/nornir_shared/files.py (RemoveOutdatedFile: compares file times)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/registration.py (Removing outdated file: Translated mosaic vs Translate settings)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/stosgroupnode.py (AreStosInputImagesOutdated)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (Input Images are Outdated)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/migration.py (SyncValidationTimes: ValidationTime only; console lines from 1.7.34, 4cbb217)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (SyncValidationTimes, CreateVikingXML -Host)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py (CreateVikingXML: -Host, keeps the previous path)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/metadata/shadow_write.py (VolumeData.db shadow; changed outside the pipeline; SQLite copy refreshed; one info line per volume from 1.7.34, 260bfe4)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/metadata/feature_flags.py (XML is the only store read)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/metadata/sqlite_journal.py (WAL on local disks, DELETE on shares)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/metadata/sqlite_write_lock.py (VolumeData.db.lock)"
  - "nornir:nornir-docker/agent/skills/nornir-volume-backup/SKILL.md (copy with mtimes kept)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.32 (sha256:244b2f01060e), six copies of the Nornir tutorial volume"
---

# Copy or move a volume safely

Copy a Nornir {term}`volume` folder to another disk, share or path so that Nornir reuses everything already built,
instead of building it again.

Nornir decides what to rebuild partly from file times: an output older than the file it was made from is treated as
out of date and made again. A copy that gives every file the time of the copy scrambles that order. On the next run
Nornir then rebuilds mosaics and registers section pairs again. On a large volume that is days of computing, and a
mosaic or pair rebuilt by a newer Nornir than the one that made it can come out different, which moves the tissue
under existing annotations. A copy that keeps the times is reused as it is.

## Before you start

- No pipeline is running on the volume (`tmux ls` in the build appliance; the
  [dashboard](watch-builds-on-the-dashboard.md)). Nornir rewrites {term}`VolumeData.xml` files and `VolumeData.db`
  while it runs; a copy taken then mixes old and new.
- Room for the whole volume at the destination ([disk space for a
  volume](../reference/volume-disk-space-and-run-time.md)).

```bash
SRC=/storage4/Volumes/MyVolume
DEST=/storage5/Volumes/MyVolume
```

## 1. Copy with the file times kept

On Linux or in the build appliance:

```bash
cp -a "$SRC" "$DEST"
```

`rsync -a "$SRC/" "$DEST/"` does the same where `rsync` is installed. The build appliance image has it from Nornir
1.7.34; before 1.7.34 it has none.

On Windows:

```powershell
robocopy \\server\share\Volumes\MyVolume E:\Volumes\MyVolume /E /R:1 /W:1
```

`robocopy` keeps file times by default (`/COPY:DAT`).

Do not use plain `cp -r`, `scp` without `-p`, Explorer drag-and-drop to a Linux share, or a zip without times: they
stamp each file with the time it was written.

`nornir-build SyncValidationTimes` does not repair such a copy. It only rewrites the `ValidationTime` recorded in
`VolumeData.xml` to match the folders' times. The checks that compare one file's time with another's (the Translate
settings against the translated mosaic, a section pair against its input images, the Viking tiles against their
inputs) still see the order the copy left, and the next build redoes that work. Copy again with `cp -a` or
`rsync -a` instead. (Its `-dryrun` lists each node it would change from Nornir 1.7.34; before 1.7.34 it prints
nothing.)

Copy the whole folder, including `VolumeData.db` and any `VolumeData.db-wal` and `VolumeData.db-shm` beside it. The
database is a copy of the `VolumeData.xml` files that Nornir keeps for speed; the XML files are what Nornir reads.

## 2. Check the times came across

Compare the times of the files that decide what is rebuilt:

```bash
vol_times() { (cd "$1" && find . \( -name VolumeData.xml -o -name '*.mosaic' -o -name '*.stos' \) \
  -printf '%T@ %s %p\n' | awk '{printf "%d %s %s\n", $1, $2, $3}' | sort -k3); }
diff <(vol_times "$SRC") <(vol_times "$DEST") && echo "times match"
```

Any line printed is a file whose time or size differs. On a NAS the `find` takes a while (more than 10 minutes on a
large volume). If files differ, delete the copy and copy again with the command in step 1.

## 3. Run the next build on the copy

```bash
TEMBuild "$DEST"
TEMAlign "$DEST"
```

On a good copy nothing is rebuilt: no `Removing outdated file` and no `Input Images are Outdated` lines in the log.
The first run may log `VolumeData.xml for <folder> changed outside the pipeline (edited, or copied without its exact
timestamps); SQLite copy refreshed`: Nornir updating `VolumeData.db` for the copy, which is expected. It happens when
a `VolumeData.xml` file's size or time (to the nanosecond) differs from the one recorded in `VolumeData.db`. `cp -a`
keeps the exact times on Linux disks, NTFS and inside a container, but a copy onto a Docker Desktop bind mount of a
Windows folder rounds them to whole seconds, so every folder is refreshed once. That is harmless: the build checks
are not affected. From Nornir 1.7.34 this is one line per volume (the other folders are logged at debug level);
before 1.7.34 it is one line per folder.

## 4. If the volume moved: update where it is served

- The volume's `.VikingXML` files name the web address they were made with. If the volume is served from a new
  address, write them again with `-Host`, for example:

  ```bash
  nornir-build CreateVikingXML "$DEST" -OutputFile SliceToVolume -StosGroup SliceToVolume1 \
    -StosGroup SliceToVolumeLinear1 -StosMap SliceToVolume -Host https://<new address>/MyVolume
  ```

  From Nornir 1.7.34, a later `TEMAlign` (which runs `CreateVikingXML` without `-Host`) keeps that address. Before
  1.7.34 it drops the address (`path`) from the files: run the command above again after every `TEMAlign`.

- The annotation services name the volume's address too: [Add a volume to the services](add-a-volume-to-the-services.md).
- The build appliance and any scheduled builds name the volume path: change them to `$DEST`.

Keep the old copy until the new one has been built once and opens in Viking; then delete it.

## What happened on the tutorial volume

Copies of the volume the Nornir tutorial builds (RC2 test data: two sections, one pair) were built with
`TEMBuild` and `TEMAlign` (Nornir 1.7.32):

| Copy | What the next build redid |
|---|---|
| `cp -a`, same path | Nothing; only the reports and metadata were rewritten. |
| `cp -a`, then mounted at a different path | Nothing. |
| `robocopy /E` (Windows) | Nothing. |
| `cp -r` (times not kept) | `Removing outdated file: .../0696/TEM/Translated_Prune_Max0.5.mosaic, outdated compared to .../Translated_Prune_Settings.json`: Translate, grid refine and assembly for section 696; then `Input Images are Outdated` and the pair registered again from the brute-force step. |
| `cp -r`, then `nornir-build SyncValidationTimes` | The same as `cp -r`. |

On these two sections the rebuilt mosaics and pairs came out byte for byte the same, because the same Nornir built
them. On a volume built by an older Nornir they need not.

## Troubleshooting

| Symptom or message | Cause | Fix |
|---|---|---|
| `Removing outdated file: <output>, outdated compared to <input>` on the first build after a copy | The copy did not keep file times. | Delete the copy; copy again with `cp -a` or `robocopy`. |
| `Input Images are Outdated`, and section pairs register again, after a copy | As above. | As above. |
| You ran `nornir-build SyncValidationTimes` on a copy without times, and the build still redoes work | It only rewrites the `ValidationTime` recorded in `VolumeData.xml`; Nornir also compares the files' own times with each other, and those stay scrambled. | Copy again with `cp -a` or `rsync -a`. |
| `nornir-build SyncValidationTimes <volume> -dryrun` prints nothing (before Nornir 1.7.34) | Its lines were logged below the level `nornir-build` shows. From 1.7.34 it lists each node and a count. | Nothing; the copy still needs its times kept (above). |
| `VolumeData.xml for <folder> changed outside the pipeline ...; SQLite copy refreshed` | `VolumeData.db` is brought up to date with the copied XML (step 3). | Nothing. |
| Viking opens the old copy, or cannot find the images | The `.VikingXML` files still name the old address. | Step 4. |
| `tar: ...: Cannot stat: No such file or directory`, or a file changes while being copied | A pipeline is running on the volume. | Wait for it to end; copy again. |
