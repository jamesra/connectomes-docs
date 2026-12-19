---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (StosBruteAll: 'StosBrute: <n> ambiguous pose(s)' logged once, after the pairs that run registered; 'StosBrute failed for pair', 'StosBrute skips', 'pair(s) skipped because an input image could not be made', 'slices produced no refined transform')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py (RemoveMissingTiles: 'not on disk' and 'not readable images'; 'Stage transform is locked, keeping')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py (AssembleTransform: 'Cropping assembled image to volume boundary', a WARNING)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/assemble_tiles.py at release 1.7.37 (any IOError reading a tile is logged as 'Tile does not exist <path>', then 'Convert task failed'; the tile is left out and the assembly goes on)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/assemble_tiles.py and exceptions.py at release 1.7.38 (056b6c3: 'Unable to read tile <path>: <error>', AssembleTileError after the other tiles); nornir-buildmanager tile.py BuildTilePyramids (ba5b535, 6d0937c, 4d2f1a2); nornir-shared images.py IsValidImageOrRaise (c9f5f73)"
  - "nornir: imageregistration 490b5b7 (an unreadable first tile is listed with the others), 07b97ae ('[Errno 21] Is a directory'); buildmanager 8094279 (a folder or 0-byte source fails the level naming it), 6cf4616 (tiles below a remade tile are rebuilt), 81cecad (MissingMaskError names the unfinished Assemble), 4e9becf (Grid32 CreateVikingXML after AssembleStosOverlays#2; TEMBuild builds Quantized level 032)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py at 29ceea6 (_raise_if_every_pose_ambiguous: AlignSections/StosBrute stops with AllBrutePosesAmbiguousError after writing every pair; BruteWeight recorded on the transform)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), 2026-12-07, CPU, a four-section volume from the Nornir tutorial capture: the Registered Assemble with one level-32 tile of 695 cut to half its size, replaced by a folder, and unreadable (mode 000, run as nobody): exit 1 each, the lines quoted, no image saved, exit 0 once the tile was back; BuildTilePyramids with a level-16 source cut to half (deleted, level 32 failed); TEMAlign twice, TEMBuild twice, TEMAlign again, cmp of the three VikingXML files after each run"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/registration.py (_SaveTranslateReport: '<mosaic> needs review: <reason>' through prettyoutput.LogErr and as a warning, NeedsReview='1' on the Translated mosaic, removed when the reasons are gone)"
  - "nornir:nornir-shared/nornir_shared/misc.py (the -Errors.txt handler takes ERROR and above; the session errors log WARNING and above)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.37 (sha256:e1e6cdb1b14a), 2026-12-07, CPU, NORNIR_LOG_ROOT set: a five-section volume (690 to 694, copies of the Nornir tutorial sections 695 and 696 with noise added, each .idoc trimmed to the four tiles present): TEMImport, TEMBuild, TEMAlign, then both scripts twice more unchanged; every -Errors.txt and session errors log read after each run"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.37, 2026-12-07: TEMImport of a capture with one tile deleted and one tile cut to half its size"
  - "Earlier 1.7.37 runs for this site, 2026-12-07 (tee files): 'Tile does not exist' after '[Errno 12] Cannot allocate memory' in a TEMBuild Assemble that exited 0; 'IOError reading dimensions of file' after Mask images were deleted, made again by the same run"
---

(read-the-errors-file)=
# Read the errors file: which ERROR lines are expected

After {term}`TEMImport`, {term}`TEMBuild` and {term}`TEMAlign`, list every line of the volume's errors files and sort each one:
expected, expected only after something you did on purpose, or a fault to fix before anyone traces in the volume.

Where the log files are, and how to read a crash, is in [Read a Nornir build log](read-a-nornir-build-log.md). What
each message means in detail is in [Nornir build log messages](../reference/nornir-build-messages.md). This page is
the triage: which lines a healthy build writes, so that every other line gets your attention.

## What a normal build writes

