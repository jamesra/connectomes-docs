---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at release 1.7.35 (d9b1d7c; CreateVikingXML, ParseStos, _parse_stos_for_group, _write_stos_group_zip, _stos_group_zip_is_fresh, _pending_stos_members, KeepExistingNames, ExistingVolumePath, KeepExistingDefaultStosGroup)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml at release 1.7.35 (CreateVikingXML -OutputFile -StosGroup -StosMap -Host)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh at release 1.7.35 (CreateVikingXML#1 -StosGroup Grid32 -StosMap FinalStosMap -OutputFile Grid32; CreateVikingXML#2 -OutputFile SliceToVolume -StosGroup SliceToVolume1 -StosGroup SliceToVolumeLinear1 -StosMap SliceToVolume)"
  - "nornir:nornir-shared/nornir_shared/files.py at release 1.7.35 (is_significantly_newer, 2 s tolerance)"
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs at 24ed20409 (UpdateCachedStosEntry: a cached .stos is replaced when its bytes differ; Viking 1.2.157)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), a copy of the Nornir tutorial volume after TEMAlign, 2026-12-06: Grid32 and SliceToVolume1 pairs edited by hand and re-published; an edited file dated 2 hours back left the zip unchanged until touched; one -StosGroup dropped SliceToVolumeLinear1 from the file; a wrong -StosMap wrote no groups with exit 0; a wrong -StosGroup logged 'StosGroup <name> not found' with exit 0"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.36 (release 1.7.36, revision b2575db), a copy of the Nornir tutorial volume, 2026-12-07: a wrong -StosMap or -StosGroup exits 1 with the messages quoted; leaving out a group logs the warning; a .stos replaced by other bytes one day older rewrote the zip; a hand-edited SliceToVolume1 pair was kept and SliceToVolumeLinear1 rebuilt by TEMAlign -start-at SliceToVolume (buildmanager 17afdbc, 6ecb35c, f9b134b, b302721, 7ed43b5)"
---

# Re-publish one StosGroup after hand edits without re-running TEMAlign

Put `.stos` files you changed by hand into the files Viking downloads, with one `CreateVikingXML` command, and check
that the zip on disk holds them.

Viking reads a {term}`StosGroup` only from the group's zip and the {term}`VikingXML` that lists it
([What CreateVikingXML writes](../explanation/what-createvikingxml-writes-and-when-it-rewrites.md)). A `.stos` you
edited in the group folder, saved over in Pyre or copied in from elsewhere does not reach annotators until those two
files are written again. `CreateVikingXML` alone does that in seconds; it registers nothing.

What it does not do: derive anything from your edit. A `Grid32` edit does not change `Grid16` or {term}`SliceToVolume1`,
and a `SliceToVolume1` edit does not change {term}`SliceToVolumeLinear1`. `TEMAlign "$VOL" -start-at SliceToVolume`
does: it notices a `.stos` edited in place and rebuilds what is made from it, `SliceToVolume1` from an
edited `Grid16` pair and `SliceToVolumeLinear1` from an edited `SliceToVolume1` pair, keeping your edit and any
locked output. It logs `LinearBlendStosGroup: input .stos changed since it was written, outputs built from it will be
rebuilt: <path>`, and writes the VikingXML and zips at its end. To carry a pair fix through the volume from the start, use the group's `Manual` folder and re-run the steps
after it
([Correct a registration in Pyre](correct-a-registration-in-pyre.md),
[Protect a slice-to-slice pair](protect-a-slice-to-slice-pair.md)). On an annotated volume, a changed
`SliceToVolume1` moves where every annotation is drawn: follow
[Rebuild SliceToVolume1 on an annotated volume](rebuild-slicetovolume1-on-an-annotated-volume.md) instead.

## Before you start

- You are in the {term}`build appliance` shell ([Run the build appliance](run-the-build-appliance.md)).
- `VOL` is the volume folder, and you know which group you edited:

  ```bash
  VOL=/storage4/Volumes/MyVolume
  GROUP=Grid32
  ```

- Back up the VikingXML files and the group's zip, so you can go back:

  ```bash
  mkdir -p ~/republish-backup && cp -p "$VOL"/*.VikingXML "$VOL/TEM/$GROUP.zip" ~/republish-backup/
  ```

## 1. Find the file that lists the group, and its arguments

Every group must be written with the same `-OutputFile`, all the groups that file lists, in the same order, and the
same {term}`StosMap`. `CreateVikingXML` writes only the groups you pass: leave one out and it is gone from the
VikingXML. For the files {term}`TEMAlign` writes:

| Group | Command |
|---|---|
| `Grid32` | `nornir-build CreateVikingXML "$VOL" -OutputFile Grid32 -StosGroup Grid32 -StosMap FinalStosMap` |
| `SliceToVolume1` or `SliceToVolumeLinear1` | `nornir-build CreateVikingXML "$VOL" -OutputFile SliceToVolume -StosGroup SliceToVolume1 -StosGroup SliceToVolumeLinear1 -StosMap SliceToVolume` |

For any other file, list its groups in order:

```bash
grep -o '<StosGroup Name="[^"]*"' "$VOL"/*.VikingXML
```

A trial group's StosMap is the one you exported it with
([Try registration settings side by side](try-registration-settings-side-by-side.md)). For a file whose map you
don't know, see
[Find which StosMap and StosGroup a published VikingXML was made from](find-which-stosmap-and-stosgroup-a-published-vikingxml-was-made-from.md).

## 2. Write the file again

Run the command from step 1, for example:

```bash
nornir-build CreateVikingXML "$VOL" -OutputFile Grid32 -StosGroup Grid32 -StosMap FinalStosMap
```

Look for the zip line in the output:

```text
Writing VikingXML zip (stale or membership changed): TEM/Grid32.zip
```

`CreateVikingXML` compares each file's size and recorded time with the zip's copy, reads the contents only when the
time differs, and writes the zip again whenever the contents differ. Groups you did not edit say `VikingXML zip up to date: TEM/<group>.zip`; that is expected. Without `-Host` the file
keeps its web address (`path`), its names and its `DefaultStosGroup`, and `About.xml` is merged again
([How About.xml works](../explanation/how-about-xml-works.md)).

## 3. Check the zip and the VikingXML

1. Each edited file is in the zip with the same bytes. No output from `cmp` means they match:

   ```bash
   unzip -p "$VOL/TEM/$GROUP.zip" "<pair>.stos" | cmp - "$VOL/TEM/$GROUP/<pair>.stos"
   ```

2. The VikingXML still lists every group, each with its pairs:

   ```bash
   grep -o '<StosGroup Name="[^"]*"' "$VOL/Grid32.VikingXML"
   grep -c '<stos ' "$VOL/Grid32.VikingXML"
   ```

   The count is the pairs of all groups in the file. Zero means the StosMap or group name was wrong (troubleshooting).

3. If the web server serves a copy of the volume folder rather than the folder itself, copy the `.VikingXML` and the
   zip there with their times (`cp -p`).

Annotators get the edit the next time they open the volume: Viking downloads the VikingXML and each zip at every
open and replaces a cached `.stos` whose contents differ from the zip's
([Viking's local files](../reference/vikings-local-files.md#the-cache-one-folder-per-volume)). A Viking older than
1.2.157 replaces it only with a newer one; there, an edit made from an older file arrives only after the cache is
cleared.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `<file> had StosGroup(s) <groups>, which this export leaves out (only the -StosGroup names given are exported: ...)`, or the VikingXML lists fewer groups than before | A `-StosGroup` was left out. | Run step 2 again with every group, in the old order (step 1). |
| `CreateVikingXML: StosMap '<map>' is not in the volume; existing StosMaps: ...`, exit 1, nothing written | `-StosMap` names a map the volume does not have. | Run again with the map from step 1, one of those listed. |
| `CreateVikingXML: StosGroup '<name>' is not in the volume; existing StosGroups: ...`, exit 1 | The group name is wrong (`Grid32`, not `Grid`). | Use a name from the list, as `ListStosGroups` shows it ([nornir-build utility commands](../reference/nornir-build-utility-commands.md)). |
| `No Section Mapping found in <group> for <mapped> -> <control>`, then `CreateVikingXML wrote <file> without <n> slice-to-volume transform(s) named by StosMap '<map>'` | The StosMap names a pair the group has no `.stos` for, for example after you removed one. | Put the pair back, or [edit the StosMap](edit-a-stosmap.md). The file is written anyway; Viking shows those sections unregistered. |
| `StosGroup <group>: .stos for <mapped> -> <control> is missing at <path>; left out of the VikingXML and the group zip` | A pair's `.stos` file is missing on disk. | Restore the file and run step 2 again. |
| Viking still shows the old registration | Viking had the volume open before step 2, or the server serves a copy that was not updated (step 3.3). | Close the volume and open it again; if it is still old, [check the annotator's cache](check-annotators-viking-caches-after-a-registration-change.md). |
