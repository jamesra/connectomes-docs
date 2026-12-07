---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (CalculateStosGroupWarpMetrics: -StosGroup, -Downsample, -StosMap, -MaxAngle, -RenderToTargetSection)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (CalculateStosGroupWarpMeasurementImages: output names, images drawn only when missing)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/metadatautils.py (GetOrCreateHistogramNodeHelper: cleaned the input transform node on a re-run up to 1.7.34; fixed in c9b15c3, release 1.7.35)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/views/transformwarp.py (GenerateWarpImage: degrees, per-pair scale, y axis inverted from 71c4e50, release 1.7.35; radians and not inverted before; GenerateWarpHistogram: 0 to pi/12 radians, 120 bins)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/transforms/metrics.py (TriangleVertexAngleDelta)"
  - "nornir:nornir-shared/nornir_shared/histogram.py (MapIntensityToBin clamps to the last bin)"
  - "connectomes-docs:media/scripts/nornir_warp_metric_figures.py"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.34 (sha256:49d1418d27a5), run on copies of the Nornir tutorial volume"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), a copy of the Nornir tutorial volume, 2026-12-06: three runs without -no-delete kept the .stos byte for byte; colour bar in degrees; map in the section's orientation"
  - "nornir:release 1.7.36 (umbrella b2575db): nornir-buildmanager 94ac10d histogram in degrees, 5bc7625 rebuilds integer-bin histograms; nornir-imageregistration 6845c87 120 bins over 0..pi/12; nornir-shared 38c6d5a continuous bins"
---

# Read the stos warp-metric heat maps

Make the warp-metric heat maps of a StosGroup's section pairs, read them, and find the pairs whose registration bends
the tissue.

A grid-refined pair ({term}`slice-to-slice transform`) may bend the {term}`mapped section` a little to fit the
{term}`control section`. Some bending is real: sections shrink and stretch unevenly when cut. A lot of bending in one
place usually means a fold or tear in one section, or a refine that matched the wrong structure. Either way a tracer
there sees membranes that do not continue, or a process that jumps between sections. The heat map shows where the
bending is, so you know which part of which pair to look at.

`CalculateStosGroupWarpMetrics` is not part of `TEMAlign`; run it by hand after a registration.

## What the colour means

For each control point of the pair's transform, Nornir takes the triangles that meet at the point and compares their
corner angles in the two sections. The value is the largest change of any of those angles. Shifting, turning or
evenly scaling the section changes no angle, so it scores zero; only a change of shape scores. The heat map colours
each point by its value and blends between points.

```{figure} ../_static/figures/warp-metrics/warp-grid32-grid16.png
:alt: Two panels of the same image of section 696, a gray field of cell membranes and organelles, with a colour wash over it and the control points of the section-pair transform as small white dots. Left, labelled Grid32: a three by three grid of points and a uniformly dark purple wash, near zero degrees everywhere. Right, labelled Grid16: a four by four grid of points and a green wash over most of the section, brightest yellow-green left of centre in the lower half, at about 1.6 degrees, and bluer at the upper left edge and the right-hand corners. One colour bar for both panels runs from 0 to 2 degrees.

The warp metric of pair 696-695 after the first refine (`Grid32`, left) and the second (`Grid16`, right), over
section 696, on one scale in degrees. `Grid32` keeps the section's shape; `Grid16` bends it by at most 1.6°. Nornir
test data, RC2 sections 695 and 696 (the Nornir tutorial volume). The site's own drawing of Nornir's metric, over
the section image; Nornir's own images (step 3) have the same orientation and units from Nornir 1.7.35.
```

Nornir sets no pass mark. Compare pairs with each other on one scale (step 4): the pair, or the patch of a pair,
that is many times hotter than its neighbours is the one to open.

## Before you start

- A shell in the build appliance with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md).
- A registered volume: `TEMAlign` has run at least to `RefineSectionAlignment#1`
  ([step names](../reference/tem-script-step-names.md)).
- No other pipeline running on the volume.

## 1. Make the heat maps

```bash
nornir-build CalculateStosGroupWarpMetrics "$VOL" -StosGroup Grid -Downsample 16 -StosMap FinalStosMap -MaxAngle 15
```

- **Before Nornir 1.7.35, give `-no-delete`** (`nornir-build -no-delete CalculateStosGroupWarpMetrics ...`). In
  1.7.34 and earlier, running the command a second time on a group deletes that group's `.stos` files: the log shows
  `--- Cleaning <group>/<pair>.stos.`, and the next run stops with `FileNotFoundError`. From 1.7.35 a re-run keeps
  them.
- `-StosGroup` is the group name without its {term}`downsample`; `-Downsample` adds it (`Grid` and `16` read
  `Grid16`). `nornir-build ListStosGroups "$VOL"` lists the groups.
- `-StosMap FinalStosMap` picks the pairs the volume uses. For the slice-to-volume groups use `-StosMap SliceToVolume`
  (`-StosGroup SliceToVolume -Downsample 1`).
