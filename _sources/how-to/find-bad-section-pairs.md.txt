---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py at 29ceea6 (_raise_if_every_pose_ambiguous, AllBrutePosesAmbiguousError)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (AssembleStosOverlays StosBrute 64 and Grid 32; MosaicReport -Output VolumeReport; ExportImages -Output Registered)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ScoreStosGroupQuality, AssembleStosOverlays)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (AssembleStosOverlays: overlay_, diff_, warped_; ScoreStosGroupQuality: stos_quality.json, PairZNCC)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/assemble.py (WriteStosPreviewImages: mapped magenta, control green, diff |control - warped|)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/stos_quality.py (pair_zncc, DEFAULT_MAX_SIDE)"
  - "nornir:nornir-pyre/pyre/ui/windows/stosfilebrowser.py (ZNCC column from stos_quality.json, tinted by percentile)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/reporting.py (report rows)"
  - "connectomes-docs:media/scripts/nornir_volume_report_figures.py"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.32 (sha256:244b2f01060e), run on a copy of the Nornir tutorial volume"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.34 (sha256:49d1418d27a5), the Nornir tutorial volume (figures)"
  - "nornir:nornir-buildmanager 4e9becf (TEMAlign writes Grid32.VikingXML right after AssembleStosOverlays -StosGroup Grid, before RefineSectionAlignment#2)"
---

# Find bad section pairs

Find the pairs of neighbouring sections that Nornir registered wrongly, before you fix them in Pyre and before the
volume is published.

Each pair's registration is a {term}`slice-to-slice transform` (`.stos` file) that maps one section onto its
neighbour. A wrong one shows as a section shifted, turned or bent against its neighbours. A tracer follows a neurite
from section to section, so a wrong pair sends it into another cell, and every synapse found beyond that point is
assigned to the wrong neuron. A volume has hundreds of pairs; this page narrows them to the few worth opening.

The fix for each bad pair is [Correct a registration in Pyre](correct-a-registration-in-pyre.md).

## Before you start

- A shell in the {term}`build appliance` with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md).
- {term}`TEMAlign` has run at least through the first grid refine (`Grid32`), which writes an overlay of every pair. Steps 3
  and 4 need the whole of `TEMAlign`.
- Pair names are `<mapped>-<control>`: in `696-695`, section 696 is mapped onto section 695 (the
  {term}`control section`).

## 1. Score every pair

```bash
nornir-build ScoreStosGroupQuality "$VOL" -StosGroup Grid -Downsample 32 -StosMap FinalStosMap
```

This scores how well each pair's two images match where the `.stos` puts them (a zero-normalized cross-correlation,
ZNCC, over the whole overlap) and writes the scores to `$VOL/TEM/Grid32/stos_quality.json`. It only reads the
images; nothing is rebuilt. A second run scores only pairs that changed. Other groups, the options and what the file
holds: [Score every pair with ScoreStosGroupQuality](score-every-pair-with-scorestosgroupquality.md).

List the pairs, lowest score first:

```bash
python3 -c "import json,sys; e=json.load(open(sys.argv[1]))['entries']
for k,v in sorted(e.items(), key=lambda kv: kv[1]['pair_zncc']): print(f\"{v['pair_zncc']:.3f}  {k}\")" \
  "$VOL/TEM/Grid32/stos_quality.json"
```

The scores only rank the pairs of one volume. Their size depends on the tissue and contrast; a good pair on the
tutorial volume scores 0.19. Look first at the lowest tenth, and at any pair that scores far below its neighbours.
Pyre shows the same scores in the Quality column of its STOS folder browser, low ones tinted magenta.

## 2. Look at the overlays of the low pairs

For each pair, `TEMAlign` writes three images into `$VOL/TEM/Grid32/` (and the same at the brute-force stage into
`StosBrute64/`):

| File | What it shows |
|---|---|
| `overlay_<pair>_ctrl-..._map-....png` | The mapped section in magenta over the control section in green. Where they agree the tissue is grey; where they do not, each membrane shows twice, once in each colour. |
| `diff_<pair>_ctrl-..._map-....png` | The difference of the two images: dark where they agree, bright where they differ. |
| `warped_<pair>_ctrl-..._map-....png` | The mapped section as the `.stos` warps it, in the control section's frame. |

```{figure} ../_static/figures/volume-report/pair-overlay-diff.png
:alt: Left: the overlay image of section pair 696-695 at downsample 32, section 696 in magenta over section 695 in green. Where both sections have tissue the image is grey with a green tint and only small magenta and green fringes, so the membranes line up; a strip along the right and bottom edges is pure green, where only section 695 has tissue. Right: the difference image of the same pair, dark where the sections agree, with faint bright membrane lines, and bright in the strip only one section covers.

A good pair: the overlay (left) and difference (right) of pair 696-695 in the tutorial volume's `Grid32`, enlarged
2x. RC2 test data.
```

A bad pair looks like the first figure of [Correct a registration in Pyre](correct-a-registration-in-pyre.md):
every membrane doubled across the whole overlap, or doubled in one part only (a fold, a tear, a local bend). A pure
colour strip at an edge is not a fault: there, only one section has tissue.

The overlays are at {term}`downsample` 32, where a cell body is a few pixels across. For a closer look, open the pair
in Pyre, or page through `Grid32.VikingXML` in Viking; a `TEMAlign` stopped after `RefineSectionAlignment#2` has
written it.

## 3. Flip through the registered sections

