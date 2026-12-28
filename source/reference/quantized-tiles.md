---
page-kind: reference
---

# Quantized tiles

Quantized tiles store each pixel as an 8-bit code plus per-section (and optionally per-level) parameters that map the code back to a measured value. Nornir writes them at import (ImportMRC, `-NoCrush` disables it) and in AssembleTiles and BuildTilePyramids; Viking reads them to show the volume. This page is the one reference for the model.
## The model
- A tile pixel is a code in 0-255. The measured value is `value = code × step + offset`.
- Encoding from a value: `code = clip(round((value − offset) / step), 0, 255)`.
- Each filter holds `step` and `offset` per section for level 1 (full resolution).

## Where the parameters live
Three places hold the same step and offset for a level, and they agree:
- the `<Level>` node's `CrushStep` and `CrushOffset` in the section's `Tileset/VolumeData.xml`,
- the same attributes in `TilePyramid/VolumeData.xml`,
- the `nornir_crush` text chunk inside each PNG.

When the PNG chunk is present, it sets that tile's counts per code.

## Coarse levels
- A filter with a level-1 `<CodeHistogram>` has its own step and offset for every coarse level (Downsample > 1). A coarse tile is encoded from its child tiles: `code = clip(round((box mean − offset_parent) / step_parent), 0, 255)`, where the box mean is taken over the children's decoded values.
- A filter without a level-1 `<CodeHistogram>` keeps the level-1 codes at every level (same step, offset 0).

## Brightness gain and shading correction
How a section was corrected depends on the nornir version that imported it. The filter node says which one applies.

### Corrected before quantizing (nornir 1.7.75 and later)
The filter has `CrushShadeFirst="1"` and `CrushGainFirst="1"`. The stored codes are already corrected: readers decode them with `step` and `offset` and apply nothing else.

At import, nornir solves the section from its tiles' overlaps, in this order:
1. **Shading:** the pattern inside every tile, from the camera and an off-centre beam. Each tile is divided by it.
2. **Beam:** the brightness of each tile, which changes as the beam warms up or an exposure differs. Tiles are scaled up to the level of the best-exposed tiles.
3. **Touch-up:** the small differences left between neighbouring tiles.

Overlaps where the two tiles show different content (film that tore or moved during the capture) count for little or are left out. Blank resin follows the nearest tissue, so faint tile blocks can remain in large blank areas.

Each tile's `nornir_crush` chunk records what was applied, for information only: `import_gain` and `import_shading`.

A filter keeps the method it was imported with. To use this one on an older section, remove its Quantized filter and import the section again from the raw data.

### Corrected at assembly (sections imported before 1.7.75)
Two corrections travel in the same quantized files. Nornir measures both from the tiles' overlaps and applies them when it assembles; the stored codes stay as imported.

**Gain (one number per tile).** The beam's brightness drifts during a capture, so each tile has a gain. It is stored as the `gain` key of the tile's own `nornir_crush` chunk (1 when the key is absent).

**Shading (six numbers per section).** Some sections show a brightness pattern inside every tile (an off-centre beam, vignetting). Nornir fits a degree-2 surface to the gain-corrected tiles and records it:
- On the filter node: `TileShading` (six coefficients), `TileShadingFlagged`, `TileShadingChecksum`, with `TileShadingTiles`, `TileShadingRangeQ`, `TileShadingMeanCode` and `TileShadingSource` as diagnostics. The filter attributes are the source of truth.
- In every tile, at every pyramid level: a `nornir_shade` PNG text chunk holding the same field as JSON:
  `{"version": 1, "terms": ["1","x","y","x^2","xy","y^2"], "coefficients": [c0..c5], "coordinates": "...", "flagged": true, "checksum": "..."}`.
- The field is `f(x, y) = c0 + c1 x + c2 y + c3 x² + c4 xy + c5 y²`, normalized to mean 1 over the tile. For the pixel at row `r`, column `c` of an image `width` × `height`: `x = (c + 0.5) / width × 2 − 1` and `y = (r + 0.5) / height × 2 − 1` (row 0 is the top). The same six numbers serve every level.
- `flagged` says whether nornir corrects the section: true when dividing a uniform tile at the section's mean code by the field gives more than one code value over the tile. When false the field is only recorded.

**Applying them.** From the tile's `nornir_crush` chunk take `step`, `offset`, `bits` and `gain`, and let `h = 0.5 + offset / step`. A stored code `q` holds counts `(q + h) × step`. Corrected:

    code' = (q + h) / (gain × f(x, y)) − h        (written as rint(code') clipped to 0..2^bits − 1)

Assemble and AssembleTiles apply the gain always and the shading only when `flagged` is true. Exported tilesets carry no `nornir_shade` chunk because their pixels already have the correction.

## How Viking decodes
- `CrushLevelRule="1"` on the Tileset or TilePyramid element marks a quantized volume that follows the per-level rule. Viking then decodes each level with that level's own `CrushStep` and `CrushOffset`.
- Without the marker, Viking decodes every level with the full-resolution step and offset.
- CreateVikingXML writes the marker into the VikingXML (SliceToVolume.VikingXML for RC1 carries it once per Tileset and TilePyramid).

## Sections without quantization
A section built before quantization has plain 8-bit pixel values: no `CrushStep`, `CrushOffset`, histogram, `CrushLevelRule` or chunk. Viking shows it as it is. A volume may hold both kinds of section.
## Names
- The filter is named `Quantized` (legacy sections keep `Raw8`).
- Tile files follow the XML's `FilePrefix`, `FilePostfix` and `CoordFormat`. Sections built under the earlier filter name keep tiles named `Raw8_X###_Y###.png`; the XML prefix matches the files on disk.

## Checking a write
A stage that writes tiles is finished when the pixels on disk are right: the `nornir_crush` chunk equals the XML, file names match the XML, the files are new, and coarse tiles agree with their children within one quantization step.
