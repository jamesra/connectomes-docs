---
page-kind: explanation
sources:
  - "Sam2Trainer:SegmentationServer/docker-compose.yml (one image, ${VIKING_SEGMENTATION_IMAGE:-viking-segmentation-server:latest}, in the shared segmentation-common template; build section on every server)"
  - "Sam2Trainer:SegmentationServer/rebuild-and-start.ps1 (writes compose.generated.yaml, one service per models.json row extending segmentation-model; reports only the selected rows as services to start)"
  - "Sam2Trainer:deploy/stacks.psd1 (viking-segmentation ModelScript)"
  - "connectomes-deploy:stack.ps1 (rechecked at bfa0ec3. Invoke-ModelAction: compose up -d --remove-orphans --force-recreate <selected services>, no --force-recreate after -Remove; Write-StaleServiceWarning names restart -Service; restart = up -d --force-recreate --remove-orphans, or --no-deps <service> with -Service; rebuild = build --pull, then the same)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/result_store.py (primary key includes model_version and server_version; server_version holds results-v<RESULTS_VERSION>, not the package version; 5cdc1cc)"
  - "Viking:Servers/certbot/renew-loop.sh (docker restart after a renewal: same container, same image)"
  - "Dev box legacy deploy, D:/Docker/Builds/SegmentationServer/rebuild-and-start.ps1 (builds the image every run, then up -d --force-recreate --no-deps --no-build for the selected servers only)"
  - "Read-only checks on the dev box, 2026-12-07: docker inspect of viking-segmentation-latest-1, -v3-1, -sem-v1-1 and -v5-1 (Created, Image, Config.Image, compose labels, SAM2_CHECKPOINT); docker image inspect viking-segmentation-server:latest. Nothing was recreated. The compute host was not checked for this page."
---

# How the segmentation model containers share one image tag but run different builds

Why each {term}`SAM2` model server on a host names the same image, `viking-segmentation-server:latest`, yet can run
different server code, what that changes for the outlines Viking gets, and when it matters.

## One image, one container per model

Every model is its own container: the default model as `segmentation-server`, every other model as
`segmentation-<prefix>`, one per row of `models.json` ([Operate the segmentation
server](../how-to/operate-the-segmentation-server.md), "What runs"). All of them are made from one template in the
compose file, with one image line:

| What differs per container | What is shared |
|---|---|
| The weights (`SAM2_CHECKPOINT`), the model name, the host name and port | The image tag: `viking-segmentation-server:latest`, or the published image in `VIKING_SEGMENTATION_IMAGE` |
| Its inductor and embedding caches | The results store (one SQLite file per volume, keyed by model) |
| When it was created | The GPU |

The weights decide what the model sees in the tissue. The image decides everything around them: how Viking's
prompt is turned into the model's input, how tiles are cut and stitched, which caches are used, and the bug fixes.

## Why the builds drift apart

A tag is a name that moves. A container is fixed to the image it was created from, and keeps it until it is
recreated ([Update a stack after a floating-tag pull](../how-to/update-a-stack-after-a-floating-tag-pull.md)
explains this for any stack). The model action touches only the models it names:

| Action | Builds or pulls the image? | Recreates |
|---|---|---|
| `stack.ps1 viking-segmentation model v7 v7/v7.4.pt` | No; it uses the tag as it is on the host | Only `segmentation-v7`, always (`--force-recreate`, so weights replaced under the same path are loaded) |
| `stack.ps1 viking-segmentation model` (no prefix) | No | Every model row |
| `stack.ps1 viking-segmentation model -Remove <prefix>` | No | None; the removed model's container goes |
| `stack.ps1 viking-segmentation rebuild` | Builds (`build --pull`) | Every container of the stack |
| `stack.ps1 viking-segmentation restart` | No (`-Images ghcr` pulls first) | Every container of the stack |
| `stack.ps1 viking-segmentation pull` | Pulls | None |
| `viking-certs` after a certificate renewal | No | None: `docker restart` keeps each container and its build |
| Dev box legacy deploy, `rebuild-and-start.ps1 v3 ...` | Builds, every run | Only `segmentation-v3` |

So the sequence that splits a host is ordinary: the image is rebuilt or pulled (the tag moves), then one model is
added or swapped. That model's container starts on the new build; the others keep running the build they were
created on. Nothing fails, and `docker ps` shows the same tag (or, once the old image has lost its tag, a bare
image ID) for all of them.

`stack.ps1 viking-segmentation model` warns when this happens, after it starts the servers it selected:

```text
viking-segmentation: segmentation-v3, segmentation-sem-v1 still run an older build of their image. 'stack.ps1 viking-segmentation restart -Service <name>' moves one to the current build; without -Service, all of them.
```

The warning only reads; it never recreates anything. The dev box's legacy deploy has no such warning.

## What it looked like on the dev box

On 2026-12-07 the dev box ran three model servers from the legacy deploy. All three name
`viking-segmentation-server:latest`, were created within four minutes of each other on 2026-12-03 (each by its own
run of the deploy script, each run building the image), and run three different images:

| Container | Weights | Created (UTC) | Image ID |
|---|---|---|---|
| `viking-segmentation-v3-1` | `sam2_em_v3_epoch_9.pt` | 19:33:03 | `6d7077190aef` (untagged) |
| `viking-segmentation-sem-v1-1` | `sem-v1.5.pt` | 19:34:37 | `3755cd03b3e3` (untagged) |
| `viking-segmentation-latest-1` | `v5/serve_epoch10.pt` | 19:37:16 | `83ab71c81fb8` (the tag today) |

None carries a revision label (the legacy deploy sets none), so the commit each runs can only be estimated from its
creation time. How to list this on any host: [Find which build each service container
runs](../how-to/find-which-build-each-service-container-runs.md).

## What it changes for the outlines

| Situation | Effect on tracing |
|---|---|
| The builds differ only in caching, logging or deploy settings | None on the outlines. |
| A newer build fixes how prompts or tiles are handled | Models on the older build still give the old behaviour. A comparison of two models then mixes two effects: the weights and the server code. |
| A newer build understands a new prompt encoding | A model whose manifest names that encoding only works on a container with the newer build; on an older one it refuses to start. |
| A security fix lands in the image | Only the containers recreated after it have it ([Apply a security fix to a container image](../how-to/apply-a-security-fix-to-a-container-image.md)). |

Accuracy comes first, so when you compare models, judge a new one in the gallery, or report a segmentation bug,
first check that the containers involved run the same build.

The results store keys each finished outline on the model version and a results version, not on the image. The key is `RESULTS_VERSION`, which a server change that alters outlines bumps, so cached
locations are segmented anew. Manual traces are never affected.

## Bringing them together

Moving every model onto the current build is one command, `stack.ps1 viking-segmentation restart -Target <host>`,
which recreates every container; `-Service segmentation-<prefix>` limits it to one model. Each recreated model is down for its start-up (up to 10 minutes while the model loads and
the encoder compiles), and Viking's segment requests to it fail meanwhile. Plan it like any
other outage ([Plan a maintenance window](../how-to/plan-a-maintenance-window.md)); who approves it is on
[Find which build each service container runs](../how-to/find-which-build-each-service-container-runs.md), "Who
approves a redeploy".

Before recreating a container whose image has lost its tag, note that its build cannot be recreated afterwards on
the dev box: [What pruning removes from the dev box's image store](what-pruning-removes-from-the-dev-boxs-image-store.md).

How the server and its models are deployed: [Segmentation deployment](../reference/viking/server/deployment/segmentation.rst).
What the models do: [Automatic segmentation](automatic-segmentation.md).
