---
page-kind: explanation
sources:
  - "nornir:docs/overview_alignment_theory.rst (moved here)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/arrange_mosaic.py"
  - "nornir:nornir-imageregistration/nornir_imageregistration/translate_report.py"
  - "nornir:nornir-imageregistration/nornir_imageregistration/blob_filter.py"
  - "nornir:nornir-imageregistration/nornir_imageregistration/stos_brute.py"
  - "nornir:nornir-imageregistration/nornir_imageregistration/transforms/addition.py"
  - "nornir:nornir-imageregistration/nornir_imageregistration/transforms/meshwithrbffallback.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/registration.py"
  - "Papers:19855814.pdf (Anderson et al. 2009, PLoS Biology)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Molecular Vision)"
---

# Alignment theory

Why Nornir aligns a volume in the order it does, which kind of error each transform removes, and how an error that
is left over shows up when you trace neurons and synapses.

For what each stage does to the images, with figures, see [Nornir TEM pipeline](nornir-tem-pipeline.md). For the
commands, see [Build a volume](../how-to/build-a-volume.md); for the flags, Nornir's
[TEM build scripts](https://nornir.github.io/guides/tem_scripts.html).

## Three coordinate systems

Every point in a volume can be written in three coordinate systems, and Nornir builds one {term}`transform` for each
step between them.

```{mermaid}
flowchart TB
    T["Tile space<br/>pixels of one<br/>camera image"] -->|".mosaic: one<br/>transform per tile"| M["Mosaic space<br/>one section"]
    M -->|".stos: section to<br/>its neighbour"| N["Neighbour's<br/>mosaic space"]
    N -->|"chained to the<br/>center section"| V["Volume space<br/>all sections"]
```

1. **Tile space.** The pixels of one camera image. A {term}`section` of RC1 is about 250 µm across and is imaged at
   2.18 nm per pixel as roughly 950-1,100 overlapping {term}`tiles <tile>` (Anderson et al. 2011).
2. **{term}`Mosaic space`.** One coordinate system for a whole section. The {term}`mosaic` holds one transform per
   tile that places it here.
3. **{term}`Volume space`.** One coordinate system for all sections, defined by the {term}`center section`. Each
   section gets one {term}`slice-to-volume transform`.

Viking stores annotations in mosaic space and computes their volume positions through the slice-to-volume
transform, so a better registration later moves the annotations with it.

## One transform for each kind of error

Each step fixes a different physical cause, from the largest and simplest to the smallest and most local.

| Error | Cause | Transform that removes it |
|---|---|---|
| A tile is shifted | The microscope stage does not reach its reported position exactly | Translation per tile (Translate) |
| A tile is slightly warped | Image aberrations within each camera image | Grid per tile (mosaic grid refine) |
| A whole section is rotated and shifted | Each section lies on its grid at its own angle | Rigid: rotation, scale and shift per section (brute force) |
| A section is stretched or folded in places | Cutting, floating and imaging distort each section differently | Grid per section pair (slice-to-slice grid refine) |

Coarse transforms come first because the fine steps search only a small area around their starting point: they
need the image already roughly in place.

## Measuring an offset: correlation

Almost every measurement in Nornir answers one question: by how much is image B shifted against image A? Nornir
answers it by correlating the two images with Fourier transforms, which scores every possible shift at once; the best
shift is the peak. Anderson et al. (2009) used phase correlation for its speed on large images. Nornir now uses masked
normalized cross-correlation (Padfield 2012) for every shift (tile overlaps, section offsets, grid refinement): pixels outside the tissue or the overlap are left
out of the score instead of being filled in, so near a tissue edge or a fold the peak stays at the true shift.

Nornir measures on small images first and on larger ones later. A {term}`downsample` of 4 has one sixteenth of the
pixels, so a search over it is much faster, and the result is refined at a lower downsample. The
{term}`pyramid level` folders are named by that factor: level 1 is full resolution, and a higher level is a smaller
image.

Shrinking a TEM image blurs membranes into an even gray, so brute force on a shrunken image finds no peak. The
{term}`blob filter` keeps something to match: for each pixel it divides the image's median local variance by that
pixel's local variance (capped at a maximum), then stretches the result to 8 bits. Smooth regions become bright and
textured regions dark, and these large shapes survive shrinking.

## Placing tiles from many pairwise offsets

Translate measures an offset for every pair of overlapping tiles. The offsets do not fully agree with each other, so
Nornir treats each measured offset as a spring between two tiles and relaxes the layout until the springs pull as
little as possible (the tension vectors of Anderson et al. 2009). The stage positions from SerialEM are the starting
layout, so only overlapping pairs need to be measured; the work grows with the number of tiles, not with its square.

A group of tiles whose stage positions are wrong by more than the pair search covers can end up joined in the wrong
place. Two checks guard against it:

- **Join check.** After Translate, Nornir scores every overlap of the final layout by normalized cross-correlation,
  links tiles through overlaps whose texture continues, and flags a section where two blocks of tiles meet only
  through overlaps that do not match. The flag is written to a report beside the mosaic.
- **Manual offsets.** An operator can give a known offset between two tiles. It outweighs every measured offset ten
  to one, so one correct offset across a misjoin pulls the whole block into place.

The report and the offsets file are described in Nornir's
[Translate report and manual offsets](https://nornir.github.io/guides/tem_scripts.html#translate-report-and-manual-offsets).

For tracing, a misjoined block is serious: membranes look continuous inside the block, but every cell that crosses
its edge is cut or doubled.

## Registering sections to each other

Brute force compares one section with its neighbour on blob images. Phase correlation of the two images' Fourier
magnitudes, in log-polar form, estimates the rotation and a small change of scale; masked cross-correlation then finds
the shift at each candidate angle, and the rotation, scale and shift with the most significant peak win. The result
is a {term}`slice-to-slice transform`: the {term}`mapped section` is warped onto the {term}`control section`.

Brute force is the step most likely to go wrong, for example on a torn or folded section. A wrong pair is corrected
by hand in {term}`Pyre` before the grid refinements are trusted.

Grid refinement then lays a {term}`grid` of points over the pair and measures a local offset at each point, first at
downsample 32 and then at 16 in the lab script.

## Composing the volume

Nornir picks a {term}`center section`. For any other section, it takes the control points of that section's
slice-to-slice transform and passes them through each transform between it and the center. The result is one
transform that maps the section into volume space in a single step, instead of a chain applied at view time.

Two consequences follow:

- **Errors accumulate along the chain.** A section ten steps from the center carries the residual error of every
  pair between them. A bad pair near the center misplaces every section beyond it, which is why a wrong brute-force
  pair is fixed before the volume is built.
- **Points outside the mesh.** A grid transform covers only the area where it measured points. Points outside it are
  placed by a smooth fit through the nearest measured points (a radial basis function), so the edges of a section
  follow its interior instead of snapping back. Figure 2 of the
  [Viking paper](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3017751/) shows the composition.

Viking applies these transforms to the tiles as it draws them, so it needs no re-rendered copy of the volume.

## What this means for tracing

- A seam error inside a section can cut a membrane or a vesicle cloud in two, or show one structure twice. In
  Anderson et al. (2009), four overlapping tiles placed by translation alone were off by between nothing and 7.8 nm,
  about a third of a vesicle; grid refinement then removes the remaining warp.
- A slice-to-slice error moves a neurite sideways between sections, so a tracer can step onto its neighbour. This
  matters most for thin processes; most cells, terminals, synapses and gap junctions extend well over 100 nm and
  survive an occasional bad section (Anderson et al. 2011).
- An error near the center section affects every section beyond it. Check brute-force pairs before trusting the
  volume.

## References

- Anderson JR et al. (2009) A computational framework for ultrastructural mapping of neural circuitry.
  *PLoS Biology* 7(3): e1000074. [doi:10.1371/journal.pbio.1000074](https://doi.org/10.1371/journal.pbio.1000074)
- Anderson JR et al. (2011) Exploring the retinal connectome. *Molecular Vision* 17: 355-379.
  [PMID 21311605](https://pubmed.ncbi.nlm.nih.gov/21311605/)
- Padfield D (2012) Masked object registration in the Fourier domain. *IEEE Transactions on Image Processing*
  21(5): 2706-2718. [doi:10.1109/TIP.2011.2181402](https://doi.org/10.1109/TIP.2011.2181402)
