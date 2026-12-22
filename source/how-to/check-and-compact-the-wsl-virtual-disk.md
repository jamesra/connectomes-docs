---
page-kind: how-to
sources:
  - "Sam2Trainer:.claude/rules/wsl-data-disk.md (the Ubuntu ext4.vhdx fills its drive; at 0 bytes ext4 goes read-only and the disk later refuses to attach; sparse with discard; Docker Desktop holds the vhdx open; docker desktop stop, wsl --shutdown)"
  - "Sam2Trainer:docker/compose.cursor-dev.yaml (training mirrors and correction sets on the Ubuntu disk via \\\\wsl.localhost\\Ubuntu)"
  - "Sam2Trainer:scripts/WSL/wsl-training.README (mirror layout under ~/sam2-training)"
  - "wsl.exe --help, WSL 3.0.5 (--manage <Distro> --compact, --set-sparse, --shutdown)"
  - "docker desktop --help (start, stop, status)"
  - "Microsoft Learn: How to manage WSL disk space (locate the vhdx, df, read-only fallback, ERROR_SHARING_VIOLATION)"
  - "Microsoft Learn: Optimize-VHD (the disk must not be attached)"
  - "Read-only measurements on the dev box, 2026-12-06 (registry, file sizes, fsutil sparse queryflag, df, findmnt, docker system df)"
---

# Check and compact the WSL virtual disk when the drive under it fills

Measure the two virtual disks behind WSL and Docker Desktop on the [dev box](../reference/host-layout.md#dev-box), free space inside them, and,
only in an agreed window, compact them so the Windows drive gets the space back.

Linux files on the dev box live in virtual disk files (`.vhdx`) on Windows drives:

| Disk | Holds | Default place |
|---|---|---|
| The Ubuntu distribution's `ext4.vhdx` | The training-set mirrors and the gallery review lists ([Mirror and select a training set on the WSL disk](mirror-and-select-a-training-set-on-the-wsl-disk.md)), the correction service's published sets, everything in the WSL home folders | The distribution's folder (step 1) |
| Docker Desktop's `docker_data.vhdx` | Every image, container and named volume of every container on the dev box | `%LOCALAPPDATA%\Docker\wsl\disk\` (Docker Desktop's disk image location setting can move it) |

A virtual disk grows as files are written. It shrinks only when the freed space is handed back to Windows: by
itself when the disk is sparse and Linux discards freed blocks, otherwise only by compaction. When the Windows drive
under the Ubuntu disk reaches 0 bytes free, ext4 switches to read-only, the gallery's review decisions and new
mirrors can no longer be written, and the disk may later refuse to attach. That is the reason to act early.

```{warning}
Only the read-only checks in steps 1 and 2 were run for this page (on the dev box, 2026-12-06). Compaction
(step 4) was **not run**. It needs WSL stopped, and Docker Desktop keeps the WSL disks attached even when a
distribution is stopped, so Docker Desktop must stop too: **every container on the dev box stops**, including
the working Identity (sign-in for everyone), the segmentation servers, the galleries and any training run. Compaction
needs the dev box owner's approval and a maintenance window. Never compact to get out of a full disk in a
hurry; free space inside first (step 3).
```

## 1. Find the disks and the drives under them

In PowerShell on the dev box:

```powershell
Get-ChildItem HKCU:\Software\Microsoft\Windows\CurrentVersion\Lxss | ForEach-Object { $p = Get-ItemProperty $_.PSPath; "{0}`t{1}" -f $p.DistributionName, $p.BasePath }
Get-ChildItem "$env:LOCALAPPDATA\Docker\wsl" -Recurse -Filter *.vhdx | Select-Object FullName, @{n='GB';e={[math]::Round($_.Length/1GB)}}
Get-PSDrive -PSProvider FileSystem | Select-Object Name, @{n='FreeGB';e={[math]::Round($_.Free/1GB)}}
```

The first line gives each distribution's folder; its disk is `ext4.vhdx` there. The `docker-desktop` distribution's
own `ext4.vhdx` is small; Docker's data is `docker_data.vhdx`. Note the drive letter of each and its `FreeGB`.

## 2. Measure how much a compaction could give back

1. Whether each file is sparse, and how much of the drive it really takes (put the two paths from step 1 in
   `$files`):

   ```powershell
   $files = 'F:\WSL\Ubuntu\ext4.vhdx', "$env:LOCALAPPDATA\Docker\wsl\disk\docker_data.vhdx"
   Add-Type -Namespace W -Name K -MemberDefinition '[DllImport("kernel32.dll", CharSet=CharSet.Unicode)] public static extern uint GetCompressedFileSizeW(string f, out uint hi);'
   foreach ($f in $files) { $hi = 0; $lo = [W.K]::GetCompressedFileSizeW($f, [ref]$hi); fsutil sparse queryflag $f; "{0}: {1:N0} GB on the drive" -f (Split-Path $f -Leaf), ((([uint64]$hi -shl 32) + $lo) / 1GB) }
   ```

2. How much is in use inside, and whether the Ubuntu disk is still writable:

   ```powershell
   wsl -d Ubuntu -- df -h /
   wsl -d Ubuntu -- findmnt -no OPTIONS /
   docker system df
   ```

   `findmnt` should start with `rw` and include `discard`. `ro` means ext4 has already switched to read-only.

3. Read the numbers:

   | Disk | Compaction could return about | Notes |
   |---|---|---|
   | Sparse, mounted with `discard` | Its size on the drive minus `Used` in `df` | Freed space normally comes back by itself, so this gap stays small. |
   | Not sparse | Its size on the drive minus what is in use inside | The file never shrinks by itself; it stays at the largest size it ever reached. |

On 2026-12-06 the Ubuntu disk was sparse and mounted with `discard`: 781 GB on a drive with 151 GB free, 702 GB in
use inside. Docker's `docker_data.vhdx` was **not** sparse and took 970 GB on the system drive (105 GB free), while
`docker system df` counted about 650 GB in use, 400 GB of it in unused images.

## 3. Free space inside first (no window)

These run while everything works.

- **Ubuntu disk:** remove training-set mirrors nobody uses any more, after their owner agrees
  ([Mirror and select a training set on the WSL disk](mirror-and-select-a-training-set-on-the-wsl-disk.md)). On a
  sparse disk with `discard` the space returns to the drive at once; check with step 2.1. If a large gap stays,
  `sudo fstrim -v /` in Ubuntu hands back the blocks that were not discarded (not run for this page).
- **Docker's disk:** remove unused images and build cache as on [Free disk space on a host](free-disk-space-on-a-host.md),
  steps 4 and 5; never remove volumes. This frees space *inside* `docker_data.vhdx`, so Docker can grow again
  without growing the file. The Windows drive gets nothing back until the file is compacted.

If that is enough, stop here.

## 4. Compact in a window (owner's approval; not run)

1. Agree the window with the dev box owner ([Plan a maintenance window](plan-a-maintenance-window.md)) and tell
   users ([Tell users about a change](tell-users-about-a-change.md)): sign-in, segmentation and the galleries are
   down for the whole window.
2. Pause any training run and wait for its save
   ([Run training and serving on one GPU safely](run-training-and-serving-on-one-gpu.md), **Pause a run**). Shutting
   WSL down kills the trainer without a save.
3. Check that no mirror or other copy is running in Ubuntu (`pgrep -af 'rsync|sync_training_data'` prints nothing).
4. Stop Docker Desktop, then WSL, and check that every distribution is stopped:

   ```powershell
   docker desktop stop
   wsl --shutdown
   wsl -l -v
   ```

5. Compact the Ubuntu disk (WSL 2.x; `wsl --help` lists `--compact` under `--manage`):

   ```powershell
   wsl --manage Ubuntu --compact
   ```

   A disk that is not sparse can be made sparse at the same time, so later deletions return space by themselves:
   `wsl --manage Ubuntu --set-sparse true`.

6. Compact Docker's disk in an elevated PowerShell (Hyper-V module; the disk must not be attached):

   ```powershell
   Optimize-VHD -Path "$env:LOCALAPPDATA\Docker\wsl\disk\docker_data.vhdx" -Mode Full
   ```

7. Start Docker Desktop again: `docker desktop start`. The containers with a restart policy come back by themselves,
   the training container too (a run in it does not resume)
   ([Operate the training container and the galleries](operate-the-training-container-and-the-galleries.md)).
   Check the services as after a reboot ([Recover a host after a reboot or power cut](recover-a-host-after-a-reboot.md)),
   then resume the run.
8. Repeat step 2 and record the sizes before and after.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Wsl/Service/...ERROR_SHARING_VIOLATION` from `wsl --manage` | Docker Desktop still holds the disk. | `docker desktop stop`, `wsl --shutdown`, retry. |
| `Optimize-VHD` says the file is in use by another process | The same, or a disk mounted with `wsl --mount`. | As above; `wsl --unmount`. |
| `Optimize-VHD` is not recognized | The Hyper-V PowerShell module is not installed. | Use step 5's `wsl --manage` route for distribution disks; ask the owner before installing Windows features. |
| `touch: cannot touch '...': Read-only file system` in Ubuntu; `findmnt` shows `ro` | The drive under the disk filled and ext4 switched to read-only. | Free space on that Windows drive first; then restart WSL in a window. |
| `An error occurred mounting the distribution disk, it was mounted read-only as a fallback.` | The disk was damaged, for example by a full drive or a power cut. | Tell the owner; the repair (`e2fsck`) is on Microsoft's [How to manage WSL disk space](https://learn.microsoft.com/windows/wsl/disk-space). |
| The file is no smaller after compaction | Nothing was freed inside first, or the blocks were not discarded. | Step 3, then `fstrim` before the next window. |
