---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (SetPruneCutoff, ListPruneCutoff, Prune, SetContrast, PrintContrast, ComputeCodeHistograms, AdjustContrast, AdjustAssembledContrast, SetFilterLock, ImportIDoc -Min/-Max)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/setters.py (SetPruneThreshold, SetContrastRange, RefuseCrushedContrast, PrintContrast; 36d3e4a and b48a819, from 1.7.34)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/pruneobj.py (_GetThreshold, _TryUpdateUndefinedThresholdFromParameter, PruneMosaic)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/codehistogram.py (ComputeCodeHistogram)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py (AutolevelTiles, _ClearInvalidHistogramElements, CutoffValuesForHistogram, PrepareAssembledContrastFilter, AutolevelAssembledImage)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/shared.py (UpdateFilterCodeHistogram, RawDataHistogram hint)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py (AddCrushDisplayData)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py (Select matched nothing)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh"
  - "nornir:nornir-buildmanager/scripts/TEMBuildLegacy.sh"
  - "connectomes-docs:media/scripts/nornir_contrast_figures.py"
  - "connectomes-docs:media/scripts/nornir_prune_pyramid_figures.py"
---

# Change the contrast or prune cutoff for a few sections

Change which tiles a section's mosaic keeps, or the gray range of its images, for a few sections, then rebuild only
what that changes.

Both settings are recorded per section in {term}`VolumeData.xml` and win over the build script's defaults on every
later run. What each does to the images is in
[What the Nornir TEM pipeline does to the images](../explanation/nornir-tem-pipeline.md) (Contrast and Prune). The
general rebuild rules are in [Re-run a build after a change](re-run-a-build-after-a-change.md).

## Why change them

- **Prune cutoff.** A cutoff that is too low keeps blank or folded {term}`tile`s. Translate then places them by
  noise, and they pull their neighbours with them: seams cut membranes or show them twice. A cutoff that is too high
  drops tiles of real tissue, which leaves a hole where a neurite or synapse can no longer be followed.
- **Contrast.** The display range sets which codes become black and white in the `Leveled` images. Registration reads
  those images (through the {term}`blob filter`), and Viking gets the same range for display. Too narrow a range
  turns dark membranes and bright cytoplasm into flat black and white; too wide a range makes the section look grey
  and low in contrast.

Change them only for sections that look wrong in `MosaicReport.html` or in Viking, not for the whole volume.

## Before you start

- A shell in the build appliance with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md):

  ```bash
  VOL=/storage4/Volumes/MyVolume
  ```

- No other pipeline running on the volume.
- **Annotated volume:** a new prune cutoff rebuilds the section's mosaics, which moves the tissue under its
  annotations. Read [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md)
  first, and lock the mosaics of every annotated section you are not changing
  ([Lock and no-delete pipelines](../reference/nornir-locks-and-no-delete.md)).
- Know which kind of import the section has: `Quantized` (the default, crushed) or `Raw8` (`-NoCrush` or older
  volumes, built with `TEMBuildLegacy`; see {ref}`tem-legacy-sections`). The contrast steps differ.

## Change the prune cutoff

1. Look at the scores. Each section's filter folder holds a chart of its tile scores,
   `Quantized/PruneScores_*.svg` (`Raw8/` for legacy sections), with the cutoff marked. A crushed section's score is
   counted in noise steps, so one cutoff means the same in every section.

   ```{figure} ../_static/figures/nornir-pipeline/prune.png
   :alt: A horizontal bar chart of the prune score of each tile of RC2 sections 695 and 696, lowest first, with a dashed line at the cutoff of 400; every bar ends to the right of it. Below, the lowest-scoring tile and a typical tile, both full of membranes and organelles, with the scored border band outlined.

   Prune scores of every tile of a test build, with the cutoff the build used (dashed). Nornir test data, RC2
   sections 695 and 696.
   ```

