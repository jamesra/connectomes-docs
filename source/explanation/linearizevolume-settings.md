---
page-kind: explanation
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (LinearizeVolume, line 2350: -min_blend default 0.05, -max_blend, -travel_limit default 512, -reblend_iterations default 8, -reblend_tolerance default 0.5, -linear_factor; -no_rotation removed and help restored in cc48c1e, release 1.7.35)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosgroup_workers.py (min_blend 1 writes the rigid fit at the input's control points; 0bff19f, release 1.7.35)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), a copy of the Nornir tutorial volume, 2026-12-06: -no_rotation is an unrecognized argument; -min_blend 1 at downsample 16 wrote a 2 x 2 GridTransform"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (LinearBlendStosGroup: travel_limit divided by the group's downsample; output rebuilt when the blend settings differ, _linear_blend_params_matched)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/transforms/utils.py (_travel_blend_weights: min + (1 - min) * smoothstep(d / travel_limit), capped at max_blend; BlendTransformsIterativelyWithParams: stop when movement < reblend_tolerance)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/transforms/converters.py (line 493: Ignore rotation is no longer supported for control points)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (LinearizeVolume -min_blend 0.005 -max_blend 0.05 -travel_limit 512 -reblend_iterations 8 -reblend_tolerance 0.5)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.34 (sha256:49d1418d27a5), copies of the Nornir tutorial volume, 2026-12-06: LinearizeVolume sweeps at downsample 1 and 16, ScoreStosGroupQuality on each downsample-16 group, distances from a 64-pixel grid over section 696"
---

# What LinearizeVolume's settings do

What each `LinearizeVolume` option changes in `SliceToVolumeLinear1`, measured on the tutorial volume, and what
those measurements cannot tell you about a deep volume.

Why the linear group exists, and which consumer reads it, is in
[SliceToVolume1 and SliceToVolumeLinear1](slicetovolume1-and-slicetovolumelinear1.md) and
[Which transform each consumer uses](../reference/which-transform-each-consumer-uses.md). In short: chaining the
grid registrations through hundreds of sections can add up to a slow false bend; `LinearizeVolume` pulls each
section's transform part of the way toward its best rigid fit (shift, rotation, one scale) to remove some of it, at
the cost of some local fit between neighbours.

## How much each point moves

For every control point of a section's transform, `LinearizeVolume` measures `d`, how far the transform puts the
point from where the rigid fit would. It then moves the point toward the rigid fit by a fraction `w` of `d`:

- `w` starts at `-min_blend` for a point on the rigid fit, and rises along a smooth S-curve toward 1 as `d` nears
  `-travel_limit` (full-resolution pixels);
- `w` never exceeds `-max_blend`.

It repeats this up to `-reblend_iterations` times, fitting the rigid transform again each pass, and stops early once
no point moved more than `-reblend_tolerance` pixels in a pass.

Three consequences that are easy to miss:

