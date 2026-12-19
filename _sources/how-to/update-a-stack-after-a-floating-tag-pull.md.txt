---
page-kind: how-to
sources:
  - "connectomes-deploy:stack.ps1 (Invoke-ComposeStack: pull = compose pull --ignore-buildable plus Get-RegistryBuildServices; restart = up -d --force-recreate --remove-orphans; rebuild = build --pull, then up -d --force-recreate; Save-StackConsoleLog before restart, rebuild and down; Invoke-OnTargets: -Images ghcr pulls before up, rebuild and restart; Write-StaleServiceWarning; script stacks: nornir-build restart = docker restart, rebuild = remove and up)"
  - connectomes-deploy:stacks.psd1
  - connectomes-deploy:.cursor/skills/operate-web-host/SKILL.md
  - "nornir:.cursor/skills/deploy-connectomes/SKILL.md"
  - "nornir:nornir-docker/docker-pull.ps1"
  - "Viking:Servers/proxy/docker-compose.yml (nginx:${PROXY_NGINX_TAG:-stable})"
  - "Viking:Servers/docs/docker-compose.yml (nginx:${DOCS_NGINX_TAG:-stable}; alpine/git pinned)"
  - Viking:deploy/examples/example.viking-annotation.run.env
  - Viking:deploy/examples/example.viking-corrections.run.env
  - Viking:deploy/examples/example.viking-identity.run.env
  - Viking:deploy/examples/example.viking-certs.run.env
  - Sam2Trainer:deploy/examples/example.viking-segmentation.run.env
  - "Read-only checks on the dev box, 2026-12-06: docker info (containerd image store), docker inspect and docker image inspect of gallery-router (nginx:1.30-alpine), nornir-dashboard-mosquitto-1 (eclipse-mosquitto:2) and nornir23-f2 (ghcr.io/jamesra/nornir:prod-1.7.35), docker buildx imagetools inspect of the same tags. Nothing was pulled or recreated for this page; the web host and compute host commands were not run."
---

# Update a stack after a floating-tag pull and confirm the container moved

Pull the newer image behind a tag that moves (`nginx:stable`, `ghcr.io/...:latest`, `nornir:cupy`), recreate the
stack's containers on it, and prove with the image digest that each container now runs what was pulled.

A pull changes only the tag. The running container keeps the image it was created from until it is recreated, so a
"deployed" fix can sit unused on the host. Run this page after any pull, and before you tell anyone a new image is
live. Which image every container runs today, read-only: [Find which build each service container
runs](find-which-build-each-service-container-runs.md). A pull for a security advisory: [Apply a security fix to a
container image](apply-a-security-fix-to-a-container-image.md) (it adds the version checks inside the container).

