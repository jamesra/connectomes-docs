---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/mrc.py (Import: gain_first, CachedImportTileGains / SolveGains, CleanCrushedFilterIfGainsChanged before ResolveCrushMode; SetFilterCrushAttributes with the gains checksum; Stage.mosaic RemoveOutdatedFile against the .mrc; at release 1.7.41, 5443562: a FlipList.txt change rewrites Stage.mosaic in the same import, rehearsed on a SmallMouse copy with prod-1.7.41)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py (the same gain-first path for TEMImport)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/shared.py (SetFilterCrushAttributes: CrushGainFirst, GainsChecksum; GainFirstAllowed; CleanCrushedFilterIfGainsChanged: 'Tile gains changed (<old> -> <new>): the section is crushed again', 'Locked filter keeps tiles made with other gains'; ImportTileGains.applied: MIN_CORRECTABLE_GAIN, SATURATED_TILE_FRACTION 0.5; SolveImportTileGains log line and Histogram-<n>.gains.json cache, IMPORT_GAIN_DOWNSAMPLE 8)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/noise_crush.py (GAIN_FIRST_ATTRIB CrushGainFirst; MIN_CORRECTABLE_GAIN 0.05; crush: counts divided by the gain before quantizing, clipped pixels not divided; crush_chunk_text: import_gain, import_gain_corrected)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/tile_gains.py (module docstring: the overlap model, shading constants, guards, the median gain anchored at 1)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tilegains.py (TileGains: a gain-first filter is left alone, 'was gain-corrected at import; its gains are diagnostic and are not applied again')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ImportMRC -CropTo, -CrushK; TileGains)"
  - "Rehearsal 2026-12-07, image ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), CPU, MQTT off, on a copy under a scratch folder: nornir-testdata PlatformRaw/MRC/SmallMouse section 2 (16 frames of 4096 x 4096): ImportMRC -CropTo 4080 and TEMBuild; the script below; frame 5 of the copied .mrc multiplied by 0.8 (a stand-in for a dimmer recapture); ImportMRC again ('Tile gains changed', tile 5 gain 0.809); TEMBuild (exit 0; Translated and Grid mosaics unchanged by md5, assembled images remade); Stage.mosaic missing after that import, back after a second ImportMRC; the .mrc touched and imported again (same GainsChecksum, nothing crushed again, Stage.mosaic removed again). The test data are not tissue from an example volume"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/shared.py (9deb20a: ReadStageMosaic, KeepPreviousStageMosaic: a rewrite with the same placement keeps the old bytes and checksum)"
  - "Rehearsal 2026-12-07, image ghcr.io/jamesra/nornir:prod-1.7.40, CPU, MQTT off, SmallMouse section 2 copy: touch the .mrc, ImportMRC again with the same -CropTo: 'Removing outdated file: .../Stage.mosaic', the new Stage.mosaic byte-identical with the same recorded checksum, still there after the run"
  - "Not rehearsed: a locked filter, a -NoCrush import, an .idoc capture, a crushed filter imported without gain correction"
---

# Check tile brightness gains after import

Check the brightness correction Nornir applied to each tile at import, and decide what to do when a later import
says `Tile gains changed`.

The electron beam's brightness drifts while a section is captured: the first tiles of a pass can be brighter than the
last, and a pass resumed later can start at another level. Left in, each tile has its own brightness, and the
assembled section shows a step at tile borders. A tracer or the segmentation model can read that step as an edge, and
a dim tile is stored with fewer grey levels across a membrane than its neighbours.

Import corrects this before it stores the tiles. Neighbouring tiles show the same tissue where they overlap, so the
ratio of their brightness there measures the ratio of their gains. One solve over all overlaps of a section gives
each tile a gain, with the section's median gain at 1. Each tile's counts are divided by its gain, then
{term}`quantized`. So every tile is stored in the same units, and the quantization step means the same thing in each.
Pixels the camera clipped are not divided: their true count is unknown.

## Before you start

- A volume imported with {term}`TEMImport` or `nornir-build ImportMRC`, quantized (the default, not `-NoCrush`).
- A shell in the {term}`build appliance`, the volume folder in `VOL`.

## 1. Check that the section was gain-corrected

The section's quantized filter records it in `VolumeData.xml`:

```bash
S=2
C="$VOL/TEM/$(printf %04d $S)/TEM"
grep -o 'CrushGainFirst="[^"]*"\|GainsChecksum="[^"]*"' "$C/Quantized/VolumeData.xml"
```

```text
CrushGainFirst="1"
GainsChecksum="97df25c010e1fe31b1e94e5faaa1659b"
```

