---
page-kind: how-to
sources:
  - connectomes-deploy:stacks.psd1
  - connectomes-deploy:Initialize-DockerHost.ps1
  - connectomes-deploy:stacks/nornir-build/example.nornir-build.run.env
  - connectomes-deploy:stacks/nornir-build/example.net-creds.cred
  - nornir:nornir-docker/start-nornir-build.ps1
  - nornir:nornir-docker/Test-NornirGpu.ps1
  - nornir:nornir-docker/mount-network-shares.sh
  - nornir:nornir-docker/dev/example.nas-mounts.tsv
  - nornir:nornir-docker/dev/example.modules-load.net-shares.conf
  - nornir:nornir-docker/docker-pull.ps1
  - nornir:nornir-docker/nd-build.ps1
---

# Run the build appliance

Set up `nornir-build`, the container that builds {term}`volumes <volume>` from the NAS, and open a shell in it to run
a build.

The appliance runs on the {term}`compute host` (Ubuntu with a GPU), or on a Windows machine with Docker Desktop and
WSL2. You need a host like that, and the capture and volume folders on a {term}`NAS` share it can reach (no NAS: see
Less common, at the end). The appliance uses published images and never builds them:

| Image | When |
|---|---|
| `nornir:cupy` | A working GPU (CUDA 13: compute capability 7.5, Turing, or newer). |
| `nornir:prod` | No GPU; CPU only. |

The launcher picks one by starting a short `nvidia-smi` container; if that fails it uses `nornir:prod`.

The launcher is `stack.ps1` at the {term}`layout root` (`/srv/docker` on Ubuntu, `D:\Docker` on Windows; `<root>` below).
On the compute host it is also the shell command `stack` (an alias `Initialize-DockerHost.ps1 -SetUserEnv` adds to `~/.bashrc`;
open a new terminal after it), so `stack nornir-build pull` there is `stack.ps1 nornir-build pull -Target compute` from the
{term}`dev box`. On the compute host itself, or one Windows machine that is both, leave `-Target compute` out of the
commands below. Every verb is in [stack.ps1 commands](../reference/stack-commands.md).

## 1. Set up the host

