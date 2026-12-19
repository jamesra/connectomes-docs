---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ImportMRC: -ext, -Min, -Max, -CameraBpp, -NoCrush, -CrushK, -CropTo, no -Sections; ImportDM4: -ext, -Sections, -overlap; ImportImages: -Scale required, -ext; BuildImagePyramids)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/mrc.py (block and channel TEM; one MRC per section, SelectOneFilePerSection; folders with spaces renamed (GetPathsWithoutSpaces); HealthProblem 'UNHEALTHY ... section skipped'; pixel size from the header; tile places from the extended header's stage positions; every tile flipped top to bottom (flip_ud_for_section); FlipList.txt sections keep stage Y as is (invert_y_for_section, 3f25721), recorded as InvertY='0' on the Stage node; a FlipList.txt change after import cleans and rewrites Stage (_clean_stage_if_invert_y_changed, 5443562, release 1.7.41), KeepPreviousStageMosaic restores the old bytes, a locked Stage is kept; crushed tiles in Quantized; -NoCrush and 8-bit stacks in Raw8, 8-bit, through _ConvertSingleImageToFile with the section's Min/Max/Gamma from the histogram or ContrastOverrides.txt and the gain divided first (3bf419a); float stacks without -CameraBpp take the histogram over the sampled tiles' range (f459bec); a Raw16 filter is left alone; -CropTo crops square frames symmetrically; a changed crop border cleans and re-exports the filter and Stage (_clean_if_crop_border_changed, f8be529), a locked filter keeps its tiles; BuildScriptSummary lines)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/xcontainerelementwrapper.py ('Removing link to <path>: the folder no longer exists')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py, config/Pipelines.xml (Prune's FilterNode Select Required='Any': _RaiseIfAnyRequiredSelectNeverMatched)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/shared.py (ParseMetadataFromFilename: section number, optional version letter; CameraBppForImport message; CropBorderForFrame messages; CRUSHED_FILTER_NAME Quantized)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/dm4.py (file name <name>_<tile>_<anything>_<section>; block and channel SEM; 16-bit tiles only, written unchanged as 16-bit PNG in Raw16; pixel size and unit from the file; tile places from the montage grid and overlap, or -overlap; a FlipList.txt or ContrastOverrides.txt entry for the section stops the import; error messages)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/sectionimage.py, filenameparser.py (file name <section>_<channel>[_<filter>[_<downsample>]], ParseFilename strict=True: a leftover part raises 'Too many underscores'; block named after the folder holding the image; filter Imported; the file is copied unchanged into an image set; names containing 'histogram' skipped)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/serialem_utils.py (TryAddLogs: 'NO LOG FILE FOUND FOR CAPTURE')"
  - "nornir:nornir-buildmanager/scripts/TEMBuild.sh, TEMBuildQuantized.sh, TEMBuildLegacy.sh (TEMBuild builds Quantized, TEMBuildLegacy builds Raw8; both -Channels TEM)"
  - "Rehearsal 2026-12-07, image ghcr.io/jamesra/nornir:prod-1.7.38, CPU, MQTT off, on copies under a scratch folder. MRC: nornir-testdata PlatformRaw/MRC/SmallMouse (sections 1 and 2, 16 frames of 4096 x 4096 each): ImportMRC then TEMBuild (exit 0; Errors file holds one Translate review line for section 2); -CropTo 4080 gave 4080 x 4080 tiles; -CameraBpp 14 without -NoCrush stopped with the message below. DM4: nornir-testdata PlatformRaw/DM4/Neitz (sections 476 and 477, four tiles each): ImportDM4 then the SEM chain on this page (exit 0, empty Errors file). Plain images: two 8-bit greyscale PNGs from nornir-testdata PlatformRaw/PNG/6872 renamed 0001_LM.png and 0003_LM.png, ImportImages -Scale 280 (a stand-in), then BuildImagePyramids and the registration chain on this page (exit 0). The test data are not tissue from an example volume and the pixel size of the PNGs is not known"
  - "Rehearsal 2026-12-07, image ghcr.io/jamesra/nornir:prod-1.7.40, CPU, MQTT off, copies of SmallMouse: ImportMRC -NoCrush gave 8-bit (mode L) tiles in Raw8 and 'Tiles in Raw8: build with TEMBuildLegacy.', then TEMBuildLegacy exit 0 (with --shm-size 8g); a Raw16 volume imported -NoCrush by prod-1.7.39, imported again -NoCrush by 1.7.40: Raw8 added beside Raw16; the Raw16 folders deleted and imported again: 'Removing link to ... Raw16: the folder no longer exists', no Raw16 in VolumeData.xml; section 2 crushed, imported again with -CropTo 4080 ('re-exporting ... from 0 to 8', 4080 x 4080 tiles), with the filter locked and another -CropTo (warning and errors-file line above, tiles kept)"
  - "Rehearsal 2026-12-07, the published Nornir image (prod-1.7.41), CPU, MQTT off, a copy of SmallMouse section 2: ImportMRC; FlipList.txt listing 2 added, ImportMRC again ('Tile gains changed', 'rewriting Stage.mosaic because FlipList.txt now lists the section', InvertY='0', new Stage.mosaic); again unchanged (Stage.mosaic bytes kept); FlipList.txt removed ('now does not list', Stage.mosaic byte-identical with the first import, no InvertY); listed again with Stage locked (SetMosaicLock): 'Could not delete resource with locked flag set', Stage kept, tiles crushed again ('Tile gains changed')"
  - "James, q001223 (2026-12-07, via the Docs RC): crushing never uses -CameraBpp; -CameraBpp belongs to -NoCrush only; floating-point stacks are not a supported crush workflow"
  - "Not rehearsed: a DM4 file deeper or shallower than 16 bits, an anisotropic DM4 pixel, an MRC with a truncated file, Viking opening the results"
