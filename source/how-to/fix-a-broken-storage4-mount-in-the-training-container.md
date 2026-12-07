---
page-kind: how-to
sources:
  - "Sam2Trainer:docker/mount-network-shares.sh (manifest, .cred copy to /run/nornir-cifs-creds, already-mounted skip, uid/gid appended, error messages)"
  - "Sam2Trainer:docker/cursor-dev-entry.sh (mounts once at start, then drops CAP_SYS_ADMIN; mkdir of the TensorBoard folder under SAM2_CHECKPOINT_ROOT)"
  - "Sam2Trainer:docker/drop-sys-admin-after-mounts.sh (setpriv drops sys_admin from the entry process and its children)"
  - "Sam2Trainer:docker/example.compose.net-mounts.override.yaml (CAP_SYS_ADMIN, DAC_READ_SEARCH, apparmor unconfined, NORNIR_NET_MOUNTS=1, manifest and creds binds)"
  - "Sam2Trainer:docker/compose.cursor-dev.yaml (SAM2_CHECKPOINT_ROOT has no default; the override is a separate file)"
  - "Sam2Trainer:docker/run-cursor-dev.ps1 (stops with 'Missing compose.net-mounts.override.yaml' when the override is absent)"
  - "Sam2Trainer:docker/docker-build.ps1 (refuses when the override is missing, 86c3308)"
  - "Sam2Trainer:sam2_segmentation_trainer (atomic_torch_save retries after OSError at 10, 30, 90 s, 86c3308)"
  - "Sam2Trainer:docker/Dockerfile (no USER: the entry runs as root)"
  - "Sam2Trainer:sam2_segmentation_trainer/checkpoint.py (atomic_torch_save: .tmp, .bak, replace; load_latest_checkpoint falls back to .bak, never .tmp)"
  - "Sam2Trainer:sam2_segmentation_trainer/train.py (save_now every training.save_every_n_steps, no error handling around the save; SummaryWriter under run_dir/tb)"
  - "Sam2Trainer:sam2_segmentation_trainer/config/em_finetune.yaml (save_every_n_steps 200, data.registration_root /storage4)"
  - "Sam2Trainer:README.md (Run / Dev Container: SAM2_CHECKPOINT_ROOT; Verify: findmnt /storage4)"
  - "Sam2Trainer:.cursor/skills/sam2trainer-startup/SKILL.md (Touching a run: ask before pausing or restarting)"
  - "D:/Docker/Run/nornir-dev/net-mounts/nas-mounts.tsv on the dev box (the /storage4 row; read 2026-12-06, no addresses copied)"
  - "Linux kernel CIFS client (fs/smb/client): soft mounts return errors while the server is unreachable and reconnect by themselves"
---

# Fix a broken /storage4 mount in the training container

Find out whether the NAS share at `/storage4` in the SAM2 training container still works, and repair it before the
run's next save fails.

The training container mounts the lab NAS at `/storage4` once, when it starts. Everything a run must keep goes there:
its run folder (`/storage4/Sam2Trainer/runs/<run>`, `/storage4/Sam2Trainer/SEM/runs/<run>` for SEM) with `last.pt`,
`best_model.pt` and the TensorBoard events, and the volumes' registration files the trainer reads to place outlines
carried from adjacent sections (`data.registration_root`). The trainer saves `last.pt` every 200 optimizer steps
(`training.save_every_n_steps`) and when it is paused, and writes `best_model.pt` after a better epoch. A save into a
broken share is retried after 10, 30 and 90 seconds, each failure logged as `CHECKPOINT SAVE FAILED ...` (from
Sam2Trainer 86c3308; before it, the first failure ended the run). A short outage is survived. If the share is still
broken after the last retry, the run ends with the previous good file kept, and the work since that save is trained
again after the resume.

The container is described in [Operate the training container and the galleries](operate-the-training-container-and-the-galleries.md).
The separate, read-only `/mnt/y` mount in WSL is on [Mount the NAS in WSL for the training mirror](mount-the-nas-in-wsl-for-the-training-mirror.md).

```{warning}
**Untested.** Only read-only checks were run for this page (on the dev box, 2026-12-06): the container's
settings, the `/storage4` row of the share list, and the kernel log. The training container was stopped at the
time, so the in-container checks were run in the Nornir container that mounts `/storage4` with the same script.
The repair steps (3 and 4) follow the scripts and were never run. A run belongs to whoever started it: ask them
before you remount, pause or recreate anything.
```

## Symptoms

