---
page-kind: explanation
sources:
  - "nornir:nornir-buildmanager 29ceea6 operations/block.py (_raise_if_every_pose_ambiguous)"
  - "nornir:docs/overview_alignment_theory.rst (moved here)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/arrange_mosaic.py"
  - "nornir:nornir-imageregistration cd1613a (release 1.7.42) arrange_mosaic.py _unlinked_tile_layouts: a tile no offset links gets a one-tile layout, placed by MergeDisconnectedLayoutsWithOffsets from its stage offsets"
  - "nornir:nornir-imageregistration/nornir_imageregistration/translate_report.py"
  - "nornir:nornir-imageregistration/nornir_imageregistration/blob_filter.py"
  - "nornir:nornir-imageregistration/nornir_imageregistration/stos_brute.py"
  - "nornir:nornir-imageregistration/nornir_imageregistration/local_distortion_correction.py"
  - "nornir:nornir-imageregistration/nornir_imageregistration/refine_shared/finalize.py (unlock_stale_finalized)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml"
  - "connectomes-docs:media/scripts/anim_brute_force.py"
  - "connectomes-docs:media/scripts/anim_grid_refine.py"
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
    accTitle: Three coordinate systems
    accDescr: Tile space, the pixels of one camera image, becomes mosaic space for one section through one transform per tile in the .mosaic file. A .stos file maps mosaic space to the neighbouring section's mosaic space. Chaining these to the center section gives volume space for all sections.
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

Shrinking a TEM image blurs membranes into an even gray, so {term}`brute force <brute-force registration>` on a shrunken image finds no peak. The
{term}`blob filter` keeps something to match: for each pixel it divides the image's median local variance by that
pixel's local variance (capped at a maximum), then stretches the result to 8 bits. Smooth regions become bright and
textured regions dark, and these large shapes survive shrinking.

## Placing tiles from many pairwise offsets

Translate measures an offset for every pair of overlapping tiles. The offsets do not fully agree with each other, so
Nornir treats each measured offset as a spring between two tiles and relaxes the layout until the springs pull as
little as possible (the tension vectors of Anderson et al. 2009). The stage positions from SerialEM are the starting
layout, so only overlapping pairs need to be measured; the work grows with the number of tiles, not with its square.

Some tiles end up linked to nothing: every offset measured to them was rejected or had no weight, or they overlap no
other tile. Such a tile is still kept. Like a block of tiles cut off from the rest, it is placed by its stage
position relative to its neighbours, so it is only as accurate as the stage. Its seams are worth a look in the
[mosaic report](../how-to/read-the-mosaic-report.md).

A group of tiles whose stage positions are wrong by more than the pair search covers can end up joined in the wrong
place. Two checks guard against it:

