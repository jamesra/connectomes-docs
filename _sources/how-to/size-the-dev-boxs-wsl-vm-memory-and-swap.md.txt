---
page-kind: how-to
sources:
  - "%UserProfile%\\.wslconfig on the dev box ([wsl2] memory, processors, swap; read 2026-12-06, not changed)"
  - "Microsoft Learn: Advanced settings configuration in WSL (.wslconfig keys memory, swap, swapFile and their defaults; [experimental] autoMemoryReclaim; the 8 second rule; wsl --shutdown; a malformed file is ignored)"
  - "Docker Desktop settings-store.json (WslEngineEnabled true: the engine runs in the WSL 2 VM, so .wslconfig sets its memory)"
  - "docker desktop --help (start, stop, status); wsl.exe --help, WSL 3.0.5 (--shutdown, --list --running)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/__main__.py (per-model cache caps, see Capacity of the services)"
  - "Read-only checks on the dev box, 2026-12-06: docker info MemTotal and NCPU, /proc/meminfo, /proc/swaps and /proc/sys/vm/* read through docker exec, docker stats --no-stream, Get-Process vmmemWSL, Win32_OperatingSystem and Win32_ComputerSystem memory, the swap.vhdx files under %TEMP%. Nothing was changed or restarted."
---

# Size the dev box's WSL VM memory and swap (.wslconfig)

