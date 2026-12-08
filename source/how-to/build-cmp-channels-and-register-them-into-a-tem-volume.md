---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager 3b18a67 scripts/CMPBuild.sh, CMPAlign.sh, CMPIntoTEMAlign.sh (one --then chain each; CMPIntoTEMAlign runs in two parts around AddStos and AddToStosMap; channels '(?!(?i:DAPI|TEM|SEM)$)'; CMPBuild exports to <volume>_Mosaic, CMPAlign to <volume>_Registered)"
  - "nornir:nornir-buildmanager 3b18a67 scripts/CMPIntoTEMBuild.cmd (Windows only; step 1 runs its stages as one chain, plus BuildTilePyramids)"
  - "nornir:nornir-docker 9eb8a73 prod/Dockerfile (CMP*.sh installed in ~/scripts without .sh, on the PATH)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (SelectBestRegistrationChain rewrites FinalStosMap; CreateVikingXML -OutputFile Grid32 before SliceToVolume)"
  - "nornir:nornir-buildmanager 7322184 (release 1.7.42) operations/block.py _remove_rows_of_dropped_sections ('Kept <n> FinalStosMap row(s) not in PotentialRegistrationChain: section <m> has no TEM channel (...); not part of this registration'); scripts/CMPIntoTEMAlign.sh (rerun from CopyStosGroup after every TEMAlign, AddStos/AddToStosMap not repeated)"
  - "Rehearsal 2026-12-08, image ghcr.io/jamesra/nornir:prod-1.7.42, CPU, MQTT off, fresh copies of the same data (TEM 695, 696; CMP 697 from 6750 probe G, -Scale 300; rigid .stos from nornir_imageregistration in place of Pyre): steps 1, 4 and 5 exit 0, two 697 lines; a full TEMAlign kept the row (INFO line above) and stopped at CreateVikingXML#1 with the Grid32 message, exit 1; TEMAlign -start-at RefineSectionAlignment#2 and CMPIntoTEMAlign -start-at CopyStosGroup exit 0, two 697 lines"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ImportPMG -Scale required; ShadeCorrect, Histogram, AdjustContrast, InvertFilter, BuildTilePyramids, Mosaic, Assemble, MosaicReport, CreateStosGroup, AddStos, CopyStosGroup, AddToStosMap, ListStosMap, SliceToVolume)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/pmg.py (file name Slide_Block_[Section_]Initials_Mag_Spot_Probe; section = Section, else Spot; channel = Probe, spaces become _; block TEM; filter Raw8)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py (CorrectTiles: one shading image per section and channel, Correction.png; InvertFilter writes level 1 only)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/tileset.py (brightfield shading: each tile divided by the per-pixel maximum over the section's tiles, scaled to 1)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py (RequireMatch: re.match; the (?i:...) group makes the exclusion ignore case)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosgroup.py (ImportStos: copies the file to <group>/Originals, rescales the mapped side to the control downsample, points the image lines at the volume's images; adds no StosMap mapping)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (BuildSliceToVolumeTransforms registers only the sections in the input StosMap)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py ('CreateVikingXML wrote ... without <n> slice-to-volume transform(s) named by StosMap ...')"
  - "Rehearsal 2026-12-07, image ghcr.io/jamesra/nornir:prod-1.7.38, CPU, MQTT off. CMP data: nornir-testdata PlatformRaw/PMG/6750 (two brightfield sections, probes G and E, 20x), not tissue from an example volume; -Scale 300 is a stand-in. Into-TEM: a copy of the two-section RC2 test volume (sections 695, 696) built with TEMImport, TEMBuild and TEMAlign; the G capture renamed with section 0697. Steps 1, 4 and 5 run exactly as on this page (exit 0; 697 in SliceToVolume.VikingXML); a full TEMAlign afterwards dropped 696-697 from FinalStosMap and 697 from the VikingXML, and the re-add put it back. The hand registration of step 3 was replaced by a rigid .stos written with nornir_imageregistration (Pyre needs a desktop). The light-only chains run (exit 0). Raw8 vs ShadingCorrected tile means checked: no inversion"
  - "Rehearsal 2026-12-07 (scripts): image ghcr.io/jamesra/nornir:prod-1.7.38 with nornir-buildmanager 3b18a67 mounted over it and its CMP*/TEM* scripts installed as in the image, CPU, MQTT off; same data as above. CMPBuild then CMPAlign on the two light sections (exit 0; <volume>_Mosaic and <volume>_Registered written), then the BuildTilePyramids + CreateVikingXML line (exit 0). Into-TEM: step 1 as on this page, CMPIntoTEMAlign -stop-after CreateStosGroup, AddStos, AddToStosMap, CMPIntoTEMAlign -start-at CopyStosGroup (exit 0; two 697 lines in SliceToVolume.VikingXML); a full TEMAlign removed them; AddToStosMap and CMPIntoTEMAlign -start-at CopyStosGroup put them back"
  - "Viking-Net4.8:Clients/VolumeModel/Section.cs, Clients/VolumeModel/Pyramid.cs (a <Pyramid> becomes a channel named by its Name attribute, e.g. G.InvertedLeveledShadingCorrected.Pyramid)"
  - "Not rehearsed: Pyre (step 3) and Viking (step 6); those steps follow Correct a registration in Pyre and View the molecular channels of RC1"
  - "Papers:21311605.pdf (Anderson et al. 2011, Molecular Vision: CMP sections registered with the TEM volume)"
