---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/pruneobj.py (CRUSHED_PRUNE_SCORE_UNITS 'Level1NoiseSteps'; CalculatePruneScores: scores multiplied by LevelCodeScale so a coarser level is counted in level-1 codes, ScoreUnits on the Prune map; CrushedScoreUnits docstring: one code per noise step, k x sigma counts, a featureless tile scores about the same in every section; _GetThreshold and _TryUpdateUndefinedThresholdFromParameter: a recorded UserRequestedCutoff wins over -DefaultThreshold, the first Prune records it; WritePruneMosaic: a tile is kept when its score >= the cutoff, 'Removed <n> tiles pruning mosaic', 'All tiles removed when using threshold')"
  - "nornir:nornir-imageregistration/nornir_imageregistration/image_stats.py (Prune, __PruneFileSciPy__: the border-band score)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (Prune: -DefaultThreshold required, -Downsample, -InputFilter, -Sections; ListPruneCutoff; SetPruneCutoff -Value -Sections -Filters)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh (Prune -InputFilter Quantized -Downsample 4 -DefaultThreshold 400; the header's RC3 measurements: blank, resin and fold tiles 130-510, full tissue at least 686, the low-contrast tissue of section 1005 median 579)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildLegacy.sh (Prune -InputFilter Raw8 -DefaultThreshold 10.0)"
  - "Rehearsal 2026-12-07, image ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), CPU, MQTT off, on copies under a scratch folder: nornir-testdata PlatformRaw/IDOC/RC2_4Square sections 695 and 696 (four tiles each), and a section 697 made from 695 with three tiles replaced: tile 10397 by its mean plus Gaussian noise of the section's sigma (80 counts), 10398 blurred (Gaussian, sigma 25 px) plus the same noise, 10015 with its right half replaced the same way as 10397. TEMImport; Prune -Sections 697 -DefaultThreshold 0; Prune -DefaultThreshold 300; SetPruneCutoff -Value 300 -Sections 697; ListPruneCutoff after each; TEMBuild. Separately, TEMBuild's own Prune at 400 on the same section 697"
---

# Choose -DefaultThreshold from the prune scores of quantized tiles

Measure the prune scores of one section's tiles, look at the tiles near the line between tissue and blank, and choose
the prune cutoff every section of a new volume starts with.

{term}`Prune` drops tiles with too little texture from the {term}`mosaic` before Translate places the tiles: bare
resin past the edge of the tissue, out-of-focus tiles, and folds. A blank tile matches its neighbours equally well at
any offset, so Translate would place it by noise and pull its neighbours out of line; the seams then cut membranes or
show them twice. A cutoff that is too high drops tiles that hold tissue, and leaves a hole where a neurite or a
synapse can no longer be followed. What the score measures is in
[What the Nornir TEM pipeline does to the images](../explanation/nornir-tem-pipeline.md) (Prune).

`TEMBuild` prunes {term}`quantized` sections with a cutoff of 400. This page is for choosing another value before the
first build. For sections already built, change the recorded cutoff instead:
[Change the contrast or prune cutoff](change-contrast-or-prune-cutoff.md).

## What a quantized tile's score counts

A tile's score is the sum, over small squares in the band where it overlaps its neighbours, of the standard deviation
of the pixels in each square. For a quantized tile the pixels are counted in noise steps: one code of the
`Quantized` tile at full resolution is one step of `CrushK` times the section's camera noise (`CrushStep`, in the
section's `VolumeData.xml`). Scores of a coarser level are converted to these units, so `-Downsample` does not change
the scale. The Prune map records the units as `ScoreUnits="Level1NoiseSteps"`.

Because the unit is the camera's noise, not the image's brightness or contrast, a blank tile scores about the same in
every section and every volume imported with the same `-CrushK`. The step is `CrushK` noise sigmas, so a volume
imported with another `-CrushK` than the default 2.5 has its scores scaled by about 2.5 / `CrushK` (about half
at `-CrushK 5`); measure its scores rather than reuse 400. Scores of legacy `Raw8` sections (`TEMBuildLegacy`, cutoff 10) are on another scale;
don't compare the two.

