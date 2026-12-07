---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (MosaicToVolume, Assemble -Downsample 32 -ChannelPrefix Registered_, MosaicReport -Output VolumeReport, ExportImages -Output Registered)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (MosaicReport ColumnXPaths and -RowsPerPage, ListStosMap, ScoreStosGroupQuality, MarkSectionsDamaged)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/reporting.py (GenerateTableReport, DictToPages: rows highest section first, OutputPage names <report>_<n>.html from 1.7.38, AddPageNavigation)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py (AssembleTransformScipy: 'Cropping assembled image to volume boundary')"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.36 (sha256:50bc0b94f54a), 2026-12-07, CPU, a nine-section volume made from the Nornir tutorial capture (690 to 698, center 694, 692 with a dark band across 40% of every tile, the rest copies of 695 and 696 with noise): full TEMImport, TEMBuild, TEMAlign; a wrong Grid16 pair 697-696 (turned 8 degrees, shifted 8% of the width) put in Grid16/Manual and TEMAlign from RefineSectionAlignment#2, then taken out again; MarkSectionsDamaged 692 and TEMAlign; each Registered image compared with its neighbour and with the first build (ZNCC, phase correlation); ScoreStosGroupQuality on Grid16; MosaicReport -RowsPerPage 4"
  - "nornir:nornir-buildmanager dccb622, release 1.7.38 (HTMLPaths: later pages <name>_<n>.html; AddPageNavigation: Next only before the last page, Next and Prev name the target page's sections); image:ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), 2026-12-07: MosaicReport -RowsPerPage 1 on a four-section volume wrote VR.html, VR_1.html to VR_3.html; VR_1 links Next 695 and Prev 697, VR_3 has no Next"
---

# Read the volume report for registration faults

Scroll down the registered column of `VolumeReport.html`, find where the sections stop lining up, and tell which kind
of fault it is and which page fixes it.

Each section reaches the volume through the {ref}`chain of pairs <nornir-registration-chain>` between it and the
{term}`center section`. A wrong pair therefore moves its own section and every section beyond it, away from the
center. A tracer who crosses that point follows a neurite into a different cell, and every synapse found beyond it
belongs to the wrong neuron. The report shows the whole chain at once, so the shape of the fault along the series
tells you whether it is one pair, one damaged section, or something else.

This page reads the report. Scoring every pair and reading the overlays is
[Find bad section pairs](find-bad-section-pairs.md); the report's other columns are
[Read the mosaic report](read-the-mosaic-report.md).

## Before you start

- `TEMAlign` has run to the end, so the volume folder holds `VolumeReport.html` and the `VolumeReport/` folder of
  thumbnails. Open the file from the volume share in a browser.
- A shell in the build appliance with the volume folder in `VOL`
  ([Run the build appliance](run-the-build-appliance.md)), for step 2 and step 4.

## 1. Open the report

The report has one row per section, highest section number first. A volume of more than 50 sections is split into
pages: `VolumeReport.html` is the first, then `VolumeReport_1.html`, `VolumeReport_2.html` and so on, with links
to each page at the top. **Next** and **Prev** name the sections of the page they open; the last page has no
**Next**. In Nornir 1.7.37 and earlier the later pages are `VolumeReport__1.html` (two underscores), **Next** and
**Prev** name the current page's sections, and the last page's **Next** opens a missing file.

Each row starts with the section number, then two images:

| Column caption | What it is |
|---|---|
| `Registered_TEM.Leveled` | The section placed in the volume through its {term}`slice-to-volume transform` (`SliceToVolume1`), at {term}`downsample` 32. Every section's image has the same size, cropped to the volume's bounds. |
| `TEM.Leveled` | The section's own {term}`mosaic`, in its own frame. |

The other columns (defocus, drift, prune scores) are the mosaic report's.

<!-- media wanted: three registered-column thumbnails in a row from the test volume, a good run of sections, then the step at a wrong pair (697 and 698 turned), with the TEM.Leveled column beside them; RC2 test data, downsample 32. -->

## 2. Note the center and the chain

```bash
nornir-build ListStosMap "$VOL" -Block TEM -Name FinalStosMap
```

```text
Stosmap Name:   FinalStosMap
Center Section: 694
Control # Mapped #'s
691       690
692       691
693       692
694       693, 695
695       696
696       697
697       698
```

Each row lists a control section and the sections registered to it. Read it outward from the center: here 695 is
placed through 694, 696 through 695, and so on to 698. The sections above the center in the report (higher numbers)
form one arm, those below it the other.

## 3. Scroll down the registered column

Compare each registered image with the rows above and below it. Neighbouring sections show nearly the same tissue,
and its outline and the grey corners around it should stay in place from row to row.

Grey corners and wedges are not a fault: they are where a section does not cover the volume's frame. A section
turned a few degrees against the frame is not a fault either, if its neighbours are turned the same way.

Look for where that stops, and match it to a row of this table:

