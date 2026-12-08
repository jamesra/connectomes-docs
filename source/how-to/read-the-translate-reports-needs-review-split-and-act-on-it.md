---
page-kind: how-to
sources:
  - "nornir:nornir-imageregistration/nornir_imageregistration/translate_report.py (TranslateReport fields; check_joins: overlaps scored by NCC on the final layout, block-averaged by SCORE_DOWNSAMPLE 4, MIN_SCORED_PIXELS 64; matched at MATCH_FDR 0.05 with Benjamini-Hochberg and the Clifford-Richardson-Hemon effective sample size; MIN_SECONDARY_BLOCK_TILES 10, MIN_FLAGGED_GROUP_TILES 3, MIN_FLAGGED_JOIN_PAIRS 2; the four review_reasons texts; _find_seams)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/arrange_mosaic.py (TranslateTiles2: report.groups, failed_pairs; _FindTileOffsets failure reasons: 'No match: masked NCC ... below 0.5 x the section median', 'No shift has enough valid overlap ... (weight 0)', FloatingPointError, ValueError; MATCH_NCC_RATIO 0.5)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/registration.py (TranslateTransform: report path, ManualOffsetsChecksum; _SaveTranslateReport: NeedsReview='1', '<mosaic> needs review: <reason>' logged as an error and a warning, NeedsReview removed when the reasons are gone)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh (Mosaic -RegistrationDownsample 4)"
  - "connectomes-docs:media/scripts/tile_overlap_ncc.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml and operations/registration.py at release 1.7.41 (buildmanager 5f3bdb7, q001170: Mosaic -inter_tile_distance default 1 and -first_pass_inter_tile_distance default half of it reach TranslateSettings; read only when the Translate settings file is written; arrange_mosaic does not read first_pass_inter_tile_distance_scale)"
  - "Rehearsal 2026-12-07, the published Nornir image (prod-1.7.41), CPU, MQTT off, a copy of nornir-testdata PlatformRaw/IDOC/RC2_4Square sections 693-695 after TEMBuild: Translated_Prune_Settings.json 1.0 and 0.5; Mosaic -inter_tile_distance 0.5 -first_pass_inter_tile_distance 0.3 on 693 with the file present: no message, settings and mosaics unchanged (md5); file removed: 'Removing outdated file', settings 0.5 and 0.3, new Translated and Grid mosaics; removed again with -inter_tile_distance 0.5 alone: 0.5 and 0.25, mosaics identical to the 0.3 run"
  - "Rehearsal 2026-12-07, image ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), CPU, MQTT off, on a copy under a scratch folder: nornir-testdata PlatformRaw/MRC/SmallMouse section 2 (16 frames of 4096 x 4096): ImportMRC -CropTo 4080, TEMBuild (exit 0; one 'needs review' line, NeedsReview='1'); the four join pairs measured with a phase correlation of the level-4 tiles and scored with tile_overlap_ncc.py; one manual offset row added; TEMBuild (exit 0; 'manual offsets changed'; review_reasons and failed_pairs empty, NeedsReview gone). The test data are not tissue from an example volume"
---

# Read the Translate report's needs-review split and act on it

Read why Nornir flagged a section's tile layout for review, decide whether a block of tiles is really misplaced, and
fix it or accept it before the section is registered.

Translate places each section's {term}`tile`s by matching the overlaps of neighbouring tiles. Where it cannot match
them (too little texture, or a stage position off by more than it searches), it places a tile or a block of tiles by
its {term}`stage` position alone. When that position is wrong, the assembled section has a seam where the tissue does
not continue: a membrane breaks or steps sideways, a structure in the overlap shows twice or not at all. A tracer who
follows a neurite across that seam lands in another cell, and a synapse or gap junction that sits on the seam can be
doubled, cut, or attached to the wrong profile. Every later step (grid refine, registration to the neighbouring
sections, the Viking tiles) is built on this layout, so the flag is cheapest to settle now.

The flag is a check, not a verdict: it says the images do not confirm part of the layout. This page shows how to read
it; the fix itself is [Fix a section's tile placement with manual
offsets](fix-tile-placement-with-manual-offsets.md).

## Before you start

- A shell in the {term}`build appliance` with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md).
  {term}`TEMBuild` has run.
- {download}`tile_overlap_ncc.py <../../media/scripts/tile_overlap_ncc.py>` copied into the appliance.
- If the volume has annotations, read
  [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md) first.

## How Nornir decides a section needs review