Once `TEMAlign` has run to the end, every section is mapped into the volume, and `$VOL/Registered/` holds one image
per section at downsample 32 (`0695_Registered_TEM_Leveled.png`, ...). Open them as a stack in an image viewer that
plays an image sequence (in Fiji: **File → Import → Image Sequence**) and step through. Structures should drift
slowly from section to section. A section whose tissue jumps, turns or flips, then returns at the next section, has a
bad pair to one side of it.

This catches what the scores miss: a pair that matches well locally but is turned as a whole, and a pair that maps a
section onto the wrong neighbour.

## 4. Or read the volume report

`TEMAlign` also writes `VolumeReport.html` in the volume folder: the rows of the
[mosaic report](read-the-mosaic-report.md), one per section, highest section number first, with the registered image
added as the first column.

```{figure} ../_static/figures/volume-report/volume-report-rows.png
:alt: Two rows of a Nornir volume report, sections 696 (top) and 695 (bottom). Each row shows the section number, the registered image in volume space and the section's own mosaic image, with lock, display-range and tiles labels beneath. The registered image of 696 is turned a few degrees, with grey corners where it does not cover the frame; the registered image of 695 is not turned.

The first two columns of the tutorial volume's report: the registered image (`Registered_TEM.Leveled`) and the
section's own mosaic (`TEM.Leveled`), shown as written. RC2 test data.
```

Text version: under each image are a lock label (Unlocked), the display range and a tiles label: Unoptimized (Quantized) under the registered image, Optimized (Quantized) under the mosaic.

Scroll down the first column and compare each registered image with the rows above and below, as in step 3. When
one looks wrong, its other columns tell you whether the fault is in the section's own mosaic (a seam, a hole: see
[Read the mosaic report](read-the-mosaic-report.md)) rather than in the pair.

## 5. Decide what to do with each pair

| What you see | Likely cause | What to do |
|---|---|---|
| Membranes doubled across the whole overlap; the section turned or shifted against both neighbours | The brute-force search chose a wrong pose. | [Correct a registration in Pyre](correct-a-registration-in-pyre.md). |
| Doubled in one part only, matched elsewhere | A fold, tear or bend that grid refine could not follow. | Pyre, step 4 (refine the detail). |
| The section itself is torn, folded or mostly missing | Damage in the section. | [Handle damaged and missing sections](handle-damaged-and-missing-sections.md): leave it out of the chain. |
| A seam, hole or doubled block inside one section, in every pair it is part of | The section's mosaic, not the pair. | [Read the mosaic report](read-the-mosaic-report.md); [fix the tile placement](fix-tile-placement-with-manual-offsets.md). |
| The registered stack jumps, but both pairs of that section look right | The chain maps the section through an unexpected neighbour. | `nornir-build ListStosMap "$VOL" -Block TEM -Name FinalStosMap` lists which neighbour each section registers to ([Handle damaged and missing sections](handle-damaged-and-missing-sections.md), step 3). |

Fix the pairs before `TEMAlign` builds the volume, or rebuild it afterwards ([Build a volume](build-a-volume.md),
step 6). On an annotated volume, every fixed pair moves the annotations of the sections beyond it: refresh them once,
after the last fix ([update volume positions](update-volume-positions.md)).

## Troubleshooting

| Symptom or message | Cause | Fix |
|---|---|---|
| `Required Select matched nothing: XPath StosGroup[@Name='Grid3232'] under <volume>/TEM` | `-StosGroup` takes the group name without the downsample (`Grid`, not `Grid32`); `-Downsample` adds the number. | Run it as in step 1. |
| No `overlay_*.png` in `Grid32` | `TEMAlign` stopped before `AssembleStosOverlays`. | Run `TEMAlign "$VOL" -stop-after RefineSectionAlignment#2` again; see [Run the TEM scripts](run-the-tem-scripts.md). |
| `StosBrute <group>: every one of the <n> pair(s) has an ambiguous pose (weight < 3), so the poses are likely wrong and later stages would refine from them:`, then one line per pair `<pair>: angle <a> deg, weight <w>`, then `The .stos files are written. Place a Manual .stos for these pairs in <group folder>/Manual, or rerun AlignSections with other brute settings (-Method, -AngleRange, -Downsample).`; `AlignSections`/`StosBrute` exits non-zero | Every pair the run chose registered below the weight threshold, so none has a clearly best pose and a refine would start from poses that are probably all wrong. The `.stos` files are written, so you can score them and open their overlays. Pairs without a recorded weight do not count as ambiguous; one pair with a clear pose keeps the per-pair `ambiguous pose` warnings only. | Open the overlays of the listed pairs (step 2). Place a Manual `.stos` for each ([Correct a registration in Pyre](correct-a-registration-in-pyre.md)), or rerun `AlignSections` with another `-Method`, `-AngleRange` or `-Downsample` ([Narrow the brute-force search](narrow-the-brute-force-search-with-anglerange-and-noflipcheck.md)); the same row is in [Build a volume](build-a-volume.md). |
| `$VOL/Registered` is empty or missing | `TEMAlign` has not run to the end. | [Build a volume](build-a-volume.md), step 6. |
| The report's cells are black and the text cannot be read | An old report on the volume has `bgcolor="None"` on its table cells, which browsers draw nearly black. | Run `TEMAlign` again to rewrite the report, or select the text. |

Tissue images on this page: RC2 ([Marc et al. 2013](https://pubmed.ncbi.nlm.nih.gov/24016532/)).
