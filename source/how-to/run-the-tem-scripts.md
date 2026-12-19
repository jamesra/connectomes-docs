---
page-kind: how-to
sources:
  - "nornir:docs/guides/tem_scripts.rst"
  - "nornir:nornir-buildmanager/scripts/TEMImport.sh"
  - "nornir:nornir-buildmanager/scripts/TEMBuild.sh"
  - "nornir:nornir-buildmanager/scripts/TEMBuild-import.sh"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh"
  - "nornir:nornir-buildmanager/scripts/TEMBuildLegacy.sh"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.cmd"
  - "nornir:nornir-buildmanager/scripts/TEMBuild.cmd"
  - "nornir:nornir-buildmanager/scripts/_nornir_tem_common.sh at 048452d (-h/--help usage, -computational-library alias)"
  - "nornir:nornir-buildmanager 3b18a67 scripts/CMPBuild.sh, CMPAlign.sh, CMPIntoTEMAlign.sh (same header and global options as TEMAlign.sh)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/build.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/shared.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/source_staging.py"
  - "nornir:nornir-docker/prod/Dockerfile (scripts installed in /root/scripts without .sh, with _nornir_tem_common.sh beside them)"
  - "nornir:nornir-buildmanager 543efc8 scripts/TEMBuildQuantized.sh 48, 70-76; TEMBuildLegacy.sh 56-60; TEMAlign.sh 47-48, 59-60, 70-71 (channel TEM, filters, DefaultThreshold, PixelSpacingOverrides); _nornir_tem_common.sh tem_script"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py, mrc.py (channel TEM), dm4.py (channel SEM)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (CrushK on ImportIDoc and ImportMRC; CropTo on ImportMRC only)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py _RaiseIfAnyRequiredSelectNeverMatched"
  - "James, q001071 (2026-12-07): the TEM scripts are templates, a guide; each capture platform needs its own tweaks"
  - "nornir:nornir-buildmanager a9e824c (release 1.7.42) scripts/TEMImport.sh, TEMBuild-import.sh (<volume> <capture>, James q001254), _nornir_tem_common.sh is_capture_dir, export_nornir_tem_env (NORNIR_MQTT_ENABLE default 1)"
  - "nornir:nornir-buildmanager d00cdc4 (release 1.7.43) scripts/_nornir_tem_common.sh volume_then_capture (swaps and prints the 'order is deprecated' note only when the first folder holds .idoc/.mrc files, the second does not, and the first has no VolumeData.xml; a VolumeData.xml in the capture does not swap a correct call)"
  - "nornir:nornir-shared/nornir_shared/mqtt_config.py (MQTT_ENABLE: 0, false, no turn it off), mqtt_transport.py (_initialize_mqtt: a failed connect is logged at INFO and the run goes on)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.43, 2026-12-08, CPU, MQTT off, on fresh copies of nornir-testdata PlatformRaw/IDOC/RC2_4Square: sections 695 and 696 with the capture's VolumeData.xml at its top, TEMImport <volume> <capture> exit 0, no note; section 695 without it, TEMImport <capture> <volume> printed the note and imported (exit 0); <capture> <volume> with the VolumeData.xml: 'error: import folder does not exist: <volume>' (exit 1)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.42, 2026-12-08: NORNIR_MQTT_HOST=nohost.invalid: ListStosMap exit 0, nothing on the console"
---

# Run the TEM scripts

Run `TEMImport`, `TEMBuild` and `TEMAlign`, the scripts that build a TEM volume: their arguments, how to run part
of one, and what to do when one stops.

