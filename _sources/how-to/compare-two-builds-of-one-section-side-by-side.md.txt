---
page-kind: how-to
sources:
  - "nornir:nornir-imageregistration/nornir_imageregistration/mosaic_tileset.py (CreateFromMosaic: image_to_source_space_scale, a missing tile logged as 'Missing tile: <path>' and left out; TargetBoundingBox; TranslateTargetSpace; AssembleImage(FixedRegion, target_space_scale) returns the image and the mask of covered pixels)"
  - "nornir:nornir-pools/nornir_pools/main_guard.py at release 1.7.41 (pools e2162ad: check_main_guard raises MissingMainGuardError before any worker starts when a pool is started from __main__'s unguarded top-level code with the spawn or forkserver start method); nornir-imageregistration 2cf8c37 (assemble_tiles.py docstrings)"
  - "Rehearsal 2026-12-07, the published Nornir image (prod-1.7.41, Python 3.14, start method forkserver), CPU, MQTT off: the script on this page without its last two lines (main() at the top level) on RC2_4Square section 695 built in the same image: MissingMainGuardError as quoted, exit 1 after 6.4 s including imports; the whole script: exit 0, mean difference 0.00 for a build against itself"
  - "nornir:nornir-imageregistration/nornir_imageregistration/tile.py (MappedBoundingBox, Transform)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/spatial/rectangle.py (Rectangle.Union, Center)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/scripts/nornir_assemble.py (each image starts at its own mosaic's corner: TranslateToZeroOrigin)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh (Mosaic -InputFilter Quantized -OutputTransform Grid; Assemble -Filters Quantized -Downsample 16,32; the Quantized tile pyramid)"
  - "Rehearsal 2026-12-07, the published Nornir image (prod-1.7.39; build B also prod-1.7.38), CPU, MQTT off, on copies under a scratch folder: nornir-testdata PlatformRaw/IDOC/RC2_4Square section 695 (four tiles), TEMImport and TEMBuild in each; the script at level 004 on: the 1.7.39 and 1.7.38 Grid mosaics (all 0.0, mean 0.00); Grid against a Mosaic -OutputTransform TrialMesh3 -MeshSize 3 build (above); Grid against Translated_Prune (one tile 33 px); section 695 against 696 (every tile 44-61 px, mean 1.10); the script without the __main__ guard stopped with the multiprocessing RuntimeError"
---

# Compare two builds of one section side by side

Assemble the same {term}`section` from two builds at one {term}`downsample`, in one frame, and see which
{term}`tile`s moved and where the tissue differs, before you take the new build.

Two builds of one capture can place the tiles differently: a rebuild with a newer Nornir, with other `Mosaic`
settings, or a rescued mosaic. Where they differ, a membrane that crosses a seam (the line where two tiles meet)
smoothly in one build can step sideways at it in the other. A tracer who follows a neurite there in the new build may land in a
different profile than in the old one, and annotations made on the old build may no longer sit on their structure.
Comparing the two images by eye is hard because each build's image starts at its own corner. The script below puts
both in one frame and measures the move of every tile.

