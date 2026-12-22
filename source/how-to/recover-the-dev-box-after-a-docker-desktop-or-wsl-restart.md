---
page-kind: how-to
sources:
  - "Sam2Trainer:docker/compose.cursor-dev.yaml (galleries, gallery-router and annotation-gallery-certbot-renewer restart: unless-stopped; cursor-dev restart: unless-stopped since a63fd99; gallery data binds from SAM2_LOCAL_DATA_HOST_TEM/SEM)"
  - "Sam2Trainer:docker/run-cursor-dev.ps1 (compose up -d of the lasting trainer; its help text still says no restart policy, a63fd99 gave the service one)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/healthcheck.py"
  - "nornir:nornir-docker/compose.dashboard.yaml (mosquitto and nornir-dashboard restart: unless-stopped)"
  - "nornir:nornir-docker/compose.cursor-dev.yaml (Nornir dev containers: no restart key)"
  - "D:/Docker/Builds/IdentityServer/docker-compose.legacy.yml on the dev box (not in git: identity-all-services unless-stopped; health check start_period 960 s)"
  - "Dev box, read-only: docker inspect of viking-certs-viking-certs-1 (restart policy unless-stopped); D:/Docker/Run/viking-certs/compose.workstation.yaml"
  - "D:/Docker/Builds/SegmentationServer/docker-compose.legacy.yml and docker-compose.models.yml (not in git: every model service and segmentation-certbot-renewer unless-stopped; TLS wait 120 s; health check python3 -m segmentation_server.healthcheck, start_period 600 s)"
  - "D:/Docker/Builds/SectionCorrectionService/docker-compose.legacy.yml (not in git: unless-stopped; corrections and cache bound from \\\\wsl.localhost\\Ubuntu\\srv\\viking\\section-correction; no health check)"
  - "D:/Docker/Builds/ReverseProxy/docker-compose.yml (not in git: unless-stopped)"
  - "Viking:Servers/GrpcAnnotationService/docker-compose.yml, docker-compose.test-identity.yml and D:/Docker/Builds/GrpcAnnotationService/rc1.https-only.override.yml (compose projects viking-annotation-rc1, -rc2 and viking-annotation; docker inspect 2026-12-06: all unless-stopped, health check only on viking-annotation-sql, start_period 20 s)"
  - "Docker Desktop settings-store.json (AutoStart) and docker desktop --help (status, start)"
  - "Read-only checks on the dev box, 2026-12-06: docker ps -a, docker inspect restart policies, docker desktop status, wsl -l -v, the health and certificate commands on this page"
---

# Recover the dev box after a Docker Desktop or WSL restart

