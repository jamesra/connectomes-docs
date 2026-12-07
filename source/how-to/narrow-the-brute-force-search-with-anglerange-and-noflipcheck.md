---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (AlignSections: -AngleRange type FloatRange default '', -NoFlipCheck, -Method default LogPolar; RefineSectionAlignment's own -AngleRange; StosBrutePair has neither)"
  - "nornir:nornir-shared/nornir_shared/argparse_helpers.py (FloatRange: 'start:end' or 'start:step:end', step 1, empty string -> None)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (StosBrute and _stos_brute_pairs: AngleSearchRange 'None' -> None, TestForFlip = not NoFlipCheck; _resolve_no_flip_check; StosBrutePair sets NoFlipCheck False and BruteForce)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py (a '#Variable' attribute passes the parsed object, so None stays None)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/stos_brute.py (SliceToSliceRigidRegistration: None -> every 2 degrees 0-356, a given list becomes a set, 'AngleSearchRange should contain 0 degrees', estimate_angle adds the log-polar angle for BruteForce; LogPolar takes its angle from the log-polar transform and uses the range only in the third fallback sweep; the flipped search runs only when try_flipped)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/settings/stos_brute.py (StosBruteSettings.angle_range)"
  - "nornir:.cursor/skills/repair-section-registration/SKILL.md (Pitfalls: AngleSearchRange '' gave a wrong 110-degree pose; leave it None)"
  - "nornir: release 1.7.36 (umbrella b2575db): nornir-imageregistration 65552de (SliceToSliceRigidRegistration: an empty AngleSearchRange means no range); nornir-buildmanager 33c84a1 (AlignSections -AngleRange and -NoFlipCheck help in Pipelines.xml)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35, 2026-12-07, CPU, on copies of a four-section volume from the Nornir tutorial capture (694 = 696, 697 = 695; the tutorial pair is rotated by about -96 degrees): AlignSections on every pair with the default, -AngleRange=-10:10, -AngleRange -10:10, -AngleRange '', -NoFlipCheck, -Method BruteForce alone, with -AngleRange=-10:10, with -AngleRange=-100:-90 and with -NoFlipCheck; a copy with section 694's 64x Blob image and mask turned upside down, with and without -NoFlipCheck; SliceToSliceRigidRegistration called with AngleSearchRange None and ''."
---

# Narrow the brute-force search with -AngleRange and -NoFlipCheck

Make brute-force registration faster by not searching rotations or flips that cannot occur, and know when that
gives a wrong pair instead.

Brute-force registration (`AlignSections`, step 2 of `TEMAlign`) finds the rough rotation, shift and scale between
each pair of neighbouring sections, and tries each section the right way up and upside down (a section can land on
the grid face down). Every later step refines from that pose. If the search never looks at the true rotation, or
at the true side, it returns the best wrong pose it did look at. That pair's section, and every section placed
through it, then sits rotated or mirrored in the volume, and a neurite followed across the pair lands in the wrong
cell.

## What the two options do

| Option | With the default method (`-Method LogPolar`) | With `-Method BruteForce` |
|---|---|---|
| `-NoFlipCheck` | Skips the upside-down search, about half of the search time. | The same. |
| `-AngleRange` | **Almost no effect.** The rotation comes from a log-polar transform, which covers every angle at once; the range is used only in a last fallback sweep when that answer is unclear. It neither speeds up nor protects a normal run. | The rotations tried. Without it, every 2 degrees from 0 to 356; with it, only the listed angles plus the log-polar estimate, then a finer search around the best. |

`TEMAlign` uses the default method. Measured on the test volume (CPU, 64x downsampled images, three pairs; the
`AlignSections :` time in the log, two runs where there are two numbers):

| Run | Time | Result |
|---|---|---|
| default | 10 s, 15 s | right |
| `-NoFlipCheck` | 9 s, 11 s | right |
| `-AngleRange=-10:10` | 13 s | right; the same pairs as the default |
| `-Method BruteForce` | 12 min 45 s | right |
| `-Method BruteForce -NoFlipCheck` | 4 min 46 s | right |
| `-Method BruteForce -AngleRange=-10:10` | 1 min 6 s | **wrong** for two pairs: angle -3 and upside down, weight 2.04 (the full search: -96.75, weight 4.05) |

So on the default method neither option saves time worth the risk at this size; `-NoFlipCheck` halves only the
search itself, which is a small part of each pair. Most volumes need neither.

## When each is safe

- **`-NoFlipCheck`**: only when you know that no section in the run can be upside down, and step 1 found none. If
  one section is upside down, its pair comes out wrong. On the test volume, with section 694 turned upside down, the default found it (`flipped True`, weight 3.38); with
  `-NoFlipCheck` the pair came out at a wrong angle with weight 2.14 and `ambiguous pose` in the log.
- **`-AngleRange`**: only with `-Method BruteForce`, and only when the true rotation of **every** pair lies inside
  the range. Rotations between neighbouring sections are not always small: the two tutorial sections differ by about
  96 degrees.

## Before you start

- A shell in the build appliance with the volume folder in `VOL`
  ([Run the build appliance](run-the-build-appliance.md), [Build a volume](build-a-volume.md)).
- `TEMBuild` has finished for every section.
- No other pipeline running on the volume.

## 1. Look at the rotations you already have

If any pairs are registered (an earlier run, or a volume from the same microscope and grid type), list their angles
and flips from that run's log (replace `align.txt` with its `tee` file):

```bash
grep -oE 'StosBrute [0-9]+-[0-9]+_ctrl[^:]*: angle .*weight [0-9.]+' align.txt |
  sed -E 's/StosBrute ([0-9]+-[0-9]+)_ctrl[^:]*: angle ([-0-9.]+),.*flipped (True|False), weight ([0-9.]+)/\1  angle \2  flipped \3  weight \4/'
```

Any `flipped True` with a good weight rules out `-NoFlipCheck`. Angles spread over more than a few degrees rule out
a narrow `-AngleRange`. The same angle can be written two ways: 263.25 and -96.75 are one rotation.

## 2. Remove the pairs to register again

Existing brute-force pairs are kept as they are, so the options apply only to pairs that have no `StosBrute64` file
yet. To register pairs again, back up and remove their files as in
[Fix sections with the wrong pixel size](fix-sections-with-the-wrong-pixel-size.md), step 3.

## 3. Run AlignSections with the options

`TEMAlign` does not pass these options on, so run the step on its own, between the two halves of `TEMAlign`:

```bash
TEMAlign "$VOL" -stop-after CreateBlobFilter
nornir-build -debug AlignSections "$VOL" -NumAdjacentSections 1 -Filters Blob -Downsample 64 -Channels TEM -NoFlipCheck 2>&1 | tee align-narrow.txt
TEMAlign "$VOL" -start-at AssembleStosOverlays#1
```

The middle line is the step as `TEMAlign` runs it, plus the option. For a narrow rotation search use
`-Method BruteForce -AngleRange=-10:10` instead of `-NoFlipCheck`, or both.

`-AngleRange` takes `start:end` in degrees, in steps of 1 degree, or `start:step:end` (`-10:0.5:10`).
`-AngleRange=-10:10` and `-AngleRange -10:10` gave the same result. Include 0 in the range. From Nornir 1.7.36,
`nornir-build help AlignSections` gives the same advice: what `-AngleRange` does under each `-Method`, and that
`-NoFlipCheck` about halves the time of `-Method BruteForce` while `-Method LogPolar` takes about the same time
either way.

## 4. Check the result

Run the command from step 1 on `align-narrow.txt`, and:

```bash
grep -E 'ambiguous pose|should contain 0 degrees' align-narrow.txt
```

A pair with a low weight, `ambiguous pose`, or an angle at the edge of your range is a sign the true pose was outside
the search: remove that pair (step 2) and register it again without the option, or with `StosBrutePair`, which
always searches every angle and both sides
([Find the sections a failed brute-force registration skipped](find-the-sections-a-failed-brute-force-registration-skipped.md)).

## Pitfalls

| Pitfall | What happens | Instead |
|---|---|---|
| `AngleSearchRange=""` in a Python script that calls Nornir's registration functions (for example `block.StosBruteAll` or `stos_brute.SliceToSliceRigidRegistration`), before Nornir 1.7.36 | An empty string is an empty list of angles, not "every angle", and the log says `AngleSearchRange should contain 0 degrees ...`. With `BruteForce` only the log-polar estimate is tried: on the test pair -99.82 degrees, weight 2.96, against -96.75 and 3.71 with the full search. A repair on a large volume got a wrong 110-degree pose this way. From 1.7.36 an empty string or empty list means no range, the same as `None`. | Pass `None` (or leave the argument out) for the full search, in any version. On the command line, `-AngleRange ""` is read as no range and searches everything (tested). |
| A range without 0, such as `-AngleRange=-100:-90` | Logs `AngleSearchRange should contain 0 degrees to ensure the best match is found` once per pair. | Include 0, or accept the warning when you know every pair is in the range. |
| `RefineSectionAlignment -AngleRange` | A different option: the rotations tried for each grid cell of the refinement, not the brute force. | Use the `AlignSections` option for the brute force. |
| `TEMAlign "$VOL" -NoFlipCheck` stops at once with `Buildscript: error: argument command: invalid choice: '<volume>'` (exit 2) | `TEMAlign` passes options after the volume to `nornir-build` as global options; these are not global options. | Step 3. |
| The option made no difference | The pairs already had `StosBrute64` files and were kept (`0 pair(s) to register`). | Step 2. |
