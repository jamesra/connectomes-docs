---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (BuildSliceToVolumeTransforms: GetOrCreateSectionMapping adds the new <mapped>-<center> transform next to the old one and nothing removes the old; RemoveStosMap and __RegistrationTreeToSliceToVolumeMap rebuild the SliceToVolume map)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/transformnode.py (IsValid: 'Transform does not exist on disk'); xcontainerelementwrapper.py (a loaded element that fails validation is cleaned)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ListStosMap, ListGroupSectionMappings, Cleanup and its -Sections filter on ControlSectionNumber and MappedSectionNumber, CreateVikingXML)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (CreateVikingXML -OutputFile SliceToVolume -StosGroup SliceToVolume1 -StosGroup SliceToVolumeLinear1 -StosMap SliceToVolume)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), 2026-12-07, CPU, a nine-section volume made from the Nornir tutorial capture (690 to 698, center 694): center moved to 696 as in 'Choose or change the center section'; listing of SliceToVolume16, SliceToVolume1, SliceToVolumeLinear1, their VolumeData.xml and ListGroupSectionMappings; the 23 old files moved aside; two plain TEMAlign runs, CreateVikingXML, md5 of every .stos before and after; Cleanup without -Sections and with -Sections 694 on separate copies"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py at release 1.7.37 (4e582f2: SliceToVolume cleans a mapped section's transforms to an earlier center; da3f4f5 and ed633d5: ScaleStosGroup and LinearBlendStosGroup outputs)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.37 (sha256:e1e6cdb1b14a), 2026-12-07, CPU, the same nine-section volume: center 694 to 696 cleaned 24 old files in the same run (none left in the three folders or their VolumeData.xml), step 2 listed nothing, two plain TEMAlign runs logged no --- Cleaning line, Cleanup exit 0 removed nothing and the next TEMAlign changed no .stos; and a center moved with prod-1.7.36 (23 old files and entries), then a plain TEMAlign on 1.7.37: the 23 deleted, 0 pairs, no current file changed; Cleanup exit 0, nothing removed"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.36 (sha256:50bc0b94f54a), 2026-12-07, CPU, the same nine-section volume and center change: the same 23 old files and entries; steps 2 to 5 (no current file changed, 16 VikingXML entries, 8 old entries left in SliceToVolumeLinear1); Cleanup without -Sections stopped with RecursionError, exit 1, nothing cleaned"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), 2026-12-07, CPU, a four-section volume from the Nornir tutorial capture: center 695 moved to 694 and back with TEMAlign -start-at AssembleStosOverlays#1 (exit 0 each); a center moved with prod-1.7.37 then a plain TEMAlign on 1.7.38 (0 pairs, the center's ChannelToVolume rebuilt)"
---

# Clean up stale SliceToVolume files after a center change

Move the old frame's {term}`slice-to-volume transform` files out of a volume after
[the center section was moved](choose-or-change-the-center-section.md) with Nornir 1.7.36 or earlier, without
touching the ones the volume uses.

From Nornir 1.7.37 you don't need this page for a center moved with 1.7.37 or later: the run that writes the new
transforms deletes the old ones (24 on the test volume below), and step 2 lists nothing. Run steps 1 and 2 to check.
A center moved with 1.7.36 or earlier needs no steps either once the volume is on 1.7.37 or later: the next plain `TEMAlign`
deletes the old files (tested: 23 deleted, `0 pair(s) to register`, no current file changed). Use the steps below
only to keep a copy of the old frame's files, before that run, or on an older image.

In 1.7.36 and earlier, moving the {term}`center section` writes a new transform for every section, under a new name (`690-696_...` for
center 696), and leaves the old one (`690-694_...` for the old center 694) beside it. Viking never reads the old files:
the VikingXML names only the new ones. But they look like real transforms. Anyone who copies, compares or exports
`*.stos` from these folders mixes two coordinate frames, and annotation positions computed from an old file land in
the wrong place. Moving them aside makes each folder hold one frame.

## What stays behind (Nornir 1.7.36 and earlier)

Measured on a nine-section test volume, center moved from 694 to 696:

| Where | What is left from the old frame |
|---|---|
| `TEM/SliceToVolume16`, `TEM/SliceToVolume1`, `TEM/SliceToVolumeLinear1` | One file per section named `<section>-<old center>_...stos`, including one for the new center (`696-694_...`). |
| Those folders' `VolumeData.xml` | An entry for each old file. `ListGroupSectionMappings` lists each section twice, once per center. |
| `SliceToVolume.VikingXML` | Nothing: it lists only `<section>-<new center>` files. |
| `StosBrute64`, `Grid32`, `Grid16` | The pairs that now point the other way (`695-694_...`). These are slice-to-slice pairs, not volume transforms; this page leaves them. |
| Section mosaics, `ChannelToVolume`, `Registered` images | Nothing: rewritten in place. |

## Before you start

- The center change is finished: [Choose or change the center section](choose-or-change-the-center-section.md),
  steps 1 to 5, with `TEMAlign` ending without an error.
- A shell in the build appliance with the volume folder in `VOL`
  ([Run the build appliance](run-the-build-appliance.md)), and no other pipeline running on the volume.
- A backup of the volume ([Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md)).

## 1. Read the new center

```bash
C=$(nornir-build ListStosMap "$VOL" -Block TEM -Name SliceToVolume 2>/dev/null | awk '/^Center Section:/{print $3}')
echo "$C"
```

