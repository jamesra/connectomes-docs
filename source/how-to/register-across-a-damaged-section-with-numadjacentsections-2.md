---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (AlignSections -NumAdjacentSections, default 1)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/transforms/registrationtree.py (CreateRegistrationTree, AdjacentPairs: each section paired with every section up to N places toward the center)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (CreateOrUpdateSectionToSectionMapping; SelectBestRegistrationChain: candidates scored by the ImageMagick mean of their Diff_Brute image, lowest wins (_pick_best_mean_transform); only controls that are no longer candidates are removed, so the old row of a section whose winner changed stays; SliceToVolumeFromRegistrationTreeNode: a direct-to-center copy is replaced when its input changed only since 17afdbc)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (AlignSections -NumAdjacentSections 1)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35, 2026-12-07, CPU, on a five-section volume made from the Nornir tutorial capture (694 = 696 with noise, 697 = 695 with a dark band across 40% of every tile, 698 = 696 with noise; center 696): full build with -NumAdjacentSections 1; then AlignSections -NumAdjacentSections 2, the rest of TEMAlign, with and without removing the old FinalStosMap rows and moving the stale SliceToVolume16 files aside; md5 of every .stos before and after; a second -NumAdjacentSections 2 run; a plain TEMAlign afterwards."
  - "image:ghcr.io/jamesra/nornir:prod-1.7.36 (sha256:50bc0b94f54a), 2026-12-07, CPU, a nine-section volume made the same way (690 to 698, center 694; 692, 693, 697 with the dark band): AlignSections -NumAdjacentSections 2 to SelectBestRegistrationChain left 4 sections under two controls; losing rows removed; the rest of TEMAlign without moving files aside rewrote 690, 691, 696, 697 and 698, including 696, newly registered to the center; a plain TEMAlign afterwards removed the extra pairs."
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py at release 1.7.37 (9044f44: SelectBestRegistrationChain removes a section's losing rows, 'Removed <n> FinalStosMap row(s) that lost to ...'; 26a685f: candidates scored by contrasted masked NCC, '<n>: contrasted NCC by control ...; chose <c>')"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.37 (sha256:e1e6cdb1b14a), 2026-12-07, CPU, the same nine-section volume: AlignSections -NumAdjacentSections 2 to SelectBestRegistrationChain chose the same six winners as 1.7.36, removed the 4 losing rows itself and left no section under two controls; the rest of TEMAlign rewrote 690, 691, 696, 697 and 698; a plain TEMAlign afterwards removed the 4 extra pairs"
---

# Register across a damaged section with -NumAdjacentSections 2

Let Nornir choose, for each section, between its neighbour and the section beyond it, so a section next to a torn or
folded one is registered across the damage instead of through it.

With the default (`-NumAdjacentSections 1`) each section is registered to its one neighbour on the side of the
{term}`center section`. With `2` it is also registered to the section after that, and `SelectBestRegistrationChain`
keeps, for each section, the candidate whose pair correlates best over the tissue (Nornir 1.7.37; in 1.7.36 and
earlier the one whose difference image is darkest). A damaged section matches its
neighbours badly, so the sections next to it tend to be placed across it, and every section beyond follows
through the better pair. A pair across a section spans two section thicknesses: cells change more between its two
images, so check it before tracing through it.

## Choose between this and marking the section damaged

| | `-NumAdjacentSections 2` | [Mark the section damaged](handle-damaged-and-missing-sections.md) |
|---|---|---|
| Who decides which pairs skip a section | Nornir, by a correlation score, for every section | You, for the sections you name |
| Lasts through later runs | **No.** A plain `TEMAlign` goes back to one neighbour (tested: `Removing 698 -> 696: No longer considered a valid control section.`). Run it this way every time. | Yes. |
| Brute-force work | About twice the pairs | Only the new pairs |
| Use when | Damage you have not yet found section by section; or to compare the two choices | You know which sections are bad |

On the test volume the choice also moved a section that was not next to the damage: 694 went from 695 to 696
because the test copy of 694 nearly matched 696. On a real volume, check every section whose control changed
(step 4), not only the ones next to the damage.

## Before you start

- A shell in the build appliance with the volume folder in `VOL`
  ([Run the build appliance](run-the-build-appliance.md)), and no other pipeline running on the volume.
- On a volume with annotations: read [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md),
  back up ([Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md)) and lock the mosaics of
  annotated sections.
- Save the current chain and transforms, to see afterwards what changed:

  ```bash
  nornir-build ListStosMap "$VOL" -Block TEM -Name FinalStosMap | tee chain-before.txt
  md5sum "$VOL"/TEM/SliceToVolume1/*.stos > s2v-before.md5
  ```

## 1. Register the extra pairs

`TEMAlign` runs `AlignSections` with `1` and does not pass the option on, so run that step on its own:

```bash
TEMAlign "$VOL" -stop-after CreateBlobFilter
nornir-build -debug AlignSections "$VOL" -NumAdjacentSections 2 -Filters Blob -Downsample 64 -Channels TEM 2>&1 | tee align-2.txt
grep -E 'pair\(s\) to register|ambiguous pose' align-2.txt
```

Pairs already registered are reused. On the test volume, 2 new pairs (`694-696`, `698-696`). Pairs with the damaged
section often come out with `ambiguous pose (weight 1.99 < 3.0)`; that is expected, and is why the other candidate
should win.

## 2. Choose the best pair for each section

```bash
TEMAlign "$VOL" -start-at AssembleStosOverlays#1 -stop-after SelectBestRegistrationChain 2>&1 | tee select-2.txt
grep -E 'Created mapping|contrasted NCC|lost to' select-2.txt
```

`Created mapping 698 -> 696` names the winner for a section whose candidates changed. From Nornir 1.7.37 one line
per section gives every candidate's score (a contrast-normalised correlation over the tissue masks; higher is
better) and the choice; on the nine-section test volume,
`698: contrasted NCC by control 696=0.973 (overlap 0.98), 697=0.036 (overlap 0.80); chose 696`, 697 being the
damaged one. In 1.7.36 and earlier the scores are the means of the `diff_` images in `StosBrute64`, lowest wins, and
are not logged.

