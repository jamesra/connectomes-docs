---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py (BuildTilePyramids: a level is built from the level above; a failed shrink removes its output tile, deletes the source only when IsValidImageOrRaise proves it damaged ('Suspected bad input file to pyramid, deleting the source image'), and raises 'BuildTilePyramids: <n> tile(s) of level <level> under <path> could not be built'; a level whose tile count equals NumberOfTiles and the source's count is skipped after checking one sample tile, so a damaged tile in a full level is not found by it; the readers' level check: 'Tile pyramid level <path> has <found> of <expected> tiles; building it from the existing levels'; commit 6cf4616: tiles a call writes into a level are rebuilt in the next coarser level and on into the existing coarser levels, and a first level with fewer tiles than NumberOfTiles is built from the next finer one, logging '<level> has <n> of <m> tiles; building it from level <d>'; commit 8094279: a source that is a folder ('the source is not a file (a directory)') fails the level naming it, a folder in an output tile's place adds '(the output is a directory)', and the folder is never deleted; commit e0a7715 with nornir-shared 039fd96: an empty source is no longer stat'ed first, its shrink fails and IsValidImageOrRaise proves it corrupt, so it is deleted and named '<source>: the source is missing, empty or not a valid image; deleted so a rerun can add it again')"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh (commit 4e9becf: BuildTilePyramids -Downsample 32 before CreateVikingXML)"
  - "nornir:nornir-imageregistration commits 490b5b7 (an unreadable first tile is listed by AssembleTileError with the others) and 07b97ae (LoadImage raises '[Errno 21] Is a directory' for a folder in a tile's place)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (commit 81cecad: MissingMaskError adds 'Section <n> has no assembled mask at any level, so its Assemble did not finish: ...' when the Mask filter has no image at any level)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (BuildTilePyramids pipeline: -Sections, -Channels, -Filters, -Downsample; TEMBuild Assemble reads -Downsample 16,32)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh, TEMAlign.sh (Assemble at 16 and 32 in TEMBuild; Assemble of the Registered channel at 32 in TEMAlign)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/assemble_tiles.py, exceptions.py ('Unable to read tile <path>: <reason>', AssembleTileError 'Assemble failed: <n> tile(s) could not be read or warped')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/exceptions.py (MissingMaskError)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), 2026-12-07, CPU, Docker named volume: a two-section volume (RC2 sections 695 and 696 from nornir-testdata RC2_4Square, four tiles each) built with TEMImport, TEMBuild, TEMAlign and kept as the good copy. On fresh copies: (A) level-16 tile 015.png of 695 cut to half its size, TEMBuild; (B) the same plus level-32 015.png deleted, BuildTilePyramids -Downsample 16,32 (source deleted, exit 1), TEMBuild, TEMAlign. Each repaired by hand with BuildTilePyramids, as in the section for older images (also with -Downsample 4,16,32); md5 of every level-16 and level-32 tile, the Leveled section images, Grid16 and SliceToVolume1 .stos compared with the good copy; the errors files of every run read"
---

(repair-a-pyramid-tile)=
# Repair a missing or damaged pyramid tile

Find a tile pyramid level that lacks a tile or holds a tile that cannot be read, and make it again from the level
above, so that `Assemble` and registration see the whole section.

Each section's tile pyramid (`TEM/<section>/TEM/<filter>/TilePyramid/`) holds the imported tiles in level `001` and
shrunk copies of them in `004`, `016` and `032`. `Prune` and `Mosaic` read level 4; `Assemble` reads levels 16 and
32 to make the section images that registration, the reports and the registered volume are built from; the
`Mosaic.VikingXML` names every level. A level with a hole is a square of the section without tissue. `Assemble`
stops at such a tile instead of drawing the hole, so no wrong image reaches the volume, but the
build cannot go on until the level is whole.

How it happens:

- A tile file is damaged on disk (a full disk, a copy that stopped, a storage fault). `Assemble` stops with
  `Unable to read tile <path>: image file is truncated`, listing every tile it could not read.
- A folder is in a tile's place. `Assemble` says `[Errno 21] Is a directory`; `BuildTilePyramids` stops naming the
  tile: `the source is not a file (a directory)`.
- A tile file is empty (0 bytes). `BuildTilePyramids` cannot shrink it, deletes it as corrupt and stops
  (`the source is missing, empty or not a valid image; deleted so a rerun can add it again`).
