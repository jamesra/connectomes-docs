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
  - "nornir:nornir-buildmanager/scripts/_nornir_tem_common.sh"
  - "nornir:nornir-buildmanager 3b18a67 scripts/CMPBuild.sh, CMPAlign.sh, CMPIntoTEMAlign.sh (same header and global options as TEMAlign.sh)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/build.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/shared.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/source_staging.py"
  - "nornir:nornir-docker/prod/Dockerfile"
---

# Run the TEM scripts

Run `TEMImport`, `TEMBuild` and `TEMAlign`, the scripts that build a TEM volume: their arguments, how to run part
of one, and what to do when one stops.

The order of the work is [Build a volume](build-a-volume.md). The stages and flags each script passes are reference
on the Nornir site: [TEM build scripts](https://nornir.github.io/guides/tem_scripts.html).

Each script is one `nornir-build` process. Its stages are joined by `--then`, run in order, and the run stops at the
first failure. Progress goes to the [build dashboard](watch-builds-on-the-dashboard.md).

| Script | Arguments | Does |
|---|---|---|
| `TEMImport` | capture folder, volume folder | Imports SerialEM `.idoc` tile sets (`ImportIDoc`). |
| `TEMBuild` | volume folder | Builds the mosaics of crushed sections (runs `TEMBuildQuantized`). |
| `TEMBuildLegacy` | volume folder | Builds the mosaics of legacy (`Raw8`) sections. |
| `TEMBuild-import` | capture folder, volume folder | `TEMImport`, then `TEMBuild`. |
| `TEMAlign` | volume folder | Registers the sections and builds the volume. |

The light-microscopy scripts `CMPBuild`, `CMPAlign` and `CMPIntoTEMAlign` sit next to them and take the same global
options: [Build light-microscopy (CMP) channels and register them into a TEM volume](build-cmp-channels-and-register-them-into-a-tem-volume.md).

## 1. Run a script

In the build appliance shell ([Run the build appliance](run-the-build-appliance.md), step 3), inside `tmux`:

```bash
TEMAlign /storage4/Volumes/MyVolume
```

The scripts are on the `PATH` without `.sh`. Left out, a folder is asked for at a prompt. The script prints the
volume folder, the Python it uses, the compute library (`cupy` when a GPU is usable, else `numpy`) and the options,
then starts.

Outside the appliance, the same scripts are `nornir-buildmanager/scripts/<name>.sh` in a Nornir checkout. On Windows the
`.cmd` versions run the same stages and flags, one `nornir-build` call per stage (no `-start-at` or `-stop-after`):
`TEMBuild.cmd` (calls `TEMBuildQuantized.cmd`, so it builds crushed sections and skips `Raw8` ones, as `TEMBuild.sh`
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

Sections imported with `-NoCrush`, and volumes imported before crushing, keep contrast-stretched tiles in `Raw8`.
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
to `ImportIDoc`:

```bash
TEMImport /storage4/Captures/MyVolume /storage4/Volumes/MyVolume -NoCrush -CameraBpp 14 -Sections 1-10
```

`TEMBuild-import` takes no import options (its extra arguments go to `TEMBuild`); run `TEMImport` first, then
`TEMBuild`.

| Option | Default | Use |
|---|---|---|
| `-Sections 1,3,5-7` | all | Import only these sections. |
| `-CrushK` | 2.5 | Crush step in noise sigmas; larger gives smaller files and coarser steps. |
| `-NoCrush` | off | Store contrast-stretched 8-bit tiles in `Raw8` instead (then use `TEMBuildLegacy`). |
| `-CameraBpp 14` | none | The camera's real bit depth; only with `-NoCrush`. |

Changing `-CrushK` or turning crushing off rebuilds the affected filter and everything built from it. Every
`ImportIDoc` and `ImportMRC` option, and the crush format, are in the
[TEM build scripts reference](https://nornir.github.io/guides/tem_scripts.html) (Nornir site).

A source folder you cannot write to imports fine: nothing is cached and the log says `Could not cache ... [Errno 30]`.
To keep the caches elsewhere, see [Keep import caches off an archived capture](keep-import-caches-off-an-archived-capture.md).

## Settings by environment variable

| Variable | Default | Effect |
|---|---|---|
| `NORNIR_COMPUTATIONAL_LIBRARY` | `cupy` with a usable GPU, else `numpy` | Compute library for every stage. |
| `NORNIR_PIXEL_SPACING_OVERRIDES` | unset | `TEMAlign` only: a file of corrected pixel sizes per section, passed to `AlignSections -PixelSpacingOverrides` (used only for the brute force's scale estimate). |
| `NORNIR_MQTT_HOST`, `NORNIR_MQTT_PORT` | `host.docker.internal`, `1883` | Where progress is sent; leave unset in the appliance. |
| `NORNIR_BUILD_PYTHON` | `python3`, then `python` | The Python that runs `nornir-build`. |

(tem-scripts-troubleshooting)=

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `error: volume folder does not exist: <path>` | Typo, or the share is not mounted. | Check the path; `findmnt -t cifs` ([Run the build appliance](run-the-build-appliance.md)). |
| `error: import folder does not exist: <path>` | As above, for the capture folder. | As above. |
| `-start-at RefineSectionAlignment: RefineSectionAlignment occurs 2 times in the chain; use one of RefineSectionAlignment#1 (step 5), RefineSectionAlignment#2 (step 8)` | The name occurs twice. | Use one of the listed choices. |
| `-start-at <name>: no pipeline named "<name>" in the chain (1=CreateBlobFilter, ...)` | Not a step of this script. | Pick a name or number from the list. |
| `-stop-after <a> (step n) comes before -start-at <b> (step m)` | The range is backwards. | Swap them. |
| `-CameraBpp 14 is not allowed with crush imports; it is only valid with -NoCrush. ...` | `-CameraBpp` without `-NoCrush`. | Leave `-CameraBpp` out, or add `-NoCrush`. |
| `Read-only file system` | The volume's share was offline when the appliance started. | [Run the build appliance](run-the-build-appliance.md), troubleshooting. |
| `BlockingIOError` | Two pipelines ran on one volume at once. | Run one script per volume at a time. |
| `Image: nornir:prod (GPU=False)` and a slow build on a GPU host | The appliance started without the GPU. | [Run the build appliance](run-the-build-appliance.md), troubleshooting. |

## Less common

- **Keep files that a stage would delete:** the global option `-no-delete` logs what would be removed instead.
- **One stage on its own:** `nornir-build <Pipeline> <volume> <options>`; `nornir-build <Pipeline> --help` lists its
  options, and [Pipelines](https://nornir.github.io/pipelines.html) groups them (Nornir site).
- **MRC imports** stage the next two MRC files on local disk while one exports: `NORNIR_IMPORT_STAGE_DIR` sets the
  folder (default `nornir_import_stage` in the temp folder), and `NORNIR_IMPORT_STAGE=0` turns it off.