| What you see | Where |
|---|---|
| `Traceback` ending in `OSError: [Errno 112] Host is down`, `[Errno 5] Input/output error`, `[Errno 116] Stale file handle` or `[Errno 13] Permission denied`, just after a `saved last.pt` would be due | `train.log` ([Watch a training run's health](watch-a-training-runs-health.md), step 2) |
| No new `step` line for many minutes, and no validation running | `train.log`; the data loaders wait on the registration files |
| TensorBoard shows no new points for the run, while `train.log` moves | `http://127.0.0.1:8060/` |
| `CIFS: VFS: ... has not responded in 180 seconds. Reconnecting...` | Kernel log (step 1.4) |
| `/mnt/y` in WSL fails too | The NAS or the network is down, not only the container's mount |

## 1. Check, read-only

All commands run in PowerShell on the [dev box](../reference/host-layout.md#dev-box). Put the run's name in place of `<run>` (`docker exec
sam2-trainer-cursor-dev-1 pgrep -af '[b]in/sam2-em-train'` shows it in `training.run_name`).

1. Is the container up, and was it started with the share list?

   ```powershell
   docker ps -a --filter name=sam2-trainer-cursor-dev --format '{{.Names}}\t{{.Status}}'
   docker inspect sam2-trainer-cursor-dev-1 --format '{{json .HostConfig.CapAdd}}'
   docker inspect sam2-trainer-cursor-dev-1 --format '{{range .Config.Env}}{{println .}}{{end}}' | Select-String '^NORNIR_NET_MOUNTS=|^SAM2_CHECKPOINT_ROOT='
   ```

   A container started with the share list has `CAP_SYS_ADMIN` in `CapAdd` and `NORNIR_NET_MOUNTS=1`.

2. Is `/storage4` a CIFS mount?

   ```powershell
   docker exec sam2-trainer-cursor-dev-1 findmnt -no FSTYPE,OPTIONS /storage4
   ```

   A working mount prints `cifs` and options that include `soft` and `echo_interval=60`. **Nothing printed** is the
   silent failure: `/storage4` is then a plain folder inside the container, and checkpoints written there are lost
   when the container is recreated. Go to step 4.

3. Does it answer? `timeout` stops a hung read after 20 seconds:

   ```powershell
   docker exec sam2-trainer-cursor-dev-1 timeout 20 ls /storage4/Sam2Trainer/runs/<run>
   docker exec sam2-trainer-cursor-dev-1 timeout 20 stat -c '%y %s %n' /storage4/Sam2Trainer/runs/<run>/last.pt
   ```

   For SEM use `/storage4/Sam2Trainer/SEM/runs/<run>`. The listing shows `last.pt`, `best_model.pt` and `tb`; `stat` gives the time of the last save. Exit code 124
   (no output) means the read hung; an `ls: cannot access` line names the error.

4. What did the kernel say? Docker Desktop's containers and the WSL Ubuntu distribution share one Linux kernel, so
   the container's CIFS messages appear in Ubuntu's kernel log:

   ```powershell
   wsl -d Ubuntu -- sh -c 'dmesg | grep -i cifs | tail -n 20'
   ```

   `CIFS: Attempting to mount ...` lines are normal start-ups. `has not responded in 180 seconds. Reconnecting...`
   means the NAS stopped answering. `Send error in SessSetup = -13` or `cifs_mount failed w/return code = -13`
   means the NAS refused the login.

5. Is it the NAS or only this mount? In WSL, check the port and the WSL mount
   ([Mount the NAS in WSL for the training mirror](mount-the-nas-in-wsl-for-the-training-mirror.md), steps 1 and 2):

   ```bash
   timeout 4 bash -c '</dev/tcp/<nas>/445' && echo open
   ls /mnt/y/SAM2TrainingData
   ```

## 2. Decide

| Step 1 found | Cause | What to do |
|---|---|---|
| Reads hang or fail, port 445 closed, `/mnt/y` fails too | NAS or network down | Fix the network or wait for the NAS. The mount is `soft`: the kernel reconnects by itself when the NAS answers again. Repeat step 1.3; if it answers before the next save, nothing else is needed. |
| Port open, `/mnt/y` works, the container's reads still fail; kernel log shows `-13` | The NAS password changed after the container started | Update the `.cred` file (below), then step 3. |
| Port open, `/mnt/y` works, reads fail with `Stale file handle` or hang | The connection did not recover | Step 3. |
| `findmnt` prints nothing, or `CapAdd` is `null` | The container was started without the share list | Step 4. |
| Everything answers | The share is fine | Look elsewhere: [Watch a training run's health](watch-a-training-runs-health.md), **When to tell the run's owner**. |

A run whose save already failed has ended. Fix the mount (step 3 or 4), then resume it from its last good save
(step 5).

**The `.cred` file.** The container reads the NAS login from the folder named by `NORNIR_NET_CREDS_DIR_HOST` in the
shared `.env` (`D:\Docker\Run\nornir-dev\secrets\net-creds` by default), file `storage4.cred`. The same login is in
WSL's `/root/.storage4.cred` and on the build hosts; [Change an IIS pool account's password](change-an-iis-pool-accounts-password.md),
step 5.5, lists every copy. Never paste it anywhere else ([Rotate a secret](rotate-a-secret.md)).

```{important}
Don't pause the run to protect it while the share is broken: a pause writes `last.pt` to the same share, so the
pause fails the same way. Fix the share first, then pause if you still need to.
```

## 3. Remount in the running container (untested)

This keeps the run going if it works. The entry script dropped the right to mount from the trainer's own processes,
but a `docker exec` command gets the container's configured rights again, and the container still has the share
list and the `NORNIR_NET_MOUNTS=1` setting.

1. Ask the run's owner.
2. Detach the broken mount. `-l` lets go of it even while files on it are open:

   ```powershell
   docker exec sam2-trainer-cursor-dev-1 umount -l /storage4
   ```

3. Mount it again with the same script the container ran at start. It copies the `.cred` files again, so a changed
   password is picked up:

   ```powershell
   docker exec sam2-trainer-cursor-dev-1 bash /usr/local/bin/mount-network-shares.sh
   ```

   It prints `mount-network-shares: mount -t cifs //<nas>/... /storage4` and then the share's `findmnt` line.

4. Repeat steps 1.2 and 1.3. Then watch `train.log` for the next `saved last.pt (epoch <e> step <s>)` line and check
   with `stat` (step 1.3) that `last.pt` got that time.

Not known, because this was never run: files the trainer and TensorBoard kept open stay on the old, detached
mount. The trainer opens `last.pt` afresh at every save, so saves should go to the new mount; the open TensorBoard
event file may keep failing until the run is resumed. If any write fails after the remount, go to step 4.

## 4. Recreate the container (ends the run)

When the container never had the share, or step 3 fails. Recreating it stops the trainer without a save: up to
200 optimizer steps are trained again after the resume.

1. Ask the run's owner, and record the trainer's command line (`pgrep`, step 1) so you can resume it.
2. Check that the share list exists: `D:\Docker\Run\sam2-dev\compose.net-mounts.override.yaml`. Both `docker-build.ps1`
   (from Sam2Trainer 86c3308; older copies left it out without a word) and `run-cursor-dev.ps1` stop with
   `Missing compose.net-mounts.override.yaml under ...` when it is missing.
3. Stop and start the container as on
   [Operate the training container and the galleries](operate-the-training-container-and-the-galleries.md), **Stop
   them** and **Start the training container**. A plain `docker restart` keeps the container's settings, so it does
   not help when the share list was missing; start it with the script.
4. Check that the log shows `mount-network-shares: mount -t cifs ...` and
   `drop_sys_admin_after_mounts: dropping CAP_SYS_ADMIN via setpriv`, then repeat step 1.

```powershell
docker logs sam2-trainer-cursor-dev-1 2>&1 | Select-String 'mount-network-shares|drop_sys_admin'
```

## 5. Resume from the last good save

1. Look at the run folder (step 1.3, with `ls -l`). A save writes `last.pt.tmp` first, then moves the old
   `last.pt` to `last.pt.bak` and the new file into place. The trainer loads `last.pt`, or `last.pt.bak` when
   `last.pt` is missing or unreadable, and never the `.tmp`.
2. Resume as on [Run training and serving on one GPU safely](run-training-and-serving-on-one-gpu.md), **Resume a
   run**. The trainer prints `resumed <run>/last.pt at epoch <e> step <s> (opt_step <n>)`.

## Troubleshooting

Messages from the mount script (`docker logs sam2-trainer-cursor-dev-1`, or the output of step 3):

| Message | Cause | Fix |
|---|---|---|
| `mount-network-shares: FAILED mounting //<nas>/... -> /storage4`, then `mount error(13): Permission denied` | Wrong login in `storage4.cred`. | Fix the `.cred` file (step 2), then step 3. |
| `mount error(113): No route to host` or `mount error(112): Host is down` | The NAS does not answer. | Step 1.5; wait for the NAS. |
| `mount error(2): No such file or directory` | The share path in `nas-mounts.tsv` is wrong. | Check the `/storage4` row with the storage administrator. |
| `mount-network-shares: credential file must be mode 0600 for mount.cifs ...` | The script's private copy failed. | Look at the lines before it; the copy is made in `/run/nornir-cifs-creds`. |
| `mount-network-shares: no *.cred files under /run/secrets/net-creds` or `credentials dir missing: /run/secrets/net-creds` | The creds folder is not bound into the container. | Check `NORNIR_NET_CREDS_DIR_HOST` in the shared `.env`, then step 4. |
| `mount-network-shares: NORNIR_NET_MOUNTS=1 but manifest missing: /etc/nornir-net-mounts/nas-mounts.tsv` | The share-list folder is not bound. | Check `NORNIR_NET_MOUNTS_DIR_HOST` in the shared `.env`, then step 4. |
| `mount-network-shares: must run as root to call mount(2) (got uid=...)` | Step 3 ran as another user. | Run it without `-u`, or with `-u root`. |
| `mount: /storage4: permission denied.` or `Operation not permitted` in step 3 | The container has no `CAP_SYS_ADMIN` (step 1.1). | Step 4. |
| `mount-network-shares: already mounted /storage4 (cifs ...)` and reads still fail | Step 3.2 was skipped; the script leaves an existing CIFS mount alone. | Step 3.2, then 3.3. |
| `umount: /storage4: not mounted.` | Nothing was mounted there. | Go on with step 3.3, or step 4 if `CapAdd` is `null`. |
| Kernel log: `has not responded in 180 seconds. Reconnecting...` | The NAS stopped answering for at least three 60-second echo intervals. | Step 1.5. |
