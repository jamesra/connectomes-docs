---
page-kind: explanation
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at release 1.7.35 (d9b1d7c; CreateVikingXML, KeepExistingNames, ExistingVolumePath, KeepExistingDefaultStosGroup, RecursiveMergeAboutXML, _stos_group_zip_is_fresh, _write_stos_group_zip, _pending_stos_members, _parse_stos_for_group)"
  - "nornir:nornir-shared/nornir_shared/files.py at release 1.7.35 (is_significantly_newer, DEFAULT_MTIME_SKEW_TOLERANCE_SEC 2.0, NORNIR_MTIME_SKEW_TOLERANCE_SEC)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml at release 1.7.35 (CreateVikingXML arguments)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh and TEMAlign.sh at release 1.7.35 (CreateVikingXML -OutputFile Mosaic, Grid32, SliceToVolume)"
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs (LoadHTTPAsync: the VikingXML at every open; QueueStosGroupAsync and FetchStosZip: each group zip at every open; UpdateCachedStosEntry from 24ed20409, 2026-12-06: a cached member is replaced when its bytes differ and stamped with the current time; before it, only by a newer one)"
  - "Viking-Net4.8:VikingChangelog.md (1.2.157, not yet released: restored registrations reach every viewer; stos-derived caches rebuilt once)"
  - "_stos_group_zip_is_fresh from release 1.7.35, run on a scratch zip on James's workstation, 2026-12-06: unchanged True; member replaced by an older file with other bytes True; by a file 1.5 s newer True; 3 s newer False; member list changed False"
  - "RC1 https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML and TEM/SliceToVolume1.zip, read 2026-12-06 (member times 8 hours behind the served Last-Modified when read in Pacific time)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at release 1.7.36 (umbrella b2575db, buildmanager 33c84a1): _require_stos_map_and_groups (f9b134b), WarnDroppedStosGroups (b302721), KeepExistingDefaultStosGroup warning (ccf86b0), _drop_missing_stos (7ed43b5), .VikingXML.tmp and os.replace (1d4e00a), _stos_group_zip_is_fresh names, sizes and CRC32 (6ecb35c, 29ec7fe), About.xml mismatch warning (a8be930), UpdateVolumePath About.xml path (1373514)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.36, CreateVikingXML on a copy of the Nornir tutorial volume, 2026-12-07: unknown -StosMap and -StosGroup exit 1 with the messages quoted; leaving out SliceToVolumeLinear1 logged the dropped-group warning; a .stos replaced by other bytes one day older rewrote the zip; a missing .stos logged the error and its group was left out"
  - "nornir:nornir-buildmanager 54349fd, release 1.7.38 (TEMAlign.sh: both CreateVikingXML steps after AdjustAssembledContrast); image:ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), 2026-12-07: TEMAlign, TEMAlign, TEMBuild, TEMBuild, TEMAlign on a four-section volume, cmp of the three VikingXML files after each"
---

# What CreateVikingXML writes and when it rewrites the VikingXML and group zips

Why a changed registration sometimes does not reach Viking: what Nornir's `CreateVikingXML` writes, what it keeps
from the old files, and how it decides that a group zip is current.

Viking never reads Nornir's `VolumeData.xml`. It reads the {term}`VikingXML` file and, for each {term}`StosGroup`,
one zip of `.stos` files. Those files are the published volume: a registration that is not in them does not exist
for annotators, however good it is on the build host. This page describes Nornir 1.7.36 and says where 1.7.35 and
earlier differ.

## What it writes

`CreateVikingXML` runs at the end of `TEMBuild` and twice in `TEMAlign`
([step names](../reference/tem-script-step-names.md)). From Nornir 1.7.38 both `TEMAlign` runs come after
`MosaicToVolume` and `Assemble`, whose `ChannelToVolume` transforms and tile level 32 every VikingXML lists, so one
`TEMAlign` writes final files and a second leaves them byte for byte. `Mosaic.VikingXML` picks those up only at the
next `TEMBuild`, which therefore rewrites it once (reported). In 1.7.37 and earlier the first re-run rewrote all
three. Each run writes:

| File | Where | Holds |
|---|---|---|
| `<OutputFile>.VikingXML` | The volume folder | The volume's name, scale and web address (`path`); per section its channels, mosaic transforms, tile pyramids and tilesets with their contrast data; and one `<StosGroup>` per `-StosGroup`, listing each pair of the {term}`StosMap` by file name |
| `<Block>/<StosGroup>.zip` | The block folder, for example `TEM/SliceToVolume1.zip` | Every `.stos` file the group lists, at the root of the zip. One zip per group |

`TEMBuild` writes `Mosaic.VikingXML` with no groups: unregistered sections. `TEMAlign` writes `Grid32.VikingXML`
(group `Grid32`, for checking pairs) and `SliceToVolume.VikingXML` (groups `SliceToVolume1` and
`SliceToVolumeLinear1`). The options are listed in
[Rename sections and volumes in the VikingXML](../how-to/rename-sections-and-volumes-in-the-vikingxml.md), "CreateVikingXML options".

A pair the StosMap names but the group has no transform for is left out of both files. `CreateVikingXML` logs
`No Section Mapping found in <group> for <mapped> -> <control>`, writes the files anyway, and then stops the run with
`CreateVikingXML wrote <file> without <n> slice-to-volume transform(s) named by StosMap '<map>'; Viking shows those
sections unregistered`.

From Nornir 1.7.36, a `-StosMap` or `-StosGroup` the volume does not have stops the run before anything is written:
`CreateVikingXML: StosMap '<map>' is not in the volume; existing StosMaps: ...` or `CreateVikingXML: StosGroup
'<group>' is not in the volume; existing StosGroups: ...`. In 1.7.35 and earlier a wrong `-StosMap` wrote a
VikingXML with no groups and a wrong `-StosGroup` only logged `not found`; both exited 0.

## The VikingXML is rewritten every run

The whole file is written again on every run, even when nothing changed, so its modified time is always the last
run's. Everything in it is rebuilt from the volume's metadata, except four things taken from the file it replaces:

| Kept | When | See |
|---|---|---|
| Volume and section names | Always, once a name is in the file | [Rename sections and volumes in the VikingXML](../how-to/rename-sections-and-volumes-in-the-vikingxml.md) |
| The web address (`path`) | When the run has no `-Host` and no `About.xml` gives a host or, from Nornir 1.7.36, a `path` | [Move a volume to new web hosting](../how-to/move-a-volume-to-new-web-hosting.md) |
| `DefaultStosGroup` | When that group is still in the new file; it is then listed first. Otherwise it is dropped with a warning naming the groups exported | [SliceToVolume1 and SliceToVolumeLinear1](slicetovolume1-and-slicetovolumelinear1.md) |
| Elements and attributes from `About.xml` files | Merged in at every run, from the volume folder and each folder above it | [How About.xml works](how-about-xml-works.md) |

Any other hand edit is lost at the next run. Only the `-StosGroup` names given are exported; from Nornir 1.7.36 a
run that leaves out a group the old file had logs a warning: `<file> had StosGroup(s) <groups>, which this export
leaves out (only the -StosGroup names given are exported: ...)`.

From Nornir 1.7.36 the new file is written to `<name>.VikingXML.tmp` beside the old one and swapped in once, so a
Viking that opens the volume during a run reads the old file or the new one. In 1.7.35 and earlier it is written in
place, several times, and a Viking that opens the volume during those seconds can read half a file; opening again
fixes it.

## When a group zip is rewritten

Rewriting a zip of several hundred `.stos` files on every run would be slow, so `CreateVikingXML` keeps the existing
zip unless it sees a reason to write it again. From Nornir 1.7.36 it compares contents as well as times: the zip is
kept only when it holds exactly the group's files, each with the same size and CRC32 checksum as the file on disk,
and no file is newer than the zip. Nornir 1.7.35 and earlier look only at file times and names:

| Since the zip was written | Zip rewritten from 1.7.36? | In 1.7.35 and earlier? |
|---|---|---|
| Nothing changed | No: `VikingXML zip up to date: <zip>` | No |
| A `.stos` was written again by Nornir or Pyre (it is now newer than the zip) | Yes: `Writing VikingXML zip (stale or membership changed): <zip>` | Yes |
| A pair was added to or removed from the StosMap or the group | Yes | Yes |
| The zip is missing or not a readable zip | Yes | Yes |
| A `.stos` was replaced by an **older** file with other contents, for example restored from a backup or copied with its time kept | Yes | **No**: the zip keeps the replaced registration |
| A `.stos` was replaced by other contents less than 2 seconds after the zip was written | Yes | **No** |

The 2 seconds allow for network shares that stamp a file a little after it is written; the environment variable
`NORNIR_MTIME_SKEW_TOLERANCE_SEC` changes it. From 1.7.36 the check reads every `.stos` of the group once per run. A new zip is written to `<zip>.tmp` first and then put in place, so a
reader always sees a whole zip. A zip whose group is no longer exported stays on disk; nothing reads it.

From Nornir 1.7.36, a `.stos` the group lists but that is missing on disk is left out of both the VikingXML and the
zip, with one error per pair: `StosGroup <group>: .stos for <mapped> -> <control> is missing at <path>; left out of
the VikingXML and the group zip`. The run goes on (exit 0), and that section is unregistered in Viking; a group with
no file left is left out of the VikingXML altogether, and the dropped-group warning above names it. In 1.7.35 and earlier
it is left out of the zip (`Skipping missing .stos for VikingXML zip: <path>`) but still listed in the VikingXML;
the two then disagree, and Viking has to fetch that file on its own
([Check that a restored registration reached the server](../how-to/check-that-a-restored-registration-reached-the-server.md),
`MISMATCH`).

## Why "newer" matters on the server

Viking downloads the VikingXML and every group zip each time it opens the volume. From Viking 1.2.157 (and VikingAU
built from Viking dev after 2026-12-06), it replaces a cached `.stos` whenever the zip's copy has different
contents, older or newer, and stamps the replaced file with the current time so that the transforms Viking derives
from it are rebuilt too
([Viking's local files](../reference/vikings-local-files.md#the-cache-one-folder-per-volume)). Older Viking builds
replace a cached `.stos` only with a newer one, the rule Nornir 1.7.35 and earlier use for the zip.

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
passes the first step from Nornir 1.7.36, at the next `CreateVikingXML`. With 1.7.35 and earlier it does not: the
zip on the server keeps the newer files. Nothing reports it; cells only sit in a frame that the stored volume
positions and the correction set do not match. Once the zip holds the restored files, Viking 1.2.157 and later load
them at the next open; older builds keep their newer cached copies until the cache is cleared. The fixes:

- **On the server:** restore the group zip together with its `.stos` files
  ([Back up and roll back a whole volume](../how-to/back-up-and-roll-back-a-volume.md)). Without a backup of the
  zip, run the same `CreateVikingXML` again with Nornir 1.7.36 or later; with 1.7.35 or earlier, move the zip aside
  first, since a missing zip is always written. Then check what the server serves:
  [Check that a restored registration reached the server](../how-to/check-that-a-restored-registration-reached-the-server.md).
- **On each annotator's computer** running Viking before 1.2.157: clear the transform cache:
  [Check that annotators' Viking caches match the server](../how-to/check-annotators-viking-caches-after-a-registration-change.md).

Zip member times carry no time zone. Nornir stores each `.stos` file's clock time in the build host's zone (UTC in
the build appliance), and Viking reads it in the annotator's zone. On a Pacific-time computer the RC1 members read
8 hours later than the zip's `Last-Modified`. Viking 1.2.157 and later no longer compare these times at all; older
builds did, and on computers east of UTC they could keep an out-of-date derived cache. Compare dates, not hours,
when you set a member time beside a server time.