`ListStosMap ... -Name SliceToVolume` must show one row, `$C` and every other section. If it shows another center,
or more than one row, the center change is not finished: stop here.

## 2. List the stale files

A file is stale when the number after the dash is not the center:

```bash
for g in SliceToVolume16 SliceToVolume1 SliceToVolumeLinear1; do
  (cd "$VOL/TEM/$g" && ls *.stos | grep -v -- "-${C}_ctrl-" | sed "s|^|$g/|")
done | tee stale-s2v.txt
```

Expect one file per section and group (on the 1.7.35 and 1.7.36 test, 23: seven in `SliceToVolume16`, eight in each
of the others). A center moved with Nornir 1.7.37 lists nothing: stop here.

## 3. Check that the VikingXML uses none of them

```bash
sed 's|.*/||' stale-s2v.txt | sort -u | while read f; do grep -F "path=\"$f\"" "$VOL/SliceToVolume.VikingXML"; done
md5sum "$VOL"/TEM/SliceToVolume*/*-"${C}"_ctrl-*.stos > s2v-current.md5
```

The first command prints nothing. If it prints a line, `SliceToVolume.VikingXML` was not rewritten for the new
center: run `TEMAlign "$VOL" -start-at SliceToVolume` and check again. Don't search the other VikingXML files: a
slice-to-slice pair in `Grid32.VikingXML` can have the same file name (`693-694_...`) and is not this file.

## 4. Move them aside

```bash
D="$VOL/../stale-s2v-center-$C"
while read p; do mkdir -p "$D/$(dirname "$p")"; mv "$VOL/TEM/$p" "$D/$p"; done < stale-s2v.txt
find "$D" -name '*.stos' | wc -l
```

The count matches step 2. The folder sits next to the volume, not in it, so a publish does not copy it.

## 5. Check that nothing else changed

```bash
TEMAlign "$VOL" 2>&1 | tee after-cleanup.txt
grep -E 'Traceback|rror' after-cleanup.txt
md5sum -c s2v-current.md5 | grep -v ': OK$'
grep -c '<stos ' "$VOL/SliceToVolume.VikingXML"
```

On the test the run ended without an error, no current file changed, and the VikingXML still had two entries per
section (`SliceToVolume1` and `SliceToVolumeLinear1`). The run drops the moved files' entries from
`SliceToVolume16` and `SliceToVolume1` (`--- Cleaning .../SliceToVolume1/690-694_...` in the log).
`SliceToVolumeLinear1`'s `VolumeData.xml` keeps its old entries: nothing reads them (tested over two runs and a
`CreateVikingXML`), so leave them.

Check the volume in Viking, then delete the folder from step 4. Until then, moving the files back undoes the step.

(cleanup-after-a-center-change)=

## Cleanup after a center change

From Nornir 1.7.37 `nornir-build Cleanup` is safe on a volume whose center was moved: on the test volume (center
moved with 1.7.37) it ended with exit 0 and removed nothing, and the next `TEMAlign` registered nothing and changed no
`.stos`. On a volume whose center was moved with 1.7.36 it also removed nothing, after the 1.7.37 `TEMAlign` had
deleted the old files.

On older images don't run it. `nornir-build Cleanup` looks like the tool to drop the leftover entries, but on the
1.7.35 test volume it deleted much more. Without `-Sections` it deleted `Grid16/695-696_...` (the pair registered toward the new center) and then every new
slice-to-volume transform, and the next `SliceToVolume` stopped with
`SliceToVolume stopped before writing: 1 pair(s) of StosMap 'FinalStosMap' have no transform in Grid16`.
`Cleanup -Sections 694` (the old center) removed only the old entries there, but it checks every pair that touches
that section, and when the center moved by one section the deleted kind of pair touches it. Restore from the backup
if `Cleanup` was run.

On Nornir 1.7.36, `Cleanup` on the same kind of volume stopped at once with `RecursionError: maximum recursion
depth exceeded` (exit 1) and removed nothing. The steps above work the same on 1.7.36 (tested).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| Step 3 prints a `<stos ... path="...">` line | The VikingXML was written before the center change finished. | `TEMAlign "$VOL" -start-at SliceToVolume`, then step 3 again. |
| `SliceToVolume stopped before writing: 1 pair(s) of StosMap 'FinalStosMap' have no transform in Grid16 ...` | `nornir-build Cleanup` was run on Nornir 1.7.35 or earlier (or a slice-to-slice pair was moved). | Restore the volume from the backup. |
| `md5sum -c` lists a file after step 5 | A current file was moved, or the run rebuilt one. | Move it back from the step 4 folder if it is there; otherwise compare with the backup. |
| Every plain `TEMAlign` logs `--- Cleaning .../StosBrute64/diff_695-696_...png` (and `Grid32` overlays) | Nornir 1.7.35 or 1.7.36: the run finds those images out of date after a center change, on every run (tested with and without this page's steps). 1.7.37 does not (two plain runs, no `--- Cleaning` line). | Nothing; the `.stos` files do not change. |
| `RecursionError: maximum recursion depth exceeded` from `nornir-build Cleanup` (1.7.36) | A `Cleanup` failure on a volume after a center change ({ref}`section above <cleanup-after-a-center-change>`). | Nothing was removed; carry on without `Cleanup`, or use Nornir 1.7.37. |
