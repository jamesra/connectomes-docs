---
page-kind: how-to
sources:
  - "nornir:nornir-imageregistration/nornir_imageregistration/transforms/registrationtree.py (CreateRegistrationTree and AdjacentPairs work on the sorted list of sections that may be controls, so -NumAdjacentSections counts undamaged sections only; AddNonControlSections hangs each damaged section under FindControlForMapped, the nearest undamaged section toward the center)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (CreateOrUpdateSectionToSectionMapping: NonStosSectionNumbers left out of the control list; SelectBestRegistrationChain: only controls no longer among the candidates are removed (knownControlSections - potentialControls), so when a section's candidate set grows, its old row stays next to the winner; _pick_best_mean_transform; SliceToVolumeFromRegistrationTreeNode 'Outdated transform', 'Copy mapped to volume center stos transform')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/stosmapnode.py (ClearBannedControlMappings)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (MarkSectionsDamaged, ListDamagedSections, AlignSections -NumAdjacentSections, ListStosMap)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (AlignSections -NumAdjacentSections 1)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), 2026-12-07, CPU, a nine-section volume made from the Nornir tutorial capture (690 to 698: copies of 695 and 696 with noise, 692, 693 and 697 with a dark band across 40% of every tile; center 694 by default): full TEMImport, TEMBuild, TEMAlign; then on copies (a) MarkSectionsDamaged 692,693,697, TEMAlign to RefineSectionAlignment#2, from SliceToVolume, and again; (b) AlignSections -NumAdjacentSections 2 to SelectBestRegistrationChain, with the diff-image means; (c) both; (d) (a) with the SliceToVolume16 files of 691 and 692 moved aside; md5 of every .stos before and after"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.36 (sha256:50bc0b94f54a), 2026-12-07, CPU, the same nine-section volume rebuilt: (a) without moving files: 3 pairs, the same FinalStosMap, 690, 691, 692 and 698 rewritten; (b) -NumAdjacentSections 2: the same six winners and 4 sections under two controls"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.37 (sha256:e1e6cdb1b14a), 2026-12-07, CPU, the same nine-section volume rebuilt: (a) 3 pairs, the same FinalStosMap, no section under two controls; (b) -NumAdjacentSections 2: the same six winners chosen by contrasted NCC (691 -> 693, both candidates damaged), the 4 losing rows removed by SelectBestRegistrationChain, none under two controls"
---

# Choose a registration layout for a series with many damaged sections

Decide, for a series with several badly torn or folded sections, between making them {term}`leaf sections <leaf
section>`, `-NumAdjacentSections 2` and hand edits of the {term}`StosMap`, and check the result.

Every section is placed in the volume through its chain of pairs to the {term}`center section`. A pair with a
badly damaged section can match badly, and every section beyond it inherits the error, so a neurite traced across
that pair lands in the wrong cell. Damage comes in degrees: a section damaged over a small part still matches its
neighbours and needs none of this. All three layouts route the chain around the sections that do match badly; they
differ in who decides, whether it lasts, and what they cannot do.

## Compare the layouts

Measured on a nine-section test volume (690 to 698, center 694) with three damaged sections: 692 and 693 next to
each other, and 697 on its own.

