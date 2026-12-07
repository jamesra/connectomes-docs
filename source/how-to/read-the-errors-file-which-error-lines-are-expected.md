---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (StosBruteAll: 'StosBrute: <n> ambiguous pose(s)' logged once, after the pairs that run registered; 'StosBrute failed for pair', 'StosBrute skips', 'pair(s) skipped because an input image could not be made', 'slices produced no refined transform')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py (RemoveMissingTiles: 'not on disk' and 'not readable images'; 'Stage transform is locked, keeping')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py (AssembleTransform: 'Cropping assembled image to volume boundary', a WARNING)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/assemble_tiles.py (any IOError reading a tile is logged as 'Tile does not exist <path>', then 'Convert task failed'; the tile is left out and the assembly goes on)"
  - "nornir:nornir-shared/nornir_shared/misc.py (the -Errors.txt handler takes ERROR and above; the session errors log WARNING and above)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.37 (sha256:e1e6cdb1b14a), 2026-12-07, CPU, NORNIR_LOG_ROOT set: a five-section volume (690 to 694, copies of the Nornir tutorial sections 695 and 696 with noise added, each .idoc trimmed to the four tiles present): TEMImport, TEMBuild, TEMAlign, then both scripts twice more unchanged; every -Errors.txt and session errors log read after each run"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.37, 2026-12-07: TEMImport of a capture with one tile deleted and one tile cut to half its size"
  - "Earlier 1.7.37 runs for this site, 2026-12-07 (tee files): 'Tile does not exist' after '[Errno 12] Cannot allocate memory' in a TEMBuild Assemble that exited 0; 'IOError reading dimensions of file' after Mask images were deleted, made again by the same run"
---

(read-the-errors-file)=
# Read the errors file: which ERROR lines are expected

After `TEMImport`, `TEMBuild` and `TEMAlign`, list every line of the volume's errors files and sort each one:
expected, expected only after something you did on purpose, or a fault to fix before anyone traces in the volume.

Where the log files are, and how to read a crash, is in [Read a Nornir build log](read-a-nornir-build-log.md). What
each message means in detail is in [Nornir build log messages](../reference/nornir-build-messages.md). This page is
the triage: which lines a healthy build writes, so that every other line gets your attention.

## What a normal build writes

Measured on Nornir 1.7.37 with a five-section volume whose capture was complete:

| Run | Lines in its errors file |
|---|---|
| `TEMImport` | None. |
| `TEMBuild` | None. |
| `TEMAlign`, first run | One `StosBrute: <n> ambiguous pose(s) ...` line, only if a pair was ambiguous. |
| `TEMBuild` and `TEMAlign` again, nothing changed | None, also no `ambiguous pose(s)` line. |

The errors file (`<volume>/logs/log-<session>-Errors.txt`) gets `ERROR` and `CRITICAL` lines only. Each entry is
followed by an empty line, so count lines with `grep`, not `wc -l`.

## Before you start

- The runs have ended; no pipeline is running on the volume ([Watch builds on the dashboard](watch-builds-on-the-dashboard.md)).
- A shell in the build appliance with the volume folder in `VOL` ([Run the build appliance](run-the-build-appliance.md)).

## 1. Find the errors files of your runs

Each `nornir-build` process writes one errors file, named by its start time. Each TEM script is one process:

```bash
ls -lt "$VOL"/logs/*-Errors.txt | head -n 5
```

A file of 0 bytes is a run with no errors. Match the times to your runs: the newest three are the last
`TEMImport`, `TEMBuild` and `TEMAlign` if you ran those three in order.

## 2. List the lines

Every distinct line of the last three runs, with how often it came:

```bash
cat $(ls -t "$VOL"/logs/*-Errors.txt | head -n 3) | grep -E '^(ERROR|CRITICAL)' | cut -c1-250 | sort | uniq -c
```

A crash also puts its traceback in the file, below `nornir-build stopped on an uncaught exception`; the traceback
lines do not start with `ERROR`, so this list shows only that first line.

## 3. Sort each line

Find each line in the table. `<...>` stands for a path, section, pair or number.

