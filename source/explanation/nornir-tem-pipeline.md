---
page-kind: explanation
sources:
  - "nornir:nornir-buildmanager/scripts/TEM*"
  - "nornir:docs/guides/tem_scripts.rst"
  - "nornir:docs/pipelines.rst"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml"
  - "Papers:19855814.pdf (Anderson et al. 2009, PLoS Biology)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/noise_crush.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/shared.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py"
  - "nornir:nornir-imageregistration cd1613a (release 1.7.42) arrange_mosaic.py _unlinked_tile_layouts (unlinked tiles kept, placed by stage offsets)"
  - "connectomes-docs:media/scripts/nornir_pipeline_figures.py"
  - "nornir:nornir-imageregistration/nornir_imageregistration/arrange_mosaic.py (_FindTileOffsets, MATCH_NCC_RATIO, __tile_offset_remote), masked_correlation.py: Translate drops flat overlaps and pairs below 0.5 x the section median NCC"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/shared.py (UpdateFilterCodeHistogram, CrushDisplayRange), operations/tile.py (AutolevelAssembledImage): one display range per section"
  - "connectomes-docs:media/scripts/nornir_contrast_figures.py"
  - "connectomes-docs:media/scripts/nornir_prune_pyramid_figures.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/pruneobj.py"
  - "nornir:nornir-imageregistration/nornir_imageregistration/image_stats.py"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh"
  - "connectomes-docs:media/scripts/viking_clips/clips/why-registration-matters.yaml"
  - "connectomes-docs:media/scripts/viking_clips/clips/why-registration-matters-before.yaml"
  - "connectomes-docs:media/scripts/before_after.py"
  - "connectomes-docs:media/scripts/nornir_stage_clips.py"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.43, 2026-12-08, CPU: TEMImport and TEMBuild on a fresh copy of nornir-testdata PlatformRaw/IDOC/RC2_4Square sections 691, 693-695 for the import, mosaic and assemble clips"
---

# What the Nornir TEM pipeline does to the images

What each stage of Nornir's {term}`TEM` path does to the tissue images, from {term}`SerialEM` {term}`tiles <tile>` to a
registered {term}`volume`, and why each stage matters for tracing neurons and synapses. Read it before your first
build; you run nothing on this page.

