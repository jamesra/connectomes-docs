---
page-kind: how-to
sources:
  - "docker system df, docker buildx du, docker image ls, docker volume ls -f dangling=true, docker ps -a (read-only, on the GPU workstation, 2026-12-06)"
  - "Docker Desktop: docker_data.vhdx under %LOCALAPPDATA%\\Docker\\wsl\\disk (file size and drive free space measured 2026-12-06)"
  - "nornir:nornir-docker/docker-build.ps1 and docker-pull.ps1 (each Nornir release tags nornir:cupy-<VERSION>, nornir:prod-<VERSION> and the ghcr.io/jamesra/nornir copies)"
  - "Sam2Trainer:docker/compose.cursor-dev.yaml (the training container is stopped between runs and has no restart policy)"
  - "D:/Docker/Builds/*/docker-compose*.yml on the workstation (not in git: certificate volumes such as identity-letsencrypt, segmentation-letsencrypt, section-correction-letsencrypt)"
---

# Free disk space on the Windows workstation

Find what fills the drives of the GPU workstation, decide what Docker Desktop can give up, and know why the drive
does not get the space back until the virtual disk is compacted.

This page is for the Windows workstation that runs Docker Desktop (Identity, segmentation, the galleries, training).
Linux server hosts: [Free disk space on a host](free-disk-space-on-a-host.md).

```{note}
Only the measurements in steps 1 and 2 were run for this page (on the workstation, 2026-12-06). Nothing was removed.
The removals in step 3 are the same Docker commands as on the Linux hosts; read the lists before you remove anything.
```

## Why the drive does not shrink

Docker Desktop keeps every image, container, volume and build cache inside one virtual disk file,
`docker_data.vhdx`, in `%LOCALAPPDATA%\Docker\wsl\disk\` on the system drive (C:). The training mirrors and the
correction service's files are inside a second one, the Ubuntu distribution's `ext4.vhdx`, on another drive.

A virtual disk file grows when Linux writes into it. On this workstation Docker's file is **not sparse**: it stays
at the largest size it ever reached. Removing images or build cache frees space *inside* the file, so Docker can
grow again without growing it, but C: gets nothing back. Only compaction, in a maintenance window with every
container stopped, returns the space to Windows:
[Check and compact the WSL virtual disk](check-and-compact-the-wsl-virtual-disk.md).

So when C: is nearly full, removing images stops the growth; it does not raise C:'s free space.

## 1. Measure the drives

In PowerShell on the workstation:

% check: skip runs on the GPU workstation
```powershell
Get-PSDrive -PSProvider FileSystem | Where-Object Used | Select-Object Name, @{n='UsedGB';e={[math]::Round($_.Used/1GB)}}, @{n='FreeGB';e={[math]::Round($_.Free/1GB)}}
Get-ChildItem "$env:LOCALAPPDATA\Docker\wsl" -Recurse -Filter *.vhdx | Select-Object FullName, @{n='GB';e={[math]::Round($_.Length/1GB)}}
```

| Drive | Holds | When it fills |
|---|---|---|
| C: (system) | `docker_data.vhdx`, Windows, the temporary folders | Docker can no longer pull, build or write container logs; Windows itself slows or fails updates. |
| The drive under the Ubuntu disk (step 1 of [Check and compact the WSL virtual disk](check-and-compact-the-wsl-virtual-disk.md) finds it) | Ubuntu's `ext4.vhdx`: training mirrors, gallery review lists, correction sets | At 0 bytes free Ubuntu turns read-only: the galleries can no longer save review decisions. |
| D: | The checkouts (`D:\src\git`) and `D:\Docker` (deploy settings, logs) | Builds and deploys fail. |

On 2026-12-06: C: had 100 GB free with a 970 GB `docker_data.vhdx`; the Ubuntu drive 151 GB free.

## 2. Measure what Docker holds

% check: skip runs on the GPU workstation
```powershell
docker system df
docker buildx du | Select-Object -Last 4
```

`docker system df` splits the space inside `docker_data.vhdx` into images, containers, local volumes and build
cache; `RECLAIMABLE` is what nothing running uses. On 2026-12-06 it showed about 490 GB of images (400 GB
reclaimable) and 140 GB of build cache.

List the images no container uses, newest first. Paste it into PowerShell 7; the `Size` column counts layers shared with other images, so the sizes overlap and do not add up:

% check: skip runs on the GPU workstation
```powershell
$used = docker ps -a --format '{{.Image}}' | ForEach-Object { docker image inspect $_ --format '{{.Id}}' 2>$null } | Sort-Object -Unique
docker image ls --no-trunc --format '{{.ID}}|{{.Repository}}:{{.Tag}}|{{.Size}}|{{.CreatedSince}}' |
  ConvertFrom-Csv -Delimiter '|' -Header Id, Name, Size, Created |
  Where-Object { $used -notcontains $_.Id } |
  Select-Object Name, Size, Created | Format-Table -AutoSize