| Line | Kind | What it means for the tissue | What to do |
|---|---|---|---|
| `StosBrute: <n> ambiguous pose(s) (weight < 3.0): <pairs>` | **Expected**, but each pair named needs a look. | For each pair, the brute-force search found no clearly best rotation and shift. If it chose wrong, one section is turned or shifted against its neighbour, and a neurite traced across the pair jumps to another cell. | Open each pair's overlay in `$VOL/TEM/StosBrute64/` and `Grid32/` ([Find bad section pairs](find-bad-section-pairs.md), step 2). Write the pairs down now: only the run that registers a pair logs it, so a later run's errors file is empty. |
| `<n> of <m> tiles named by the idoc are not on disk in <folder> and will be skipped: <files>` | **Fault**, unless you imported part of a capture on purpose (the Nornir tutorial capture logs `809 of 813`). | The section is built without those tiles: the mosaic has a hole where they were, and nothing can be traced there. | Copy the missing files into the capture folder and import again. [Verify the raw capture against the imported tiles](verify-the-raw-capture-against-the-imported-tiles-before-archiving-it.md) lists them. |
| `<n> of <m> tiles named by the idoc are not readable images in <folder> and will be skipped: <files>` | **Fault.** | A tile file is damaged (in the test, a tile cut to half its size). The mosaic has a hole there. | Replace the file from a good copy and import again. |
| `<n> tiles in <folder> have pixel data that does not decode ...` | **Fault.** | As above, found while reading the pixels. | As above ([Nornir build log messages](../reference/nornir-build-messages.md), Import). |
| `Stage transform is locked, keeping <path>: ...` | **Expected** after you locked that section's `Stage` mosaic; otherwise a fault. | The import's new tile placement was not used. | Nothing, or unlock it ([Lock and unlock a mosaic or section by hand](lock-and-unlock-a-mosaic-or-section.md)). |
| `IOError reading dimensions of file: <path>` | **Expected** once after you deleted that kind of image to free space ([Free disk space inside a volume](free-disk-space-inside-a-volume.md)); the run makes it again. Otherwise a fault. | None, if the same run made the file again. | Check that `<path>` exists after the run. If it does not, see the next line of the log for what failed. |
| `Tile does not exist <path>/TilePyramid/<level>/<n>.png`, with `Convert task failed: ...` | **Fault.** | Assemble could not read that tile and left it out: the assembled section, or Viking's tiles made from it, has no tissue where the tile belongs. Nornir 1.7.37 goes on and exits with 0. The tile may be there: any read error gives this line, also `[Errno 12] Cannot allocate memory`, which the console shows just above it. | Check that the file exists. If it does, the host ran out of memory: run fewer jobs at once. Then delete the output that was assembled without it, the section's `Tileset` level or `Registered_TEM` images, and run the script again; [Free disk space inside a volume](free-disk-space-inside-a-volume.md) says which run makes each one again. |
| `StosBrute failed for pair <pair>: ...`, `StosBrute skips <pair>: ...`, `StosBrute could not prepare pair ...`, `... pair(s) skipped because an input image could not be made ...` | **Fault.** | That pair has no registration. The section, and every section placed through it, is missing from the volume or placed through another pair. | [Find the sections a failed brute-force registration skipped](find-the-sections-a-failed-brute-force-registration-skipped.md). |
| `<n> of <m> slices produced no refined transform in <group>. ...` | **Fault.** | Those pairs were left out of the group, with the same result as above. | [Nornir build log messages](../reference/nornir-build-messages.md), Section registration. |
| `Mosaic file not found: <path>` | **Fault.** | A section has no mosaic to assemble or register. | A `ChannelToVolume` mosaic is made by `TEMAlign` (its `MosaicToVolume` step); `Prune`, `Translated` and `Grid` by `TEMBuild`; `Stage` by `TEMImport`. Run that script again. |
| `nornir-build stopped on an uncaught exception` | **Fault.** | The run stopped there; the steps after it did not run, so their outputs are old or missing. | [Read a Nornir build log](read-a-nornir-build-log.md), step 5. |
| Any other line | **Fault** until you know otherwise. | | Look it up in [Nornir build log messages](../reference/nornir-build-messages.md). |

## 4. Show only what is left

Leave out the expected line; what remains must each be explained or fixed:

```bash
cat $(ls -t "$VOL"/logs/*-Errors.txt | head -n 3) | grep -E '^(ERROR|CRITICAL)' | grep -v 'ambiguous pose(s)'
```

After a normal build this prints nothing. Fix a fault where the table says, run the script again, and read its new
errors file. A fix that ends in a new `TEMAlign` may register pairs again: read their `ambiguous pose(s)` line too.

## The warnings

Warnings are not in the errors file. With `NORNIR_LOG_ROOT` set (the build appliance sets it), they are in
`$NORNIR_LOG_ROOT/<YYYY-MM-DD>/nornir-session-<session>-errors.log`, and in every run's main log. A normal first
`TEMAlign` wrote these:

| Line | Meaning |
|---|---|
| `StosBrute <pair>: ambiguous pose (weight <w> < 3.0); it may differ between runs or platforms, check it before trusting it` | The same pairs as the `ERROR` line, one by one, with their weight. |
| `Cropping assembled image to volume boundary` | Once per section: Assemble sets each registered section image to the volume's frame, so all sections line up in one image size. Routine. |

## On a re-run

A re-run of an unchanged volume writes empty errors files, so an empty file there says nothing about the pairs
listed on the first run. In Nornir 1.7.37 the first such re-run also rewrites the three `.VikingXML` files, though
nothing changed (a known issue, reported); a second re-run leaves them alone. Do not read that change as a fault.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| The errors file is empty, but the run stopped early | Nornir 1.7.35 or earlier: a crash's traceback goes to the terminal only. | Read your `tee` file ([Read a Nornir build log](read-a-nornir-build-log.md), step 1). |
| No errors file for a run | The run had no volume path, or wrote its logs elsewhere. | [Read a Nornir build log](read-a-nornir-build-log.md), Troubleshooting. |
| `uniq -c` shows the same line many times | One line per section or pair. | Read the sections or pairs from the line; each is a separate fault. |
