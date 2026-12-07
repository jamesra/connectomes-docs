---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (AlignSections -Center: 'The first run center is saved in meta-data and re-used on later runs')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (CreateOrUpdateSectionToSectionMapping: 'Requested center section ... was invalid.  Using ...', 'Requested center section ... has changed from current value of ...  Replacing existing mappings.', mappings rebuilt with Mirror; SelectBestRegistrationChain and _remove_rows_of_dropped_sections; _require_no_stos_map_cycle; BuildSliceToVolumeTransforms uses the map's CenterSection)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/transforms/registrationtree.py (CreateRegistrationTree: default center index (n - 1) // 2 of the sorted sections; NearestSection)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (AlignSections runs without -Center; MosaicToVolume, Assemble and CreateVikingXML after SliceToVolume)"
  - "nornir:nornir-docker/agent/rules/build-agent-rules.md (changing -Center on an existing build needs the volume owner's OK)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35, 2026-12-07, CPU, on a five-section volume made from the Nornir tutorial capture (694 = 696 with noise, 697 = 695 with a dark band, 698 = 696 with noise): full TEMImport, TEMBuild, TEMAlign (center 696 by default); then AlignSections -Center 695 with and without removing FinalStosMap 695 <- 696 first; TEMAlign -start-at AssembleStosOverlays#1; md5 of every .stos and .mosaic before and after; a second plain TEMAlign; -Center 700 (no such section); -Center 695 with 695 marked damaged."
  - "image:ghcr.io/jamesra/nornir:prod-1.7.36 (sha256:50bc0b94f54a), 2026-12-07, CPU, a nine-section volume made the same way (690 to 698, center 694): AlignSections -Center 696 and TEMAlign -start-at AssembleStosOverlays#1 without RemoveFromStosMap (row removed by SelectBestRegistrationChain); a plain TEMAlign afterwards; -Center 700 built toward 698 with exit 0. Same plain-run image cleaning seen on 1.7.35 with the nine-section volume."
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosmap.py (require_existing_center_section: '<source> <n> does not exist in block <block>. Nearest sections: ...'); block.py (SliceToVolume cleans a mapped section's transforms to an earlier center, 4e582f2; ScaleStosGroup and LinearBlendStosGroup outputs, da3f4f5 and ed633d5; BuildChannelMosaicToVolumeTransform)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.37 (sha256:e1e6cdb1b14a), 2026-12-07, CPU, the same nine-section volume: center 694 to 696 (24 old slice-to-volume files cleaned by the same run, none left; VikingXML 0 entries to another center); two plain TEMAlign runs (0 pairs, no .stos changed, no --- Cleaning lines); Cleanup exit 0, nothing removed; -Center 700 and saved centers 700 in PotentialRegistrationChain and FinalStosMap refused, exit 1, no .stos changed; -Center 695 with 695 marked damaged used 694; ChannelToVolume_Untranslated of the new center 696 unchanged from the old frame"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), 2026-12-07, CPU, a four-section volume from the Nornir tutorial capture (694 to 697, center 695): AlignSections -Center 694 and TEMAlign -start-at AssembleStosOverlays#1; 694's ChannelToVolume_Untranslated.mosaic a copy of its Grid mosaic; moved back to 695, every ChannelToVolume_Untranslated as before"
---

# Choose or change the center section

Pick the {term}`center section` of a new volume, or move it on a built one, and know which transforms change and
what that means for the annotations.

The center section is the one section that does not move: its {term}`mosaic space` is the volume's coordinate
system, and every other section is placed by chaining its pairs toward it
([Alignment theory](../explanation/alignment-theory.md)). Each pair adds its residual error, so the sections farthest
from the center carry the most. Moving the center re-expresses **every** section in a new frame: all
{term}`slice-to-volume transform`s change, including the old center's. Annotations stay on their tissue (they are
stored in each section's mosaic), but every stored volume position, the correction set and every export are in the
old frame until you rebuild them.

## What the center is by default

The first `AlignSections` run (step 2 of `TEMAlign`) picks the middle of the sorted list of sections that can be
registered to, the lower one of the two middle sections when the count is even. It saves the choice in the
{term}`StosMap`, and every later run reuses it; new sections never move it
([Add newly captured sections to a volume](add-newly-captured-sections-to-a-volume.md)). See it with:

```bash
nornir-build ListStosMap "$VOL" -Block TEM -Name FinalStosMap
```

The line `Center Section: 696` names it.

## Choose a center

- **Near the middle of the series**, so the longest chain is as short as possible.
- **An undamaged section with whole tissue.** Its outline, rotation and scale become the volume's, and every pair
  touching it anchors half the volume. A section marked damaged is refused: `AlignSections` logs
  `Requested center section 695 was invalid.  Using 696` and uses the nearest undamaged section.
- **A section number that exists.** From Nornir 1.7.37 `AlignSections` refuses any other number before it changes
  anything: `Center section 700 does not exist in block TEM. Nearest sections: 698 below, none above. Pass -Center
  with an existing section number.` (exit 1). In 1.7.36 and earlier it was accepted and the volume was built toward
  the nearest section (Troubleshooting).

For a new volume, give the choice on the first registration (steps 2 to 4 below on a volume that has no
`PotentialRegistrationChain` yet need no removal in step 3).

## What changes when you move it

Measured on the test volume, center moved from 696 to 695:

| What | Changed? |
|---|---|
| Section mosaics (`Stage`, `Prune`, `Translated`, `Grid`) | No. Annotations stay on their tissue. |
| Brute-force and grid pairs (`StosBrute64`, `Grid32`, `Grid16`) | Only the pairs between the old and the new center, which now point the other way (one new pair, `696-695`, on the test). The rest are reused. |
| `FinalStosMap`, `SliceToVolume` map | Rebuilt toward the new center. |
| Slice-to-volume transforms (`SliceToVolume16`, `SliceToVolume1`, `SliceToVolumeLinear1`) | **All**, written under new names (`694-695_...` instead of `694-696_...`); the old center now has one. From Nornir 1.7.37 the same run deletes the old files (`--- Cleaning .../SliceToVolume1/690-694_...` in the log; 24 on the nine-section test, center 694 to 696), so only the backup holds the old frame. In 1.7.36 and earlier they stay in the folders ([Clean up stale SliceToVolume files](clean-up-stale-slicetovolume-files-after-a-center-change.md)). |
| `ChannelToVolume` mosaics and the `Registered` images | All, the new center's too: from Nornir 1.7.38 its `ChannelToVolume` mosaics become copies of its own mosaic. In 1.7.37 and earlier the new center keeps the mosaic from the old frame; one plain `TEMAlign` on 1.7.38 puts it right ({ref}`details <center-channeltovolume-stays-in-the-other-frame>`). |
| `SliceToVolume.VikingXML`, `Grid32.VikingXML` | Rewritten. |

The run from `AssembleStosOverlays` on took 52 s on the test volume; on a real volume most of the time is the
refines of the reversed pairs and the slice-to-volume stage for every section.

## Before you start

- A shell in the build appliance with the volume folder in `VOL`
  ([Run the build appliance](run-the-build-appliance.md)), and no other pipeline running on the volume.
- **On a volume with annotations:** the volume owner's agreement. Read
  [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md), back up
  ([Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md)), lock the mosaics of annotated
  sections, and [tell the annotators](tell-users-about-a-change.md). Everything after step 5 is the same as
  [Rebuild SliceToVolume1 on an annotated volume](rebuild-slicetovolume1-on-an-annotated-volume.md), for every
  section.

## 1. Note the current center and chain

```bash
nornir-build ListStosMap "$VOL" -Block TEM -Name FinalStosMap | tee center-before.txt
md5sum "$VOL"/TEM/SliceToVolume1/*.stos > s2v-before.md5
```

## 2. Build the pairs toward the new center

`TEMAlign` does not pass `-Center` on, so run `AlignSections` on its own, as `TEMAlign` runs it, plus the option:

```bash
TEMAlign "$VOL" -stop-after CreateBlobFilter
nornir-build -debug AlignSections "$VOL" -Center 695 -NumAdjacentSections 1 -Filters Blob -Downsample 64 -Channels TEM 2>&1 | tee align-center.txt
grep -E 'Requested center section|pair\(s\) to register' align-center.txt
```

Expect `Requested center section 695 has changed from current value of 696.  Replacing existing mappings.` and the
reversed pairs registered (`StosBruteAll: 1 pair(s) to register`).

## 3. Remove the new center's old row (only before Nornir 1.7.36)

From Nornir 1.7.36, skip this step: `SelectBestRegistrationChain` removes the row itself and logs
`Removed 1 FinalStosMap row(s) whose mapped section is no longer mapped in PotentialRegistrationChain: 696 -> 695`
(tested, center moved from 694 to 696).

In 1.7.35 and earlier, `SelectBestRegistrationChain` keeps the `FinalStosMap` row that registered the new center to
its old control, and stops with a cycle error. Find that row in `center-before.txt` (the new center on the right)
and remove it:

```bash
nornir-build RemoveFromStosMap "$VOL" -Block TEM -Name FinalStosMap -ControlSection 696 -MappedSection 695
```

Here 695 is the new center and 696 the section it was registered to.

## 4. Build the volume in the new frame

```bash
TEMAlign "$VOL" -start-at AssembleStosOverlays#1 2>&1 | tee rest-center.txt
nornir-build ListStosMap "$VOL" -Block TEM -Name SliceToVolume
```

The `SliceToVolume` map shows `Center Section: 695` and one row, `695` with every other section. Check the reversed
pairs as for any build ([Find bad section pairs](find-bad-section-pairs.md)).

## 5. Check that every section was placed again

```bash
grep -o '<stos [^>]*>' "$VOL/SliceToVolume.VikingXML" | grep -vc 'controlSection="695"'
```

`0` means every slice-to-volume entry in the VikingXML is relative to the new center. Later plain `TEMAlign` runs
reuse the saved center (tested on 1.7.35 to 1.7.37: `0 pair(s) to register` and no `.stos` file changed). In
1.7.36 and earlier each such run also logs `--- Cleaning` for the `diff_`, `overlay_` and `warped_` images of one
reversed pair; that does not change the registration.

From Nornir 1.7.37 step 4 has already deleted the old center's slice-to-volume files. On 1.7.36 and earlier they stay
in the folders: [Clean up stale SliceToVolume files after a center change](clean-up-stale-slicetovolume-files-after-a-center-change.md).

## 6. Bring the annotations' derived data into the new frame

Only on a volume with annotations; every section is affected, not only the reversed pairs:

1. Publish the volume folder ([Publish a volume folder to the web server](publish-a-volume-folder-to-the-web-server.md)).
2. Rebuild the correction set, refresh the stored volume positions and check them:
   [Rebuild SliceToVolume1 on an annotated volume](rebuild-slicetovolume1-on-an-annotated-volume.md), steps 3 to 5.
   If the volume's default transform is `SliceToVolumeLinear1`, follow its step 1.4 too.
3. Annotators clear the old transforms from their caches
   ([Check that annotators' Viking caches match the server](check-annotators-viking-caches-after-a-registration-change.md)).
4. Re-export anything exported in volume coordinates (meshes, skeletons, distances between sections): exports made
   before the change are in the old frame and don't line up with new ones.

To undo, restore the backup ([Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md)), or run steps 2
to 6 again with the old center.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `Stos map FinalStosMap has a cycle (695 <- 696 <- 695, each section registered onto the one before it), so those sections cannot reach the center.` | Step 3 was skipped (Nornir 1.7.35 and earlier). | Step 3, then `TEMAlign "$VOL" -start-at SelectBestRegistrationChain`. |
| `Center section 700 does not exist in block TEM. Nearest sections: 698 below, none above. ...`, exit 1 (1.7.37 and later) | No section 700. Nothing was changed. | Run step 2 again with a section that exists. |
| `StosMap PotentialRegistrationChain's saved center 700 does not exist in block TEM. ...` from a plain `TEMAlign`, or `StosMap FinalStosMap's center 700 ...` from `SliceToVolume` (1.7.37 and later) | An older Nornir saved a center that is not a section. | Step 2 with a section that exists, then step 4. |
| After `-Center 700`: `Stos map FinalStosMap has a cycle (697 <- 698 <- 697, ...)` (1.7.35), or a `SliceToVolume` map centered on another section (1.7.36) | Nornir 1.7.36 and earlier accepted a number that is not a section. | Run step 2 again with a section that exists. |
| `Requested center section 695 was invalid.  Using 696` | 695 is marked damaged or has no `Blob` images. | Choose another section, or [mark it undamaged](handle-damaged-and-missing-sections.md). |
| `Buildscript: error: argument command: invalid choice: '<volume>'` | `-Center` was given to `TEMAlign`. | Step 2. |
| Annotations sit on the right tissue but measurements across sections are wrong | Volume positions and the correction set are still in the old frame. | Step 6. |
