---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ScoreStosGroupQuality -StosGroup -Downsample -StosMap -MaxSide -Force)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (ScoreStosGroupQuality: Automatic and Manual files, No transform found for mapping, failed for, PairZNCC, scored= reused=)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/stos_quality.py (compute_pair_zncc, _warp_stos_to_control, entry_is_stale, load_quality_cache, PairZnccResult, refine summary)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/refine_shared/cell_roles.py (masked_zncc)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (groups TEMAlign writes; it does not run ScoreStosGroupQuality)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.34 (sha256:49d1418d27a5), run on a copy of the Nornir tutorial volume, 2026-12-06"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (fails when no pair was scored, failed= in the summary: 9122add; refine summary from the pair's own folder: b51fb58; both release 1.7.35)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/stos_quality.py (find_refine_diagnostics_for_stos, f25d46f) and refine_shared/runtime_config.py (NORNIR_REFINE_PASS_DIAGNOSTICS)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), a copy of the Nornir tutorial volume, 2026-12-06: SliceToVolume1 fails with exit 1 and names the downsample folders"
---

# Score every pair with ScoreStosGroupQuality

Give every section pair in a {term}`StosGroup` a number for how well its two sections line up, and read those numbers.

`ScoreStosGroupQuality` warps each pair's mapped section onto its {term}`control section` the way the `.stos` file
says, and measures how alike the two images are: the zero-normalized cross-correlation (ZNCC) over the area both
sections cover. Where membranes land on membranes the score is high; a pair that is shifted, turned or bent scores
lower. It is the quickest way to rank hundreds of pairs and open only the few that may send a traced neurite into the
wrong cell.

`TEMAlign` does not run it; you run it when you want the scores. What to do with a low pair is
[Find bad section pairs](find-bad-section-pairs.md); scoring your own fix against Nornir's is
[Score a hand fix against the automatic pair](score-a-hand-fix-against-the-automatic-pair.md).

## Before you start

- A shell in the build appliance with the volume folder in `VOL` ([Build a volume](build-a-volume.md)).
- `TEMAlign` has written the group you want to score (see the table in step 1).

## 1. Pick the group

| Group | Options | Scores |
|---|---|---|
| `StosBrute64` | `-StosGroup StosBrute -Downsample 64 -StosMap FinalStosMap` | The brute-force pose of each pair, on the `Blob` images. |
| `Grid32` | `-StosGroup Grid -Downsample 32 -StosMap FinalStosMap` | The first grid refine. The usual group to score: its overlays are the ones you open next. |
| `Grid16` | `-StosGroup Grid -Downsample 16 -StosMap FinalStosMap` | The second grid refine, which the volume is built from. |
| `SliceToVolume16` | `-StosGroup SliceToVolume -Downsample 16 -StosMap SliceToVolume` | Each section against the {term}`center section` through the whole chain ({term}`slice-to-volume transform`). |

`-StosGroup` takes the group name without the number; `-Downsample` adds it. `-StosMap` picks which pairs to score:
`FinalStosMap` is the chain the volume uses. The full-resolution groups (`SliceToVolume1`, `SliceToVolumeLinear1`)
cannot be scored, because their `.stos` files name full-resolution section images that Nornir does not write (see
Troubleshooting).

## 2. Score

```bash
nornir-build ScoreStosGroupQuality "$VOL" -StosGroup Grid -Downsample 32 -StosMap FinalStosMap
```

The log ends with one line that says what it did:

```text
ScoreStosGroupQuality: scored=1 reused=0 failed=0 cache=<volume>/TEM/Grid32/stos_quality.json
```

(Before Nornir 1.7.35 the line has no `failed=` part.)

`scored` pairs were computed now; `reused` pairs had a score already and their `.stos` has not changed. It reads the
images only. It writes `stos_quality.json` in the group folder and copies each score onto the pair's `Transform` in
that group's `VolumeData.xml` (attribute `PairZNCC`). No image or transform changes, and nothing downstream rebuilds.

## 3. List the scores

Lowest first:

```bash
python3 -c "import json,sys; e=json.load(open(sys.argv[1]))['entries']
for k,v in sorted(e.items(), key=lambda kv: kv[1]['pair_zncc']): print(f\"{v['pair_zncc']:.3f}  {k}\")" \
  "$VOL/TEM/Grid32/stos_quality.json"
```

```text
0.187  696-695_ctrl-TEM_Leveled_map-TEM_Leveled.stos
```

One line per `.stos` file. A line starting `Manual/` is a hand fix saved in Pyre, scored next to Nornir's pair
([Score a hand fix against the automatic pair](score-a-hand-fix-against-the-automatic-pair.md)).

## 4. Read the numbers

ZNCC runs from -1 to 1. 1 would be two identical images; 0 means no relation; a negative score means bright and dark
are swapped, which two sections of the same tissue never are when aligned.

- **Compare pairs within one group only.** The score depends on the images: their {term}`downsample`, the filter
  (`Blob` at brute force, `Leveled` after), the tissue and the contrast. On the tutorial volume the same pair scored
  0.428 in `StosBrute64`, 0.187 in `Grid32` and 0.325 in `Grid16`. None of these says the pair got worse or better;
  they are different images.
