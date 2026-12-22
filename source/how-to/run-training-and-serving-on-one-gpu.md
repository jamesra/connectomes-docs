---
page-kind: how-to
sources:
  - Sam2Trainer:.cursor/skills/sam2trainer-startup/SKILL.md (Touching a run, GPU sharing)
  - "Sam2Trainer:sam2_segmentation_trainer/train.py (StopFlag on SIGINT and SIGTERM; stop checked after every batch and after the epoch save; last.pt every save_every_n_steps; resume checks; batch-size change resumes at the same sample)"
  - "Sam2Trainer:sam2_segmentation_trainer/config/em_finetune.yaml (save_every_n_steps 200, batch_size 2, gradient_accumulation_steps 8, measured GPU memory)"
  - Sam2Trainer:sam2_segmentation_trainer/code_snapshot.py (launch.json argv)
  - Sam2Trainer:sam2_segmentation_trainer/mqtt_progress.py (stopped status, transcript)
  - Sam2Trainer:docker/compose.cursor-dev.yaml (no stop_grace_period; gpus all)
  - Sam2Trainer:docker/cursor-dev-entry.sh (PID 1 is a shell, not the trainer)
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/segmentation_service.py (gpu_memory_under_pressure: the card's free memory plus this process's reserved-but-unused blocks, against a flat 1 GiB reserve, 85e2964)"
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/cuda_errors.py (out of memory is not a lost context)
  - Sam2Trainer:SegmentationServer/README.md (GPU cache trimmed under pressure)
  - nornir:nornir-buildmanager/nornir_buildmanager/operations/stos_brute_pairs.py (auto_gpu_worker_count)
---

# Run training and serving on one GPU safely

Pause and resume a SAM2 training run so that segmentation, Nornir registration and evaluation get the GPU when they
need it, without losing training work.

When a training run and the segmentation servers share one GPU, both slow down, and when the card is full a
request or a registration pair fails. Annotators feel it first: Pen Mode outlines take tens of seconds instead of
under one, or fail. This page is the operator's side: when to pause, how to pause and resume without losing work,
and what annotators see. How to start a run: [Train a segmentation model](train-a-segmentation-model.md). How much
memory each workload takes: [Size a new compute host](size-a-new-compute-host.md).

```{warning}
The pause and resume commands follow the trainer's code and the Sam2Trainer startup skill; they were not run while
this page was written. A training run belongs to whoever started it: tell them before you pause it.
```

## What shares the GPU

