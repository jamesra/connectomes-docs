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
  - "nornir:nornir-buildmanager 4e9becf (TEMAlign.sh: CreateVikingXML -OutputFile Grid32 right after AssembleStosOverlays -StosGroup Grid, so -stop-after RefineSectionAlignment#2 writes Grid32.VikingXML; its test tests/pipeline/test_temalign_vikingxml_rerun.py checks that)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py at 29ceea6 (_raise_if_every_pose_ambiguous: AlignSections/StosBrute stops with AllBrutePosesAmbiguousError after writing every pair; BruteWeight recorded on the transform)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.41, 2026-12-07, CPU, MQTT off, operator walk on a fresh copy of nornir-testdata PlatformRaw/IDOC/RC2_4Square sections 691, 693-695 (4 tiles each): TEMImport, TEMBuild, TEMAlign -stop-after RefineSectionAlignment#2, TEMAlign -start-at SliceToVolume, all exit 0; section folders named 691 with 1.idoc became sections 0691 under TEM/; ambiguous-pose ERROR line in the errors file; overlays in TEM/Grid32; Cropping warning once per section"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.43, 2026-12-08, CPU, MQTT off, operator walk on a fresh copy of nornir-testdata PlatformRaw/IDOC/RC2_4Square sections 691, 693-695: the six steps as written, all exit 0; four runs wrote four log-<time>-Errors.txt files, the ambiguous-pose line in the first TEMAlign run's"
---

# Build a volume

Turn a set of SerialEM captures into a registered {term}`volume` that Viking can show, in the order the work is
done: import, build mosaics, check them, register the sections, fix bad pairs, then build the volume.

Each step is one script run in the {term}`build appliance`. What each stage does to the images, with pictures, is
[What the Nornir TEM pipeline does to the images](../explanation/nornir-tem-pipeline.md). Script options (running
part of a script, legacy sections, import settings) are in [Run the TEM scripts](run-the-tem-scripts.md).

## Before you start

- A shell in the build appliance, inside `tmux`, with the NAS shares mounted:
  [Run the build appliance](run-the-build-appliance.md), step 3.
- The SerialEM capture folder: one subfolder per {term}`section`, named with the section number, holding that
  section's `.idoc`, its tiles and the SerialEM `.log`. The folder name sets the section number (`0005` or `5`
  becomes section 5, `0005_EggID4567` too); the `.idoc` file name does not matter (`1.idoc` is common). A letter
  after the number marks a {term}`recapture` (`0005B`); of several folders with one number, the highest letter is
  imported ([Rebuild one section after replacing its tiles](rebuild-one-section-after-replacing-its-tiles.md)). For an MRC, DM4 or plain-image capture, use
  [Import from DM4, MRC or a plain image folder](import-from-dm4-mrc-or-a-plain-image-folder.md) instead of step 1;
  it says which build to run next.
- Build a volume from one host, and with one script at a time: two pipelines writing the same volume collide.
- Time: on a full volume the steps run for hours (about 14 h for brute force and 20 h for refine on 1250 pairs).
  [Disk space and run time for a volume](../reference/volume-disk-space-and-run-time.md) lists what a build needs.

Set the two folders once in the shell; the commands below use them:

```bash
CAPTURE=/mnt/volumes/Captures/MyVolume   # the SerialEM .idoc folder
VOL=/mnt/volumes/MyVolume                # the volume folder Nornir writes
```

Both are paths inside the appliance: `/mnt/volumes` stands for a share mounted there
([Run the build appliance](run-the-build-appliance.md), step 2); use your own mount, or a folder under
`/projects/<topic>`.

## 1. Import the tiles

```bash
TEMImport "$VOL" "$CAPTURE"
```

