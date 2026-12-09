---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/container_storage.py (save_container: VolumeData.xml written to '<file>.<pid>.<ns>.tmp' beside it, the previous file kept as VolumeData.xml.backup.xml, then os.replace)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/xcontainerelementwrapper.py (_unreadable_link_message: 'Cannot read <path> (...). Its link is kept and the container is skipped ...: restore it from VolumeData.xml.backup.xml')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/metadata/sqlite_write_lock.py (VolumeData.db.lock: flock/msvcrt lock, the file is left in place on release; WriteLockTimeout 'write lock <path> still held by another writer after <n> s')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/metadata/feature_flags.py (VolumeData.db is a shadow; XML is the only store read)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py (leveled images through '<image>.tmp.png' and os.replace; AssembleTiles builds level 1 in a local temp folder, cleared at the start of the next build of that level; LineageComplete on each coarser tile set level once every parent tile exists)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (brute-force pairs staged as '.partial', then os.replace)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py (VikingXML zip through '.tmp' and os.replace)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/imagenode.py (IsValid: an image whose size no longer matches its recorded Checksum is rebuilt)"
  - "nornir:nornir-buildmanager/scripts/TEMBuild.sh, TEMBuildQuantized.sh, TEMAlign.sh (one 'python3 -m nornir_buildmanager' process per script)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py ('StageTimings.json at <path> is unusable (<reason>); kept as <path>.unreadable-<time>, starting a fresh timing log')"
  - "nornir:nornir-builddashboard/nornir_dashboard/config.py (a run with no messages for 600 s is marked stale)"
  - "Rehearsal 2026-12-07, image ghcr.io/jamesra/nornir:prod-1.7.38, CPU, MQTT off, copies of the two-section RC2 test volume (sections 695 and 696 of nornir-testdata RC2_4Square), each built with TEMImport and compared with one built without interruption: (1) TEMBuild, main process killed with SIGKILL during Assemble (exit 137): no worker left 5 s later, no .tmp or .partial file, only VolumeData.db.lock; TEMBuild again exit 0, Prune 14 s -> 2 s and Mosaic 22 s -> 1 s (reused); (2) TEMBuild killed with SIGKILL 6 s into AssembleTiles: the tile set's level folder on the volume was empty; TEMBuild again rebuilt it; (3) TEMAlign stopped with SIGINT to its process group (Ctrl+C) during the refines: exit 130, a traceback ending in KeyboardInterrupt, no process left; (4) TEMAlign killed with SIGKILL during MosaicToVolume (exit 137): its 34 worker processes ran on at full CPU for at least 2 s and were gone 5 s after the kill. After each resume every .png, .mosaic and .stos file was byte-identical to the uninterrupted build, except the Blob images, whose PNG bytes differ between any two builds while their pixels are identical"
---

# Resume a build that was killed

Run the same script again after a build was killed part way: Nornir keeps everything the killed run finished and
makes the rest. Before that, make sure the run has really stopped, and find out why it was killed.

A build is killed when the kernel's out-of-memory killer ends it, someone presses Ctrl+C or stops the container, the
host restarts, or the terminal that ran it closes (start long builds inside `tmux`,
[Run the build appliance](run-the-build-appliance.md), step 3). None of these damages the {term}`volume`:

- Every `VolumeData.xml` is written to a temporary file and then swapped in, with the previous one kept beside it as
  `VolumeData.xml.backup.xml`. A kill leaves either the old file or the new one, never half of one.
- Each image, {term}`mosaic` and {term}`slice-to-slice transform` is recorded with what it was made from and its
  size. One the killed run had not finished is missing, unrecorded or out of date, so the next run makes it again,
  as for any change ([Re-run a build after a change](re-run-a-build-after-a-change.md)).
- The Viking tile set is built in a local temporary folder and copied into the volume. A run killed in
  `AssembleTiles` leaves the section's tile set folder empty or short, and the next run builds it again.

In rehearsals, a volume whose `TEMBuild` or `TEMAlign` was killed at different stages and then resumed ended up with
the same images, mosaics and transforms as one built without a break.

## Before you start

- A shell in the build appliance with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md):

  ```bash
  VOL=/storage4/Volumes/MyVolume
  ```

- The command that was killed, with its options. Your shell history or `tee` file has it
  ([Read a Nornir build log](read-a-nornir-build-log.md), step 1).

## 1. Make sure the run has stopped

```bash
ps -eo pid,etime,args | grep '[p]ython' | cut -c1-120
```

No output means no build runs in this container. Each TEM script is one `python3 -m nornir_buildmanager` process
with worker processes under it, all Python.

- A run stopped with Ctrl+C ends with exit code 130 and a traceback that ends in `KeyboardInterrupt`; its workers
  stop with it.
- If the main process was killed (exit code 137), its workers go on for a few seconds before they stop. Wait until
  the command prints nothing. If it still lists processes after a minute, end them with `kill <pid>`, the first
  column.