Measured on the published Nornir image with a five-section volume whose capture was complete:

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
- A shell in the {term}`build appliance` with the volume folder in `VOL` ([Run the build appliance](run-the-build-appliance.md)).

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
| `StosBrute <group>: every one of the <n> pair(s) has an ambiguous pose (weight < 3), so the poses are likely wrong and later stages would refine from them:` then one line per pair `<pair>: angle <a> deg, weight <w>`, then `The .stos files are written. Place a Manual .stos for these pairs in <group folder>/Manual, or rerun AlignSections with other brute settings (-Method, -AngleRange, -Downsample).` | **Fault**: the run exits non-zero. | Every pair the run chose has no clearly best pose, so a refine would start from poses that are probably all wrong; the `.stos` files are written. Pairs without a recorded weight do not count until they are recomputed. | Open the listed pairs' overlays ([Find bad section pairs](find-bad-section-pairs.md)), then place a Manual `.stos` for each ([Correct a registration in Pyre](correct-a-registration-in-pyre.md)) or rerun `AlignSections` with another `-Method`, `-AngleRange` or `-Downsample`. |
| `<path>/Translated_Prune_<...>.mosaic needs review: <reason>` | **Look at it.** | Translate placed a block of tiles that the images do not confirm. If it is out of place, the seams of that block break or double membranes, and a neurite or synapse traced across them lands in the wrong place. | [Read the Translate report's needs-review split and act on it](read-the-translate-reports-needs-review-split-and-act-on-it.md). Only the run that translates the section logs it; the mosaic keeps `NeedsReview="1"` in `VolumeData.xml` until the reason is gone. |
| `<n> of <m> tiles named by the idoc are not on disk in <folder> and will be skipped: <files>` | **Fault**, unless you imported part of a capture on purpose (the Nornir tutorial capture logs `809 of 813`). | The section is built without those tiles: the mosaic has a hole where they were, and nothing can be traced there. | Copy the missing files into the capture folder and import again. [Verify the raw capture against the imported tiles](verify-the-raw-capture-against-the-imported-tiles-before-archiving-it.md) lists them. |
| `<n> of <m> tiles named by the idoc are not readable images in <folder> and will be skipped: <files>` | **Fault.** | A tile file is damaged (in the test, a tile cut to half its size). The mosaic has a hole there. | Replace the file from a good copy and import again. |
| `<n> tiles in <folder> have pixel data that does not decode ...` | **Fault.** | As above, found while reading the pixels. | As above ([Nornir build log messages](../reference/nornir-build-messages.md), Import). |
| `Stage transform is locked, keeping <path>: ...` | **Expected** after you locked that section's `Stage` mosaic; otherwise a fault. | The import's new tile placement was not used. | Nothing, or unlock it ([Lock and unlock a mosaic or section by hand](lock-and-unlock-a-mosaic-or-section.md)). |
| `IOError reading dimensions of file: <path>` | **Expected** once after you deleted that kind of image to free space ([Free disk space inside a volume](free-disk-space-inside-a-volume.md)); the run makes it again. Otherwise a fault. | None, if the same run made the file again. | Check that `<path>` exists after the run. If it does not, see the next line of the log for what failed. |
| `Unable to read tile <path>/TilePyramid/<level>/<n>.png: <reason>`, with `Convert task failed: ...` and `nornir-build stopped on an uncaught exception`; the traceback ends `AssembleTileError: Assemble failed: <n> tile(s) could not be read or warped` and lists each tile | **Fault.** | Assemble read every other tile, then stopped the run (exit 1) without saving that image or recording it, so no section image has a hole. `<reason>` is the real error: `image file is truncated`, `[Errno 13] Permission denied`, `[Errno 12] Cannot allocate memory`, `[Errno 21] Is a directory` (a folder in the tile's place). The next run assembles it again. | Remove the damaged tile or the folder in its place and run the script again: it makes the tile again from the level above ([Repair a missing or damaged pyramid tile](repair-a-missing-or-damaged-pyramid-tile.md)). For `Cannot allocate memory`, run fewer jobs at once instead. |
| `Multiprocess call not successful: <source> -> <tile>`, with `nornir-build stopped on an uncaught exception`; the traceback ends `RuntimeError: BuildTilePyramids: <n> tile(s) of level <level> under <path> could not be built:` and one line per tile: `<source> -> <tile>: <reason>`, `<source>: the source is not a file (a directory)` or `<source>: the source is missing, empty or not a valid image; deleted so a rerun can add it again` | **Fault.** | A shrunk tile level could not be made; the section stops there. A source tile proven damaged or empty (0 bytes) is deleted (`Suspected bad input file to pyramid, deleting the source image`); one that could not be read is kept (`kept, could not be read to check it`); a folder is never deleted. | As above. The next run makes a deleted source tile again, and the coarser tiles built from it. |
| `MissingMaskError: No Assemble mask for <path> at downsample <d>: ...`, ending `Section <n> has no assembled mask at any level, so its Assemble did not finish: ...` (from `TEMAlign`) | **Fault.** | `TEMBuild` stopped at that section's `Assemble` on a tile it could not read, so the section has no images to register. | Remove or fix the tile `TEMBuild` named for that section ([Repair a missing or damaged pyramid tile](repair-a-missing-or-damaged-pyramid-tile.md)), run `TEMBuild`, then `TEMAlign`. |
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
listed on the first run. A re-run of `TEMAlign` leaves `SliceToVolume.VikingXML` as it is. `Grid32.VikingXML` and
`Mosaic.VikingXML` are written before `MosaicToVolume` makes each section's `ChannelToVolume` transforms, so the
`TEMAlign` and the `TEMBuild` after the first `TEMAlign` each rewrite theirs once to add them, by design; later runs
leave them alone. Do not read that change as a fault.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| No errors file for a run | The run had no volume path, or wrote its logs elsewhere. | [Read a Nornir build log](read-a-nornir-build-log.md), Troubleshooting. |
| `uniq -c` shows the same line many times | One line per section or pair. | Read the sections or pairs from the line; each is a separate fault. |
