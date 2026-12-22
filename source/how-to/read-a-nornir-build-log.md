---
page-kind: how-to
sources:
  - nornir:nornir-shared/nornir_shared/misc.py (SetupLogging, GetUnifiedSessionPaths, StartMultiprocessLoggingListener, LOG_FORMAT)
  - nornir:nornir-shared/nornir_shared/prettyoutput.py (Log writes to the root logger)
  - nornir:nornir-buildmanager/nornir_buildmanager/build.py (InitLogging, -debug, -verbose, _AppendTimingOutput)
  - "nornir:nornir-shared b0a1295 (release 1.7.42) misc.py _log_startup_command_line (Command line always INFO; without INFO enabled handed to the handlers, so the main log keeps it and the WARNING handlers drop it); nornir-buildmanager 9e3580f pipelinemanager.py ExecuteChildPipelines (<Pipeline> start tag at DEBUG, other elements INFO)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.42, 2026-12-08, CPU, MQTT off: TEMImport/TEMAlign logs (-debug) held 'INFO - nornir_shared.misc - Command line' and 'DEBUG - PipelineManager -  <Pipeline Name=...'; a ListStosMap without -debug held the Command line at INFO in the main log and not in its errors file"
  - nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py (stage exceptions, StageTimings.json, NORNIR_LOG_PIPELINE_PROGRESS)
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/registration.py (RefineGridMosaic line: 'Section <n>: ... : <mosaic path>' through prettyoutput.Log, 4001a09; seen in a prod-1.7.40 TEMBuild log of RC2_4Square 695, 2026-12-07)"
  - nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py (Crushing section line)
  - nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py (Tile pyramid level line)
  - nornir:nornir-imageregistration/nornir_imageregistration/files/mosaicfile.py (Error in ... on or above line)
  - nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh (-debug)
  - nornir:nornir-docker/start-nornir-build.ps1 (NORNIR_LOG_ROOT=/var/log/nornir)
  - nornir:nornir-docker/compose.cursor-dev.yaml (NORNIR_LOG_ROOT=/workspace/.nornir-logs)
  - nornir:nornir-docker/agent/skills/nornir-build-run/SKILL.md (tee the console)
  - "Tutorial volume D:/Docker/Data/connectomes-docs/nornir-tutorial-1735 (logs/, Timing.txt, StageTimings.json), read-only"
  - "Throwaway nornir:prod 1.7.35 container, 2026-12-06: TEMImport and TEMBuild of the tutorial capture with NORNIR_LOG_ROOT set, an Assemble without -debug, and an Assemble on a deliberately corrupted .mosaic in a scratch copy"
  - "Release 1.7.36 (umbrella b2575db): nornir-shared fa7d4e1 (session errors log WARNING and above), 66dc2ec (main process in the session log); nornir-buildmanager c3dd2bc (traceback logged at ERROR), adec3cc (Timing.txt one line per run), 1b150ff (relative volume path logs to <volume>/logs)"
  - "Throwaway nornir:prod-1.7.36 container on a copy of the tutorial volume, 2026-12-07, NORNIR_LOG_ROOT set: a failing CreateVikingXML logged 'nornir-build stopped on an uncaught exception' and the traceback in log-<session>-Errors.txt and the session errors log (ERROR only); each session log held the Command line; Timing.txt got one tab-separated line per run"
---

# Read a Nornir build log

Find the log files a `nornir-build` run wrote, tell the lines that matter from the routine ones, and find the cause
of a failed or incomplete run.

The meaning of each warning and error, with what to do, is in
[Nornir build log messages](../reference/nornir-build-messages.md). Progress of a running build is on the
[build dashboard](watch-builds-on-the-dashboard.md). This page is about the files.

## 1. Keep the console output

A run that crashes logs its Python traceback (step 5). Still, save the terminal output of every long run with `tee`;
it also holds the progress lines. In the {term}`build appliance` shell:

```bash
TEMBuild /storage4/Volumes/MyVolume 2>&1 | tee /var/log/nornir/MyVolume-TEMBuild-$(date +%Y%m%d-%H%M%S).log
```

`/var/log/nornir` is `Logs/nornir-build` under the {term}`layout root` of the {term}`compute host`, so the file
outlives the container. (Developers who run Nornir in the [programmer shell](nornir-programmer-shell.md) write it
under `/tmp/nornir-test-output` instead.)

## 2. Find the files

Each `nornir-build` process is one log session, named by its start time, `<session>` = `YYYYMMDD-HHMMSS` (UTC in
the Nornir images). A TEM script is one process, so one session covers all the pipelines it chains (`--then` joins one pipeline to the
next).

