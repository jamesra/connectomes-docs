---
page-kind: how-to
sources:
  - "Sam2Trainer:docker/compose.cursor-dev.yaml (services cursor-dev, annotation-gallery-tem, annotation-gallery-sem, gallery-router, annotation-gallery-certbot-renewer; ports; restart policies; required settings)"
  - "Sam2Trainer:docker/run-cursor-dev.ps1 (compose up -d cursor-dev, c274bda)"
  - "Sam2Trainer:docker/docker-build.ps1 (build, then up -d cursor-dev, the galleries and gallery-router)"
  - "Sam2Trainer:docker/sam2-modality.ps1 (one modality at a time, replace prompt, active.conf and router reload, error messages)"
  - "Sam2Trainer:docker/gallery-router/gallery.conf (names, redirect, upstreams)"
  - "Sam2Trainer:docker/cursor-dev-entry.sh (TensorBoard on 6006, CIFS mounts, MQTT)"
  - "Sam2Trainer:docker/example.TEM.env, docker/example.SEM.env"
  - "Sam2Trainer:annotation-gallery/server.py (/health, require_registry, segmentation-server sync at start, error replies)"
  - "Sam2Trainer:annotation-gallery/identity.py (required settings)"
  - "Sam2Trainer:docker/example.cursor-dev.run.env (gallery keys, commented out)"
  - "Sam2Trainer:README.md (One-time machine layout, required gallery keys; Build; Run / Dev Container; Gallery hostnames, certificate and access)"
  - "Sam2Trainer:.cursor/skills/sam2trainer-startup/SKILL.md (Where things are; Touching a run)"
---

# Operate the training container and the galleries

Start, stop and check the SAM2 training container and the TEM and SEM mask galleries, switch the trainer between TEM
and SEM, and know what each outage stops.