- Check every other shell, container and host that can reach the volume too. Two runs on one volume overwrite each
  other's records ([Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md)).

On the [build dashboard](watch-builds-on-the-dashboard.md) a killed run shows as stale after 10 minutes without
messages.

## 2. Find why it was killed

- **Memory.** A run that was not stopped by a person, with no traceback in its log, was probably ended by the
  out-of-memory killer. Check the kernel log for the time it stopped:
  [Find and read out-of-memory kills after an incident](find-and-read-out-of-memory-kills-after-an-incident.md).
  Run it again unchanged and it is killed again at the same stage; first lower the number of workers for that stage
  ([Size a build host's memory and concurrency](size-a-build-hosts-memory-and-concurrency.md)).
- **A restart or a closed terminal.** Nothing to fix; start the shell again (inside `tmux`).
- **Ctrl+C.** Nothing to fix.

Which stage was running: the last pipeline of the chain without an end line in the volume's log
([Read a Nornir build log](read-a-nornir-build-log.md), step 3). A killed pipeline writes no line in
`Timing.txt`.

## 3. Look for left-over temporary files

```bash
find "$VOL" \( -name '*.tmp' -o -name '*.tmp.png' -o -name '*.partial' \) -printf '%TY-%Tm-%Td %TH:%TM  %s  %p\n'
```

None is the usual result. A file listed here was being written when the run was killed. Nornir never reads these
names, and the file it was to become is the old one or is made again. Once step 1 shows no run, delete each one by
its path.

Leave these alone:

- `VolumeData.db.lock` in the volume folder. Every run leaves it; the lock itself ends with the process that held it.
- `VolumeData.db-journal` or `VolumeData.db-wal` beside `VolumeData.db`: SQLite finishes or undoes the cut-off write
  the next time the file is opened.
- Half-built images and tile folders. The next run checks and replaces them; deleting outputs by hand can unlock a
  {term}`locked` mosaic and rebuild it ([Re-run a build after a change](re-run-a-build-after-a-change.md), "Do not delete derived data").

## 4. Run the same command again

Run the script that was killed, with the same options, on the same volume:

```bash
TEMBuild "$VOL"
```

Steps the killed run finished are checked and reused, which takes a fraction of their first run. To skip even the
checks, start at the step that was running, named as in [Run the TEM scripts](run-the-tem-scripts.md), step 2:

```bash
TEMAlign "$VOL" -start-at MosaicToVolume
```

Use `-start-at` only when the killed run itself passed every earlier step; if you are not sure, run the whole script.

## 5. Check the result

1. Check that the run ended well: [Read a Nornir build log](read-a-nornir-build-log.md), step 3.
2. Check that every Viking tile set is whole. Each level coarser than 1 is marked `LineageComplete="1"` once all
   its tiles are made; this prints the levels that are not:

   ```bash
   grep -H -o '<Level [^>]*>' "$VOL"/TEM/*/*/*/Tileset/VolumeData.xml | grep -v 'Downsample="1"' | grep -v 'LineageComplete="1"'
   ```

   No output means every tile set is whole. A level listed here is built by the next `TEMBuild`.
3. Check the tile pyramids for short or unreadable levels with the two checks in
   [Repair a missing or damaged pyramid tile](repair-a-missing-or-damaged-pyramid-tile.md), steps 1 and 2: a disk
   that filled up, or a copy that was cut off outside Nornir, can leave a damaged tile that no record catches.
4. If `TEMAlign` was killed, check the pairs as after any registration run
   ([Build a volume](build-a-volume.md), step 5).

To compare a resumed volume with a copy built without a break, compare pixels, not file checksums: the `Blob`
images differ byte for byte between any two builds while their pixels are the same.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| The run is killed again at the same stage | Out of memory. | Lower that stage's workers ([Size a build host's memory and concurrency](size-a-build-hosts-memory-and-concurrency.md)). |
| `Cannot read <path>/VolumeData.xml (...). Its link is kept and the container is skipped; anything that needs it stops until it is repaired: restore it from VolumeData.xml.backup.xml in the same folder, or fix it by hand.` | The file was damaged outside Nornir (a full disk, a copy that stopped). | Copy `VolumeData.xml.backup.xml` over it, then run again ([Repair a volume's VolumeData.xml](repair-a-volumes-volumedata-xml.md)). |
| `write lock <path>/VolumeData.db.lock still held by another writer after <n> s` | Another run is writing the volume. | Find it (step 1) and let it finish. |
| `BlockingIOError` on a CIFS share | Another run is writing the volume. | As above ([Nornir build messages](../reference/nornir-build-messages.md)). |
| `StageTimings.json at <path> is unusable (<reason>); kept as <path>.unreadable-<time>, starting a fresh timing log` | The run was killed while it wrote its timing log. | Nothing. The old file is kept under the name in the message. |
| Annotations sit off the tissue after the resumed run | A mosaic of an annotated section was rebuilt, as it would have been without the kill. | [Replace a section's mosaic](replace-a-section-mosaic.md). |
