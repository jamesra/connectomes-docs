---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh (Prune and Mosaic read Quantized at downsample 4; Assemble -Downsample 16,32; AdjustAssembledContrast; AssembleTiles; MosaicReport; CreateVikingXML -OutputFile Mosaic)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildLegacy.sh (Raw8 and Leveled tile pyramids, no AssembleTiles)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (CreateBlobFilter -Levels 16,32,64; AlignSections into StosBrute64; RefineSectionAlignment into Grid32 and Grid16; SliceToVolume16 and SliceToVolume1; Assemble -ChannelPrefix Registered_; MosaicReport -Output VolumeReport; ExportImages -Output Registered)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py (Pyramid and Tileset levels and StosGroup zips written to the VikingXML)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/reporting.py (ImgTagFromImageSetNode: Imageset.GetImage of a missing image returns None, GetSubNodeRelativePath fails)"
  - "Viking-Net4.8:Clients/VolumeModel/Section.cs (DefaultChannel is the Tileset when there is one; otherwise DefaultPyramid, the pyramid with the most levels)"
  - "Viking-Net4.8:Clients/VolumeModel/MappingsManager.cs (a Tileset channel, or a Pyramid plus its transform)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.37 (sha256:e1e6cdb1b14a), 2026-12-07, CPU: a five-section volume (20 tiles of 4080 x 4080) made from the Nornir tutorial capture; du per folder; each group of files below deleted from a copy, then TEMBuild and TEMAlign run, with the size that came back, the exit codes, the md5 of every .mosaic, .stos and VikingXML against the original, and every path the VikingXML files name checked on disk; the commands of steps 1 and 3 run as written, then TEMBuild and TEMAlign; a three-section volume of the same tiles imported with -NoCrush -CameraBpp 14 and built with TEMBuildLegacy and TEMAlign, measured with du"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), 2026-12-07, CPU, a four-section volume from the Nornir tutorial capture: TEM/*/Registered_TEM/*/Images and Registered/ deleted, then TEMBuild (exit 0), MosaicReport -Output VolumeReport (exit 0, no traceback) and TEMAlign (exit 0; all 12 Registered_TEM images and 4 Registered PNGs made again); nornir-buildmanager d3b9d25 (MosaicReport placeholder for a deleted image)"
---

(free-disk-space-inside-a-volume)=
# Free disk space inside a volume

Which folders inside a built Nornir volume you can delete, which come back on the next run, and which must stay
because a re-run or Viking needs them, with the sizes measured on a test volume.

There is little to gain. On a volume built with today's `TEMBuild`, more than four fifths of the disk is the imported
tiles and Viking's tiles, and both must stay. What can go is the build's working images and reports, under a tenth
of the test volume, and the next `TEMBuild` or `TEMAlign` writes all of it again. Delete it from a volume you have
finished building; while you are still building, it comes straight back. The large savings are outside the volume
({ref}`free-disk-space-large-savings`).

## Before you start

- The volume is finished and checked ([Check a finished volume before publishing it](check-a-finished-volume-before-publishing-it.md)):
  the checks read the reports this page deletes. You do not plan to run `TEMBuild` or `TEMAlign` on it soon, and no
  pipeline is running on it now ([Watch builds on the dashboard](watch-builds-on-the-dashboard.md)).
- A shell in the build appliance with the volume folder in `VOL`
  ([Run the build appliance](run-the-build-appliance.md)).
- What a volume needs in all, and per tile, is [Disk space and run time for a volume](../reference/volume-disk-space-and-run-time.md).

## 1. Measure

```bash
cd "$VOL"
for part in TilePyramid/001 TilePyramid Tileset Images; do
  printf '%-16s ' $part; du -sch TEM/[0-9]*/*/*/$part 2>/dev/null | tail -n 1
done
du -sch MosaicReport VolumeReport Registered logs 2>/dev/null
du -sh .
```

`TilePyramid` includes `TilePyramid/001`. `du` counts in binary units (1M is 1.05 MB).

## 2. Decide what can go

Measured on a test volume of five sections of four 4080 x 4080 tiles each (246 MB), built with `TEMImport`,
`TEMBuild` and `TEMAlign` on Nornir 1.7.37. Each group was deleted from a copy of the volume, then `TEMBuild` and
`TEMAlign` were run on it.

