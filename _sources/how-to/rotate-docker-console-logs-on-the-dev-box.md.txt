---
page-kind: how-to
sources:
  - "%USERPROFILE%/.docker/daemon.json on the dev box (Docker Desktop's Docker Engine settings: builder and experimental only, no log-driver or log-opts)"
  - "docker info on the dev box (Docker Engine 29.9.3, Docker Desktop, WSL 2): LoggingDriver local"
  - "docker inspect HostConfig.LogConfig and Created of every container on the dev box, 2026-12-07: containers created up to 2026-10-08 use json-file with no options; from 2026-10-16 on, local; reverseproxy-app-1 json-file max-size 50m, max-file 5"
  - "A throwaway alpine container with /var/lib/docker/containers mounted read-only, 2026-12-07: local-logs/container.log plus container.log.1.gz to .4.gz per container, each rotated file 20 MB before compression; the largest log an exited json-file container's, about 2.3 GB; Identity's oldest kept console line three days old"
  - "D:/Docker/Builds/ReverseProxy/docker-compose.yml on the dev box (not in git: logging json-file, max-size 50m, max-file 5)"
  - "Viking:Servers/GrpcAnnotationService/docker-compose.yml (no logging: block; also run on the web host)"
  - "No compose file in Viking/Servers, Viking/docker-compose*.yml, Sam2Trainer, nornir/nornir-docker or connectomes-deploy sets logging: (grep, 2026-12-07)"
  - "connectomes-deploy:bootstrap-ubuntu.sh (Linux hosts: daemon.json log-driver json-file, max-size 50m, max-file 5)"
  - "connectomes-deploy:CLAUDE.md (service definitions and compose files stay in the Viking and Nornir checkouts)"
---

# Rotate Docker console logs on the dev box