---

# Build light-microscopy (CMP) channels and register them into a TEM volume

Import light-microscope sections probed for small molecules, build their mosaics, and register each one onto its
TEM neighbour, so that Viking draws the molecule over the electron microscope image.

## What it is for

In {term}`CMP` (computational molecular phenotyping), sections cut between the TEM sections are probed with
antibodies against small molecules such as GABA, glycine and glutamate, and imaged with a light microscope. Each
class of cell holds its own mix. Registered onto the TEM volume, a CMP section tells an annotator which molecules a
traced cell holds, so the cell can be classified by its molecular signature as well as by its shape
([View the molecular channels of RC1](view-molecular-channels.md);
[Anderson et al. 2011](https://pubmed.ncbi.nlm.nih.gov/21311605/)).

The registration decides which cell the signal is assigned to. A CMP section that is off by one soma gives every
cell its neighbour's signature, so check the overlay (step 6) before anyone classifies cells with it.

## The scripts

The build appliance has the CMP scripts on the `PATH`, without `.sh`, next to the TEM scripts
([Run the TEM scripts](run-the-tem-scripts.md) covers their arguments, `-start-at` and `-stop-after`):

| Script | Does | This page |
|---|---|---|
| `CMPIntoTEMAlign` | Adds hand-made registrations of the CMP sections to a TEM volume and builds the volume transforms. | Steps 4 and 5 |
| `CMPBuild`, `CMPAlign` | Build and register a series of light sections on their own, without TEM. | {ref}`A light-only series <cmp-light-only-series>` |

Like the TEM scripts, these are templates: `CMPBuild` builds every channel except `DAPI`, `TEM` and `SEM`
(`CMPBuild.sh` 86-91) with the brightfield shading correction. Copy and edit a script when your probes or microscope
need other channels or settings ({ref}`tem-scripts-adapt`).

Importing CMP sections into a TEM volume (`CMPIntoTEMBuild.cmd`) exists only as a Windows script; step 1 gives its
stages as one `nornir-build` chain. On Windows, each script above also has a `.cmd` version with the same stages.

## Before you start

- A TEM volume that `TEMAlign` has registered ([Build a volume](build-a-volume.md)), and a copy of its folder
  ([Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md)). No other run on the volume.
- The CMP capture: one folder per section and probe, each with the `.pmg` file the capture software wrote and its
  tiles. Nornir reads the section number and channel name from the `.pmg` file name:
  `<slide>_<block>_<section>_<initials>_<mag>_<spot>_<probe>.pmg`, for example
  `6750_10677D_0697_WDF_20x_02_G.pmg` is section 697, channel `G`. Without the section part
  (`<slide>_<block>_<initials>_<mag>_<spot>_<probe>.pmg`) the spot number is used as the section number.
- A section number for each CMP section that no TEM section uses, normally its place in the cutting order. A number
  a TEM section already has puts the CMP channel inside that TEM section. Rename the `.pmg` files if needed.
- The pixel size of the light images in nm (RC1's were 70 nm per pixel).
- A shell in the build appliance ([Run the build appliance](run-the-build-appliance.md), step 3), with:

  ```bash
  VOL=/storage4/Volumes/MyVolume
  CAP=/storage4/Captures/MyVolume_CMP
  CH='(?!(?i:DAPI|TEM|SEM)$)'
  ```

  `CH` selects every channel except `DAPI`, `TEM` and `SEM`, in any case (`Dapi` too), as the CMP scripts do.

## 1. Import the CMP sections and build their mosaics

Replace `70` with your pixel size in nm:

```bash
nornir-build \
  ImportPMG "$VOL" "$CAP" -Scale 70 \
  --then ShadeCorrect -Channels "$CH" -Filters Raw8 -OutputFilter ShadingCorrected -Correction brightfield \
  --then Prune -Channels "$CH" -InputFilter ShadingCorrected -Downsample 2 -DefaultThreshold 1.0 \
  --then Histogram -Channels "$CH" -Filters ShadingCorrected -InputTransform Prune -Downsample 2 \
  --then AdjustContrast -Channels "$CH" -InputFilter ShadingCorrected -OutputFilter LeveledShadingCorrected -InputTransform Prune -Gamma 1 \
  --then InvertFilter -Channels "$CH" -InputFilter LeveledShadingCorrected -OutputFilter InvertedLeveledShadingCorrected \
  --then BuildTilePyramids -Channels "$CH" -Filters InvertedLeveledShadingCorrected -Downsample 2,4,8,16,32 \
  --then Mosaic -Channels "$CH" -InputFilter LeveledShadingCorrected -RegistrationDownsample 2 -InputTransform Prune -OutputTransform Grid \
  --then Assemble -Channels "$CH" -Filters '^(ShadingCorrected|InvertedLeveledShadingCorrected)$' -Downsample 1 -NoInterlace -Transform Grid \
  --then MosaicReport -PruneFilter ShadingCorrected -ContrastFilter Raw8 -AssembleFilter ShadingCorrected -AssembleDownsample 1 -Output CMPImageReport
```

What each stage does to the images:

| Stage | Output | Does |
|---|---|---|
| `ImportPMG` | `Raw8` | Copies the tiles in as 8-bit images and places them where the microscope stage recorded them. |
| `ShadeCorrect` | `ShadingCorrected` | Evens out the illumination: each tile is divided by the brightest value seen at each pixel across all the section's tiles. Without it, tile corners and seams would read as changes in the molecule. |
| `Prune` | `Prune` mosaic | Drops tiles with almost no image content. |
| `Histogram`, `AdjustContrast` | `LeveledShadingCorrected` | Stretches each section's grey values between its darkest and brightest few pixels, for placing tiles and for viewing. The stretch differs per section, so don't compare these grey values between sections. |
| `InvertFilter`, `BuildTilePyramids` | `InvertedLeveledShadingCorrected` | Reverses the grey values, so a strongly labelled profile, dark in the microscope, is bright, as Viking draws a channel. `InvertFilter` writes full resolution only, so `BuildTilePyramids` then shrinks it for zooming out in Viking. |
| `Mosaic` | `Grid` mosaic | Places the tiles against each other ([How Nornir builds a volume](../explanation/nornir-tem-pipeline.md)). |
| `Assemble` | section images | One image per section at full resolution, for step 3. |
| `MosaicReport` | `CMPImageReport.html` | A page with each section's mosaic, for step 2. |

The TEM sections are left alone: every stage selects only the CMP channels.

## 2. Check the mosaics

Open `CMPImageReport.html` in the volume folder and look at each CMP section: tiles in place, no seams, no tile
much brighter or darker than its neighbours ([Read the mosaic report](read-the-mosaic-report.md)).

## 3. Register each CMP section to its TEM neighbour in Pyre

The CMP scripts have no automatic step for this registration: it is made by hand in {term}`Pyre`, one CMP section at a time, as in
[Correct a registration in Pyre](correct-a-registration-in-pyre.md) ("Register two images from scratch"):

1. **File → Open Target Image…**: the TEM neighbour's image at {term}`downsample` 16,
   `TEM/<tem section>/TEM/Leveled/Images/016/<tem section>_TEM_Leveled.png`, with the section number in four
   digits (`TEM/0696/TEM/Leveled/Images/016/0696_TEM_Leveled.png`).
2. **File → Open Source Image…**: the CMP section's image,
   `TEM/<cmp section>/<channel>/InvertedLeveledShadingCorrected/Images/001/<cmp section>_<channel>_InvertedLeveledShadingCorrected.png`
   (`TEM/0697/G/InvertedLeveledShadingCorrected/Images/001/0697_G_InvertedLeveledShadingCorrected.png`).
3. Bring the source into place (Pyre page, steps 3 and 4). Use landmarks both images show: blood vessels, nuclei,
   somata, the edges of the layers.
4. **File → Save STOS File…** outside the volume folder, for example `697-696.stos` in
   `/storage4/Volumes/MyVolume_CMPStos`.

The TEM neighbour is the TEM section next to the CMP section in the cutting order, and must be one that `TEMAlign`
registered.

## 4. Add the registrations to the volume

`CMPIntoTEMAlign` runs in two parts, with the registrations added in between. The first part creates the `CMP16`
group; then, for CMP section 697 on TEM section 696:

```bash
CMPIntoTEMAlign "$VOL" -stop-after CreateStosGroup
nornir-build AddStos "$VOL" -File /storage4/Volumes/MyVolume_CMPStos/697-696.stos -StosGroup CMP -ControlSection 696 -ControlChannel TEM -ControlFilter Leveled -ControlDownsample 16 -MappedSection 697 -MappedChannel G -MappedFilter InvertedLeveledShadingCorrected -MappedDownsample 1 -Type Grid
nornir-build AddToStosMap "$VOL" -Name FinalStosMap -ControlSection 696 -MappedSection 697
```

- `AddStos` keeps your file in `TEM/CMP16/Originals` and adds a copy scaled to downsample 16 to the `CMP16` group.
- `AddToStosMap` adds the pair to `FinalStosMap`, the list of pairs the volume is built from; it prints the map.
- For more CMP sections, run `AddStos` and `AddToStosMap` once per section.

## 5. Build the volume transforms

Run the rest of `CMPIntoTEMAlign`:

```bash
CMPIntoTEMAlign "$VOL" -start-at CopyStosGroup
```

It copies the `CMP16` pairs into `Grid16`, the group the volume transforms are built from, then runs `TEMAlign`'s
steps from `SliceToVolume` on (`SliceToVolume`, `ScaleVolumeTransforms`, `LinearizeVolume`, and `CreateVikingXML` for
`SliceToVolume1` and `SliceToVolumeLinear1`), so each CMP section is composed with its TEM neighbour's transform as
the TEM sections are. Check that each CMP section is in the Viking file with a transform:

```bash
grep -o '<stos [^>]*mappedSection="697"[^>]*>' "$VOL/SliceToVolume.VikingXML"
```

Two lines (one for `SliceToVolume1`, one for `SliceToVolumeLinear1`) mean it is registered. Nothing means it is not
in `FinalStosMap`: check step 4.

## 6. Check the overlay in Viking

Publish the volume as usual ([Publish a volume folder to the web server](publish-a-volume-folder-to-the-web-server.md)),
then in Viking ([View the molecular channels of RC1](view-molecular-channels.md) shows each control):

1. Go to the CMP section (**Commands → Go To Location**, **Z:** `697`). It is drawn on its own, in grey.
2. Go to its TEM neighbour (696). In the **Sections** tab, right-click the section, choose **Properties**, open the
   **Channels** tab and choose **Multi-channel**. Keep the TEM channel with **Section** **Selected** in white, and
   add a row for the CMP channel (`G.InvertedLeveledShadingCorrected.Pyramid`, named after the probe and filter)
   with **Section** **Fixed...** and **Fixed #** `697`, in a colour.
3. Zoom to where both images show landmarks (a blood vessel, a row of somata) and compare their edges. A good
   registration puts each labelled soma on one TEM soma, across the whole section, not only in the middle.

If it is off, fix the `.stos` in Pyre, then run steps 4 and 5 again. `AddStos` replaces the pair.

(cmp-after-each-temalign)=

## After each TEMAlign

`TEMAlign` registers only the TEM sections and keeps the CMP pairs in `FinalStosMap`, logging one line:

```text
Kept 1 FinalStosMap row(s) not in PotentialRegistrationChain: section 697 has no TEM channel (697 -> 696); not part of this registration
```

The CMP pairs have no `Grid32` registration, so a full `TEMAlign` stops at its step 7 (`CreateVikingXML#1`) with
`CreateVikingXML wrote <volume>/Grid32.VikingXML without 1 slice-to-volume transform(s) named by StosMap 'FinalStosMap'`
and exit code 1. Finish it from step 8, then repeat step 5 so each CMP section is composed onto the new TEM
transforms:

```bash
TEMAlign "$VOL" -start-at RefineSectionAlignment#2
CMPIntoTEMAlign "$VOL" -start-at CopyStosGroup
```

`AddStos` and `AddToStosMap` need not be repeated.
[Re-register a CMP section after a TEM re-registration](re-register-a-cmp-section-after-a-tem-re-registration.md)
covers every case, with a check for every CMP section at once.

If the TEM sections' registrations changed, check the overlay again (step 6): the CMP section follows its TEM
neighbour.

(cmp-light-only-series)=
## A light-only series

To register a series of light sections to each other, without TEM, use a volume of its own. Build the mosaics,
as in step 1 without the inversion (replace `70` with your pixel size in nm):

```bash
CMPBuild "$VOL" "$CAP" 70
```

`CMPBuild` writes one full-resolution image per section to `${VOL}_Mosaic` and the mosaic report to
`$VOL/ImageReport.html` (step 2). Then register the sections to each other and export registered images. Nornir finds
these pairs itself, as for TEM, at smaller {term}`downsample` levels than TEM uses:

```bash
CMPAlign "$VOL"
```

`${VOL}_Registered` then holds one registered full-resolution image per section. Check the pairs as for TEM
([Find bad section pairs](find-bad-section-pairs.md)). To open the series in Viking, build the smaller tile levels
and write its Viking file, `SliceToVolume.VikingXML`:

```bash
nornir-build BuildTilePyramids "$VOL" -Filters ShadingCorrected -Downsample 2,4,8,16,32 \
  --then CreateVikingXML -OutputFile SliceToVolume -StosGroup SliceToVolume1 -StosMap SliceToVolume
```

(cmp-troubleshooting)=
## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Buildscript ImportPMG: error: the following arguments are required: -Scale` | Step 1 run without a pixel size. | Add `-Scale <nm per pixel>` (step 1). |
| The CMP section is drawn in Viking but does not move with the volume | It is not in `SliceToVolume.VikingXML` with a transform: its pair is not in `FinalStosMap`, or step 5 has not run since the last `TEMAlign`. | Check step 4's `AddToStosMap`, then {ref}`After each TEMAlign <cmp-after-each-temalign>`. |
| `CreateVikingXML wrote <volume>/Grid32.VikingXML without 1 slice-to-volume transform(s) named by StosMap 'FinalStosMap'; ...` from `TEMAlign`, exit code 1 | The volume has CMP pairs, which `TEMAlign` does not register at `Grid32`. | {ref}`After each TEMAlign <cmp-after-each-temalign>`. |
| No section with the CMP number in Viking; the CMP channel is listed in a TEM section | The `.pmg` named a section number a TEM section already had, so the channel went into that section. | Restore the backup, rename the `.pmg` with a free number, and import again. |
