---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/build.py (RepairXML, RecoverLinks -recurse -save; call_repair_xml, call_recover_links)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/migration.py (RepairCroppedXMLFilesInElement, TryRepairXMLFileAppendError: VolumeData.bak)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/xcontainerelementwrapper.py (RepairMissingLinkElements, _replace_link, _log_removed_link)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (Cleanup, RenameFilter, SetFilterMaskName)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/general.py (Rename, MovePath, CleanNodeIfInvalid)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (ValidateSectionMappingTransform: Removed stos file for missing filters; RenameStosTransformFilter, RenameFilterImages, RenameStosImageReferences; pair_uses_masks)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/setters.py (SetFilterMaskName; refuses a missing mask filter from c68dca0, release 1.7.35, tested on prod-1.7.35 sha256:d1072b325358)"
  - "nornir:docs/guides/tem_scripts.rst (rename a crushed Raw8 filter to Quantized)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.34 (sha256:49d1418d27a5), run on copies of the Nornir tutorial volume"
---

# Repair a volume's VolumeData.xml

Bring Nornir's metadata back in line with the files on disk after a damaged or missing {term}`VolumeData.xml`, and
rename a filter without breaking the pairs that use it.

Nornir knows what a volume holds only through its `VolumeData.xml` files, one per folder
([How a volume folder is organised](../explanation/nornir-volume-structure.md)). When one cannot be read, Nornir
forgets that folder: a section drops out of the volume, and its registrations with it. The images are still on
disk, but the next build re-registers or skips that section, so a tracer may find it moved or missing. The tools
here put the metadata back; none of them changes an image.

## Read this first

**Repair before you run anything else.** Any pipeline that loads a section whose `VolumeData.xml` is unreadable or
missing drops the section from the block and saves that. On a copy of the tutorial volume:

- With text after the closing tag of section 696's file, `Cleanup` logged
  `Parse error loading linked XML file: .../TEM` and saved the block without section 696.
- With that file missing, `Cleanup` logged `Removing link to .../TEM/0696: its VolumeData.xml is missing` and then
  removed every pair of section 696 from every StosGroup (`Removed stos file for missing filters: <path>`, six of
  them). The `.stos` files stayed on disk; only the entries went.

`ListDamagedSections`, which does not open the sections, changed nothing.

## Before you start

- A shell in the build appliance with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md).
- No pipeline running on the volume.
- A copy of every `VolumeData.xml`, outside the volume folder (a few kB packed):

  ```bash
  B=/storage4/_nornir_backups/$(basename "$VOL")-meta-$(date -u +%F-%H%M).tgz
  (cd "$VOL" && find . -name VolumeData.xml -print0 | tar --null -czf "$B" -T -)
  ```

  To undo everything on this page: `(cd "$VOL" && tar -xzf "$B")`. Each save also leaves the previous file as
  `VolumeData.xml.backup.xml` beside it: one step of undo, replaced on the next save.

## Which tool

| What you see | Tool |
|---|---|
| `Parse error loading linked XML file: <folder>` in a log; a `VolumeData.xml` with text after its last closing tag | 1. `RepairXML` |
| A section (or filter, or StosGroup) folder on disk that Nornir does not list; `Removing link to <folder>: its VolumeData.xml is missing` | 2. `RecoverLinks` (put the file back first) |
| Entries for files that are gone; `.stos` files naming images by an old path | 3. `Cleanup` |
| A filter to be renamed, e.g. a crushed `Raw8` to `Quantized` | 4. `RenameFilter` |

Run them in this order: a later tool on a still-broken volume makes the damage above.

## 1. Cut text after the closing tag: RepairXML

```bash
nornir-build RepairXML "$VOL"
```

It reads every `VolumeData.xml` under the volume. Where text follows the closing tag it prints
`Removed excess text in <file>: <text>`, cuts it off, and keeps the file as it was in `VolumeData.bak` beside it.
A clean volume prints nothing. On the tutorial volume the repaired file was byte for byte the original. Old volumes
(before December 2023) were written with this fault; it should not happen now.

`VolumeData.bak` is overwritten by the next `RepairXML` that changes the same folder. Delete the `.bak` files once
the volume builds again.

## 2. Re-link folders Nornir has forgotten: RecoverLinks

First put back the lost `VolumeData.xml` (from your copy, or `VolumeData.xml.backup.xml` in that folder), then:

```bash
nornir-build RecoverLinks "$VOL" -recurse -save
```

It looks in each folder for subfolders that have a `VolumeData.xml` but no entry in the parent, adds the entry, and
prints `Found missing linked container <folder>`.

- `-recurse` is needed: sections sit in the block folder (`$VOL/TEM`), one level down. Without it, run on the volume,
  it found nothing.