---

# Import from DM4, MRC or a plain image folder

Bring images that are not a SerialEM `.idoc` capture into a Nornir {term}`volume`: SerialEM `.mrc` stacks
(`ImportMRC`), Digital Micrograph `.dm4` montage tiles (`ImportDM4`), or one finished image per {term}`section`
(`ImportImages`), and check each import before you build on it.

{term}`TEMImport` reads only `.idoc` captures ([Run the TEM scripts](run-the-tem-scripts.md)). The importers on this page
are run with `nornir-build` directly. Each one decides three things that every later step inherits: the pixel size,
where each tile starts, and how the grey values are stored. A wrong pixel size makes every length, area and
synapse-to-synapse distance measured in the volume wrong by the same factor, and a wrong starting place can make the
mosaic join tiles that do not belong together. So check them right after the import (step 3), while a fix is only a
new import.

## Before you start

- A shell in the {term}`build appliance` ([Run the build appliance](run-the-build-appliance.md), step 3).
- The capture on a share the appliance can read, and a folder for the new volume.
- A backup of the volume if you import into one that already holds sections
  ([Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md)).

In the appliance:

```bash
VOL=/storage4/Volumes/MyVolume
CAPTURE=/storage4/Captures/MyVolume
```

Progress goes to the [build dashboard](watch-builds-on-the-dashboard.md); `export NORNIR_MQTT_ENABLE=0` keeps a test
import off it.

## 1. Name and arrange the files

Each importer reads the section number from the file name. Rename before importing, not after.

| Importer | Files | Name | Example |
|---|---|---|---|
| `ImportMRC` | One `.mrc` stack per section, anywhere below `$CAPTURE` | Starts with the section number, then an optional version letter | `0005.mrc` or `5.mrc` is section 5; `0347B.mrc` is a {term}`recapture` of 347 |
| `ImportDM4` | One `.dm4` file per tile, anywhere below `$CAPTURE` | `<name>_<tile>_<anything>_<section>.dm4` | `Glumi1_3VBSED_stack_03_slice_0476.dm4` is tile 3 of section 476 |
| `ImportImages` | One image per section and {term}`channel`, in a subfolder of `$CAPTURE` | `<section>_<channel>[_<filter>[_<downsample>]].png` | `0001_LM.png` is section 1, channel `LM` |