Read how much memory and swap the {term}`WSL` 2 VM on the [dev box](../reference/host-layout.md#dev-box) has, decide
whether it should change, and see the change written out. Steps 1 to 3 only read.

Every container on the dev box (the working Identity, the segmentation models, the galleries, the gRPC annotation
services, the SAM2 trainer) and the Ubuntu distribution run in one WSL 2 VM. Its size is set in
`%UserProfile%\.wslconfig`, not in Docker Desktop. Windows programs (Viking, Pyre, browsers) run outside the VM and
use the rest of the machine's RAM. Why a shortage inside the VM kills a process instead of failing an allocation, and
which process goes first: [Memory on the GPU host](../explanation/memory-on-the-gpu-host.md).

```{warning}
A changed `.wslconfig` takes effect only when the VM restarts, and that stops **every container on the dev box**:
sign-in for everyone (Identity is down for up to 16 minutes), segmentation, the galleries, the gRPC annotation
services, and any training run, which loses its work since the last save. Step 4 shows the change; it was **not
made** for this page. Plan a window ([Plan a maintenance window](plan-a-maintenance-window.md)) and get James's
go-ahead before step 4.
```

## 1. Read the current settings

In PowerShell on the dev box:

% check: skip runs on the dev box
```powershell
Get-Content $env:USERPROFILE\.wslconfig
docker info --format '{{.MemTotal}} bytes, {{.NCPU}} CPUs'
(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB
```

| Key in `[wsl2]` | Sets | When the key is missing |
|---|---|---|
| `memory` | The most RAM the VM may take from Windows. `docker info` shows it as the total, a little lower (the VM kernel keeps some). | Half of the machine's RAM. |
| `swap` | The size of the VM's swap disk. `0` means no swap. | A quarter of the machine's RAM, rounded up to whole GB. |
| `swapFile` | Where the swap disk (`swap.vhdx`) lives. | A folder under `%TEMP%`, on the system drive. |
| `processors` | CPUs the VM may use. | All of them. |

On 2026-12-06 the file read `memory=96GB`, `processors=32`, `swap=96GB`, no `swapFile`, on a machine with 189.6 GiB
of RAM. `docker info` showed 94.29 GiB, and that is also the limit `docker stats` shows for every container.

## 2. Measure how much the VM uses

1. Inside the VM: memory, swap and the kernel's settings. Any running Linux container shows the VM's own numbers;
   the dashboard is a small one:

   % check: skip runs on the dev box
   ```powershell
   docker exec nornir-dashboard-nornir-dashboard-1 sh -c 'grep -E "MemTotal|MemAvailable|SwapTotal|SwapFree" /proc/meminfo; cat /proc/swaps; cat /proc/sys/vm/swappiness /proc/sys/vm/overcommit_memory'
   ```

2. Each container's share:

   % check: skip runs on the dev box
   ```powershell
   docker stats --no-stream --format '{{.Name}}\t{{.MemUsage}}' | Sort-Object
   ```

3. What the VM takes from Windows, and what Windows has left:

   % check: skip runs on the dev box
   ```powershell
   Get-Process vmmemWSL | Select-Object @{n='GiB';e={[math]::Round($_.WorkingSet64/1GB,1)}}
   $os = Get-CimInstance Win32_OperatingSystem; '{0:N1} GiB free of {1:N1}' -f ($os.FreePhysicalMemory/1MB), ($os.TotalVisibleMemorySize/1MB)
   ```

4. Whether the kernel in the VM has killed anything for memory:

   % check: skip runs on the dev box
   ```powershell
   wsl -- dmesg | Select-String -Pattern 'killed process' -SimpleMatch
   ```

Measured on 2026-12-06, with three segmentation models, both galleries and SQL Server up and no training run:

| Reading | Value |
|---|---|
| `MemAvailable` in the VM | 77 GiB of 94.29 |
| `SwapFree` | All 96 GiB free (the swap is a disk, `/dev/sdc` in `/proc/swaps`) |
| `vmmemWSL` (the VM, seen from Windows) | 27.8 GiB |
| Windows free memory | 60.3 GiB of 189.6 |
| Largest containers | Segmentation models 2.7 to 3.7 GiB each, TEM gallery 4.4 GiB, SQL Server 2.4 GiB |
| `swappiness`, `overcommit_memory` | 60, 1 |
| Kills in `dmesg` | None |

The `memory` value is a ceiling, not a reservation: the VM takes RAM from Windows as it needs it and hands freed
cache back (WSL's `autoMemoryReclaim`, on by default). So `vmmemWSL` is far below the 96 GB.

## 3. Decide whether to change it

The rule: `memory` plus what Windows itself needs must stay below the machine's RAM. Windows needs room for Viking's
image cache, Pyre and the browsers of whoever works at the dev box; the VM needs room for every segmentation model at
its caps ([Capacity of the services](../reference/capacity-of-the-services.md)), SQL Server, the galleries, and a
training run or a Nornir build on top.

| What step 2 shows | Means | Change |
|---|---|---|
| Swap in use (`SwapFree` below `SwapTotal`) during training or a build, or kills in `dmesg` | The VM is too small for what runs together. | First lower the load: fewer Nornir workers, models' cache caps ([Operate the segmentation server](operate-the-segmentation-server.md), **Caches**), training paused around builds ([Run training and serving on one GPU safely](run-training-and-serving-on-one-gpu.md)). Raise `memory` only if Windows can spare it. |
| Windows free memory low and Viking slow on the dev box, while `vmmemWSL` is large | The VM holds RAM Windows needs. | Lower `memory`. Check the VM's own peak first, so the containers still fit. |
| The drive under `%TEMP%` is filling | The swap disk grows as swap is used, up to `swap`. | Set `swapFile` to a drive with room, or lower `swap`. |
| None of the above | The size is right. | Nothing. Stop here. |

Swap is a safety margin, not extra memory: a process that runs from swap is many times slower, and a segmentation
model that swaps answers Viking slowly enough to look down. Keep `swap` larger than zero so a short peak slows a
process instead of ending it.

## 4. The change (needs a window and James's go-ahead)

Not run for this page. With the window agreed and announced ([Tell users about a change](tell-users-about-a-change.md)),
and any training run paused by its owner:

1. Back up the file, then edit it. Sizes take a unit (`GB`, `MB`); Windows paths in `swapFile` need doubled
   backslashes. For example:

   ```ini
   [wsl2]
   memory=112GB
   processors=32
   swap=96GB
   swapFile=E:\\WSL\\swap.vhdx
   ```

   % check: skip runs on the dev box
   ```powershell
   Copy-Item $env:USERPROFILE\.wslconfig $env:USERPROFILE\.wslconfig.bak
   notepad $env:USERPROFILE\.wslconfig
   ```

2. Restart the VM. This is the outage:

   % check: skip runs on the dev box; stops every container
   ```powershell
   docker desktop stop
   wsl --shutdown
   wsl --list --running
   ```

   Go on only when the last line prints `There are no running distributions.`; WSL rereads the file only after the
   VM has fully stopped (about 8 seconds).

3. Start again and check the new size:

   % check: skip runs on the dev box
   ```powershell
   docker desktop start
   docker info --format '{{.MemTotal}}'
   ```

4. Bring the services back in order: [Recover the dev box after a Docker Desktop or WSL restart](recover-the-dev-box-after-a-docker-desktop-or-wsl-restart.md).
   Then tell users, and the training run's owner, that the dev box is back.

To roll back, copy `.wslconfig.bak` back over `.wslconfig` and repeat steps 2 to 4.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `docker info` shows half the machine's RAM after the restart | WSL ignored the file: a typo in the section name or a malformed line. A malformed file is skipped without stopping WSL, so every key falls back to its default. | Compare with the backup; `wsl --shutdown` again after fixing. |
| `docker info` still shows the old size | The VM had not stopped when Docker Desktop started again. | Step 4.2 again; wait for `There are no running distributions.` |
| `wsl.exe` prints a warning naming a key and a line of `.wslconfig` | That key is unknown or its value is invalid; WSL used the default for it. | Fix the spelling or the unit. |
| Docker Desktop's Resources page has no memory slider | With the WSL 2 engine, Docker Desktop leaves memory to `.wslconfig`. | Use this page. |