- **Join check.** After Translate, Nornir scores every overlap of the final layout by normalized cross-correlation,
  links tiles through overlaps whose texture continues, and flags a section where two blocks of tiles meet only
  through overlaps that do not match. The flag is written to a report beside the mosaic.

  In detail: each pair of tiles side by side or one above the other is scored (diagonal neighbours are left out).
  The score is the NCC of the two tiles' pixels where they overlap, on the downsample 4 tiles averaged down by 4
  again: 1 means the texture continues across the overlap, 0 means it is unrelated. Overlaps too small to score, or
  blank on one side, get no score. An overlap **matches** when its NCC is significantly above zero. The test allows
  for neighbouring pixels being alike (an effective sample size, so a large overlap does not count as many
  independent samples) and for testing all of a section's overlaps at once (a 5% false discovery rate,
  Benjamini-Hochberg). Tiles joined by matching overlaps form a **matched group**; in a good section all tiles form
  one group. The flags it raises and how to act on them:
  [Read the Translate report's needs-review split](../how-to/read-the-translate-reports-needs-review-split-and-act-on-it.md).
- **Manual offsets.** An operator can give a known offset between two tiles. It outweighs every measured offset ten
  to one, so one correct offset across a misjoin pulls the whole block into place.

The report, the offsets file and how to use them are in
[Fix a section's tile placement with manual offsets](../how-to/fix-tile-placement-with-manual-offsets.md).

For tracing, a misjoined block is serious: membranes look continuous inside the block, but every cell that crosses
its edge is cut or doubled. At the seam a membrane breaks or steps sideways, and a structure in the overlap shows
twice or not at all. A tracer who follows a neurite across it lands in another cell, and a synapse or gap junction
on the seam can be doubled, cut, or attached to the wrong profile. Every later step (grid refine, registration to
the neighbouring sections, the Viking tiles) is built on this layout, so a flag is cheapest to settle before the
section is registered.

## Registering sections to each other

Brute force compares one section with its neighbour on blob images. Phase correlation of the two images' Fourier
magnitudes, in log-polar form, estimates the rotation and a small change of scale; masked cross-correlation then finds
the shift at each candidate angle, and the rotation, scale and shift with the most significant peak win. The result
is a {term}`slice-to-slice transform`: the {term}`mapped section` is warped onto the {term}`control section`.

When the log-polar estimate is unsure, Nornir falls back to scoring angles one at a time: it turns the mapped section
through each angle within up to ±45° of the log-polar estimate (a narrower window the surer the estimate), finds the
best shift, and scores that pose by masked cross-correlation. `AlignSections -Method BruteForce` skips the log-polar
estimate and scores the full circle in 2° steps.
A confident log-polar answer can still be wrong. When the finished pose scores a masked cross-correlation below 0.15,
Nornir also runs the full brute-force angle sweep (upright and flipped) and keeps the pose with the more significant peak;
the log says `log-polar pose ... scored masked NCC r=... brute-force sweep chose ...`.

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Brute force movie: section 694 turns through every angle over section 693 while a plot records each angle's match score, which peaks sharply at 136 degrees. Text version below." poster="../_static/figures/nornir-algorithms/brute-force-still.png">
  <source src="../_static/figures/nornir-algorithms/brute-force.webm" type="video/webm">
  <source src="../_static/figures/nornir-algorithms/brute-force.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/nornir-algorithms/brute-force.vtt" srclang="en" label="English">
  Your browser cannot play this movie. It is described below.
</video>
```

The angle search on real sections: only one rotation makes the two sections' shapes overlap, and a wrong one would
put every traced cell beside the wrong neighbour. Nornir test data, RC2 sections 693 and 694, {term}`downsample` 16.

Text version of the movie: section 694 turns through every angle in 2 degree steps over section 693, and a plot below
records the match score of each angle. The score stays low except for one sharp peak at 136 degrees, where the two
sections' shapes overlap. Nornir refines angle and scale near the peak, and a checkerboard of the two sections then
shows cell outlines continuing from square to square. For this pair the default log-polar estimate was also unsure,
fell back to scoring angles, and found the same pose.

Brute force is the step most likely to go wrong, for example on a torn or folded section. A wrong pair is corrected
by hand in {term}`Pyre` before the grid refinements are trusted. If every chosen pair of a group is ambiguous (weight below 3), `AlignSections` writes all the pairs and then stops with a non-zero exit; the
[troubleshooting row](../how-to/build-a-volume.md) names the pairs to check.

Grid refinement then lays a {term}`grid` of points over the pair and measures a local offset at each point, first at
downsample 32 and then at 16 in the lab script. Each pass builds a new mesh transform from the offsets it trusts and
locks points that stop moving; the next pass mostly measures the rest (a locked point that no longer agrees with the
new transform is unlocked and measured again).

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Grid refine movie: a grid of points warps sections 693 and 694 until their membranes line up. Text version below." poster="../_static/figures/nornir-algorithms/grid-refine-still.png">
  <source src="../_static/figures/nornir-algorithms/grid-refine.webm" type="video/webm">
  <source src="../_static/figures/nornir-algorithms/grid-refine.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/nornir-algorithms/grid-refine.vtt" srclang="en" label="English">
  Your browser cannot play this movie. It is described below.
</video>
```

Grid refinement on real sections: each point is pulled by its own local match until membranes line up, so a neurite
traced across the pair stays on the same cell. Nornir test data, RC2 sections 693 and 694, downsample 8: finer than
the pipeline's 32 and 16, so the membranes show.

Text version of the movie: sections 693 (magenta) and 694 (green) are overlaid after brute force; gray means they
agree. A 5 by 5 grid of points appears, each with an arrow for how far its patch must move. The section warps so each
point moves by its arrow, the points that stop moving are locked, and a second and third pass measure the rest. A
close-up at full resolution then switches between brute force, where colours show the sections disagree, and grid
refinement, where the membranes of both sections line up.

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
  [Viking paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC3017751/) shows the composition.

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

Tissue images on this page: RC2 ([Marc et al. 2013](https://pubmed.ncbi.nlm.nih.gov/24016532/)).
