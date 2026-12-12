---
page-kind: reference
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py at 29ceea6 (_raise_if_every_pose_ambiguous)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py (284f4c9: NoTilesToImportError, the exit-1 summary)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/serialem_utils.py (284f4c9: remove_spaces_from_dirname, GetPathsWithoutSpaces)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/mrc.py (BuildScriptSummary; _clean_if_crop_border_changed, f8be529; the locked-filter crop line in ToMosaic; 'Section <n> is in FlipList.txt: Stage Y is not inverted', 3f25721)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/mrc.py at release 1.7.41 (buildmanager 5443562: _clean_stage_if_invert_y_changed, 'Section <n>: rewriting Stage.mosaic because FlipList.txt now ...', InvertY on the Stage node, KeepPreviousStageMosaic)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at release 1.7.41 (buildmanager f2cdb3b: DetermineVolumeScale, _root_section_scale, _warn_scale_outliers with _SCALE_OUTLIER_FRACTION 0.01, _min_volume_scale fallback warnings)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/xcontainerelementwrapper.py ('Removing link to <path>: the folder no longer exists')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosmap.py (94fe263: AddToStosMap warns on a control in NonStosSectionNumbers; 543efc8: worded as a leaf section)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stos_brute_pairs.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosgroup_workers.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/stosgroupnode.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/stosmapnode.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/xresourceelementwrapper.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/reporting.py (CopyImage, ImgTagFromImageSetNode)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/assemble_tiles.py and exceptions.py (AssembleTileError; commit 490b5b7: an unreadable first tile is listed with the others), core/_core.py (commit 07b97ae: LoadImage raises '[Errno 21] Is a directory' for a folder)"
  - "nornir: nornir-buildmanager commits 8094279 and 6cf4616 (tile.py BuildTilePyramids: folder sources, e0a7715: an empty source is deleted as corrupt, '<source>: the source is missing, empty or not a valid image; deleted so a rerun can add it again', short first level, tiles below a remade tile rebuilt), 81cecad (block.py MissingMaskError hint), d3b9d25 (reporting.py ImgTagFromImageSetNode: an image set with no levels gives no cell; one whose files are gone gives the placeholder)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), 2026-12-07: the Assemble, BuildTilePyramids and ExportImages messages above provoked on a four-section copy of the Nornir tutorial capture; the MosaicReport placeholder line is from the code (a report with deleted Registered images ended with exit 0)"
---

# Nornir build log messages

Warnings and errors that Nornir writes to the build log, what each means for the images, and what to do. Messages
from the TEM scripts themselves (wrong folder, wrong `-start-at` name) are in
{ref}`Run the TEM scripts <tem-scripts-troubleshooting>`.

`<...>` stands for a path, section number or value that differs from run to run. A run can end with exit code 0 and
still have skipped work, so search the log for `ERROR`, `WARNING` and `Traceback`, not only its last line:

```bash
grep -nE 'ERROR|WARNING|Traceback' <log file>
```

## Import

