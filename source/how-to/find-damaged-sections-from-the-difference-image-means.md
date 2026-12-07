---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/rank_diff_image_means.py (this page's script)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (AssembleStosOverlays writes diff_, overlay_ and warped_ per pair; SelectBestRegistrationChain compares 'magick identify -format %[mean]' of the first Image node with the transform's checksum, which VolumeData.xml lists as the diff_ image)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/assemble.py (WriteStosPreviewImages: diff is |control - warped| as greyscale)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/blocknode.py (NonStosSectionNumbers)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (AssembleStosOverlays -StosGroup StosBrute -Downsample 64 before SelectBestRegistrationChain; Grid -Downsample 32 after the refine)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.36 (sha256:50bc0b94f54a), 2026-12-07, CPU, a nine-section volume made from the Nornir tutorial capture (690 to 698, center 694; 692, 693 and 697 with a dark band across 40% of every tile, the rest copies of 695 and 696 with noise): full TEMImport, TEMBuild, TEMAlign; the script on StosBrute64 and Grid32 with an md5 of every file in the volume before and after; magick identify of one diff_ image; ScoreStosGroupQuality on a copy for comparison; the script again after MarkSectionsDamaged 692-693,697 and TEMAlign to RefineSectionAlignment#2"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py at release 1.7.37 (26a685f: SelectBestRegistrationChain scores candidates with stos_quality.score_stos_contrasted on Leveled ds32 images and Assemble masks; '<n>: contrasted NCC by control ...; chose <c>')"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.37 (sha256:e1e6cdb1b14a), 2026-12-07, CPU, the same nine-section volume rebuilt: AlignSections -NumAdjacentSections 2 to SelectBestRegistrationChain; the contrasted NCC lines quoted; the same six winners as 1.7.36"
---

# Find damaged sections from the difference-image means

Rank every section pair of a volume by how much its two images differ, to find torn, folded or stained
{term}`section`s before you mark them damaged. The script only reads the images `TEMAlign` already wrote.

For each pair, `TEMAlign` writes a difference image (`diff_<mapped>-<control>_....png`): the control section minus
the mapped section as the registration places it, dark where the two agree and bright where they differ. A damaged
section differs from both of its neighbours, so both pairs it is in are bright. A section registered to a damaged
one inherits a wrong placement, and so does every section beyond it toward the end of the series: a neurite traced
across that pair lands in another cell. Finding the damaged sections early keeps them out of the
{ref}`registration chain <nornir-registration-chain>`.

## Before you start

- A shell in the build appliance with the volume folder in `VOL`
  ([Run the build appliance](run-the-build-appliance.md)):

  ```bash
  VOL=/storage4/Volumes/MyVolume
  ```

- `TEMAlign` has run at least through `SelectBestRegistrationChain`, so `$VOL/TEM/StosBrute64` holds a `diff_`
  image for every pair. Nothing else needs to stop: the script writes nothing.
- Download {download}`rank_diff_image_means.py <../../media/scripts/rank_diff_image_means.py>` and save it on the
  share in the folder above the volume, so the appliance sees it as `$VOL/../rank_diff_image_means.py`.

## 1. Rank the pairs

```bash
python3 "$VOL/../rank_diff_image_means.py" "$VOL" | tee diff-ranking.txt
```

The first list is every pair, highest mean first. `mean` is the mean of the `diff_` image as a fraction of white;
`x median` is that mean divided by the median of all pairs in the volume, so 1.3 means 30% brighter than a typical
pair. Nornir 1.7.37 does not use this number to choose controls (next section). In 1.7.36 and earlier
`SelectBestRegistrationChain` compared ImageMagick's `%[mean]` of the first image recorded for the transform, often
this difference image, which is brightness, not registration quality.

On the test volume, sections 692, 693 and 697 damaged (center 694):

```text
Pairs in StosBrute64, highest mean first (median of 8 pairs: 0.3197)
   mean x median  pair
 0.4081     1.28  691-692
 0.4064     1.27  697-696
 0.3897     1.22  693-694
 0.3741     1.17  698-697
 0.2654     0.83  695-694
 0.2556     0.80  690-691
 0.2540     0.79  696-695
 0.1682     0.53  692-693
```

Every pair above the median had a damaged section in it.

## 2. Read the sections along the series

The second list gives each section, in order, with the ratio of each pair it is in:

