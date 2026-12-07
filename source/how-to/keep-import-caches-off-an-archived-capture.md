---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/serialem_utils.py (get_import_cache_path: the capture folder unless NORNIR_IMPORT_CACHE_PATH is set, then the capture's absolute path mirrored under it, or its path relative to TESTINPUTPATH when that is set; PickleSave makes the folder and logs 'Could not cache <path>: <error>'; PickleLoad keeps a .pickle that is newer than its .idoc or .log; GetPathWithoutSpaces renames a section folder with spaces)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py (ContrastOverrides.txt, Histogram.xml, UndecodableTiles.json under the cache path; FlipList.txt read from the capture)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/mrc.py (MRC imports follow the same cache path)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/__init__.py (LoadOrCreateHistogramCutoffs: creates an empty ContrastOverrides.txt when none is found; a read-only folder is tolerated)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/shared.py (Histogram.gains.json, Histogram.noise.json, Histogram.cache.json; a cache is reused when it lists the same input file names and is not older than them)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.37 (sha256:e1e6cdb1b14a), 2026-12-07: capture A (sections 690, 691 = copies of the Nornir tutorial sections 695, 696) mounted read-only: TEMImport without the variable, with it, and with it again; md5 of every capture file before and after; capture B (the same two sections swapped) at the same mount point with capture A's cache folder and with its own; -NoCrush imports with a ContrastOverrides.txt in the capture, without and with the variable. The importer code is unchanged in 1.7.38."
---

(keep-import-caches-off-a-capture)=
# Keep import caches off an archived capture

Set `NORNIR_IMPORT_CACHE_PATH` so that `TEMImport` writes its cache files to a folder of your choice and leaves the
raw capture exactly as the microscope wrote it.

By default an import writes cache files into the capture folder. That is harmless for the images, but it changes the
folder you are about to archive: a checksum list made before the import no longer matches, and the archive holds
files the microscope did not write. With the variable set, the capture is only read. The imported tiles are the same
either way: an import of a read-only capture with the variable set gave tiles identical, file for file, to one
without it.

Checking the capture and copying it to the archive is
[Verify the raw capture against the imported tiles before archiving it](verify-the-raw-capture-against-the-imported-tiles-before-archiving-it.md).

## What the caches hold

Import writes these, per section folder unless noted. Each one records something measured from the raw tiles, so the
next import of the same capture can skip the measurement:

| File | What it holds | What it decides in the tissue images |
|---|---|---|
| `1.idoc.pickle` | The parsed `.idoc`: which tiles, and where the stage put each one. | Where each tile starts in the mosaic. |
| `1.log.pickle` | The parsed SerialEM log. | Nothing in the images; capture times and drift for the reports. |
| `Histogram.gains.json` | One brightness gain per tile. | Evens out tiles of one section before they are stored. |
| `Histogram.noise.json` | The camera noise of the section. | The step between stored grey levels (`-CrushK` noise sigmas). |
| `Histogram.xml`, `Histogram.png`, `Histogram.cache.json` | The intensity histogram (`-NoCrush` imports only). | The contrast range of `Raw8` tiles. |
| `UndecodableTiles.json` | Tiles whose pixels did not decode. | Which tiles are left out. |
| `ContrastOverrides.txt`, at the top | Per-section contrast for `-NoCrush` imports. Import creates an empty one when there is none. | The contrast range, when you set one. |

A cache is reused when it names the same input files and is not older than them. It is not checked against the
files' contents (see step 1).

## Before you start

- The capture folder in `CAPTURE` and the volume folder in `VOL`, in the build appliance
  ([Run the build appliance](run-the-build-appliance.md)) or a throwaway container.
- A writable folder for the caches, outside the capture, on a disk that is kept as long as the volume is rebuilt
  from this capture (the caches save time, not data: losing them costs one re-measurement).
- Section folder names without spaces. Import renames a section folder whose name has a space (`690 a` to `690_a`)
  in the capture itself, with or without the variable; on a read-only capture it logs a warning and goes on.

## 1. Choose a cache folder for this capture

Use one cache folder per capture:

```bash
export NORNIR_IMPORT_CACHE_PATH=/storage4/ImportCache/MyVolume
```

Nornir puts the caches under it at the capture's full path: a capture at `/cap` gets
`$NORNIR_IMPORT_CACHE_PATH/cap/690/Histogram.noise.json` and so on. (When `TESTINPUTPATH` is set, as in Nornir's
test setup, the path is taken relative to it instead.)

Why one folder per capture: the caches are found by path and file name. When another capture is later seen at the
same path (a different capture mounted at the same place, or a capture replaced in place with its file times kept),
Nornir reuses the first capture's caches. In the test, capture B imported at `/cap` with capture A's cache folder
used capture A's noise for every section (`Crushing section 690: sigma 79.7 counts, step 199` where capture B's own
noise gave `sigma 70.8 counts, step 177`), and every tile it stored differed from a clean import of capture B. The
grey-level steps of that volume are then wrong for its own tissue.

