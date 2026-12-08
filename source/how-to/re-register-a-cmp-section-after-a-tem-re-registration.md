---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (SelectBestRegistrationChain rebuilds the output StosMap from PotentialRegistrationChain; _remove_rows_of_dropped_sections keeps rows whose mapped section has no channel the input StosGroup registers, 'Kept <n> FinalStosMap row(s) not in PotentialRegistrationChain: section <m> has no TEM channel (...); not part of this registration' (7322184, release 1.7.42), a row with a locked transform stays; BuildSliceToVolumeTransforms: 'SliceToVolume stopped before writing: ... have no transform in Grid16')"
  - "nornir:nornir-buildmanager 7322184 scripts/CMPIntoTEMAlign.sh (run again from CopyStosGroup after every TEMAlign; AddStos and AddToStosMap need not be repeated); operations/vikingxml.py CreateVikingXML ('CreateVikingXML wrote ... without <n> slice-to-volume transform(s) named by StosMap', NornirUserException)"
  - "Rehearsal 2026-12-08, image ghcr.io/jamesra/nornir:prod-1.7.42, CPU, MQTT off, on fresh copies under a scratch folder: TEM sections 695 and 696 from nornir-testdata PlatformRaw/IDOC/RC2_4Square (TEMImport, TEMBuild, TEMAlign), CMP section 697 from PlatformRaw/PMG/6750 (probe G, -Scale 300 as a stand-in) built and added as in the CMP page, a rigid .stos written with nornir_imageregistration in place of Pyre; CMPIntoTEMAlign -start-at CopyStosGroup: two 697 lines. A full TEMAlign: the 'Kept 1 FinalStosMap row(s)' INFO line, 'No transform found for mapping 697 -> 696', then the Grid32 CreateVikingXML error, exit 1; TEMAlign -start-at RefineSectionAlignment#2 exit 0 (two 697 lines); CMPIntoTEMAlign -start-at CopyStosGroup exit 0. RemoveStosGroup Grid -Downsample 16, full TEMAlign (exit 1 at step 7), -start-at RefineSectionAlignment#2 (exit 1, the Grid16 message), CMPIntoTEMAlign -start-at CopyStosGroup, TEMAlign -start-at MosaicToVolume (exit 0, two 697 lines)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (AlignSections writes PotentialRegistrationChain; AddToStosMap, ListStosMap, ListGroupSectionMappings, CopyStosGroup, RemoveStosGroup: -Block defaults to TEM)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosgroup.py (CopyStosGroup replaces each target pair with the source group's file; _require_stos_group message; ImportStos keeps the hand-made file in <group>/Originals)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (AlignSections -Channels TEM; SelectBestRegistrationChain is step 4; CreateVikingXML -OutputFile Grid32 is step 7, before RefineSectionAlignment#2)"
  - "nornir:nornir-buildmanager 3b18a67 scripts/CMPIntoTEMAlign.sh (-start-at CopyStosGroup: CopyStosGroup CMP to Grid 16, then TEMAlign's SliceToVolume, ScaleVolumeTransforms, LinearizeVolume and CreateVikingXML; run again after every TEMAlign)"
  - "Rehearsal 2026-12-07, image ghcr.io/jamesra/nornir:prod-1.7.38, CPU, MQTT off, on a copy under a scratch folder: TEM sections 695 and 696 from nornir-testdata PlatformRaw/IDOC/RC2_4Square (TEMImport, TEMBuild, TEMAlign), CMP section 697 from PlatformRaw/PMG/6750 (probe G, -Scale 300 as a stand-in) built and added as in the CMP page, with a rigid .stos written with nornir_imageregistration in place of the Pyre step. A full TEMAlign logged 'Removed 1 FinalStosMap row(s) ... 697 -> 696' and left 697 out of SliceToVolume.VikingXML while CMP16 and Grid16 kept the pair; CopyStosGroup, the AddToStosMap loop and the SliceToVolume chain put it back (two <stos> lines). RemoveStosGroup Grid -Downsample 16 then TEMAlign: SliceToVolume stopped with the Grid16 message below until CopyStosGroup ran. A shifted 696-695 pair in Grid16/Manual and TEMAlign -start-at RefineSectionAlignment#2 kept the 697 row and changed both the 696 and the 697 SliceToVolume1 files"
  - "Rehearsal 2026-12-07 (scripts): the same image with nornir-buildmanager 3b18a67 mounted over it and its scripts installed as in the image. After a full TEMAlign, AddToStosMap and CMPIntoTEMAlign -start-at CopyStosGroup put 697 back (two <stos> lines). TEMAlign -start-at RefineSectionAlignment#2 with the 697 row in FinalStosMap skipped the Grid32 CreateVikingXML, finished (exit 0) and rewrote SliceToVolume.VikingXML with 697's two <stos> lines"
  - "Not rehearsed: Pyre (re-registering after the TEM neighbour's images changed) and Viking (the overlay check); those follow the CMP page's steps 3 and 6"