What tiles scored in the rehearsal for this page (RC2 test sections, scored at downsample 4; the three low tiles were
made from a real tile, with the section's own camera noise added):

| Tile | Score |
|---|---|
| Bare resin (flat, camera noise only) | 52 |
| Out of focus (blurred, camera noise) | 236 |
| Half tissue, half resin | 365 |
| Tissue, the eight tiles of sections 695 and 696 | 612 to 648 |

At the default cutoff of 400 the half-tissue tile was dropped with the blank ones: the mosaic lost the tissue in its
left half. Where no neighbouring tile covers that tissue, the section has a hole there. On seven sections of RC3, the
build script's notes give blank, resin and fold tiles 130 to 510 and full tissue at least 686; 400 keeps the
low-contrast tissue of one section whose median tile scored 579, at the cost of keeping some fold tiles.

## Before you start

- The volume is imported (`TEMImport`) and `TEMBuild` has not run yet. Once a section's `Prune` has run, its cutoff is
  recorded and `-DefaultThreshold` no longer changes it.
- A shell in the build appliance with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md).
- One section to measure in `S`: pick one whose capture runs past the edge of the tissue or over a fold, so blank
  and partly blank tiles are in it. The [mosaic report](read-the-mosaic-report.md) of an earlier volume from the same
  microscope helps to find one.

## 1. Score one section without dropping any tile

```bash
S=697
nornir-build Prune "$VOL" -Sections $S -InputFilter Quantized -Downsample 4 -Channels TEM -DefaultThreshold 0
```

A cutoff of 0 keeps every tile; the log says `Removed 0 tiles pruning mosaic .../Prune_Thr0.0.mosaic`. The cutoff 0
is now recorded for this section; step 4 replaces it.

## 2. List the tiles, lowest score first

```bash
sort -t$'\t' -k2 -n "$VOL"/TEM/$(printf %04d $S)/TEM/Quantized/PruneScores_*.txt | head -n 20
```

Each line is a tile at downsample 4 and its score, for example:

```text
/storage4/Volumes/MyVolume/TEM/0697/TEM/Quantized/TilePyramid/004/397.png	51.90419448052889
/storage4/Volumes/MyVolume/TEM/0697/TEM/Quantized/TilePyramid/004/398.png	235.90334187124253
/storage4/Volumes/MyVolume/TEM/0697/TEM/Quantized/TilePyramid/004/015.png	365.0593720193808
/storage4/Volumes/MyVolume/TEM/0697/TEM/Quantized/TilePyramid/004/000.png	636.8182316820399
```

The same scores are drawn as a chart in `PruneScores_*.svg` beside the text file.

## 3. Look at the tiles near the line and choose

Open the listed `.png` files, lowest first, until the tiles show tissue all over. Then choose a cutoff:

- above the highest score of a tile you want dropped (bare resin, blurred, a fold with nothing traceable), and
- below the lowest score of a tile that holds tissue you would trace, including tiles that are only partly tissue at
  the edge of the block.

When the two overlap, keep the tissue: a blank tile that survives can misplace its neighbours, which shows as a seam
and can be fixed with a [manual offset](fix-tile-placement-with-manual-offsets.md); a tissue tile that is dropped
cannot be traced.
In the rehearsal, 300 drops the blank and blurred tiles and keeps the half-tissue one.

## 4. Record the cutoff for every section

```bash
nornir-build Prune "$VOL" -InputFilter Quantized -Downsample 4 -Channels TEM -DefaultThreshold 300
nornir-build SetPruneCutoff "$VOL" -Value 300 -Sections $S -Filters Quantized
```

The first command scores and prunes every section that has no recorded cutoff yet, and records 300 for each. It does
not change section `S`, which recorded 0 in step 1; the second command sets it.

## 5. Check the cutoffs, then build

```bash
nornir-build ListPruneCutoff "$VOL" -Filters Quantized
```

The last column must show your value on every section, for example `MyVolume TEM 697 TEM Quantized 300.0`. Then run
`TEMBuild "$VOL"`. Its own `-DefaultThreshold 400` is ignored, because every section now has a recorded cutoff; the
log shows `Removed <n> tiles pruning mosaic .../Prune_Thr300.0.mosaic` for each section.

Check the dropped tiles of a few sections in the [mosaic report](read-the-mosaic-report.md) after the build: its
prune chart marks the cutoff.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ListPruneCutoff` shows 400 on some sections | `TEMBuild` ran on them before step 4, or they were imported after it. | `SetPruneCutoff -Value <yours> -Sections <those>`, then `TEMBuild`. |
| A section shows 0.0 | Step 1 ran on it and step 4's `SetPruneCutoff` did not. | `SetPruneCutoff` for that section. |
| `Prune of <path> at threshold <n>: All tiles removed when using threshold = <n>`, and the run stops | Every tile of that section scored below the cutoff. | Look at that section's scores (step 2). If it holds tissue, lower its cutoff with `SetPruneCutoff`; if it is really blank, see [Handle damaged and missing sections](handle-damaged-and-missing-sections.md). |
| A section imported with `-NoCrush` has no cutoff in the list | It has no `Quantized` filter; its tiles are in `Raw8`, on the legacy scale. | `TEMBuildLegacy` prunes it with its own cutoff. |
| A new `-DefaultThreshold` changes nothing | The sections already have a recorded cutoff. | `SetPruneCutoff`. |
