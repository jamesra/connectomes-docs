---
page-kind: how-to
sources:
  - "nornir:nornir-pools/nornir_pools/__init__.py (ApplyOSThreadLimit: a nornir_pools pool's worker count is the smaller of the request, default the core count, and MAX_PYTHON_THREADS; when the limit applies it logs 'Pools limited to <n> threads by MAX_PYTHON_THREADS (<m> requested)' once per process, commit 3cd59e6; blas_threads_per_worker, NORNIR_POOL_BLAS_THREADS)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py and importers/idoc.py (commit 8530917: the AssembleTiles encode and copy workers and the IDoc import's decode check are capped with ApplyOSThreadLimit)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/assemble_tiles.py (_TRANSFORM_WORKERS: min(cores, 8), used by TilesToImageThreaded on the GPU), core/_core.py (GPU pyramid loaders: cpu_count() threads), nornir-buildmanager/nornir_buildmanager/operations/stosgroup_workers.py (default_refine_scan_workers: min(32, cores + 4)): sized from the core count without MAX_PYTHON_THREADS"
  - "nornir:nornir-pools/nornir_pools/multiprocessthreadpool.py, threadpool.py, poolbase.py, local_machine_pool.py (default worker count multiprocessing.cpu_count(), then ApplyOSThreadLimit)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py (NORNIR_TILE_IO_WORKERS, NORNIR_TILE_ENCODE_WORKERS, NORNIR_TILE_COPY_WORKERS, NORNIR_TILESET_MAX_IN_FLIGHT; EstimateMaxTempImageArea: available memory / 24 bytes per pixel, capped at 512 Mpx; NORNIR_PYRAMID_MEMORY_FRACTION 0.25)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/assemble_tiles.py (TilesToImageParallel on the global multithreading pool; any IOError reading a tile becomes 'Tile does not exist <path>' in 1.7.37)"
  - "nornir:nornir-imageregistration commit 056b6c3 and nornir-shared commit c9f5f73 (in 1.7.38: Assemble fails naming each tile it could not read and keeps the OS error; a read error no longer counts as a corrupt image)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stos_brute_pairs.py (InProcessPairExecutor: on NumPy one pair at a time)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh, TEMAlign.sh (step names)"
  - "nornir:nornir-docker/NornirDockerRun.ps1 (NORNIR_DOCKER_EXTRA_ARGS split on spaces into docker run arguments)"
  - "nornir:docs/performance/envelope.rst (about 2 GB of RAM per core, sometimes 3)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.38 (Assemble and AssembleTiles at 1, 4 and all workers; measure-peak.sh as shown) and prod-1.7.37 (sha256:e1e6cdb1b14a, everything in the table), 2026-12-07, CPU, Docker Desktop (WSL2 VM, 32 cores, 94 GiB), volume on a Docker named volume: an eight-section volume (690 to 697, alternating copies of the Nornir tutorial sections 695 and 696, four 4080 x 4080 tiles each) and a two-section one; every stage below run in its own throwaway container on its own copy of the volume, peak anon + shmem of the container's cgroup sampled every 0.2 s"
---

(size-a-build-host)=
# Size a build host's memory and concurrency

Measure how much memory each heavy Nornir stage takes at a given number of workers, then choose the worker count
for your build host so a build never runs out of memory.

Running out of memory does more than slow a build. When `Assemble` or `AssembleTiles` cannot read a tile because the
host is out of memory, the stage logs `Unable to read tile <path>: <reason>` with the real error, reads the other
tiles, then stops with `AssembleTileError: Assemble failed: <n> tile(s) could not be read or warped` and saves no
image, so the build must be run again. Sizing the worker count first avoids that.

How much GPU memory brute-force registration needs on a GPU image is on
[Run brute-force registration on GPU workers](run-brute-force-registration-on-gpu-workers.md); how to size a whole
compute host (segmentation models and training as well) is on [Size a new compute host](size-a-new-compute-host.md).

## What sets the number of workers

Nornir starts one worker per core unless told otherwise. These settings change that:

| Setting | What it limits | Default |
|---|---|---|
| `MAX_PYTHON_THREADS` | The worker count of the pools Nornir starts through its pool library: the tile warps of `Assemble` and `AssembleTiles`, the pools of refine, the `AssembleTiles` tile encoders and copiers, and the import's decode check. Some threads are sized from the core count and ignore it: `Assemble`'s transform threads on the GPU image (at most 8), refine's file-scan threads and the GPU tile loaders. | The number of cores |
| `PYTHON_CPU_COUNT` | Python's own core count (Python 3.13 and later; the image has 3.14). Every default that counts cores reads it, including the threads `MAX_PYTHON_THREADS` does not reach. | The number of cores |
| `NORNIR_TILE_ENCODE_WORKERS` | Threads that encode `AssembleTiles` output tiles to PNG. Measured below: hardly changes memory. | The number of cores, capped by `MAX_PYTHON_THREADS` |
| `NORNIR_TILE_COPY_WORKERS` | Threads that copy the encoded `AssembleTiles` tiles to their folder. Not limited by `MAX_PYTHON_THREADS`. Lower it for a share that answers quickly. | 16 when the folder is on a network share, 3 on a local disk |
| `AlignSections -GpuWorkers` | Section pairs registered at once on a GPU. On the CPU image pairs run one at a time whatever you set. | Automatic |