- `-MaxAngle` is in **degrees**; it is the top of the colour scale for every pair. Without it each pair gets its own
  scale, from 0 to its own largest value, so a nearly rigid pair looks as hot as a folded one.
- Grid groups only. On `StosBrute64` it stops with
  `ValueError: TransformWarpView requires a TriangulationTransform or a .stos file`: a rigid pair has no shape change
  to measure.

## 2. Find the files

For each pair in the map, in the group folder (`$VOL/TEM/Grid16`):

| File | Holds |
|---|---|
| `warp_<pair>.png` | The heat map. |
| `warpHistogram_<pair>.png` | How many control points have each value. |
| `warpHistogram_<pair>.xml` | The same counts as numbers. |

`<pair>` is the `.stos` name without its extension, e.g. `696-695_ctrl-TEM_Leveled_map-TEM_Leveled`: section 696
mapped to 695.

## 3. Read a heat map

- The title is `mapped -> control`, e.g. `696 -> 695`.
- The colour bar is labelled `Angle delta (degrees)`, the unit `-MaxAngle` takes. Without `-MaxAngle` read the top
  of the bar before comparing colours between pairs.
- The map is drawn in the mapped section's space, the same way up as the section image, so a hot spot sits where the
  place is in Viking or in the overlay image. `-RenderToTargetSection` draws it in the control section's space
  instead; use it for the slice-to-volume groups.
- **Images drawn before Nornir 1.7.35** are labelled `Angle delta (radians)` (15° is 0.26 rad) and drawn
  **upside down** (flip them top to bottom). A later run keeps an image that exists, so delete old `warp_*` files
  (step 4) to redraw them.
- Blending runs between control points, so a hot spot is as coarse as the grid: on `Grid16` of the tutorial volume
  the points are about 160 pixels apart at downsample 16.

## 4. Compare pairs on one scale

The heat maps are drawn only when missing, so a second run with another `-MaxAngle` changes nothing. To redraw, delete
the group's `warp_*` files and run step 1 again with the new value:

```bash
rm "$VOL"/TEM/Grid16/warp_*.png "$VOL"/TEM/Grid16/warpHistogram_*
nornir-build CalculateStosGroupWarpMetrics "$VOL" -StosGroup Grid -Downsample 16 -StosMap FinalStosMap -MaxAngle 5
```

From Nornir 1.7.35, `nornir-build help CalculateStosGroupWarpMetrics` says this too.

Pick the scale from the pairs: a little above the largest value of a typical pair, so a pair that bends much more
than the rest is the brightest. The histograms help. From Nornir 1.7.36 their x axis is `Angle delta (degrees)`,
from 0 to 15° in bins of 1/8 degree, and every point above 15° is counted in the last bin, so a bar at the right-hand
end means a strongly bent patch. Histograms written by 1.7.35 or earlier are in radians, with bins that do not match
those edges; a 1.7.36 run redraws them by itself, without deleting anything.

## 5. Look at the hot pairs

For a pair, or a patch of a pair, that is much hotter than the rest:

1. Open its overlay image (`overlay_<pair>.png` in the same group) or the pair in the
   StosReport ([nornir-build utility commands](../reference/nornir-build-utility-commands.md)), and look at the hot place, flipped as in
   step 3. [Find bad section pairs](find-bad-section-pairs.md) says what a good and a bad overlay look like.
2. If the membranes line up there, the bend is real tissue distortion and the pair is right. Leave it.
3. If they do not, or one section has a fold or tear there, fix the pair:
   [Correct a registration in Pyre](correct-a-registration-in-pyre.md), or keep the section out of the chain with
   [Handle damaged and missing sections](handle-damaged-and-missing-sections.md).

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `FileNotFoundError: [Errno 2] No such file or directory: '<group>/<pair>.stos'` | Nornir 1.7.34 or earlier: an earlier run without `-no-delete` deleted the pair. | Run `TEMAlign "$VOL"`; it refines the missing pairs again. For `SliceToVolume1`, `TEMAlign "$VOL" -start-at SliceToVolume`. |
| `ValueError: TransformWarpView requires a TriangulationTransform or a .stos file` | A rigid group (`StosBrute64`). | Use a grid group (`Grid32`, `Grid16`, `SliceToVolume1`). |
| `Required Select matched nothing: XPath StosMap[@Name='<map>'] under <volume>/TEM` | No StosMap of that name. | `nornir-build ListBlockStosMaps "$VOL"`, then use one of those names. |
| `Required Select matched nothing: XPath StosGroup[@Name='<group><n>'] under <volume>/TEM` | No such group at that downsample. | `nornir-build ListStosGroups "$VOL"`. |
| `No transform found for mapping: <mapped> -> <control>` | The map lists a pair that the group lacks. | That pair is skipped; run `TEMAlign` to make it. |
| The heat map did not change after a new `-MaxAngle` | Images are drawn only when missing. | Step 4. |
| The colour bar says `radians`, or the hot spot is not where the overlay shows a problem | The image was drawn before Nornir 1.7.35, upside down. | Delete the group's `warp_*` files and run step 1 again (step 4). |