| Message | Meaning | What to do |
|---|---|---|
| `<n> of <m> tiles named by the idoc are not on disk in <folder> and will be skipped: <files>` | The `.idoc` lists tiles that are not in the capture folder. The section is built without them; the mosaic may have a hole. | Copy the missing files in and import again, or accept the hole. A different upper/lower case in the extension also counts as missing on Linux. |
| `<n> tiles in <folder> have pixel data that does not decode (e.g. <file>: <error>); importing the section again without them` | Corrupt tile files. They are listed in `UndecodableTiles.json` in the import cache and left out. | Replace them from a backup if you have good copies, then import again. |
| `Renamed '<folder>' to '<new folder>' to remove spaces` | Import renames a capture folder whose own name has a space, once, before it reads any file in it, and imports from the new name. A space in a parent folder is left alone. | Nothing. |
| `NornirUserException: Cannot rename '<folder>' to remove spaces: '<new folder>' already exists. Rename or remove one of the two folders, then import again.` | The name without spaces is taken; neither folder was touched. | Rename or remove one of the two, then import again. |
| `Warning: could not rename '<folder>' to '<new folder>' to remove spaces (read-only source?); importing from '<folder>': <reason>` | The capture is read-only, or the rename failed. | Nothing: the import reads the folder where it is. |
| `NoTilesToImportError: None of the <n> tiles named by <idoc> are readable images in <folder>, so the section imports no tiles. Do the file name extensions match?`, then at the end `NornirUserException: <k> idocs imported no tiles: none of the tiles they name are readable on disk: <idocs>` and exit code 1 | None of the tiles an `.idoc` names is a readable image in its folder. The other sections are imported first; the run then fails naming these idocs. | Check the tile file names and extensions against the `.idoc` (upper or lower case counts on Linux), copy the tiles in, then import again. |
| `Tiles in Quantized: build with TEMBuild.`, `Tiles in Raw8: build with TEMBuildLegacy.` | The last lines of `ImportMRC`: one per filter it wrote, naming the script that builds it. | Run that script ([Import from DM4, MRC or a plain image folder](../how-to/import-from-dm4-mrc-or-a-plain-image-folder.md)). |
| `Section <n>: re-exporting the tiles and Stage.mosaic because the crop border changed from <a> to <b>` | `ImportMRC` ran with another `-CropTo` than the section's tiles were cut with. Its tiles and stage mosaic are written again, and everything built on them is out of date. | {term}`TEMBuild` (or `TEMBuildLegacy` for `Raw8`), then {term}`TEMAlign`. On an annotated volume, read [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md) first. |
| `Locked filter keeps tiles exported with a crop border of <a>, not <b>: <path>`, then `Section <n>: the locked filter keeps tiles exported with a crop border of <a>, not <b>` in the errors file | As above, but the section's filter is locked, so its tiles and stage mosaic stay as they were. | Nothing, if the section must keep its tiles; otherwise unlock the filter and import again. |
| `Section <n> is in FlipList.txt: Stage Y is not inverted` | `ImportMRC` places that section's tiles with the stage's Y axis as it is. | Nothing, if the section is meant to be in `FlipList.txt` ([Import from DM4, MRC or a plain image folder](../how-to/import-from-dm4-mrc-or-a-plain-image-folder.md)). |
| `Section <n>: rewriting Stage.mosaic because FlipList.txt now lists the section (stage Y not inverted)`, or `... now does not list the section (stage Y inverted)` | `FlipList.txt` changed since the section was imported. Its `Stage.mosaic` is written again to match, and everything built on it is out of date. Taking a section off the list gives back its original `Stage.mosaic`, byte for byte. A locked `Stage` is kept as it is. | `TEMBuild`, then `TEMAlign`. On an annotated volume, read [Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md) first. |
| `Removing link to <path>: the folder no longer exists (...)` | A folder that `VolumeData.xml` names (a filter, for example) was deleted; the entry is removed. | Nothing, if you deleted it. Otherwise restore it from a backup ([Back up and restore a section](../how-to/back-up-and-restore-a-section.md)). |

## Mosaic and assemble

