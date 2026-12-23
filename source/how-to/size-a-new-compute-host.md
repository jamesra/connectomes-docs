---
page-kind: how-to
sources:
  - connectomes-deploy:Initialize-DockerHost.ps1 (role presets)
  - Sam2Trainer:SegmentationServer/README.md (GPU class and driver)
  - Sam2Trainer:SegmentationServer/Dockerfile (TORCH_CUDA_ARCH_LIST, CUDA 13.2 image)
  - Sam2Trainer:SegmentationServer/docker-compose.yml (gpus all)
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/__main__.py (cache defaults, --inference-workers)
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/tile_store.py (tile caps)
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/result_store.py (results cap)
  - Sam2Trainer:sam2_segmentation_trainer/config/em_finetune.yaml (training GPU memory, measured 2026-10-27)
  - Sam2Trainer:docs/circle_seed_trust_eval.md (SAM2.1 Hiera-L size)
  - nornir:nornir-buildmanager/nornir_buildmanager/operations/stos_brute_pairs.py (GPU_WORKER_DEVICE_BYTES, auto_gpu_worker_count)
  - nornir:docs/guides/tem_scripts.rst (-GpuWorkers)
  - nornir:docs/performance/envelope.rst (RAM per core, GPU class)
  - connectomes-docs:source/reference/capacity-of-the-services.md
  - connectomes-docs:source/reference/volume-disk-space-and-run-time.md
---

# Size a new compute host

Add up the GPU memory, host memory, cores and disk a new GPU compute host needs for the segmentation models, Nornir
builds and model training you plan to run on it, before you buy or claim the machine.

