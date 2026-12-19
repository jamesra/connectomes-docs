---
page-kind: explanation
sources:
  - "connectomes-deploy:bootstrap-ubuntu.sh (packages, Docker Engine, Docker log limits 50m x 5 in daemon.json, PowerShell, NVIDIA container toolkit, layout folders, ufw, sshd; no swap, sysctl, OOM daemon or container memory settings)"
  - "Sam2Trainer:SegmentationServer/docker-compose.yml (no mem_limit, memswap_limit or oom_score_adj; health check timeout 15 s via the image)"
  - "Sam2Trainer:SegmentationServer/Dockerfile (HEALTHCHECK 30s/15s/3)"
  - "nornir:nornir-docker/start-nornir-build.ps1 (no --memory, --memory-swap or --oom-score-adj)"
  - "Linux kernel documentation, Documentation/admin-guide/sysctl/vm.rst (swappiness, min_free_kbytes, overcommit_memory)"
  - "The compute host itself was not read for this page; the dev box readings are on Size the dev box's WSL VM memory and swap."
---

# Swap and memory on a Linux compute host

What `bootstrap-ubuntu.sh` sets for memory on a new Linux compute host today (nothing), and what the kernel then does
when the segmentation servers and a Nornir build together run out of RAM.

The compute host runs the segmentation servers that answer Viking and `nornir-build`, which registers and assembles
volumes. No container there has a memory limit, so they share the host's RAM with no fences. Which process the
kernel kills first, and what each kill costs: [Memory on the GPU host](memory-on-the-gpu-host.md). The dev box,
which is a WSL VM with its own settings, has its own page:
[Size the dev box's WSL VM memory and swap](../how-to/size-the-dev-boxs-wsl-vm-memory-and-swap.md).

## What bootstrap-ubuntu.sh sets today

[Set up the server hosts](../how-to/set-up-server-hosts.md) runs `bootstrap-ubuntu.sh` once on a bare Ubuntu. For
memory and logs it does only this:

| Setting | `bootstrap-ubuntu.sh` | So the host has |
|---|---|---|
| Docker log size | Writes `max-size 50m`, `max-file 5` into `/etc/docker/daemon.json` | Logs bounded per container |
| Swap | Nothing | Whatever the Ubuntu installer made: usually a swap file, `/swap.img`, of a few GB; none if the disk was partitioned by hand without it |
| `vm.swappiness`, `vm.min_free_kbytes`, `vm.overcommit_memory` | Nothing (no file in `/etc/sysctl.d/`) | The kernel's defaults: swappiness 60, overcommit 0 (refuse only obviously impossible requests), a reserve sized from RAM |
| An early out-of-memory daemon (`systemd-oomd`, `earlyoom`) | Nothing | Whatever Ubuntu enabled |
| Container memory limits | Nothing; no compose file or launch script sets them either | None |

To see what a host really has (read-only, in a shell on the host):

```bash
swapon --show
free -g
sysctl vm.swappiness vm.min_free_kbytes vm.overcommit_memory
systemctl is-active systemd-oomd
```

The compute host was not read for this page, so its numbers are not given here.

## What happens today when RAM runs out

The segmentation servers grow up to their caches' caps, about 10 GiB per model
([Capacity of the services](../reference/capacity-of-the-services.md)); each Nornir worker takes 2 to 3 GB. When a
build starts with more workers than the RAM left over, two things can happen, depending on swap:

| The host has | First effect | Then |
|---|---|---|
| No swap | Nothing slows down. | The kernel's out-of-memory killer ends the largest process at once, usually a Nornir worker, sometimes a segmentation server. |
| A small swap file (a few GB) | Rarely used pages move to disk; everything stays fast. | When swap fills, the same kill as above, a little later. |
| Large swap | Working memory moves to disk. Every process slows down, the segmentation servers included. | A segmentation request takes seconds instead of milliseconds; the 15 s health check can time out and show `(unhealthy)`, and Viking shows segment failures, while no process has died and no log says why. |

None of these loses annotations: the databases are on other hosts and the segmentation results are saved per
request. A killed Nornir worker fails one pair or stage, which is re-run. What is lost is time: an annotator's
segmentation, or a build's progress.
