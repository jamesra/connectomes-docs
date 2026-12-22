---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (Mosaic: -RegistrationDownsample 4, -OutputTransform Grid, -RefineIterations 10, -Threshold 0.25, -CellArea 128, -MeshSize 8, passed to GridTransform as it, Threshold, Cell, MeshWidth and MeshHeight; RemoveTransform -Transform is a regular expression, -IgnoreLock; SetMosaicLock -Transforms)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/registration.py (GridTransform: output file named from the settings, e.g. Grid_Cel128_Mes8_Mes8_Thr0.25_it10_sp4.mosaic; 'Skipping mosaic grid refine; <reason>: <path>'; 'Skipping locked transform <path>'; 4001a09: prettyoutput.Log 'Section <n>: RefineGridMosaic completed <n> pass(es), converged=<bool>, last mean displacement=<g>, max=<g>: <mosaic path>')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py and config/Pipelines.xml (271677b: RequireMatch FullMatch for SetMosaicLock, SetTransformLock, RemoveTransform, ForceUpdateInputTransform)"
  - "Rehearsal 2026-12-07, image ghcr.io/jamesra/nornir:prod-1.7.40, CPU, MQTT off, RC2_4Square sections 695 and 696: TEMImport, TEMBuild (the two log lines in step 1); nornir-build Mosaic -OutputTransform TrialCell512 -CellArea 512 without -debug (the line on the console, not in the log file); SetMosaicLock -Transforms Grid locked Grid only, not TrialCell512 or GridTrial"
  - "nornir:nornir-imageregistration/nornir_imageregistration/local_distortion_correction.py (_refine_tileset: per pass, a phase-correlation shift at every grid point against each overlapping neighbour, median filter, gap fill and blur, then added to the grid; the pass's mean of |sx| and |sy| over every grid point in full-resolution pixels; converged when that mean is at or below the threshold; stops early when a pass does not lower it; the max is reported only; MosaicRefinementDiagnostics; _resolve_mesh_shape_and_cell_size)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/assemble_tiles.py (TilesToImage: the mask is True where a tile covers the pixel)"
  - "nornir:nornir-imageregistration/pyproject.toml (nornir-assemble) and nornir_imageregistration/scripts/nornir_assemble.py (-input, -output, -scale, -tilepath)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh (Mosaic -InputFilter Quantized -RegistrationDownsample 4 -InputTransform Prune -OutputTransform Grid; nornir-build runs with -debug)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/build.py (-debug)"
  - "Rehearsal 2026-12-07, image ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), CPU, MQTT off, on copies under a scratch folder: nornir-testdata PlatformRaw/IDOC/RC2_4Square sections 695 and 696 (four tiles each), TEMImport and TEMBuild; nornir-build -debug Mosaic -Sections 695 into trial transforms with -RefineIterations 1, -CellArea 32, -CellArea 512, -MeshSize 3, -Threshold 4; the seam script below on the Translated, Grid and trial mosaics; nornir-assemble of the Grid and -MeshSize 3 mosaics at downsample 4, the seams compared by eye; trial transforms in Mosaic.VikingXML after CreateVikingXML, gone after RemoveTransform and CreateVikingXML; Mosaic -OutputTransform Grid with -CellArea 512 after RemoveTransform, with and without SetMosaicLock, then TEMBuild"
---

# Read and tune Grid refine results

Read what a section's grid refine reported, check its seams for membranes that break or step, and try other refine
settings on that section without changing the volume.

`Mosaic` places a section's {term}`tile`s in two steps ([What the Nornir TEM pipeline does to the
images](../explanation/nornir-tem-pipeline.md), Mosaic). Translate moves each tile as a whole. Grid refine then lays
a {term}`grid` of points over each tile and moves each point on its own, so that the tissue in the overlap of two
tiles lines up everywhere, not only on average. Its result is the section's `Grid` {term}`mosaic`, which Assemble,
Viking and registration use. Where grid refine goes wrong, the seam between two tiles cuts through the tissue: a
membrane breaks or steps sideways, a vesicle cloud shows twice. A tracer who follows a thin neurite across the seam
can land in the wrong profile, and a synapse on the seam can be cut in two.

Placement errors of whole tiles are Translate's: [Read the Translate report's needs-review split and act on
it](read-the-translate-reports-needs-review-split-and-act-on-it.md). Check those first; grid refine starts from
Translate's layout and corrects a few pixels, not a misplaced tile.

## Before you start

- A shell in the {term}`build appliance` with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md).
  {term}`TEMBuild` has run.
- The section to check in `S` and its folder in `T`:

  ```bash
  S=695
  T="$VOL/TEM/$(printf %04d $S)/TEM"
  ```

- **Annotated volume:** read [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md)
  first. The steps below only add and remove trial mosaics; they do not change the section's `Grid`.

## 1. Read what grid refine reported

Grid refine writes one line per section, naming the section and the mosaic it wrote, to the log of the run that
refined it:

```bash
grep -h 'RefineGridMosaic completed' "$VOL"/logs/log-*.txt
```