| File | Holds |
|---|---|
| `<volume>/logs/log-<session>.txt` | Everything the main process logs. Without `-debug`: warnings and errors only. With `-debug`: everything, down to debug lines. The TEM scripts always pass `-debug`. |
| `<volume>/logs/log-<session>-Errors.txt` | Errors only. Empty for a clean run. It also holds a crash's traceback. |
| `$NORNIR_LOG_ROOT/<YYYY-MM-DD>/nornir-session-<session>.log` | The main process's lines and those logged inside pool worker processes. `NORNIR_LOG_ROOT` is `/var/log/nornir` in the appliance and `/workspace/.nornir-logs` in the [programmer shell](nornir-programmer-shell.md) (developers' shell). |
| `$NORNIR_LOG_ROOT/<YYYY-MM-DD>/nornir-session-<session>-errors.log` | Warnings and errors only. |
| Your `tee` file (step 1) | Everything above, the progress lines, and the traceback of a crash. |
| `<volume>/Timing.txt` | One line per pipeline run: date, time, name and run time, also for a run that crashed. |
| `<volume>/StageTimings.json` | Seconds per stage and section ([Volume disk space and run time](../reference/volume-disk-space-and-run-time.md)). |

List a volume's sessions, newest first:

```bash
ls -lt <volume>/logs | head
```

If `NORNIR_LOG_ROOT` is not set, worker lines go to the console only, and the log says so once per pool:
`WARNING - root - Multiprocess file logging disabled because NORNIR_LOG_ROOT is not set`.

## 3. Check how the run ended

1. Look for a traceback in your `tee` file or the errors file. If there is one, the run
   stopped there: step 5.

   ```bash
   grep -n -A3 'Traceback' <tee file>
   ```

2. Check the errors file. A normal {term}`TEMAlign` leaves `StosBrute: N ambiguous pose(s)` lines in it; look up any other line:

   ```bash
   cat <volume>/logs/log-<session>-Errors.txt
   ```

3. Search the main log for warnings and errors, then look each one up in
   [Nornir build log messages](../reference/nornir-build-messages.md):

   ```bash
   grep -nE '^(WARNING|ERROR|CRITICAL)' <volume>/logs/log-<session>.txt | cut -c1-250
   ```

4. Check that every pipeline finished. Each one ends with its name and run time:

   ```bash
   grep -nE '^\s*[A-Za-z]+ :  [0-9]+ days' <volume>/logs/log-<session>.txt
   ```

   A pipeline of the chain missing from this list did not finish. A log without `-debug` has no such lines; look
   for the pipeline's newest entry in `<volume>/StageTimings.json` instead (a pipeline that ran no stage has none;
   one that crashed after starting a stage still writes one, so an entry is no proof that it finished).

Exit code 0 does not mean every section was built. A stage that matched nothing logs a warning and the run goes on:

```text
WARNING - PipelineManager - Select matched nothing; skipping the rest of this step. Pipeline Assemble, step Iterate, Select transform_node XPath Transform[@Name='NoSuchTransform'], searched /data/volume/TEM/0695/TEM
```

That run wrote no images and exited with 0.

## 4. Read the lines

Every line is `LEVEL - logger - message`. The logger says which code wrote it: `PipelineManager...` is the pipeline
engine and its stages, `nornir_imageregistration...` the image code, and `root` the progress messages that also go
to the console. Message lines can continue over several lines (the pipeline XML, a traceback).

The lines of a `-debug` run, from a small test build:

| Line | Meaning |
|---|---|
| `INFO - nornir_shared.misc - Command line: ... -debug -computational_library numpy /data/volume Prune ... --then Mosaic ...` | First line of every session: the exact command. `-computational_library` says whether it ran on the GPU (`cupy`) or the CPU (`numpy`). Without `-debug` the main log still has this line, and the console and errors file leave it out. |
| `DEBUG - PipelineManager -  <Pipeline Name="Prune" ...>` and the pipeline's XML | A pipeline of the chain starts. Its arguments follow. |
| `INFO - root - Crushing section 695: sigma 79.7 counts, step 199, offset 0, 8-bit codes` | Import measured the camera noise of the section (sigma) and stores intensities in steps of `step` counts (here 2.5 sigma, the `-CrushK` default), so differences smaller than the noise are not kept. |
| `INFO - root - Section 695: RefineGridMosaic completed 6 pass(es), converged=True, last mean displacement=0.190456, max=6.00025: <volume>/TEM/0695/TEM/Grid_Cel128_Mes8_Mes8_Thr0.25_it10_sp4.mosaic` | Mosaic refinement of one section, ending with the mosaic it wrote. Printed on the console without `-debug` too. `converged=False` means it stopped while tiles were still moving, at the pass limit or because a pass no longer improved: check that section in the [mosaic report](read-the-mosaic-report.md). |
| `INFO - PipelineManager.tile.AssembleTransform - Tile pyramid level <path>/016 has 0 of 4 tiles; building it from the existing levels` | Assemble makes the downsampled tiles it needs. Routine. |
| `INFO - root - Prune :  0 days 00:00:08.352` | A pipeline finished, with its run time (also in `Timing.txt`). |
| `INFO - XElementWrapper - Writing VolumeData.xml under <path>`, `DEBUG - XElementWrapper - Skipping VolumeData.xml under <path> (no dirty flags ...)` | Metadata saves. Routine; most of a `-debug` log. |
| `INFO - XElementWrapper - Setting non string value on <Data>, automatically corrected: PixelSpacing -> 21.76` | Import copies the microscope's settings from the `.idoc`. Routine. |
| `INFO - root - Creating <name> pool of type <class '...'>`, `INFO - nornir_pools.poolbase - Creating Thread Pool` | A stage starts worker threads or processes. Routine. |
| `INFO - nornir_buildmanager.metadata.sqlite_journal - SQLite journal mode DELETE for <volume>/VolumeData.db (filesystem 9p at /data)` | The metadata database's journal mode for that file system. Routine. |

