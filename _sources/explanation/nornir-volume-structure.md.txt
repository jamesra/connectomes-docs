---
page-kind: explanation
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py (AssembleTransform) and nornir-imageregistration assemble_tiles.py: the Mask filter marks where tiles cover the assembled image"
  - "nornir:nornir-buildmanager 5f91827 volumemanager/tilepyramidnode.py: a level with no TilesValidated is counted and opened once (VerifyTiles), then recorded"
  - "nornir:docs/concepts.rst (moved here)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/*.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/templates.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml"
  - "nornir:nornir-buildmanager/scripts/TEM*"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py (AssembleTilesetNumpy, tileset levels)"
  - "nornir:nornir-buildmanager aa2c797 (release 1.7.42) volumemanager/levelnode.py CleanIfInvalid, tilepyramidnode.py IsImportedSourceLevel (level 1 of a filter without HistogramChecksum), ReportInvalidImportedSourceLevel ('Not cleaning level ... of imported filter', prettyoutput.LogErr)"
  - "Viking-Net4.8:Clients/VolumeModel/MappingBase.cs (NearestAvailableLevel)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (levels to render)"
  - "connectomes-docs:media/scripts/nornir_prune_pyramid_figures.py"
---

# How a Nornir volume folder is organised

How Nornir lays out a volume on disk, from the volume down to one pyramid level of one filter, what each folder holds,
and why the layout is this way.

Nornir keeps everything it makes for a {term}`volume` in one folder tree. Each folder is one level of a fixed
hierarchy: volume, {term}`block`, {term}`section`, {term}`channel`, {term}`filter`, then the images at each
{term}`pyramid level`. Results that relate several sections (slice-to-slice transforms) sit on the block; results for
one section's images sit below it.

```{mermaid}
flowchart TB
    accTitle: The folder levels of a Nornir volume
    accDescr: A volume (with its VikingXML and reports) holds a TEM block (with its StosGroups and StosMaps), which holds sections such as 0690. Each section holds a TEM channel with its .mosaic transforms, the channel holds a Leveled filter, and the filter holds a TilePyramid of tiles by level and Images of the whole section by level.
    V["Volume<br/>VikingXML, reports"] --> B["Block: TEM<br/>StosGroups, StosMaps"]
    B --> S["Section: 0690"]
    S --> C["Channel: TEM<br/>.mosaic transforms"]
    C --> F["Filter: Leveled"]
    F --> P["TilePyramid<br/>tiles by level"]
    F --> I["Images<br/>whole section by level"]
```

An example tree, for a volume imported with {term}`TEMImport` and built with {term}`TEMBuild` and {term}`TEMAlign` (folder names are
the ones Nornir uses; `MyVolume` is a placeholder):

```text
MyVolume/                      volume
  Mosaic.VikingXML               files Viking opens
  SliceToVolume.VikingXML
  MosaicReport.html              build report
  VolumeData.xml, VolumeData.db  what the volume holds, and an SQLite copy of it
  logs/                          one log and one errors file per script run
  Registered/                    every section in volume space at downsample 32
  TEM/                         block
    StosBrute64/                 StosGroup: brute-force .stos files at downsample 64
    Grid32/                      StosGroup: grid-refined .stos files at downsample 32
      Manual/                      hand fixes from Pyre
    SliceToVolume1/              StosGroup: slice-to-volume transforms at full resolution
    0690/                      section 690
      TEM/                     channel
        Stage.mosaic             tile placements, one file per stage
        Grid_....mosaic
        1.idoc                   SerialEM's record of the capture
        Quantized/             filter: imported tiles
          TilePyramid/
            001/ 002/ 004/ ...   the tiles at downsample 1, 2, 4, ...
          Tileset/               the assembled section cut into display tiles for Viking
        Leveled/               filter: contrast set
          Images/
            016/ 032/            the assembled section at downsample 16 and 32
        Mask/                  filter: where the assembled image has pixels
      Registered_TEM/          channel: the section assembled in volume space
```

## What each level holds

Each level, what it holds, and why it is there:

Volume (the volume folder)
: Holds the blocks, the {term}`VikingXML` files, build reports and exported images. Viking and people start here.

{term}`Block` (`TEM` for TEM imports)
: Holds the sections cut from one sample; {term}`StosGroup` folders of `.stos` files; {term}`StosMap`s (which
  section registers to which, and the {term}`center section`); and the list of {term}`leaf sections <leaf section>`
  that are never control sections. Slice-to-slice registration is between sections, so its results belong to the block that holds
  both.

{term}`Section` (the section number in four digits, `0690`)
: Holds one folder per channel. One cut, one Z level.