| | [Make leaf sections](handle-damaged-and-missing-sections.md) | [`-NumAdjacentSections 2`](register-across-a-damaged-section-with-numadjacentsections-2.md) | [Edit the StosMap](edit-a-stosmap.md) |
|---|---|---|---|
| Who chooses the pairs | You, by section | Nornir, by a correlation score over the tissue | You, by pair |
| Two or more damaged sections in a row | **Skipped.** 691 registered to 694, over 692 and 693. | **Not skipped.** 691's two candidates were both damaged; 693 won. | Possible, one pair at a time, with `StosBrutePair` for each new pair. |
| Can a badly damaged section be a control | No: it is a leaf section | Yes | Yes |
| New brute-force pairs on the test | 3 | 6 | One per edit |
| Sections listed under two controls afterwards | None | None | None, if you remove the old row |
| Lasts through later {term}`TEMAlign` runs | Yes | No: a plain `TEMAlign` goes back to one neighbour | Only some edits ([Which runs keep an edit](edit-a-stosmap.md#which-runs-keep-an-edit)) |

**Use leaf sections as the default** when you know which sections match badly, and always for two or more in a
row. Use `-NumAdjacentSections 2` to let Nornir choose around damage you have not found section by section, then add
what you find to the leaf list. Edit the map only for a one-off pair the other two cannot express.

Leaf sections and `2` can be combined: with leaf sections listed, the two candidates of each section are the next two
sections *not on the list* toward the center (on the test, 698 chose between 696 and 695, over 697). Check the map as in
step 3.

A pair over one or two missing sections spans two or three section thicknesses: cells change more between its two
images, so look at every new pair before tracing through it ([Find bad section pairs](find-bad-section-pairs.md)).

## Before you start

- A shell in the {term}`build appliance` with the volume folder in `VOL`
  ([Run the build appliance](run-the-build-appliance.md)), and no other pipeline running on the volume.
- The list of bad sections, from the {term}`mosaic report` and the pair overlays
  ([Read the mosaic report](read-the-mosaic-report.md), [Find bad section pairs](find-bad-section-pairs.md)).
- On a volume with annotations: read
  [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md) and back
  up ([Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md)).

## 1. Save the current chain and volume transforms

```bash
nornir-build ListStosMap "$VOL" -Block TEM -Name FinalStosMap 2>/dev/null | sed -n '/^Control/,/^$/p' > chain-before.txt
md5sum "$VOL"/TEM/SliceToVolume1/*.stos > s2v-before.md5
```

## 2. Make the badly damaged sections leaf sections and register the new pairs

```bash
nornir-build MarkSectionsDamaged "$VOL" -Sections 692-693,697
nornir-build ListDamagedSections "$VOL"
TEMAlign "$VOL" -stop-after RefineSectionAlignment#2 2>&1 | tee align-damaged.txt
grep -E 'pair\(s\) to register|Created mapping' align-damaged.txt
```

On the test: `StosBruteAll: 3 pair(s) to register` and `Created mapping 691 -> 694`, `692 -> 694`, `698 -> 696`.
Each leaf section is still registered to the nearest section off the list toward the center (692 and 693 to 694), so
it keeps its place in the volume and can be traced on.

To use `-NumAdjacentSections 2` as well, run its steps 1 to 4 instead of the `TEMAlign` line
([Register across a damaged section](register-across-a-damaged-section-with-numadjacentsections-2.md)).

## 3. Check the chain

```bash
nornir-build ListStosMap "$VOL" -Block TEM -Name FinalStosMap 2>/dev/null | sed -n '/^Control/,/^$/p' | tee chain-after.txt
awk 'NR>1 && NF>1 {for(i=2;i<=NF;i++){m=$i; sub(",","",m); n[m]++; c[m]=c[m]" "$1}} END{for(m in n) if(n[m]>1) print m ":" c[m]}' chain-after.txt
nornir-build ListDamagedSections "$VOL" | tr ',' '\n' | while read s; do grep -E "^$s " chain-after.txt; done
```

Both checks print nothing when the chain is right:

- The `awk` line lists each section registered to two controls, as `698: 696 697`. Leaf sections alone left none on the
  test, and `-NumAdjacentSections 2` leaves none either (it removes the losing rows itself). After a hand edit,
  remove the row that did not win, as in
  [step 3 of that page](register-across-a-damaged-section-with-numadjacentsections-2.md).
- The last line lists leaf sections used as a control (after a hand edit, or when sections were added to the list
  after the chain was chosen). Run step 2 again, or
  change the row by hand ([Edit a StosMap](edit-a-stosmap.md)).

## 4. Build the volume and see which sections moved

```bash
TEMAlign "$VOL" -start-at SliceToVolume 2>&1 | tee stv-damaged.txt
md5sum -c s2v-before.md5 | grep -v ': OK$'
```

The second command lists the sections whose placement changed. On the test: 690, 691, 692 and 698 (the log says
`Copy mapped to volume center stos transform` for 691 and 692). Every section whose chain changed in step 3, and
every section placed through one, should be in the list.

On a volume with annotations, then refresh what depends on the volume transforms, once:
[Rebuild SliceToVolume1 on an annotated volume](rebuild-slicetovolume1-on-an-annotated-volume.md), steps 3 to 5,
and [the annotators' caches](check-annotators-viking-caches-after-a-registration-change.md).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| A section is listed under two controls | A hand edit added a pair and kept the old row. | Remove the row that did not win (step 3). |
| A badly damaged section is a control in {term}`FinalStosMap` | `-NumAdjacentSections 2` chose it: both candidates were damaged. | Make the badly damaged sections leaf sections, then steps 2 to 4. |
| `Requested center section 693 was invalid.  Using 694` | The center is a leaf section. | Nothing, or [choose another center](choose-or-change-the-center-section.md). |
| `StosBrute <pair>: ambiguous pose (weight 1.75 < 3.0) ...` for pairs with a damaged section | Expected: the damage leaves no clear best pose. | Nothing, once the section is a leaf section and the pair is no longer in the chain. |
| A pair over the damage looks wrong | Too much tissue change across two or three section thicknesses. | [Correct a registration in Pyre](correct-a-registration-in-pyre.md). |
