---
page-kind: how-to
sources:
  - "Linux kernel mm/oom_kill.c (the 'invoked oom-killer', 'oom-kill:constraint=...' and 'Killed process ...' lines; 'Out of memory' for a host-wide kill, 'Memory cgroup out of memory' for a kill inside a container's limit)"
  - "Linux kernel Documentation/admin-guide/cgroup-v2.rst (memory.events: oom, oom_kill, oom_group_kill)"
  - "Sam2Trainer:SegmentationServer/docker-compose.yml, Sam2Trainer:docker/compose.cursor-dev.yaml, nornir:nornir-docker/start-nornir-build.ps1 (no container memory limits, so a kill on the GPU host is host-wide)"
  - "Checks on the dev box (Docker Engine 29.9.3, cgroup v2, WSL 2 VM with systemd in the Ubuntu distro), 2026-12-07: wsl -- journalctl -k, wsl -- dmesg -T, journalctl --list-boots, memory.events of every running container read with docker exec, docker inspect State. Out-of-memory kills were caused only in throwaway containers started for this page (python:3.14-slim-trixie with --memory 64m) and removed afterwards; no running service was touched. The compute host was not read."
---

# Find and read out-of-memory kills after an incident

After a service died, a build stage failed or a training run stopped without saying why, find out whether the kernel
killed a process for memory, which process, in which container, and when. Every step only reads.