On the compute host this is done by [Set up the server hosts](https://github.com/jamesra/connectomes-deploy/blob/main/guides/how-to/set-up-server-hosts.md), steps 2 and 4. Then:

1. Load the CIFS driver at every boot:

   ```bash
   echo cifs | sudo tee /etc/modules-load.d/nornir-cifs.conf
   sudo modprobe cifs && grep cifs /proc/filesystems
   ```

2. Pull the images (public; no login needed):

   ```bash
   stack nornir-build pull
   ```

On Windows instead:

1. Install Docker Desktop (WSL2 back end), Git, PowerShell 7, and for `nornir:cupy` a current NVIDIA driver.
2. Clone `nornir` (with `--recurse-submodules`) and `connectomes-deploy`, then create the layout:

   ```powershell
   D:\src\git\connectomes-deploy\Initialize-DockerHost.ps1 -Role compute -Stacks nornir-build,nornir-dashboard -NornirRepoRoot D:\src\git\nornir -SetUserEnv
   ```

3. In the WSL distro (with `systemd=true` under `[boot]` in `/etc/wsl.conf`), load CIFS in the shared WSL2 kernel:

   ```bash
   sudo cp /mnt/d/src/git/nornir/nornir-docker/dev/example.modules-load.net-shares.conf /etc/modules-load.d/net-shares.conf
   sudo modprobe cifs
   grep cifs /proc/filesystems
   ```

   Without systemd, add `command = /sbin/modprobe cifs nfsv4` under `[boot]` instead. Run `wsl --shutdown` and
   check again.
4. Pull the images: `D:\Docker\stack.ps1 nornir-build pull`.

(appliance-nas-shares)=

## 2. Connect the NAS shares

The container mounts the shares itself; the host does not. On the build host:

1. List the shares in `<root>/Run/nornir-net-mounts/net-mounts/nas-mounts.tsv`, one per line, columns separated by
   **tabs**:

   ```text
   # fstype	source	target	options
   cifs	//storage.example.edu/Data/Volumes	/storage4	vers=3.1.1,cache=loose,actimeo=30,iocharset=utf8,mfsymlinks,credentials=/run/secrets/net-creds/storage4.cred,nobrl,noperm
   ```

   `fstype` is `cifs` or `nfs4`; `target` is the path inside the container; `credentials=` names a file in the next
   step. Do not add `uid` or `gid`; the container adds them. A fuller option set is in
   `nornir-docker/dev/example.nas-mounts.tsv`.
2. Put the share login in `<root>/Run/nornir-net-mounts/secrets/net-creds/<id>.cred` (the name `credentials=` gives),
   plain text with LF line endings:

   ```text
   username=<user>
   password=<password>
   domain=<domain>
   ```

   `Initialize-DockerHost.ps1` copied a template as `storage.cred`; rename it to match. On Linux, `chmod 600` it.
3. Optional: add `x-required` to a row's options when the container must not start without that share.

A share that is offline at start does not stop the container: its mount point becomes an empty read-only folder, so a
build that uses it fails at once instead of writing inside the container. When the server is back, run
`stack.ps1 nornir-build rebuild` at an idle point: the share list is read only when the container is created.

## 3. Start a build session

From the dev box (`D:\Docker\stack.ps1` by default; on the compute host, `stack` with the same arguments):

1. Start the dashboard, then the appliance:

   ```powershell
   stack.ps1 nornir-dashboard up -Target compute
   stack.ps1 nornir-build up -Target compute
   ```

   `up` creates `Work/nornir-build-<version>-<stamp>/` as `/workspace` and keeps one container named `nornir-build`
   running.
2. For a long build, SSH to the compute host and start `tmux` (a shell over SSH ends when the connection drops),
   then open the build shell inside it:

   ```bash
   tmux
   stack nornir-build shell
   ```

3. Check the shell before you build:

   ```bash
   echo "$NORNIR_NET_MOUNTS"        # 1
   findmnt -t cifs                  # the shares from nas-mounts.tsv
   ls /storage4 | head
   cat /run/nornir-offline-mounts   # shares that were offline at start, if any
   ulimit -n                        # 65536
   nvidia-smi                       # nornir:cupy only
   ```

4. Run the lab build: {term}`TEMImport`, {term}`TEMBuild` and {term}`TEMAlign` are on the `PATH`; the order of the work is
   [Build a volume](build-a-volume.md), and the script options are [Run the TEM scripts](run-the-tem-scripts.md).
   The scripts are templates for SerialEM TEM captures; for another capture platform, run an edited copy
   ({ref}`tem-scripts-adapt`).

Watch progress at `http://127.0.0.1:8087` after `stack.ps1 tunnel -Target compute`
([Watch builds on the dashboard](watch-builds-on-the-dashboard.md)). Session logs persist in `Logs/nornir-build` on the host; each volume's own log is in its `logs/` folder
([Read a Nornir build log](read-a-nornir-build-log.md)).
Scripts and records that must outlive the container go in `/projects/<topic>`; `/workspace` is scratch.

Build a volume from one host at a time: volume metadata saves are not locked across machines.

## 4. Update to new images

```powershell
stack.ps1 nornir-build pull -Target compute
stack.ps1 nornir-build rebuild -Target compute
```

`rebuild` removes the container (a running build in it stops) and starts a new one on the pulled image.

## Remove old workspaces

Builds write to the NAS, so `Work/` folders are scratch:

```powershell
stack.ps1 prune -Target compute                 # list folders older than 14 days
stack.ps1 prune -Days 30 -Force -Target compute # delete them
```

Folders a running container mounts are never removed.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Missing shared CIFS layout: /srv/docker/Run/nornir-net-mounts/net-mounts/nas-mounts.tsv` | Step 2 not done. | Run `Initialize-DockerHost.ps1` again, then fill in step 2. |
| `mount-network-shares: /storage4 is OFFLINE; an empty read-only tmpfs is mounted there, ...` | The NAS did not answer on port 445 at start. | Fix the network, then `stack.ps1 nornir-build rebuild`. |
| CIFS `mount error(13): Permission denied` | Wrong login in the `.cred` file, a share permission, or `credentials=` names a file that does not exist. | Check the file name and login. |
| CIFS `mount error(2)` | The `cifs` driver is not loaded in the host (or WSL2) kernel. | Step 1; `grep cifs /proc/filesystems`. |
| `Read-only file system` while building | The target share was offline at start. | As for `OFFLINE` above. |
| `Bus error`, or `No space left on device` under `/dev/shm` | A container started without the launcher's 64 GB shared memory. | `stack.ps1 nornir-build rebuild`. |
| `Too many open files` | Open-file limit below 65536. | Check `NORNIR_DOCKER_NOFILE_*` in `nornir-build.run.env`; `rebuild`. |
| `Image: nornir:prod (GPU=False)` on a GPU host | The GPU probe failed. | Run `pwsh /srv/src/nornir/nornir-docker/Test-NornirGpu.ps1`; on Ubuntu run `bootstrap-ubuntu.sh --gpu` again and check `stack.ps1 doctor`. |
| Builds missing from the dashboard | The dashboard was not running when `nornir-build` started, or `NORNIR_MQTT_HOST` is set. | Start the dashboard, leave `NORNIR_MQTT_HOST` unset, then `stack.ps1 nornir-build rebuild`. |

More: [Troubleshoot the server hosts](https://github.com/jamesra/connectomes-deploy/blob/main/guides/how-to/troubleshoot-server-hosts.md).

## Less common

- **No NAS share:** `start-nornir-build.ps1 -SkipNetMounts` starts the appliance without shares; keep the capture and
  volume under `/projects/<topic>`, which is a folder of the host's `Projects/` and survives a rebuild. Without the
  switch the launcher stops with `Missing shared CIFS layout`.
- **Settings:** shared memory, open files, MQTT, debugpy and extra `docker run` arguments are keys of
  `Run/nornir-build/nornir-build.run.env`
  ([Nornir configuration reference](https://nornir.github.io/deployment/configuration_reference.html)).
- **Shares in a non-default folder:** set both `NORNIR_NET_MOUNTS_DIR_HOST` and `NORNIR_NET_CREDS_DIR_HOST` in
  `Run/nornir-net-mounts/.run.nornir-net-mounts.env`.
- **Live packages:** `start-nornir-build.ps1 -Clone [-CloneBranch <b>]` clones the repository into the session
  folder and uses `nornir:dev-cursor-base`.
- **One command without the appliance:** `nornir-docker/nd-build.ps1 [-Gpu] -- <nornir-build arguments>` runs
  `nornir-build` in a throwaway container with the current folder as `/workspace` (no NAS mounts). Its image is
  `nornir:cupy` with a GPU and `nornir:prod` without; set `NORNIR_DOCKER_IMAGE=nornir:dev` for a local dev build.
- **Force GPU or CPU:** `NORNIR_DOCKER_GPU=1` forces the GPU and `0` forces CPU; unset, the launcher probes. The
  launcher's `-Gpu` / `-NoGpu` switches win over the variable.
- **Image tags and publishing:** [Nornir Docker images](https://nornir.github.io/docker/images.html).