- **`CrushGainFirst="1"`**: each tile was divided by its gain before it was quantized. Nothing later corrects these
  tiles again; `TileGains` leaves such a filter alone.
- **`GainsChecksum`**: a fingerprint of the gains the tiles were made with. A later import compares it with the gains
  it solves (step 4).
- **Neither attribute:** the filter was quantized without this correction. A channel keeps the kind it was first
  imported with, so all its sections are stored alike; its gains come from the `TileGains` pipeline instead
  ([Nornir reference](https://nornir.github.io/)).

## 2. Read the import's gain line

Import logs one line per section when it solves the gains:

```text
Tile gains section 2: 16 tiles, 24 overlaps (0 rejected, 0 without tissue), residual MAD 0.0099, gain 0.965-1.021, solved in 0 s
```

| Part | Meaning | When to look closer |
|---|---|---|
| `<n> overlaps` | Overlaps used in the solve. | Far fewer than the tile grid has: many tiles are compared with few neighbours. |
| `rejected` | Overlaps whose ratio disagreed with the rest and were dropped (usually a misplaced tile compared with unrelated tissue). | More than a few: check the mosaic for misplaced tiles ([Read the Translate report's needs-review split](read-the-translate-reports-needs-review-split-and-act-on-it.md)). |
| `without tissue` | Overlaps of blank, clipped or flat strips, skipped. | Normal at the section edge and over resin. |
| `residual MAD` | How far the overlaps disagree with the solved gains, as a log ratio (0.01 is about 1%). | Several times the other sections': look at that section's tiles. |
| `gain <lo>-<hi>` | The range of gains. | Far from 1: a beam that dropped or a pass resumed at another level. Look at the tiles at the ends of the range. |
| `<n> tiles too dim to correct` | Tiles with a gain below 0.05: essentially no beam. Stored as captured, not amplified (that would amplify their noise). | Always: those tiles hold no usable image. {term}`Recapture <recapture>`, or treat as missing tissue. |
| `<n> mostly clipped (quantized as captured)` | Tiles with more than half their pixels clipped by the camera. Not divided. | Overexposed film or a hole; check the capture. |
| `<n> without usable overlaps (gain from capture-order ties)` | Tiles whose overlaps were all skipped took the gain of the tiles captured before and after them. | Normal for resin tiles; tissue tiles here have only an estimated gain. |

The solved gains are also cached beside the capture (or under `NORNIR_IMPORT_CACHE_PATH`) as
`Histogram-<section>.gains.json` (`Histogram.gains.json` for an `.idoc` capture):
[Keep import caches off an archived capture](keep-import-caches-off-an-archived-capture.md).

## 3. List each tile's gain

Each quantized tile carries its gain in the `nornir_crush` text chunk of its PNG. Save this as
`tile_gains_report.py`; it reads only the PNG headers.

% check: skip needs a quantized Nornir volume in the build appliance
```python
"""List the brightness gain import applied to each tile of a crushed section.

Usage: python3 tile_gains_report.py <section channel folder, e.g. $VOL/TEM/0002/TEM> [filter, default Quantized]
"""
import glob
import json
import os
import sys
import xml.etree.ElementTree as ET

from PIL import Image

channel = sys.argv[1]
name = sys.argv[2] if len(sys.argv) > 2 else 'Quantized'
root = ET.parse(os.path.join(channel, name, 'VolumeData.xml')).getroot()
filter_xml = root.find('Filter') if root.find('Filter') is not None else root
print(f"CrushGainFirst={filter_xml.get('CrushGainFirst')} GainsChecksum={filter_xml.get('GainsChecksum')} "
      f"CrushStep={filter_xml.get('CrushStep')}")

gains = []
for path in sorted(glob.glob(os.path.join(channel, name, 'TilePyramid', '001', '*.png'))):
    with Image.open(path) as im:
        chunk = json.loads(im.text.get('nornir_crush', '{}'))
    gain = chunk.get('import_gain')
    if gain is None:
        print(f"{os.path.basename(path)}: no import gain (not a gain-first tile)")
        continue
    gains.append(gain)
    note = '' if chunk.get('import_gain_corrected') else '  not corrected: too dim, or mostly clipped'
    print(f"{os.path.basename(path)}  gain {gain:.3f}{note}")

if gains:
    print(f"{len(gains)} tiles, gain {min(gains):.3f} to {max(gains):.3f}")
```

```bash
python3 tile_gains_report.py "$C"
```

```text
CrushGainFirst=1 GainsChecksum=d38b4ef238a4b58b6c9ce7bbe7b8b05c CrushStep=238
000.png  gain 1.017
...
005.png  gain 0.809
...
16 tiles, gain 0.809 to 1.047
```

A gain of 0.809 means the tile came in about 19% darker than the section's median tile, and its counts were divided
by 0.809 before they were stored. Read the tile numbers against the capture order: a run of low gains at the end of a
pass is beam drift; one low tile among normal neighbours is a single dim exposure.

## 4. When a later import says "Tile gains changed"

Every quantized import solves the gains again (or reads them from the cache when the capture is unchanged) and compares
their checksum with `GainsChecksum`. When they differ, it deletes the section's quantized tiles and stores them again, so
a section never mixes tiles made with two sets of gains:

```text
--- Tile gains changed (97df25c010e1fe31b1e94e5faaa1659b -> d38b4ef238a4b58b6c9ce7bbe7b8b05c): the section is crushed again
Crushing section 2: sigma 95.2 counts, step 238, offset 0, 8-bit codes
```

The gains change only when what the solve reads changes:

- tiles were added, replaced or recaptured in the capture folder;
- `-CropTo` changed ([Choose -CrushK and -CropTo for a new microscope](choose-crushk-and-cropto-for-a-new-microscope.md)),
  or the section's entry in `FlipList.txt` (the same import also writes its `Stage.mosaic` again, so the gains and
  the tile places match: [Import from DM4, MRC or a plain image folder](import-from-dm4-mrc-or-a-plain-image-folder.md),
  step 2);
- a Nornir release changed how gains are solved.

Copying the capture, or touching its files, solves the gains again but gives the same checksum, and nothing is
quantized again. An `.mrc` newer than `Stage.mosaic` has `Stage.mosaic` written again; when the tiles sit where they
did, the file keeps its bytes and the mosaics built on it stay valid.

What to do:

1. **You changed the capture or the import settings on purpose:** let it run. The noise is measured again, so the
   quantization step may move by a count or two (237 to 238 here). Then run `TEMBuild "$VOL"`. In the rehearsal it remade the
   assembled images and kept the `Translated` and `Grid` mosaics: the gains change brightness, not where the tiles
   are. Then `TEMAlign "$VOL"`, and check the section in the {term}`mosaic report`. If tiles were replaced or recaptured,
   the kept mosaics were measured on the old tiles: rebuild them as in
   [Rebuild one section after replacing its tiles](rebuild-one-section-after-replacing-its-tiles.md), step 4.
2. **You did not expect it:** stop before the build. Compare the capture folder with your archive copy
   ([Verify an MRC capture against its imported tiles](verify-an-mrc-capture-against-its-imported-tiles-before-archiving-it.md)):
   a changed or extra file is the usual cause.
3. **The section is annotated, or finished, and must keep its tiles:** lock its filter before importing again. A
   locked filter keeps its tiles and the log says
   `Locked filter keeps tiles made with other gains (<old>, now <new>): <path>`:

   ```bash
   nornir-build SetFilterLock "$VOL" -Locked 1 -Sections 512 -Filters Quantized
   ```

   See [Lock and unlock a mosaic or section by hand](lock-and-unlock-a-mosaic-or-section.md) and
   [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md).

## 5. Check after a re-quantization

1. `GainsChecksum` is the new value (step 1), and `tile_gains_report.py` shows the gains you expect.
2. {term}`TEMBuild` and {term}`TEMAlign` have run, and the section looks even in `MosaicReport.html`: no tile brighter or darker
   than its neighbours.

## Troubleshooting

| Symptom or message | Cause | Fix |
|---|---|---|
| `Tile gains changed (...): the section is crushed again` on a section you did not touch | The capture's files changed, or the import settings differ from the first import. | Step 4, item 2. |
| `Locked filter keeps tiles made with other gains (...)` | The filter is locked; its tiles stay as they were. | Intended. Unlock it and import again to re-quantize. |
| `<n> tiles too dim to correct` | Those tiles had essentially no beam. | Recapture, or treat them as missing tissue. |
| A tile still looks darker or brighter in the assembled image | Its gain was not corrected (`not corrected` in the script), or its overlaps were rejected or without tissue. | Check its line in the script and the import log; recapture if it holds tissue you need. |
| `TileGains: <path> was gain-corrected at import; its gains are diagnostic and are not applied again` | `TileGains` was run on a gain-first filter. | Nothing: the tiles are already corrected. |
| `<n> tiles do not decode (...)` | Tiles whose pixel data is corrupt; the gains are not solved and nothing is cached. | Replace those files from the archive and import again. |
