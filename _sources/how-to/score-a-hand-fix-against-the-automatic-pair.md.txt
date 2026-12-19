---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ScoreStosGroupQuality -StosGroup -Downsample -StosMap -Force)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (ScoreStosGroupQuality scores the group file and its Manual override; Copy manual override stos file to output)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/stosgroupnode.py (PathToManualTransform)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/stos_quality.py (pair_zncc, cache keys, entry_is_stale)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/files/stosfile.py (Save writes image paths relative to the .stos)"
  - "nornir:nornir-pyre/pyre/ui/windows/stosfilebrowser.py, pyre/stos_quality_browser.py, pyre/ui/widgets/stos_file_source_selector.py (File Source: Original / Manual)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.32 (sha256:244b2f01060e), run on a copy of the Nornir tutorial volume"
---

# Score a hand fix against the automatic pair

Before a hand registration replaces Nornir's, score both on the same images and decide which one the volume keeps.

A hand fix saved in Pyre goes into the pair's `Manual` folder; the next {term}`TEMAlign` run copies it over the automatic
result, and every section beyond the pair moves with it. A fix that looks right in one corner can be worse over the
whole overlap, and a neurite traced across a worse pair jumps into another cell. The score is a number for "do the
two sections' membranes line up", computed for both files the same way.

How to find the pairs worth fixing is [Find bad section pairs](find-bad-section-pairs.md); how to make the fix is
[Correct a registration in Pyre](correct-a-registration-in-pyre.md). This page is the step between them and the
re-run.

## Before you start

- A shell in the {term}`build appliance` with the volume folder in `VOL` ([Build a volume](build-a-volume.md)).
- The hand fix is saved as `Grid32/Manual/<pair file>` (Pyre's step 5), and `TEMAlign` has **not** run since. The
  re-run copies the fix over the automatic file, and the automatic one is then gone.

## 1. Score both files

```bash
nornir-build ScoreStosGroupQuality "$VOL" -StosGroup Grid -Downsample 32 -StosMap FinalStosMap
```

For each pair in the map it scores the group's file and, when there is one, the file of the same name in `Manual`:
the zero-normalized cross-correlation (ZNCC) of the control section and the warped mapped section over their
overlap, inside the tissue masks. Pairs scored before and not changed since are reused. It changes no image or
transform; it writes the scores to `$VOL/TEM/Grid32/stos_quality.json` and records Nornir's pair's score as
`PairZNCC` in the group's `VolumeData.xml`.

## 2. Compare

```bash
python3 -c "import json,sys; e=json.load(open(sys.argv[1]))['entries']
for k in sorted(e): print(f\"{e[k]['pair_zncc']:.3f}  {k}\")" "$VOL/TEM/Grid32/stos_quality.json" | grep 696-695
```

Put your pair's mapped and control section numbers in the `grep`. The output has one line for each file:

```text
0.187  696-695_ctrl-TEM_Leveled_map-TEM_Leveled.stos
0.009  Manual/696-695_ctrl-TEM_Leveled_map-TEM_Leveled.stos
```

The first line is Nornir's pair, the second your fix. Here the fix was the automatic pair shifted by 6 pixels at
{term}`downsample` 32, made on purpose for this page on the tutorial volume: it scores 0.009 against 0.187.

In Pyre's STOS folder browser the same scores are in the Quality column: set **File Source** to **Original** for
Nornir's file and to **Manual** for yours.

## 3. Decide

| Scores | What to do |
|---|---|
| The fix scores higher | Keep it. Re-run the refines (step 4). |
| About the same (within about 0.02) | Look at both in Pyre's Composite window. Keep the fix only if membranes continue across the pair where they did not before. |
| The fix scores lower | Open it again in Pyre and check where membranes appear twice. Or take the fix out (below) and keep Nornir's pair. |
| Both near 0 | The pose is wrong in both, or a section is damaged. See [Handle damaged and missing sections](handle-damaged-and-missing-sections.md), or ask for a hand registration through the review site ([Answer volume review questions](answer-review-questions.md)). |

The scores only compare files of the same pair at the same downsample. Their size depends on the tissue and the
contrast; never compare them across pairs or volumes.

## 4. Re-run the refines with the fix

```bash
TEMAlign "$VOL" -start-at RefineSectionAlignment#1 -stop-after RefineSectionAlignment#2
```

The log says `Copy manual override stos file to output: <pair file>`. Score again (step 1): both lines now show your
fix's score, because the group file is a copy of it. The second refine (`Grid16`) starts from your fix; score it with
`-Downsample 16`.

When every pair is right, build the volume ([Build a volume](build-a-volume.md), step 6) and, on an annotated
volume, refresh the annotations once ([Update volume positions](update-volume-positions.md)).

## Take a fix out again

Move the file out of `Manual` and re-run step 4:

```bash
mkdir -p "$VOL/../set-aside"
mv "$VOL/TEM/Grid32/Manual/696-695_ctrl-TEM_Leveled_map-TEM_Leveled.stos" "$VOL/../set-aside/"
TEMAlign "$VOL" -start-at RefineSectionAlignment#1 -stop-after RefineSectionAlignment#2
```

Nornir refines the pair again from the brute-force result. On the tutorial volume it came back with its original
score (0.187). The old `Manual/...` line stays in `stos_quality.json`; ignore it, the file is gone.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| No `Manual/...` line in step 2 | The fix is not in the group's `Manual` folder, or its name differs from the pair's file. | Save it again as in [Correct a registration in Pyre](correct-a-registration-in-pyre.md), step 5. |
| `ScoreStosGroupQuality failed for <path>: ...` | The images the `.stos` names cannot be read; Pyre writes them relative to the file, so a fix saved from another volume or moved by hand points elsewhere. | Open the pair from this volume's group folder in Pyre and save it again. |
| `Required Select matched nothing: XPath StosGroup[@Name='Grid3232'] ...` | `-StosGroup` takes the name without the downsample. | `-StosGroup Grid -Downsample 32`. |
| Both lines show the same score | `TEMAlign` ran after the fix was saved, so the group file is now the fix. | The automatic result is gone; take the fix out (above) to get it back and score it. |
| A score did not change after you saved the fix again | It is reused when the file's checksum is the same. | Add `-Force` to score every file again. |
