---
page-kind: explanation
sources:
  - "Read-only checks on the dev box, 2026-12-06: docker version (Engine 29.9.3), docker info (Driver overlayfs, driver-type io.containerd.snapshotter.v1), docker system df, docker image ls --digests, docker image ls --filter dangling=true, docker inspect and docker image inspect of every container. Nothing was pruned, removed or re-tagged."
  - "connectomes-deploy:stack.ps1 (restart = compose up -d --force-recreate; rebuild = compose build --pull, then up -d --force-recreate; the prune verb removes old nornir-build Work folders only, never images)"
  - "Search of D:/src/git and D:/Docker/Builds scripts for docker rmi, image rm, image prune and system prune, 2026-12-06: only the old Identity build-docker.ps1 scripts remove an image (their own tag before a build); no deploy script prunes."
  - nornir-docker:docker-push.ps1
  - "Docker Desktop for Windows, WSL 2 backend: docker_data.vhdx in %LOCALAPPDATA%\\Docker\\wsl\\disk; fsutil sparse queryflag on the dev box, 2026-12-06 and 2026-12-07 (not sparse)"
---

# What pruning removes from the dev box's image store, and what "No such image" means for rollback

Why an image a running container uses can vanish from the [dev box](../reference/host-layout.md#dev-box), what
each cleanup command can take with it, and which rollbacks still work afterwards.

The short answer: on the dev box, a running container does not guarantee that its image can be found again. Once
the image record is gone, the container still serves, but the build it runs cannot be re-tagged, recreated or rolled
back to. Only a copy on a registry, or the source commit, brings that code back.

## Two image stores

Docker keeps images in one of two stores. The dev box (Docker Desktop) uses the containerd store; the Linux server
hosts use the classic one unless they were set up otherwise. `docker info --format '{{json .DriverStatus}}'` shows
`io.containerd.snapshotter.v1` on the containerd store.

| | Classic store (`overlay2`) | containerd store (the dev box) |
|---|---|---|
| What an image is | A config plus a stack of layers, on disk under one ID | A name record pointing at a manifest digest; the layers are unpacked separately as snapshots |
| Image ID | The config digest; differs from the registry digest | The manifest (or index) digest: the same value the registry gives for the tag |
| A container | Its own writable layer on top of the image's layers | Its own snapshot on top of the image's snapshots |
| When a tag moves to a newer image | The old image stays, untagged (`<none>`), as long as a container uses it | The old image may stay as an untagged record, or its record may be gone while the container keeps running (both seen on the dev box) |
| `docker image inspect <old ID>` after that | Works | Works, or `Error response from daemon: No such image: sha256:...` |

On the dev box on 2026-12-06, some running containers had kept untagged image records (they show as `<none>:<none>`
in `docker image ls`), and others had none left, for example:

```text
viking-segmentation-v3-1                           6d7077190aef  record gone
viking-annotation-rc1-grpc-annotation-service-1    b08c79b38f46  record gone
segmentation-certbot-renewer                       aa8a7e069463  record gone
```

No deploy script removes images, so the records went with a manual removal or prune. Which command it was is not
recorded.

## What each cleanup command can remove

| Command | Removes | Can it take a rollback target? |
|---|---|---|
| `docker image prune` | Untagged (dangling) images | Yes: the previous build of every rebuilt or re-pulled tag is untagged. Docker skips images a container uses, but on the dev box records of running containers' images are gone anyway, so don't rely on it. |
| `docker image prune -a` | Every image no container uses, tagged or not | Yes, and also the images of stopped stacks and old Nornir releases, which then must be pulled or built again. |
| `docker rmi <name:tag>` | That one name; the image goes when its last name goes | Only if that was the last name. |
| `docker rmi <ID>` | The image, if it has one name; refuses with several (`image is referenced in multiple repositories`) | Yes. |
| `docker builder prune` | Build cache only | No. The next build of a changed image is slower. |
| `docker system prune` | Stopped containers, unused networks, dangling images, build cache | Yes, and it removes stopped containers such as the training container. Never on the dev box. |
| Docker Desktop **Troubleshoot > Clean / Purge data** | Every image, container and volume | Everything, including certificate volumes. Never. |

What to clear and what to keep on the dev box: [Free disk space on the dev box](../how-to/free-disk-space-on-the-dev-box.md).
Removing images doesn't shrink `docker_data.vhdx` either (next section).

## Why removing images doesn't shrink `docker_data.vhdx`

Docker Desktop runs its engine in a WSL 2 virtual machine and keeps every image, container, volume and build cache
inside one virtual disk file, `docker_data.vhdx`, in `%LOCALAPPDATA%\Docker\wsl\disk\` on the system drive (C:).
The training mirrors and the correction service's files are inside a second one, the Ubuntu distribution's
`ext4.vhdx`, on another drive.

A virtual disk file grows when Linux writes into it. When Linux deletes, the blocks are free inside the file, but the
file keeps its size unless it is sparse and the freed blocks are handed back. On the dev box Docker's file is **not
sparse**, so it stays at the largest size it ever reached.

So `docker image rm` and `docker builder prune` free space *inside* the file: Docker can grow again without growing
it, and the growth stops, but C: gets nothing back. Only compacting the file in a maintenance window with every
container stopped ([Check and compact the WSL virtual disk](../how-to/check-and-compact-the-wsl-virtual-disk.md)),
or moving it to another drive, returns the space to Windows.

## What still works when the record is gone

| Action | Result |
|---|---|
| The container keeps running | Yes. Its snapshot and the layers under it stay while the container exists. |
| `docker restart <c>`, a Docker Desktop restart, a reboot | Same container, same build. It comes back. |
| Read which commit and when it was built | Yes: the labels are copied into the container ([Find which build each service container runs](../how-to/find-which-build-each-service-container-runs.md), step 2). |
| `docker tag <old ID> <name>` (the quick rollback) | Fails: `No such image`. |
| Recreate: `stack.ps1 <stack> restart` or `rebuild`, `compose up --force-recreate`, a deploy script | Creates a new container from the image the tag names **now**. The old build is lost with the old container, for good. |
| `docker commit <c> <name>:rescue` | Makes a new image from the container's files, including anything the service wrote inside it. It is a copy of a running system, not the original build; ask the service's owner before relying on it. |

So before recreating a container whose record is gone, decide whether its build matters. If the current tag holds
the build you want anyway, recreating changes nothing you'll miss.

## Getting an old build back

| Where the build came from | Rollback after "No such image" |
|---|---|
| Published to {term}`GHCR` (the segmentation image carries `:latest` and the first 8 characters of its commit, from `docker-push.ps1`; the Identity, annotation, corrections and certificate images are built on each host) | Pull that tag or its digest again: [Roll back an image](../how-to/roll-back-an-image.md), step 2. |
| A pinned release | The digest in `images.psd1`, the file `Update-ImageLock.ps1` writes on the {term}`operator machine` that pinned it: [Publish and pin a release image set](../how-to/publish-and-pin-a-release-image-set.md). |
| Built on the host only (most dev box images, and every image with an empty revision label) | Revert the code and rebuild ([Roll back an image](../how-to/roll-back-an-image.md), step 3, durable path). The rebuild has the same code but not the same bytes: builds run with `--pull`, so the base image may be newer. |
| A public image on a floating tag (`nginx:1.30-alpine`, `eclipse-mosquitto:2`) | The tag has moved on; the old one exists only by digest, if `RepoDigests` was noted. Pull `<repository>@sha256:<digest>`. |

## Keeping a rollback target before an update

The update steps note the running image's ID first ([Update a stack after a floating-tag
pull](../how-to/update-a-stack-after-a-floating-tag-pull.md), step 1; [Roll back an image](../how-to/roll-back-an-image.md),
step 1). On the dev box, also note the image's `RepoDigests` (a registry copy you can pull) and its revision label
(the commit you can rebuild): the ID alone may point at nothing a week later.

## Read-only checks

None of these change anything.

% check: skip runs on the dev box
```powershell
docker system df
docker image ls --digests --format '{{.Repository}}:{{.Tag}}  {{.Digest}}  {{.ID}}'
docker image ls --filter dangling=true
```

| Output | Reads as |
|---|---|
| `docker system df`, `Images` row, `RECLAIMABLE` | Space in images no container uses. A prune with `-a` would free roughly this, inside the virtual disk only. |
| `docker image ls --digests`, a name with a digest | Pulled from, or pushed to, a registry under that digest. On the containerd store the ID column is the first 12 characters of that digest. |
| The same ID with `<none>` as digest | Another name for the same image (made with `docker tag`, as `nornir:cupy` for `ghcr.io/jamesra/nornir:cupy`). Compare IDs, not digests. |
| `<none>:<none>` with `--filter dangling=true` | An untagged image: often the previous build of a tag, kept for a container or for rollback. |

To list the containers whose image record is already gone:

% check: skip runs on the dev box
```powershell
docker ps -a --format '{{.Names}}' | ForEach-Object {
  $id = docker inspect $_ --format '{{.Image}}'
  docker image inspect $id *> $null
  if ($LASTEXITCODE -ne 0) { '{0,-50} {1}  record gone' -f $_, $id.Substring(7, 12) }
}
```

Each line is a container that can't be rolled back to by re-tagging and whose build ends when it is recreated.