---

# Re-register a CMP section after a TEM re-registration

Put light-microscopy ({term}`CMP`) sections back into the volume after the TEM sections were registered again, and
check that each still lands on the right cells.

A CMP section is registered by hand onto one TEM neighbour, and reaches the volume through that neighbour's
{term}`slice-to-volume transform` ([Build light-microscopy (CMP) channels and register them into a TEM
volume](build-cmp-channels-and-register-them-into-a-tem-volume.md), the CMP page below). When the TEM sections are
registered again, the CMP section must follow its neighbour. If it does not, the molecular signal of one cell is
drawn over another, and every cell classified from that section gets the wrong signature.

## What a TEM re-registration does to a CMP section

`TEMAlign` finds the section pairs from the TEM channel only. Its `SelectBestRegistrationChain` step rewrites
`FinalStosMap`, the list of pairs the volume is built from, from the pairs it found, and keeps the rows of sections
that have no TEM channel, so the CMP pairs stay in it. The CMP registrations themselves stay where the CMP page put
them: the hand-made file in `TEM/CMP16/Originals`, a scaled copy in `CMP16`, and a copy in `Grid16`, the group the
volume transforms are built from. `TEMAlign` has no `Grid32` registration for a CMP pair, so a run that includes its
step 7 (`CreateVikingXML#1`, which writes `Grid32.VikingXML`) stops there (step 2 below).

| TEM change | What happens to the CMP section | Steps |
|---|---|---|
| A full `TEMAlign`, or one started at or before `CreateVikingXML#1` (new sections, a new center, pairs registered again) | Its row stays in `FinalStosMap`. The run stops at step 7, so nothing after it is rebuilt yet: `SliceToVolume.VikingXML` still holds the previous build's transforms. | 1 to 4 |
| `TEMAlign` started at `RefineSectionAlignment#2` or later, e.g. after a hand fix | Its row stays, and its slice-to-volume transform is rebuilt from the new TEM one and written to `SliceToVolume.VikingXML`. | 3 and 4 |
| `Grid16` removed and built again ([Remove or re-run one transform or StosGroup](remove-or-re-run-a-transform-or-stosgroup.md)) | As a full `TEMAlign`, and the `Grid16` copy of the CMP pair is gone too, so `SliceToVolume` stops as well. | 1 to 4 |
| The TEM neighbour's {term}`mosaic` rebuilt (a new prune cutoff, manual offsets, a rescued section) | Its registration was drawn on the neighbour's old image. Nornir does not check it against the new image. | {ref}`cmp-neighbour-images-changed` |
| The TEM neighbour made a {term}`leaf section`, or left out of the chain | Its registration points at a section the volume no longer builds. | {ref}`cmp-neighbour-images-changed`, onto another TEM neighbour |

## Before you start

- A shell in the build appliance with the volume folder in `VOL`, as on the CMP page.
- The CMP sections were added as on the CMP page, so their registrations are in the `CMP16` group. If yours went into
  another group, use its name wherever this page says `CMP`, and in step 3 copy it yourself, then start the script
  after its copy: `nornir-build CopyStosGroup "$VOL" -Input <group> -Output Grid -Downsample 16`, then
  `CMPIntoTEMAlign "$VOL" -start-at SliceToVolume`.
- No other run on the volume.

## 1. List the CMP pairs

Before the TEM re-registration, note which CMP section sits on which TEM section:

```bash
nornir-build ListGroupSectionMappings "$VOL" -StosGroup CMP -Downsample 16
```

Each line gives the mapped (CMP) section, its channel and filter, then the control (TEM) section. Keep the list; step
4 checks every section on it.

## 2. Re-register the TEM sections

Run the TEM work as its own page says, for example `TEMAlign` after
[Add newly captured sections to a volume](add-newly-captured-sections-to-a-volume.md) or a hand fix from
[Correct a registration in Pyre](correct-a-registration-in-pyre.md). `SelectBestRegistrationChain` names the CMP
pairs it kept in one line:

```text
Kept 1 FinalStosMap row(s) not in PotentialRegistrationChain: section 697 has no TEM channel (697 -> 696); not part of this registration
```

`RefineSectionAlignment#1` then warns `No transform found for mapping 697 -> 696`, and the run stops at step 7 with
exit code 1:

```text
CreateVikingXML wrote <volume>/Grid32.VikingXML without 1 slice-to-volume transform(s) named by StosMap 'FinalStosMap'; Viking shows those sections unregistered:
  Grid32: 697 -> 696
```

Finish the run from step 8:

```bash
TEMAlign "$VOL" -start-at RefineSectionAlignment#2
```

If `Grid16` was removed, this stops at `SliceToVolume` with `SliceToVolume stopped before writing: 1 pair(s) of
StosMap 'FinalStosMap' have no transform in Grid16 ...`: run step 3, then finish with
`TEMAlign "$VOL" -start-at MosaicToVolume`, and go on with step 4.

Check the TEM pairs before going on ([Find bad section pairs](find-bad-section-pairs.md)): the CMP sections follow
whatever the TEM sections do.

## 3. Build the volume transforms

As in step 5 of the CMP page:

```bash
CMPIntoTEMAlign "$VOL" -start-at CopyStosGroup
```

`CopyStosGroup` replaces each CMP pair in `Grid16` with its copy in `CMP16` (needed after `Grid16` was removed,
harmless otherwise; the TEM pairs in `Grid16` are not touched). `SliceToVolume` then composes each CMP section's
registration with its TEM neighbour's new slice-to-volume transform, so the CMP section moves with its neighbour.

## 4. Check every CMP section

1. Each CMP section is in the Viking file with a transform:

   ```bash
   for f in "$VOL"/TEM/CMP16/*.stos; do
     m=$(basename "$f"); m=${m%%-*}
     echo "$m: $(grep -c "<stos [^>]*mappedSection=\"$m\"" "$VOL/SliceToVolume.VikingXML")"
   done
   ```

   `2` (one line each for `SliceToVolume1` and `SliceToVolumeLinear1`) means registered. `0` means its pair is not in
   `FinalStosMap`: add it with `AddToStosMap` as in step 4 of the CMP page, then run step 3 again.
2. Publish the volume and look at each CMP section over its TEM neighbour in Viking, as in step 6 of the CMP page.
   Check the whole section, not only the middle: a labelled soma must sit on one TEM soma everywhere.
3. On an annotated volume, refresh the volume positions as after any registration work
   ([Update volume positions](update-volume-positions.md)).

(cmp-neighbour-images-changed)=

## When the TEM neighbour's images changed

The CMP registration maps the CMP image onto the TEM neighbour's image at {term}`downsample` 16. When that image is
rebuilt, or the neighbour leaves the chain, the old registration no longer describes where the CMP section belongs,
and nothing in Nornir flags it. For each affected CMP section:

1. Register it again in {term}`Pyre` onto the new image (or onto another TEM neighbour), as in step 3 of the CMP page.
2. Add it with the CMP page's step 4. `AddStos` replaces the pair in `CMP16`; for a new TEM neighbour, give the new
   `-ControlSection` to `AddStos` and `AddToStosMap`, and take the old row out:
   `nornir-build RemoveFromStosMap "$VOL" -Name FinalStosMap -ControlSection 696 -MappedSection 697`.
3. Run steps 3 and 4 of this page.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `CreateVikingXML wrote <volume>/Grid32.VikingXML without 1 slice-to-volume transform(s) named by StosMap 'FinalStosMap'; Viking shows those sections unregistered:` followed by `Grid32: 697 -> 696`, exit code 1 | Expected from a `TEMAlign` that runs step 7 on a volume with CMP sections: `TEMAlign` registers no CMP pair at `Grid32`. | Step 2: `TEMAlign "$VOL" -start-at RefineSectionAlignment#2`, then steps 3 and 4. |
| `SliceToVolume stopped before writing: 1 pair(s) of StosMap 'FinalStosMap' have no transform in Grid16 (<volume>/TEM/Grid16); ...` followed by `697 -> 696: no transform` | The pair is in `FinalStosMap` but `Grid16` was rebuilt without it. | Step 3 (its `CopyStosGroup` puts the pair back), then `TEMAlign "$VOL" -start-at MosaicToVolume`. |
| `Stos group CMP16 with downsample 16 does not exist in block TEM. Existing stos groups: ...` | The CMP registrations are in another group. | Use that group's name as in Before you start. |
| The CMP section is drawn in Viking but does not move with the volume | It has no transform in `SliceToVolume.VikingXML`. | Step 4, item 1. |
| The overlay is off after the re-registration, though the CMP section is registered | The TEM neighbour's images changed, or the TEM pairs are wrong. | Check the TEM pairs; then {ref}`cmp-neighbour-images-changed`. |