```

Most of the list is old Nornir releases: each version leaves `nornir:cupy-<VERSION>` and `nornir:prod-<VERSION>`,
plus the same two under `ghcr.io/jamesra/nornir`. An image's space comes back only when **every** tag of it is
removed.

## 3. Decide what can go

| Item | Safe to remove? | Notes |
|---|---|---|
| Old versioned Nornir tags (`nornir:cupy-<old>`, `nornir:prod-<old>` and their `ghcr.io` copies) | Yes, by name, keeping the version in use and the one before it | Each can be pulled again from `ghcr.io`. Commands: [Free disk space on a host](free-disk-space-on-a-host.md), step 4. |
| Untagged (dangling) images | After the new image has run well for a day or two | The previous image of a rebuilt service is the quick way back ([Roll back an image](roll-back-an-image.md)). |
| Build cache older than a week | Yes | The next build of a changed image is slower. [Free disk space on a host](free-disk-space-on-a-host.md), step 5. |
| Stopped containers | **No, not in bulk** | `sam2-trainer-cursor-dev-1` is stopped between runs on purpose, and the Nornir dev containers keep work in their own layer. |
| Local volumes, even "unused" ones | **No** | `docker volume ls -f dangling=true` lists certificate volumes (`*-letsencrypt`, `*-certbot-lib`) and database data of stopped stacks. Removing them loses certificates or data. |
| Anything in Ubuntu's disk | Only with the mirror's owner | [Mirror and select a training set on the WSL disk](mirror-and-select-a-training-set-on-the-wsl-disk.md). |

```{warning}
Never run `docker system prune` (it removes stopped containers, including the training container and the dev
containers), `docker volume prune` or `docker system prune --volumes`, and never use Docker Desktop's
**Troubleshoot > Clean / Purge data** or **Reset to factory defaults**: they delete every volume, including
Identity's certificates and the annotation test databases.
```

After removing images or cache, run step 2 again: `docker system df` shows less in use. C: shows no change until
the next compaction window ([Check and compact the WSL virtual disk](check-and-compact-the-wsl-virtual-disk.md),
step 4).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| C: free space unchanged after removing images | `docker_data.vhdx` is not sparse; it never shrinks by itself. | Expected. Plan compaction ([Check and compact the WSL virtual disk](check-and-compact-the-wsl-virtual-disk.md)). |
| `Error response from daemon: conflict: unable to remove repository reference "<image>" (must force) - container <id> is using its referenced image <id>` | A container, maybe a stopped one, uses that image. | Leave it, or ask the container's owner. Never `-f`. |
| `Error response from daemon: conflict: unable to delete <id> (must be forced) - image is referenced in multiple repositories` | You removed by ID; the image has several tags. | Remove each tag by name. |
| `docker system df` shows much less than the size of `docker_data.vhdx` | Space freed inside the file earlier. | Compaction gives it back. |
| `No space left on device` during a pull or build | C: or the space inside the virtual disk is full. | Step 3 first; then compaction in a window. |