1. **`-max_blend` is usually the whole story.** With `TEMAlign`'s settings (`-min_blend 0.005 -max_blend 0.05
   -travel_limit 512`) the curve reaches 0.05 at about 65 pixels. Every point further than that from the rigid fit
   moves 5% per pass; only points closer move less.
2. **A higher `-max_blend` does nothing until the curve can reach it.** A point 128 pixels off gets at most about
   0.16. On the tutorial volume `-max_blend 0.2` and `-max_blend 0.5` wrote identical transforms. To pull harder,
   lower `-travel_limit` as well.
3. **`-reblend_tolerance` is in the group's own pixels; `-travel_limit` is not.** `-travel_limit` is divided by the
   group's {term}`downsample`; the tolerance is not. The same settings on `SliceToVolume16` stop after one pass,
   because one pass already moves points less than 0.5 pixels at downsample 16 (8 full-resolution pixels). Divide
   the tolerance by the downsample to get the full-resolution result: on the tutorial volume
   `-reblend_tolerance 0.03` at downsample 16 matched `TEMAlign`'s full-resolution group to 0.1 pixel.

`TEMAlign`'s full-resolution run does not converge: on the tutorial volume all eight passes ran, and 32 passes moved
section 696 about twice as far. So `-reblend_iterations` is a strength setting, not a precision setting.

## Measured on the tutorial volume

Section 696 against the {term}`center section` 695, built from the same `SliceToVolume16`. **Bend** is how far the
transform departs from its own rigid fit (root mean square over a 64-pixel grid on the section). **Moved** is how far
the result places those grid points from `SliceToVolume1`. **ZNCC** is the `ScoreStosGroupQuality` score of 696
against 695 at downsample 16 ([Score every pair with ScoreStosGroupQuality](../how-to/score-every-pair-with-scorestosgroupquality.md)):
higher means membranes line up better. Pixels are full-resolution, 2.176 nm each.

| Settings | Bend | Moved (median, max) | ZNCC |
|---|---|---|---|
| None (`SliceToVolume`) | 64 px (140 nm) | 0, 0 | 0.325 |
| `TEMAlign`'s, as run at downsample 16 (stops after one pass) | 62 px | 3, 6 px | 0.320 |
| `TEMAlign`'s, full-resolution result (`SliceToVolumeLinear1`) | 45 px (98 nm) | 18, 42 px | 0.291 |
| `-max_blend 0.2` (or 0.5) | 42 px | 20, 64 px | 0.286 |
| `-max_blend 0.9 -travel_limit 64` | 9 px | 54, 114 px | 0.216 |
| `-min_blend 0.99 -max_blend 0.99 -reblend_iterations 1` (almost rigid) | 1 px | 62, 124 px | 0.201 |

On two sections every step toward rigid lowered the score: the grid refine's bend is what made 696 fit 695, and a
two-section volume has no chain whose drift could be removed. The table shows the price side of the trade, and how
strongly each setting pulls. The largest move of `TEMAlign`'s setting, 42 pixels (92 nm), is about the width of a
thin process.

## What is untested

- **The benefit.** Whether `SliceToVolumeLinear1` keeps a process that runs straight through the tissue straighter
  over hundreds of sections, and which setting gives the best balance, needs a deep volume and a measure of drift
  (for example traced processes followed through the stack, or the
  [correction service's](section-corrections-for-annotators.md) residual offsets under each group). Neither has been
  measured for these docs.
- **Settings on RC1.** No setting other than `TEMAlign`'s has been built or viewed on an annotated volume.
- **A chain with damaged sections.** Untested.

## Options that changed in 1.7.35

| Option | From Nornir 1.7.35 | In 1.7.34 and earlier |
|---|---|---|
| `-no_rotation` | Removed: `error: unrecognized arguments: -no_rotation`. | Stops with `ValueError: Ignore rotation is no longer supported for control points`. |
| `-min_blend 1` | Writes each section's rigid fit, placed at the input's control points, so the output keeps the input's grid. | Stops with `AttributeError: 'CenteredSimilarity2DTransform' object has no attribute 'TargetPoints'`; use 0.99 for an almost rigid result. |
| `-linear_factor` | A deprecated name for `-min_blend`. | The same. |

From 1.7.35, the command list (`nornir-build -h`) describes `LinearizeVolume` again (1.7.34 lists it with no
text), and `nornir-build help LinearizeVolume` gives the unit of `-reblend_tolerance`: pixels of the input group's
downsample. From 1.7.36 `nornir-build help LinearizeVolume` also opens with that description.

## Trying a setting

Build into a new group and leave `SliceToVolumeLinear1` alone. `LinearizeVolume` rebuilds a group when its settings
differ, so a new name per setting keeps the results side by side:

```bash
nornir-build LinearizeVolume "$VOL" -InputGroup SliceToVolume -InputDownsample 16 -OutputGroup LinTrial -min_blend 0.005 -max_blend 0.05 -travel_limit 512 -reblend_iterations 8 -reblend_tolerance 0.03
nornir-build ScoreStosGroupQuality "$VOL" -StosGroup LinTrial -Downsample 16 -StosMap SliceToVolume
```

`ScoreStosGroupQuality` scores each section only against the center section, so on a deep volume read it with
care: a far section shares little tissue with the center. To look at a full-resolution trial in Viking, build it with
`-InputDownsample 1` and follow
[Build a trial slice-to-volume and compare it in Viking](../how-to/build-a-trial-slice-to-volume-and-compare-it-in-viking.md)
from step 4.
