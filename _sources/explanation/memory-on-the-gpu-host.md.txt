---
page-kind: explanation
sources:
  - "Sam2Trainer:SegmentationServer/docker-compose.yml (restart unless-stopped, gpus all, no mem_limit or deploy.resources.limits; only a GPU reservation)"
  - "Sam2Trainer:SegmentationServer/start.sh (PID 1 is start.sh; the server is its child python3 process)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/__main__.py (--cache-max-memory-bytes, the server's own host-memory cap)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/embedding_store.py and tile_store.py at 5cdc1cc (SEGMENTATION_EMBEDDING_RAM_ENTRIES default 4, 10 MiB each for a 1024 px window, measured 2026-12-08 (Sam2Trainer 498022b); SEGMENTATION_TILE_RAM_BYTES default 2 GiB; docker-compose.yml passes the first through since d5c6a2c)"
  - "Sam2Trainer:docker/compose.cursor-dev.yaml (trainer container: gpus all, shm_size 64gb, nofile ulimit, no memory limit)"
  - "Sam2Trainer:sam2_segmentation_trainer/config/em_finetune.yaml (num_workers 4, persistent_workers)"
  - "Sam2Trainer:sam2_segmentation_trainer/train.py (handles torch.cuda.OutOfMemoryError only; host-memory kills are not caught)"
  - "nornir:nornir-docker/start-nornir-build.ps1 (--init, --shm-size 64g default via NORNIR_DOCKER_SHM_SIZE, no --memory)"
  - "nornir:nornir-docker/compose.dashboard.yaml (no memory limit)"
  - "connectomes-deploy:bootstrap-ubuntu.sh (sets Docker log limits; no swap or memory settings)"
  - "Read-only checks on the dev box, 2026-12-07: docker stats --no-stream (every container's limit 94.29 GiB except the legacy reverse proxy, 1 GiB), docker info (MemTotal, cgroup v2, WSL 2 kernel), docker inspect HostConfig.Memory/OomScoreAdj, /proc/<pid>/oom_score_adj and VmRSS inside a segmentation container, its /sys/fs/cgroup/memory.max and memory.events, /proc/sys/vm/overcommit_memory (1) and swappiness (60), dmesg (no OOM kills). Nothing was stopped or changed."
  - "Throwaway containers on the dev box (Docker 29.9.3, python:3.14-slim, --memory 64m), 2026-12-07: a child process killed for memory sets State.OOMKilled=true with the container still running and ExitCode 0; memory.events oom_kill and OOMKilled reset on restart. A host-wide kill (no container limit) was not tested."
---

# Memory on the GPU host: no container limits, what the kernel kills first, training next to serving

Why one busy workload on the GPU host can end another, which process the kernel ends when host memory runs out, and
what that does to segmentation, training and Nornir builds.

