---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/scripts/TEMImport.sh"
  - "nornir:nornir-buildmanager/scripts/TEMBuild.sh"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh"
  - "nornir:nornir-buildmanager/scripts/TEMBuildLegacy.sh"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh"
  - "nornir:nornir-buildmanager/nornir_buildmanager/build.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/registration.py"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), 2026-12-07, CPU, a four-section copy of the Nornir tutorial capture: TEMAlign -stop-after RefineSectionAlignment#2 with Grid32.VikingXML deleted wrote none (exit 0); the CreateVikingXML line above then wrote it with 3 pairs (exit 0)"
---

# Build a volume

Turn a set of SerialEM captures into a registered {term}`volume` that Viking can show, in the order the work is
done: import, build mosaics, check them, register the sections, fix bad pairs, then build the volume.

Each step is one script run in the build appliance. What each stage does to the images, with pictures, is
[What the Nornir TEM pipeline does to the images](../explanation/nornir-tem-pipeline.md). Script options (running
part of a script, legacy sections, import settings) are in [Run the TEM scripts](run-the-tem-scripts.md).

## Before you start

- A shell in the build appliance, inside `tmux`, with the NAS shares mounted:
  [Run the build appliance](run-the-build-appliance.md), step 3.
- The SerialEM capture folder: one `.idoc` per {term}`section`, named with the section number (`0005.idoc` becomes
  section 5).
- Build a volume from one host, and with one script at a time: two pipelines writing the same volume collide.

Set the two folders once in the shell; the commands below use them:

```bash
CAPTURE=/storage4/Captures/MyVolume   # the SerialEM .idoc folder
VOL=/storage4/Volumes/MyVolume        # the volume folder Nornir writes
```

## 1. Import the tiles

```bash
TEMImport "$CAPTURE" "$VOL"
```

`ImportIDoc` copies every {term}`tile` into the volume and writes {term}`VolumeData.xml` at each level. Each tile is
placed where the microscope stage recorded it (the `Stage` {term}`mosaic`). Tiles deeper than 8 bits are stored as
8-bit codes in steps of the detector's own noise (the `Quantized` {term}`filter`), after a brightness correction per
tile, so little real signal is lost. The import does not stretch the contrast; that is set later on the assembled
images.

Re-running the import adds new sections and leaves imported ones alone. Import options (`-Sections`, `-CrushK`,
`-NoCrush`) go after the two folders: [Run the TEM scripts](run-the-tem-scripts.md), import options.

## 2. Build each section's mosaic

```bash
TEMBuild "$VOL"
```

For every crushed section this runs, in order:

1. `Prune`: removes tiles without enough texture to align (blank, bare resin, folds) from the mosaic. The tile files
   stay.
2. `Mosaic`: moves whole tiles until their overlaps agree (Translate), then moves each part of each tile so that
   membranes meet at the seams ({term}`grid` refine). The result is the `Grid` mosaic.
3. `Assemble`: renders each section into one image, at {term}`downsample` 16 and 32, with a mask of where tissue is.
4. `AdjustAssembledContrast`: maps those images to 8 bits over the display range the import recorded, as the
   `Leveled` filter that registration reads.
5. `AssembleTiles` (Nornir 1.7.32 and later): cuts each section's `Grid` mosaic into full-resolution 512 x 512
   tiles of the crushed codes, so Viking can load any region quickly.
6. `MosaicReport`: a report page of the mosaics. (Before Nornir 1.7.35 it runs before `AssembleTiles`.)
7. `CreateVikingXML`: `Mosaic.VikingXML`, which shows each section's mosaic in Viking.

Sections imported with `-NoCrush` (and volumes imported before crushing) are skipped: build them with
`TEMBuildLegacy "$VOL"` ({ref}`tem-legacy-sections`).

## 3. Check the mosaics

1. Open `MosaicReport.html` in the volume folder. Look for sections with many pruned tiles or a patchy assembled
   image.
2. Look for sections whose mosaic was flagged for review: the Translate step writes a report beside each mosaic and
   marks a section whose tile blocks may be joined in the wrong place (`NeedsReview="1"` on its transform in
   `VolumeData.xml`):

   ```bash
   grep -rl 'NeedsReview="1"' "$VOL" --include=VolumeData.xml
   ```