The order of the work is [Build a volume](build-a-volume.md). The stages and flags each script passes are reference
on the Nornir site: [TEM build scripts](https://nornir.github.io/guides/tem_scripts.html).

Each script is one `nornir-build` process. Its stages are joined by `--then`, run in order, and the run stops at the
first failure. Progress goes to the [build dashboard](watch-builds-on-the-dashboard.md).

The scripts are templates, set up for SerialEM TEM captures (channel `TEM`). Each capture platform needs its own
tweaks: copy the script and edit the copy ({ref}`tem-scripts-adapt`).

| Script | Arguments | Does |
|---|---|---|
| `TEMImport` | volume folder, capture folder | Imports SerialEM `.idoc` tile sets (`ImportIDoc`). |
| `TEMBuild` | volume folder | Builds the mosaics of quantized sections (runs `TEMBuildQuantized`). |
| `TEMBuildLegacy` | volume folder | Builds the mosaics of legacy (`Raw8`) sections. |
| `TEMBuild-import` | volume folder, capture folder | `TEMImport`, then `TEMBuild`. |
| `TEMAlign` | volume folder | Registers the sections and builds the volume. |

The volume folder comes first, as for `nornir-build`.

The light-microscopy scripts `CMPBuild`, `CMPAlign` and `CMPIntoTEMAlign` sit next to them and take the same global
options: [Build light-microscopy (CMP) channels and register them into a TEM volume](build-cmp-channels-and-register-them-into-a-tem-volume.md).

## 1. Run a script

In the {term}`build appliance` shell ([Run the build appliance](run-the-build-appliance.md), step 3), inside `tmux`:

```bash
TEMAlign /storage4/Volumes/MyVolume
```

The scripts are on the `PATH` without `.sh`. Left out, a folder is asked for at a prompt. The script prints the
volume folder, the Python it uses, the compute library (`cupy` when a GPU is usable, else `numpy`) and the options,
then starts.

Outside the appliance, the same scripts are `nornir-buildmanager/scripts/<name>.sh` in a Nornir checkout. On Windows the
`.cmd` versions run the same stages and flags, one `nornir-build` call per stage (no `-start-at` or `-stop-after`):
`TEMBuild.cmd` (calls `TEMBuildQuantized.cmd`, so it builds quantized sections and skips `Raw8` ones, as `TEMBuild.sh`
does), `TEMBuildLegacy.cmd` for `Raw8` sections, and `TEMAlign.cmd`.

## 2. Run part of a script

Arguments after the folders are passed to `nornir-build` as global options. `-start-at` and `-stop-after` choose
the steps of the chain to run:

```bash
TEMAlign /storage4/Volumes/MyVolume -stop-after RefineSectionAlignment#2
TEMAlign /storage4/Volumes/MyVolume -start-at SliceToVolume
TEMBuild /storage4/Volumes/MyVolume -start-at Mosaic
```

A step is named by:

- its pipeline name, when the name occurs once in the script (names ignore case);
- `Name#k`, the k-th time `Name` occurs. In `TEMAlign`, `AssembleStosOverlays`, `RefineSectionAlignment` and
  `CreateVikingXML` occur twice;
- its 1-based number, the `k` in `Name (k/N)` on the dashboard and in the run header.

Every step is still checked before anything runs, so a typo in a skipped step fails at once. Skipped steps are logged
(`Skipping 1/17 CreateBlobFilter (start-at 2)`) and shown on the dashboard as skipped.

## 3. Run it again after a fix

Re-run the same script. Results whose inputs have not changed are reused by checksum; only what a fix changed is
recomputed. After a hand-fixed section pair, re-run from the step that reads it:
[Correct a registration in Pyre](correct-a-registration-in-pyre.md), step 6.

(tem-legacy-sections)=

## Legacy sections

Sections imported with `-NoCrush`, and volumes imported before quantizing, keep contrast-stretched tiles in `Raw8`.
`TEMBuild` skips them; build them with:

```bash
TEMBuildLegacy /storage4/Volumes/MyVolume
```

A volume with both kinds needs both scripts. Never run both on a section that holds both filters (imported twice):
each writes `Leveled`, so the section ends up with images from both imports. Remove one import first. `TEMAlign` is
the same for both kinds.

## Import options

`TEMImport` sends its own `nornir-build` options (`-debug`, `-verbose`, `-lowpriority`/`-lp`, `-no-delete`,
`-computational_library`, `-start-at`, `-stop-after`) to `nornir-build`, and every other option after the two folders
to `ImportIDoc`. `-computational-library` works as well as `-computational_library` in the scripts; `nornir-build`
itself takes only the underscore spelling.

`-h` or `--help` prints the script's usage and exits without running anything. For `nornir-build`'s own options run
`nornir-build --help`; for one stage's, `nornir-build help <Pipeline>`. The Windows `.cmd` scripts take no options.

An import with options:

```bash
TEMImport /storage4/Volumes/MyVolume /storage4/Captures/MyVolume -NoCrush -CameraBpp 14 -Sections 1-10
```

`TEMBuild-import` takes no import options (its extra arguments go to `TEMBuild`); run `TEMImport` first, then
`TEMBuild`.

| Option | Default | Use |
|---|---|---|
| `-Sections 1,3,5-7` | all | Import only these sections. |
| `-CrushK` | 2.5 | Quantization step in noise sigmas; larger gives smaller files and coarser steps. |
| `-NoCrush` | off | Store contrast-stretched 8-bit tiles in `Raw8` instead (then use `TEMBuildLegacy`). |
| `-CameraBpp 14` | none | The camera's real bit depth; only with `-NoCrush`. |

Changing `-CrushK` or turning quantizing off rebuilds the affected filter and everything built from it. Every
`ImportIDoc` and `ImportMRC` option, and the quantization format, are in the
[TEM build scripts reference](https://nornir.github.io/guides/tem_scripts.html) (Nornir site).

A source folder you cannot write to imports fine: nothing is cached and the log says `Could not cache ... [Errno 30]`.
To keep the caches elsewhere, see [Keep import caches off an archived capture](keep-import-caches-off-an-archived-capture.md).

## Settings by environment variable

| Variable | Default | Effect |
|---|---|---|
| `NORNIR_COMPUTATIONAL_LIBRARY` | `cupy` with a usable GPU, else `numpy` | Compute library for every stage. |
| `NORNIR_PIXEL_SPACING_OVERRIDES` | unset | `TEMAlign` only: a file of corrected pixel sizes per section, passed to `AlignSections -PixelSpacingOverrides` (used only for the brute force's scale estimate). |
| `NORNIR_MQTT_HOST`, `NORNIR_MQTT_PORT` | `host.docker.internal`, `1883` | Where progress is sent; leave unset in the appliance. |
| `NORNIR_MQTT_ENABLE` | `1` | `0` sends no progress at all, e.g. for a test run you want off the [build dashboard](watch-builds-on-the-dashboard.md). A broker that cannot be reached does not stop a run either; the run carries on without progress. |
| `NORNIR_BUILD_PYTHON` | `python3`, then `python` | The Python that runs `nornir-build`. |

(tem-scripts-adapt)=

## Adapt a script to your capture platform

The scripts are a guide, written for one platform: SerialEM `.idoc` and {term}`MRC` captures, whose import puts every
section in channel `TEM`. Another microscope, camera or file format needs its own copy with its own settings. Edit
a copy, never the scripts in the appliance: those come from the image and are replaced when it is updated.

1. Copy the script and its helper file to a folder on the volume share. Each script reads
   `_nornir_tem_common.sh` from its own folder (`TEMBuildQuantized.sh` line 48), so copy both:

   ```bash
   mkdir -p /storage4/Scripts/MyScope
   cp /root/scripts/TEMBuildLegacy /root/scripts/_nornir_tem_common.sh /storage4/Scripts/MyScope/
   ```

   Copy the script that holds the stages: `TEMBuildQuantized` (quantized sections) or `TEMBuildLegacy` (`Raw8`), and
   `TEMAlign`. `TEMBuild` only calls `TEMBuildQuantized`. In a Nornir checkout the same files are
   `nornir-buildmanager/scripts/*.sh`.
2. Edit the stage lines of the copy (the lines after `exec`). What usually changes:

   | Setting | In the scripts | Change it when |
   |---|---|---|
   | `-Channels TEM` | Build scripts: every stage. `TEMAlign.sh` 59-60. | Your import names another channel: DM4 imports into channel `SEM`, plain images into the channel in their file name ([Import from DM4, MRC or a plain image folder](import-from-dm4-mrc-or-a-plain-image-folder.md)). The later `TEMAlign` stages select `'(?!Registered)'` and need no change. |
   | Filter names | `Quantized`; Legacy: `Raw8`, then `Leveled` | Your import writes another filter, e.g. `Raw16` from DM4: change `-InputFilter` and `-Filters`. |
   | Prune threshold | `400` quantized, `10.0` `Raw8` | Your tiles score on another scale: change `Prune -DefaultThreshold` ([Choose DefaultThreshold from the prune scores of quantized tiles](choose-defaultthreshold-from-the-prune-scores-of-crushed-tiles.md)). |
   | Pixel size | `TEMAlign.sh` 47-48 | Some sections have the wrong pixel size: [Fix sections with the wrong pixel size](fix-sections-with-the-wrong-pixel-size.md). Set `NORNIR_PIXEL_SPACING_OVERRIDES`, or write `-PixelSpacingOverrides <file>` on the `AlignSections` line of your copy. This corrects only the registration; the volume's scale is the root section's recorded size, fixed at import. |

   Import settings belong to the import, not the build: `-CrushK` and `-NoCrush` (`ImportIDoc`, `ImportMRC`), and
   `-CropTo` (`ImportMRC` only) go on the import command
   ([Choose CrushK and CropTo for a new microscope](choose-crushk-and-cropto-for-a-new-microscope.md)).
   `TEMImport` imports `.idoc` captures only. For MRC, the `nornir-build ImportMRC` command
   ([Import from DM4, MRC or a plain image folder](import-from-dm4-mrc-or-a-plain-image-folder.md)) is the
   template; to keep the wrapper, copy `TEMImport` and replace `ImportIDoc` with `ImportMRC`.
3. Run your copy with `bash`, in the appliance shell inside `tmux`. It takes the same arguments and options as the
   original:

   ```bash
   bash /storage4/Scripts/MyScope/TEMBuildLegacy /storage4/Volumes/MyVolume
   ```

4. Check the first sections on the [build dashboard](watch-builds-on-the-dashboard.md) and in the {term}`mosaic report`
   ([Read the mosaic report](read-the-mosaic-report.md)) before building the whole volume.

A stage whose filter or transform name matches no section stops with `Select <name> matched nothing in any
section: XPath ...`, followed by the names that exist (`Existing Filter: Raw16`). Check the channel and filter names
in your copy against the import.

(tem-scripts-troubleshooting)=

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `error: volume folder does not exist: <path>` | Typo, or the share is not mounted. | Check the path; `findmnt -t cifs` ([Run the build appliance](run-the-build-appliance.md)). |
| `error: import folder does not exist: <path>` | As above, for the capture folder; or the folders are in the order capture, volume. | As above; put the volume folder first. |
| `note: <capture> <volume> order is deprecated; use <volume> <capture> (as nornir-build). Using volume <second>, capture <first>.` | The first folder holds `.idoc` or `.mrc` files (within two folder levels) and the second does not, so the script takes the two as capture, then volume, and runs. | Put the volume folder first next time. |
| `$'\r': command not found` as soon as your copy of a script starts | The copy was edited or saved on Windows, which wrote CRLF line endings. | Strip them from your copy: `sed -i 's/\r$//' <copy>`, and from your copy of `_nornir_tem_common.sh` beside it. Set your editor to LF line endings for these files. |
| `-start-at RefineSectionAlignment: RefineSectionAlignment occurs 2 times in the chain; use one of RefineSectionAlignment#1 (step 5), RefineSectionAlignment#2 (step 8)` | The name occurs twice. | Use one of the listed choices. |
| `-start-at <name>: no pipeline named "<name>" in the chain (1=CreateBlobFilter, ...)` | Not a step of this script. | Pick a name or number from the list. |
| `-stop-after <a> (step n) comes before -start-at <b> (step m)` | The range is backwards. | Swap them. |
| `-CameraBpp 14 is not allowed with crush imports; it is only valid with -NoCrush. Crushed codes come from the measured noise and the raw counts, so a camera bit depth is unnecessary when crushing.` | `-CameraBpp` without `-NoCrush`; quantizing never uses it. | Leave `-CameraBpp` out, or add `-NoCrush`. |
| `Read-only file system` | The volume's share was offline when the appliance started. | [Run the build appliance](run-the-build-appliance.md), troubleshooting. |
| `write lock <path> still held by another writer after <n> s` (`WriteLockTimeout`), or `BlockingIOError` on a CIFS share | Two pipelines ran on one volume at once. | Run one script per volume at a time ([Nornir build messages](../reference/nornir-build-messages.md)). |
| `Image: nornir:prod (GPU=False)` and a slow build on a GPU host | The appliance started without the GPU. | [Run the build appliance](run-the-build-appliance.md), troubleshooting. |

## Less common

- **Keep files that a stage would delete:** the global option `-no-delete` logs what would be removed instead.
- **One stage on its own:** `nornir-build <Pipeline> <volume> <options>`; `nornir-build <Pipeline> --help` lists its
  options, and [Pipelines](https://nornir.github.io/pipelines.html) groups them (Nornir site).
- **MRC imports** stage the next two MRC files on local disk while one exports: `NORNIR_IMPORT_STAGE_DIR` sets the
  folder (default `nornir_import_stage` in the temp folder), and `NORNIR_IMPORT_STAGE=0` turns it off.