Both run on the [dev box](../reference/host-layout.md#dev-box) from the {term}`Sam2Trainer` checkout (`docker\compose.cursor-dev.yaml`); neither is a
`stack.ps1` stack. How to train: [Train a segmentation model](train-a-segmentation-model.md). How to pause a run
safely: [Run training and serving on one GPU safely](run-training-and-serving-on-one-gpu.md). How reviewers use the
galleries: [Review masks in the segmentation gallery](review-masks-in-the-segmentation-gallery.md).

```{warning}
Most steps here follow the scripts and the Compose file; they were not run while this page was written, because
starting or stopping these containers interrupts a run or a reviewer. The health checks in **Check them** were run
read-only on the dev box (2026-12-06). A training run belongs to whoever started it: ask them before you stop
the training container.
```

## What runs

| Container | What it does | Host port | Restarts by itself |
|---|---|---|---|
| `sam2-trainer-cursor-dev-1` | The trainer (`sam2-em-train`, `sam2-em-eval`) and TensorBoard. One modality at a time. | `8060` (TensorBoard) | Yes (the container and TensorBoard; a run inside it does not restart) |
| `sam2-trainer-annotation-gallery-tem-1` | TEM gallery: mask review, converter (`/converter/`), gold sets (`/gold/`) | `127.0.0.1:8081` (plain HTTP, this machine only) | Yes |
| `sam2-trainer-annotation-gallery-sem-1` | SEM gallery, the same for SEM | `127.0.0.1:8082` | Yes |
| `gallery-router` | TLS front door for `tem.gallery.<domain>`, `sem.gallery.<domain>` and `gallery.<domain>` | `8442` (HTTPS only) | Yes |
| `annotation-gallery-certbot-renewer` | Renews the galleries' certificate and restarts `gallery-router` after a renewal | none | Yes |

- The TEM and SEM galleries always run side by side, each on its own training-data mirror. Only the bare
  `gallery.<domain>` name follows the trainer: it redirects to the gallery of the modality the trainer was last
  started with.
- The plain-HTTP ports 8081 and 8082 are for checks on this machine. Sign-in needs the HTTPS names.
- The reverse proxy sends the three gallery names to port 8442 ([Ports and remote access](../reference/ports-and-remote-access.md)).

## What each outage stops

| Down | What stops | What keeps working |
|---|---|---|
| Training container | The run in it. Work since its last save is lost unless it was paused first (up to 200 optimizer steps). TensorBoard and the run's dashboard row stop updating. | Segmentation in Viking (its own containers), both galleries. |
| One gallery | Review, converter and gold sets for that modality; its name answers `502 Bad Gateway`. Reviewers' approve and reject lists stay as they were. | The other gallery, training (it reads the lists already written), Viking. |
| `gallery-router` | All three gallery names. | The galleries themselves (only on 8081 and 8082), training, Viking. |
| Certificate renewer | Nothing at once. The certificate expires within 90 days and browsers then refuse the galleries. | Everything until then. Checked in [Check the services each day](check-the-services-each-day.md). |
| Segmentation server the galleries call | The **SAM2** badge after **Refresh mask** (the refresh itself still works), converter builds, delivery of retraced outlines to the server. A gallery resends undelivered traces when it next starts. | Approve, reject, gold sets, training. |
| Identity server | Sign-in to both galleries (`identity unavailable`). | Training, and reviewers already signed in until their session ends. |
| The NAS mount in the training container | Checkpoint and TensorBoard writes (`/storage4`); the run fails at its next save. | The galleries (they read the WSL mirror). |

After a reboot or a Docker Desktop restart the galleries, router and renewer come back by themselves, and so does the training
container (with TensorBoard and, when `SAM2_CARD_SCORER_CHECKPOINT` is set, the card scorer); a training run that was going in it does not
resume. Docker restarts the container with the settings it was created with, so create it with the net-mounts override for `/storage4`
to mount at boot too; when the NAS is not reachable yet the mount step exits 1 and Docker retries. A gallery whose WSL data folder is not ready at that moment exits and is started again by Docker
(see **Troubleshooting**).

## Check them

On the dev box:

```powershell
docker ps -a --filter label=com.docker.compose.project=sam2-trainer --format '{{.Names}}\t{{.Status}}\t{{.Ports}}'
docker ps -a --filter name=gallery --format '{{.Names}}\t{{.Status}}'
curl.exe -s http://127.0.0.1:8081/health
curl.exe -s http://127.0.0.1:8082/health
```

Each gallery answers `{"ok": true}`. To check the router as a browser reaches it, put your gallery domain in place
of `<domain>`:

```powershell
curl.exe -sk --resolve tem.gallery.<domain>:8442:127.0.0.1 https://tem.gallery.<domain>:8442/health
curl.exe -sk -o NUL -w "%{http_code} %{redirect_url}" --resolve gallery.<domain>:8442:127.0.0.1 https://gallery.<domain>:8442/
```

The first answers `{"ok": true}`; the second `302` and the gallery the bare name points at.

TensorBoard answers only while the training container runs:

```powershell
curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:8060/
```

`200` is up; `000` means nothing listens.

## Start the training container

Use this for a training run: the container keeps running when you close the terminal, and it publishes TensorBoard
on port 8060.

1. Check that no run of the other modality is active ([Watch a training run's health](watch-a-training-runs-health.md),
   step 1). Starting the other modality stops that container.
2. From the folder that holds the machine-local build settings:

   ```powershell
   Set-Location D:\Docker\Builds\sam2-trainer
   & D:\src\git\Sam2Trainer\docker\docker-build.ps1 TEM
   ```

   Use `SEM` for SEM. The script builds `sam2-trainer:dev` (from the cache when nothing changed), then starts the
   training container, both galleries and `gallery-router`, and points `gallery.<domain>` at that modality.
3. Check it: `docker ps` lists `sam2-trainer-cursor-dev-1` as `Up`, and
   `docker logs --tail 20 sam2-trainer-cursor-dev-1` shows `cursor-dev-entry: tensorboard started`.

```{important}
When the image has changed, step 2 recreates a running training container, which ends its run without a save.
Pause the run first ([Run training and serving on one GPU safely](run-training-and-serving-on-one-gpu.md)).
A rebuild that changes nothing leaves the container running.
```

To start only the training container (no galleries, no image build), use `run-cursor-dev.ps1`:

```powershell
& D:\src\git\Sam2Trainer\docker\run-cursor-dev.ps1 -Modality TEM
```

It starts the same lasting `sam2-trainer-cursor-dev-1` (`docker compose up -d`, TensorBoard
on host port 8060), and leaves a running trainer of that modality alone. Open a shell with
`docker exec -it sam2-trainer-cursor-dev-1 bash`.

## Switch the trainer between TEM and SEM

TEM and SEM share the training container's ports and project, so only one runs at a time.

1. Pause the run in the running container and wait for its save
   ([Run training and serving on one GPU safely](run-training-and-serving-on-one-gpu.md), **Pause a run**).
2. Start the other modality as above (`docker-build.ps1 SEM`). The script warns
   `A TEM trainer is running: ...` and asks whether to replace it. Answer **Yes**.
3. Check that `gallery.<domain>` now redirects to the SEM gallery (**Check them**).

The script cannot ask in a non-interactive session; it stops with `Cannot prompt in a non-interactive session`.
Run it in an interactive PowerShell.

## Start or restart the galleries alone

From the Sam2Trainer checkout. Compose needs a modality file even for the galleries, because it reads the whole
file; either one will do:

```powershell
Set-Location D:\src\git\Sam2Trainer
docker compose --env-file docker\.env --env-file D:\Docker\Run\sam2-dev\TEM.env -f docker\compose.cursor-dev.yaml up -d --no-build annotation-gallery-tem annotation-gallery-sem gallery-router
```

This leaves the training container alone and does not change where `gallery.<domain>` points.

- After a change to `docker\gallery-router\gallery.conf`: `docker exec gallery-router nginx -t`, then
  `docker exec gallery-router nginx -s reload`.
- After a change to `docker\.env` (Identity URLs, client secrets, permissions): run the `up -d` line again;
  Compose recreates the containers whose settings changed.
- Certificate moves: [Move a dev box service to viking-certs](move-a-dev-box-service-to-viking-certs.md).

## Stop them

- **Training container:** pause the run first, then `docker stop sam2-trainer-cursor-dev-1`. It stays stopped,
  also after a reboot. Start it again as in **Start the training container**, then resume the run.
- **One gallery:** `docker stop sam2-trainer-annotation-gallery-tem-1` (or `-sem-1`). It stays stopped until you
  start it (`docker start ...` or the `up -d` line); tell reviewers first
  ([Tell users about a change](tell-users-about-a-change.md)).
- **Router:** `docker stop gallery-router` takes all three names offline. `docker start gallery-router` brings
  them back.

Stopping a gallery changes no training data, review list or annotation.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `set SAM2_MODALITY via TEM.env or SEM.env (pass --env-file <Modality>.env)` | Compose was started without a modality file (for example by the editor's **Reopen in Container**). | Start with `docker-build.ps1 TEM` or add `--env-file D:\Docker\Run\sam2-dev\TEM.env`; attach the editor to the running container. |
| `No training data selected for TEM: ...\current is missing. In WSL run scripts/WSL/sync_training_data.sh <version>.` | The modality's mirror has no `current` link. | Mirror a training set ([Train a segmentation model](train-a-segmentation-model.md), step 2). |
| `Missing ...\docker\.env (Compose substitution).` or `Missing compose.net-mounts.override.yaml under ...` | The machine-local settings are not in place. | The Sam2Trainer README, **One-time machine layout**. |
| `Left <container> (TEM) running. Nothing was changed.` | You answered **No** to replacing the other modality. | Nothing to fix; pause that run first if you meant to switch. |
| `Ignoring container <id>: docker ps lists it but docker inspect fails` | Stale Docker state after a crash. | `docker rm -f <id>` as the message says, or restart Docker Desktop. |
| Gallery log: `annotation-gallery: no volumes in GALLERY_VOLUME_DIR=/data-local; the data bind is missing or empty, exiting`, and the gallery keeps restarting | Docker started it before the WSL mirror was reachable. | Usually clears on the next restart. If not, check that the WSL distribution runs and the mirror path in `docker\.env` (`SAM2_LOCAL_DATA_HOST_TEM` or `_SEM`) exists. |
| `set GALLERY_SESSION_SECRET ...`, `set VIKING_IDENTITY_URL (the Identity issuer URL) in docker/.env`, `set SAM2_LOCAL_DATA_HOST_TEM in docker/.env ...` or `copy VIKING_GALLERY_TEM_CLIENT_SECRET from the Identity host secrets.env into docker/.env ...` when Compose starts | A key the galleries need is unset in `docker\.env` (on the dev box a hard link to `D:\Docker\Run\sam2-dev\.env`). The example file lists them commented out: `GALLERY_SESSION_SECRET`, `VIKING_GALLERY_TEM_CLIENT_SECRET`, `VIKING_GALLERY_SEM_CLIENT_SECRET`, `VIKING_IDENTITY_URL`, `VIKING_IDENTITY_API_URL`, `SAM2_LOCAL_DATA_HOST_TEM` and `SAM2_LOCAL_DATA_HOST_SEM`. | Set the key the message names in `docker\.env` ([Accounts and tokens](accounts-and-tokens.md)); never commit it. |
| A gallery name answers `502 Bad Gateway` | That gallery container is down or restarting. | **Check them**; start it. |
| All gallery names fail; 8081 and 8082 answer | `gallery-router` is down, or it cannot load its certificate. | `docker logs --tail 50 gallery-router`; certificate errors: [Move a dev box service to viking-certs](move-a-dev-box-service-to-viking-certs.md), **Troubleshooting**. |
| `http://127.0.0.1:8060` does not answer | The training container is stopped. | Start it ([Start the training container](#start-the-training-container)). |
| `gallery.<domain>` opens the wrong modality | The redirect follows the modality the trainer was last started with. | Use `tem.gallery.<domain>` or `sem.gallery.<domain>` directly. |