| Folder | Test volume | What it is | Can it go? |
|---|---|---|---|
| `TEM/<section>/TEM/Quantized/TilePyramid/001` | 88.1 MB (36%) | The imported tiles: the volume's own copy of the capture, after the noise-step import. | **No.** Every mosaic, Viking tile and registration is made from it. |
| `TEM/<section>/TEM/Quantized/Tileset/` (every level) | 118.6 MB (48%) | Viking's tiles, the assembled section cut into 512 x 512 tiles at each {term}`downsample`. | **No.** Viking draws these. A deleted level is missing in Viking until `TEMBuild` makes it again (96 s for level 1 on the test, against 25 s for a run with nothing to do). |
| `TEM/<section>/TEM/Quantized/TilePyramid/004`, `016`, `032` | 10.4 MB (4%) | Shrunk copies of the imported tiles. `Prune` and `Mosaic` read level 4. | **Keep.** The {term}`VikingXML` names every level, so the publish check reports them missing, and the next `TEMBuild` makes them again. |
| `TEM/<section>/TEM/*.mosaic`, `.idoc`, capture log and notes | 5.8 MB (2%) | Where each tile sits; the capture record. | **No.** |
| `TEM/StosBrute64`, `TEM/Grid32`, `TEM/Grid16`, `TEM/SliceToVolume*`, `TEM/*.zip` | 1.1 MB (0.5%) | The section pairs and the volume transforms. | **No.** Each group is the input of the next, `Manual/` folders hold Pyre fixes, and a deleted group is registered again: on RC2 that is 14 to 20 hours per group. A pair whose brute-force pose was ambiguous may come out differently, and then every section beyond it moves ([Nornir build messages](../reference/nornir-build-messages.md)). |
| `VolumeData.xml` (every folder), `VolumeData.db`, `*.VikingXML` | 0.6 MB | What Nornir knows about each file; what Viking opens. | **No.** |
| `MosaicReport/`, `VolumeReport/`, and their `.html` | 16.9 MB (7%) | The reports' thumbnails. | **Yes.** The next `TEMBuild` and `TEMAlign` write them again. |
| `TEM/<section>/TEM/*/Images` (`Quantized`, `Leveled`, `Blob`, `Mask`) | 3.0 MB (1%) | Each section assembled at downsample 16, 32 and 64: what registration, the blob filter and the reports read. | **Yes.** The next run makes them again; the pairs and volume transforms built from them came out byte for byte the same. |
| `TEM/<section>/Registered_TEM/*/Images`, `Registered/` | 0.7 MB (0.3%) | The sections in volume space at downsample 32 (the volume report's registered column). | **Yes.** The next `TEMAlign` makes them again. From Nornir 1.7.38 a `TEMBuild` before it ends with exit 0 and the reports leave those images out; in 1.7.37 `TEMBuild` stopped in `MosaicReport` with `AttributeError: 'NoneType' object has no attribute 'FullPath'` until `TEMAlign` had run. |
| `logs/` | 1.1 MB (0.5%) | One log and one errors file per pipeline run. | **Old ones.** Keep the last runs' logs; they are how you find out what a run did ([Read a Nornir build log](read-a-nornir-build-log.md)). |

The report thumbnails are a fixed size per section, and the `Images` folders hold each section at downsample 16 and
coarser (1/256 of its pixels or less). On a real section of hundreds of tiles both are a much smaller share than on
this test of four tiles per section.

**Older layout** (volumes imported without the noise-step import, such as RC1 and RC2, built with `TEMBuildLegacy`).
They have two full tile pyramids and no `Tileset`: `Raw8/TilePyramid`, the imported 8-bit tiles, and
`Leveled/TilePyramid`, the same tiles with the contrast set. On a three-section test of that layout (the same tiles,
imported with `-NoCrush -CameraBpp 14`) they were 39% and 56% of the volume's 364.5 MB. Neither can go: `Raw8` is the import, and the VikingXML names both pyramids, of which Viking draws
`Leveled` (the one with more levels) unless the annotator picks the other. The same small parts as in the table can
go.

## 3. Delete

```bash
cd "$VOL"
rm -rf TEM/[0-9]*/TEM/*/Images MosaicReport VolumeReport MosaicReport.html VolumeReport.html
find logs -name 'log-*.txt' -mtime +30 -delete
```

The `TEM/[0-9]*/TEM/` part keeps the `Registered_TEM` channel out of the delete (see the table). Leave
{term}`VolumeData.xml` alone: it still lists the deleted images, and the next run sees they are missing and makes
them again. On an annotated volume, leave sections with locked filters alone
([Lock and no-delete pipelines](../reference/nornir-locks-and-no-delete.md)): a missing file unlocks what it belongs
to.

On the test volume these commands freed 20.3 MB of 247.3 MB (8%; the logs were new, so none went). Every path the
VikingXML files name was still on disk. A plain `TEMBuild` and `TEMAlign` afterwards both ended with exit code 0,
took 32 s and 38 s (25 s and 24 s with nothing deleted), and wrote the deleted folders again (248.3 MB with the new
runs' logs). Every `.mosaic` and `.stos` file was byte for byte the same as before. A new section imported, built and registered after the clean-up joined the volume as usual.

## 4. Check that Viking still has everything

Run the check from [Publish a volume folder to the web server](publish-a-volume-folder-to-the-web-server.md),
step 3, against the served copy. Nothing on this page's list is published, so it should still print
`0 problem(s)`.

(free-disk-space-large-savings)=
## Where the large savings are

These are outside the volume, or are copies inside it:

- **The raw capture.** The SerialEM `.tif` files are twice the size of the built volume
  ([Disk space and run time for a volume](../reference/volume-disk-space-and-run-time.md)). They are the original
  data, and a new import needs them; whether to archive them is the lab's decision, not a clean-up.
- **Exported stacks**, such as a finer registered stack
  ([Export the registered sections as an image stack](export-the-registered-sections-as-an-image-stack.md)): each
  halving of the downsample makes every image four times larger.
- **Copies inside the volume folder**: backups, copied filters, trial VikingXML files. They do not belong there
  ([Re-run a build after a change](re-run-a-build-after-a-change.md), Do not delete derived data); move them out.
- **Trial StosGroups** that the volume did not adopt: remove them with `RemoveStosGroup`
  ([Remove or re-run one transform or StosGroup](remove-or-re-run-a-transform-or-stosgroup.md)), not by hand.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `TEMBuild` stops in `MosaicReport` with `AttributeError: 'NoneType' object has no attribute 'FullPath'` | The `Registered_TEM` images were deleted and `TEMAlign` has not run since (Nornir 1.7.37; 1.7.38 and later go on). | Run `TEMAlign "$VOL"`, then `TEMBuild "$VOL"`. |
| The reports' thumbnails show, but clicking one opens a missing image | The `Images` folders were deleted and the reports were kept. | Delete the reports too, or run `TEMBuild` and `TEMAlign`. |
| Viking shows tissue blurred or missing at one zoom | A `Tileset` level was deleted. | Run `TEMBuild "$VOL"`; it makes the level again. |
| The space came back | A `TEMBuild` or `TEMAlign` ran: both make every missing working image and report again. | Expected. Delete again when the volume is finished. |