{term}`Channel` (`TEM`, or one CMP marker)
: Holds the {term}`mosaic` transforms (`.mosaic`, one per stage: `Stage`, `Prune`, the translated and grid
  layouts, `ChannelToVolume`), the pixel size in nm, and the capture record (`.idoc`, log, notes). All filters of a
  channel are the same tiles processed differently, so one set of tile positions serves them all.

{term}`Filter` (`Quantized` or `Raw8`, `Leveled`, `Blob`, `Mask`)
: Holds a {term}`tile pyramid`, an {term}`image set` or both, sometimes a {term}`tileset` for display; also the filter's contrast
  settings, histograms and the name of its {term}`mask`. Each product is kept under its own name, so a later stage
  picks its input by name (`-InputFilter`, `-Filters`) and the imported tiles are never overwritten.

{term}`Pyramid level` (`001`, `002`, `004`, ...)
: Holds the images at that {term}`downsample`. Registration measures a downsampled level; viewers load the level
  that matches the zoom.

`Registered_TEM` is a second channel that `TEMAlign` writes: each section's `Leveled` images assembled through its
`ChannelToVolume` transform at downsample 32, so all sections line up. `ExportImages` copies them to the volume's
`Registered` folder, a quick aligned stack to look through outside Viking. Viking does not need it: it draws the
imported tiles through the transforms.

## How a viewer uses the pyramid levels

A section is far larger than a screen, so no viewer loads it whole. Each {term}`pyramid level` holds the same section
at a coarser {term}`downsample`, so it needs fewer tiles. `AssembleTiles` cuts the assembled section into a
{term}`tileset` of 512 × 512 pixel tiles at downsample 1, 2, 4, and so on until one tile holds the section. A
viewer works out which part of the section is on screen and at what downsample, takes the level with that downsample or the
next finer one, and loads only that level's tiles under the view. Viking chooses levels this way and also asks for the
coarser levels first, so the view fills in blurred and then sharpens. Zoomed out or zoomed in, a screen needs only a
handful of tiles.

```{figure} ../_static/figures/nornir-volume/tile-pyramid.png
:alt: Three rows, top to bottom, of one section at downsample 16, 4 and 1. In each row, left, the whole section with that level's 512-pixel tile grid drawn in white, a dashed rectangle for the part a 1280 by 800 pixel view covers at that zoom, and the tiles under it shaded; right, the view drawn from only those tiles. Zoomed out, one coarse tile holds the whole section; zoomed in, a few full-resolution tiles show membranes and vesicles. Above each row, the size of the level's grid, its tiles on disk, and how many the view loads.

One section's tileset at three levels, zoomed out (1) to full resolution (3). Left: the whole section with that
level's tile grid, the part a 1280 × 800 pixel view covers (dashed) and the tiles loaded for it (shaded). Right: the
view drawn from only those tiles. The counts above each row are read from the build. Nornir test data, RC2 section
695 (tutorial build).
```

## Why the layout is this way

- **The imported tiles are never changed.** The import stores each captured tile once, in 8 bits; contrast, blob
  and mask images are new filters beside them, and every
  placement is a {term}`transform` file. A bad placement is fixed by rebuilding a transform, not by re-imaging.
- **Each step records its inputs.** Every folder down to the filter (and the tile pyramid and image set) has its own
  {term}`VolumeData.xml`, which lists what the folder holds and the checksum of the transform or settings each
  product was built from. When an input changes, `nornir-build` removes the products built from the old input and
  makes them again; products whose inputs did not change are kept. The one exception is level 1 of an imported
  filter (`Quantized`, `Raw8`): nothing can make the imported tiles again, so when that level looks invalid Nornir
  keeps the files and logs `Not cleaning level 1 of imported filter: section <n>, channel <c>, filter <f>: <reason>`
  in the errors file. Coarser levels, and level 1 of `Leveled`, are still cleaned and rebuilt. A level with no `TilesValidated` record is counted and opened once, then the count is recorded; only a level that is really short is cleaned.
- **Viking reads one file.** `CreateVikingXML` writes a {term}`VikingXML` file that names, per section, the channels,
  the tile pyramids and tilesets, the mosaic transforms, and the chosen StosGroups. Viking never reads
  `VolumeData.xml`.

For what each stage does to the images, see [What the Nornir TEM pipeline does to the images](nornir-tem-pipeline.md);
for why the transforms are built in this order, [Alignment theory](alignment-theory.md). The words on this page are
defined in the [Glossary](../reference/glossary.md).

Tissue images on this page: RC2 ([Marc et al. 2013](https://pubmed.ncbi.nlm.nih.gov/24016532/)).
