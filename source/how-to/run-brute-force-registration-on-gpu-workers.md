---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (StosBruteAll, _create_stos_brute_executor: -GpuWorkers 0/1/N, 'automatic -GpuWorkers', 'needs the CuPy backend', 'exceed the ... the GPU's free memory fits'; _stos_brute_pairs: 'pair(s) to register (<executor>)', per-pair 'in process <pid>, GPU pool <n> MB')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stos_brute_pairs.py (GPU_WORKER_DEVICE_BYTES 4.5 GiB, GPU_WORKER_RESERVE_BYTES 1 GiB, gpu_worker_pool_limit, GPU_WORKER_OOM_RETRY_WAITS_S 5/30/120 s, GPU_WORKER_OOM_DEFERRALS 6, GpuWorkerPairExecutor: 'queued again (k of 6, then NumPy)', pool-cap pairs run alone, poisoned workers replaced, GPU_WORKER_POISON_RETRIES 1)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (AlignSections -GpuWorkers help)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (arguments after the volume go to nornir-build as global options; AlignSections -NumAdjacentSections 1 -Filters Blob -Downsample 64 -Channels TEM)"
  - "nornir:docs/publication_notes.md (2026-11-01: results do not depend on the worker count)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), 2026-12-07, CPU only, on a four-section copy of the Nornir tutorial capture: TEMAlign with -GpuWorkers, and AlignSections -GpuWorkers 3 on NumPy. Not run on a GPU: the workstation GPU was in use by other jobs."
---

# Run brute-force registration on GPU workers

Register many section pairs at once on one GPU with `AlignSections -GpuWorkers`, and read what the log says when the
GPU runs out of memory.

`AlignSections` (step 2 of `TEMAlign`) finds a rough rotation and shift for every section pair by brute force
([Find the sections a failed brute-force registration skipped](find-the-sections-a-failed-brute-force-registration-skipped.md)
says what it does to the volume). On a `nornir:cupy` image it runs several pairs at once, each in its own worker
process on the shared GPU. Most of a pair's time is CPU work, so each worker also needs a free core. The worker
count changes only the speed: each pair is computed the same way whatever the count.

```{note}
This page was checked against the code and on the CPU image. It has not yet been run on a GPU: the test GPU was
busy with other jobs. The log lines below are quoted from the code.
```

## Before you start

- A shell in the build appliance on a `nornir:cupy` image, with the volume folder in `VOL`
  ([Run the build appliance](run-the-build-appliance.md), [Build a volume](build-a-volume.md)).
- `TEMBuild` has finished for every section, so each has `Leveled` images and masks.
- No other pipeline running on the volume.

## 1. Choose the worker count

| `-GpuWorkers` | What runs | Use it when |
|---|---|---|
| `0` (default) | One worker per CPU core, capped by the GPU memory free **when the step starts**. | The GPU is yours for the whole step. |
| `1` | One pair at a time, in the build process. | Debugging, or a GPU with little free memory. |
| `N` (2 or more) | `N` worker processes; never more than there are pairs to register. | Something else will use the GPU during the run (a training run, segmentation models, another build). |

Each worker needs about 4.5 GiB of GPU memory, and Nornir keeps 1 GiB free for the build process. To pick `N`, read
the free memory on the host:

```bash
nvidia-smi --query-gpu=memory.used,memory.total --format=csv
```

Use the free memory **after** every other job has reached its peak, and leave room for jobs that will start during
the run. [Size a new compute host](size-a-new-compute-host.md), step 2, has the memory of each kind of job.

On a NumPy (`nornir:prod`) image `-GpuWorkers` has no effect: every pair registers in the build process, one at a
time.

## 2. Run AlignSections with the worker count

`TEMAlign` does not pass `-GpuWorkers` on, so run the step on its own and let `TEMAlign` continue after it:

```bash
TEMAlign "$VOL" -stop-after CreateBlobFilter
nornir-build -debug AlignSections "$VOL" -NumAdjacentSections 1 -Filters Blob -Downsample 64 -Channels TEM -GpuWorkers 3 2>&1 | tee align-gpu.txt
TEMAlign "$VOL" -start-at AssembleStosOverlays#1
```

The middle line is the step exactly as `TEMAlign` runs it, plus `-GpuWorkers`; `-debug` puts the information lines of step 3 on the screen too (they are always in the volume's `logs` folder). Pairs already registered are kept,
so you can stop and restart it. With the default (`0`) you can run plain `TEMAlign "$VOL"` instead.

## 3. Check how many workers started

```bash
grep -E 'StosBruteAll: ' align-gpu.txt
```

| Line | Meaning |
|---|---|
| `StosBruteAll: automatic -GpuWorkers = <n> (<cores> cores, GPU memory fits <m>)` | `-GpuWorkers 0` chose `<n>`, the smaller of the cores and what fits. |
| `StosBruteAll: <pairs> pair(s) to register (<n> GPU worker processes, <x> GB GPU pool cap each)` | The workers started; each may use up to the pool cap, an equal share of the free memory. |
| `StosBruteAll: <pairs> pair(s) to register (in process)` | One pair at a time: `-GpuWorkers 1`, only one pair to register, or NumPy. |
| `StosBruteAll: -GpuWorkers 3 needs the CuPy backend; the active backend is NumPy, so pairs register one at a time in this process` | No GPU in use. From Nornir 1.7.36 the log says so earlier: `CuPy is installed but no CUDA device answered (...); using the NumPy backend.` Check `nvidia-smi` in the shell and [Profile and debug GPU stages](profile-and-debug-gpu-stages.md), section 1. |
| `StosBruteAll: <n> GPU workers exceed the <m> the GPU's free memory fits (~4.5 GB each); workers may fail with out-of-memory errors` | Your `N` is too high for the free memory. Stop and lower it, or expect the retries below. |

Each finished pair logs the process that ran it and, on a GPU worker, its memory:

```text
StosBrute <pair>: angle ..., weight ...; <s> s in process <pid>, GPU pool <MB> MB; masks ...
```

## 4. Read the out-of-memory lines

When another job takes GPU memory during the run, a pair can fail to get memory. Nornir does not give up on it; it
tries in this order:

| Line in the log | What happens | What to do |
|---|---|---|
| `StosBrute pair <pair>: GPU out of memory (...); returning cached GPU memory and retrying in 5 s` (then 30 s, 120 s) | The worker frees its cached memory, waits, and tries the pair again. | Nothing. |
| `StosBrute pair <pair>: GPU out of memory; queued again (1 of 6, then NumPy)` | **Deferred**: after the three waits the pair goes to the back of the queue, on the least busy worker. The other pairs carry on, and the GPU gets time to free memory. Nothing is lost. | Nothing, unless it repeats for many pairs: find what holds the GPU (`nvidia-smi`, `docker ps`). |
| `StosBrute pair <pair>: GPU still out of memory after 3 retries (...); registering it on NumPy` | After six deferrals the pair runs on the CPU. It finishes, but slowly (minutes to hours at large sizes). | Nothing; free the GPU if many pairs reach this. |
| `StosBrute pair <pair> needs more GPU memory than the <x> GB pool cap; it will run alone once the other GPU workers are idle (<k> waiting)` | The pair is larger than one worker's share. Waiting cannot help, so it is held. | Nothing. |
| `StosBrute pair <pair>: every GPU worker is idle; registering it alone` and `... registering it alone on the GPU with a <y> GB pool cap` | The held pair runs with all free GPU memory; other pairs wait for it. | Nothing. If even that is too small, it runs on NumPy (`needs more GPU memory than the pool cap allows (...); registering it on NumPy`). |
| `StosBrute GPU worker <pid>: CUDA context unusable after pair <pair>: ...` and `StosBrute GPU worker lane <n> is unusable (...); starting a new worker` | A worker's GPU state broke. It is replaced, its queued pairs are resubmitted, and the pair that broke it is tried once more. | Nothing, unless the same pair fails again: then it is reported with `StosBrute failed for pair` (next row). |
| `StosBrute failed for pair <pair>: ...`, then `StosBrutePairError` | A pair failed for a reason other than memory. New pairs stop; pairs already running finish and are saved. | [Find the sections a failed brute-force registration skipped](find-the-sections-a-failed-brute-force-registration-skipped.md). |

To count what happened in a run:

```bash
grep -c 'queued again' align-gpu.txt
grep -c 'registering it on NumPy' align-gpu.txt
grep -c 'registering it alone' align-gpu.txt
```

A pair that ran on NumPy or alone is registered the same way as the others. Like every pair, check it if the log
calls it `ambiguous pose` ([Find bad section pairs](find-bad-section-pairs.md)).

## 5. Check that every pair has a result

Run the check in [Find the sections a failed brute-force registration skipped](find-the-sections-a-failed-brute-force-registration-skipped.md), step 2:
both lists should be empty.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `TEMAlign "$VOL" -GpuWorkers 3` stops at once with `Buildscript: error: argument command: invalid choice: '3'` (exit 2) | `TEMAlign` passes options after the volume to `nornir-build` as global options, and `-GpuWorkers` is not one. | Step 2. |
| Many `queued again` lines, then `registering it on NumPy`; the step takes hours | Another job took GPU memory after the workers were counted. | Pause the other job ([Run training and serving on one GPU](run-training-and-serving-on-one-gpu.md)), or stop and run again with a lower `-GpuWorkers`. Pairs already saved are kept. |
| `StosBrute GPU worker <pid> could not activate CuPy: ...`, then pairs fail with `is not on CuPy (activation or runtime probe failed)` | The worker processes cannot reach the GPU. | Run with `-GpuWorkers 1` and see [Profile and debug GPU stages](profile-and-debug-gpu-stages.md). |
| The GPU is busy but the step is no faster with more workers | Too few free CPU cores: most of each pair is CPU work. | Use no more workers than free cores (`nproc`, minus what other jobs use). |
