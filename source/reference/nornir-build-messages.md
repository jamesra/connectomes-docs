---
page-kind: reference
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stos_brute_pairs.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosgroup_workers.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/stosgroupnode.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/stosmapnode.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/xresourceelementwrapper.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/reporting.py (CopyImage, ImgTagFromImageSetNode)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/assemble_tiles.py and exceptions.py (AssembleTileError)"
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

## Mosaic and assemble

| Message | Meaning | What to do |
|---|---|---|
| `<mosaic> has a negative origin (MinX <x>, MinY <y>); Assemble draws from (0, 0) and keeps only <p>% of the mosaic. ...` | Part of the section lies at negative coordinates and is cut off the assembled image. | Translate the mosaic to a zero origin before assembling (the message names the function). |
| `Replacing <image>: assembled from a crushed filter without crush metadata` (also `... from tiles of another quantization`, `... with other tile gains`) | An assembled image is out of date with its tiles and is rebuilt. | Nothing. |
| `Unable to read tile <path>: <reason>`, then `AssembleTileError: Assemble failed: <n> tile(s) could not be read or warped` listing each tile (Nornir 1.7.38 and later) | Assemble could not read those tiles. It finishes the other tiles, then stops the run without saving or recording the image, so nothing is assembled with a hole. `<reason>` is the OS or decoder error, e.g. `image file is truncated`, `[Errno 13] Permission denied`, `[Errno 12] Cannot allocate memory`. Before 1.7.38 the line was `Tile does not exist <path>`, the tile was left out and the run exited 0. | Replace or rebuild the tile, or run fewer jobs at once for `Cannot allocate memory`, then run the script again; it assembles the image again. |
| `RuntimeError: BuildTilePyramids: <n> tile(s) of level <level> under <path> could not be built:` with one `<source> -> <tile>: <reason>` line each (1.7.38 and later) | Tiles of a shrunk level could not be made, so the section stops instead of keeping a level with holes. A source proven damaged is deleted (`Suspected bad input file to pyramid, deleting the source image`); a source that could not be read is kept (`<source>: kept, could not be read to check it: <reason>`). | Fix the cause and run the script again ([Which error lines are expected](../how-to/read-the-errors-file-which-error-lines-are-expected.md), troubleshooting). |
| `Tileset level <d> is missing <n> of its tiles; rebuilding it: <path>` | A run was stopped while writing that level. | Nothing; it is rebuilt. |
| `Could not delete resource with locked flag set: <path>` | A stage wanted to replace a locked mosaic or filter and left it alone. | Expected for a hand-fixed or installed mosaic. To rebuild it, unlock it first (`SetMosaicLock -Locked 0` or `SetFilterLock -Locked 0`). |
| `Skipping compression of locked transform: <path>` (Nornir 1.7.34 and later) | `Prune` or `Mosaic` left a locked mosaic byte for byte as it was. Before 1.7.34 they rewrote it ([Adopt an old Viking volume](../how-to/adopt-an-old-viking-volume.md)). | Nothing. |

## Section registration

| Message | Meaning | What to do |
|---|---|---|
| `Sections dropped from registration: no channel matching <c> with a filter matching <f>: <sections>` | Those sections have no images of the filter registration reads, so they are left out of the chain. | Run `TEMBuild` so they get them. |
| `Requested center section <n> was invalid.  Using <m>` | The center section is marked damaged or has no images. | Nothing, or choose another center. |
| `Requested center section <n> has changed from current value of <m>.  Replacing existing mappings.` | A new center: every pair of the chain is chosen again. | Expected only if you changed the center on purpose. |
| `StosBrute <pair>: ambiguous pose (weight <w> < 3.0); it may differ between runs or platforms, check it before trusting it` | The search found no clearly best rotation and shift for that pair. | Look at its overlay; fix it in [Pyre](../how-to/correct-a-registration-in-pyre.md) if wrong. |
| `Manual override <file> is ignored: StosGroup <group> uses Manual/<name> for section pair <pair>` | A hand fix with the wrong file name. | Rename it to the name in the message. |
| `Manual override <file> for <m> -> <c> was NOT used: input group <group> has no <m> -> <c> transform ...` | A hand fix for a pair with no brute-force result to carry it, so the pair will be missing and `SliceToVolume` stops. | Register the pair (`StosBrutePair`) and refine again, as the message says. |
| `Refine output exists but is stale (<reason>): <path>` | The pair's input changed; it is refined again. | Nothing. |
| `<n> of <m> slices produced no refined transform in <group>. Those pairs were left out of the group; ...` | Refine failed for those pairs. | Read the errors above it; re-run the refine after fixing them. |
| `Mappings for control section <n> removed due to existence in NonStosSectionNumbers element` | Pairs to a section marked damaged were dropped. | Nothing ([Handle damaged sections](../how-to/handle-damaged-and-missing-sections.md)). |

## Volume

| Message | Meaning | What to do |
|---|---|---|
| `<m> -> <c> mapping does not have a .stos transform at <group>` | A pair in the chain has no registration, so that section and every section placed through it are missing from the volume. | Register the pair, then run `SliceToVolume` again. |
| `<section>: Could not find <c> -> <center> .stos transform (an earlier hop failed)` | Follows the message above for every section beyond the missing link. | Fix the first one. |
| `... ORIENTATION_SIGN_FLIP` | Blending a section's transform toward a rigid fit flipped its orientation. | Look at that section in the volume. |
| `NornirUserException: ExportImages: section <n>, channel <channel>, filter <filter> has no downsample <d> image and it cannot be made from a finer one (assembled downsamples: <list>). Assemble that level first or export an assembled one. <path>` (Nornir 1.7.38 and later) | `ExportImages` was asked for a level that filter was never assembled at. Exit 1. Before 1.7.38 it only warned (`Unable to find or generate image to be copied`) and exported nothing. | Assemble that level first ([Export the registered sections as an image stack](../how-to/export-the-registered-sections-as-an-image-stack.md)), or export a listed downsample. |
| `Unable to find or generate image to be copied: <path>` (1.7.38 and later) | A filter matched by `-Filters` was never assembled (for example `Raw8`); it is skipped. | Nothing, or narrow `-Filters`. |
| `MosaicReport: image missing, showing a placeholder: <path>` (1.7.38 and later) | An assembled image the report shows was deleted. The report is written without it. Before 1.7.38 the report stopped with `AttributeError: 'NoneType' object has no attribute 'FullPath'`. | Run `TEMAlign` (registered images) or `TEMBuild` (section images) to make it again. |

## GPU

Every stage runs on the GPU (CuPy) when the build appliance has one, and on the CPU (NumPy) otherwise. The results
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
| `Stage implementation not found: <module>.<function>` (Nornir 1.7.34 and later; before 1.7.34 a `TypeError: can only concatenate str (not "bytes") to str` hides it) | `Pipelines.xml` names a stage function that the installed Nornir does not have. | A Nornir bug or a mismatched install: report it with the message. |
| `Ignoring unreadable StageTimings.json at <path> (...); starting a fresh timing log` | A run was killed while writing its timing log. | Nothing. |
| `BlockingIOError` | Two pipelines on one volume. | Run one at a time ({ref}`Run the TEM scripts <tem-scripts-troubleshooting>`). |
