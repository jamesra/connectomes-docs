---
page-kind: how-to
sources:
  - "Docker Desktop for Windows, WSL 2 backend: data in %LOCALAPPDATA%\\Docker\\wsl (docker_data.vhdx in disk\\); Settings > Resources > Advanced moves it (Docker docs: Docker Desktop WSL 2 backend; Settings)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/State.cs (CachePath, GetTextureCachePath: %LOCALAPPDATA%\\Viking\\Cache\\<volume>)"
  - "Viking-Net4.8:Clients/Viking/NGVV/TextureCache.cs (MaxCacheSize 1 GB) and Clients/Common/DataStructures/TimeQueueCache.cs (ReduceCacheFootprint trims only entries it indexed)"
  - "Viking-Net4.8:Clients/Viking/NGVV/VikingApplicationContext.cs (PopulateCache indexes only the volume being opened)"
  - "Viking-Net4.8:Clients/Viking/NGVV/ExitStallDump.cs (exit-stall-*.dmp in Logs, newest only)"
  - "Microsoft Learn: Optimize-VHD (Hyper-V module; the disk must not be attached); diskpart compact vdisk"
  - "Read-only measurements on a Windows workstation running this stack, 2026-12-07: Get-PSDrive, file and folder sizes under %LOCALAPPDATA%\\Docker, %LOCALAPPDATA%\\Viking and %TEMP%, fsutil sparse queryflag. Nothing was removed, stopped or compacted for this page."
---

# Keep a Windows dev box's C: drive from filling

What grows on the system drive (C:) of a Windows machine that runs Docker Desktop and Viking for this stack, how to
measure each part without changing anything, and what each way of reclaiming space costs.

A full C: stops more than one thing at once: Docker can no longer pull, build or write container logs, so services
on the machine fail in ways that look unrelated, and Windows itself fails updates. Viking stops caching tiles, so
tracing slows down. Check C: weekly, and act while there is still room.

