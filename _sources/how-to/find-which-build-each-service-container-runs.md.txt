---
page-kind: how-to
sources:
  - "connectomes-deploy:lib/StackLib.ps1 (Get-SourceRevision: STACK_SOURCE_REVISION, the HEAD commit plus -dirty)"
  - "connectomes-deploy:release/Update-ImageLock.ps1 (-Check: read-only comparison with the registry; reads images.psd1 next to itself, a file not in the repo)"
  - "Viking:Servers/GrpcAnnotationService/Dockerfile (LABEL org.opencontainers.image.revision from SOURCE_REVISION; no version label of its own)"
  - "Viking:Servers/GrpcAnnotationService/docker-compose.yml (SOURCE_REVISION: ${STACK_SOURCE_REVISION:-})"
  - "Viking:Servers/GrpcAnnotationService/scripts/Deploy-AnnotationGrpc.ps1 (sets no STACK_SOURCE_REVISION, so its builds carry an empty revision label)"
  - nornir-docker:docker-push.ps1
  - "Read-only checks on the dev box, 2026-12-06: docker info (containerd image store), docker ps -a, docker inspect and docker image inspect of every container, docker buildx imagetools inspect of nginx:1.30-alpine, eclipse-mosquitto:2 and ghcr.io/jamesra/nornir-dashboard:1.7.6, Update-ImageLock.ps1 -Check. The web host commands were not run for this page."
---

# Find which build each service container runs

List, read-only, the image each container on a host really runs, and whether that is the build its tag names
today, the one on the registry, and the one the release pinned.

A container keeps the image it was created from. When someone rebuilds or pulls the same tag later, the tag moves
and the running container does not. So two containers that name `viking-annotation:latest` can run different code
against the annotation databases, and a security fix that was "deployed" may not be in the container that serves
users. Check before you compare behaviour between volumes, before you report a fix as live, and before you plan a
redeploy.