- Without `-save` it prints `Save flag not set, recovered links not saved.` and changes nothing.
- It restores the folder's own entry, not what other files said about it. If a pipeline ran while the section was
  missing, its pairs are gone from the StosGroups. The next `TEMAlign` registers them again
  (`Refine output exists but is stale (InputTransformChecksum attribute is required ...)`); on the tutorial volume
  they came back byte for byte the same. Hand fixes in `Manual` folders are kept.

## 3. Drop stale entries: Cleanup

```bash
nornir-build Cleanup "$VOL" -Sections 696
```

For the listed sections (all without `-Sections`) it removes transform, image and data entries that fail Nornir's
checks, and for each pair that uses those sections it points the `.stos` at the current image paths
(`Updated stos images: <path>`) or, if the pair's filter is missing, removes the pair's entry
(`Removed stos file for missing filters: <path>`). Files stay on disk.

- Run it only after steps 1 and 2: on a section Nornir cannot load, it removes all of that section's pairs.
- You rarely need it. A normal build checks the same things: after an assembled image was deleted, `Cleanup` left
  its entry, and the next `TEMBuild` made the image again.

## 4. Rename a filter: RenameFilter

```bash
ls -d "$VOL"/TEM/*/TEM/Quantized      # the new name must not exist in any section
nornir-build RenameFilter "$VOL" -InputFilter Raw8 -OutputFilter Quantized
```

In every section it renames the filter and its folder, renames the assembled images (`<section>_<channel>_<filter>`),
and changes every StosGroup's pairs that name the filter: their entries, the image lines inside the `.stos` files,
and the `.stos` file names (`696-695_ctrl-TEM_Leveled...` became `696-695_ctrl-TEM_LeveledOld...`). The overlay and
difference images keep their old names until they are made again. On the tutorial volume, renaming `Leveled` away
and back left the pairs byte for byte the same, and a following `TEMAlign` refined nothing.

- Names are exact, not patterns, and case matters. A name no section has changes nothing and exits 0.
- **Never rename onto a name a section already has.** `RenameFilter -InputFilter Blob -OutputFilter Mask` logged
  `Not moving .../Blob: destination .../Mask already exists and is not empty` and exited 0, but had already renamed
  the filter: each section then had two filters named `Mask`, the Blob images were renamed `*_Mask.png`, and the
  brute-force pair was renamed `..._ctrl-TEM_Mask_map-TEM_Mask.stos`. Restore the metadata copy and move those files
  back by hand.
- `TEMBuild` and `TEMAlign` name `Leveled`, `Blob` and `Mask` on their command lines. Rename one of those away
  only to rename it back; otherwise the next run builds a new filter under the old name.

## Less common: SetFilterMaskName

```bash
nornir-build SetFilterMaskName "$VOL" -InputFilter Leveled -MaskName Mask
```

It sets which filter in the same channel is the tissue mask for the named filter (`MaskName` in its entry). Nornir's
own filters use `Mask`. From Nornir 1.7.35 it refuses a name the channel has no filter for, changes nothing and
exits 1: `Mask filter NoSuchMask does not exist in section 695 channel Registered_TEM; MaskName of filter Leveled
not changed. Filters in that channel: Leveled, Mask, Quantized`.

Nornir 1.7.34 and earlier do not check the name. With `-MaskName NoSuchMask`, the next refine logged
`<filter>: no Assemble Mask filter; registering with a full-frame mask`: a pair registered then would match the
resin and blank film around the tissue too. From 1.7.35 that warning reads `Section <n> channel <channel> filter
<filter>: mask filter <name> does not exist; registering with a full-frame mask (<path>)`. Pairs that already
existed were not registered again, so a new mask does not reach them until they are re-run
([Remove or re-run one transform or StosGroup](remove-or-re-run-a-transform-or-stosgroup.md)).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `Parse error loading linked XML file: <folder>` | A `VolumeData.xml` under that folder is malformed. | Step 1. If `RepairXML` does not name the file, restore it from your copy or its `.backup.xml`, then step 2. |
| `Removing link to <folder>: its VolumeData.xml is missing (...)` | The file was deleted or moved. | Put it back, then step 2. |
| `File <path> does not appear to have an endtag` from `RepairXML` | The file is cut short, not padded. | Restore it from your copy or `VolumeData.xml.backup.xml`. |
| `Recovered links saved (if found).` but no `Found missing` line | Nothing was missing at that depth; usually `-recurse` was left out. | Run with `-recurse -save`. |
| `Not moving <folder>: destination <folder> already exists and is not empty` | `RenameFilter` onto an existing name. | Restore the metadata copy (Before you start). |
| `registering with a full-frame mask` | The filter's `MaskName` names no filter in the channel. | `SetFilterMaskName ... -MaskName Mask`, then re-run the pairs registered since. |
| `Mask filter <name> does not exist in section <n> channel <channel>; MaskName of filter <filter> not changed` (Nornir 1.7.35 and later) | `SetFilterMaskName -MaskName` names no filter of that channel; the message lists the filters. | Use a name from the list (normally `Mask`). |
