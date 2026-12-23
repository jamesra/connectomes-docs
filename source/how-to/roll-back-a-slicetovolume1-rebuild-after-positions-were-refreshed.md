---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py (one zip per StosGroup, {Block}/{StosGroup}.zip; at release 1.7.39 rewritten when the member list or a size differs, or a .stos whose time is not the one recorded in its member's comment has another CRC32)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (SliceToVolume, ScaleVolumeTransforms, LinearizeVolume, CreateVikingXML#2, MosaicToVolume)"
  - "Viking:Clients/VolumeModel/Volume.cs (FetchStosZip: since 5ff48469f, 2026-12-06, replaces a cached member whose bytes differ; before it, kept a cached member unless the zip's copy was newer; LoadStos reads the cached member)"
  - "Viking:Clients/VolumeModel/SectionToVolumeMapping.cs (compiled transform cache kept while not older than its sources)"
  - "Viking:Geometry/Global.cs (IsCacheFileValid: valid when every source time is at or before the cache file's)"
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs (same FetchStosZip rule in the installed Viking)"
  - "Viking:Servers/SectionCorrectionBuilder/StosFingerprint.cs (a section is rebuilt when its .stos modification time differs)"
  - "Viking:Servers/SectionCorrectionBuilder/CorrectionPublisher.cs (stos cache folder: Corrections:CachePath)"
  - "Viking:Servers/GrpcSectionCorrectionService/docker-compose.yml (VIKING_CORRECTIONS_CACHE_DIR, default <STACK_DATA_DIR>/cache, mounted at /cache)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (StosGroup zip=\"TEM/SliceToVolume1.zip\", checked 2026-12-06)"
  - "media/scripts/volume_frame_check.py (the acceptance test)"
---

# Roll back a SliceToVolume1 rebuild after positions were refreshed

Put an annotated volume back on its previous {term}`slice-to-volume transform` when a rebuild of {term}`SliceToVolume1`
turned out worse, after the stored volume positions had already been refreshed to the new one.

Annotations are stored in {term}`mosaic space`, so neither the rebuild nor the rollback moves them on their tissue.
What has to follow the registration back is everything derived through it: the stored volume positions that OData,
exports and analysis scripts read, the {term}`correction set`, and every local copy of the `.stos` files. Restoring
the files is not enough for a Viking older than 1.2.157 or a VikingAU built before 2026-12-06. These keep their
saved copy of a transform unless the server's file is newer, and the restored files are older.
Step 3 clears those saved copies.

This is the reverse of [Rebuild SliceToVolume1 on an annotated volume](rebuild-slicetovolume1-on-an-annotated-volume.md)
and needs the registration backup taken in its step 1.

```{warning}
Steps 3 and 4 change caches on servers and write to the annotation database. They are written from the code and have
not been run.
```

## 1. Before you start

1. Choose the backup: the one taken just before the rebuild
   ([Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md)). A later backup holds the rebuilt files.
2. Tell the annotators. Locations saved during the rollback are written in whichever frame their Viking has loaded;
   step 5 finds them.
3. If annotations were moved onto new mosaics after the backup, move them back first
   ([Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md), "Roll back").

The rollback restores the whole registration (pairs and volume groups), not `SliceToVolume1` alone. Each group's
record lives in the block's `VolumeData.xml` beside the other groups, and restoring one group's files on their own
has not been tried. Pair fixes made after the backup (a Pyre correction, a StosMap edit) are undone too; keep their
files to apply again later (they land in the orphans folder in the next step).

## 2. Restore the registration

Follow [Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md), "Roll back", steps 1 to 4:
preview, move aside what the rebuild added, restore with the file times, then {term}`TEMBuild` and {term}`TEMAlign`. The backup
holds the group zips (`TEM/SliceToVolume1.zip`, `TEM/SliceToVolumeLinear1.zip`) and `SliceToVolume.VikingXML`, so
the files Viking downloads come back with it.

Then check the default group in the restored VikingXML:

```bash
grep -o 'DefaultStosGroup="[^"]*"' "$VOL/SliceToVolume.VikingXML"
```

No output means the first group, `SliceToVolume1`. If the volume used {term}`SliceToVolumeLinear1` as its default before
the rebuild and this prints nothing, set it again
([Switch a published volume's default transform safely](switch-a-volumes-default-transform.md), step 3).

## 3. Clear the cached transforms

Every program that opened the volume since the rebuild holds the rebuilt `.stos` files. Viking loads the restored
files at its next open, so closing and reopening Viking, or rebuilding the correction service's volume, is enough. A
Viking older than 1.2.157 (**Help → Version Info**) or a VikingAU built before 2026-12-06 keeps them, because they
are newer than the restored ones; clear its caches as below.

1. **Each computer that runs Viking or VikingAU on the volume.** Close Viking, then delete the volume's transform
   caches ([Viking's local files](../reference/vikings-local-files.md); bookmarks and settings stay):

   ```powershell
   $c = "$env:LOCALAPPDATA\Viking\Cache\RC1"
   Remove-Item -Recurse -Force "$c\StosZip", "$c\Stos" -ErrorAction SilentlyContinue
   Remove-Item -Force "$c\*_stos.cache" -ErrorAction SilentlyContinue
   ```

   Replace `RC1` with the volume's name. The next open downloads the restored files.
2. **The section-correction service.** Its host operator empties the service's `.stos` cache folder
   (`VIKING_CORRECTIONS_CACHE_DIR`, by default `<STACK_DATA_DIR>/cache`), then rebuilds the volume with the menu
   and answers `y` to `Rebuild <volume> even if its corrections are current?`
   ([Operate the section-correction service](https://github.com/jamesra/Viking/blob/dev/guides/how-to/operate-the-section-correction-service.md), step 3). Without the empty
   cache the service rebuilds from the rebuilt transforms, or finds nothing changed.

## 4. Refresh the stored volume positions again

The positions were refreshed to the rebuilt frame, so refresh them back, for all sections:

- In Viking: [Update volume positions](update-volume-positions.md), with **Sections** blank, or
- Headless: [Refresh volume positions headless with VikingAU](refresh-volume-positions-headless-with-vikingau.md),
  without `-s`. For a WCF volume such as RC1 that needs a current `Net4.8` VikingAU
  (this has not been tested). An exit code of 2 means some updates failed: read the log.

Do it on a computer whose cache step 3 cleared. A refresh from a stale cache writes the rebuilt frame again, and
the check below shows it.

## 5. Check that every position is in the restored frame

[Check that an annotated volume's positions are all in one frame](check-that-an-annotated-volumes-positions-are-in-one-frame.md),
on the whole volume. The script reads the `.stos` files from the server, not from a cache, so it sees the restored
registration.

Every section should show all its locations under the default group, with a median of `0.0`.

| What you see | Cause | What to do |
|---|---|---|
| Whole sections under `none` with a median of tens of pixels | Step 4 ran from a cache that still held the rebuilt files, or missed those sections | Clear that computer's cache (step 3) and refresh those sections again |
| A few recently modified locations under `none` | Saved during the rollback by a Viking that still had the rebuilt transforms | Ask that annotator to clear their cache, then refresh those sections |
| `no group has a transform for this section` | A section the restored registration does not place (damaged or missing) | None |

## What does not change

- The annotations on their tissue, in Viking.
- Figures and exports made from the rebuilt frame: they stay in it. Make them again if you compare them with new
  exports.
