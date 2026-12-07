---
page-kind: how-to
sources:
  - connectomes-deploy:stack.ps1
  - connectomes-deploy:lib/StackLib.ps1
  - connectomes-deploy:release/images.psd1
  - connectomes-deploy:release/Update-ImageLock.ps1
  - connectomes-deploy:.cursor/skills/operate-web-host/SKILL.md
  - nornir-docker:docker-push.ps1
  - Viking:deploy/examples/example.viking-annotation.run.env
  - Viking:deploy/examples/example.viking-corrections.run.env
  - Viking:deploy/examples/example.viking-identity.run.env
  - Viking:deploy/examples/example.viking-certs.run.env
  - Viking:Servers/GrpcAnnotationService/docker-compose.yml
  - Viking:Servers/GrpcSectionCorrectionService/docker-compose.yml
  - Viking:Servers/GrpcSectionCorrectionService/Dockerfile
  - Viking:Servers/IdentityServer/docker-compose-all.yml
  - Viking:Servers/certbot/docker-compose.yml
  - Viking:Servers/proxy/docker-compose.yml
  - Sam2Trainer:SegmentationServer/docker-compose.yml
  - Sam2Trainer:deploy/examples/example.viking-segmentation.run.env
---

# Roll back an image

Put a stack back on the image it ran before an update broke it, and confirm the container really runs that image.

A broken service stops annotators tracing, but the annotations themselves live in SQL Server, not in the image.
Rolling back the image changes the program, not the data, with one exception: Identity (see the warning in step 1).

How a stack gets its image: [stack.ps1 commands](../reference/stack-commands.md) (`-Images`). Every command below
runs on the dev box unless it says "on the host". `<c>` is the container name that `stack.ps1 <stack> ps` prints.

## 1. Before every update: note the running image

On the host, for each container the update will replace:

```bash
docker inspect <c> --format '{{.Image}}'
docker image inspect "$(docker inspect <c> --format '{{.Image}}')" --format '{{ index .Config.Labels "org.opencontainers.image.revision" }}'
```

The first line is the image ID. The second is the commit the image was built from (empty for images built before
the label existed). Keep both with the change notes; they are what you roll back to.

```{warning}
Identity migrates its databases when its container starts. An older Identity image may not run on a database a
newer one has migrated. Back up the Identity databases before the update
([Back up the server data](back-up-the-server-data.md)) and restore them together with the old image.
```

## 2. Roll back a published image (GHCR)

For a stack that runs a published image (`-Images ghcr`, or an image variable in its run env set to `ghcr.io/...`).
Of the Viking stacks, only `viking-segmentation` has a published image on GHCR. The Identity, annotation, corrections
and certificate images are not published: those stacks are built on the host, so roll them back with step 3.

1. Find the tag to return to. The segmentation image is published as `:latest` and as the first 8
   characters of its build commit (`nornir-docker/docker-push.ps1`). Check the tag exists:

   ```bash
   docker buildx imagetools inspect ghcr.io/jamesra/viking-segmentation-server:<tag>
   ```

2. On the host, pin that tag in the stack's run env (`Run/<stack>/<stack>.run.env`). The variables for the four
   unpublished images work the same way, but only after a maintainer publishes them
   ([Publish and pin a release image set](publish-and-pin-a-release-image-set.md)):

   | Stack | Variable |
   |---|---|
   | `viking-identity` | `VIKING_IDENTITY_IMAGE` |
   | `viking-annotation` | `VIKING_ANNOTATION_IMAGE` |
   | `viking-corrections` | `VIKING_CORRECTIONS_IMAGE` |
   | `viking-certs` | `VIKING_CERTS_IMAGE` |
   | `viking-segmentation` | `VIKING_SEGMENTATION_IMAGE` |

   For example:

   ```text
   VIKING_SEGMENTATION_IMAGE=ghcr.io/jamesra/viking-segmentation-server:<tag>
   ```

3. Pull it and recreate the containers:

   ```powershell
   stack.ps1 viking-segmentation restart -Target compute -Images ghcr
   ```

   `-Images ghcr` pulls before the action. Use `restart`, not `up`: after a pull, `up` can leave the container on
   the old image; `restart` always recreates it.
4. Confirm (step 4 below).

Remove the pin (or set it back to `:latest`) when a fixed image is published, or the stack stays on the old tag.

## 3. Roll back an image built on the host

Most stacks build their image on the host (`-Images build`, the default) and tag it `<stack>:latest`. A `rebuild`
moves that tag to the new image; the old one stays on the host, untagged, until images are pruned.

**Quick: re-tag the old image.** This brings back the old code only. Settings files mounted from the host checkout
(Identity's `appsettings*.json`) stay at the new version; if the update changed them, use the full path below. On
the host, with the image ID from step 1:

```bash
docker image inspect <old image ID> --format '{{.Id}}'
docker tag <old image ID> viking-corrections:latest
```

The first line fails if the old image was already pruned; then use the durable path below. From the dev box:

```powershell
stack.ps1 viking-corrections restart -Target web
```

Never run `rebuild` or `-Sync` after this until the code is fixed: `rebuild` builds the pushed code again.

**Durable: revert the code.** Revert the bad commit in the source repository, push, and rebuild from it:

```powershell
stack.ps1 viking-corrections rebuild -Target web -Sync
```

`-Sync` fast-forwards the host's checkout to what is on GitHub, so the host builds the reverted code
([Deploy and update stacks](deploy-and-update-stacks.md)).

## 4. Confirm the container runs the old image

```powershell
stack.ps1 viking-corrections status -Target web
```

Then on the host, compare with what you noted in step 1:

```bash
docker inspect <c> --format '{{.Image}}'
```

The ID must be the old one. If it is still the new one, the container was not recreated: run `restart` again.
Then read the log for the errors that started the rollback:

```powershell
stack.ps1 viking-corrections logs -Target web -Tail 200
```

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `ERROR: ghcr.io/jamesra/<image>:<tag>: not found` from `imagetools inspect` | The tag was never published. | Pick a tag that exists, or use the built-on-host path. |
| `denied` on pull | The host is not logged in to GHCR, or its token lacks `read:packages`. | [Accounts and tokens](accounts-and-tokens.md). |
| `Error response from daemon: No such image: <id>` | The old image was pruned. | Revert the code and `rebuild -Sync`. |
| The ID after `restart` is unchanged | `up` was used, or the tag still points at the new image. | Re-tag, then `restart`. |