The commands are in [Build a volume](../how-to/build-a-volume.md) and the flags in Nornir's
[TEM build scripts](https://nornir.github.io/guides/tem_scripts.html); the
theory is in [Alignment theory](alignment-theory.md). This page shows the effect
on the images.

```{mermaid}
flowchart TB
    accTitle: Three levels of the TEM build
    accDescr: Each section is imported, pruned, made into a mosaic, assembled and blob filtered. Then each pair of sections gets brute force and grid refine. Last, the whole volume gets slice-to-volume.
    T["Each section:<br/>import, prune, mosaic,<br/>assemble, blob filter"] --> S["Each pair of sections:<br/>brute force,<br/>grid refine"]
    S --> V["Whole volume:<br/>slice-to-volume"]
```

The same stages as a short movie, one stage after another (captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Nornir TEM build movie: eight stages from import to slice to volume, each fading from the image before to the image after. Text version below." poster="../_static/figures/nornir-pipeline/nornir-pipeline-still.png">
  <source src="../_static/figures/nornir-pipeline/nornir-pipeline.webm" type="video/webm">
  <source src="../_static/figures/nornir-pipeline/nornir-pipeline.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/nornir-pipeline/nornir-pipeline.vtt" srclang="en" label="English">
  Your browser cannot play this movie. The stages are described below.
</video>
```

Text version of the movie: eight stages, each fading from the image before to the image after. Import: tiles are placed
where the microscope stage says, and their edges do not match yet. Translate: whole tiles slide until their overlaps
agree. Grid refine: each part of a tile moves a little so membranes meet at the seams. Assemble: the tiles become one
seamless image. Blob filter: fine texture becomes large shapes that survive shrinking. {term}`Brute force <brute-force registration>`: each section is
rotated and shifted to fit its neighbour. Grid refine: each part of the section is nudged to fit. Slice to volume:
every section joins one volume, so a tracer can follow a cell from section to section. Nornir test data, RC2 sections
690 to 694. Each stage is explained in its own section below, in the same order.

**About the figures.** The script `nornir_pipeline_figures.py` in this site's `media/scripts` folder makes them from
Nornir's test data: four
{term}`tiles <tile>` per section from RC2 sections 690-697, built by Nornir's `TestIDocBuild` test. The test uses a
legacy 8-bit import and coarser settings than a production build (slice-to-slice transforms at
{term}`downsample` 16 instead of 64, 32 and 16), so the stages are the same but a real volume has hundreds of tiles
per section. The contrast and Prune figures come from a build of sections 695 and 696 with the default quantized
import (`nornir_prune_pyramid_figures.py` makes the Prune figure), and the contrast figure's raw tile from the same
test data.

## Import from SerialEM

{term}`SerialEM` captures each {term}`section` as many overlapping tiles and records where the stage was for each one
in an `.idoc` file. `ImportIDoc` (the {term}`TEMImport` script) copies the tiles into the volume and starts a
{term}`mosaic` that places every tile at its recorded stage position. Tiles deeper than 8 bits are stored as
"crushed" 8-bit codes, in steps of the detector's own noise (the {term}`Quantized` filter), so that little real signal is lost; legacy imports
stretch the contrast to 8 bits instead. Before a tile is quantized, the import divides it by its brightness gain: one
number per tile, solved from how much brighter or darker it is than its neighbours where they overlap at their stage
positions. This evens out beam drift between tiles, so the same structure has the same gray across a seam.

The stage positions are not exact, so the tiles do not yet line up where they overlap.

```{figure} ../_static/figures/nornir-pipeline/01-import.png
:alt: Left, one raw SerialEM tile of section 690, a gray field of cell membranes and organelles. Right, the four tiles of the section placed at the stage coordinates SerialEM recorded, outlined in yellow; the strips where they overlap are blurred and doubled because the stage positions are not exact.

One captured tile (left) and the four tiles of section 690 placed at their stage positions (right, tile borders in
yellow). Nornir test data, RC2 section 690.
```

## Contrast: stored codes and leveled images

A 16-bit camera records many more intensity levels than its noise lets anyone tell apart. The import measures the
detector noise of each section and stores every pixel as a code: its count divided by one step of 2.5 times the noise
(the `-CrushK` default), in the `Quantized` filter. It counts how many pixels of the section's tiles have each code (one histogram per section, kept on its filter as `CrushDisplayMin` and `CrushDisplayMax`) and picks a display
range from that histogram: the codes that cut off the darkest and brightest 0.01% of pixels (the `-Min` and `-Max` defaults).
Code 0, the top code and the camera's clip code hold clipped pixels (empty edges, saturation), so they never count.
The import's brightness step also marks each tile's areas without tissue: unlit film, tears and folds, and flat bare
resin or film brighter than the tissue, such as a hole. A second histogram leaves those pixels out
(`TissueCodeHistogram`), and the brightest end of the range comes from it, so a hole does not set the range and darken
the tissue. The darkest end still comes from all pixels, so dark tissue near a tear is not clipped to black.
After Assemble, `AdjustAssembledContrast` maps that range to 8 bits, black to white, which gives the `Leveled` images
that {term}`registration` reads.

For tracing, nothing visible is lost: a step is small next to the contrast of a membrane, a vesicle or a synaptic
density, so the stored codes follow the raw counts to within about the camera's own noise. The range is set once per
section, so the same structure has the same gray in every tile of a section.

The display range matters twice: registration reads the `Leveled` images (through the {term}`blob filter`), and
Viking gets the same range for display. Too narrow a range turns dark membranes and bright cytoplasm into flat black
and white; too wide a range makes the section look grey and low in contrast.

```{figure} ../_static/figures/nornir-pipeline/contrast.png
:alt: Four panels, top to bottom, from RC2 section 695. 1, a bar chart of how many pixels of the section have each stored code, with dashed lines at the display range Nornir chose, the low end becoming black and the high end white; the few codes outside it are hatched gray. 2 and 3, the same strip of one tile, from the raw camera counts and from the stored codes, both mapped over that range; they look the same. 4, the intensity down a short line across a pair of membranes; the stored code follows the raw counts in steps about as large as the noise bar.

(1) How many pixels of the section have each stored code; the dashed lines are the display range the import chose.
A strip of one tile from the raw camera counts (2) and from the stored codes (3), both mapped over that range. (4)
Intensity down the dashed line: the stored code (blue steps) follows the raw counts (gray). Nornir test data, RC2
section 695, full resolution.
```

## Prune

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;max-width:600px;height:auto" aria-label="Import and prune clip: the four tiles of one section at their stage positions, then each tile's prune score against the cutoff. Text version below." poster="../_static/figures/nornir-stage-clips/import-prune-still.png">
  <source src="../_static/figures/nornir-stage-clips/import-prune.webm" type="video/webm">
  <source src="../_static/figures/nornir-stage-clips/import-prune.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/nornir-stage-clips/import-prune.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version (10 s, captioned, no sound): the four tiles of RC2 section 693 at the positions the microscope stage
recorded, numbered 1 to 4; where they overlap, the tissue does not match yet. A dashed box on each tile marks the
centre that is not scored, and a bar per tile grows to its prune score beside the dashed cutoff at 400. Every tile
scores between about 540 and 565, so none is removed. Nornir test data, built with the published Nornir image
(quantized import).

`Prune` scores each tile for texture and removes tiles below a cutoff from the mosaic: blank tiles, tiles of bare
resin, and tiles of folds. The removed tiles are not deleted; only the mosaic stops using them.

The score is measured on the downsample-4 copy of the tile, in its border only: the strip that overlaps its
neighbours, a tenth of the tile on each side plus rounding. That strip is cut into small squares (1/32 of the tile
wide), and the score is the sum of the standard deviations of the pixels in each square. For a quantized import it is
counted in noise steps (one stored code at full resolution), so a cutoff means the same in every section. Bare resin
or a blurred fold varies only by camera noise inside each square and scores low; membranes and organelles score high.
The TEM build script uses a cutoff of 400 (`-DefaultThreshold`); `SetPruneCutoff` changes it for single sections.

Pruning matters because Translate places each tile by correlating the strips where it overlaps its neighbours. A strip with no texture has no real
correlation peak. Translate drops a pair whose overlap is a single value or whose masked correlation is below half the
section's median, and the tile then keeps its other neighbours or its stage offset. A noisy blank strip that passes can still pull the tile and its
neighbours out of place, and the seams cut membranes or show them twice. A cutoff that is too high fails the other
way: it drops tiles of real tissue, which leaves a hole where a neurite or synapse can no longer be followed.

```{figure} ../_static/figures/nornir-pipeline/prune.png
:alt: Top, a horizontal bar chart of the prune score of each tile of RC2 sections 695 and 696, lowest first, with a dashed line at the cutoff and the area below it hatched and marked removed; every bar ends to the right of the cutoff. Below, two tiles side by side, A the lowest-scoring tile and B a typical one; both show cell membranes and organelles across the whole tile. On each, a dashed rectangle outlines the faded centre; the score is measured only in the border band outside it.

(1) The prune score of every tile of the build, lowest first, with the cutoff the build used (dashed). No tile here
falls below the cutoff, so none was removed; a tile of bare resin or a fold would. (2) The lowest-scoring tile (A)
and a typical one (B): the score comes from the border band only, where a tile overlaps its neighbours; the faded
centre is not scored. Nornir test data, RC2 sections 695 and 696, downsample 4.
```

## Mosaic: translate, then grid refine

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;max-width:600px;height:auto" aria-label="Mosaic clip: where two tiles overlap, at full resolution, placed by the stage, after Translate and after grid refine, each as an overlay and then flipping between the two tiles. Text version below." poster="../_static/figures/nornir-stage-clips/mosaic-seams-still.png">
  <source src="../_static/figures/nornir-stage-clips/mosaic-seams.webm" type="video/webm">
  <source src="../_static/figures/nornir-stage-clips/mosaic-seams.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/nornir-stage-clips/mosaic-seams.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version (12 s, captioned, no sound): the strip where two tiles of RC2 section 693 overlap, at full resolution, in
three states. Each state is shown first as an overlay (one tile magenta, the other green, gray where they agree), then
the view flips between the two tiles twice a second. Placed by the stage, membranes show twice and the flip jumps.
After Translate the overlap is mostly gray and the flip barely moves. After grid refine the last fringes are gone.
Nornir test data, built with the published Nornir image.

`Mosaic` runs two steps. **Translate** measures how far each pair of overlapping tiles is offset, by correlating
the overlap (masked normalized cross-correlation), then moves all tiles together until the offsets agree as well as possible. This removes
the stage error. A tile that no measured offset links to the rest stays in the mosaic, placed by its stage offsets to its neighbours.
**Grid refine** then lays a grid over each tile and moves each grid point separately, because tiles
are also slightly distorted by the microscope and cannot be matched by moving them as a whole.

This matters at the scale of synapses: a seam that is off by a few pixels can cut a membrane or a vesicle cloud in
two, or show one structure twice.

```{figure} ../_static/figures/nornir-pipeline/02-translate-refine.png
:alt: The overlap of two neighbouring tiles of section 690 at three stages, one tile drawn in magenta and one in green, with the rest of each tile in faded gray. Placed by the stage, membranes appear twice, once in each colour. After Translate most of the overlap is gray because the tiles agree. After grid refinement the remaining coloured fringes are gone.

Where two tiles overlap, one is drawn in magenta and the other in green: gray means they agree, coloured fringes mean
they don't. Stage positions (left), after Translate (middle), after grid refinement (right). Nornir test data, RC2
section 690, downsample 4.
```

## Assemble

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;max-width:600px;height:auto" aria-label="Assemble clip: one section with its tiles at their stage positions, a close-up where four tiles meet before and after assembly, then the whole assembled section. Text version below." poster="../_static/figures/nornir-stage-clips/assemble-still.png">
  <source src="../_static/figures/nornir-stage-clips/assemble.webm" type="video/webm">
  <source src="../_static/figures/nornir-stage-clips/assemble.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/nornir-stage-clips/assemble.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version (13 s, captioned, no sound): RC2 section 693 with its tiles averaged at their stage positions and a box
where four tiles meet. A full-resolution close-up of the box shows each membrane twice; it fades to the same place
drawn through the refined mosaic, where each membrane shows once. Last, the whole assembled section, one seamless
image. The close-up comes from the full-resolution tiles that `AssembleTiles` cuts from the same mosaic, because
`Assemble` writes the section only at downsample 16 and 32. Nornir test data, built with the published Nornir image.

`Assemble` renders the tiles through the mosaic's {term}`transform` into one image per section, at several
{term}`downsample` levels (16 and 32 in the TEM scripts for quantized sections, 8, 16 and 32 for legacy ones). For quantized imports, the contrast is set on these
assembled images (`AdjustAssembledContrast`), giving the `Leveled` images that the later stages read. Viking does not
need these images to show a section: it draws the tiles through the same transform.

```{figure} ../_static/figures/nornir-pipeline/03-assemble.png
:alt: Section 690 at one sixteenth of full resolution. Left, the four tiles averaged where the stage put them, with blurred cross-shaped seams where they overlap. Right, the assembled mosaic Nornir wrote, one continuous image with no visible seams.

The four tiles averaged at their stage positions (left) and the assembled mosaic after Translate and grid refinement
(right). Nornir test data, RC2 section 690, downsample 16.
```

## Blob filter

Sections are registered to each other on small images first, because a brute-force search on full-size images would
take too long. Shrinking a TEM image blurs its fine membranes into an even gray. `CreateBlobFilter` replaces each
pixel by how much its neighbourhood varies compared with the whole image, so areas of different texture become large
dark and light shapes. These shapes survive shrinking, so the next stage has something to match.

```{figure} ../_static/figures/nornir-pipeline/04-blob.png
:alt: Section 690 at one sixteenth of full resolution. Left, the assembled mosaic, where fine membranes are already hard to see. Right, the blob-filtered image, dark rounded outlines on white that mark where the texture changes; these large shapes stay visible when the image is shrunk further.

The assembled mosaic (left) and its {term}`blob filter` (right). Nornir test data, RC2 section 690, downsample 16.
```

## Slice-to-slice: brute force

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;max-width:600px;height:auto" aria-label="Section registration clip: two neighbouring sections before registration, after brute force and after grid refine, each as an overlay and then flipping between the sections. Text version below." poster="../_static/figures/nornir-stage-clips/section-registration-still.png">
  <source src="../_static/figures/nornir-stage-clips/section-registration.webm" type="video/webm">
  <source src="../_static/figures/nornir-stage-clips/section-registration.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/nornir-stage-clips/section-registration.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version (12 s, captioned, no sound): RC2 sections 694 and 693 at downsample 16 in three states: as built, after
brute force and after grid refine. Each state is shown first as an overlay (694 magenta, 693 green, gray where they
agree), then the view flips between the two sections twice a second. As built, unrelated tissue overlaps and the flip
jumps. After brute force and grid refine, the cell profiles and a dark gap between them stay in place when the view
flips; their fine detail changes, because each section is a different slice of tissue. Each section's gray levels are
evened out for the overlay. Nornir test data, the `TestIDocBuild` build the figures on this page use.

Each section lies on the grid at its own angle, so neighbouring sections can be rotated by any amount against each
other. `AlignSections` estimates the rotation of each section against its neighbour from the blob images (a
log-polar transform turns rotation and scale into shifts that one correlation finds), scores angles one at a time
around that estimate when it is unsure, also tries the section flipped, and keeps the rotation and shift that match
best ([Alignment theory](alignment-theory.md) has the details). `SelectBestRegistrationChain` then picks which neighbour each section is
registered to. The result is a {term}`slice-to-slice transform` (`.stos` file) per pair.

This is the stage most likely to go wrong, for example on a torn or folded section. A wrong pair is fixed by hand in
{term}`Pyre` before the later stages are trusted.

```{figure} ../_static/figures/nornir-pipeline/05-brute.png
:alt: A checkerboard of sections 693 and 694; the squares alternate between the two sections. Before, every square shows unrelated tissue and membranes break at each square border. After brute-force registration, cell outlines continue from one square into the next, with small breaks where the sections are distorted differently.

A checkerboard of two neighbouring sections: the squares alternate between section 693 and section 694. Where the
sections are registered, cell outlines continue across the square borders. Before registration (left) and after
brute force (right). Nornir test data, RC2 sections 693 and 694, downsample 16.
```

(nornir-registration-chain)=

### Which section registers to which

`AlignSections` lists the pairs to register from the sections that exist: each section is paired with its nearest
neighbour on the side of the {term}`center section` (`-NumAdjacentSections`), so every chain of registrations leads to
the center. `SelectBestRegistrationChain` picks the best pair when a section has more than one candidate: the one
whose two images correlate best over the tissue, after contrast normalisation. The chosen pairs are the build's
{term}`FinalStosMap`, one control per section; a losing pair stays only when its transform is locked
([Edit a StosMap](../how-to/edit-a-stosmap.md)).

A section that was never captured is not in the list, so its two neighbours are registered to each other across the
gap. A {term}`leaf section` (listed in the block's `NonStosSectionNumbers`) is still registered to a neighbour, but no
other section is registered to it; damage, a large hole or warp are the usual reasons. Every section farther from the
center is placed through the links before it, and a tracer must not follow a process through a section that isn't
there, so the chain steps over a missing or leaf section instead of through it.

```{figure} ../_static/figures/nornir-pipeline/registration-chain.png
:alt: A column of section numbers, 690 at the top to 697 at the bottom. Section 692 is a dashed gray box marked missing, and section 693 is a bold box marked as the center. Curved arrows point from each section to the section it is registered to; every arrow leads toward the center, and the arrow from 691 skips over the missing section to 693. Below, a checkerboard of sections 691 and 693 after grid refinement, with cell outlines continuing across the square borders.

The registration chain of the test build, drawn from its `FinalStosMap` (1): section 692 is missing, so 691 is
registered to 693. Below (2), a checkerboard of 691 and 693 after grid refinement: the squares alternate between the
two sections. Nornir test data, RC2 sections 690 to 697, downsample 16.
```

## Slice-to-slice: grid refine

Cutting and imaging stretch each section a little differently, so a rotation and shift cannot match two sections
everywhere. `RefineSectionAlignment` lays a grid of points over the pair and finds a local offset for each point,
first at downsample 32 and then at 16 in the TEM scripts. A neurite is followed from one section to the next, so the
remaining offset decides whether a tracer stays on the same cell.

```{figure} ../_static/figures/nornir-pipeline/06-grid-refine.png
:alt: The same checkerboard of sections 693 and 694 after brute force and after grid refinement. After grid refinement more membranes continue straight across the square borders.

The same checkerboard after brute force (left) and after grid refinement (right). Nornir test data, RC2 sections 693
and 694, downsample 16.
```

## Slice-to-volume

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;max-width:600px;height:auto" aria-label="Slice-to-volume clip: three sections stepped through as built and then in the volume, with a ring marking one place. Text version below." poster="../_static/figures/nornir-stage-clips/slice-to-volume-still.png">
  <source src="../_static/figures/nornir-stage-clips/slice-to-volume.webm" type="video/webm">
  <source src="../_static/figures/nornir-stage-clips/slice-to-volume.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/nornir-stage-clips/slice-to-volume.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version (12 s, captioned, no sound): RC2 sections 693, 694 and 695 shown one after another, forward and back,
with a ring marking the same place in each. As built, each section has its own coordinates and the tissue under the
ring changes from section to section. In the volume, after slice-to-volume, the same round cell profile stays under
the ring in all three sections. Nornir test data, the `TestIDocBuild` build.

The last stage puts every section into one coordinate system. `SliceToVolume` takes the
{term}`center section` as fixed and maps each other section through the chain of slice-to-slice transforms between
it and the center, giving one {term}`slice-to-volume transform` per section. `CreateVikingXML` publishes these
transforms; Viking uses them to show any section in register with its neighbours, so annotators page through the
volume and follow a cell from section to section.

```{figure} ../_static/figures/nornir-pipeline/07-slice-to-volume.png
:alt: A checkerboard of centre section 693 and section 690, which reaches the centre through section 691. Left, the two mosaics as built, the squares showing unrelated tissue. Right, both sections drawn in volume space with their slice-to-volume transforms; cell outlines continue across the square borders.

A checkerboard of the center section 693 and section 690, which is two steps away (690 to 691 to 693). Mosaics as
built (left) and both sections in volume space (right). Nornir test data, RC2 sections 690 and 693, downsample 16.
```

### Why registration matters

What registration buys a tracer: the same 30 RC1 sections stepped through in Viking twice at once, before
registration (left) and with the volume's registration (right) (13 s, captioned, no sound). Watch one cell near the
centre of each half.

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Why registration matters movie: 30 RC1 sections stepped through twice at once, unregistered on the left and registered on the right. Text version below." poster="../_static/figures/viking-clips/why-registration-matters-still.png">
  <source src="../_static/figures/viking-clips/why-registration-matters.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/why-registration-matters.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/why-registration-matters.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: RC1 sections 122 to 151 shown one after another at the same place in Viking, about three sections a
second, in two halves. Left, "Not registered": Viking draws each section in its own mosaic coordinates, as the
section was built and before slice-to-slice registration, so the same place in the view shows different tissue in
each section and a cell cannot be followed. Right, "Registered": the volume's slice-to-volume transforms put every section in one
space, so cell bodies and processes keep their places and each outline grows, shrinks or splits gradually; one cell
can be followed through all 30 sections. Where sections are misaligned, a tracer following one process continues on a
different cell's process: a wrong connection in the circuit.

## Further reading

Anderson et al. (2009) describe the original tools behind these stages: tile translation with Fourier-shift matching
and tension relaxation, grid refinement with a triangle mesh over each tile, and brute-force plus grid slice-to-slice
registration on blob-filtered thumbnails. Anderson JR et al. (2009) A computational framework for ultrastructural
mapping of neural circuitry. *PLoS Biology* 7(3): e1000074
[doi:10.1371/journal.pbio.1000074](https://doi.org/10.1371/journal.pbio.1000074).

Tissue images on this page: RC2 ([Marc et al. 2013](https://pubmed.ncbi.nlm.nih.gov/24016532/)).
