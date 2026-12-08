---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/registration.py (TranslateTransform: ManualOffsetsChecksum, ManualOffsetsCount, Skipping locked transform; _RestoreManualOffsets; _SaveTranslateReport, NeedsReview)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/settings/mosaic_tile_offset.py (TileOffset: B minus A, Y X; nan nan no overlap; LoadMosaicOffsets, SaveMosaicOffsets, MosaicOffsetsChecksum)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/arrange_mosaic.py (KNOWN_OFFSET_WEIGHT_SCALE, _known_offset_links skip reasons, _apply_known_offsets)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/translate_report.py (TranslateReport fields, review_reasons, load_known_offsets)"
  - "nornir:nornir-buildmanager 90abc08 (release 1.7.42) operations/registration.py (Translated_<Input>_Graph.tsv, 'Translate Graph' data node); nornir-imageregistration translate_report.py (GRAPH_COLUMNS, GraphEdge sources measured/known/stage-merge/disconnected-merge, save_graph)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.42, 2026-12-08, CPU, MQTT off: TEMImport and TEMBuild of a fresh copy of nornir-testdata PlatformRaw/IDOC/RC2_4Square sections 695 and 696 wrote Translated_Prune_Graph.tsv (header as above) and a Translate Graph link in MosaicReport.html"
  - "nornir:nornir-imageregistration/nornir_imageregistration/transforms/factory.py (ParseRigid2DTransform: vp angle X Y)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh (Mosaic -RegistrationDownsample 4)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/xcontainerelementwrapper.py (Clean forgets the file signature: no false 'Could not re-read'; 2a7bac0, from 1.7.34)"
  - "connectomes-docs:media/scripts/tile_overlap_ncc.py"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.32 (sha256:244b2f01060e), run on a copy of the Nornir tutorial volume"
---

# Fix a section's tile placement with manual offsets

Tell Nornir's Translate step where one {term}`tile` sits relative to its neighbour, when it placed a tile or a block of
tiles wrongly, and rebuild the section's {term}`mosaic`.

Translate lays out each section's tiles by matching the overlaps between neighbouring tiles. Where an overlap has too
little texture, or the microscope stage moved further than the search covers, it can put a block of tiles in the
wrong place. On the assembled image that is a seam where membranes break, step sideways or show twice, and a tracer
can follow a neurite across it into the wrong cell. A manual offset is a measured fact Translate must respect: it
holds it with ten times the weight of any offset it measures itself, so one good row across a misjoin pulls the block
into place.

A manual offset is also easy to get wrong, and a wrong one moves good tiles. The worked example below shows both
outcomes on real data.

## Before you start

- A shell in the {term}`build appliance` with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md).
  {term}`TEMBuild` has run.
- The section to fix: from `NeedsReview="1"`, or a seam in `MosaicReport.html`
  ([Read the mosaic report](read-the-mosaic-report.md), "Find the sections flagged for review").
- {download}`tile_overlap_ncc.py <../../media/scripts/tile_overlap_ncc.py>` copied into the appliance (it needs only
  NumPy and Pillow, which the image has).
- The section's mosaic is not {term}`locked`: Translate skips a locked mosaic and logs
  `Skipping locked transform <path>`.
- If the volume has annotations, read
  [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md) first. A
  new mosaic moves the tissue under the section's annotations; [Replace a section's
  mosaic](replace-a-section-mosaic.md) moves them with it.

```bash
VOL=/storage4/Volumes/MyVolume
BACKUPS=/storage4/_nornir_backups
S=696
C="$VOL/TEM/$(printf %04d $S)/TEM"
```

## The files

Translate keeps three files beside each section's translated mosaic, in the channel folder (`$C`):