After Translate has placed the tiles, it scores every overlap of the final layout (each pair of tiles side by side or
one above the other; diagonal neighbours are left out). The score is the normalized cross-correlation (NCC) of the two
tiles' pixels where they overlap, on the downsample 4 tiles averaged down by 4 again: 1 means the texture continues
across the overlap, 0 means it is unrelated. Overlaps too small to score, or blank on one side, get no score.

An overlap **matches** when its NCC is significantly above zero. The test allows for neighbouring pixels being alike
(so a large overlap does not count as many independent samples) and for testing all of a section's overlaps at once
(a 5% false discovery rate). Tiles joined by matching overlaps form a **matched group**. In a good section all tiles
form one group.

The section is flagged when any of these holds:

| Reason in the report and the log | What makes it true | What it usually is |
|---|---|---|
| `Besides its main block of <n> tiles, the mosaic has blocks of <m> tiles that no matching overlap connects to it.` | A matched group of 10 or more tiles, besides the largest. | A large block placed by stage position, or held apart by a strip of poor tiles. |
| `The mosaic splits into blocks that overlap only where their texture does not continue (block sizes ...). Largest join: <a> and <b> tiles, median NCC <x> across <k> overlaps, against <y> for the section. ...` | Two matched groups of at least 3 tiles each overlap in at least 2 scored overlaps, and none of those overlaps matches. | A block misplaced at its join: the split this page is named for. |
| `<n> overlaps along <k> line(s) do not match although both of their tiles match the tiles around them, ...` | At least 2 unmatched overlaps inside one group whose two tiles share no matching neighbour. | A row or column shifted against its neighbours. |
| `A group of <n> tiles overlaps no other tile, so only its stage position placed it and nothing can check it.` | A Translate group of at least 3 tiles, other than the largest, with no overlap to any other tile. | Tiles separated by a gap in the capture, or a stage position far off. Nothing in the images can confirm it. |

Smaller groups are listed in the report but not flagged: a lone tile of blank resin, or a corner tile with little
texture, is routinely on its own.

**Failed pairs are a different list.** `failed_pairs` lists overlaps Translate itself could not use while placing
the tiles (for example `No match: masked NCC 0.135 is below 0.5 x the section median (0.469)`). A failed pair alone
does not flag a section: its tiles are usually held in place by their other neighbours. It matters when the failed
pairs are the only links between two blocks, which is what the join check above finds.

## 1. List the flagged sections

```bash
grep -rl 'NeedsReview="1"' "$VOL" --include=VolumeData.xml
```

Each path printed is a section's channel folder (`$VOL/TEM/<section>/TEM/VolumeData.xml`). The build log says the
same thing as it happens, as an `ERROR` line in the errors file and as a `WARNING`:

```text
ERROR - ..._SaveTranslateReport - /w/vol/TEM/0002/TEM/Translated_Prune_Max0.5.mosaic needs review: The mosaic splits into blocks that overlap only where their texture does not continue (block sizes 12, 4 tiles). ...
```

## 2. Read the report

For one section:

```bash
S=2
C="$VOL/TEM/$(printf %04d $S)/TEM"
python3 -c '
import json, sys
d = json.load(open(sys.argv[1]))
for k in ("review_reasons", "matched_groups", "joins", "seams", "failed_pairs", "known_offsets", "known_offsets_skipped", "median_ncc"):
    print(k, json.dumps(d[k]))
' "$C/Translated_Prune_TranslateReport.json"
```