Check that every container on the [dev box](../reference/host-layout.md#dev-box) keeps a bounded console log, find
the ones that don't, and know the compose change that bounds one service and who makes it.

A console log is what a container prints, the history `docker logs` reads. Unbounded, it grows inside Docker
Desktop's virtual disk until the system drive fills, and that space does not come back without compaction
([Free disk space on the dev box](free-disk-space-on-the-dev-box.md)). Bounded too tightly, the lines before an
incident are gone when you need them
([Read a container's logs and find why it restarted](read-a-containers-logs-and-find-why-it-restarted.md)).
Linux hosts: [Free disk space on a host](free-disk-space-on-a-host.md), step 6.

```{note}
Steps 1 to 3 were run on the dev box on 2026-12-07 and change nothing. Step 5 is a proposed change: it was not
applied, and no container was recreated.
```

## What the dev box does today

- **Docker Desktop sets no log options.** Its Docker Engine settings (`%USERPROFILE%\.docker\daemon.json`) hold no
  `log-driver` or `log-opts`.
- **The engine's default driver is `local` anyway.** `local` rotates by itself: the current file plus four
  compressed older ones, 20 MB each before compression, so at most about 100 MB of text per container.
- **The driver is fixed when a container is created.** Containers created before mid-October 2026 kept the old
  default, `json-file` with no limit, and keep it until they are recreated.
- **One compose file sets its own:** the legacy {term}`reverse proxy`, `json-file` with 50 MB × 5.

For the busiest service, Identity, 100 MB held three days of console output on 2026-12-07. Identity also writes its
own daily files in its log folder, so its history does not depend on the console log alone.

## 1. Check the engine default and Docker Desktop's settings

In PowerShell on the dev box:

% check: skip runs on the dev box
```powershell
docker info --format '{{.LoggingDriver}}'
Get-Content "$env:USERPROFILE\.docker\daemon.json"
```

`local` and a file without `log-driver` or `log-opts` is today's state. If `daemon.json` sets `log-opts`, those
apply to every container created after Docker Desktop restarted.

## 2. List each container's log driver

% check: skip runs on the dev box
```powershell
docker ps -aq | ForEach-Object { docker inspect --format '{{.Created}} {{.HostConfig.LogConfig.Type}} {{.HostConfig.LogConfig.Config}} {{.Name}} {{.State.Status}}' $_ } | Sort-Object
```

Each line starts with the creation time, then the driver and its options (`map[]` means none).

## 3. Measure the log files

The files are inside the Docker Desktop VM. A throwaway container with the folder mounted read-only lists them:

% check: skip runs on the dev box
```powershell
docker run --rm -v /var/lib/docker/containers:/c:ro alpine sh -c 'du -k /c/*/*-json.log /c/*/local-logs/* 2>/dev/null | sort -n | tail -n 10'
docker ps -a --no-trunc --format '{{.ID}} {{.Names}}'
```

The folder name is the container ID; match it with the second command. Run this from PowerShell, not Git Bash,
which rewrites `/var/lib/...` into a Windows path.

## 4. Decide for each container

| Driver and options | What it means | What to do |
|---|---|---|
| `local`, `map[]` | Rotates at 20 MB, keeps 5 files. | Nothing, unless the service needs a longer history (step 5). |
| `json-file` with `max-size` and `max-file` | Rotates at its own limits. | Nothing. |
| `json-file`, `map[]`, running | Grows without limit. | Its owner recreates it at the next deploy; it then gets `local`. If it can't wait, the owner adds a `logging:` block (step 5). |
| `json-file`, `map[]`, exited | Its log stays on disk as long as the container exists. On 2026-12-07 one exited container held a 2.3 GB log. | Its owner decides whether to remove the container (`docker container rm <name>`), which deletes the log with it. |

Recreating or removing a container is a change to a running service: it goes to the service's owner, not into a
check like this one.

## 5. Bound one service in its compose file

Add a `logging:` block under the service. This is the change for the gRPC annotation service in
`Viking\Servers\GrpcAnnotationService\docker-compose.yml`, with the same limits the Linux hosts' `daemon.json`
uses:

% check: skip proposed change, not applied
```diff
   grpc-annotation-service:
     ...
     image: ${VIKING_ANNOTATION_IMAGE:-viking-annotation:latest}
     restart: unless-stopped
+    logging:
+      driver: json-file
+      options:
+        max-size: "50m"
+        max-file: "5"
     env_file:
```

- **It overrides the host default on every host that runs this file.** This compose file also runs on the web host,
  where it would replace that host's `daemon.json` limits for this service.
- **It takes effect when the container is recreated**, at the owner's next deploy. Then check it:
  `docker inspect --format '{{.HostConfig.LogConfig}}' <container>`.
- **`local` keeps more per megabyte** (compressed, not plain JSON). Keep `json-file` where people read the file
  directly; [Free disk space on a host](free-disk-space-on-a-host.md) does.
- **One block per service is repetition.** If several services need it, propose one host-wide setting instead (below)
  rather than the same block in many files.

Who commits it: the repo that owns the compose file.

| Compose file | Owner |
|---|---|
| `Viking\Servers\...` (annotation, section correction, Identity dev test, proxy, certificates) | The Viking session, on Viking `dev` |
| `Sam2Trainer\docker\...`, `Sam2Trainer\SegmentationServer\...` | The Sam2Trainer session |
| `nornir\nornir-docker\...` (dashboard, build) | The Nornir session |
| `D:\Docker\Builds\...` (legacy deploys, not in git) | The service's owner edits it on the dev box; the lasting fix is [moving the service to its stack](move-a-dev-box-service-to-its-stack.md). |

The host-wide alternative is `log-driver` and `log-opts` in Docker Desktop's Settings > Docker Engine. That is a host
setting for the dev box's owner: Docker Desktop restarts, every container stops (plan it like
[Update Docker Desktop on the dev box safely](update-docker-desktop-on-the-dev-box-safely.md)), and only containers
created afterwards get it.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `unknown log opt '<option>' ...` when the container is created | An option that driver does not have, or a typo. | Both `local` and `json-file` take `max-size`, `max-file` and `compress`. Fix the block and deploy again. |
| `Error response from daemon: configured logging driver does not support reading` | The container logs to a driver `docker logs` can't read (`none`, `syslog`). | Read the logs where that driver sends them, or use `local` or `json-file`. |
| `docker inspect` still shows `map[]` after the compose change | The container was not recreated; `docker restart` keeps the old settings. | The owner recreates it (`up -d --force-recreate` through their deploy). |
| The log before an incident is already gone | It rotated out: 100 MB under `local`, 250 MB under 50 MB × 5. | Save the log before restarting next time ([Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md)); raise `max-file` for that service if it keeps happening. |
| C: does not get space back after a large log is removed | The space is freed inside Docker Desktop's virtual disk, not on C:. | [Check and compact the WSL virtual disk](check-and-compact-the-wsl-virtual-disk.md), in a window. |