For a [dev box](../reference/host-layout.md#dev-box) that runs shared services, the Docker part is covered in more
detail by [Free disk space on the dev box](free-disk-space-on-the-dev-box.md) and
[Check and compact the WSL virtual disk](check-and-compact-the-wsl-virtual-disk.md). Linux hosts:
[Free disk space on a host](free-disk-space-on-a-host.md).

```{note}
Only the measurements in step 1 were run for this page (2026-12-07). Nothing was pruned, deleted, stopped or
compacted. The commands in step 3 change things: read each one's cost first.
```

## What grows on C:

| What | Where | Grows when | Shrinks by itself? |
|---|---|---|---|
| Docker Desktop's virtual disk, `docker_data.vhdx` | `%LOCALAPPDATA%\Docker\wsl\disk\` | Images are pulled or built, build cache fills, containers write logs or data, volumes fill | **No.** Removing images frees space inside the file, not on C:. |
| Viking's tile cache | `%LOCALAPPDATA%\Viking\Cache\<volume>\Textures\` | You step through sections of a volume | Only for the volume you have open ([Viking's local files](../reference/vikings-local-files.md#the-cache-one-folder-per-volume)) |
| Viking's logs and dumps | `%LOCALAPPDATA%\Viking\Logs\` | Each session; a memory dump when Viking hangs while closing | Yes: Viking keeps a fixed number of logs and the newest dump |
| Docker Desktop update downloads | `%TEMP%\DockerDesktopUpdates\` and `%TEMP%\DockerDesktop\` | Each update Docker Desktop downloads | No |
| Tool scratch folders and package caches | `%TEMP%\<tool>\`, pip, NuGet and npm caches, local build output | Agents, builds and package installs | Rarely |

### Why `docker_data.vhdx` never shrinks by itself

Docker Desktop runs its engine in a WSL 2 virtual machine. Every image, container, volume and build cache lives in
one virtual disk file. When Linux writes into it, the file grows on C:. When Linux deletes, the blocks are free
inside the file but the file keeps its size, unless the file is sparse and the freed blocks are handed back. On the
machine measured for this page the file was **not** sparse, so it stays at the largest size it ever reached.

So `docker image rm` and `docker builder prune` stop the file from growing further; they never raise C:'s free
space. Only compacting the file (with Docker stopped) or moving it to another drive does.

## 1. Measure (read-only)

Run in PowerShell 7 as yourself. None of these commands change anything.

1. Free space on C: and the size of Docker's disk files, and whether Docker's disk is sparse:

   % check: skip runs on a Windows machine with Docker Desktop
   ```powershell
   Get-PSDrive C | Select-Object Name, @{n='UsedGB';e={[math]::Round($_.Used/1GB)}}, @{n='FreeGB';e={[math]::Round($_.Free/1GB)}}
   Get-ChildItem "$env:LOCALAPPDATA\Docker\wsl" -Recurse -Filter *.vhdx | Select-Object FullName, @{n='GB';e={[math]::Round($_.Length/1GB,1)}}
   fsutil sparse queryflag "$env:LOCALAPPDATA\Docker\wsl\disk\docker_data.vhdx"
   ```

   If Docker Desktop's disk image location was moved, the second line finds nothing: look in the folder set under
   **Settings > Resources > Advanced**.

2. How much Docker uses inside its disk. The gap between this and the file size is what compacting could return:

   % check: skip runs on a Windows machine with Docker Desktop
   ```powershell
   docker system df
   ```

3. The other folders (this reads every file, so it takes a minute or more on a large cache):

   % check: skip runs on a Windows machine
   ```powershell
   function Get-FolderGB($p) { if (Test-Path $p) { [pscustomobject]@{ Path = $p; GB = [math]::Round(((Get-ChildItem $p -Recurse -File -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum) / 1GB, 2) } } }
   Get-ChildItem "$env:LOCALAPPDATA\Viking\Cache" -Directory -ErrorAction SilentlyContinue | ForEach-Object { Get-FolderGB $_.FullName }
   Get-FolderGB "$env:LOCALAPPDATA\Viking\Logs"
   Get-ChildItem $env:TEMP -Directory -Force -ErrorAction SilentlyContinue | ForEach-Object { Get-FolderGB $_.FullName } | Sort-Object GB -Descending | Select-Object -First 10
   ```

4. When each Viking volume's tiles were last written. A volume you stopped opening keeps its cache at its last size:

   % check: skip runs on a Windows machine with Viking
   ```powershell
   Get-ChildItem "$env:LOCALAPPDATA\Viking\Cache" -Directory | ForEach-Object { $f = Get-ChildItem "$($_.FullName)\Textures" -Recurse -File -ErrorAction SilentlyContinue | Measure-Object LastWriteTime -Maximum; '{0}: last tile {1}' -f $_.Name, $f.Maximum }
   ```

What the measurement showed on one workstation (2026-12-07): `docker_data.vhdx` was the largest single file on C:
by far and not sparse; Viking's cache held several gigabytes for two volumes not opened for over a month; one
Viking memory dump in `Logs` was about 3 GB; an agent's scratch folder in `%TEMP%` held more than any other `%TEMP%`
folder; the NuGet package folders held over 15 GB; Docker Desktop update downloads were under 1 GB.

## 2. Decide

Start with the cheapest item that returns real space on C:. Docker cleanups come first only to stop the growth;
they return nothing to C: until step 3.5 or 3.6.

| Item | Returns space on C: | Cost |
|---|---|---|
| Viking cache of volumes you no longer open (3.1) | At once | Those volumes load tiles at network speed the next time |
| Viking memory dump in `Logs` (3.2) | At once | None, once the developers have it or don't need it |
| Docker Desktop update downloads (3.3) | At once | An update downloads again if it was not installed yet |
| Package caches and tool scratch folders (3.4) | At once | The next install or build downloads again |
| Unused Docker images and build cache (3.5) | **No**, only inside `docker_data.vhdx` | Images pull again; the next build is slower |
| Docker volume by name (3.5) | **No**, only inside `docker_data.vhdx` | The data in that volume is gone for good |
| Compact `docker_data.vhdx` (3.6) | Yes: the gap from step 1.2 | Every container on the machine stops for the window |
| Move Docker's disk to another drive (3.7) | Yes: the whole file | Every container stops while it moves; the other drive must hold the whole file |

## 3. Reclaim

### 3.1 Viking's tile cache

For the open volume, **Volume → Clear Image Cache** ([Clear Viking's image cache](clear-vikings-image-cache.md)).
For a volume you no longer open, close every Viking window, then delete that volume's folder by its exact path:

% check: skip deletes files on the reader's machine
```powershell
Remove-Item -Recurse -LiteralPath "$env:LOCALAPPDATA\Viking\Cache\<volume>\Textures"
```

Only `Textures` is removed, so your bookmarks and section settings stay. Nothing changes on the server or in the
annotations. Which other files in the folder are safe to delete:
[Viking's local files](../reference/vikings-local-files.md#the-cache-one-folder-per-volume).

### 3.2 Viking's logs and dumps

With Viking closed, delete `exit-stall-*.dmp` in `%LOCALAPPDATA%\Viking\Logs\` once it has been sent with a bug
report or is not wanted. Keep the newest session logs if you may report a problem
([Viking's local files](../reference/vikings-local-files.md), Logs).

### 3.3 Docker Desktop update downloads

When Docker Desktop shows no pending **Update and restart** and `docker desktop version` reports the version you
expect, the installers in `%TEMP%\DockerDesktopUpdates\` are no longer needed. Delete them by name, or let Windows
**Settings > System > Storage > Temporary files** remove them. Installing an update itself is a planned job on a
machine that serves others: [Update Docker Desktop on the dev box safely](update-docker-desktop-on-the-dev-box-safely.md).

### 3.4 Package caches and tool scratch folders

Use each tool's own clean command rather than deleting its folder, so it can't remove something in use:

% check: skip changes caches on the reader's machine
```powershell
pip cache purge
dotnet nuget locals http-cache --clear
npm cache clean --force
```

The NuGet global packages folder (`%USERPROFILE%\.nuget\packages`) is often the largest. `dotnet nuget locals
global-packages --clear` empties it; the next restore of every .NET solution downloads all its packages again, and
a build without network access fails until then. Close Visual Studio and stop running builds first.

Measure the caches before choosing:

% check: skip runs on a Windows machine
```powershell
"$env:LOCALAPPDATA\pip\Cache", "$env:USERPROFILE\.nuget\packages", "$env:LOCALAPPDATA\NuGet\v3-cache", "$env:LOCALAPPDATA\npm-cache" | ForEach-Object { Get-FolderGB $_ }
```

(`Get-FolderGB` is defined in step 1.3.)

For a scratch folder under `%TEMP%` that an agent or a build made, ask whoever made it, then delete it by its exact
path. Never delete a folder whose owner is still running.

### 3.5 Docker images, build cache and volumes

Remove images by name and old build cache as in [Free disk space on a host](free-disk-space-on-a-host.md), steps 4
and 5; what is safe to remove on a machine with shared services is in
[Free disk space on the dev box](free-disk-space-on-the-dev-box.md), step 3.

```{warning}
`docker system prune` also removes every **stopped** container, and some containers are stopped on purpose (a
training run between epochs, a development container holding work). `docker volume prune` and
`docker system prune --volumes` delete volumes that hold certificates and databases. Use neither; remove images and
volumes by name.
```

Remove a volume only by name, after checking that no container, running or stopped, uses it:

% check: skip changes Docker data
```powershell
docker ps -a --filter volume=<volume>
docker volume rm <volume>
```

An empty first list is required; the second command cannot be undone.

### 3.6 Compact `docker_data.vhdx` (planned window)

This is the step that gives C: the space back. Docker Desktop and WSL must be stopped, so every container on the
machine stops. On a machine that serves others, follow
[Check and compact the WSL virtual disk](check-and-compact-the-wsl-virtual-disk.md), step 4, which includes the
notice to users and the restart checks.

The short form, after 3.5:

1. `docker desktop stop`, then `wsl --shutdown`, then `wsl -l -v` shows every distribution `Stopped`.
2. In an elevated PowerShell with the Hyper-V module:

   % check: skip needs Docker stopped and an elevated shell
   ```powershell
   Optimize-VHD -Path "$env:LOCALAPPDATA\Docker\wsl\disk\docker_data.vhdx" -Mode Full
   ```

   Without the Hyper-V module (Windows Home, or the feature not installed), run `diskpart` in an elevated shell and
   type, with your own path:

   % check: skip diskpart commands, typed at its prompt
   ```text
   select vdisk file="C:\Users\<you>\AppData\Local\Docker\wsl\disk\docker_data.vhdx"
   attach vdisk readonly
   compact vdisk
   detach vdisk
   exit
   ```

3. `docker desktop start`, then check the containers you expect are back (`docker ps`).
4. Repeat step 1.1 and write down the size before and after.

Compacting takes longer the larger the file; plan for it to take a while on a file of hundreds of gigabytes.

### 3.7 Move Docker's disk to another drive

When C: is small, keep Docker's disk on a larger data drive: Docker Desktop, **Settings > Resources > Advanced >
Disk image location**, choose a folder on the other drive, then **Apply & restart**. Docker stops every container
while it moves the disk. The new drive needs free space for the whole file; compact first (3.6) to move less.
Afterwards run step 1.1 against the new folder to confirm where the file is, and that the old folder on C: no longer
holds it.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| C: free space unchanged after `docker image rm` or `docker builder prune` | `docker_data.vhdx` does not shrink by itself | Expected: 3.6 or 3.7. |
| `Optimize-VHD : The term 'Optimize-VHD' is not recognized` | The Hyper-V PowerShell module is not installed | Use the `diskpart` route in 3.6. |
| `Optimize-VHD` or `diskpart` says the file is in use | Docker Desktop or WSL still holds the disk | `docker desktop stop`, `wsl --shutdown`, retry. |
| `Error response from daemon: remove <volume>: volume is in use` | A container, perhaps a stopped one, uses the volume | Leave it, or ask the container's owner. |
| `No space left on device` during a pull or build | C:, or the space inside `docker_data.vhdx`, is full | 3.1 to 3.4 for room on C:, 3.5 for room inside the disk. |
| Viking's cache for one volume keeps growing past what you expect | Trimming runs only while that volume is open, on the tiles it indexed when the volume opened | Clear it (3.1). |
| `Remove-Item` fails on a Viking cache file | Viking, or a virus scanner, has the file open | Close every Viking window and retry. |

## Related

- [Free disk space on the dev box](free-disk-space-on-the-dev-box.md): which Docker images and volumes a shared dev
  box can give up.
- [Rotate Docker console logs on the dev box](rotate-docker-console-logs-on-the-dev-box.md): container logs also
  grow inside `docker_data.vhdx`.
- [Viking's local files](../reference/vikings-local-files.md): every file Viking keeps.