## 3. Check that each section has one control

From Nornir 1.7.37, step 2 removes the losing rows itself and logs
`Removed 1 FinalStosMap row(s) that lost to 698 -> 696: 698 -> 697` for each (four on the test). In 1.7.36 and
earlier it adds the winner but keeps the section's old row, so the section is listed under two controls and the old
chain is still used. List the sections with two controls:

```bash
nornir-build ListStosMap "$VOL" -Block TEM -Name FinalStosMap 2>/dev/null | sed -n '/^Control/,/^$/p' |
  awk 'NR>1 && NF>1 {for(i=2;i<=NF;i++){m=$i; sub(",","",m); n[m]++; c[m]=c[m]" "$1}} END{for(m in n) if(n[m]>1) print m ":" c[m]}'
```

It prints nothing on 1.7.37 (tested). On older images each line is a section and its two controls, for example
`698: 696 697`. Remove the row that is not the winner from step 2:

```bash
nornir-build RemoveFromStosMap "$VOL" -Block TEM -Name FinalStosMap -ControlSection 697 -MappedSection 698
```

Run the listing again: it prints nothing when every section has one control.

## 4. Refine the new pairs and see which sections move

```bash
TEMAlign "$VOL" -start-at RefineSectionAlignment#1 -stop-after RefineSectionAlignment#2
diff chain-before.txt <(nornir-build ListStosMap "$VOL" -Block TEM -Name FinalStosMap)
```

Check every new pair ([Find bad section pairs](find-bad-section-pairs.md)). A wrong one can be fixed in
[Pyre](correct-a-registration-in-pyre.md).

## 5. Move aside the stale volume transforms of sections now registered to the center (only before Nornir 1.7.36)

From Nornir 1.7.36, skip this step: step 6 rewrites these files itself (tested: the section newly registered to the
center was placed again, with `Copy mapped to volume center stos transform` in the log).

In 1.7.35 and earlier, a section whose new pair goes straight to the center keeps its old
{term}`slice-to-volume transform` (the log says `Outdated transform 698-696_...` but the file is not rewritten). For
each such section (a winner in step 2 whose control is the center), move its file aside, outside the volume:

```bash
mkdir -p "$VOL/../set-aside"
mv "$VOL/TEM/SliceToVolume16/698-696_ctrl-TEM_Leveled_map-TEM_Leveled.stos" "$VOL/../set-aside/"
```

## 6. Build the volume

```bash
TEMAlign "$VOL" -start-at SliceToVolume 2>&1 | tee stv-2.txt
md5sum -c s2v-before.md5 | grep -v ': OK$'
```

The second command lists the sections whose placement changed: the sections that now skip the damaged one, and every
section placed through them. On the five-section test volume, 694 and 698 (and the log says
`Copy mapped to volume center stos transform` for each); on the nine-section one, 690, 691, 696, 697 and 698
(1.7.36 and 1.7.37). If a section you expected is missing from the list on
Nornir 1.7.35 or earlier, step 5 was needed for it.

Then, on a volume with annotations, refresh what depends on the volume transforms, once:
[Rebuild SliceToVolume1 on an annotated volume](rebuild-slicetovolume1-on-an-annotated-volume.md), steps 3 to 5, and
[the annotators' caches](check-annotators-viking-caches-after-a-registration-change.md).

## Later runs

Run every later registration the same way (steps 1 to 6) for as long as you want the extra pairs. A plain
`TEMAlign` removes them and goes back to one neighbour per section, which moves the same sections back. A second run
with `2` registers nothing new and keeps the chain (tested). To make the choice permanent, mark the damaged section
instead ([Handle damaged and missing sections](handle-damaged-and-missing-sections.md)) and go back to plain
`TEMAlign`.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| A section is listed under two controls in `FinalStosMap` | Nornir 1.7.36 or earlier kept the old row when another candidate won. | Step 3. |
| `Keeping FinalStosMap row <m> -> <c> beside the winner <m> -> <w>: its transform is locked` (1.7.37) | The losing pair has a locked transform, so Nornir leaves its row. | Unlock it, or remove the row by hand (step 3). |
| `Outdated transform <pair>` in the log, but `md5sum -c` shows the section unchanged | A pair straight to the center on Nornir 1.7.35 or earlier. | Step 5, then step 6 again. |
| `Removing 698 -> 696: No longer considered a valid control section.` | `AlignSections` ran with `1` (a plain `TEMAlign`). | Steps 1 to 6 again, or mark the section damaged. |
| `ambiguous pose (weight ... < 3.0)` for a pair with the damaged section | No clear best pose, as expected for a torn or folded section. | Nothing, if the other candidate won (step 2). |
| `Buildscript: error: argument command: invalid choice: '<volume>'` | The option was given to `TEMAlign`. | Step 1. |