A compute host runs `nornir-build`, `nornir-dashboard` and `viking-segmentation`
([Set up the server hosts](https://github.com/jamesra/connectomes-deploy/blob/main/guides/how-to/set-up-server-hosts.md)). All of them share one GPU. When the GPU runs out of memory,
nothing degrades gracefully: a Nornir registration pair fails, a training run stops, or a segmentation request
fails for the annotator. Size for the largest mix you will run **at the same time**.

Figures marked **not measured** come from code defaults or design notes; replace them with your own numbers after
the host runs (step 6).

## 1. Check the GPU class and driver

The segmentation image is built for NVIDIA Ada (compute capability 8.9) and newer: RTX 4500 Ada, RTX 40, L40,
Hopper, Blackwell. It needs host driver 595 or newer. On an older GPU or driver the container does not start. Nornir's
CuPy registration has the same expectation ("Ada RTX 4500 class or better").

## 2. List what will run at the same time

Write down the mix, for example "three segmentation models all day; Nornir registration some nights; training for a
week each month". Then take each row's GPU memory from the table.

| Workload | GPU memory | Measured? |
|---|---|---|
| One segmentation model at rest | about 1.5 GiB: 1 GiB reserved for the model plus up to 512 MiB of cached embeddings | Measured, 2026-12-06 ([Capacity of the services](../reference/capacity-of-the-services.md)) |
| One segmentation model under load | 2.4 GB seen in `nvidia-smi` for one server beside a training run | Measured once, 2026-10-27, RTX 4500 Ada (`em_finetune.yaml`) |
| One segmentation model starting | 1.9 GiB, for a few seconds | Measured |
| Working memory per segmentation request | **Not measured** | Requests run one at a time per model (`--inference-workers 1`) |
| One Nornir registration worker (`StosBrute` on CuPy) | 4.5 GiB, plus 1 GiB kept free for the build process | From code (`GPU_WORKER_DEVICE_BYTES`, sized from a measured RC1 pair) |
| Training, batch 2 x 8 (the configured default) | 15.6 GiB reserved; the card peaked at 22.2 GB | Measured, RTX 4500 Ada, beside one model |
| Training, batch 1 x 16 | 9.6 GiB reserved | Measured, same |
| Training, batch 4 x 4, all blocks checkpointed | 8.5 GiB reserved, about 1.5 times slower per sample | Measured, same |

Rule for planning: **2.5 GB per segmentation model**, **4.5 GiB per Nornir worker plus 1 GiB**, and the training
row you will use. Add a margin for the desktop and other processes when the host also has a screen.

Nornir picks its worker count once, when `StosBrute` starts: one per core, capped by the GPU's free memory at that
moment (`-GpuWorkers 0`, the default). A model or training run started after that can push a worker out of memory.
On a shared GPU, start registration with a fixed `-GpuWorkers N` that fits beside the other rows, or run it when
training is paused ([TEM scripts guide](https://nornir.github.io/guides/tem_scripts.html)).

## 3. Add it up: a worked example

A 24 GB card (RTX 4500 Ada; about 22.5 GB usable) with three segmentation models:

| Mix | GPU memory | Fits? |
|---|---|---|
| 3 models | 7.5 GB | Yes; 15 GB free |
| 3 models + Nornir | 7.5 + 1 + 3 x 4.5 = 22 GB | Yes, with 3 workers and nothing else |
| 3 models + training at batch 1 x 16 | 7.5 + 9.6 = 17.1 GB | Yes |
| 3 models + training at batch 2 x 8 | 7.5 + 15.6 = 23.1 GB | No. With one model it measured under 1 GB free |
| 3 models + training + Nornir | over 22.5 GB | No. Pause training while Nornir registers |

On a 48 GB card (L40 class, **not measured**) the same three models, training at batch 2 x 8 and four
Nornir workers fit: 7.5 + 15.6 + 1 + 18 = 42.1 GB.

## 4. Host memory and cores

| Workload | Host memory | Cores | Measured? |
|---|---|---|---|
| One segmentation model | 2.3 to 3.9 GiB in use; capped at 8 GiB of cached tiles and embeddings plus 2 GiB of uploaded tiles | A few; tile decoding and prompt work run on a CPU pool | In use: measured. Caps: from code |
| Nornir build | About 2 GB per core, sometimes 3 GB | One per worker; each CuPy worker needs a free core, since most of a pair is CPU work | From Nornir's performance envelope |
| Training | **Not measured** | 4 data-loader workers by default (`num_workers`) | Config |

Plan host memory as `models x 10 GiB` (the caps) `+ cores x 2 to 3 GB` for Nornir, plus room for training. The caps
can be lowered per model ([Operate the segmentation server](https://github.com/jamesra/Sam2SegmentationTrainer/blob/master/guides/how-to/operate-the-segmentation-server.md), **Caches**).

## 5. Local disk

| Item | Size | Measured? |
|---|---|---|
| Nornir scratch | 512 GB to 1 TB when a stage caches locally | [Disk space and run time for a volume](../reference/volume-disk-space-and-run-time.md) |
| Segmentation tile cache, per model | Up to 8 GiB | From code (`SEGMENTATION_TILE_CACHE_MAX_BYTES`) |
| Compiled-encoder cache, per model | 160 to 270 MiB | Measured |
| Segmentation results, per volume, shared by the host's models | Up to 16 GiB (`SEGMENTATION_RESULTS_MAX_BYTES`), plus up to 8 GiB of rows kept for jobs (`SEGMENTATION_RESULTS_KEPT_MAX_BYTES`); RC1 grew 1.26 GiB in 26 days | Cap from code; growth measured |
| Model weights, per model | About 0.9 GB (SAM2.1 Hiera Large in fp32) | From the parameter count, **not measured** on disk |
| Training checkpoints | **Not measured** | Kept on the training-data share, not on the compute host's system disk |

Keep the segmentation caches on local disk: the results store is SQLite and must not sit on a network share.

## 6. Measure after the first week

Replace the estimates with the host's own numbers.

1. GPU memory per process, from inside a segmentation container:

   % check: skip runs inside the segmentation container on the GPU host
   ```powershell
   stack.ps1 viking-segmentation exec -Service segmentation-server -Target compute -- nvidia-smi
   ```

2. Host memory per container: `docker stats --no-stream` on the host.
3. Nornir's chosen worker count: the build log line `StosBruteAll: automatic -GpuWorkers = <n> (<cores> cores, GPU
   memory fits <m>)`.
4. Disk: `du -sh` on the segmentation cache folders listed in
   [Operate the segmentation server](https://github.com/jamesra/Sam2SegmentationTrainer/blob/master/guides/how-to/operate-the-segmentation-server.md), **Caches**.

Record what you measured, with the date and the GPU, in
[Capacity of the services](../reference/capacity-of-the-services.md), so the next host is sized from data.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Nornir pairs fail with CuPy out-of-memory errors while models are loaded | Workers were counted before the models or a training run took memory. | Re-run with a fixed `-GpuWorkers N` that fits, or pause training. |
| Training slows to a crawl, or stops with CUDA out of memory | The card is full; at batch 2 x 8 a Viking window was enough to spill into system memory. | Use batch 1 x 16 or checkpointing (`sam2-em-train -benchmark` compares them), or stop other GPU work. |
| `OSError: [Errno 12] Cannot allocate memory` while models start | Several models loaded their weights at once and host memory ran out. | Docker retries; add host memory, or start the models one at a time. |
| The segmentation container exits at start on an older card | The GPU is older than Ada, or the driver is older than 595. | Use an Ada or newer GPU and a 595+ driver ([Patch the OS, Docker or NVIDIA driver](https://github.com/jamesra/connectomes-deploy/blob/main/guides/how-to/patch-a-host.md)). |
