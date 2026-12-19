---
page-kind: how-to
sources:
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/cuda_errors.py (the error texts that count as a lost context: cuda error: unknown error, sticky error, illegal memory access, device-side assert, invalid device context and others; 'Typical after Windows sleep / WSL GPU reset')"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/server.py (_abort_unrecoverable_gpu: logs 'CUDA context lost (...); exiting so Docker can restart the process', answers UNAVAILABLE, exits 1)"
  - "Sam2Trainer:SegmentationServer/docker-compose.yml (restart: unless-stopped)"
  - "connectomes-deploy:stack.ps1 (doctor: nvidia-smi --query-gpu=name,driver_version; 'nvidia-smi present but failed', 'nvidia-smi not on PATH'; logs = compose logs --tail <Tail> [<Service>])"
  - "Read-only checks on the dev box (Windows 11, RTX 4500 Ada, driver 616.92, Docker Engine 29.9.3), 2026-12-07: docker logs --since 168h and docker inspect RestartCount/StartedAt of each viking-segmentation container; Get-WinEvent System log, provider nvlddmkm (ids 13 and 153 present, 'Graphics FECS Exception: Logging error 0x2' and 'Error occurred on GPUID: 100'), id 4101 (none), Kernel-Power 42; powercfg /query SCHEME_CURRENT SUB_SLEEP STANDBYIDLE; nvidia-smi --query-gpu and -q -d PERFORMANCE. Nothing was changed. The compute host was not read: its kernel-log step is untested."
  - "NVIDIA Xid catalogue, https://docs.nvidia.com/deploy/xid-errors/latest/index.html (the NVRM: Xid kernel line on Linux; nvlddmkm events on Windows)"
---

# Find why the GPU reset and a segmentation server lost its CUDA context

When a segmentation server logs `CUDA context lost` more than once a day, find what reset the GPU: host sleep, a
driver reset, heat, or a failing card. Every step only reads.

One loss now and then needs nothing: the server exits, Docker restarts it, and Viking's next segment request works.
Annotators lose only that one outline. Repeated losses mean segmentation keeps dropping out under them, and a
training run or a Nornir GPU stage on the same card is hit too. A GPU the driver can't see at all (the doctor's
`nvidia-smi present but failed`, often after a kernel update) is a different fault:
[Patch a host](patch-a-host.md), step 5.