2. List the cutoffs recorded now:

   ```bash
   nornir-build ListPruneCutoff "$VOL" -Sections 695,696 -Filters Quantized
   ```

   The last column is the cutoff, for example `695 TEM Quantized 400.0`.

3. Record the new cutoff for the sections:

   ```bash
   nornir-build SetPruneCutoff "$VOL" -Value 620 -Sections 695 -Filters Quantized
   ```

   It only records the value (and unlocks the section's filters). Nothing changes until `Prune` runs. Without
   `-Filters`, each filter that has no prune scores logs `Select matched nothing; skipping the rest of this step`;
   that is harmless.

4. Rebuild:

   ```bash
   TEMBuild "$VOL"
   ```

   The log shows the old mosaic thrown away and how many tiles the new one drops, for example:

   ```text
    --- Cleaning .../TEM/0695/TEM/Prune_Thr400.0.mosaic.
     --- Failed filtering function
   Removed 2 tiles pruning mosaic .../TEM/0695/TEM/Prune_Thr620.0.mosaic
   ```

   (From the test data above: a cutoff of 620 removes the two tiles that score about 612.) The mosaic, the
   assembled images and the Viking tiles of that section are rebuilt.

5. Check the section in `MosaicReport.html`, then re-register: `TEMAlign` as in
   [Re-run a build after a change](re-run-a-build-after-a-change.md), step 2. The section's pairs are rebuilt
   because its images changed (`Input Images are Outdated`).

The first `Prune` run records the script's `-DefaultThreshold` (400 in `TEMBuild`) as each section's cutoff. After
that the recorded value wins, so changing `-DefaultThreshold` does nothing for sections already built; use
`SetPruneCutoff`.

## Change the contrast of a crushed section

On a crushed section the display range is part of the `Quantized` filter: the codes that cut off the darkest and
brightest fraction of pixels (`CrushDisplayMin`, `CrushDisplayMax`). `SetContrast` does not change it: before
Nornir 1.7.34 it silently does nothing, from 1.7.34 it stops with an error that names the command below.

1. Print the range in use. On a crushed section it shows on `Leveled`, in stored codes:

   ```bash
   nornir-build PrintContrast "$VOL" -Sections 695 -Channels TEM -Filters Leveled
   ```

   The columns are section, channel, filter, low, high and gamma, for example `695 TEM Leveled 12 33 1`.

   From Nornir 1.7.34, `-Filters Quantized` prints the crushed filter's own values instead: its display range in
   codes and its noise step in source counts (`<low> <high> display range in codes; noise step <n> counts (k=<k> x
   sigma=<sigma>)`), or `no display range (run ComputeCodeHistograms)`. Before 1.7.34 it prints `nan` for all three
   columns on `Quantized`; use `Leveled`.

   ```{figure} ../_static/figures/nornir-pipeline/contrast.png
   :alt: Four panels from RC2 section 695. A bar chart of how many pixels have each stored code, with dashed lines at the display range; the same strip of one tile from raw counts and from stored codes, both mapped over that range; the intensity along a line across two membranes.

   The code histogram of a section and the display range the import chose (dashed). Nornir test data, RC2
   section 695.
   ```

2. Set a new range as cumulative fractions of the section's pixels (the import's defaults are `0.0001` and
   `0.9999`, cutting 0.01% at each end):

   ```bash
   nornir-build ComputeCodeHistograms "$VOL" -Sections 695 -Channels TEM -Filters Quantized -Min 0.01 -Max 0.99 -Force
   ```

   `-Force` is needed: without it a filter that already has a histogram is left alone. On the test data this moved
   the range from 12-33 to 21-30.

3. Rebuild. `TEMBuild` rewrites each `Leveled` image whose range changed (`AdjustAssembledContrast`) and writes the
   new range into the {term}`VikingXML`:

   ```bash
   TEMBuild "$VOL"
   ```

4. Re-register with `TEMAlign`, as for a new cutoff: the pairs read the `Leveled` images.