Check, in order, that the services on the [dev box](../reference/host-layout.md#dev-box) came back after Windows, Docker Desktop or WSL restarted,
and find the ones that do not come back by themselves.

The dev box runs the working Identity (sign-in for everyone), the gRPC annotation services for RC1 and RC2, the
test stack, segmentation models, a section-correction
service, the TEM and SEM mask galleries, the SAM2 training container and the Nornir {term}`dashboard`, all in Docker Desktop.
They are legacy deploys, not `stack.ps1` stacks; the Linux hosts have their own page:
[Recover a host after a reboot or power cut](recover-a-host-after-a-reboot.md).

Every step below only reads. Where a step finds a fault, it links to the page that fixes it.

```{note}
The checks were run on the dev box while everything was up (2026-12-06). No restart was made for this page, so
the start-up times are the health-check limits from the compose files, not measured times.
```

## What comes back by itself

Docker Desktop's engine runs in WSL. A Windows restart, a Docker Desktop restart, an update of either, and
`wsl --shutdown` all stop every container on the dev box. When the engine starts again, Docker restarts each
container whose restart policy is `unless-stopped`, unless someone had stopped it by hand before.

| Container | Restart policy | After the restart |
|---|---|---|
| `reverseproxy-app-1` (the reverse proxy for the dev box's public names) | `unless-stopped` | Starts by itself. |
| `identityserver-identity-all-services-1` | `unless-stopped` | Starts by itself, then waits for SQL Server; healthy within 16 minutes (`start_period` 960 s). |
| `viking-certs-viking-certs-1` (the certificate renewer for Identity's names) | `unless-stopped` | Starts by itself and runs a renewal check at start ([Renew the Identity certificate](renew-the-identity-certificate.md)). |
| `viking-segmentation-<model>-1`, `segmentation-certbot-renewer` | `unless-stopped` | Starts by itself; waits up to 120 s for its certificate and up to 10 minutes to load the model. |
| `viking-annotation-rc1-grpc-annotation-service-1`, `viking-annotation-rc2-grpc-annotation-service-1` (gRPC annotation for RC1 on port 5011 and RC2 on 5013) | `unless-stopped` | Start by themselves. They have no health check, so `Up` does not show that they reach SQL Server. |
| `viking-annotation-sql`, `annotation-test-stack-grpc-annotation-service-1` (the {term}`test stack`'s SQL Server and annotation server, port 5019; the annotation server keeps its old name, `viking-annotation-grpc-annotation-service-1`, until `Start-AnnotationTestStack.ps1` next runs) | `unless-stopped` | Start by themselves; the SQL Server is healthy within seconds (`start_period` 20 s). |
| `viking-section-correction-service-1`, `section-correction-certbot-renewer` | `unless-stopped` | Starts by itself; needs the Ubuntu distribution (its data is under `\\wsl.localhost\Ubuntu\srv\viking\section-correction`). |
| `sam2-trainer-annotation-gallery-tem-1`, `-sem-1`, `gallery-router`, `annotation-gallery-certbot-renewer` | `unless-stopped` | Start by themselves. A gallery whose WSL mirror is not reachable yet exits and is started again. |
| `nornir-dashboard-nornir-dashboard-1`, `nornir-dashboard-mosquitto-1` | `unless-stopped` | Start by themselves. |
| `sam2-trainer-cursor-dev-1` (the SAM2 trainer) | `unless-stopped` | Starts by itself, with TensorBoard. A training run that was going in it is **not** resumed: that is a decision for the run's owner. |
| Nornir dev containers (`nornir-docker-cursor-dev-1` and similar) | none | Stay stopped until the editor or their script starts them. |

Docker Desktop itself starts only when the account that runs it **signs in** to Windows ("Start Docker Desktop when
you sign in" is on). After a Windows reboot nothing on this list runs until that account has signed in.

A training run in the trainer was killed without a save; up to 200 optimizer steps since the last `last.pt` are
trained again after the resume.

## 1. Docker Desktop and WSL

In PowerShell on the dev box:

% check: skip runs on the dev box
```powershell
docker desktop status
wsl -l -v
```

Normal: `Status running`, and both `Ubuntu` and `docker-desktop` are `Running`. Ubuntu holds the galleries' mirrors
and the correction service's files; `docker-desktop` is the engine.

| What you see | Do |
|---|---|
| `docker desktop status` fails or is not `running` | Docker Desktop has not started: sign in as the account that runs it, or start it from the Start menu. |
| `Ubuntu` is `Stopped` | Any WSL command starts it (`wsl -d Ubuntu -- true`). Then wait one minute and go on; the galleries and the correction service retry by themselves. |
| `/mnt/y` is empty in Ubuntu | The NAS was not up when WSL started: [Mount the NAS in WSL for the training mirror](mount-the-nas-in-wsl-for-the-training-mirror.md), **Troubleshooting**. |

## 2. What is running and what is not

% check: skip runs on the dev box
```powershell
docker ps -a --format '{{.Names}}\t{{.Status}}' | Sort-Object
```

Compare with the table above. `Up ... (healthy)` or `Up ... (health: starting)` is normal for the first minutes.
`Restarting`, `(unhealthy)` after the start-up time, or `Exited` on a container with a restart policy is not: read
its log (`docker logs --tail 100 <name>`) and go to the step for that service.

A container with a restart policy that is `Exited` was stopped by hand before the restart. Ask whoever stopped it
before starting it again.

## 3. Identity

Check Identity first: every other service's users sign in through it.

% check: skip runs on the dev box
```powershell
docker ps --filter name=identity --format '{{.Names}} {{.Status}}'
Invoke-WebRequest https://identity.codepharm.net:5001/.well-known/openid-configuration -UseBasicParsing | Select-Object StatusCode
```

Normal: `identityserver-identity-all-services-1` is `Up ... (healthy)` and the discovery document answers `200`.
`(health: starting)` for up to 16 minutes means it is waiting for SQL Server; its log shows
`... not ready yet (<n>s/900s)`. After that, the fixes are on
[Recover a host after a reboot or power cut](recover-a-host-after-a-reboot.md), step 5, and
[Update the Identity server safely](update-the-identity-server-safely.md).

## 4. Galleries

% check: skip runs on the dev box
```powershell
curl.exe -s http://127.0.0.1:8081/health
curl.exe -s http://127.0.0.1:8082/health
docker ps -a --filter name=gallery --format '{{.Names}}\t{{.Status}}'
```

Normal: each gallery answers `{"ok": true}` and `gallery-router` is `Up`. The checks through the router, and what to
do when a gallery keeps restarting (`no volumes in GALLERY_VOLUME_DIR=/data-local`):
[Operate the training container and the galleries](operate-the-training-container-and-the-galleries.md), **Check
them** and **Troubleshooting**.

## 5. Segmentation and section correction

1. Segmentation. Each model container reports its own health, which is the server's own check:

   % check: skip runs on the dev box
   ```powershell
   docker ps -a --filter name=viking-segmentation --format '{{.Names}}\t{{.Status}}'
   docker exec viking-segmentation-<model>-1 python3 -m segmentation_server.healthcheck
   ```

   Normal: `Up ... (healthy)`; the second command prints nothing (a Python `RuntimeWarning` line is harmless) and
   exits 0. Otherwise it prints `segmentation server is not healthy: <reason>`. A model that stays `Restarting`
   usually has no certificate yet or no GPU: [Segmentation server error messages](../reference/segmentation-server-error-messages.md)
   and [Operate the segmentation server](operate-the-segmentation-server.md), **Check the GPU**.

2. Section correction. The container has no health check; its log shows whether it started:

   % check: skip runs on the dev box
   ```powershell
   docker logs viking-section-correction-service-1 2>&1 | Select-String 'Now listening|Application started' | Select-Object -Last 3
   ```

   Normal: `Now listening on: https://[::]:443` and `Application started.` from the last start. Lines like
   `no correction for section <n> in '<volume>' ...` are normal answers to Viking, not faults.

## 6. Certificates

The renewers on the dev box restart with everything else. Check that each still holds a valid certificate. Identity's
is held by `viking-certs`:

% check: skip runs on the dev box
```powershell
docker exec viking-certs-viking-certs-1 certbot certificates 2>&1 | Select-String 'Certificate Name|Expiry'
foreach ($r in 'segmentation', 'section-correction', 'annotation-gallery') {
  docker exec "$r-certbot-renewer" certbot certificates 2>&1 | Select-String 'Certificate Name|Expiry'
}
```

Normal: every `Expiry Date` line reads `VALID: <n> days` with 30 days or more. A restart does not change the
certificates; if one is short, see [Check the services each day](check-the-services-each-day.md), step 5, which also
checks what each public name actually serves.

## 7. The training container and the people who use it

1. Check whether a run was going (its owner knows; the dashboard row stopped updating at the restart):

   % check: skip runs on the dev box
   ```powershell
   docker ps -a --filter name=sam2-trainer-cursor-dev --format '{{.Names}}\t{{.Status}}'
   ```

   `Up <n> minutes` matching the restart (or `Exited (...) <n> minutes ago`) means a run may have been killed.

2. Tell the run's owner. They resume from the last save
   ([Run training and serving on one GPU safely](run-training-and-serving-on-one-gpu.md)). Before the resume,
   [Fix a broken /storage4 mount in the training container](fix-a-broken-storage4-mount-in-the-training-container.md),
   step 1, checks that the new container has its NAS share.
3. If users saw sign-in, segmentation or the galleries go down, tell them they are back
   ([Tell users about a change](tell-users-about-a-change.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `error during connect: ... open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.` from any `docker` command | Docker Desktop's engine is not running. | Step 1. |
| Every container is `Exited` and `docker desktop status` is `running` | They were stopped by hand (`docker stop`, Docker Desktop's stop button) before the restart. | Ask who stopped them; start each with its own deploy ([Operate the training container and the galleries](operate-the-training-container-and-the-galleries.md), [Update the Identity server safely](update-the-identity-server-safely.md)). |
| A gallery or the correction service `Restarting`, log mentions `/data-local` or `/corrections` | Ubuntu was not running yet when Docker started it. | Step 1; it recovers on the next retry. |
| `(health: starting)` on Identity after 16 minutes, then `(unhealthy)` | SQL Server did not answer for 15 minutes. | [Recover a host after a reboot or power cut](recover-a-host-after-a-reboot.md), step 5. |
| A segmentation model `(unhealthy)`; `nvidia-smi` fails in the container | The NVIDIA driver on Windows did not load or was updated. | [Operate the segmentation server](operate-the-segmentation-server.md), **Check the GPU**. |
| WSL commands fail with `ERROR_SHARING_VIOLATION` or the Ubuntu disk is read-only | The drive under the WSL disk is full. | [Check and compact the WSL virtual disk](check-and-compact-the-wsl-virtual-disk.md) and [Free disk space on the dev box](free-disk-space-on-the-dev-box.md). |