`ImportIDoc` copies every {term}`tile` into the volume and writes {term}`VolumeData.xml` at each level. Sections go
in `$VOL/TEM/<section>/` (`TEM` is the {term}`block`, and each section's channel is `TEM` too, so section 5's
files are in `$VOL/TEM/0005/TEM/`). Each tile is
placed where the microscope stage recorded it (the `Stage` {term}`mosaic`). Tiles deeper than 8 bits are stored as
8-bit codes in steps of the detector's own noise (the {term}`Quantized` {term}`filter`), after a brightness correction per
tile, so little real signal is lost. The import does not stretch the contrast; that is set later on the assembled
images.

Re-running the import adds new sections and leaves imported ones alone. Import options (`-Sections`, `-CrushK`,
`-NoCrush`) go after the two folders: [Run the TEM scripts](run-the-tem-scripts.md), import options.

## 2. Build each section's mosaic

```bash
TEMBuild "$VOL"
```

The scripts are templates for SerialEM TEM captures; for another microscope or camera,
[adapt a copy](run-the-tem-scripts.md#tem-scripts-adapt).

For every quantized section this runs, in order:

1. `Prune`: removes tiles without enough texture to align (blank, bare resin, folds) from the mosaic. The tile files
   stay.
2. `Mosaic`: moves whole tiles until their overlaps agree (Translate), then moves each part of each tile so that
   membranes meet at the seams ({term}`grid` refine). The result is the `Grid` mosaic.
3. `Assemble`: renders each section into one image, at {term}`downsample` 16 and 32, with a mask of where tissue is.
4. `AdjustAssembledContrast`: maps those images to 8 bits over the display range the import recorded, as the
   `Leveled` filter that registration reads.
5. `AssembleTiles`: cuts each section's `Grid` mosaic into full-resolution 512 x 512
   tiles of the quantized codes, so Viking can load any region quickly.
6. `MosaicReport`: a report page of the mosaics.
7. `BuildTilePyramids`: makes tile level 32 from the finer levels, so `Mosaic.VikingXML` lists it from the first run.
8. `CreateVikingXML`: `Mosaic.VikingXML`, which shows each section's mosaic in Viking.

Sections imported with `-NoCrush` (and volumes imported before quantizing) are skipped: build them with
`TEMBuildLegacy "$VOL"` ({ref}`tem-legacy-sections`).

## 3. Check the mosaics

1. Open `MosaicReport.html` in the volume folder (a plain HTML file: open it from a computer that can read the
   volume folder, as the appliance has no browser). Look for sections with many pruned tiles or a patchy assembled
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

This runs the section-pair half of {term}`TEMAlign`:

1. `CreateBlobFilter`: turns fine texture into large shapes that survive shrinking (the {term}`blob filter`).
2. `AlignSections`: tries a range of rotations and shifts of each section against its neighbour at downsample 64
   and keeps the best (the `StosBrute64` {term}`StosGroup`).
3. `AssembleStosOverlays`: overlay pictures of each pair.
4. `SelectBestRegistrationChain`: picks which neighbour each section registers to ({ref}`diagram <nornir-registration-chain>`).
5. `RefineSectionAlignment`, twice: moves each point of a grid over the pair to match locally, at downsample 32
   (`Grid32`) and then 16 (`Grid16`).

Right after the first refine it writes `Grid32.VikingXML`, so you can page through the `Grid32` pairs in Viking
before step 6.

Each pair's result is a {term}`slice-to-slice transform` (`.stos` file).

## 5. Check the pairs and fix the bad ones

1. Read the run's errors file. Each script run writes its own `$VOL/logs/log-<time>-Errors.txt`; the newest is
   this run's:

   ```bash
   cat "$(ls -t "$VOL"/logs/*-Errors.txt | head -n 1)"
   ```

   A line
   `StosBrute: <n> ambiguous pose(s) (weight < 3.0): <pairs>` names pairs whose brute-force pose did not clearly
   beat the others: check those first. It is an ERROR line, but the run went on and exits 0, unless every chosen pair is ambiguous: then the run stops after
   writing the pairs (see Troubleshooting)
   ([Read the errors file: which ERROR lines are expected](read-the-errors-file-which-error-lines-are-expected.md)).
2. Look at the overlays, `$VOL/TEM/Grid32/overlay_<mapped>-<control>_*.png` (one per pair; open them from a computer
   that can read the volume folder), or page through `Grid32.VikingXML` in Viking: membranes should continue from one section to the next.
3. Fix each wrong pair by hand in {term}`Pyre`, a desktop program that runs on a Windows PC, not in the appliance:
   [Correct a registration in Pyre](correct-a-registration-in-pyre.md). That page ends
   with the command that re-runs the refines with your fix.

A neurite is followed from section to section, so a wrong pair becomes a wrong connection in the circuit. Do not go
on to step 6 while pairs are still being fixed: it rewrites the volume transforms.

## 6. Build the volume

```bash
TEMAlign "$VOL" -start-at SliceToVolume
```

1. `SliceToVolume`: keeps the {term}`center section` fixed and maps every other section onto it through the chain
   of pairs, one {term}`slice-to-volume transform` per section, at downsample 16.
2. `ScaleVolumeTransforms` and {term}`LinearizeVolume`: the same mapping at full resolution ({term}`SliceToVolume1`), and a
   variant blended toward a rigid fit ({term}`SliceToVolumeLinear1`).
3. `CreateVikingXML`: `SliceToVolume.VikingXML`, the file Viking opens; it offers both transform groups.
4. `MosaicToVolume`, `Assemble`, `MosaicReport` and `ExportImages`: registered images of every section at
   downsample 32 (`Registered_*` channels, exported to `$VOL/Registered`) and a {term}`volume report`
   (`VolumeReport.html`). `Assemble` logs `WARNING ... Cropping assembled image to volume boundary` once per
   section: expected, every registered image is cut to the same size.

Existing results are reused by checksum, so re-running a script only redoes what changed.

## 7. Open it in Viking

1. Check the volume: [Check a finished volume before publishing it](check-a-finished-volume-before-publishing-it.md).
2. Copy the volume folder to the web server: [Publish a volume folder to the web
   server](publish-a-volume-folder-to-the-web-server.md). Viking reads `SliceToVolume.VikingXML` from there.
3. Open it as annotators do: [Connect to a volume](connect-to-a-volume.md).

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| A section's tile blocks are joined in the wrong place; `NeedsReview="1"` | The stage positions were off by more than Translate searches. | A manual offset (step 3). |
| A section is rotated or shifted against its neighbours in `Grid32` | The brute-force search chose a wrong pose (torn or folded section). | [Correct a registration in Pyre](correct-a-registration-in-pyre.md). |
| A script stops with an error | See {ref}`tem-scripts-troubleshooting`. | |
| `StosBrute <group>: every one of the <n> pair(s) has an ambiguous pose (weight < 3), so the poses are likely wrong and later stages would refine from them:`, then one line per pair `<pair>: angle <a> deg, weight <w>`, then `The .stos files are written. Place a Manual .stos for these pairs in <group folder>/Manual, or rerun AlignSections with other brute settings (-Method, -AngleRange, -Downsample).`; the run exits non-zero | Every pair the run chose registered below the weight threshold, so none has a clearly best pose and a refine would start from poses that are probably all wrong. The `.stos` files are written, so you can look at them. Pairs without a recorded weight do not count as ambiguous until they are recomputed; one pair with a clear pose keeps the per-pair `ambiguous pose` warnings only. | Open the overlays of the listed pairs ([Find bad section pairs](find-bad-section-pairs.md)). Place a Manual `.stos` for each ([Correct a registration in Pyre](correct-a-registration-in-pyre.md)), or rerun `AlignSections` with another `-Method`, `-AngleRange` or `-Downsample` ([Narrow the brute-force search](narrow-the-brute-force-search-with-anglerange-and-noflipcheck.md)). |