| File | What it holds |
|---|---|
| `Translated_Prune_TranslateReport.json` | What Translate did: its tile `groups`; `failed_pairs`, the overlaps it could not measure, with the reason; `known_offsets`, the manual offsets it applied, and `known_offsets_skipped`, with the reason; `median_ncc`, how well the overlaps match on the final layout; `review_reasons`, why the section was flagged. The report's **Translate Report** link opens it. |
| `Translated_Prune_ManualOffsets.csv` | Your manual offsets, one per row: `A B Y X comment`. Tile B's position minus tile A's, `Y` then `X`, in full-resolution pixels. `A B nan nan no overlap` says the two tiles do not overlap, and Translate drops whatever it measured between them. The first line is a header. The report's **Manual Offsets** link opens it. |
| `Translated_Prune_Graph.tsv` | Every offset Translate placed the tiles with, one tab-separated row each: tiles `A` and `B`, their groups (`component_A`, `component_B`), the offset `dy` `dx` (B minus A, full-resolution pixels), its `weight`, the overlap's `ncc`, its `source` (`measured`, `known` for a manual offset, `stage-merge` or `disconnected-merge` where a group was placed by the stage), and `residual_px`, how far the final layout is from the offset. A large `residual_px` on a `measured` row with weight is an offset the final layout disagrees with. The report's **Translate Graph** link opens it. |

Tile numbers are the tile image names without leading zeros: tile `15` is `015.png`.

## 1. Find the tiles at the join

1. Read the report:

   ```bash
   python3 -m json.tool "$C/Translated_Prune_TranslateReport.json"
   ```

   `review_reasons` names the blocks; `failed_pairs` names overlaps Translate could not measure.
2. Find where each tile sits. In `$C/Translated_Prune_Max0.5.mosaic` each tile has a line
   `Rigid2DTransform_double_2_2 vp 3 0 <X> <Y> fp 2 0 0`: its position in full-resolution pixels, **X before Y**.
   Tiles on either side of the seam, a tile width or less apart, are the pair.

## 2. Measure the offset

1. Open the two tiles at {term}`downsample` 4 in any image viewer that shows the pixel under the cursor (for example
   Fiji): `$C/Quantized/TilePyramid/004/<A>.png` and `<B>.png` (`Leveled` instead of `Quantized` for a section
   built with `TEMBuildLegacy`).
2. Find one structure in the overlap that shows in both tiles: a mitochondrion, a vesicle cluster, a membrane
   junction. Note its pixel position in each tile, `(yA, xA)` and `(yB, xB)`.