Two more are sized by Nornir from the memory that is free when the stage starts, not from the cores:

- `AssembleTiles` builds a section in strips of at most 512 megapixels, smaller when less memory is free (free memory
  divided by 24 bytes per pixel). The log says which: `Maximum per-core temporary image area: 536870912 px (512 Mpx).`
  On the GPU image a strip is also capped at 134 megapixels and at what the CuPy pool limit holds (24 bytes per pixel), so several
  `AssembleTiles` lanes fit on one card; the tiles are identical whatever the strip size.
- A tile pyramid level is held in memory while it is built when it fits in a quarter of the free memory
  (`NORNIR_PYRAMID_MEMORY_FRACTION`, default 0.25).

Docker's `--cpus` limit does not change the core count Nornir sees: inside the container it still counts every core
of the host. Use the variables above.

## Before you start

- A build host with Docker and the image you will build with, here the published Nornir image `ghcr.io/jamesra/nornir:prod`.
- A test volume of two to eight sections, copied from your own capture, imported ({term}`TEMImport`) and taken to the
  mosaic (`TEMBuild "$VOL" -stop-after Mosaic`). Use sections with the full tile count of your volume, or the
  numbers will be too low for everything that scales with section size (step 4).
- The test volume on a local disk of the host (Linux), or on a Docker named volume (Docker Desktop on Windows). Not
  on a Windows folder bind-mounted into the container: see [Troubleshooting](#size-a-build-host-troubleshooting).
- Nothing else running in the container you measure. Each measurement needs its own throwaway container, because the
  measurement is the container's own memory count.

## 1. Save the measuring script

% check: skip-inline a script the reader saves from this page
Save this as `measure-peak.sh` next to the volume. It runs one command, reads the container's memory count five times
a second, and prints the peak:

% check: skip writes a helper script; it runs only inside a throwaway container
```bash
#!/bin/bash
# measure-peak.sh LOG CMD... : run CMD, print the container's peak memory (process memory + shared memory).
log=$1; shift
tmp=$(mktemp -d)
echo 0 > "$tmp/peak"
(
  max=0
  until [ -f "$tmp/done" ]; do
    m=$(awk '/^anon /{a=$2} /^shmem /{s=$2} END{printf "%.0f\n", a+s}' /sys/fs/cgroup/memory.stat)
    if [ "$m" -gt "$max" ]; then max=$m; echo "$max" > "$tmp/peak"; fi
    sleep 0.2
  done
) &
start=$(date +%s)
"$@" > "$log" 2>&1
rc=$?
touch "$tmp/done"; wait
peak=$(cat "$tmp/peak"); rm -r "$tmp"
echo "exit $rc, $(( $(date +%s) - start )) s, peak $(( peak / 1048576 )) MiB"
```

It counts process memory and shared memory (Nornir's worker pools pass images through `/dev/shm`), not the file
cache, which the system gives back when it needs the room.

## 2. Measure one stage at one setting

Each run needs a fresh copy of the test volume: a stage whose outputs exist skips its work. Copy with times kept,
then run the stage alone with `-start-at` and `-stop-after`
([step names](../reference/tem-script-step-names.md)). With the test volume in `/srv/scratch/sizing/test`:

% check: skip uses measure-peak.sh, the script saved in step 1
```bash
docker run --rm -v /srv/scratch/sizing:/w ghcr.io/jamesra/nornir:prod cp -a /w/test /w/t4
docker run --rm --shm-size 16g -e MAX_PYTHON_THREADS=4 -v /srv/scratch/sizing:/w ghcr.io/jamesra/nornir:prod \
  bash /w/measure-peak.sh /w/assemble-t4.log TEMBuild /w/t4 -start-at Assemble -stop-after Assemble
```

```text
exit 0, 11 s, peak 1165 MiB
```

Keep each command in a `restart.txt` next to its log, so the run can be repeated exactly.

Run each heavy stage at two or three settings, for example `MAX_PYTHON_THREADS` 1, 4 and unset (all cores):

| Script | Stage | Run it with |
|---|---|---|
| {term}`TEMBuild` | `Assemble` | `-start-at Assemble -stop-after Assemble` |
| `TEMBuild` | `AssembleTiles` | `-start-at AssembleTiles -stop-after AssembleTiles` |
| {term}`TEMAlign` | `AlignSections` (brute force) | `-start-at AlignSections -stop-after AlignSections`, after `TEMAlign "$VOL" -stop-after CreateBlobFilter` on the copy you start from |
| `TEMAlign` | `RefineSectionAlignment#1` (Grid32), `#2` (Grid16) | Run the steps before each one first (`-stop-after SelectBestRegistrationChain`, then `-start-at 'AssembleStosOverlays#2' -stop-after 'AssembleStosOverlays#2'`), then the refine step alone |

Check each log for `Unable to read tile`, `Assemble failed`, `Traceback` and `Cannot allocate memory` before you trust a number: a run
that dropped tiles used less memory than a whole one.

## 3. Read the results

Measured on a 32-core Docker Desktop VM, CPU image: the `Assemble` and `AssembleTiles` rows at 1, 4 and 32 workers
for 8 sections on `prod-1.7.38`; the 2-section, encoder, `PYTHON_CPU_COUNT`, `AlignSections` and refine rows on
`prod-1.7.37` (the rows measured on both agreed within 3% in memory). Each section had four 4080 x 4080 tiles (an
8192 x 8192 pixel section, 16 x 16 Viking tiles at full resolution). Refine on a real full-size pair, on 1.7.38, is
on [Measure refine memory on one full-size section pair](measure-refine-memory-on-one-full-size-section-pair.md).
In these runs the `AssembleTiles` encoders were not capped by `MAX_PYTHON_THREADS` (32 unless a row sets
`NORNIR_TILE_ENCODE_WORKERS`); with the cap, a build at 4 workers runs 4 encoders, as the encoder row does:

| Stage | Workers (`MAX_PYTHON_THREADS`) | Sections | Peak memory | Time |
|---|---|---|---|---|
| `Assemble` (levels 16 and 32) | 1 | 8 | 423 MiB | 11 s |
| `Assemble` | 4 | 8 | 1,160 MiB | 9 s |
| `Assemble` | 32 (unset) | 8 | 4,725 MiB | 15 s |
| `Assemble` | 4 | 2 | 1,165 MiB | 12 s |
| `Assemble` | 32 (unset) | 2 | 4,707 MiB | 16 s |
| `AssembleTiles` (full resolution) | 1 | 8 | 2,403 MiB | 133 s |
| `AssembleTiles` | 4 | 8 | 5,189 MiB | 66 s |
| `AssembleTiles` | 32 (unset) | 8 | 11,319 MiB | 82 s |
| `AssembleTiles` | 4 | 2 | 4,526 MiB | 21 s |
| `AssembleTiles` | 32 (unset) | 2 | 8,118 MiB | 23 s |
| `AssembleTiles`, 4 encoders (`NORNIR_TILE_ENCODE_WORKERS=4`) | 4 | 8 | 5,319 MiB | 75 s |
| `AssembleTiles`, `PYTHON_CPU_COUNT=4` instead | 4 | 8 | 4,517 MiB | 80 s |
| `AlignSections`, 7 pairs at level 64 | 1, 4 or 32 | 8 | 154 to 156 MiB | 14 to 18 s |
| `RefineSectionAlignment#1` (Grid32) | 1 / 4 | 8 | 206 / 192 MiB | 4 s |
| `RefineSectionAlignment#2` (Grid16) | 1 / 4 | 8 | 280 / 284 MiB | 5 to 6 s |

What the numbers say:

- **Peak memory follows the worker count much more than the number of sections.** Sections are built one after
  another. `Assemble` peaked within 3% for two sections and eight; `AssembleTiles` peaked 13% higher for eight
  sections at 4 workers and 39% higher at 32.
- **`AssembleTiles` is the stage that needs the memory.** It warps full-resolution tiles. From 1 to 4 workers, each
  busy worker added about 930 MiB ((5,189 - 2,403) / 3). Beyond 4 workers these sections had no more tiles to give
  out, so the other 28 workers only started and waited, at about 220 MiB each ((11,319 - 5,189) / 28).
- **`Assemble` adds about 250 MiB per busy worker** ((1,160 - 423) / 3): it warps the small level-16 and level-32
  tiles.
- **On the CPU image, brute-force registration (`AlignSections`) stays near 155 MiB** at any setting: it registers
  one pair at a time at level 64.
- **The encoder count hardly matters** (on 1.7.37: 5,319 MiB with 4 encoders against 5,111 MiB with 32).
- **More workers stop paying early.** `AssembleTiles` took 133 s with one worker, 66 s with four and 82 s with 32
  (on 1.7.37: 156, 86 and 67 s; times on a shared machine vary).

## 4. Work out the setting for your volumes

The per-worker figures carry over to any volume with the same tile size, because a worker holds one tile at a time.
The fixed part does not: it grows with the section, and the test sections were small. Add it from your own run on
full-size sections, or estimate it:

- **`AssembleTiles`:** peak = 2.4 GiB + 0.9 GiB x (workers - 1) + the strip. The test sections fit in one strip of
  67 megapixels; a real section is built in strips of up to 512 megapixels (134 on the GPU image). At 2 bytes for the image and 2 for its
  distance map per pixel, one strip is about 2 GiB (computed from the code, not measured).
- **`Assemble`:** peak = 0.4 GiB + 0.25 GiB x (workers - 1), plus the assembled section at level 16 (4 bytes per
  pixel). An RC2 section of 813 tiles is roughly 105,000 pixels across, 6,600 at level 16: about 170 MiB.
- **Refine** holds the whole pair at level 32, then level 16, and hardly changes with the worker count. On a real
  45-tile RC2 pair it needed about 0.2 GiB + 0.6 GiB per megapixel of the section at level 16: about 27 GiB for an
  RC2 section of 813 tiles (an estimate). Measure it on your own pair:
  [Measure refine memory on one full-size section pair](measure-refine-memory-on-one-full-size-section-pair.md).

Then choose the largest worker count whose `AssembleTiles` peak, plus the other containers on the host and a few
GiB for the system, fits in the memory you give the build, and check that refine fits too. Worked example: a 64 GiB
host that also runs 10 GiB of other services leaves about 50 GiB; 50 = 2.4 + 2 + 0.9 x (W - 1) gives W = 51, so the
host's 32 cores can all work, and refine's 27 GiB fits. With 24 GiB left, `AssembleTiles` fits at W = 22
(`MAX_PYTHON_THREADS=22`), but refine of RC2-size sections does not fit at any worker count: that host needs more
memory.

That matches Nornir's own rule of thumb of about 2 GB of memory per core, sometimes 3, once the fixed part is
included.

## 5. Set it for the build

In the build shell, before the script ([Run the build appliance](run-the-build-appliance.md), step 3):

```bash
export MAX_PYTHON_THREADS=22
TEMBuild "$VOL"
```

To set it for every build session, add it to `Run/nornir-build/nornir-build.run.env` on the host and rebuild the
container (`stack.ps1 nornir-build rebuild`):

```text
NORNIR_DOCKER_EXTRA_ARGS=-e MAX_PYTHON_THREADS=22
```

When the limit applies, the log has one line per process that confirms it, for example:

```text
Pools limited to 4 threads by MAX_PYTHON_THREADS (32 requested)
```

No such line means the variable is unset or not below the count a pool asked for. The line does not cover the
threads that ignore the variable (the table above); the peak from step 2 does.

(size-a-build-host-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `Assemble failed: <n> tile(s) could not be read or warped`, then `<tile path>: Unable to read tile <path>: [Errno 12] Cannot allocate memory` | The host or Docker's VM ran out of memory while reading the tile. Seen on Docker Desktop with the volume on a bind-mounted Windows folder. | Lower `MAX_PYTHON_THREADS`. On Docker Desktop, keep the volume in a Docker named volume or inside the WSL file system. Run the script again. |
| The same lines with another reason, such as `image file is truncated`, `[Errno 13] Permission denied` or `[Errno 21] Is a directory` | Not memory: the tile file is damaged or unreadable, or a folder is in its place. | [Repair a missing or damaged pyramid tile](repair-a-missing-or-damaged-pyramid-tile.md). |
| `Tile does not exist <path>` in a `TEMBuild` log, the file is there, and `[Errno 12] Cannot allocate memory` just above it; the run exited 0 (a volume built by Nornir 1.7.37 or earlier) | As above, but the tile was left out of the image. | As above, then rebuild the section's outputs made without the tile: [Read the errors file](read-the-errors-file-which-error-lines-are-expected.md). |
| The build container restarts, or `dmesg` shows `Out of memory: Killed process` | The kernel killed a worker. | [Find and read out-of-memory kills after an incident](find-and-read-out-of-memory-kills-after-an-incident.md); lower the worker count. |
| `Bus error`, or `No space left on device` under `/dev/shm` | The container has too little shared memory for the pools. | Start it with `--shm-size` large enough (the appliance uses 64 GB). |
| The measured peak is far lower than step 4 predicts | The log dropped tiles, or the stage skipped its work because the copy already had the outputs. | Check the log (step 2) and measure on a fresh copy. |
