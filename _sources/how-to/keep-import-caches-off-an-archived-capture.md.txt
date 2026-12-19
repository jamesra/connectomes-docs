---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/serialem_utils.py (get_import_cache_path: the capture folder unless NORNIR_IMPORT_CACHE_PATH is set, then the capture's absolute path mirrored under it, or its path relative to TESTINPUTPATH when that is set; PickleSave makes the folder and logs 'Could not cache <path>: <error>'; PickleSave stores the SHA-256 of the .idoc or .log with the parsed object, and PickleLoad uses a pickle only when that hash matches, else parses again; commit 5118545)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/cache_key.py (commit 5118545: the key of a cache is every input's file name and size, the SHA-256 of the whole .idoc, and an MRC stack's header and extended header; no modification times; the tiles' pixels are not read)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py (ContrastOverrides.txt read from the capture, commit ce6ecb0; Histogram.xml, UndecodableTiles.json under the cache path; FlipList.txt read from the capture)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/mrc.py (MRC imports follow the same cache path; the histogram file is Histogram-<section number>.xml in the cache path of the .mrc's folder, so its caches are Histogram-<n>.gains.json, Histogram-<n>.noise.json, Histogram-<n>.cache.json)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/__init__.py (LoadOrCreateHistogramCutoffs: creates an empty ContrastOverrides.txt when none is found; EROFS and EACCES are logged as a warning)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/shared.py (_gains_cache_path, _noise_cache_path, histogram_cache_sidecar_path: the histogram file's base name plus .gains.json, .noise.json, .cache.json, so Histogram.gains.json beside an .idoc section's Histogram.xml; a cache is reused only when its stored key matches its inputs and no input is newer; a cache without a key is measured again; commit 5118545, checked there on RC2_4Square 691/693: a capture swapped in at the same path matched its clean import)"
  - "nornir:nornir-docker/.env.example (commit c6fa2f1: ContrastOverrides.txt is always read from the capture)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.37 (sha256:e1e6cdb1b14a), 2026-12-07: capture A (sections 690, 691 = copies of the Nornir tutorial sections 695, 696) mounted read-only: TEMImport without the variable, with it, and with it again; md5 of every capture file before and after; capture B (the same two sections swapped) at the same mount point with capture A's cache folder and with its own; -NoCrush imports with a ContrastOverrides.txt in the capture, without and with the variable. The importer code is unchanged in 1.7.38."
---

(keep-import-caches-off-a-capture)=
# Keep import caches off an archived capture

Set `NORNIR_IMPORT_CACHE_PATH` so that {term}`TEMImport` writes its cache files to a folder of your choice and leaves the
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

The `Histogram.*` names above are those of an `.idoc` section. An {term}`MRC` import keeps them for the folder that holds the
`.mrc` file (that folder, or its mirror under the cache folder of step 1), with the section number in the name: `Histogram-<n>.gains.json`, `Histogram-<n>.noise.json`,
`Histogram-<n>.xml`, `Histogram-<n>.png` and `Histogram-<n>.cache.json` (for section 690, `Histogram-690.gains.json`).
| `UndecodableTiles.json` | Tiles whose pixels did not decode. | Which tiles are left out. |

Each cache records the capture it was measured from: the name and size of every input file, the SHA-256 of the
section's `.idoc` (it holds every tile's stage position and time) and, for an MRC stack, its header. Each pickle
records the SHA-256 of the `.idoc` or `.log` it was parsed from. A cache is reused only when that record matches and
no input is newer than the cache; otherwise import measures again and overwrites it. The check reads no tile pixels.
A cache without this record is measured again once, at the next import of its section; the gains come out the same,
so no stored tile changes.

`ContrastOverrides.txt` is not a cache. It holds your per-section contrast for `-NoCrush` imports, and import always
reads it from the top of the capture, with or without the variable. When the capture has none, import writes an
empty one there (only the line `#Section Min Max Gamma`); on a read-only capture it logs
`Warning: Unable to create default histogram cutoff file on read-only filesystem` and goes on.