This page changes nothing. It runs on the [dev box](../reference/host-layout.md#dev-box) in PowerShell 7, and on
the web host (or the compute host) in a bash shell over SSH ([Ports and remote access](../reference/ports-and-remote-access.md)).

## 1. Compare each container with its tag

On the dev box:

```powershell
docker ps -a --format '{{.Names}}' | ForEach-Object {
  $run = docker inspect $_ --format '{{.Image}}'
  $tag = docker inspect $_ --format '{{.Config.Image}}'
  $now = docker image inspect $tag --format '{{.Id}}' 2>$null
  $state = if (-not $now) { 'tag gone' } elseif ($now -eq $run) { 'same' } else { 'older build' }
  '{0,-50} {1,-45} {2}' -f $_, $tag, $state
}
```

On the web host or the compute host:

```bash
for c in $(docker ps -a --format '{{.Names}}'); do
  run=$(docker inspect "$c" --format '{{.Image}}')
  tag=$(docker inspect "$c" --format '{{.Config.Image}}')
  now=$(docker image inspect "$tag" --format '{{.Id}}' 2>/dev/null)
  if [ -z "$now" ]; then s='tag gone'; elif [ "$now" = "$run" ]; then s=same; else s='older build'; fi
  printf '%-50s %-45s %s\n' "$c" "$tag" "$s"
done
```

Part of the dev box's answer on 2026-12-06:

```text
viking-annotation-rc2-grpc-annotation-service-1    viking-annotation:latest                      same
viking-annotation-rc1-grpc-annotation-service-1    viking-annotation:latest                      older build
viking-segmentation-latest-1                       viking-segmentation-server:latest             same
viking-segmentation-v3-1                           viking-segmentation-server:latest             older build
viking-segmentation-sem-v1-1                       viking-segmentation-server:latest             older build
```

| State | Means |
|---|---|
| `same` | The container runs the image its tag names on this host now. |
| `older build` | The tag has moved since the container was created. The container runs an older image. |
| `tag gone` | Nobody on this host has that tag any more (removed, or renamed by a later deploy). |

The three segmentation containers above were created within four minutes of each other on 2026-12-03, and each
runs a different build: `latest` was rebuilt between them. A shared tag says nothing about the build.

## 2. Read when and from which commit each one was built

```powershell
docker inspect <container> --format '{{.Created}}  {{slice .Image 7 19}}  rev={{index .Config.Labels "org.opencontainers.image.revision"}}'
```

The same command works in bash. It prints the container's creation time, the first 12 characters of its image ID,
and the commit its image was built from.

Read the labels from the **container**, not from the image: Docker copies the image's labels into the container
when it is created, so they are still there when the image itself is gone (row 3 of the table below).

The revision label is filled in only by builds that go through `stack.ps1` (and Nornir's `docker-build.ps1`).
When it is empty, use the creation time and the commits since then:

```powershell
git -C D:\src\git\Viking log --oneline --since <created> origin/dev -- Servers/GrpcAnnotationService
```

## 3. Compare an image with the registry

Only for containers whose tag names a registry image: `ghcr.io/...`, or a public image such as `nginx:1.30-alpine`
or `eclipse-mosquitto:2`. Images built on the host have no registry copy to compare with.

1. The digest the host pulled:

   ```bash
   docker image inspect "$(docker inspect <container> --format '{{.Image}}')" --format '{{json .RepoDigests}}'
   ```

2. The digest the registry gives for that tag today:

   ```bash
   docker buildx imagetools inspect <tag> --format '{{.Manifest.Digest}}'
   ```

Equal digests: the host runs what the registry serves. Different: the tag moved on the registry after the host
pulled. On 2026-12-06 that was so for both public images on the dev box (`nginx:1.30-alpine` for the gallery router
and `eclipse-mosquitto:2` for the build dashboard's broker): fine until an advisory names the software in them
([Apply a security fix to a container image](apply-a-security-fix-to-a-container-image.md)).

## 4. Compare with the pinned release

When a release was pinned, the record is `images.psd1` on the {term}`operator machine` that pinned it: `Update-ImageLock.ps1`
writes it next to itself in that machine's connectomes-deploy checkout (`release\images.psd1`); it is not in the
repository. On that machine, this only reads:

```powershell
pwsh D:\src\git\connectomes-deploy\release\Update-ImageLock.ps1 -Check
```

`[<entry>] <image> ok` means the registry still serves the pinned digest. A warning means the tag now holds another
image, or was never pushed. What to do about either: [Publish and pin a release image
set](publish-and-pin-a-release-image-set.md), "Troubleshooting". A container runs the pinned build when the pinned
digest is in its image's `RepoDigests` (step 3.1).

## What an untagged image means

`docker ps` shows an image ID (`b08c79b38f46`) in the IMAGE column instead of a name when the container's image
no longer carries any tag.

| You see | Means | It matters when |
|---|---|---|
| A bare image ID in `docker ps`, `older build` in step 1 | The tag moved to a newer build (a rebuild or pull) after this container was created. | The newer build has a fix the service needs, or the containers on one tag must behave alike: RC1 and RC2's gRPC annotation services read and write traced cells, so a fix in one build and not the other changes what VikingAU writes to one volume. It does not matter for a stopped container nobody starts. |
| `<none>` in `docker image ls` (web host and compute host) | Same as above, on Docker's classic image store: the old image stays, untagged, while a container uses it. | As above. `docker image prune` leaves it alone until the container is removed. |
| `No such image` from `docker image inspect <image ID>` (dev box) | The dev box uses the containerd image store, where the untagged image record can be deleted while the container still runs from its files. | The container cannot be recreated from that build: any restart through compose or a deploy script takes the current tag. You can't roll back to it; read its labels from the container (step 2). |
| `rev=` empty | Built outside `stack.ps1`: `Deploy-AnnotationGrpc.ps1` on the dev box, older compose deploys, the legacy segmentation deploy. On 2026-12-06 no Viking or segmentation image on the dev box had a revision. | You can't name the commit. Use the creation date (step 2), and say so when you report which code ran. |
| `rev=<commit>-dirty` | Built from a checkout with uncommitted changes. | Nobody can rebuild that exact code. {term}`GHCR` refuses to publish it. |
| `rev=unknown` | A Nornir image built without git information (the programmer shell's image). | Not a server image; ignore it for services. |
| `org.opencontainers.image.version` `24.04` or `22.04` | The Ubuntu base image's version, inherited. The Viking images don't set their own. | Never read it as the service's version. |
| `RepoDigests` lists the image's own ID | Built on this host, never pulled. | Step 3 does not apply. |

## Who approves a redeploy

This page only finds the difference. Bringing a container onto the current build is a redeploy, on that service's
own page:

| Service | Approves | How |
|---|---|---|
| RC1 and RC2 gRPC annotation containers on the dev box | James, every time: they write the production annotation databases | [Operate the dev box's gRPC annotation services](operate-the-dev-boxs-grpc-annotation-services.md), "Redeploy with a new build or changed settings" |
| Identity | Follow its page; ask James when unsure | [Update the Identity server safely](update-the-identity-server-safely.md) |
| Segmentation servers | Follow its page; ask James when unsure | [Operate the segmentation server](operate-the-segmentation-server.md) |
| Stacks on the web host or compute host | Follow its page; ask James when unsure | [Deploy and update stacks](deploy-and-update-stacks.md) |
| A security fix in any container | Follow its page | [Apply a security fix to a container image](apply-a-security-fix-to-a-container-image.md) |

The IIS services (OData, Export, the WCF annotation server) are not containers. Which commit they run: [From a
commit to a running service](../explanation/from-a-commit-to-a-running-service.md), "Which commit is running".

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Error response from daemon: No such image: sha256:...` | The container's untagged image was deleted (containerd store, dev box). | Read the labels from the container (step 2). |
| `ERROR: <tag>: not found` from `imagetools inspect` | The tag was never pushed, or the image is local only. | Step 3 does not apply to local images. For a pinned tag, see [Publish and pin a release image set](publish-and-pin-a-release-image-set.md). |