- **{term}`MRC`:** when two files name the same section, the higher version letter is imported, then the later file; the
  log says `Section <n>: importing <file>, skipping <file> (higher version wins, then later creation date)`. A folder
  whose name has a space is renamed on the share (the space removed) before import.
- **DM4:** the tile number sets the tile's place in the montage grid, row by row. A copied file such as
  `..._slice_0476 (copy).dm4` stops the import (troubleshooting); move it out first.
- **Plain images:** the subfolder's name becomes the {term}`block` name (`$CAPTURE/LM/0001_LM.png` goes into block
  `LM`). A third part is the {term}`filter` name and a fourth the {term}`downsample` level, which must be an integer.
  Every part must fill one of these fields: a fifth part, or a fourth that is not an integer, stops the import
  (troubleshooting). Files with `histogram` in the name are skipped.

## 2. Run the import

### MRC stacks

```bash
nornir-build ImportMRC "$VOL" "$CAPTURE"
```

What it does to the images:

- **Pixel size** comes from the MRC header. **Tile places** come from the stage positions SerialEM wrote into the
  stack, as for an `.idoc` capture.
- **Every tile is flipped top to bottom.** SerialEM stores rows from the bottom up; the flip makes the tiles match
  the orientation of the rest of Nornir.
- **`FlipList.txt`** at the top of `$CAPTURE` (one section number per line) mirrors a listed section's tile places top to
  bottom, as for an `.idoc` capture: its tiles keep the flip above, and its `Stage.mosaic` takes the stage's Y axis
  as it is. The log names each listed section: `Section 2 is in FlipList.txt: Stage Y is not inverted`.
  To change the list for a section already imported, edit `FlipList.txt` and run the import again. The import
  writes the section's `Stage.mosaic` again to match and solves its tile gains again for the new places:

  ```text
  --- Tile gains changed (263a7472c0c9fdf30fdb77b7b37a574e -> 06027ae9a1e76940791816e795bbc113): the section is crushed again
  Section 2: rewriting Stage.mosaic because FlipList.txt now lists the section (stage Y not inverted)
  ```

  Everything built on the old stage mosaic is rebuilt by the next {term}`TEMBuild`. Taking the section off the list again
  gives back its original `Stage.mosaic`, byte for byte. A locked `Stage` is kept, with the warning
  `Could not delete resource with locked flag set: <path>`, but its tiles are still quantized again with the gains of
  the new places unless their filter is locked too; to keep a section as it is, lock both
  ([Lock and unlock a mosaic or section by hand](lock-and-unlock-a-mosaic-or-section.md)).
- **Grey values** of 16-bit stacks are stored as quantized codes in the `Quantized` filter, as for `TEMImport`
  ([How Nornir builds a volume](../explanation/nornir-tem-pipeline.md)): steps of the camera's own noise, so
  nothing a tracer can see is lost. 8-bit stacks are not quantized: their contrast is stretched to the section's
  display range and stored as 8-bit tiles in `Raw8`. Floating-point stacks quantization to few grey levels: import them with
  `-NoCrush`.
- **The cache files** (`Histogram-<n>.gains.json`, `Histogram-<n>.noise.json`) are written beside each `.mrc`
  unless you set `NORNIR_IMPORT_CACHE_PATH`
  ([Keep import caches off an archived capture](keep-import-caches-off-an-archived-capture.md)).

The import takes one of two paths. They share no settings except `-CropTo`, `-Min` and `-Max`:

- **Quantized (the default):** noise-step codes in `Quantized`, built with `TEMBuild`. The camera's bit depth plays no
  part: the codes come from the measured noise and the raw counts.
- **`-NoCrush`:** each tile is divided by its brightness gain, then the section's display range (from its histogram,
  or its `ContrastOverrides.txt` line: min, max, gamma) is stretched over 0 to 255, the stretch `TEMImport -NoCrush`
  uses. Stored as 8-bit tiles in `Raw8`, built with `TEMBuildLegacy`.