A later re-import of the section (`TEMImport`) sets the range again from the import's own `-Min` and `-Max`.

<!-- media wanted: one RC2 test section (695) leveled at the import's range and at a narrower range, side by side, from the scratch builds of this page (ComputeCodeHistograms -Min 0.01 -Max 0.99). -->

## Change the contrast of a legacy (`Raw8`) section

`TEMBuildLegacy` sets the contrast of each section from its histogram with `AdjustContrast`, cutting a percentage of
the darkest and brightest pixels. To use other percentages for a few sections, run `AdjustContrast` for them, then
lock the result so the script's defaults do not replace it:

1. Make the `Leveled` tiles with the new cutoffs (percent, 0 to 100; the defaults are `0.1` and `0.5`):

   ```bash
   nornir-build AdjustContrast "$VOL" -InputFilter Raw8 -OutputFilter Leveled -InputTransform Prune -Channels TEM -Sections 690 -MinCutoff 2 -MaxCutoff 2
   ```

2. Check the result with `PrintContrast` (step 1 above, `-Sections 690`). On the test data the range moved from
   30-199 to 55-185.
3. Lock the filter:

   ```bash
   nornir-build SetFilterLock "$VOL" -Locked 1 -Sections 690 -Channels TEM -Filters Leveled
   ```

   The next `TEMBuildLegacy` logs `Skipping contrast on existing locked filter <path>` and keeps it.
4. Run `TEMBuildLegacy "$VOL"`, then `TEMAlign`.

A later `SetPruneCutoff` on the section unlocks its filters, and the next build returns it to the default cutoffs;
repeat these steps after a prune change.

From Nornir 1.7.34, `SetContrast` also works on a legacy section. It records the range (intensities of the input
filter) on the histograms `AdjustContrast` reads and unlocks the locked filters built from them, so the next
`TEMBuildLegacy` rebuilds `Leveled` with it; the input filter's own lock is not touched. Before 1.7.34 it changes
nothing (see Troubleshooting).

```bash
nornir-build SetContrast "$VOL" -Sections 690 -Channels TEM -Filters Raw8 -Min 55 -Max 185
```

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `SetContrast does not apply to the crushed filter <path>: crushed filters have no Histogram to hold contrast values. Set its display range with: nornir-build ComputeCodeHistograms <volume> -Sections <sections> -Filters Quantized -Min <low fraction> -Max <high fraction> -Force ...` (Nornir 1.7.34 and later) | A crushed filter's range is `CrushDisplayMin/Max`, not a histogram hint. | Run the command it names (crushed sections, above). `-Min`/`-Max` are cumulative fractions, not intensities. |
| `SetContrast` logs `Select matched nothing; skipping the rest of this step. Pipeline SetContrast, ... Select HistogramNode XPath Histogram` (before 1.7.34) | The same: a crushed filter has no `Histogram` element, and `SetContrast` did nothing. | As above. |
| `SetContrast` on a legacy section runs, but the next build keeps the old range (before 1.7.34) | It writes the hint on the import's `RawDataHistogram`, which `AdjustContrast` does not read. | Use `AdjustContrast` and `SetFilterLock` (legacy sections, above), or Nornir 1.7.34. |
| A new `-DefaultThreshold` has no effect | The recorded cutoff wins. | `SetPruneCutoff`. |
| `ComputeCodeHistograms` changed nothing | The filter already had a histogram. | Add `-Force`. |
| `Skipping contrast on existing locked filter <path>` | `Leveled` is locked. | Expected after a legacy contrast change; unlock with `SetFilterLock -Locked 0` to return to the defaults. |
| `Skipping locked transform <path>` after a new cutoff | The section's `Prune` mosaic is locked. | Unlock it only if you mean to rebuild the mosaic and move its annotations. |
| Annotations sit off the tissue after a new cutoff | The section's mosaic was rebuilt under them. | [Replace a section's mosaic](replace-a-section-mosaic.md) moves annotations with a new mosaic. |