- **Look for the outliers.** Start with the lowest tenth of the group and with any pair that scores far below the
  pairs on either side of it. Two neighbouring sections of good tissue score alike, so a dip marks a pair worth
  opening, or a damaged section.
- **A score near 0** means the two sections share almost no structure where the `.stos` puts them: a wrong pose, a
  section mapped onto the wrong neighbour, or a section that is mostly fold or tear.
- **A score is not a threshold.** No number means "good" for every volume; the tutorial's good pair scores 0.19 at
  `Grid32`. Decide by opening the pair's overlay ([Find bad section pairs](find-bad-section-pairs.md), step 2).

Only the area inside both sections' tissue masks counts, so blank resin and the edge of the section do not lower the
score.

## What `stos_quality.json` holds

One entry per `.stos`, keyed by its path relative to the group folder:

| Field | Meaning |
|---|---|
| `pair_zncc` | The score. |
| `downsample` | How much the images were shrunk before scoring, relative to the group's own images: `1.0` means not shrunk. Images larger than `-MaxSide` pixels on their longest side are shrunk to it. |
| `max_side` | The `-MaxSide` used (default 2048). |
| `stos_checksum`, `stos_mtime_ns` | Which version of the `.stos` was scored. |
| `scored_at` | When, in UTC. |

A `refine` field (`pass`, `lock_frac`, `median_lock_zncc`) appears only when the refine wrote diagnostic files for
that pair. From Nornir 1.7.35 they are read from `<group>/refine_diagnostics/<pair>/refine_passNN_diagnostics.npz`,
the pair's own folder; a refine writes them only when run with `NORNIR_REFINE_PASS_DIAGNOSTICS=1` (or plots on),
which `TEMAlign` does not set. Before 1.7.35 every pair got the newest such file in the group folder, which could be
another pair's: ignore `refine` fields written then.

## Score again after a change

Run step 2 again. A pair is scored again when its `.stos` file's contents change (its checksum); a pair whose file is
the same is reused, even if the file was touched or copied. To score everything again, for example after replacing a
section's images, add `-Force`:

```bash
nornir-build ScoreStosGroupQuality "$VOL" -StosGroup Grid -Downsample 32 -StosMap FinalStosMap -Force
```

A damaged or hand-edited `stos_quality.json` is not an error: the command starts an empty one and scores every pair.
Deleting the file does the same.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `Required Select matched nothing: XPath StosGroup[@Name='Grid3232'] under <volume>/TEM` | The downsample was given twice: `-StosGroup Grid32 -Downsample 32`. | `-StosGroup Grid -Downsample 32`. |
| `Required Select matched nothing: XPath StosMap[@Name='<name>'] under <volume>/TEM` | No StosMap of that name. | `grep -o '<StosMap Name="[^"]*"' "$VOL/TEM/VolumeData.xml"` lists the maps; use `FinalStosMap`, or `SliceToVolume` for the slice-to-volume groups. |
| `the following arguments are required: -Downsample` | `-Downsample` (or `-StosGroup`, `-StosMap`) left out. | All three are required, as in step 1. |
| `ScoreStosGroupQuality: none of the 1 pairs in <volume>/TEM/SliceToVolume1 could be scored. First failure, <stos>: <volume>/TEM/0695/TEM/Leveled/Images/001/0695_TEM_Leveled.png is missing; 0695_TEM_Leveled.png exists at downsample 016, 032; ...` (Nornir 1.7.35 and later; exit 1) | A full-resolution group: there is no single full-resolution image to score against. The message names the downsample folders that have the image. | Score `SliceToVolume16` instead (step 1). |
| `ScoreStosGroupQuality failed for <stos>: Unable to load image: <volume>/TEM/0695/TEM/Leveled/Images/001/0695_TEM_Leveled.png`, then `scored=0 reused=0` (before 1.7.35) | The same. The command still exits 0, and the file has no entries. | The same. |
| `ScoreStosGroupQuality: scored=<n> reused=<n> failed=<n> (first: <reason>)` with `failed` above 0 (1.7.35 and later) | Some pairs could not be scored; the others were. The run exits 0. | Read the first reason; the failed pairs have no entry in `stos_quality.json`. |
| `ScoreStosGroupQuality failed for <...>/Manual/<pair>.stos: Unable to load image: ...` | A `.stos` copied into `Manual` by hand: its image paths are relative to the folder it was saved in. | Save the fix from Pyre in this volume's group folder ([Score a hand fix against the automatic pair](score-a-hand-fix-against-the-automatic-pair.md)). |
| `No transform found for mapping: 513 -> 512` | The StosMap names a pair the group does not have, e.g. a trial group made for a few sections. | Nothing, if you meant to leave it out; see [Try registration settings side by side](try-registration-settings-side-by-side.md). |
| A score did not change after you edited the pair | Saved to a different file, or the group's file was not rewritten yet. | Check which file the line names; re-run the refine, or add `-Force`. |