| Message | Meaning | What to do |
|---|---|---|
| `<mosaic> has a negative origin (MinX <x>, MinY <y>); Assemble draws from (0, 0) and keeps only <p>% of the mosaic. ...` | Part of the section lies at negative coordinates and is cut off the assembled image. | Translate the mosaic to a zero origin before assembling (the message names the function). |
| `Replacing <image>: assembled from a crushed filter without crush metadata` (also `... from tiles of another quantization`, `... with other tile gains`) | An assembled image is out of date with its tiles and is rebuilt. | Nothing. |
| `Unable to read tile <path>: <reason>`, then `AssembleTileError: Assemble failed: <n> tile(s) could not be read or warped` listing each tile | Assemble could not read those tiles (the first tile of the mosaic included). It finishes the other tiles, then stops the run without saving or recording the image, so nothing is assembled with a hole. `<reason>` is the OS or decoder error, e.g. `image file is truncated`, `[Errno 13] Permission denied`, `[Errno 12] Cannot allocate memory`, `[Errno 21] Is a directory` (a folder in the tile's place). | Remove the damaged tile or folder and run the script again: it makes the tile again from the level above and assembles the image ([Repair a missing or damaged pyramid tile](../how-to/repair-a-missing-or-damaged-pyramid-tile.md)). For `Cannot allocate memory`, run fewer jobs at once instead. |
| `RuntimeError: BuildTilePyramids: <n> tile(s) of level <level> under <path> could not be built:` with one line per tile: `<source> -> <tile>: <reason>`, `<source>: the source is not a file (a directory)`, `<source>: the source is missing, empty or not a valid image; deleted so a rerun can add it again` | Tiles of a shrunk level could not be made, so the section stops instead of keeping a level with holes. A source proven damaged or empty (0 bytes) is deleted (`Suspected bad input file to pyramid, deleting the source image`); a source that could not be read is kept (`<source>: kept, could not be read to check it: <reason>`); a folder is never deleted (`... (the output is a directory)` when it is in an output tile's place). | Remove a folder in a tile's place, then run the script again: it makes a removed or deleted tile again, and the coarser tiles built from it ([Repair a missing or damaged pyramid tile](../how-to/repair-a-missing-or-damaged-pyramid-tile.md)). |
| `<level folder> has <n> of <m> tiles; building it from level <d>` (also `... and <k> entries that are not files`) | `BuildTilePyramids` found the first level it was asked for short, so it starts one level finer. | Nothing. |
| `MissingMaskError: No Assemble mask for <path> at downsample <d>: ...`, ending `Section <n> has no assembled mask at any level, so its Assemble did not finish: TEMBuild stops a section at Assemble when a tile cannot be read. Fix or remove the tile TEMBuild named for section <n>, re-run TEMBuild, then TEMAlign` | `TEMAlign` needs the section's assembled mask, and `TEMBuild` stopped before making it. | As the message says ([Repair a missing or damaged pyramid tile](../how-to/repair-a-missing-or-damaged-pyramid-tile.md)). |
| `Tileset level <d> is missing <n> of its tiles; rebuilding it: <path>` | A run was stopped while writing that level. | Nothing; it is rebuilt. |
| `Could not delete resource with locked flag set: <path>` | A stage wanted to replace a locked mosaic or filter and left it alone. | Expected for a hand-fixed or installed mosaic. To rebuild it, unlock it first (`SetMosaicLock -Locked 0` or `SetFilterLock -Locked 0`). |
| `Skipping compression of locked transform: <path>` | `Prune` or `Mosaic` left a locked mosaic byte for byte as it was. | Nothing. |

## Section registration

| Message | Meaning | What to do |
|---|---|---|
| `Sections dropped from registration: no channel matching <c> with a filter matching <f>: <sections>` | Those sections have no images of the filter registration reads, so they are left out of the chain. | Run `TEMBuild` so they get them. |
| `Requested center section <n> was invalid.  Using <m>` | The center section is a {term}`leaf section` (in `NonStosSectionNumbers`) or has no images. | Nothing, or choose another center. |
| `Requested center section <n> has changed from current value of <m>.  Replacing existing mappings.` | A new center: every pair of the chain is chosen again. | Expected only if you changed the center on purpose. |
| `StosBrute <pair>: ambiguous pose (weight <w> < 3.0); it may differ between runs or platforms, check it before trusting it` | The search found no clearly best rotation and shift for that pair. | Look at its overlay; fix it in [Pyre](../how-to/correct-a-registration-in-pyre.md) if wrong. |
| `StosBrute <group>: every one of the <n> pair(s) has an ambiguous pose (weight < 3), so the poses are likely wrong and later stages would refine from them:` then one line per pair `<pair>: angle <a> deg, weight <w>`, then `The .stos files are written. Place a Manual .stos for these pairs in <group folder>/Manual, or rerun AlignSections with other brute settings (-Method, -AngleRange, -Downsample).` The run exits non-zero. | Every pair the run chose registered below the weight threshold; the `.stos` files are written. Pairs without a recorded weight do not count until they are recomputed. | Look at the listed overlays; place a Manual `.stos` in the group's `Manual` folder ([Pyre](../how-to/correct-a-registration-in-pyre.md)), or rerun `AlignSections` with another `-Method`, `-AngleRange` or `-Downsample`. |
| `Manual override <file> is ignored: StosGroup <group> uses Manual/<name> for section pair <pair>` | A hand fix with the wrong file name. | Rename it to the name in the message. |
| `Manual override <file> for <m> -> <c> was NOT used: input group <group> has no <m> -> <c> transform ...` | A hand fix for a pair with no brute-force result to carry it, so the pair will be missing and `SliceToVolume` stops. | Register the pair (`StosBrutePair`) and refine again, as the message says. |
| `Refine output exists but is stale (<reason>): <path>` | The pair's input changed; it is refined again. | Nothing. |
| `<n> of <m> slices produced no refined transform in <group>. Those pairs were left out of the group; ...` | Refine failed for those pairs. | Read the errors above it; re-run the refine after fixing them. |
| `Mappings for control section <n> removed due to existence in NonStosSectionNumbers element` | Pairs to a leaf section were dropped. | Nothing ([Handle damaged and missing sections](../how-to/handle-damaged-and-missing-sections.md)). |
| `Control section <c> is in block <block>'s NonStosSectionNumbers (a leaf section that cannot be a control). The mapping <m> -> <c> is added to stos map <map>, but the next TEMAlign will remove it.` | `AddToStosMap` was given a leaf section as control. The pair is added, but does not last. | Choose another control, or take the section off the list first (`MarkSectionsUndamaged`) ([Edit a StosMap](../how-to/edit-a-stosmap.md)). |

## Volume

| Message | Meaning | What to do |
|---|---|---|
| `<m> -> <c> mapping does not have a .stos transform at <group>` | A pair in the chain has no registration, so that section and every section placed through it are missing from the volume. | Register the pair, then run `SliceToVolume` again. |
| `<section>: Could not find <c> -> <center> .stos transform (an earlier hop failed)` | Follows the message above for every section beyond the missing link. | Fix the first one. |
| `CreateVikingXML: volume Scale is root section <c>'s <x> nm/pixel (<channel>); <n> section(s) record a <channel> Scale more than 1% different, left as they are: <section>: <value> nm, ...` | The volume's scale is the pixel size of the StosMap's center (root) section. The sections listed record a pixel size more than 1% away from it. Their own scale in the VikingXML stays as recorded. | Check the sections listed: a wrong recorded size harms their registration ([Fix sections with the wrong pixel size](../how-to/fix-sections-with-the-wrong-pixel-size.md)). When every other section is listed, the root's own size is the wrong one: fix it (same page) before anyone measures in the volume. |
| `CreateVikingXML: no StosMap given, so the volume Scale has no root section; using the smallest Scale of any section and channel` | A VikingXML without registration, such as `Mosaic.VikingXML` from `TEMBuild`. Its scale is the smallest pixel size in the volume. | Nothing for `Mosaic.VikingXML`. Annotators use the VikingXML `TEMAlign` writes. |
| `CreateVikingXML: StosMap '<map>' has no CenterSection; ...`, `... center section <c> is not in block <block>; ...`, `CreateVikingXML: root section <c> of StosMap '<map>' has no Scale ...` or `... has different Scales on channels <a>, <b> and the StosGroups do not say which one was registered; using the smallest Scale of any section and channel` | The root section's pixel size could not be found, so the volume's scale is the smallest pixel size in the volume. | Check the StosMap ([Edit a StosMap](../how-to/edit-a-stosmap.md)) and the root section's `VolumeData.xml`, then check the scale in the VikingXML. |
| `... ORIENTATION_SIGN_FLIP` | Blending a section's transform toward a rigid fit flipped its orientation. | Look at that section in the volume. |
| `NornirUserException: ExportImages: section <n>, channel <channel>, filter <filter> has no downsample <d> image and it cannot be made from a finer one (assembled downsamples: <list>). Assemble that level first or export an assembled one. <path>` | `ExportImages` was asked for a level that filter was never assembled at. Exit 1. | Assemble that level first ([Export the registered sections as an image stack](../how-to/export-the-registered-sections-as-an-image-stack.md)), or export a listed downsample. |
| `Unable to find or generate image to be copied: <path>` | A filter matched by `-Filters` was never assembled (for example `Raw8`); it is skipped. | Nothing, or narrow `-Filters`. |
| `MosaicReport: image missing, showing a placeholder: <path>` | The image files of an assembled image the report shows were deleted (for example `rm TEM/<sec>/Registered_TEM/Leveled/Images/*/*.png`) while its entry in the volume's metadata stayed. The report shows a placeholder cell for it. When the whole `Images` folder was deleted, the entry goes too: the report has no cell for that image and logs no line. | Run `TEMAlign` (registered images) or `TEMBuild` (section images) to make it again. |

## GPU

Every stage runs on the GPU (CuPy) when the {term}`build appliance` has one, and on the CPU (NumPy) otherwise. The results
come from the same code; the CPU is slower. `NORNIR_COMPUTATIONAL_LIBRARY` chooses
([Run the TEM scripts](../how-to/run-the-tem-scripts.md), settings by environment variable).

| Message | Meaning | What to do |
|---|---|---|
| `StosBruteAll: -GpuWorkers <n> needs the CuPy backend; the active backend is NumPy, ...` | No GPU in use, so pairs register one at a time. | If the host has a GPU, see [Run the build appliance](../how-to/run-the-build-appliance.md), troubleshooting. |
| `StosBruteAll: <n> GPU workers exceed the <m> the GPU's free memory fits ...` | Too many workers for the GPU's memory. | Lower `-GpuWorkers`, or leave it at 0 (automatic). |
| `StosBrute pair <pair>: GPU out of memory (...); returning cached GPU memory and retrying in <s> s` | Another job holds GPU memory. | Nothing; it retries three times, then (on GPU workers) queues the pair again before falling back to the CPU. |
| `StosBrute pair <pair>: GPU out of memory; queued again (<k> of 6, then NumPy)` | After the three retries the pair went to the back of the queue on the least busy GPU worker; the other pairs carry on. Nothing is lost. | Nothing, unless many pairs repeat it: find what holds the GPU. See [Run brute-force registration on GPU workers](../how-to/run-brute-force-registration-on-gpu-workers.md), step 4. |
| `StosBrute pair <pair>: GPU still out of memory after <n> retries (...); registering it on NumPy` | That pair ran on the CPU: on GPU workers, only after it was queued again six times. | Nothing; check what else uses the GPU if it happens often. |
| `Section <n>: GPU still out of memory after the strip retries (...); assembling the section's remaining tiles on NumPy ...` | As above, for Assemble. | As above. |
| `STOS group workers capped to 1 with CuPy backend (requested <n>); ...` | One GPU runs one refine worker. | Nothing. |

## Any stage

| Message | Meaning | What to do |
|---|---|---|
| `Select matched nothing; skipping the rest of this step. Pipeline <p>, step <s>, ...` | The stage found nothing to work on in the volume: a wrong `-Channels`/`-Filters` pattern, or an earlier stage has not run. | Check the names in the message against the volume; run the earlier stage. |
| `Select <variable> matched nothing in any section: XPath <xpath>. Existing <tag>: <names>. Check the filter or transform name this pipeline was given.` | A selection that may miss in some sections missed in all of them, so the pipeline did nothing; it stops with a non-zero exit. Example: `TEMBuildLegacy` on a volume with no `Raw8` tiles. | Use the script or filter that matches the names listed ([Import from DM4, MRC or a plain image folder](../how-to/import-from-dm4-mrc-or-a-plain-image-folder.md), step 4). |
| `Stage implementation not found: <module>.<function>` | `Pipelines.xml` names a stage function that the installed Nornir does not have. | A Nornir bug or a mismatched install: report it with the message. |
| `StageTimings.json at <path> is unusable (<reason>); kept as <path>.unreadable-<time>, starting a fresh timing log` | A run was killed while writing its timing log. | Nothing. The old file is kept under the name in the message. |
| `Could not read StageTimings.json at <path> (<error>); this run's timings are not recorded` | The share would not let the run read the timing log. | Nothing is overwritten; this run's record is not added. |
| `write lock <path> still held by another writer after <n> s` (`WriteLockTimeout`), or `BlockingIOError` on a CIFS share | Two pipelines on one volume. The first message names the volume's `VolumeData.db.lock` file: another process held the SQLite write lock for longer than the wait. On a build it is logged as a warning, the XML save has succeeded, and the SQLite copy is refreshed the next time the container loads. `BlockingIOError` is the CIFS form of the same collision and a run can still exit 0 after it. | Find the other run and let it finish; run one pipeline per volume at a time ({ref}`Run the TEM scripts <tem-scripts-troubleshooting>`). Check that nothing was lost before you rely on the result. |