## 2. Copy any contrast overrides into the cache folder

Only for `-NoCrush` imports that use a `ContrastOverrides.txt`. With the variable set, import reads this file from
the cache folder, not from the top of the capture. In the test, a capture with `690 2000 9000 1` in its
`ContrastOverrides.txt` got `MinIntensityCutoff="2000" MaxIntensityCutoff="9000"` without the variable and the
automatic `2525` and `6705` with it. Copy the file to the capture's mirror:

```bash
mkdir -p "$NORNIR_IMPORT_CACHE_PATH$CAPTURE"
cp -p "$CAPTURE/ContrastOverrides.txt" "$NORNIR_IMPORT_CACHE_PATH$CAPTURE/"
```

`FlipList.txt` is still read from the capture.

## 3. Import

Mark the time first, so step 4 can show what changed:

```bash
touch /tmp/before-import
TEMImport "$CAPTURE" "$VOL"
```

For a capture on its own share or disk, mount it read-only as well. A read-only capture imports without the variable
too, but then nothing is cached: the log says, per file, `Could not cache /cap/690/1.idoc.pickle: [Errno 30]
Read-only file system`, and every later import measures the noise and gains again.

## 4. Check that the capture is untouched

```bash
find "$CAPTURE" -newer /tmp/before-import
ls -R "$NORNIR_IMPORT_CACHE_PATH" | head
```

The `find` prints nothing when the import wrote nothing into the capture. The cache folder holds the files of the
table above, for example:

```text
/storage4/ImportCache/MyVolume/cap:
690
691
ContrastOverrides.txt

/storage4/ImportCache/MyVolume/cap/690:
1.idoc.pickle
1.log.pickle
Histogram.gains.json
Histogram.noise.json
```

In the test, the md5 of every capture file was the same before and after three imports.

## 5. Keep the variable for every later import of this capture

Set the same `NORNIR_IMPORT_CACHE_PATH` whenever you import this capture again (added sections, another `-CrushK`):
without it, import goes back to writing into the capture. To keep it for every build session, add it to
`Run/nornir-build/nornir-build.run.env` as `NORNIR_DOCKER_EXTRA_ARGS=-e NORNIR_IMPORT_CACHE_PATH=<folder>` and
rebuild the container, but only when one cache folder per capture is assured (step 1).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `find` in step 4 lists `.pickle` or `Histogram.*.json` files | The variable was not set in the shell that ran `TEMImport`. | Set it, delete the listed files from the capture (only those import wrote: compare with the checksum list), import again. |
| `Could not cache ...: [Errno 30] Read-only file system` | A read-only capture imported without the variable. The import is complete. | Nothing to fix; set the variable next time to keep the caches. |
| `Could not cache ...: [Errno 13] Permission denied` with the variable set | The cache folder is not writable. | Choose a writable folder. |
| A `-NoCrush` section ignores its `ContrastOverrides.txt` line | The variable is set, so the file is read from the cache folder. | Step 2. |
| `Crushing section <n>: sigma ...` is the same as another capture's | A cache folder shared between captures at the same path. | Delete this capture's mirror under the cache folder (or use a new folder) and import into a fresh volume. |