Why the kernel kills instead of failing an allocation, which process goes first and what each kill costs:
[Memory on the GPU host](../explanation/memory-on-the-gpu-host.md). A container that restarts for other reasons:
[Read a container's logs and find why it restarted](read-a-containers-logs-and-find-why-it-restarted.md).

```{important}
The kernel log is the only record that survives. Docker's `OOMKilled` flag and each container's `oom_kill` counter
are reset every time the container starts again, whether by its restart policy, `docker restart` or a recreate
(checked on 2026-12-07). Read the kernel log first, and don't restart anything until you have.
```

## 1. Write down the incident window

Note when the failure was seen, and the last time things were known to work. Keep both in the host's local time:
the kernel log below prints local time. For a container that restarted, `docker inspect <c> --format
'{{.State.StartedAt}}'` gives the restart time in UTC.

## 2. Read the kernel log for the window

Each kill writes three lines: which process asked for memory, the constraint, and the process killed.

On the [dev box](../reference/host-layout.md#dev-box), the kernel is the WSL 2 VM's, and the Ubuntu distribution's
journal keeps its messages. In PowerShell:

% check: skip runs on the dev box
```powershell
wsl -- journalctl -k --no-pager --since "2026-12-06 22:00" --until "2026-12-07 01:00" | Select-String -Pattern 'invoked oom-killer|oom-kill:|Killed process'
```

On a Linux compute host, in a shell there:

```bash
sudo journalctl -k --no-pager --since "2026-12-06 22:00" --until "2026-12-07 01:00" | grep -E 'invoked oom-killer|oom-kill:|Killed process'
```

Nothing printed means no process was killed for memory in that window: look elsewhere (the log of the failed
service, [Read a container's logs and find why it restarted](read-a-containers-logs-and-find-why-it-restarted.md)).

If the host or the WSL VM restarted since the incident, add `-b -1` for the boot before the current one;
`journalctl --list-boots` lists the boots the journal still holds.

A kill looks like this (dev box, 2026-12-07, a throwaway container with a 64 MiB limit; host name and container ID
shortened):

```text
Dec 06 23:27:38 <host> kernel: python3 invoked oom-killer: gfp_mask=0xcc0(GFP_KERNEL), order=0, oom_score_adj=0
Dec 06 23:27:38 <host> kernel: oom-kill:constraint=CONSTRAINT_MEMCG,nodemask=(null),cpuset=e104cd37a3f6...,mems_allowed=0,oom_memcg=/wsl-user/distro-319/docker/e104cd37a3f6...,task_memcg=/wsl-user/distro-319/docker/e104cd37a3f6...,task=python3,pid=7235,uid=0
Dec 06 23:27:38 <host> kernel: Memory cgroup out of memory: Killed process 7235 (python3) total-vm:218812kB, anon-rss:64740kB, file-rss:5224kB, shmem-rss:0kB, UID:0 pgtables:196kB oom_score_adj:0
```

| Part | Tells you |
|---|---|
| `<name> invoked oom-killer` | The process that asked for memory when none was left. Not always the one killed. |
| `constraint=CONSTRAINT_NONE` | The whole host (or, on the dev box, the whole WSL VM) was out of memory. Expect this one: no service container has a memory limit. The last line then starts `Out of memory:` |
| `constraint=CONSTRAINT_MEMCG` | A container hit its own memory limit (`--memory`, `mem_limit`). The last line starts `Memory cgroup out of memory:` |
| `task_memcg=.../docker/<id>` | The container the killed process ran in (step 3). A path without `docker/` is a process outside any container. |
| `Killed process <pid> (<name>)` | The process that died. `python3` is a segmentation server, the trainer or one of its data-loader workers; a Nornir worker is also `python3`, so step 3 tells them apart. |
| `anon-rss` | The killed process's own memory at the moment it died, in kB. |
| `oom_score_adj` | Its kill preference; 0 for every container today. |

`dmesg` shows the same lines, but only since the ring buffer last wrapped (on the dev box on 2026-12-07 it started
10 hours after the VM booted, filled with network messages), never from before the VM or host restarted, and with
`dmesg -T` the printed times can be minutes off (5 minutes on the dev box). Use the journal.

## 3. Name the container

Take the ID after `docker/` in `task_memcg` and look it up:

% check: skip runs on a host with Docker
```powershell
docker ps -a --no-trunc --format '{{.ID}} {{.Names}} {{.Status}}' | Select-String -Pattern '<id>'
```

On a Linux host: `docker ps -a --no-trunc --format '{{.ID}} {{.Names}} {{.Status}}' | grep <id>`.

No match means the container was removed or recreated since (a `stack.ps1 <stack> restart` or `rebuild` makes a new
ID). The kill still happened; compare the time with the stack's `Logs/<stack>/<stack>-before-<action>-<time>.log`
files ([Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md)).

## 4. Read each container's counter and flag

These say whether a container had a kill **since it last started**. They help when the kernel log has wrapped or a
host had no journal.

Every running container's `oom_kill` count, on the dev box:

% check: skip runs on the dev box
```powershell
docker ps --format '{{.Names}}' | Sort-Object | ForEach-Object {
  $e = docker exec $_ cat /sys/fs/cgroup/memory.events 2>&1 | Select-String '^oom_kill '
  '{0,-45} {1}' -f $_, $(if ($e) { $e.Line } else { 'no answer' })
}
```

On a Linux host:

```bash
for c in $(docker ps --format '{{.Names}}'); do
  printf '%-45s %s\n' "$c" \
    "$(docker exec "$c" grep '^oom_kill ' /sys/fs/cgroup/memory.events 2>/dev/null \
      || echo 'no answer')"
done
```

On the dev box on 2026-12-07 every running container answered `oom_kill 0`. And Docker's own record:

% check: skip runs on a host with Docker
```powershell
docker ps -a --format '{{.Names}}' | ForEach-Object {
  $f = '{{.Name}} status={{.State.Status}} exit={{.State.ExitCode}} oom={{.State.OOMKilled}}' +
    ' restarts={{.RestartCount}} started={{.State.StartedAt}}'
  docker inspect $_ --format $f
}
```

| You see | Means |
|---|---|
| `oom_kill 1` or more, container `Up` | A process inside was killed and the container kept running: a trainer data-loader worker, a Nornir worker, or the trainer's main process under its shell. |
| `oom=true`, `status=running` | The same, seen by Docker. Docker 29 sets the flag for any kill in the container, not only when its main process dies (tested 2026-12-07). |
| `oom=true`, `status=exited`, `exit=137` | The main process was killed and the container stopped. Only for a container with no restart policy. |
| `oom=false`, `exit=0`, `restarts=` above 0, `started=` just after the incident | Restarted by its policy since: the flag, the exit code and the counter were all reset. A segmentation server killed for memory looks like this. The kernel log (step 2) is the proof. |
| `no answer` | The container has no `cat` or `grep`, or the host uses cgroup v1. Rely on step 2. |

## 5. Decide what was lost and what to do

Match the killed process to the table "What each kill does" in
[Memory on the GPU host](../explanation/memory-on-the-gpu-host.md): it says what was lost (a
training run since its last save, one Nornir pair or stage, a segmentation model's cache) and who must be told. No
annotation or stored segmentation is lost by a memory kill.

Then find what used the memory. The kill names the victim, not the cause: the largest process dies first, whichever
workload filled the host.

1. List what ran in the window: a Nornir build (its log and the dashboard), a training run (`train.log`), new
   segmentation models started.
2. Compare their sizes with the host's: [Capacity of the services](../reference/capacity-of-the-services.md).
3. Fix the cause, not the victim:

| Host | Next page |
|---|---|
| Dev box | [Size the dev box's WSL VM memory and swap](size-the-dev-boxs-wsl-vm-memory-and-swap.md); [Run training and serving on one GPU safely](run-training-and-serving-on-one-gpu.md); for the local test SQL Server, [Check or change the test SQL Server's memory cap](check-or-change-the-test-sql-servers-memory-cap.md) |
| Linux compute host | [Swap and memory on a Linux compute host](../explanation/swap-and-memory-headroom-on-a-linux-compute-host.md); [Size a new compute host](size-a-new-compute-host.md) |

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `dmesg: read kernel buffer failed: Operation not permitted` | Ubuntu lets only root read the kernel buffer. | `sudo dmesg`, or the journal (step 2) with `sudo`. |
| `Hint: You are currently not seeing messages from other users and the system.` and no kernel lines | `journalctl` without `sudo` on a Linux host. | Add `sudo`. |
| `-- No entries --` | Nothing in that window, or the window is in the wrong time zone. | Widen `--since` and `--until`; the journal prints the host's local time. |
| `cat: 'C:/Program Files/Git/sys/fs/cgroup/memory.events': No such file or directory` | The command ran in Git Bash, which rewrote the path. | Run it in PowerShell, or prefix it with `MSYS_NO_PATHCONV=1`. |
| `cat: /sys/fs/cgroup/memory.events: No such file or directory` | The host uses cgroup v1. | Rely on the kernel log (step 2). |
| The kill's `task_memcg` ID matches no container | The container was recreated or removed since. | Step 3, the stack's `before-<action>` logs. |