| Option | Path | Default | Use |
|---|---|---|---|
| `-CropTo 4080` | Both | 0 (no crop) | Cuts every frame to this many pixels square, the same border off each side, for cameras that write an artefact border. Frames already that size are left alone, so one setting suits a volume that mixes frame sizes. Tile places move with the crop. Importing again with another value exports the section's tiles and `Stage.mosaic` again (below). |
| `-Min`, `-Max` | Both | 0.0001, 0.9999 | The share of darkest and brightest pixels left out of the display range. |
| `-CrushK` | Quantized | 2.5 | Quantization step in noise sigmas, as for `TEMImport`. |
| `-NoCrush` | `-NoCrush` | off | Chooses the `-NoCrush` path. A floating-point stack's histogram spans the pixel values of a sample of its tiles, unless `-CameraBpp` or a `ContrastOverrides.txt` line is given. |
| `-CameraBpp 14` | `-NoCrush` only | none | The camera's real bit depth, which bounds the stretch. Given without `-NoCrush`, the import stops (troubleshooting). |

`ImportMRC` has no `-Sections` option: it imports every `.mrc` below `$CAPTURE`. To import a few sections, point it at a
folder that holds only those stacks.

The import ends with one line per filter it wrote, naming the build script for step 4:
`Tiles in Quantized: build with TEMBuild.` or `Tiles in Raw8: build with TEMBuildLegacy.`

**Changing `-CropTo` after the import.** Import again with the new value. Each section whose tiles were cut with
another border is exported again, tiles and `Stage.mosaic`, and everything built on them is rebuilt by the next
`TEMBuild` or `TEMBuildLegacy`. The log says, per section:

```text
Section 2: re-exporting the tiles and Stage.mosaic because the crop border changed from 0 to 8
```

A section whose filter is locked keeps its tiles and its `Stage.mosaic`, and the log says
`Locked filter keeps tiles exported with a crop border of 0, not 8: <path>`
([Lock and unlock a mosaic or section by hand](lock-and-unlock-a-mosaic-or-section.md)).

**Sections with a `Raw16` filter.** A volume can hold `-NoCrush` sections whose tiles are 16-bit in a `Raw16` filter.
No TEM build script reads `Raw16`, and import leaves it as it is. To build such a section with `TEMBuildLegacy`, import
it again with `-NoCrush`: the import adds `Raw8` beside `Raw16`. Then remove the `Raw16` folders:

```bash
rm -r "$VOL"/TEM/*/TEM/Raw16
```

The next import or build of those sections drops them from `VolumeData.xml` and logs
`Removing link to <path>/Raw16: the folder no longer exists (...)` once per section.

### DM4 montage tiles

```bash
nornir-build ImportDM4 "$VOL" "$CAPTURE"
```

What it does to the images:

- **Pixel size** comes from each file, in the unit the file records (nm, µm, Å and others are converted to nm).
- **Tile places** come from the montage grid in the file: tile `n` goes to row `n // columns`, column
  `n % columns`, spaced by the tile size less the overlap the file records. `-overlap 10,20` (X %, Y %) overrides
  the recorded overlap; use it when the montage was captured with another overlap than the file says.
- **Grey values** are copied unchanged into 16-bit PNG tiles in the `Raw16` filter. No contrast is applied and
  nothing is flipped; a section listed in `FlipList.txt` or in `ContrastOverrides.txt` stops the import.
- Everything goes into block `SEM`, channel `SEM`, not `TEM`.

`-Sections 476,477` imports only those sections.

### One image per section

Give the pixel size in nm; the importer cannot read it from a PNG:

```bash
nornir-build ImportImages "$VOL" "$CAPTURE" -Scale 280
```

Each image is copied unchanged into an {term}`image set` in the `Imported` filter. There are no tiles and no
{term}`mosaic`: the image is the section. `-ext tif` imports `.tif` files instead of `.png`.