On the [dev box](../reference/host-layout.md#dev-box) run the commands in PowerShell 7. On a Linux compute host run
the `bash` blocks in a shell there.

## 1. Count the losses and note their times

The server writes one line per loss, then exits with code 1. The container keeps its console log across these
restarts; a `stack.ps1 <stack> restart` recreates it and starts an empty one.

On the dev box, every segmentation container, last 7 days:

% check: skip runs on the dev box
```powershell
docker ps -a --format '{{.Names}}' | Select-String '^viking-segmentation-' | ForEach-Object {
  $n = $_.Line
  docker logs --since 168h --timestamps $n 2>&1 | Select-String 'CUDA context lost' | ForEach-Object { "$n $($_.Line)" }
  '{0} restarts={1}' -f $n, (docker inspect $n --format '{{.RestartCount}}')
}
```

On the compute host, from the dev box (add `-Service segmentation-<prefix>` for each extra model):

% check: skip needs the compute host
```powershell
stack.ps1 viking-segmentation logs -Service segmentation-server -Target compute -Tail 20000 | Select-String 'CUDA context lost'
```

Each loss line names the CUDA error in brackets, for example `CUDA error: unknown error`. `--timestamps` prints
UTC. Write the times down in the host's local time for step 2. No line in 7 days, but Viking showed
`CUDA context lost after a GPU reset or host sleep; segmentation server is restarting.`: the container was
recreated since; look in `Logs/viking-segmentation/viking-segmentation-before-<action>-<time>.log` on the host
([Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md)).

## 2. Read the driver's record of resets

### On the dev box

The Windows NVIDIA driver (`nvlddmkm`) writes to the System event log. List its events per day, and the sleep
events, for the last 30 days:

% check: skip runs on the dev box
```powershell
$since = (Get-Date).AddDays(-30)
Get-WinEvent -FilterHashtable @{LogName='System'; StartTime=$since; ProviderName='nvlddmkm'} -ErrorAction SilentlyContinue |
  Group-Object { '{0:yyyy-MM-dd} id {1}' -f $_.TimeCreated, $_.Id } | Sort-Object Name | Select-Object Name, Count
Get-WinEvent -FilterHashtable @{LogName='System'; StartTime=$since; Id=4101} -ErrorAction SilentlyContinue |
  Select-Object TimeCreated, Message
Get-WinEvent -FilterHashtable @{LogName='System'; StartTime=$since; ProviderName='Microsoft-Windows-Kernel-Power'; Id=42} -ErrorAction SilentlyContinue |
  Select-Object TimeCreated
```

The event text is in its properties, not in `Message`. To read the events of one day:

% check: skip runs on the dev box
```powershell
Get-WinEvent -FilterHashtable @{LogName='System'; StartTime='2026-12-03'; EndTime='2026-12-04'; ProviderName='nvlddmkm'} |
  ForEach-Object { '{0:yyyy-MM-dd HH:mm:ss} id={1} {2}' -f $_.TimeCreated, $_.Id, $_.Properties[1].Value }
```

On 2026-12-07 the dev box showed both kinds:

```text
2026-12-03 20:32:59 id=153 Error occurred on GPUID: 100
2026-12-05 16:07:58 id=13 Graphics FECS Exception: Logging error 0x2
```

| Event | Means | Matters when |
|---|---|---|
| `nvlddmkm` id 153, `Error occurred on GPUID: ...` | Windows reset the GPU because it stopped answering (a timeout detection and recovery, TDR). Every CUDA process on the card loses its context. | Always, if its time matches a loss in step 1. |
| System id 4101 (source `Display`) | The same reset, logged by Windows (none on the dev box in the 90 days to 2026-12-07). | The same. |
| `nvlddmkm` id 13, `Graphics ... Exception` | The driver logged an error from one GPU program. The dev box had bursts of these on days with no id 153. | Only if a 153 or a loss follows within a minute. |
| `Kernel-Power` id 42 | The computer went to sleep. Waking up loses every CUDA context. | Its time matches a loss. |

Windows prints local time, the same as step 1 once converted.

### On a Linux compute host

The driver writes `NVRM: Xid` lines to the kernel log (untested on the compute host):

```bash
sudo journalctl -k --no-pager --since "7 days ago" | grep -E 'NVRM: Xid|fallen off the bus'
```

Each line reads `NVRM: Xid (PCI:<bus id>): <number>, ...`. Look up the number in
[NVIDIA's Xid catalogue](https://docs.nvidia.com/deploy/xid-errors/latest/index.html). The ones that end a CUDA context:

| Xid | Means |
|---|---|
| 13, 31, 43 | One program's error (bad memory access, stopped processing). Usually software: compare with what ran at that time. |
| 48 | Uncorrectable memory (ECC) error on the card. |
| 79, `GPU has fallen off the bus` | The card disappeared from PCIe: power, seating or heat. Nothing works until a reboot. |

## 3. Read the GPU's state now

On the dev box, or in a shell on the compute host:

```bash
nvidia-smi --query-gpu=name,driver_version,temperature.gpu,ecc.errors.uncorrected.volatile.total,pcie.link.gen.current,pcie.link.width.current --format=csv
nvidia-smi -q -d PERFORMANCE
```

On the dev box on 2026-12-07 (idle):

```text
name, driver_version, temperature.gpu, ecc.errors.uncorrected.volatile.total, pcie.link.gen.current, pcie.link.width.current
NVIDIA RTX 4500 Ada Generation, 616.92, 34, 0, 4, 8
```

In the `-q -d PERFORMANCE` output, every line under **Clocks Event Reasons** except `Idle` should read
`Not Active`, and the **HW Thermal Slowdown** and **HW Power Braking** counters should be `0 us`. A non-zero
`ecc.errors.uncorrected` is a card fault. Write the numbers down: compare them after the next loss.

## 4. Decide the cause

| What steps 1 to 3 show | Cause | What to do |
|---|---|---|
| Losses right after `Kernel-Power` 42 | The dev box slept. | Ask the dev box's owner to set **Sleep** to **Never** on mains power. Check without changing: `powercfg /query SCHEME_CURRENT SUB_SLEEP STANDBYIDLE` (`Current AC Power Setting Index: 0x00000000` is never). |
| Losses at the time of id 153 or 4101 | Windows reset the GPU. | One a week: nothing. Several a day: note what ran then (training, Nornir GPU stages, a game or display change on the desktop); update the NVIDIA driver in a window ([Update Docker Desktop on the dev box safely](update-docker-desktop-on-the-dev-box-safely.md) lists what stops and how to check afterwards). |
| Xid 13, 31 or 43 at the time of the losses | A program's GPU error. | If it lines up with a Nornir stage or a training step, give the time and the Xid to that run's owner. If it is the segmentation server, report the loss line to the Sam2Trainer owner. |
| Xid 48, non-zero uncorrected ECC, or Xid 79 | The card is failing, or loses power. | Plan a window ([Plan a maintenance window](plan-a-maintenance-window.md)); check power and seating; replace the card if it repeats. |
| HW thermal or power-brake counters growing | The card overheats or the supply can't keep up. | Check airflow and the supply before anything else. |
| Losses with no matching event | Software only: the CUDA error in the loss line says which. | Report the loss lines and times to the Sam2Trainer owner. |

Also check memory: a host out of memory can kill a GPU process without any driver event. See step 7 of
[Check the services each day](check-the-services-each-day.md).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `No events were found that match the specified selection criteria.` | Nothing of that kind in the window. Without `-ErrorAction SilentlyContinue` an empty result is an error. | Normal; widen `$since` if you expected events. |
| `Using device: cpu` in the server log after a loss | The restarted server found no GPU: the reset did not recover. | [Operate the segmentation server](operate-the-segmentation-server.md), **Troubleshooting**. On the dev box, see [Recover the dev box after a Docker Desktop or WSL restart](recover-the-dev-box-after-a-docker-desktop-or-wsl-restart.md). |
| The container shows `Restarting` again and again | Each start loses the context at once: the GPU is gone. | Step 3's `nvidia-smi` on the host; a reboot in a window. |
| `Failed to initialize NVML: Driver/library version mismatch` | The driver was upgraded and the old one is still loaded. | [Patch a host](patch-a-host.md), step 5. |
| `Hint: You are currently not seeing messages from other users and the system.` | `journalctl` without `sudo`. | Add `sudo`. |