3. The offset is `Y = (yA - yB) x 4`, `X = (xA - xB) x 4`.
4. Check it against the layout's offset:

   % check: skip needs a built Nornir volume in the build appliance
   ```bash
   python3 tile_overlap_ncc.py "$VOL" $S <A> <B> <Y> <X>
   ```

   It prints the normalized cross-correlation of the overlap at the layout's offset and at yours. Overlaps whose
   texture continues score high (0.8 on the tutorial volume's good pairs); a misplaced overlap scores low.
5. Check the other overlaps of the tiles that will move. B moves, and every tile linked to B moves with it. Run the
   script for those pairs too, and add up the offsets around any closed loop of tiles (A to B to C back to A): a
   right layout comes back to zero. A candidate that scores better on one pair but breaks a loop of good pairs is
   wrong.

## 3. Add the row and rebuild

1. Keep a copy of the offsets file outside the volume folder:

   ```bash
   cp -p "$C/Translated_Prune_ManualOffsets.csv" "$BACKUPS/$(basename "$VOL")-$S-ManualOffsets-$(date -u +%F).csv"
   ```

2. Append the row, with a comment saying how you measured it:

   ```bash
   printf '%4d %4d %8.1f %8.1f %s\n' <A> <B> <Y> <X> "measured on 004" >> "$C/Translated_Prune_ManualOffsets.csv"
   ```

3. Rebuild:

   ```bash
   TEMBuild "$VOL"
   ```

   The log says `--- <path>/Translated_Prune_ManualOffsets.csv manual offsets changed`. Translate, grid refine,
   the assembled images and the Viking tiles of that section are made again; other sections are not touched. Then
   `TEMAlign "$VOL"` registers the pairs of that section again (`Input Images are Outdated`).

## 4. Check the result

1. In the report, `known_offsets` lists your row and `known_offsets_skipped` is empty.
2. `review_reasons` is empty, and `NeedsReview` is gone from the transform (this prints nothing):

   ```bash
   grep -l 'NeedsReview="1"' "$C/VolumeData.xml"
   ```

3. `median_ncc` is not lower than before. A lower value means the offset pulled good overlaps apart.
4. Look at the join in `MosaicReport.html`: membranes continue across it.

If the result is worse, remove the row (or restore the copy from step 3) and run `TEMBuild "$VOL"` again. Translate
then lays the tiles out as before: on the tutorial volume the mosaics and section pairs came back byte for byte.

## Worked example: a failed pair on the tutorial volume

Section 696 of the tutorial volume (RC2 test data, four tiles in a 2 x 2 grid) was built on a copy with Nornir
1.7.32. Its report has one failed pair and no review reasons (an excerpt):

```json
{
  "failed_pairs": [{"A": 15, "B": 397,
    "reason": "No match: masked NCC 0.245 is below 0.5 x the section median (0.296)"}],
  "median_ncc": 0.8154937853933313,
  "review_reasons": []
}
```

Tiles 15 and 0 form the left column, 397 and 398 the right. Matching structures in both tiles at level 004, then on the
full-resolution tiles, gave a direct offset for 15-397 that scores better than the layout's:

```text
python3 tile_overlap_ncc.py "$VOL" 696 15 397 20 3638
layout    Y=    99.3 X=  3660.4 NCC=0.22
candidate Y=    20.0 X=  3638.0 NCC=0.45
```

The other three overlaps match well where the layout has them (NCC 0.81 for 15-0, 0.86 for 397-398, 0.57 for 0-398),
and going round the loop 15 → 0 → 398 → 397 gives `Y=92 X=3656` for 15-397, close to the layout's `99.3 3660.4`, not
to the candidate. So the candidate breaks the loop.

The row `15 397 20.0 3638.0` was added anyway, on the copy, to see what happens. `TEMBuild` applied it (the report's
`known_offsets` lists it, and tile 397 moved to exactly `Y=20 X=3638` from tile 15). Tile 398 moved with 397, and the
0-398 overlap fell from NCC 0.57 to 0.27; the report's `median_ncc` fell from 0.82 to 0.74. The offset was wrong:
15-397 is a weak overlap (each tile is distorted a little near its edge, which grid refine corrects later), not a
misjoin. Removing the row and running `TEMBuild` again restored the original mosaic.

The lesson: a failed pair alone is not a reason for a manual offset. Add one where the report flags a block, or the
assembled image shows a seam, and the loop check agrees.

## Troubleshooting

| Symptom or message | Cause | Fix |
|---|---|---|
| Nothing was rebuilt after editing the offsets file | The mosaic is locked: `Skipping locked transform <path>`. | Unlock it ([Re-run a build after a change](re-run-a-build-after-a-change.md)), then `TEMBuild`. |
| `Known offset 15 -> 999 ignored: tile(s) [999] not in the mosaic.` | A tile number that is not in the section's mosaic (a typo, or a pruned tile). The row is listed in `known_offsets_skipped`. Adding it still rebuilds the section once: Nornir rebuilds when the file's contents change, before it knows which rows apply. The next builds do not rebuild while the file stays the same. This is intended. | Correct or remove the row (that is another edit, so one more rebuild). |
| `Known offset <A> -> <B> ignored: the pair also has a known offset.` | A `nan nan` (no overlap) row for a pair that also has an offset row. | Keep one of the two. |
| `Could not parse histogram line #<n>: ...` | A row that is not `A B Y X [comment]`, separated by spaces. The row is left out. | Fix the row; numbers only in the first four columns. |
| `Manual offsets file <path> was missing; restored <n> offsets from <report>` | The offsets file was deleted, or not copied with the volume; Translate wrote it again from the report. | Nothing; check the restored rows. |
| `Manual offsets file <path> is missing, and <mosaic> was built with <n> manual offsets that cannot be restored. Not rebuilding it; ...` | Both the offsets file and the report are gone. The existing mosaic is kept. | Restore the offsets file from a backup. To rebuild without offsets, delete the mosaic. |
| The block moved, but the seam is now elsewhere | The offset was measured with A and B swapped, or as A minus B. | Swap the signs of `Y` and `X`, or the tile numbers, and rebuild. |