## 3. Check the import

1. The errors file is empty, or holds only lines you expect
   ([Read the errors file](read-the-errors-file-which-error-lines-are-expected.md)):

   ```bash
   cat "$(ls -t "$VOL"/logs/*-Errors.txt | head -n 1)"
   ```

2. Every section is there. Replace `TEM` with `SEM` for DM4, or with your folder name for plain images:

   ```bash
   ls "$VOL/TEM"
   ```

3. The pixel size is right, for one section of each capture session:

   ```bash
   grep -h 'UnitsPerPixel' "$VOL"/TEM/0001/TEM/VolumeData.xml
   ```

   Compare it with the microscope's record. RC1's TEM tiles are 2.18 nm per pixel; the MRC test data read 2.176.
4. Every tile arrived (MRC and DM4). The number of tiles in the {term}`stage` mosaic and on disk must agree:

   ```bash
   grep number_of_images "$VOL/TEM/0001/TEM/Stage.mosaic"
   ls "$VOL"/TEM/0001/TEM/*/TilePyramid/001 | grep -c '\.png$'
   ```

   For an MRC stack the count is the number of frames in the stack. A missing DM4 tile leaves a gap in the grid.

## 4. Build the mosaics

| Imported as | Build with |
|---|---|
| MRC, quantized (`Quantized`) | `TEMBuild "$VOL"` ([Run the TEM scripts](run-the-tem-scripts.md)) |
| MRC with `-NoCrush`, or an 8-bit stack (`Raw8`) | `TEMBuildLegacy "$VOL"` |
| DM4 (`Raw16`, channel `SEM`) | The chain below. `TEMBuild` and `TEMBuildLegacy` build only channel `TEM`. |
| Plain images | No mosaic; go to step 5. |

For DM4 tiles:

```bash
nornir-build \
  Prune "$VOL" -Channels SEM -InputFilter Raw16 -Downsample 4 -DefaultThreshold 10.0 \
  --then Histogram -Channels SEM -Filters Raw16 -InputTransform Prune -Downsample 4 \
  --then AdjustContrast -Channels SEM -InputFilter Raw16 -OutputFilter Leveled -InputTransform Prune \
  --then Mosaic -Channels SEM -InputFilter Leveled -RegistrationDownsample 4 -InputTransform Prune -OutputTransform Grid \
  --then Assemble -Channels SEM -Filters Leveled -Downsample 8,16,32 -NoInterlace -Transform Grid \
  --then MosaicReport -PruneFilter Raw16 -ContrastFilter Raw16 -AssembleFilter Leveled -AssembleDownsample 16 -Output MosaicReport
```

This is `TEMBuildLegacy`'s chain with the channel and filter changed. `AdjustContrast` sets each section's display
range from its histogram and writes the 8-bit `Leveled` tiles that the mosaic and registration read; the `Raw16`
tiles keep the full camera range. Then read `MosaicReport.html` ([Read the mosaic report](read-the-mosaic-report.md)).
To run it again for later sections, keep it as an edited copy of `TEMBuildLegacy` ({ref}`tem-scripts-adapt`).

## 5. Register the sections

MRC volumes register with {term}`TEMAlign` as usual ([Build a volume](build-a-volume.md)). For DM4 and plain-image volumes,
copy `TEMAlign` and change `-Channels` on `CreateBlobFilter` and `AlignSections` (it selects channel `TEM`), and the
filter names to yours ({ref}`tem-scripts-adapt`); the chain below shows the stages with their options. For plain
images, first build the smaller {term}`pyramid levels <pyramid level>` the registration needs, then register:

```bash
nornir-build BuildImagePyramids "$VOL" -Channels LM -Filters Imported -Downsample 1,2,4,8 -NoInterlace
nornir-build \
  CreateBlobFilter "$VOL" -Channels LM -InputFilter Imported -OutputFilter Blob -Levels 2,4,8 -Radius 7 -Median 5 -Max 3 \
  --then AlignSections -Channels LM -Filters Blob -Downsample 8 -OutputStosMap PotentialRegistrationChain \
  --then SelectBestRegistrationChain -StosGroup StosBrute -Downsample 8 -InputStosMap PotentialRegistrationChain -OutputStosMap FinalStosMap \
  --then RefineSectionAlignment -Filters Imported -InputGroup StosBrute -InputDownsample 8 -OutputGroup Grid -OutputDownsample 2 \
  --then SliceToVolume -Downsample 2 -InputGroup Grid -OutputGroup SliceToVolume \
  --then ScaleVolumeTransforms -InputGroup SliceToVolume -InputDownsample 2 -OutputDownsample 1 \
  --then CreateVikingXML -OutputFile SliceToVolume -StosGroup SliceToVolume1 -StosMap SliceToVolume
```

Choose the downsample levels for your image size: the brute-force search at downsample 8 needs sections a few
hundred pixels across at that level. Then check the pairs as for TEM
([Find bad section pairs](find-bad-section-pairs.md)).

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Buildscript ImportImages: error: the following arguments are required: -Scale` | A PNG carries no pixel size. | Add `-Scale <nm per pixel>`. |
| `-CameraBpp 14 is not allowed with crush imports; it is only valid with -NoCrush. Crushed codes come from the measured noise and the raw counts, so a camera bit depth is unnecessary when crushing.` | `-CameraBpp` without `-NoCrush`. | Leave `-CameraBpp` out, or add `-NoCrush` if you want 8-bit `Raw8` tiles. |
| `UNHEALTHY <file>: truncated: <n> bytes, header implies <m>; section skipped` | The `.mrc` is shorter than its header says: an unfinished copy or a failed write. | Copy the stack again from the microscope or archive and re-run; finished sections are skipped. |
| `-CropTo 4080 cannot be reached symmetrically from a 4095 pixel frame` | The frame and the crop differ by an odd number of pixels. | Choose a size that differs by an even number. |
| `Cannot read the section number from the last '_' part (...) of DM4 file '<file>'` | A DM4 name that does not end in the section number. | Rename it, or move it out of `$CAPTURE`. |
| `DM4 import only handles 16 bit images; this file reports <n> bpp.` | The montage was saved at another bit depth. | Save it again as 16-bit in Digital Micrograph. |
| `DM4 scale is expressed in '<unit>', which this importer cannot convert to nanometres.` | An unknown unit in the file. | Report it to the Nornir maintainers with the file. |
| `DM4 import cannot honour the options requested for this section: ...` | The section is listed in `FlipList.txt` or `ContrastOverrides.txt` in `$CAPTURE`. | Remove its line and import it as it is. |
| `Tile <n> sits at grid position (Y=..., X=...), which is outside the <rows> x <columns> montage grid this DM4 file declares.` | More tiles than the montage describes, or files from two captures mixed. | Keep one capture's files per section. |
| `Too many underscores in filename <name>: '<parts>' does not fit the format Section_Channel_Filter_Downsample` | A plain image name with a part left over: more than four parts, or a fourth part that is not an integer. | Rename to `<section>_<channel>.png`. |
| `Select FilterNode matched nothing in any section: XPath Filter[@Name='Raw8']. Existing Filter: Raw16. ...` from `TEMBuildLegacy` | No section is in `Raw8`: the tiles are in `Raw16` or `Quantized`. Sections of the other kind alone are skipped with `Select matched nothing; skipping the rest of this step`. | `Raw16`: import again with `-NoCrush` (step 2, sections with a `Raw16` filter). `Quantized`: `TEMBuild`. |
| `Locked filter keeps tiles exported with a crop border of <old>, not <new>: <path>`, then in the errors file `Section <n>: the locked filter keeps tiles exported with a crop border of <old>, not <new>` | `-CropTo` changed, and the section's filter is locked. | Intended for an annotated section. Unlock it and import again to re-export. |
| `NO LOG FILE FOUND FOR CAPTURE: <folder>` | No SerialEM `.log` beside the `.mrc`; the import goes on without it. | Nothing to do. |