- `BuildTilePyramids` finds that a level-16 tile is damaged while it shrinks it to level 32, deletes it and stops
  (`Suspected bad input file to pyramid, deleting the source image`). The next `TEMBuild` makes the level-16 tile
  again from level 4, and the level-32 tile from it.

The repair is the same each time: remove what is bad and run the scripts again. They make every missing tile from
the level above, and every coarser tile made from it.

A missing or damaged tile in level `001` is a different problem: those are the imported tiles, and nothing in the
volume can make them again. See [Verify the raw capture against the imported tiles](verify-the-raw-capture-against-the-imported-tiles-before-archiving-it.md)
and import the section again from the capture.

## Before you start

- The runs have ended; no pipeline is running on the volume ([Watch builds on the dashboard](watch-builds-on-the-dashboard.md)).
- A shell in the build appliance with the volume folder in `VOL` ([Run the build appliance](run-the-build-appliance.md)).
- On an annotated volume, a backup of the section first ([Back up and restore one section](back-up-and-restore-a-section.md)):
  step 4 may register the section's pairs again (see there).

## 1. Save the two checks

% check: skip-inline scripts the reader saves from this page
Save these next to the volume as `find-short-levels.sh` and `check-pyramid-tiles.py`. The first lists every level
with fewer tiles than level `001` and names the missing tiles; the second reads every tile of the levels coarser than
`001` and names the ones that cannot be read:

% check: skip a helper script the reader saves
```bash
#!/bin/bash
# find-short-levels.sh VOL : every tile pyramid level with fewer tiles than its level 001, and the missing names
VOL=$1
for p in "$VOL"/TEM/*/TEM/*/TilePyramid; do
  [ -d "$p/001" ] || continue
  for l in "$p"/[0-9][0-9][0-9]; do
    [ "$l" = "$p/001" ] && continue
    missing=$(comm -23 <(ls "$p/001" | grep -v '^temp' | grep '\.png$') <(ls "$l" | grep -v '^temp' | grep '\.png$'))
    [ -n "$missing" ] && echo "$l is missing: $(echo $missing)"
  done
done
```

% check: skip a helper script the reader saves; it needs a volume
```python
# check-pyramid-tiles.py VOL : read every tile of every pyramid level coarser than 001; print the ones that fail
import glob, sys
from PIL import Image
bad = 0
for f in sorted(glob.glob(f"{sys.argv[1]}/TEM/*/TEM/*/TilePyramid/[0-9][0-9][0-9]/*.png")):
    if f.split("/")[-2] == "001":
        continue
    try:
        with Image.open(f) as im:
            im.load()
    except Exception as e:
        bad += 1
        print(f"{f}: {e}")
print(f"{bad} unreadable tile(s)")
```

The coarse levels are small (level 16 holds 1/256 of the pixels of level 1), so reading all of them takes far less
time than a build step.

## 2. Find the short or damaged levels

% check: skip uses the scripts saved in step 1
```bash
bash find-short-levels.sh "$VOL"
python3 check-pyramid-tiles.py "$VOL"
```

After a damaged level-16 tile, the test (a volume at `/w/vol`) printed:

```text
/w/vol/TEM/0695/TEM/Quantized/TilePyramid/016/015.png: image file is truncated
1 unreadable tile(s)
```

A folder in a tile's place is listed as unreadable with `[Errno 21] Is a directory`.

Nothing listed and `0 unreadable tile(s)`: every level is whole; the fault is elsewhere
([Read the errors file](read-the-errors-file-which-error-lines-are-expected.md)).

## 3. Remove the bad tiles

Remove each tile that step 2 or the error message named, in a level coarser than `001` only: a damaged file, an empty
(0 byte) file, or a folder in a tile's place. `BuildTilePyramids` has already deleted a source it proved damaged or empty,
so only a folder, or a file that step 2 found, is left to remove. Each is a shrunk copy, and the next run makes it again from the level
above:

```bash
rm "$VOL/TEM/0695/TEM/Quantized/TilePyramid/016/015.png"
```

For a folder, `rm -r` that folder. A missing tile needs nothing here. Don't delete a whole level of a large section:
the next run would then shrink every tile of it again.

## 4. Run the scripts again

```bash
TEMBuild "$VOL"
TEMAlign "$VOL"
```

