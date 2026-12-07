---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (CreateOrUpdateSectionToSectionMapping: 'Requested center section ... has changed from current value of ...  Replacing existing mappings.'; StosBruteAll reuses a pair whose .stos is current; SelectBestRegistrationChain and _remove_rows_of_dropped_sections: 'Removed 1 FinalStosMap row(s) whose mapped section is no longer mapped in PotentialRegistrationChain'; BuildSliceToVolumeTransforms: GetOrCreateSectionMapping reuses a <mapped>-<center> transform that is still current; BuildChannelMosaicToVolumeTransform returns without building when the center has a SectionMapping whose transforms all point to another control, so the center's ChannelToVolume is not rebuilt)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (AlignSections -Center, ListStosMap)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (AlignSections without -Center)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.36 (sha256:50bc0b94f54a), 2026-12-07, CPU, a nine-section volume made from the Nornir tutorial capture (690 to 698, center 694; 692, 693 and 697 with a dark band): center moved 694 to 696 as in 'Choose or change the center section', then back to 694 (a) at once, (b) after the steps of 'Clean up stale SliceToVolume files after a center change'; md5 of every .stos, mosaic and Registered image before, between and after; the VikingXML compared; a plain TEMAlign afterwards; ChannelToVolume_Untranslated of each center compared with its own Grid mosaic before, after the first move, after the move back, after the cleanup steps and a plain TEMAlign, and after deleting it and running from MosaicToVolume"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.37 (sha256:e1e6cdb1b14a), 2026-12-07, CPU, the same volume and moves (694 to 696 and back to 694): each move's run cleaned the other center's slice-to-volume files (none left in the three folders or their VolumeData.xml); 0 pairs to register on the move back, 91 s; every .stos and section mosaic equal to before the first move; only 694's ChannelToVolume and ChannelToVolume_Untranslated and its four Registered images differed; 696's ChannelToVolume_Untranslated unchanged by the first move; the cleanup page's step 2 listed nothing; a plain TEMAlign afterwards"
  - "nornir:nornir-buildmanager 5c10f22, due in release 1.7.38 (an empty SectionMappings element left for the new center made BuildChannelMosaicToVolumeTransform return without building; not tested here)"
---

# Move the center section back

Return a volume's {term}`center section` to the one it had before a
[center change](choose-or-change-the-center-section.md), and know which files Nornir reuses and which are left over.

Moving the center back puts every section in the old frame again. Nornir does not rebuild that frame from scratch:
the pairs toward the old center are still in the volume and the move back reuses them, then writes the old frame's
{term}`slice-to-volume transform`s again from them. On the test volume every `.stos` the volume used before the
first move came back byte for byte (Nornir 1.7.36 and 1.7.37). So annotation positions stored in the old frame are right again,
and positions refreshed in the new frame are now wrong.

## What is reused and what goes stale

Measured on a nine-section test volume, center moved from 694 to 696 and back to 694:

| What | After the move back |
|---|---|
| Brute-force and grid pairs toward 694 (`StosBrute64`, `Grid32`, `Grid16`) | **Reused**: `0 pair(s) to register`, every file unchanged. |
| The pairs registered toward 696 (`694-695`, `695-696` in each pair group) | **Stale**: left in the folders, not in the chain. |
| `FinalStosMap` | The same rows as before the first move. The row that registered 694 to 695 is removed by itself (`Removed 1 FinalStosMap row(s) ...: 694 -> 695`). |
| Slice-to-volume transforms of the 694 frame (`<section>-694_...` in `SliceToVolume16`, `SliceToVolume1`, `SliceToVolumeLinear1`) | **Rewritten, identical**: from Nornir 1.7.37 the first move deleted them. In 1.7.36 and earlier they are reused if still in the folders. Either way the same bytes as before the first move. |
| Slice-to-volume transforms of the 696 frame (`<section>-696_...`) | **Deleted** by the same run from Nornir 1.7.37. In 1.7.36 and earlier: stale, one per section in each of the three folders. |
| `Registered` images, `ChannelToVolume` mosaics | Rebuilt as before the first move, **except the center's** (below). |
| `SliceToVolume.VikingXML` | Rewritten for 694. |

(center-channeltovolume-stays-in-the-other-frame)=

### The center's own volume images stay in the other frame (still in Nornir 1.7.37; fixed in 1.7.38)

After any center change, the section that is now the center keeps the `ChannelToVolume` mosaic it had in the other
frame, and so do its image in `Registered/` and its column in the volume report. On the test (1.7.36), 694's
`ChannelToVolume_Untranslated.mosaic` was not a copy of its own mosaic as before the first move, and its registered
image differed from the old one by 5.75 grey levels on average. The same happened to 696 on the first move. A
plain `TEMAlign` and the steps of
[Clean up stale SliceToVolume files](clean-up-stale-slicetovolume-files-after-a-center-change.md) did not change it.
Nornir 1.7.37 does the same: 696's `ChannelToVolume_Untranslated.mosaic` was not changed by the first move, and after
the move back 694's two `ChannelToVolume` mosaics and its four `Registered` images were the only files that differed
from before the first move. Nornir 1.7.38 rebuilds the new center's `ChannelToVolume` mosaic.

Viking should not be affected: the VikingXML has no transform for the center, so Viking places the center by its
own mosaic (read from the VikingXML, not tested in Viking). Don't
use the center's `Registered` image or its `ChannelToVolume` mosaic for anything measured in volume coordinates.
Don't delete those mosaics to force a rebuild: the next `MosaicToVolume` then stops with
`ValueError: Expected valid mosaic file path: .../ChannelToVolume_Untranslated.mosaic`.

## Before you start

- A shell in the build appliance with the volume folder in `VOL`
  ([Run the build appliance](run-the-build-appliance.md)), and no other pipeline running on the volume.
- The old center's number. If you didn't note it, it is in the `center-before.txt` you saved in step 1 of
  [Choose or change the center section](choose-or-change-the-center-section.md), or in the backup.
- **On a volume with annotations:** the same agreement, backup and warning to the annotators as for the first move
  ([Choose or change the center section](choose-or-change-the-center-section.md), Before you start). If you
  [restored the backup](back-up-and-roll-back-a-volume.md) instead, you don't need this page.
- If you moved the old frame's files aside with
  [Clean up stale SliceToVolume files](clean-up-stale-slicetovolume-files-after-a-center-change.md), you can leave
  them where they are: the move back writes them again, identical (tested).

## 1. Note the current center and transforms

```bash
nornir-build ListStosMap "$VOL" -Block TEM -Name FinalStosMap | tee center-now.txt
md5sum "$VOL"/TEM/SliceToVolume1/*.stos > s2v-now.md5
```

## 2. Build the pairs toward the old center

```bash
TEMAlign "$VOL" -stop-after CreateBlobFilter
nornir-build -debug AlignSections "$VOL" -Center 694 -NumAdjacentSections 1 -Filters Blob -Downsample 64 -Channels TEM 2>&1 | tee align-back.txt
grep -E 'Requested center section|pair\(s\) to register' align-back.txt
```

Expect `Requested center section 694 has changed from current value of 696.  Replacing existing mappings.` and
`StosBruteAll: 0 pair(s) to register`: the pairs toward 694 are still there. A number greater than 0 means some of
them were removed or their sections' images changed since; those pairs are registered again, and their sections
will not come back exactly to where they were.

Give a section number that exists. From Nornir 1.7.37 any other number is refused, naming the nearest sections, and
nothing changes; 1.7.36 and earlier accept it and build toward the nearest section
([Choose or change the center section](choose-or-change-the-center-section.md), Choose a center).

## 3. Build the volume in the old frame

```bash
TEMAlign "$VOL" -start-at AssembleStosOverlays#1 2>&1 | tee rest-back.txt
nornir-build ListStosMap "$VOL" -Block TEM -Name SliceToVolume
grep -o '<stos [^>]*>' "$VOL/SliceToVolume.VikingXML" | grep -vc 'controlSection="694"'
```

The `SliceToVolume` map shows `Center Section: 694` and one row; the last command prints `0`. On the test, step 2
and this step took 48 to 138 s over four runs.

## 4. Check that the old frame came back

Compare the slice-to-volume transforms with the copy from before the first move, saved as `s2v-before.md5` in step 1
of [Choose or change the center section](choose-or-change-the-center-section.md):

```bash
md5sum -c s2v-before.md5 | grep -v ': OK$'
```

It prints nothing when every section is placed exactly as before the first move. A listed file means that
section's chain changed in between (a pair re-registered, a hand fix, a section marked damaged): treat those sections
as moved.

A later plain `TEMAlign` registers nothing and changes no `.stos` (tested).

## 5. Bring the annotations' derived data back

Only on a volume with annotations. Which data are wrong depends on what was done in the new frame:

| Done while the center was moved | Now |
|---|---|
| Nothing (volume not published, positions not refreshed) | Nothing: the server still has the old frame. |
| Published, correction set rebuilt, volume positions refreshed | Everything is in the wrong frame again: [Rebuild SliceToVolume1 on an annotated volume](rebuild-slicetovolume1-on-an-annotated-volume.md), steps 3 to 5, and [the annotators' caches](check-annotators-viking-caches-after-a-registration-change.md). |
| Exports in volume coordinates made in the new frame | Make them again. |

## 6. Check that no file of the other frame is left

From Nornir 1.7.37 step 3 deleted the files written for the other center. Check with steps 1 and 2 of
[Clean up stale SliceToVolume files after a center change](clean-up-stale-slicetovolume-files-after-a-center-change.md):
step 2 lists nothing (tested). Leave the stale pairs (`694-695`, `695-696`) in `StosBrute64`, `Grid32` and
`Grid16`; they are slice-to-slice pairs, and moving the center to 696 again reuses them.

In Nornir 1.7.36 and earlier the files stay in the folders: follow that page unchanged. Its step 1 reads the center
(694) from the map, and step 2 lists each section's `<section>-696_...` file in the three folders (24 on the test,
including `694-696_...`; moving them and a plain `TEMAlign` changed no current file).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `StosBruteAll: <n> pair(s) to register` with n > 0 in step 2 | Some pairs toward the old center were removed or their sections changed since. | Let it run; check those pairs ([Find bad section pairs](find-bad-section-pairs.md)) and expect step 4 to list their sections. |
| `md5sum -c` lists sections in step 4 | Their chain changed while the center was moved. | Expected for those sections; refresh positions (step 5). |
| `Center section <n> does not exist in block TEM. Nearest sections: ...` (1.7.37), or the `SliceToVolume` map's center is not the one you gave (1.7.36 and earlier) | The number is not a section of the volume. | Step 2 again with the right number. |
| `Requested center section 694 was invalid.  Using 693` | The old center was marked damaged in between. | [Mark it undamaged](handle-damaged-and-missing-sections.md), or keep the current center. |
| `Buildscript: error: argument command: invalid choice: '<volume>'` | `-Center` was given to `TEMAlign`. | Step 2. |
| The center's image in `Registered/` or the volume report is turned or shifted against its neighbours | Its `ChannelToVolume` mosaic is still in the other frame (still in Nornir 1.7.37; fixed in 1.7.38). | {ref}`The center's own volume images <center-channeltovolume-stays-in-the-other-frame>`. |
| `ValueError: Expected valid mosaic file path: .../ChannelToVolume_Untranslated.mosaic` | A `ChannelToVolume` mosaic was deleted by hand. | Restore it from the backup. |