| What the registered column shows | What it is | What to do |
|---|---|---|
| From one section outward, every section is turned or shifted the same way against the sections nearer the center. | The pair between the first moved section and its control (from step 2) is wrong; the sections beyond it follow it. | Confirm with step 4, then [Correct a registration in Pyre](correct-a-registration-in-pyre.md). |
| One section is turned or shifted, and both its neighbours line up with each other. | Nothing is registered to this section: it is at the end of an arm, or it is marked damaged. Its own pair is wrong. | As above, for that section's pair. |
| One section shows a fold, a dark band, a tear or a hole, in the `TEM.Leveled` column too. | A damaged section. | [Handle damaged and missing sections](handle-damaged-and-missing-sections.md); to rank several, [Find damaged sections from the difference-image means](find-damaged-sections-from-the-difference-image-means.md). |
| A run of damaged sections, and the sections past them misplaced. | Damaged sections in the chain. | [Choose a registration layout for a series with many damaged sections](choose-a-registration-layout-for-a-series-with-many-damaged-sections.md). |
| A seam, a doubled block or a hole inside a section, in both columns. | The section's mosaic, not the registration. | [Read the mosaic report](read-the-mosaic-report.md). |
| The outline lines up, but part of the tissue is stretched or bent against its neighbours. | The grid refine bent the pair locally. | [Read the stos warp-metric heat maps](read-the-stos-warp-metric-heat-maps.md), then Pyre. |
| The center section is turned or shifted against both its neighbours, after the center was moved. | Nornir 1.7.37 or earlier moved the center: the new center kept its volume image from the old frame. One plain `TEMAlign` on 1.7.38 or later rebuilds it. | {ref}`The center's own volume images <center-channeltovolume-stays-in-the-other-frame>`. |
| Every section beyond one point is placed far off, and no pair there scores low in step 4. | Possibly a gap in the chain: those sections reach no center. | [Find and fix a gap in the registration chain](find-and-fix-a-gap-in-the-registration-chain.md). |

On the test volume, the pair `697-696` was replaced with one turned by 8 degrees and shifted by 8% of the section's
width. In the report, 697 and 698 moved together, and sections 690 to 696 stayed in place. The correlation between
the registered images of 696 and 697 fell from 0.54 to 0.20.

## 4. Confirm the pair

Score the pairs the volume was built from (`Grid16`) and list them, lowest first:

```bash
nornir-build ScoreStosGroupQuality "$VOL" -StosGroup Grid -Downsample 16 -StosMap FinalStosMap
python3 -c "import json,sys; e=json.load(open(sys.argv[1]))['entries']
for k,v in sorted(e.items(), key=lambda kv: kv[1]['pair_zncc']): print(f\"{v['pair_zncc']:.3f}  {k}\")" \
  "$VOL/TEM/Grid16/stos_quality.json"
```

The pair you found in step 3 should be at or near the top. On the test volume, the wrong `697-696` scored -0.004,
the pairs with the damaged 692 0.05 and 0.08, and the good pairs 0.33 to 0.37. What the scores mean, and the
overlay images to look at next: [Find bad section pairs](find-bad-section-pairs.md), steps 1 and 2.

## 5. Fix, and read the report again

Fix each fault with the page from the table in step 3. Each fix ends with a `TEMAlign` run, which writes the report
again. Reload it and check the rows around the fix.

A changed pair can change the volume's bounds. Then every section's registered image is written again, shifted by a
few pixels, even where nothing else changed (on the test, all nine). So compare the images with their neighbours,
not with an older copy of the report. After a fix is undone (the test took the wrong pair out of `Grid16/Manual`
again), the images come back byte for byte.

On an annotated volume, every fixed pair moves the annotations of the sections beyond it: read
[Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md) before the
first fix, and [update the volume positions](update-volume-positions.md) once, after the last.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| No `VolumeReport.html` | `TEMAlign` stopped before `MosaicReport`. | Run `TEMAlign "$VOL"` again; see [Run the TEM scripts](run-the-tem-scripts.md). |
| No registered column | `TEMAlign` stopped before `Assemble`, or an older Nornir built crushed sections. | [Find bad section pairs](find-bad-section-pairs.md), Troubleshooting. |
| The report's cells are black | Nornir before 1.7.34. | [Read the mosaic report](read-the-mosaic-report.md), Troubleshooting. |
| The last page's **Next** link opens a missing file, and **Next** names the current page's sections | A report written by Nornir 1.7.37 or earlier. | Use the numbered page links. Reports written by 1.7.38 or later link correctly. |
| A section was marked damaged, but the chain still runs through it | `TEMAlign` has not run since. | Run `TEMAlign "$VOL"`; `ListStosMap` then shows its neighbours registered past it. With `-NumAdjacentSections 2`, Nornir 1.7.36 can still choose a damaged section as a control if it is not marked; fixed in 1.7.37 ([Find damaged sections from the difference-image means](find-damaged-sections-from-the-difference-image-means.md)). |
