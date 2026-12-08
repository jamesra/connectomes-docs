---
page-kind: explanation
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml"
  - "nornir:nornir-buildmanager/scripts/TEMImport.sh"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh"
  - "nornir:nornir-buildmanager 90abc08 (release 1.7.42) operations/registration.py (Translated_<Input>_Graph.tsv beside the TranslateReport, 'Translate Graph' data node); nornir-imageregistration translate_report.py (GRAPH_COLUMNS, GraphEdge)"
  - "nornir:nornir-pyre/pyre/ui/windows/stoswindow.py"
  - "Papers:19855814.pdf (Anderson et al. 2009, PLoS Biology)"
---

# Nornir

What Nornir is, what it makes from the microscope images, and which pages to read in which order.

Nornir is a set of Python packages that place overlapping microscope {term}`tiles <tile>` into one {term}`mosaic`
per {term}`section`, then register the sections to each other into one {term}`volume` that Viking can show. How
this fits between the microscope and the traced circuit is [From tissue to circuit](tissue-to-circuit.md).

Nornir changes the tiles' pixels only once, at import: it stores each tile in 8 bits and, for crushed imports, first
evens out its brightness ([What the Nornir TEM pipeline does to the images](nornir-tem-pipeline.md)). After that the tiles are never moved or
resampled. Every placement is a {term}`transform` stored beside the images, so a bad placement can be fixed and
rebuilt without re-imaging, and Viking can draw the imported tiles through the final transforms.

## What goes in

| Images | Import pipeline |
|---|---|
| SerialEM tile sets (TEM, `.idoc`) | `ImportIDoc`, run by the `TEMImport` script |
| SerialEM `.mrc` stacks | `ImportMRC` |
| Light-microscope `.pmg` files | `ImportPMG` |
| Digital Micrograph `.dm4` tiles | `ImportDM4` |
| One image per section (`.png`) | `ImportImages` |

## What comes out

Everything is written into the volume folder and listed in {term}`VolumeData.xml` files at each level (volume,
{term}`block`, section, {term}`channel`, {term}`filter`):

- **Tiles** in filters: `Quantized` ({term}`crushed` imports) or `Raw8` (legacy imports). `Leveled` (contrast set)
  holds the assembled images of a crushed section, and the tiles too for a legacy one.
- **Mosaic transforms** (`.mosaic`), one per stage of placement: `Stage` (where the microscope put each tile),
  `Prune` (featureless tiles removed), then the translated and grid-refined layouts.
- **Assembled images** of each section at several {term}`downsample` levels, with masks of where tissue is.
- **{term}`Slice-to-slice transforms <slice-to-slice transform>`** (`.stos` files), one per pair of neighbouring
  sections, in {term}`StosGroup` folders such as `StosBrute64`, `Grid32` and `Grid16`.
- **{term}`Slice-to-volume transforms <slice-to-volume transform>`** that map every section into the volume.
- **{term}`VikingXML` files** (`Mosaic.VikingXML`, `SliceToVolume.VikingXML`) that Viking opens.
- **Reports**: a mosaic report web page per build, overlay pictures of each section pair, and per mosaic a Translate
  report and a Translate graph (`Translated_<input>_Graph.tsv`, every offset Translate used and how far the final
  layout is from it).

What each stage does to the images, with pictures, is
[What the Nornir TEM pipeline does to the images](nornir-tem-pipeline.md); the theory is
[Alignment theory](alignment-theory.md).

## The tools

- **`nornir-build`** runs named pipelines on a volume. The lab runs it through three scripts, `TEMImport`,
  `TEMBuild` and `TEMAlign`, inside the build appliance container.
- **{term}`Pyre`** is a Windows program for looking at a section pair's registration and correcting it by hand.
- **The build dashboard** shows each running build's stages and progress.

After Nornir, annotators trace the volume in Viking, and the annotations can be analysed with
[SBFSEM-tools](https://github.com/neitzlab/SBFSEM-tools) (MATLAB) or [exported](../how-to/export-annotations.md).

## Reading order

1. [From tissue to circuit](tissue-to-circuit.md): where Nornir fits.
2. [What the Nornir TEM pipeline does to the images](nornir-tem-pipeline.md), then
   [Alignment theory](alignment-theory.md).
3. [Get started with Nornir](../how-to/get-started-with-nornir.md): the first page for your role.
4. [Run the build appliance](../how-to/run-the-build-appliance.md), [Build a volume](../how-to/build-a-volume.md)
   and [Run the TEM scripts](../how-to/run-the-tem-scripts.md).
5. [Correct a registration in Pyre](../how-to/correct-a-registration-in-pyre.md).

How the volume folder is laid out (blocks, sections, channels, filters, levels) is
[How a Nornir volume folder is organised](nornir-volume-structure.md); the words are in the
[Glossary](../reference/glossary.md).

Reference stays on the Nornir site, next to the code: [Pipelines](https://nornir.github.io/pipelines.html), the
[TEM build scripts](https://nornir.github.io/guides/tem_scripts.html) and the
[package and API pages](https://nornir.github.io/packages/index.html).

## Citation

The mosaicking and registration framework Nornir builds on is described in Anderson JR et al. (2009) A computational
framework for ultrastructural mapping of neural circuitry. *PLoS Biology* 7(3): e1000074
[doi:10.1371/journal.pbio.1000074](https://doi.org/10.1371/journal.pbio.1000074).