| Workload | What happens when the card is short |
|---|---|
| Segmentation server, one container per model | It drops cached tile embeddings whenever the card's free memory plus the memory its own process holds but is not using falls below 1 GiB, and computes them again on the next request. Requests slow down. A request that still runs out of memory fails. |
| Training run (`sam2-em-train` in `sam2-trainer-cursor-dev-1`) | Steps slow from about 0.3 s to 20 s or more; it can stop with CUDA out of memory. |
| Nornir registration (`StosBrute` on CuPy) | It picks its worker count once, from the free memory when it starts. Memory taken later makes pairs fail. |
| Evaluation (`sam2-em-eval`) | Needs the GPU for itself; run it with training paused. |
| Viking on the [dev box](../reference/host-layout.md#dev-box) | Uses GPU memory for drawing; at the default batch size a Viking window was enough to slow training. |

The slow-down figures (training step 0.3 s to 20 s, tile embedding 0.5 s to about 30 s) were seen on the 23 GB card
the site trains on (Sam2Trainer startup skill).

## Order of work

1. **Models first, then training.** Start or swap segmentation models
   ([Operate the segmentation server](operate-the-segmentation-server.md)) with training paused. A model briefly
   needs more memory while it starts than while it serves.
2. **Pause training before Nornir registration**, and resume it when `StosBrute` has finished. If training must keep
   running, start registration with a fixed `-GpuWorkers N` that fits beside it
   ([Size a new compute host](size-a-new-compute-host.md), step 2).
3. **Pause training before an evaluation**, and resume after it.
4. **Pause training before host maintenance**: a driver or OS patch, a reboot, a Docker restart
   ([Plan a maintenance window](plan-a-maintenance-window.md)). Stopping the container is not a pause (below).
5. **Pause when annotators report slow or failing segments** and training is the cause (check with `nvidia-smi`
   first).

Check what is on the card before and after each step. On the host:

```powershell
nvidia-smi
docker ps --format '{{.Names}}\t{{.Status}}'
```

## Pause a run

The trainer stops cleanly on SIGINT (or SIGTERM): it finishes the batch it is on, writes `last.pt` in the run
folder, and exits. A signal that arrives during validation takes effect after validation and the epoch's save.

1. Tell the person who started the run.
2. Find the trainer's process in its container. The first PID is the trainer; the others are its data-loading
   workers.

   ```powershell
   docker exec sam2-trainer-cursor-dev-1 pgrep -af '[b]in/sam2-em-train'
   ```

3. Record the command line it shows; you need it to resume. (Each launch also records it as `argv` in
   `<run>/code/<UTC time>/launch.json`.)
4. Send the signal to the first PID only:

   ```powershell
   docker exec sam2-trainer-cursor-dev-1 kill -INT <pid>
   ```

5. Wait until `pgrep` (step 2) prints nothing. Then check that `last.pt` in the run folder
   (`$SAM2_CHECKPOINT_ROOT/runs/<run>`) has a new modification time. The dashboard transcript shows
   `stop requested; saved last.pt at epoch <e> step <s>` and the run as stopped.

```{important}
Never pause by stopping or restarting the container (`docker stop`, a Docker Desktop restart, a reboot). The
container's first process is a shell, not the trainer, and Docker kills the trainer 10 seconds later without the
save. The run then resumes from the last periodic save: up to 200 optimizer steps (`training.save_every_n_steps`)
are trained again.
```

## Resume a run

Resume with the same run name and the same `data.*` settings, and without `-refresh`. Take them from the command
line you recorded:

```powershell
docker exec -d sam2-trainer-cursor-dev-1 bash -c 'sam2-em-train training.run_name=<run> <same data.* settings> >> /outputs/<run>/train.log 2>&1'
```

The trainer prints `resumed <run>/last.pt at epoch <e> step <s> (opt_step <n>)` and carries on from the same sample.

- **To leave more memory for serving**, resume at batch 1 with 16 accumulation steps (the same samples per
  optimizer step): add `training.batch_size=1 training.gradient_accumulation_steps=16`. It is a little slower per
  sample. A batch-size change resumes at the same sample (`batch size 2 -> 1: ...` in the output).
- A resume refuses a different prompt layout, `freeze_mode`, `unfreeze_mask_cnn` or optimizer groups
  (`cannot resume ...`). Those need a new run ([Train a segmentation model](train-a-segmentation-model.md)).

Check after a minute: `pgrep` lists the trainer again, and `nvidia-smi` shows the memory back in use.

## What segmentation users see

Annotators see the failures in Viking's status line and the **Seg** chip; the messages and their meaning are in
[Segmentation server error messages](../reference/segmentation-server-error-messages.md).

| Annotators report | Likely cause on a shared GPU | What to do |
|---|---|---|
| Pen Mode outlines take many seconds; no error | Training (or registration) holds most of the card; the server keeps recomputing embeddings. | Pause training, or resume it at batch 1 x 16. |
| `Segment failed: the segmentation request timed out; try again (...)`, or `no progress or result for 5 minutes` | The server is too slow to answer in time. | As above. |
| `Segment failed: Status(StatusCode="Internal", Detail="Error processing segmentation request.")`; server log `Tile segmentation failed` with `CUDA out of memory` | The card was full during the request. The server keeps running. | Pause training; the next request works. |
| `Segment failed: Status(StatusCode="Unavailable", Detail="CUDA context lost ...")` | A GPU reset or host sleep, not training. The server restarts itself. | [Operate the segmentation server](operate-the-segmentation-server.md), **Troubleshooting**. |

Pausing training does not change any annotation, model or result already stored; it only frees the card.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `pgrep` still lists the trainer minutes after the signal | It is validating or exporting the epoch; it stops after the epoch's save. | Wait. Do not stop the container. |
| `pgrep` prints nothing before you paused | No run is active, or it finished (`early stopping at epoch N` or `Training complete` in `train.log`). | Nothing to pause. |
| `cannot resume ...: its config.yaml trains a different prompt layout` | The resume command differs from the original. | Use the recorded command line or `launch.json`. |
| Training stops with CUDA out of memory after a model was added | The card no longer fits both. | Resume at batch 1 x 16, or retire a model ([Size a new compute host](size-a-new-compute-host.md)). |
| Nornir pairs fail with CuPy out-of-memory errors | Training or a model took memory after `StosBrute` chose its workers. | Pause training and re-run the failed pairs, or use a fixed `-GpuWorkers N`. |