`stack.ps1` commands run on the [dev box](../reference/host-layout.md#dev-box) in PowerShell 7. "On the host" means
a bash shell on the web host or compute host ([Ports and remote access](../reference/ports-and-remote-access.md)).
`<c>` is a container name that `stack.ps1 <stack> ps -Target <host>` prints, for example
`viking-proxy-viking-proxy-1`. The steps use `viking-proxy` on the web host; put in your stack and host.

## Which stacks follow a floating tag

| Stack | Image | Floats when | New image arrives by |
|---|---|---|---|
| `viking-proxy` | `nginx:${PROXY_NGINX_TAG:-stable}` | Always, unless the run env sets a fixed `PROXY_NGINX_TAG` | `stack.ps1 viking-proxy pull` |
| `viking-docs` | `nginx:${DOCS_NGINX_TAG:-stable}` (its `alpine/git` side container is pinned) | Unless `DOCS_NGINX_TAG` is fixed | `stack.ps1 viking-docs pull` |
| `viking-annotation`, `viking-corrections`, `viking-identity`, `viking-certs` | `<stack>:latest`, built on the host (these images are not published on GHCR) | Never | `rebuild`: [Deploy and update stacks](deploy-and-update-stacks.md) |
| `viking-segmentation` | `<stack>:latest` built on the host by default; `ghcr.io/jamesra/viking-segmentation-server:latest` when the run env's image variable names it | Only with a `ghcr.io/...:latest` image variable | `stack.ps1 <stack> pull`. A host-built image moves with `rebuild` instead. |
| `nornir-build` (compute host) | `nornir:cupy`, `nornir:prod` | Always: `docker-pull.ps1` re-tags the newest release | `stack.ps1 nornir-build pull`, then `rebuild` (step 4) |

The image variables per stack are listed in [Roll back an image](roll-back-an-image.md), step 2.

## 1. Note what runs now

On the host:

```bash
docker inspect <c> --format '{{.Image}}' | tee ~/before-pull-<c>.txt
docker inspect <c> --format '{{.Config.Image}}'
```

The first line is the image ID the container runs; keep it to compare in step 5 and to roll back to. The second is
the tag it was created from.

## 2. Check that the registry has something newer

```bash
docker buildx imagetools inspect <tag> --format '{{.Manifest.Digest}}'
docker image inspect "$(cat ~/before-pull-<c>.txt)" --format '{{json .RepoDigests}}'
```

The first line is the digest the registry serves for the tag today. If it appears in the second line's list
(`<repository>@sha256:...`), the host already runs it: stop here. On the dev box on 2026-12-06, `nginx:1.30-alpine`
and `eclipse-mosquitto:2` had moved on the registry since they were pulled; `ghcr.io/jamesra/nornir:prod-1.7.35`
had not.

## 3. Pull

```powershell
stack.ps1 viking-proxy pull -Target web
```

`pull` runs `compose pull --ignore-buildable`, then pulls the services that have a build section but whose image
variable names a registry (`VIKING_SEGMENTATION_IMAGE=ghcr.io/...`). Services with a local-only image name are never
pulled, so a host-built image is not replaced by an unrelated Docker Hub image. For `nornir-build` it runs
`nornir-docker/docker-pull.ps1`.

Check the host now has the registry's digest under the tag (on the host):

```bash
docker image inspect <tag> --format '{{json .RepoDigests}}'
```

The digest from step 2 must be in the list. The container has not changed yet.

## 4. Recreate the containers

```powershell
stack.ps1 viking-proxy up -Target web
```

| Stack kind | Action that recreates | Why not the other |
|---|---|---|
| Compose stacks (all `viking-*`) | `up`: `compose up -d --remove-orphans` recreates a container whose tag now names a different image. `restart` (`--force-recreate`) recreates even when nothing changed, and saves the console log first. | `up` never pulls: step 3 comes first. `rebuild` builds the image again, replacing what you pulled for services that have a build section. |
| `nornir-build` | `rebuild`: removes the container and starts a new one (new `Work/` folder) | `restart` is `docker restart nornir-build`: same container, same old image. Run `rebuild` only when no build is running ([Run the build appliance](run-the-build-appliance.md)). |

`restart` and `rebuild` (not `up`) save each container's console log to `Logs/<stack>/<stack>-before-<action>-<time>.log`
first, so the old run's log survives. Each container is down for a few seconds; for `viking-proxy`,
`viking-identity` or `viking-annotation` that interrupts every user, so pick a time
([Plan a maintenance window](plan-a-maintenance-window.md)).

Steps 3 and 4 in one command, on a host that runs published images:

```powershell
stack.ps1 viking-segmentation up -Target compute -Images ghcr
```

## 5. Confirm the container moved

On the host:

```bash
docker inspect <c> --format '{{.Image}}'
docker image inspect <tag> --format '{{.Id}}'
cat ~/before-pull-<c>.txt
```

The container moved when the first two lines are equal and differ from the third. This works on both image stores.
To match the registry digest from step 2 exactly:

| Image store | How to tell | The container's `.Image` is |
|---|---|---|
| containerd (the dev box; Docker Desktop) | `docker info --format '{{json .DriverStatus}}'` shows `io.containerd.snapshotter.v1` | The registry digest itself: `.Image` equals the `{{.Manifest.Digest}}` from step 2 (checked on the dev box, 2026-12-06). |
| Classic (`overlay2` with no containerd snapshotter) | `docker info --format '{{.Driver}}'` prints `overlay2` and `DriverStatus` has no `driver-type` row | The image's config digest, not the registry digest. Run step 3's `RepoDigests` command on `.Image`; the step 2 digest must be in it. |

Then check the service answers and read its log:

```powershell
stack.ps1 viking-proxy status -Target web
stack.ps1 viking-proxy logs -Target web -Tail 200
```

Report the image ID before (step 1) and after (step 5). Then delete the note: `rm ~/before-pull-<c>.txt` on the host.

## 6. Keep the old image until the new one has run a while

Don't prune images on that host for a day or two: the old image, now untagged, is the quick way back
([Roll back an image](roll-back-an-image.md), step 3). On the dev box an untagged image record can disappear while a
container still uses it; read [What pruning removes from the dev box's image store](../explanation/what-pruning-removes-from-the-dev-boxs-image-store.md)
before cleaning up there.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| Step 5: `.Image` unchanged, equal to the note from step 1 | The pull did not run (`up` never pulls) or ran on another host, or the container was not recreated. | Step 3 with the same `-Target`, then `up` (or `restart`). |
| Step 5: `.Image` differs from the tag's `.Id` | A newer image arrived under the tag after the recreate, or the compose file names another tag (a fixed `PROXY_NGINX_TAG`). | Check the tag: `docker inspect <c> --format '{{.Config.Image}}'`. |
| Step 3: the tag's `RepoDigests` lack the registry digest | The pull failed, or the run env names a fixed tag. | Read the `pull` output; check the stack's image variable in `Run/<stack>/<stack>.run.env`. |
| `denied` from the pull of a `ghcr.io/...` image | The host is not logged in to GHCR, or its token lacks `read:packages`. | [Accounts and tokens](accounts-and-tokens.md). |
| `<stack>: <services> still run an older build of their image. 'stack.ps1 <stack> restart -Service <name>' moves one to the current build; without -Service, all of them.` | Printed after `stack.ps1 viking-segmentation model`: other model containers still run an older image of the shared tag. | `restart` that stack (or one `-Service`) in a quiet moment; segmentation requests to it fail for a few seconds. |
| `... DOCKER_CERTS_DIR must be set (stack.ps1 exports it)` (or `STACK_DATA_DIR`) | `docker compose` was run directly. | Use `stack.ps1 <stack> up`. |
| `Error response from daemon: No such image: sha256:...` when you inspect the step 1 ID later | The dev box's containerd store dropped the untagged record. | That build can no longer be rolled back to by re-tagging; see [What pruning removes from the dev box's image store](../explanation/what-pruning-removes-from-the-dev-boxs-image-store.md). |