To check one build's seams on their own, use [Read and tune Grid refine results](read-and-tune-grid-refine-results.md).
To move annotations to a new mosaic, use [Replace a section's mosaic](replace-a-section-mosaic.md).

## Before you start

- A shell in the {term}`build appliance` ([Build a volume](build-a-volume.md)) that sees both volume folders, here in `A`
  (the build in use) and `B` (the new build). Both have run `TEMBuild` for the section. Use copies, or a volume no
  pipeline is running on; the script only reads.
- The section in `S`, and each build's channel folder:

  ```bash
  S=695
  TA="$A/TEM/$(printf %04d $S)/TEM"
  TB="$B/TEM/$(printf %04d $S)/TEM"
  ```

## 1. Choose the mosaics and the downsample

Each section's channel folder holds one `.mosaic` file per stage; `Grid_*.mosaic` is the one Viking, registration
and Assemble use ([How a volume folder is organised](../explanation/nornir-volume-structure.md)):

```bash
ls "$TA"/Grid_*.mosaic "$TB"/Grid_*.mosaic
ls "$TA/Quantized/TilePyramid" "$TB/Quantized/TilePyramid"
```

Pick a level both tile pyramids have; {term}`TEMBuild` makes `001`, `004`, `016` and `032`. Level 4 shows membranes and
vesicles. On a large section, start at 16 to find where the builds differ, then look closer at 4. A section imported
with `-NoCrush` has `Raw8` in place of `Quantized`.

## 2. Assemble, align and diff

Save this as `compare_builds.py` in the appliance:

% check: skip needs two built volumes in the build appliance
```python
"""Compare two builds of one section: how far each tile moved, and the two assembled images side by side and diffed.

Usage: python3 compare_builds.py <A .mosaic> <A tile folder> <B .mosaic> <B tile folder> <downsample> <output folder>
The tile folders hold the tiles at <downsample>, e.g. .../Quantized/TilePyramid/004 for 4. Writes A.png, B.png,
side_by_side.png and diff.png into the output folder. Changes nothing in either volume.
"""
import os
import sys

import numpy as np
import nornir_imageregistration as nir
from nornir_imageregistration import mosaic_tileset


def tile_centres(tileset):
    """Where each tile's centre lands in the section, in full-resolution pixels (Y, X)."""
    return {n: t.Transform.Transform(np.array([t.MappedBoundingBox.Center]))[0] for n, t in tileset.items()}


def main():
    a_mosaic, a_tiles, b_mosaic, b_tiles, ds, out = sys.argv[1:7]
    ds = int(ds)
    os.makedirs(out, exist_ok=True)
    a = mosaic_tileset.CreateFromMosaic(a_mosaic, a_tiles, image_to_source_space_scale=ds)
    b = mosaic_tileset.CreateFromMosaic(b_mosaic, b_tiles, image_to_source_space_scale=ds)

    ca, cb = tile_centres(a), tile_centres(b)
    common = sorted(set(ca) & set(cb))
    if not common:
        sys.exit("The two mosaics share no tile; they are not builds of the same capture")
    # The builds can put the whole section at another origin: take out the median shift first.
    frame = np.median([cb[n] - ca[n] for n in common], axis=0)
    b.TranslateTargetSpace(-frame)
    moved = {n: cb[n] - frame - ca[n] for n in common}
    print(f"Tiles in both builds: {len(common)}; in one only: {', '.join(map(str, sorted(set(ca) ^ set(cb)))) or 'none'}")
    print(f"Whole-section shift of B against A (Y, X): {frame[0]:.1f}, {frame[1]:.1f} px")
    print("Tile  moved in B (px)  (Y, X)")
    for n in sorted(common, key=lambda n: -np.linalg.norm(moved[n])):
        print(f"{n:>4}  {np.linalg.norm(moved[n]):8.1f}  ({moved[n][0]:.1f}, {moved[n][1]:.1f})")

    # Assemble both over one region, so a pixel of A.png and the same pixel of B.png are the same place.
    region = nir.Rectangle.Union(a.TargetBoundingBox, b.TargetBoundingBox)
    images = []
    for name, tileset in (('A', a), ('B', b)):
        image, covered = tileset.AssembleImage(FixedRegion=region, target_space_scale=1.0 / ds)
        image, covered = np.asarray(image, dtype=float), np.asarray(covered, dtype=bool)
        nir.SaveImage(os.path.join(out, f"{name}.png"), image, bpp=8)
        images.append((image, covered))
    (ia, ma), (ib, mb) = images
    both = ma & mb
    # Scale each to mean 0 and spread 1 where both have tissue, so a contrast change does not look like a move.
    za = (ia - ia[both].mean()) / ia[both].std()
    zb = (ib - ib[both].mean()) / ib[both].std()
    diff = np.where(both, np.abs(za - zb), 0)
    nir.SaveImage(os.path.join(out, "diff.png"), np.clip(diff / 4, 0, 1), bpp=8)
    nir.SaveImage(os.path.join(out, "side_by_side.png"), np.hstack([ia, np.ones((ia.shape[0], 8)), ib]), bpp=8)
    print(f"Mean difference where both have tissue: {diff[both].mean():.2f} "
          f"(0 = identical; about 1.1 for two unrelated images)")


if __name__ == "__main__":  # Assemble starts worker processes, which import this file again
    main()
```

Run it, with the output folder outside both volumes:

```bash
python3 compare_builds.py "$TA"/Grid_*.mosaic "$TA/Quantized/TilePyramid/004" "$TB"/Grid_*.mosaic "$TB/Quantized/TilePyramid/004" 4 /tmp/compare-$S
```

It writes into the output folder:

| File | What it holds |
|---|---|
| `A.png`, `B.png` | The section from each build, over the same region, so the same pixel is the same place. The images hold stored codes and look dark; stretch the contrast in your viewer. |
| `side_by_side.png` | `A.png` and `B.png` next to each other. |
| `diff.png` | How much the two differ at each pixel, after each was scaled to the same mean and spread: black where they agree, white where they differ by four standard deviations or more. |

## 3. Read the result

On the test section (four tiles), build A with the default grid refine and build B refined with `-MeshSize 3`
(three grid points per tile side, too few):

```text
Tiles in both builds: 4; in one only: none
Whole-section shift of B against A (Y, X): -4.4, 0.0 px
Tile  moved in B (px)  (Y, X)
   0       4.5  (3.9, 2.3)
 397       4.3  (-4.3, -0.5)
  15       2.2  (-2.2, 0.1)
 398       2.2  (2.2, -0.1)
Mean difference where both have tissue: 0.53 (0 = identical; about 1.1 for two unrelated images)
```

The same section built by two releases of the published Nornir image printed 0.0 for every tile and a mean
difference of 0.00: the builds were the same.

| Output | What it says |
|---|---|
| `Tiles in both builds` / `in one only` | Tiles one build kept and the other dropped (a changed prune cutoff, or a missing tile file). A tile in one build only leaves a hole or tissue the other build does not have. |
| `Whole-section shift` | How far build B put the section as a whole. It does not change any tissue, and the script takes it out before comparing. Annotations made on build A are off by this much if B replaces A without a remap. |
| `moved in B` | For each tile, how far its centre moved in B, once the whole-section shift is out, largest first. In full-resolution pixels: on RC1, 1 px is 2.18 nm. |
| `Mean difference` | One number for the whole section; use it to rank sections, not to judge one. |

Then look at `diff.png` next to `A.png` and `B.png` (stretch their contrast):

- **Black:** the builds put the tissue in the same place there.
- **Membrane outlines show, inside an area bounded by straight lines:** the lines are seams, and inside them one build
  placed the tissue a few pixels differently from the other. The brighter the outlines, the larger the move; the
  tiles there are near the top of the `moved in B` list.
- **A membrane that steps at a seam in one image and crosses it smoothly in the other:** the smooth build is the
  better one at that seam. Check every seam inside a bright area this way; a step of a few pixels across a thin
  process can join it to its neighbour.
- **One tile much brighter than the rest, and far ahead in `moved in B` (tens of pixels):** Translate placed that
  tile differently. On the test section, the Translate mosaic against the Grid mosaic moved one tile 33 px. If one
  build has the tile out of place, fix that build with [manual offsets](fix-tile-placement-with-manual-offsets.md).
- **Bright everywhere, every tile moved tens of pixels, mean difference near 1.1:** the images are of different
  tissue. Tile file names repeat from section to section, so the script cannot tell; check `S`, `TA` and `TB`.

<!-- media wanted: RC2 test section 695 at downsample 4: A.png (default grid refine) and diff.png against the -MeshSize 3 build, side by side, contrast stretched, with the seams marked. -->

Compare a move with the size of what is traced there: on RC1, 100 px is about 0.2 µm, the width of a thin process.
A tile that moved that far carries annotations that must be moved before B replaces A ([Replace a section's mosaic](replace-a-section-mosaic.md)).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `The two mosaics share no tile; they are not builds of the same capture` | The two `.mosaic` files name different tile files. | Check `S`, `TA` and `TB`. |
| ``MissingMainGuardError: A process pool was started from the top-level code of <script> (line <n>). With the "forkserver" start method (Windows, macOS, and Linux since Python 3.14) every worker re-runs that code and would start the pool again, so the workers die and the pool never finishes. Put the script's top-level code under `if __name__ == "__main__":`.`` a few seconds after the start (`"spawn"` on Windows and macOS), exit code 1 | The script was saved without its last two lines: assembling starts worker processes, which load the script again. The build appliance's Python starts workers this way too. The script stops before any worker starts. | Save the whole script, including `if __name__ == "__main__":`. |
| `Missing tile: <path>` in the output | The tile folder lacks a tile the mosaic names: the wrong level or filter, or a damaged pyramid. | Use a level both pyramids have (step 1); [Repair a missing or damaged pyramid tile](repair-a-missing-or-damaged-pyramid-tile.md). |
| `ls: cannot access '.../Grid_*.mosaic'` | The section was not built with `TEMBuild` in that volume, or the path is wrong. | Run `TEMBuild` on the copy, or fix `A` and `B`. |