To hide the routine lines:

```bash
grep -vE ' - XElementWrapper - |nornir_buildmanager.metadata.shadow_write|nornir_pools.poolbase|^\s' <volume>/logs/log-<session>.txt | cut -c1-200 | less
```

## 5. Find the cause of a crash

A crash has three parts, in this order:

1. In the main log and the errors file: the error the code logged before it gave up, if any.
2. The traceback, ending in the exception. It is on the console and logged, at `ERROR`, in the main log, the errors
   file and (with `NORNIR_LOG_ROOT`) the session log, after the line
   `ERROR - nornir_buildmanager.build - nornir-build stopped on an uncaught exception`.
3. In the volume: `StageTimings.json` and `Timing.txt` still get an entry for a pipeline that crashed after
   starting a stage, so neither is proof that a pipeline finished.

For example, an `Assemble` on a section whose `.mosaic` file was damaged (made on purpose in a scratch copy) logged
only this:

```text
ERROR - nornir_imageregistration.files.mosaicfile.Load - Error in /data/volume/TEM/0695/TEM/Grid_Cel128_Mes8_Mes8_Thr0.25_it10_sp4.mosaic on or above line #0
garbage
```

The console and the log files showed the rest, ending in:

```text
  File "/opt/nornir/nornir-buildmanager/nornir_buildmanager/pipelinemanager.py", line 934, in ProcessSelectNode
    (IsValid, Reason) = SelectedVolumeElem.IsValid()
  ...
  File "/opt/nornir/nornir-imageregistration/nornir_imageregistration/files/mosaicfile.py", line 143, in Load
    [text, value] = line.split(':', 1)
ValueError: not enough values to unpack (expected 2, got 1)
```

Read the traceback from the bottom: the last line is the exception, and the last `pipelinemanager.py` frame names
the pipeline step (here a `Select` checking the transform before Assemble used it). The logged error names the file.

Without `-debug`, a stage that raises is logged instead, between two lines of dashes:
`<module>.<function> Exception`, then the traceback. Search for `Exception$` in the main log.

To go further, re-run the step under a debugger: [Debug and profile Nornir Python](debug-and-profile-nornir-python.md).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| No `logs` folder in the volume | The run had no volume path (`nornir-build help`, a typo before the path). | Check the command line. |
| The main log has only `WARNING` lines and the command line | The run was without `-debug`. | Normal. Add `-debug` for the full log. |
| `Multiprocess file logging disabled because NORNIR_LOG_ROOT is not set` | Started outside the appliance and the programmer shell (for example `docker run` of `nornir:prod`). | Lines from pool workers are on the console only; keep the `tee` file, or pass `-e NORNIR_LOG_ROOT=<folder>`. |
| `nornir_shared: the logging listener did not stop within 30 s (a worker process may have died holding the log queue's write lock); abandoning the log queue.` on the console | A pool worker was killed while it wrote a log line. Nornir gives up on the log queue after 30 s so the run can end, and the last lines from pool workers may be missing from the log. | The run finished normally otherwise; check the stage outputs rather than the log's last lines. A worker still waiting for its log lines at exit gives up after 5 s. |
| Several sessions for one TEM script run | Each `nornir-build` process is a session; `TEMBuild-import` runs two. | Read them in time order. |

## Less common

- **Per-node progress:** `-verbose` (or `NORNIR_LOG_PIPELINE_PROGRESS=1`) logs every iterated node and its
  variables. Use it only for one section; it makes the log much longer.
- **The full logging rules for Nornir code:** [Logging convention](https://nornir.github.io/development/logging.html)
  (Nornir site).