3. Fix a misjoined block with a manual offset, then run `TEMBuild "$VOL"` again; only the changed sections are
   rebuilt: [Fix a section's tile placement with manual
   offsets](fix-tile-placement-with-manual-offsets.md).

A mosaic error here becomes a broken membrane or a doubled structure that a tracer can follow into the wrong cell, so
fix mosaics before registering sections.

## 4. Register neighbouring sections

```bash
TEMAlign "$VOL" -stop-after RefineSectionAlignment#2
```

This runs the section-pair half of `TEMAlign`:

1. `CreateBlobFilter`: turns fine texture into large shapes that survive shrinking (the {term}`blob filter`).
2. `AlignSections`: tries a range of rotations and shifts of each section against its neighbour at downsample 64
   and keeps the best (the `StosBrute64` {term}`StosGroup`).
3. `AssembleStosOverlays`: overlay pictures of each pair.
4. `SelectBestRegistrationChain`: picks which neighbour each section registers to ({ref}`diagram <nornir-registration-chain>`).
5. `RefineSectionAlignment`, twice: moves each point of a grid over the pair to match locally, at downsample 32
   (`Grid32`) and then 16 (`Grid16`).

From Nornir 1.7.38 `TEMAlign` writes `Grid32.VikingXML` near its end, so this partial run does not write it. To
page through the `Grid32` pairs in Viking before step 6, write it yourself:

```bash
nornir-build CreateVikingXML "$VOL" -StosGroup Grid32 -StosMap FinalStosMap -OutputFile Grid32
```

In 1.7.37 and earlier the partial run wrote it.

Each pair's result is a {term}`slice-to-slice transform` (`.stos` file).

## 5. Check the pairs and fix the bad ones

1. Look at the overlays, or page through `Grid32.VikingXML` in Viking: membranes should continue from one section to
   the next.
2. Fix each wrong pair by hand: [Correct a registration in Pyre](correct-a-registration-in-pyre.md). That page ends
   with the command that re-runs the refines with your fix.

A neurite is followed from section to section, so a wrong pair becomes a wrong connection in the circuit. Do not go
on to step 6 while pairs are still being fixed: it rewrites the volume transforms.

## 6. Build the volume

```bash
TEMAlign "$VOL" -start-at SliceToVolume
```

1. `SliceToVolume`: keeps the {term}`center section` fixed and maps every other section onto it through the chain
   of pairs, one {term}`slice-to-volume transform` per section, at downsample 16.
2. `ScaleVolumeTransforms` and `LinearizeVolume`: the same mapping at full resolution (`SliceToVolume1`), and a
   variant blended toward a rigid fit (`SliceToVolumeLinear1`).
3. `CreateVikingXML`: `SliceToVolume.VikingXML`, the file Viking opens; it offers both transform groups.
4. `MosaicToVolume`, `Assemble`, `MosaicReport` and `ExportImages`: registered images of every section at
   downsample 32 (`Registered_*` channels, exported to `$VOL/Registered`) and a volume report. On crushed sections
   this needs Nornir 1.7.32 or later; with 1.7.31 `Assemble` only logs
   `WARNING ... Input filter .../Leveled has no tile pyramid` and no `Registered` folder is written. The volume itself
   (step 7) is not affected.

Existing results are reused by checksum, so re-running a script only redoes what changed.

## 7. Open it in Viking

Viking reads `SliceToVolume.VikingXML` from the volume's web server. Annotators open a volume as in
[Connect to a volume](connect-to-a-volume.md).

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| A section's tile blocks are joined in the wrong place; `NeedsReview="1"` | The stage positions were off by more than Translate searches. | A manual offset (step 3). |
| A section is rotated or shifted against its neighbours in `Grid32` | The brute-force search chose a wrong pose (torn or folded section). | [Correct a registration in Pyre](correct-a-registration-in-pyre.md). |
| A script stops with an error | See {ref}`tem-scripts-troubleshooting`. | |