The GPU host is any machine that runs the segmentation servers next to training or Nornir: today the
[dev box](../reference/host-layout.md#dev-box) (training, the segmentation models and the galleries), and the Linux
compute host (segmentation and `nornir-build`). GPU memory is a separate budget with its own rules and its own
how-to: [Run training and serving on one GPU safely](../how-to/run-training-and-serving-on-one-gpu.md). This page is
about the host's RAM.

## Two memories, two ways to fail

| | Host memory (RAM) | GPU memory |
|---|---|---|
| Who hands it out | The Linux kernel (on the dev box, the kernel inside the WSL 2 VM) | The NVIDIA driver, per process |
| Shared by | Every container and process on the host | Every process that uses the card; `gpus: all` gives each container the whole card |
| What happens when it is full | The kernel's out-of-memory killer ends one process with SIGKILL | The process that asked gets a CUDA out-of-memory error and decides what to do |
| What the process can do about it | Nothing: no message, no save | Catch it: the segmentation server fails that request and keeps running; the trainer stops |
| Docker limits | None set (below) | None possible |

So a full GPU fails one request or one run; a full host kills a whole process, chosen by the kernel.

## No container has a memory limit

No compose file or launch script for the GPU host sets `mem_limit`, `deploy.resources.limits` or `--memory`.

| Container | Memory setting | What bounds it instead |
|---|---|---|
| Segmentation servers, one per model | None | Its own caps: 8 GiB of cached tiles and embeddings plus 2 GiB of uploaded tiles by default, and about 40 MiB for the last 4 image embeddings (`SEGMENTATION_EMBEDDING_RAM_ENTRIES`) ([Capacity of the services](../reference/capacity-of-the-services.md)) |
| Trainer (`sam2-trainer-cursor-dev-1`) | None; `/dev/shm` up to 64 GB | The batch size and the 4 data-loader workers |
| `nornir-build` | None; `/dev/shm` up to 64 GB | The worker count (about 2 to 3 GB per worker) |
| Segmentation galleries, `nornir-dashboard` | None | Their own use |

On the dev box on 2026-12-07, `docker stats` showed every container's limit as 94.29 GiB, the whole WSL VM. The one
exception was the legacy reverse proxy outside the stacks, at 1 GiB. Inside a segmentation container,
`/sys/fs/cgroup/memory.max` read `max`.

The `shm_size` of 64 GB is a cap on the size of `/dev/shm`, not a reservation. Shared-memory pages count as host
memory while they exist, and they are freed only when their files are deleted or the container stops, not when the
process that wrote them is killed.

What "no limit" means in practice: one container can take all the host's memory, and when it does, the kernel
picks the victim among all containers, not only the one that grew.

## What the kernel kills first

The out-of-memory killer ends **one process**, not a container. It picks the process with the highest
`oom_score`, which grows with the process's resident memory plus `oom_score_adj`. Docker leaves `oom_score_adj` at
0 for every container (the dev box showed 0 for every container and process checked), so the score is simply size:
**the largest process dies first**, whichever workload caused the shortage.

| Process | Typical resident size | Likely order |
|---|---|---|
| Trainer main process and its 4 data-loader workers | Not measured; the largest on the host while a run is active | First |
| Nornir build workers, one process per worker | About 2 to 3 GB each (Nornir's performance envelope) | Next; one worker at a time |
| Segmentation server (`python3` under `start.sh`) | 2.3 to 3.9 GiB per model, measured; up to its caps | After the above |
| Small services (dashboard, proxy, Mosquitto) | Tens to hundreds of MiB | Last |

To see the order on a Linux host now (read-only):

```bash
ps -eo pid,oom_score,oom_score_adj,rss,comm --sort=-oom_score | head -n 15
```

## What each kill does

| Killed | The container | What is lost | Who notices |
|---|---|---|---|
| Trainer main process | Stays up: PID 1 is a shell, not the trainer | The run stops without saving; resume repeats up to 200 optimizer steps ([Run training and serving on one GPU safely](../how-to/run-training-and-serving-on-one-gpu.md)) | The run's owner, from `train.log` ending with no `stop requested` line |
| A trainer data-loader worker | Stays up | The main process raises PyTorch's `DataLoader worker (pid <n>) is killed by signal: Killed.` and the run stops the same way | Same |
| A Nornir worker | Stays up: PID 1 is `docker-init` | That pair or stage fails; re-run it ([Re-run a build after a change](../how-to/re-run-a-build-after-a-change.md)) | The build log and the dashboard |
| A segmentation server | `start.sh` ends, the container exits, and `restart: unless-stopped` starts it again | Its GPU cache; the model reloads, up to 10 minutes of `(health: starting)` | Annotators: `Unavailable` errors in Viking ([Segmentation server error messages](../reference/segmentation-server-error-messages.md)) |

Only the last row changes the container's state, so only it shows in `docker ps` as a restart
([Read a container's logs and find why it restarted](../how-to/read-a-containers-logs-and-find-why-it-restarted.md),
step 4). The others leave the container `Up`, but that does not mean `OOMKilled` stays `false`. In a throwaway
container with a memory limit (Docker 29.9.3, 2026-12-07), a killed child process set `OOMKilled=true` while the
container stayed `Up` with exit code 0. Whether a host-wide kill, the case on the GPU host with no limits, sets
the flag the same way was not tested. Either way the restart in the last row clears the flag, so it is no record
of a segmentation server kill. These read-only checks find kills:

| Check | Where | Shows |
|---|---|---|
| `docker exec <c> cat /sys/fs/cgroup/memory.events` | Any container | `oom_kill <n>`: processes of this container killed for memory since it last started (a restart sets it back to 0) |
| `sudo journalctl -k \| grep -i 'killed process'` | Linux host | Each kill with the process name and its size |
| `wsl -- dmesg \| grep -i 'killed process'` | Dev box | The same, from the WSL VM's kernel |

No annotation, traced structure or stored segmentation is lost in any of these cases: the databases and the
segmentation results store are written per request, not held in a killed process.

## The dev box is a VM

On the dev box the kernel, the containers and every WSL distro share one WSL 2 VM. Its size is `memory=` in
`%UserProfile%\.wslconfig`; `docker info` shows it as `Total Memory`. Windows programs (Viking, browsers) live
outside it, so the two compete for the machine's RAM in a way neither kernel sees. Inside the VM on 2026-12-07,
`vm.overcommit_memory` was 1: allocations almost never fail up front, so a shortage arrives as a kill rather than an
`Cannot allocate memory` error. The VM has swap, so the first sign of pressure is usually slowness, not a kill.

A Linux compute host has whatever swap Ubuntu installed; `bootstrap-ubuntu.sh` sets none.

## Training next to serving

The trainer is the largest process on the host, so in a host-memory shortage it is the one most likely to die, even
when another workload caused it. That is usually the least harmful outcome for annotators, but it costs the run up to
200 optimizer steps. Three habits keep it from happening:

1. Don't start a Nornir build with automatic workers while training runs: each worker adds 2 to 3 GB. Pause
   training, or fix the worker count ([Size a new compute host](../how-to/size-a-new-compute-host.md), steps 2 and 4).
2. Start several segmentation models one at a time: each briefly needs extra memory while it loads.
3. Before a long run, compare `docker stats --no-stream` with the host's total. Leave room for the segmentation
   servers to reach their caps.

Pausing and resuming a run safely, and the GPU side of sharing: [Run training and serving on one GPU
safely](../how-to/run-training-and-serving-on-one-gpu.md).

<!-- media wanted: a top-to-bottom diagram of one host's RAM, with the containers' typical sizes stacked and the
kill order marked, from docker stats on the dev box. -->
