---
page-kind: explanation
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at release 1.7.35 (d9b1d7c; CreateVikingXML, KeepExistingNames, ExistingVolumePath, KeepExistingDefaultStosGroup, RecursiveMergeAboutXML, _stos_group_zip_is_fresh, _write_stos_group_zip, _pending_stos_members, _parse_stos_for_group)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at release 1.7.39 (a109566, buildmanager 4b4273e; 4052350: _stos_group_zip_is_fresh compares names and sizes, then each source's st_mtime_ns with the member comment mtime_ns=, CRC32 only where they differ; _refresh_stat_manifest; _write_zip_member)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml at release 1.7.35 (CreateVikingXML arguments)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh and TEMAlign.sh at release 1.7.35 (CreateVikingXML -OutputFile Mosaic, Grid32, SliceToVolume)"
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs (LoadHTTPAsync: the VikingXML at every open; QueueStosGroupAsync and FetchStosZip: each group zip at every open; UpdateCachedStosEntry from 24ed20409, 2026-12-06: a cached member is replaced when its bytes differ and stamped with the current time; before it, only by a newer one)"
  - "Viking-Net4.8:VikingChangelog.md (1.2.158: restored registrations reach every viewer; stos-derived caches rebuilt once)"
  - "RC1 https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML and TEM/SliceToVolume1.zip, read 2026-12-06 (member times 8 hours behind the served Last-Modified when read in Pacific time)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at release 1.7.36 (umbrella b2575db, buildmanager 33c84a1): _require_stos_map_and_groups (f9b134b), WarnDroppedStosGroups (b302721), KeepExistingDefaultStosGroup warning (ccf86b0), _drop_missing_stos (7ed43b5), .VikingXML.tmp and os.replace (1d4e00a), _stos_group_zip_is_fresh names, sizes and CRC32 (6ecb35c, 29ec7fe), About.xml mismatch warning (a8be930), UpdateVolumePath About.xml path (1373514)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.36, CreateVikingXML on a copy of the Nornir tutorial volume, 2026-12-07: unknown -StosMap and -StosGroup exit 1 with the messages quoted; leaving out SliceToVolumeLinear1 logged the dropped-group warning; a .stos replaced by other bytes one day older rewrote the zip; a missing .stos logged the error and its group was left out"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.39, CreateVikingXML -StosGroup SliceToVolume1 on a copy of a small test volume, 2026-12-07: first run wrote the zip with mtime_ns= member comments; second run 'VikingXML zip up to date'; a .stos touched (same bytes) kept the zip and updated its recorded time; a .stos given other bytes and a 2020 time rewrote the zip"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at release 1.7.41 (umbrella 6989fb8, buildmanager f2cdb3b: DetermineVolumeScale from the StosMap CenterSection's Scale on the exported StosGroups' ControlChannelName; _warn_scale_outliers, 1%; _min_volume_scale fallback with a warning)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at buildmanager c2f401a (d00cdc4: a CMP-only section's StosMap row is left out of a TEM group, not counted missing; 56fa870 PlanCmpOverlays: a registered CMP-only section's channels are shown on its TEM control section; 4496fe2: the not-registered warning names CMPIntoTEMAlign -start-at CopyStosGroup)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at 9d79001 (_use_for_volume_transforms: UseForVolume marks the transform a channel's Tileset was built from; the name rule for channels with no Tileset record)"
  - "nornir:nornir-buildmanager 4e9becf (TEMAlign.sh: Grid32's CreateVikingXML right after AssembleStosOverlays -StosGroup Grid, SliceToVolume's at the end; TEMBuildQuantized.sh: BuildTilePyramids -Downsample 32 before CreateVikingXML; its test tests/pipeline/test_temalign_vikingxml_rerun.py: a second TEMBuild + TEMAlign changes the three VikingXML files only by ChannelToVolume transform entries)"
---

# What CreateVikingXML writes and when it rewrites the VikingXML and group zips

Why a changed registration sometimes does not reach Viking: what Nornir's `CreateVikingXML` writes, what it keeps
from the old files, and how it decides that a group zip is current.

Viking never reads Nornir's `VolumeData.xml`. It reads the {term}`VikingXML` file and, for each {term}`StosGroup`,
one zip of `.stos` files. Those files are the published volume: a registration that is not in them does not exist
for annotators, however good it is on the build host.

## What it writes

`CreateVikingXML` runs at the end of {term}`TEMBuild` and twice in {term}`TEMAlign`
([step names](../reference/tem-script-step-names.md)). `TEMAlign` writes `Grid32.VikingXML` right after the first
grid refine, so a run stopped after `RefineSectionAlignment#2` already has it for checking the pairs, and
`SliceToVolume.VikingXML` at its end, after `MosaicToVolume` and `Assemble`. Every VikingXML lists each section's
mosaic transforms and tile levels; `TEMBuild` builds tile level 32 before its export, so `Mosaic.VikingXML` lists it
from the first run. The `ChannelToVolume` transforms that `MosaicToVolume` writes appear in `Grid32.VikingXML` after
the next `TEMAlign` and in `Mosaic.VikingXML` after the next `TEMBuild`, by design: each of those files is rewritten
once more, and later runs leave all three byte for byte. Each run writes:

| File | Where | Holds |
|---|---|---|
| `<OutputFile>.VikingXML` | The volume folder | The volume's name, scale and web address (`path`); per section its channels, mosaic transforms, tile pyramids and tilesets with their contrast data; and one `<StosGroup>` per `-StosGroup`, naming its map (`StosMap="<map>"`) and listing each pair of the {term}`StosMap` by file name |
| `<Block>/<StosGroup>.zip` | The block folder, for example `TEM/SliceToVolume1.zip` | Every `.stos` file the group lists, at the root of the zip. One zip per group |

`TEMBuild` writes `Mosaic.VikingXML` with no groups: unregistered sections. `TEMAlign` writes `Grid32.VikingXML`
(group `Grid32`, for checking pairs) and `SliceToVolume.VikingXML` (groups `SliceToVolume1` and
{term}`SliceToVolumeLinear1`). The options are listed in
[Rename sections and volumes in the VikingXML](../how-to/rename-sections-and-volumes-in-the-vikingxml.md), "CreateVikingXML options".

A pair the StosMap names but the group has no transform for is left out of both files. `CreateVikingXML` logs
`No Section Mapping found in <group> for <mapped> -> <control>`, writes the files anyway, and then stops the run with
`CreateVikingXML wrote <file> without <n> slice-to-volume transform(s) named by StosMap '<map>'; Viking shows those
sections unregistered`.

A section with only {term}`CMP` channels (none of the group's registration channels) has no transform in a TEM group
by design. Its StosMap row is left out of that group with an information line, not counted as missing. Once the
section has a slice-to-volume transform in the export, `CreateVikingXML` shows its channels on the TEM section it was
registered to, as extra channels of that section; until then it logs
`CreateVikingXML: CMP section <n> (<channels>): not registered yet ...` and names the next step
([Build CMP channels and register them into a TEM volume](../how-to/build-cmp-channels-and-register-them-into-a-tem-volume.md)).

Each channel's mosaic transforms carry `UseForVolume="true"` or `"false"`, and Viking opens a section with the last
transform marked true (the first transform listed if none is). The one marked is the transform the channel's
assembled tiles were built from: the transform whose name and checksum match the `InputTransform` and
`InputTransformChecksum` recorded on the channel's Tileset. A trial transform such as `GridTrial`, or a second `Grid`
that the tiles were not built from, is marked false, so the image Viking shows lines up with the transform it draws
it with. A channel with no Tileset recording its input transform (a pyramid-only channel, or imported tilesets such
as RC1's) keeps the name rule: every transform whose name contains `grid` is marked. `CreateVikingXML` logs which rule
it used for the channel; a Tileset whose recorded transform matches no transform in the channel gets a warning
(`... matches no transform; rebuild it with AssembleTiles`) and also uses the name rule.

A `-StosMap` or `-StosGroup` the volume does not have stops the run before anything is written:
`CreateVikingXML: StosMap '<map>' is not in the volume; existing StosMaps: ...` or `CreateVikingXML: StosGroup
'<group>' is not in the volume; existing StosGroups: ...`.

(createvikingxml-volume-scale)=

## The volume's scale

The VikingXML holds one scale for the whole volume (nm per pixel), and Viking measures every length, area and
distance with it. It also holds each section's own scale, which only picks the tile level Viking fetches for that
section.

`SliceToVolume` maps every section into the pixels of the StosMap's center section, the root of the registration
chain. So `CreateVikingXML` takes the volume's scale from that root section: its pixel size on the channel the
exported StosGroups registered it with. The other sections' pixel sizes do not change the volume's scale. A section
whose recorded size differs from the root's by more than 1% is named in one warning, and its own scale is written as
recorded:

```text
CreateVikingXML: volume Scale is root section <c>'s <x> nm/pixel (<channel>); <n> section(s) record a <channel> Scale more than 1% different, left as they are: <section>: <value> nm, ...
```

A VikingXML written without `-StosMap` (`Mosaic.VikingXML` from `TEMBuild`) has no root, and takes the smallest pixel
size of any section and channel, with a warning. So does an export whose root section's size cannot be found
([Nornir build log messages](../reference/nornir-build-messages.md), Volume). A wrong pixel size on the root
section makes every measurement in the volume wrong by the same factor:
[Fix sections with the wrong pixel size](../how-to/fix-sections-with-the-wrong-pixel-size.md).

## The VikingXML is rewritten every run

The whole file is written again on every run, even when nothing changed, so its modified time is always the last
run's. Everything in it is rebuilt from the volume's metadata, except four things taken from the file it replaces:

| Kept | When | See |
|---|---|---|
| Volume and section names | Always, once a name is in the file | [Rename sections and volumes in the VikingXML](../how-to/rename-sections-and-volumes-in-the-vikingxml.md) |
| The web address (`path`) | When the run has no `-Host` and no `About.xml` gives a host or a `path` | [Move a volume to new web hosting](../how-to/move-a-volume-to-new-web-hosting.md) |
| `DefaultStosGroup` | When that group is still in the new file; it is then listed first. Otherwise it is dropped with a warning naming the groups exported | [SliceToVolume1 and SliceToVolumeLinear1](slicetovolume1-and-slicetovolumelinear1.md) |
| Elements and attributes from `About.xml` files | Merged in at every run, from the volume folder and each folder above it | [How About.xml works](how-about-xml-works.md) |

Any other hand edit is lost at the next run. Only the `-StosGroup` names given are exported; a run that
leaves out a group the old file had logs a warning: `<file> had StosGroup(s) <groups>, which this export
leaves out (only the -StosGroup names given are exported: ...)`.

The new file is written to `<name>.VikingXML.tmp` beside the old one and swapped in once, so a Viking that opens the
volume during a run reads the old file or the new one.

## When a group zip is rewritten

Rewriting a zip of several hundred `.stos` files on every run would be slow, so `CreateVikingXML` keeps the existing
zip unless it sees a reason to write it again. Each member of the zip records the modified time of the `.stos` it was
made from. The zip is kept only when it holds exactly the group's files, each the same size as the file on disk. For
each file whose modified time is not the recorded one, in either direction, `CreateVikingXML` reads the file and
compares its CRC32 checksum with the member's: any difference rewrites the zip. When all checksums match, the zip is
kept and only its recorded times are updated:

| Since the zip was written | Zip rewritten? |
|---|---|
| Nothing changed | No: `VikingXML zip up to date: <zip>` |
| A `.stos` was written again by Nornir or Pyre with other contents | Yes: `Writing VikingXML zip (stale or membership changed): <zip>` |
| A `.stos` was written again with the same contents (only its time changed) | No: the zip's recorded time for it is updated |
| A pair was added to or removed from the StosMap or the group | Yes |
| The zip is missing or not a readable zip | Yes |
| A `.stos` was replaced by an **older** file with other contents, for example restored from a backup or copied with its time kept | Yes |

An unchanged group costs one file-status check per `.stos` and no reads, so a re-run on a volume of hundreds of
sections stays quick; only files whose time changed are read. A new zip, or one whose recorded times are updated, is
written to `<zip>.tmp` first and then put in place, so a reader always sees a whole zip. A zip whose group is no
longer exported stays on disk; nothing reads it.

A `.stos` the group lists but that is missing on disk is left out of both the VikingXML and the
zip, with one error per pair: `StosGroup <group>: .stos for <mapped> -> <control> is missing at <path>; left out of
the VikingXML and the group zip`. The run goes on (exit 0), and that section is unregistered in Viking; a group with
no file left is left out of the VikingXML altogether, and the dropped-group warning above names it.

## Why "newer" matters on the server

Viking downloads the VikingXML and every group zip each time it opens the volume. It replaces a cached `.stos`
whenever the zip's copy has different contents, older or newer, and stamps the replaced file with the current time so
that the transforms Viking derives from it are rebuilt too
([Viking's local files](../reference/vikings-local-files.md#the-cache-one-folder-per-volume)). A Viking older than
1.2.157, or a VikingAU built before 2026-12-06, replaces a cached `.stos` only with a newer one.

```{mermaid}
flowchart TB
    accTitle: How a changed .stos reaches an annotator
    accDescr: The .stos files on the build host rewrite the group zip on the server if a file differs from the zip. Viking downloads the zip at every open and replaces a file in the annotator's cache if the zip's copy differs from the cached one.
    S[".stos files<br/>on the build host"] -->|"rewritten if a file<br/>differs from the zip"| Z["Group zip<br/>on the server"]
    Z -->|"downloaded<br/>at every open"| V["Viking"]
    V -->|"replaced if the zip's copy<br/>differs from the cached one"| C["Cache on the<br/>annotator's computer"]
```

A registration that moves forward in time, the usual case (a re-run `TEMAlign`, a pair fixed in Pyre), passes both
steps: annotators get it the next time they open the volume. A registration that moves back in time, a restore,
passes the first step at the next `CreateVikingXML`. Once the zip holds the restored files, Viking loads them at the
next open. A Viking older than 1.2.157 keeps its newer cached copies until the cache is cleared, and nothing reports
it: cells only sit in a frame that the stored volume positions and the correction set do not match. The fixes:

- **On the server:** restore the group zip together with its `.stos` files
  ([Back up and roll back a whole volume](../how-to/back-up-and-roll-back-a-volume.md)), or run the same
  `CreateVikingXML` again. Then check what the server serves:
  [Check that a restored registration reached the server](../how-to/check-that-a-restored-registration-reached-the-server.md).
- **On each annotator's computer** whose Viking is older than 1.2.157 (**Help → Version Info**): clear the transform
  cache:
  [Check that annotators' Viking caches match the server](../how-to/check-annotators-viking-caches-after-a-registration-change.md).

Zip member times carry no time zone. Nornir stores each `.stos` file's clock time in the build host's zone (UTC in
the {term}`build appliance`), and Viking reads it in the annotator's zone. On a Pacific-time computer the RC1 members read
8 hours later than the zip's `Last-Modified`. Viking does not compare these times. Compare dates, not hours,
when you set a member time beside a server time.