The fields this check adds to the report (the others are described in
[Fix a section's tile placement with manual offsets](fix-tile-placement-with-manual-offsets.md), "The files"):

| Field | What it holds |
|---|---|
| `matched_groups` | Tile numbers of each matched group, largest first. One group: every overlap is confirmed by the images. |
| `joins` | For each two matched groups that overlap: their indexes in `matched_groups`, sizes, the number of overlaps and scored overlaps between them, their median NCC, and `flagged`. |
| `seams` | Unmatched overlaps inside one group whose tiles share no matching neighbour: the tiles, the pairs, the median NCC, and `flagged`. |
| `scored_pairs`, `median_ncc` | How many overlaps were scored, and their median NCC: the section's own baseline. |
| `needs_review` | True when `review_reasons` is not empty. |

Tile numbers are the tile image names without leading zeros (`5` is `005.png`).

## 3. Decide what the flag means

Find the tiles on either side of the join or seam: the `matched_groups` named by a flagged `joins` entry, or the
`pairs` of a flagged seam. Score each pair across it at the layout's position:

```bash
python3 tile_overlap_ncc.py "$VOL" $S <A> <B>
```

Then look at the same place in the assembled image (`MosaicReport.html`, [Read the mosaic
report](read-the-mosaic-report.md)).

| What you find | What it means | What to do |
|---|---|---|
| Low NCC across the join (well under the section's `median_ncc`), and a visible seam: membranes break or step | The block is misplaced. | Measure the offset across the join and add a manual offset (step 4). |
| Low NCC, but one side of the join is resin, a fold, a knife mark or out-of-focus tissue | Nothing to match: the layout may be right. | Check the tissue on both sides lines up by eye. If it does, accept the flag and note it for annotators. If you cannot tell, treat it as misplaced. |
| A group that overlaps no other tile | There is a gap in the capture; its position comes from the stage only. | Nothing can measure it from the images. Note the section for annotators: no neurite should be traced across the gap. |
| A seam along a row or column | That row or column is shifted. | Measure one pair across the seam and add a manual offset, as for a block. |

Do not add a manual offset for a failed pair that is not on a flagged join or seam; the worked example in [Fix a
section's tile placement with manual offsets](fix-tile-placement-with-manual-offsets.md) shows how that moves good
tiles.

## 4. Fix a misplaced block

1. Measure the offset of one tile pair across the join (tile B's position minus tile A's, `Y` then `X`, in
   full-resolution pixels) and check it, with the loop check, as in [Fix a section's tile placement with manual
   offsets](fix-tile-placement-with-manual-offsets.md), section 2. Translate holds a manual offset at ten times the
   weight of any it measures, so one good row across the join is enough to move the block.
2. Add the row, keep a copy of the old file, and rebuild, as in that page's section 3:

   ```bash
   TEMBuild "$VOL"
   ```

   The log says `--- <path>/Translated_Prune_ManualOffsets.csv manual offsets changed`.
3. Check the result:
   - `review_reasons` is empty and `grep -l 'NeedsReview="1"' "$C/VolumeData.xml"` prints nothing. Nornir removes
     the flag itself when the reasons are gone.
   - `matched_groups` is one group.
   - `median_ncc` is not lower than before.
   - The join looks continuous in `MosaicReport.html`.
4. Run `TEMAlign "$VOL"`: the section's pairs are registered again with the new mosaic.

### When many overlaps fail because the stage positions are off

A manual offset fixes one join. When the stage positions are off across the whole section, Translate can compare a
larger part of each pair of tiles instead. `Mosaic -inter_tile_distance` is a scale from 0 to 1, not a distance: the
factor applied to the distance between two overlapping tiles' centres before their overlap is cut out. 1 (the
default) compares only the overlap the stage positions give; a smaller value moves the centres closer, so more of each
tile is compared, and 0 compares the whole tiles. `-first_pass_inter_tile_distance` (default: half of
`-inter_tile_distance`) is recorded in the settings file but has no effect: every pass uses `-inter_tile_distance`.

Translate reads these options only when it first writes the section's `Translated_Prune_Settings.json`. Once that
file exists, a `Mosaic` run with other values changes nothing and says nothing. To try another value on a section that
was already translated, move its settings file aside and run `Mosaic` for that section:

```bash
mv "$C/Translated_Prune_Settings.json" "$C/Translated_Prune_Settings.json.before"
nornir-build Mosaic "$VOL" -Sections $S -Channels TEM -InputFilter Quantized -RegistrationDownsample 4 -InputTransform Prune -OutputTransform Grid -inter_tile_distance 0.5
grep inter_tile "$C/Translated_Prune_Settings.json"
```

```text
Removing outdated file: .../Translated_Prune_Max0.5.mosaic, outdated compared to .../Translated_Prune_Settings.json
  "first_pass_inter_tile_distance_scale": 0.25,
  "inter_tile_distance_scale": 0.5,
```

The section's `Translated` and `Grid` mosaics are made again, so back the section up first
([Back up and restore a section](back-up-and-restore-a-section.md)). Then read the report again (step 2) and compare
it with the old one; if the old layout was better, restore the backup. Later `TEMBuild` runs keep the new settings
file. On an annotated section, read
[Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md) first: a new
layout moves the tissue under the annotations.

## Worked example: a column placed by its stage position

Section 2 of the SmallMouse MRC test capture (16 tiles of 4080 x 4080 after `-CropTo 4080`, a 4 x 4 grid) was
imported with `ImportMRC` and built with `TEMBuild`. The log and the transform flagged it:

```text
/w/vol/TEM/0002/TEM/Translated_Prune_Max0.5.mosaic needs review: The mosaic splits into blocks that overlap only where their texture does not continue (block sizes 12, 4 tiles). Largest join: 12 and 4 tiles, median NCC 0.063 across 4 overlaps, against 0.962 for the section. A block is probably misplaced; see joins in the report.
```

The report (an excerpt):

```json
{
  "failed_pairs": [
    {"A": 0, "B": 4, "reason": "No match: masked NCC 0.135 is below 0.5 x the section median (0.469)"},
    {"A": 1, "B": 5, "reason": "No match: masked NCC 0.096 is below 0.5 x the section median (0.468)"},
    {"A": 2, "B": 6, "reason": "No match: masked NCC 0.122 is below 0.5 x the section median (0.469)"},
    {"A": 3, "B": 7, "reason": "No match: masked NCC 0.103 is below 0.5 x the section median (0.468)"}
  ],
  "median_ncc": 0.9617760468495862,
  "matched_groups": [[4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15], [0, 1, 2, 3]],
  "joins": [{"groups": [0, 1], "group_sizes": [12, 4], "pairs": 4, "scored_pairs": 4,
             "ncc_median": 0.06259026413614688, "flagged": true}]
}
```

Tiles 0 to 3 are the first column. All four overlaps with the second column (tiles 4 to 7) failed, so Translate
placed the column by the stage positions, and its overlaps with tiles 4 to 7 do not match (NCC 0.00 to 0.10). The
other 20 overlaps match (median 0.96).

A phase correlation of the level-4 tiles found the column about 600 pixels closer to the second column than the stage
said. `tile_overlap_ncc.py` confirmed it for every pair across the join:

```text
python3 tile_overlap_ncc.py "$VOL" 2 1 5 52 2844
layout    Y=   133.3 X=  3436.9 NCC=0.07
candidate Y=    52.0 X=  2844.0 NCC=0.92
```

| Pair | Layout NCC | Measured `Y X` | NCC there |
|---|---|---|---|
| 0-4 | 0.10 | `76 2792` | 0.93 |
| 1-5 | 0.07 | `52 2844` | 0.92 |
| 2-6 | 0.03 | `56 2864` | 0.85 |
| 3-7 | 0.00 | `60 2880` | 0.88 |

The loop 0 → 1 → 5 and 0 → 4 → 5 closed to within 8 pixels. One row, `1 5 52.0 2844.0 measured on 004`, was added
to `Translated_Prune_ManualOffsets.csv` and `TEMBuild` run again. Translate then measured the other three pairs
itself: `failed_pairs`, `joins` and `review_reasons` were empty, `matched_groups` was one group of 16, `median_ncc`
rose from 0.962 to 0.966, and `NeedsReview` was gone from the transform. The pairs across the old join scored 0.80
to 0.92 where the new layout put them.

<!-- media wanted: two crops of the downsample-16 assembled image of the test section 2 around the join between the
first and second tile columns, before and after the manual offset; the "before" shows the doubled band of tissue,
the "after" continuous membranes. Test data, not an example volume: needs a decision before it is published. -->

## Troubleshooting

| Symptom or message | Cause | Fix |
|---|---|---|
| `NeedsReview="1"` stays after a fix | The fix did not reach Translate: the mosaic is locked (`Skipping locked transform <path>`), or the offsets file is unchanged. | Unlock it ([Lock and unlock a mosaic or section by hand](lock-and-unlock-a-mosaic-or-section.md)), check the row is in the file, run `TEMBuild` again. |
| The reason changes from a split to a seam, or names other tiles | The block moved, but not all the way, or it pulled other tiles along. | Score the pairs of the new join; check the offset with the loop check. A wrong row is worse than none: remove it. |
| `Known offset <A> -> <B> ignored: ...` | The row names a tile not in the mosaic, or a pair that also has a `nan nan` row. | See [Fix a section's tile placement with manual offsets](fix-tile-placement-with-manual-offsets.md), Troubleshooting. |
| `No qualifying tile overlaps found among <n> tiles -> Using stage coordinates. ...` | No two tiles overlap by enough to measure: every tile is placed by the stage. | Check the capture has overlapping tiles. The section cannot be checked from the images. |
| The section is flagged on every rebuild, and the join is blank resin on one side | Nothing to match across the join. | Accept it once you have looked; note it in the volume's records. |
