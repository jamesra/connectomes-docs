---
page-kind: how-to
sources:
  - "Sam2Trainer:scripts/WSL/wsl-training.README (One-time setup: cifs-utils, credentials file, mount options, fstab line, errors)"
  - "Sam2Trainer:scripts/WSL/sync_training_data.sh (TRAINING_DATA_SRC default /mnt/y/SAM2TrainingData, missing source)"
  - "Sam2Trainer:scripts/WSL/training_data_common.sh (resolve_training_src: refuses a missing <modality> folder, 5679a3b)"
  - "Sam2Trainer:docker/cursor-dev-entry.sh (the training container mounts its own shares)"
---

# Mount the NAS in WSL for the training mirror

Mount the lab NAS read-only at `/mnt/y` in the [dev box](../reference/host-layout.md#dev-box)'s WSL (Ubuntu), so the mirror scripts can copy
training sets from it, and keep the mount working after restarts.

The mirror ([Mirror and select a training set on the WSL disk](mirror-and-select-a-training-set-on-the-wsl-disk.md))
reads each set from `/mnt/y/SAM2TrainingData/TEM` or `/SEM`. WSL's own `drvfs` often cannot mount a mapped Windows
drive (`Y:`), so the share is mounted with CIFS, read-only: the mirror never writes to the NAS. This mount is only
for the mirror; the training container mounts its own shares when it starts
([Operate the training container and the galleries](operate-the-training-container-and-the-galleries.md)).

```{warning}
Only the checks in step 1 were run for this page (read-only, on the dev box, 2026-12-06). The mount steps follow
the Sam2Trainer [WSL README](https://github.com/jamesra/Sam2SegmentationTrainer/blob/master/scripts/WSL/wsl-training.README)
and were not run. Unmounting `/mnt/y` stops a mirror that is copying: check none runs first.
```

Below, `<nas>` is the NAS server's name or address and `<share>` its share; ask the storage administrator. All
commands run in the WSL Ubuntu shell.

## 1. Check the current state

```bash
mount | grep ' /mnt/y '
grep -c /mnt/y /etc/fstab
ls /mnt/y/SAM2TrainingData
```

A working mount prints one `type cifs (ro,...)` line, a count of `1`, and the `TEM` and `SEM` folders. If all three
are fine, you are done; go to step 5 only to check large reads.

## 2. Install the CIFS tools and the mount point

```bash
sudo apt update && sudo apt install -y cifs-utils
sudo mkdir -p /mnt/y
timeout 4 bash -c '</dev/tcp/<nas>/445' && echo open
```

No `open`: WSL cannot reach the NAS on SMB. Check the Windows host's network (VPN, Wi-Fi off the lab network)
before going on.

## 3. Store the NAS login for root only

```bash
sudo nano /root/.storage4.cred
sudo chmod 600 /root/.storage4.cred
```

The file has two lines, `username=<user>` and `password=<password>`, with no leading spaces. It is the same login
the training container uses for the NAS. Never commit or paste it anywhere else
([Rotate a secret](rotate-a-secret.md)).

## 4. Mount by hand, then make it last

1. Find your user and group numbers (`id -u`, `id -g`; usually `1000`).
2. Mount once by hand:

   ```bash
   sudo mount -t cifs //<nas>/<share> /mnt/y -o credentials=/root/.storage4.cred,uid=$(id -u),gid=$(id -g),vers=3.1.1,ro,rsize=8388608,wsize=8388608,cache=loose,actimeo=20,nostrictsync,nobrl,noperm,mfsymlinks,iocharset=utf8
   ls /mnt/y/SAM2TrainingData/TEM
   ```

3. When that lists the sets, unmount and add the same options to `/etc/fstab`, plus `_netdev,nofail`, with your
   numbers in place of `1000`:

   ```bash
   sudo umount /mnt/y
   echo '//<nas>/<share> /mnt/y cifs credentials=/root/.storage4.cred,uid=1000,gid=1000,vers=3.1.1,ro,rsize=8388608,wsize=8388608,cache=loose,actimeo=20,nostrictsync,nobrl,noperm,mfsymlinks,iocharset=utf8,_netdev,nofail 0 0' | sudo tee -a /etc/fstab
   sudo mount -a && ls /mnt/y/SAM2TrainingData/TEM
   ```

WSL mounts the `/etc/fstab` entries when the distribution starts. `nofail` lets WSL start when the NAS is off; the
share is then simply missing until `sudo mount /mnt/y`.

What the options do:

| Option | Why |
|---|---|
| `ro` | The mirror only reads; nothing on the WSL side can change the NAS copy. |
| `uid`, `gid` | Files show as yours, so the scripts can read them without `sudo`. |
| `vers=3.1.1` | SMB 3.1.1. If the NAS refuses it, try `vers=3.0`. |
| `rsize`, `wsize` | 8 MB reads: faster copies of large image files. |
| `actimeo=20` | Folder listings are cached 20 s, so a set just written on the NAS can take that long to appear. Wait before mirroring. |
| `multichannel,max_channels=4` | Optional: more parallel connections for large copies. |

## 5. Check that large files read

A listing proves little: a bad mount can list folders and still fail large reads. Read one large file through
(not run for this page):

```bash
ls -lS /mnt/y/SAM2TrainingData/TEM/<set>/<volume> | head -n 3
dd if=/mnt/y/SAM2TrainingData/TEM/<set>/<volume>/annotation_crops.sqlite of=/dev/null bs=8M status=progress
```

`dd` should end with the file's full size and no `Input/output error`.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `mount error(2): No such file or directory` | The share or path in `//<nas>/<share>` does not exist on the NAS. | Check the share name and path with the storage administrator. |
| `mount error(113): No route to host` | WSL cannot reach the NAS: NAS off, or the Windows host is off the lab network. | Step 2's port check; then `sudo mount /mnt/y`. |
| `mount error(13): Permission denied` | Wrong user or password in `/root/.storage4.cred`, or the password changed. | Fix the file (step 3). After a password change: [Change an IIS pool account's password](change-an-iis-pool-accounts-password.md), step 5.5, lists the other `.cred` files with the same login. |
| `mount error(95): Operation not supported` | The NAS does not support an option asked for (on build hosts this was `seal` with encryption off). | Try `vers=3.0`; for encryption see [Change a NAS address or SMB encryption](change-a-nas-address-or-smb-encryption.md). |
| `bad option; for several filesystems (e.g. nfs, cifs) you might need a /sbin/mount.<type> helper program.` | `cifs-utils` is not installed. | Step 2. |
| Mirror: `no TEM folder under /mnt/y/SAM2TrainingData (is the NAS share mounted? ls /mnt/y/SAM2TrainingData)` (from Sam2Trainer 5679a3b; older scripts say `missing source /mnt/y/SAM2TrainingData/<set>` or `no version directories under /mnt/y/SAM2TrainingData`) | The share is not mounted. | `sudo mount /mnt/y`, then step 1. |
| Mirror: `no SEM folder under /mnt/y/SAM2TrainingData` | The same for SEM. | `sudo mount /mnt/y`. |
| Mirror: `missing source /mnt/y/SAM2TrainingData/TEM/<set>` | The share is mounted but that set is not on the NAS. | `ls /mnt/y/SAM2TrainingData/TEM`; check the set name. |
| A set just exported on the NAS is not listed | `actimeo=20` caching. | Wait 20 s and list again. |
| After a restart `/mnt/y` is empty | The NAS or network was not up when WSL started (`nofail`). | `sudo mount /mnt/y`. |