`TEMBuild` makes each missing tile from the level above (the log says `... has 3 of 4 tiles; building it from ...`),
rebuilds the tiles made from it in every coarser level, and assembles the section again from the whole levels. `TEMAlign` refines the section's pairs again and
rebuilds what follows from them. In the test, every repaired tile, the section images at levels 16 and 32 and the
`Grid16` and `SliceToVolume1` transforms came out byte for byte the same as before the damage: a shrunk tile made
again from the same tile above is the same image, so the registration had nothing new to see. The VikingXML files
change only as on any re-run ([Read the errors file](read-the-errors-file-which-error-lines-are-expected.md), On a
re-run).

## 5. Check the result

- Step 2 prints nothing and `0 unreadable tile(s)`.
- The errors files of the two runs hold no new line ([Read the errors file](read-the-errors-file-which-error-lines-are-expected.md), step 4).
- On an annotated volume, the section's pairs are unchanged: compare the section's `.stos` files in `TEM/Grid16` and
  `TEM/SliceToVolume1` with the backup (`md5sum`). If one changed, follow
  [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md) before
  annotators open the volume.

## On a volume built with an image older than 1.7.39

There, a run does not rebuild the coarser tiles made from a remade tile, and a folder or empty file in a tile's place
can leave a level short without an error. Repair by hand:

1. Remove the folder or 0-byte file at the bad tile's path (step 3).
2. Delete the `TilePyramid/<level>` folders from the damaged level down to the coarsest, for example `016` and `032`.
3. Make them again, then run the scripts (step 4):

   ```bash
   nornir-build "$VOL" BuildTilePyramids -Channels TEM -Filters Quantized -Downsample 16,32 -Sections 695
   ```

   Give `-Downsample` with the levels you deleted (its default runs from 1 to 256), or run `TEMBuild` instead.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `Unable to read tile <path>/TilePyramid/016/015.png: image file is truncated`, and the traceback ends `AssembleTileError: Assemble failed: 1 tile(s) could not be read or warped` | A damaged tile in a level that `Assemble` reads. | Steps 2 to 4. |
| `Unable to read tile <path>: [Errno 21] Is a directory: <path>` in the `AssembleTileError` list | A folder is in the tile's place. | `rm -r` the folder (step 3), then step 4. |
| `RuntimeError: BuildTilePyramids: <n> tile(s) of level <level> under <path> could not be built:` with `<source>: the source is not a file (a directory)` or `<source> -> <tile>: ... (the output is a directory)` | A folder in a tile's place. Nornir never deletes a folder. | Remove it (step 3), then step 4. |
| The same `RuntimeError`, with `<source>: the source is missing, empty or not a valid image; deleted so a rerun can add it again` | The source tile was empty (0 bytes) or damaged, and is now deleted. | Step 4: `TEMBuild` makes the level-16 tile and the level-32 tile from it. |
| `*** Suspected bad input file to pyramid, deleting the source image.`, then `RuntimeError: BuildTilePyramids: 1 tile(s) of level 032 under <path> could not be built:` and `<path>/016/015.png -> <path>/032/015.png: image file is truncated` | The level-16 tile was damaged and was deleted. | Step 4: `TEMBuild` makes the level-16 tile and the level-32 tile from it. |
| `<source>: kept, could not be read to check it: [Errno 12] Cannot allocate memory` | The tile was not proven damaged; the host ran out of memory. | Nothing to delete. [Size a build host's memory and concurrency](size-a-build-hosts-memory-and-concurrency.md), then run the script again. |
| `MissingMaskError: No Assemble mask for <path>/Leveled at downsample 16: ...`, ending `Section <n> has no assembled mask at any level, so its Assemble did not finish: TEMBuild stops a section at Assemble when a tile cannot be read. Fix or remove the tile TEMBuild named for section <n>, re-run TEMBuild, then TEMAlign`, from `TEMAlign` | `TEMBuild` stopped at the section's `Assemble` on a tile it could not read. | Find the tile in the `TEMBuild` log, remove it (step 3), run `TEMBuild` to the end, then `TEMAlign`. |
| `<path>/032 has 3 of 4 tiles; building it from level 16`, or `Tile pyramid level <path>/032 has 3 of 4 tiles; building it from the existing levels`, in a `TEMBuild` or `TEMAlign` log | A run found a short level when it needed it, and made the missing tiles itself. | Nothing; check with step 2 after the run. |
| Step 2 lists level `001` | Imported tiles are missing or damaged. | Import the section again from the capture ([Verify the raw capture](verify-the-raw-capture-against-the-imported-tiles-before-archiving-it.md)). |