```text
Sections in order, with each pair they are in (x median); 'all above' = every pair above the median
    690  690-691 0.80  [one pair]
    691  690-691 0.80, 691-692 1.28
    692  691-692 1.28, 692-693 0.53
    693  692-693 0.53, 693-694 1.22
    694  693-694 1.22, 695-694 0.83
    695  695-694 0.83, 696-695 0.79
    696  696-695 0.79, 697-696 1.27
    697  697-696 1.27, 698-697 1.17  [all above]
    698  698-697 1.17  [one pair]
```

| Pattern | What it is | What to do |
|---|---|---|
| A section high on both sides (697) | The section differs from both neighbours: damaged. | Open both pairs' `overlay_` images to confirm ([Find bad section pairs](find-bad-section-pairs.md), step 2), then mark it. |
| A run of high pairs with one low pair inside (691-692 high, 692-693 low, 693-694 high) | Two damaged sections in a row that resemble each other, here 692 and 693 with the same fold. | Look at both; mark both. |
| One high pair between two low ones | One wrong registration, not a damaged section. | [Correct a registration in Pyre](correct-a-registration-in-pyre.md). |
| A high pair at the end of the series (698) | Only one pair: the script cannot tell which of the two is damaged. | Look at the overlay. |

The ratios only rank the pairs of one volume: a series with no damage still has half its pairs above the median.
Look at the overlays of the pairs at the top, and stop when they look like ordinary neighbours.

## 3. Mark what you confirmed

```bash
nornir-build MarkSectionsDamaged "$VOL" -Sections 692-693,697
```

Then register around them: [Handle damaged and missing sections](handle-damaged-and-missing-sections.md), steps 3
and 4, or, for several in a row,
[Choose a registration layout for a series with many damaged sections](choose-a-registration-layout-for-a-series-with-many-damaged-sections.md).
Run the script again afterwards to look at the new pairs across the damage (`691-694` and `698-696` on the test).
Marked sections are labelled `marked damaged`. The images of the pairs the chain no longer uses stay in the folder
and stay in the list (on the test, `691-692` and `698-697`), so compare only the new pairs with their neighbours. A
pair across a damaged section spans two section thicknesses, so on real tissue it is often brighter than pairs of
neighbours; look at its overlay before tracing through it.

## Why mark, rather than let Nornir choose

When a section has more than one candidate control (`-NumAdjacentSections 2`), Nornir 1.7.37's
`SelectBestRegistrationChain` keeps the candidate with the highest contrast-normalised correlation over the tissue
masks, and logs every score, for example
`691: contrasted NCC by control 692=-0.029 (overlap 0.89), 693=0.247 (overlap 0.99); chose 693`. A section's
candidates lie only toward the center, so when both are damaged one of them still wins: on the test volume 691 chose
the damaged 693 over the damaged 692, as 1.7.36 did by the mean
([Choose a registration layout](choose-a-registration-layout-for-a-series-with-many-damaged-sections.md)). Only a
section marked damaged is never chosen as a control.

In 1.7.36 and earlier the candidate with the lowest difference-image mean won, so a dark damaged section could win
whatever the registration.

## Cross-check with ZNCC

The ZNCC score of [Score every pair with ScoreStosGroupQuality](score-every-pair-with-scorestosgroupquality.md) does
not depend on brightness. On the test volume it put the same four pairs at the bottom (0.012 to 0.168, against
0.43 to 0.79 for the rest), so either ranking found the same sections. `ScoreStosGroupQuality` writes
`stos_quality.json` into the group folder; the script above writes nothing.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `No diff_*.png in <volume>/TEM/StosBrute64: run TEMAlign through AssembleStosOverlays first.` | `TEMAlign` stopped before the first `AssembleStosOverlays`, or the block is not `TEM`. | Run `TEMAlign "$VOL" -stop-after SelectBestRegistrationChain`, or pass `--block <name>`. |
| `ModuleNotFoundError: No module named 'PIL'` | The script ran outside the build appliance. | Run it in the appliance, or `python3 -m pip install numpy pillow`. |
| Damaged pairs no longer stand out with `--group Grid32` | After the grid refine the warped images follow the damage more closely (on the test, 697's pairs fell from 1.27 and 1.17 to 0.81). | Use the default group, `StosBrute64`. |
| Both directions of a pair in the folder (`695-694` and `694-695`) | The center was moved; the old pair's images were kept. | Nothing: the script averages them into one row. |