## Before you start

- The capture folder in `CAPTURE` and the volume folder in `VOL`, in the {term}`build appliance`
  ([Run the build appliance](run-the-build-appliance.md)) or a throwaway container.
- A writable folder for the caches, outside the capture, on a disk that is kept as long as the volume is rebuilt
  from this capture (the caches save time, not data: losing them costs one re-measurement).
- A capture that can be renamed. Import renames a section folder whose own name has a space, replacing each space with an
  underscore (`693 b` becomes `693_b`), and reads from the new name; a read-only capture is imported from where it is.

## 1. Choose a cache folder for this capture

Use one cache folder per capture:

```bash
export NORNIR_IMPORT_CACHE_PATH=/storage4/ImportCache/MyVolume
```

Nornir puts the caches under it at the capture's full path: a capture at `/cap` gets
`$NORNIR_IMPORT_CACHE_PATH/cap/690/Histogram.noise.json` and so on. (When `TESTINPUTPATH` is set, as in Nornir's
test setup, the path is taken relative to it instead.)

Why one folder per capture: the caches are found by path. Another capture seen at the same path (a different capture
mounted at the same place, or a capture replaced in place) never reuses them, because each cache records its own
capture (above); it measures its noise and gains again and overwrites the first capture's caches. Two captures
taking turns at one path then measure again at every import.

`ContrastOverrides.txt` and `FlipList.txt` stay at the top of the capture; nothing needs copying into the cache
folder.

## 2. Import

Mark the time first, so step 3 can show what changed:

```bash
touch /tmp/before-import
TEMImport "$VOL" "$CAPTURE"
```

For a capture on its own share or disk, mount it read-only as well. A read-only capture imports without the variable
too, but then nothing is cached: the log says, per file, `Could not cache /cap/690/1.idoc.pickle: [Errno 30]
Read-only file system`, and every later import measures the noise and gains again.

## 3. Check that the capture is untouched

```bash
find "$CAPTURE" -newer /tmp/before-import
ls -R "$NORNIR_IMPORT_CACHE_PATH" | head
```

The `find` prints nothing when the import wrote nothing into the capture. On a writable capture that had no
`ContrastOverrides.txt`, it prints that file: import wrote the empty one (see above). The cache folder holds the files
of the table above, for example for an `.idoc` capture (an MRC capture shows `Histogram-690.gains.json` and so on
beside the `.mrc` instead):

```text
/storage4/ImportCache/MyVolume/cap:
690
691

/storage4/ImportCache/MyVolume/cap/690:
1.idoc.pickle
1.log.pickle
Histogram.gains.json
Histogram.noise.json
```

In the test, the md5 of every capture file was the same before and after three imports.

## 4. Keep the variable for every later import of this capture

Set the same `NORNIR_IMPORT_CACHE_PATH` whenever you import this capture again (added sections, another `-CrushK`):
without it, import goes back to writing into the capture. To keep it for every build session, add it to
`Run/nornir-build/nornir-build.run.env` as `NORNIR_DOCKER_EXTRA_ARGS=-e NORNIR_IMPORT_CACHE_PATH=<folder>` and
rebuild the container, but only when one cache folder per capture is assured (step 1).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `find` in step 3 lists `.pickle` or `Histogram*.json` files | The variable was not set in the shell that ran `TEMImport`. | Set it, delete the listed files from the capture (only those import wrote: compare with the checksum list), import again. |
| `Could not cache ...: [Errno 30] Read-only file system` | A read-only capture imported without the variable. The import is complete. | Nothing to fix; set the variable next time to keep the caches. |
| `Could not cache ...: [Errno 13] Permission denied` with the variable set | The cache folder is not writable. | Choose a writable folder. |
| `find` in step 3 lists only `ContrastOverrides.txt` | The capture had none, and it is writable: import wrote an empty one at its top. | Nothing to fix: it holds only the header line. To keep the capture byte for byte, mount it read-only for the next import. |