```text
INFO - root - Section 695: RefineGridMosaic completed 6 pass(es), converged=True, last mean displacement=0.190456, max=6.00025: /data/volume/TEM/0695/TEM/Grid_Cel128_Mes8_Mes8_Thr0.25_it10_sp4.mosaic
INFO - root - Section 696: RefineGridMosaic completed 5 pass(es), converged=True, last mean displacement=0.188827, max=2.79364: /data/volume/TEM/0696/TEM/Grid_Cel128_Mes8_Mes8_Thr0.25_it10_sp4.mosaic
```

A run that did not refine a section (nothing changed) logs `Skipping mosaic grid refine; existing output matches
input transform: <path>` instead, so look in the log of the run that built the section. A `nornir-build Mosaic` you
run yourself prints the line on the console; its log file has it only with `-debug` before the pipeline name.
`TEMBuild` always passes `-debug`.

In each pass, every grid point is moved by the offset measured against each overlapping neighbour. The numbers are
in full-resolution pixels:

| Field | What it says |
|---|---|
| `pass(es)` | How many passes ran, at most `-RefineIterations` (10). |
| `converged=True` | The mean move of the last pass was at or below `-Threshold` (0.25 px): the grid had settled. |
| `converged=False` with fewer passes than the limit | A pass did not lower the mean move, and refine stopped there. |
| `converged=False` after all passes | The grid was still moving when the passes ran out. |
| `last mean displacement` | The mean move of the last pass. |
| `max` | The largest move of a single grid point in the last pass. One point in a blank or repetitive patch can move far; it is reported only. |

`converged=True` says the grid stopped moving, not that the seams are right: in the rehearsal, a `-Threshold` of 4
converged after two passes with seams far worse than the default. Every section with `converged=False`, or a `max`
of tens of pixels, needs step 2.

## 2. Look at the seams

Assemble the section from its `Grid` mosaic at downsample 4, and from Translate's mosaic for comparison:

```bash
nornir-assemble -input "$T"/Grid_*.mosaic -output /tmp/grid.png -scale 0.25 -tilepath "$T/Quantized/TilePyramid/004"
nornir-assemble -input "$T"/Translated_Prune_*.mosaic -output /tmp/translated.png -scale 0.25 -tilepath "$T/Quantized/TilePyramid/004"
```

Each command also writes a `_mask.png` beside its image. The images hold stored codes, which look dark; stretch the
contrast in your viewer. The same seams can be checked in
Viking at the section's full resolution. Follow each straight line where two tiles meet:

- **Good:** membranes cross the seam without a kink; you cannot tell where the seam is.
- **Bad refine:** a straight line along which membranes break, step sideways or bend, by an amount that changes along
  the line. In the rehearsal, `-MeshSize 3` (three grid points per tile side) left steps of several pixels along the
  vertical seam that the default settings removed.
- **Bad Translate:** the same step all along the seam, also in `translated.png`. That is a whole tile out of place:
  fix it with [manual offsets](fix-tile-placement-with-manual-offsets.md).

<!-- media wanted: the centre of one RC2 test section (695) at downsample 4, assembled from the default Grid mosaic and from a -MeshSize 3 trial, side by side, contrast stretched, with an arrow at the vertical seam where membranes step in the trial. -->

## 3. Score the seams

To compare mosaics by number, score the overlap of every pair of side-by-side tiles where a mosaic puts them: the
normalized cross-correlation (NCC) of their pixels, near 1 when the tissue continues across the seam. Save this as
`seam_score.py` in the appliance:

% check: skip needs a built volume in the build appliance
```python
"""Score each seam of one section's mosaic: the NCC of every pair of overlapping tiles where the mosaic puts them."""
import itertools
import sys

import numpy as np
import nornir_imageregistration as nir
from nornir_imageregistration import mosaic_tileset

mosaic_file, tile_folder = sys.argv[1], sys.argv[2]
DS = 4  # the tile level in tile_folder
mosaic = nir.Mosaic.LoadFromMosaicFile(mosaic_file)
box = mosaic_tileset.CreateFromMosaic(mosaic, tile_folder, image_to_source_space_scale=DS).TargetBoundingBox
warped = {}
for name, transform in mosaic.ImageToTransform.items():
    one = mosaic_tileset.CreateFromMosaic(nir.Mosaic({name: transform}), tile_folder, image_to_source_space_scale=DS)
    image, covered = one.AssembleImage(FixedRegion=box, target_space_scale=1.0 / DS)
    warped[name] = (np.asarray(image, dtype=float), np.asarray(covered, dtype=bool))
for a, b in itertools.combinations(sorted(warped), 2):
    both = warped[a][1] & warped[b][1]
    if both.sum() < 0.05 * warped[a][1].sum():
        continue  # tiles that touch only at a corner
    u = warped[a][0][both] - warped[a][0][both].mean()
    v = warped[b][0][both] - warped[b][0][both].mean()
    print(f"{a} {b}  NCC {(u * v).sum() / np.sqrt((u * u).sum() * (v * v).sum()):.2f}")
```

Run it on Translate's and on the `Grid` mosaic:

```bash
python3 seam_score.py "$T"/Translated_Prune_*.mosaic "$T/Quantized/TilePyramid/004"
python3 seam_score.py "$T"/Grid_*.mosaic "$T/Quantized/TilePyramid/004"
```

Each line is a pair of tiles and its score, for example `000.png 015.png  NCC 0.89`. Grid refine should raise every pair's score above Translate's. A pair
whose score falls after refine is a seam that refine made worse; look at it as in step 2.

## 4. Try other settings on one section

Refine the section again into a trial mosaic with a name of its own, here `TrialCell512`. `-Transform` and
`-Transforms` (`RemoveTransform`, `SetMosaicLock`) are regular expressions matched against the whole name: `Grid`
selects the section's `Grid` and not a trial named `GridTrial`; `Grid.*` selects both.

```bash
nornir-build -debug Mosaic "$VOL" -Sections $S -Channels TEM -InputFilter Quantized -InputTransform Prune -OutputTransform TrialCell512 -CellArea 512
```

Translate's mosaic is reused unchanged, so the trial starts from the same layout as `Grid`. The trial's file name holds its
settings (`TrialCell512_Cel512_Mes8_Mes8_Thr0.25_it10_sp4.mosaic`). Read its log line (step 1, in the newest log) and
score it (step 3).

| Option | Default | What it changes |
|---|---|---|
| `-CellArea` | 128 | Size of the patch, in pixels of the downsample-4 tiles, matched around each grid point. Small patches match noise in low-texture tissue. |
| `-MeshSize` | 8 | Grid points along each side of a tile. Too few cannot follow the tile's distortion. |
| `-RefineIterations` | 10 | Most passes. |
| `-Threshold` | 0.25 | Stop when a pass's mean move is at or below this, in full-resolution pixels. |
| `-Downsample` (also `-RegistrationDownsample`) | 4 | The tile level refine reads. |

What each did on one four-tile test section (RC2 section 695; the score is the lowest of its four side-by-side seams,
step 3; Translate's layout scored 0.07):

| Settings | Log line | Lowest seam score |
|---|---|---|
| Defaults | 6 passes, `converged=True`, mean 0.19, max 6.0 | 0.66 |
| `-RefineIterations 1` | 1 pass, `converged=False`, mean 4.3, max 85 | 0.23 |
| `-CellArea 32` | 2 passes, `converged=False`, mean 0.41, max 7.1 | 0.08 |
| `-CellArea 512` | 4 passes, `converged=True`, mean 0.11, max 1.6 | 0.77 |
| `-MeshSize 3` | 2 passes, `converged=False`, mean 3.8, max 34 | 0.18 |
| `-Threshold 4` | 2 passes, `converged=True`, mean 1.8, max 37 | 0.47 |

One section of test data is not a reason to change a volume's settings; repeat the comparison on several sections of
your own volume first.

## 5. Remove the trial

Remove every trial mosaic of the section before the next `TEMBuild`:

```bash
nornir-build RemoveTransform "$VOL" -Sections $S -Transform 'Trial.*'
```

A trial left in the volume is listed in `Mosaic.VikingXML` the next time `CreateVikingXML` runs (the last step of
`TEMBuild`), and annotators see it in Viking as another transform of the section. After the removal, the next
`TEMBuild` writes `Mosaic.VikingXML` without it.

## When other settings are better

`TEMBuild` refines every section with the defaults and assembles from that `Grid`. Settings that score better cannot
be kept for one section: a `Grid` refined with other settings is kept next to the default one, but `TEMBuild` refines
the default one again and assembles from it, locked or not (both measured). Report the section, the settings and the
scores of steps 1 and 3 to the Nornir owner instead.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| No `RefineGridMosaic completed` line for a section in the log file | That run did not refine it (`Skipping mosaic grid refine ...`), or `nornir-build` ran without `-debug` (the line was on the console only). | Look in the log of the run that built the section, or add `-debug` before the pipeline name. |
| `Skipping locked transform <path>` | The section's `Grid` is locked. | Expected on a locked section; see [Lock and unlock a mosaic or section by hand](lock-and-unlock-a-mosaic-or-section.md). |
| `Node Locked. Ignoring: <path>` from `RemoveTransform` | The trial is locked, for example by `SetMosaicLock -Transforms 'Grid.*'`. | `RemoveTransform` with `-IgnoreLock`, giving only the trial's name. |
| Two `Grid` transforms for one section in `VolumeData.xml` or `Mosaic.VikingXML` | `Mosaic -OutputTransform Grid` ran with other settings. | `RemoveTransform -Sections <S> -Transform Grid`, then `TEMBuild`. The section's mosaic is rebuilt: on an annotated section, read the explanation linked above first. |
| A pair of neighbouring tiles is missing from the seam scores | The two tiles overlap only at a corner, or one was pruned. | Nothing to fix. |
