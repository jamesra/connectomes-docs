---
page-kind: how-to
sources:
  - "docker desktop --help, docker desktop update --help (options --check-only and --quiet), docker desktop version, docker desktop status (read-only, on the dev box, 2026-12-06)"
  - "Docker Desktop settings-store.json (AutoStart, WslEngineEnabled, EnableIntegrationWithDefaultWslDistro)"
  - "docker ps -a and docker inspect (restart policy and com.docker.compose.project.config_files of every container), read-only, 2026-12-06"
  - "D:/Docker/Builds/ReverseProxy/docker-compose.yml on the dev box (not in git: Nginx Proxy Manager, unless-stopped)"
  - "D:/Docker/Builds/IdentityServer/docker-compose.legacy.yml (not in git: start_period 960 s)"
  - "D:/Docker/Builds/SegmentationServer/docker-compose.legacy.yml (not in git: start_period 600 s)"
  - "Sam2Trainer:docker/compose.cursor-dev.yaml (the training container: restart unless-stopped since a63fd99; a run inside it does not resume)"
  - "Sam2Trainer:docker/run-cursor-dev.ps1"
---

# Update Docker Desktop on the dev box safely

Install a Docker Desktop update on the [dev box](../reference/host-layout.md#dev-box) in a planned window, so that sign-in, segmentation and the
public names it routes come back, and nobody loses tracing or a training run.

```{important}
Untested as a whole: no update was installed for this page. The checks before and after were run read-only on the
dev box (2026-12-06). How long the update itself takes was not measured; plan with the limits below.
```

The dev box runs its services in Docker Desktop from legacy deploys, not `stack.ps1` stacks
([Recover the dev box after a Docker Desktop or WSL restart](recover-the-dev-box-after-a-docker-desktop-or-wsl-restart.md)
lists them). The Linux hosts update Docker with apt instead: [Patch the OS, Docker or NVIDIA driver](patch-a-host.md).

## What the update stops

Installing an update restarts Docker Desktop, and with it the engine in {term}`WSL`: **every container on the dev box
stops**, as at any Docker Desktop restart.

| Stops | Who notices | Comes back |
|---|---|---|
| The reverse proxy (`reverseproxy-app-1`) | Everyone: every public name it routes is unreachable, including `websvc.<domain>`, so Viking loads no tiles or annotations for any volume. The names: [Which public names the dev box serves](../explanation/which-public-names-the-dev-box-serves.md). | By itself (`unless-stopped`). |
| Identity | Nobody can sign in. | By itself; healthy within 16 minutes. |
| Segmentation models | Viking's segment requests fail. | By itself; up to 10 minutes to load each model. |
| Section correction, galleries, build dashboard | Annotators (corrected positions), gallery reviewers, build watchers. | By itself. |
| The SAM2 training container | The run's owner: the run is killed. | **No.** Its owner restarts it and resumes. |
| Nornir dev containers | Whoever works in them. | No; their editor or script starts them. |

So the window is the install time plus up to 16 minutes for Identity. Plan it as in
[Plan a maintenance window](plan-a-maintenance-window.md), at an hour with little saving, and tell users with
[Tell users about a change](tell-users-about-a-change.md). Its **Stops** line: sign-in, all volumes in Viking,
segmentation and the galleries.

## 1. See what is installed and what is new

In PowerShell on the dev box:

% check: skip runs on the dev box
```powershell
docker desktop version
docker version --format '{{.Server.Version}}'
docker desktop update --check-only
```

`--check-only` prints `Docker Desktop <version> is available` and installs nothing. Read that version's entry in
the [Docker Desktop release notes](https://docs.docker.com/desktop/release-notes/), and every version between,
for **Known issues** and for changes to WSL, GPU support or the minimum Windows version. Skip a release whose known
issues touch WSL 2 or NVIDIA GPUs; wait for the next.

Install updates only in a window. In Docker Desktop, **Settings > Software updates**, make sure no option installs
updates by itself.

## 2. Before the window

1. Save the state to compare afterwards (run in the folder where you keep notes; the files hold container names
   only):

   % check: skip runs on the dev box
   ```powershell
   docker ps -a --format '{{.Names}}\t{{.Status}}' | Sort-Object > before-update-containers.txt
   docker ps -aq | ForEach-Object { docker inspect $_ --format '{{.Name}} {{.Image}}' } | Sort-Object > before-update-images.txt
   ```

   A container with a restart policy that is already `Exited` here was stopped by hand; it stays stopped afterwards,
   and that is not a fault of the update.
2. Ask the owner of any training run to save and stop it
   ([Run training and serving on one GPU safely](run-training-and-serving-on-one-gpu.md)). Without that, the steps
   since the last save are trained again.
3. Ask whoever works in a Nornir dev container to stop at a safe point.
4. Check C: has room: the installer writes there and Docker's virtual disk lives there
   ([Free disk space on the dev box](free-disk-space-on-the-dev-box.md), step 1). Do not
   prune or compact in the same window.
5. Check the certificates are not about to expire
   ([Recover the dev box after a Docker Desktop or WSL restart](recover-the-dev-box-after-a-docker-desktop-or-wsl-restart.md),
   step 6): a renewal due in the window is simply retried later, but it is one less thing to wonder about afterwards.

## 3. Install the update

At the start of the window, signed in as the account that runs Docker Desktop:

1. Open Docker Desktop, click the update notice (or **Settings > Software updates**), and choose
   **Download update**, then **Update and restart**.
2. Wait for the Docker Desktop window to show the engine running again. If the installer asks for a Windows restart,
   restart, then sign in again as the same account: Docker Desktop starts only at that account's sign-in.

Do not run `wsl --shutdown`, **Troubleshoot > Clean / Purge data** or **Reset to factory defaults** while you wait;
the last two delete every volume, including the certificates.

## 4. Check afterwards

1. Work through [Recover the dev box after a Docker Desktop or WSL restart](recover-the-dev-box-after-a-docker-desktop-or-wsl-restart.md),
   steps 1 to 6.
2. Compare with step 2's files. An update of Docker Desktop must not change any container's image:

   % check: skip runs on the dev box
   ```powershell
   docker ps -aq | ForEach-Object { docker inspect $_ --format '{{.Name}} {{.Image}}' } | Sort-Object > after-update-images.txt
   Compare-Object (Get-Content before-update-images.txt) (Get-Content after-update-images.txt)
   docker desktop version
   ```

   Normal: `Compare-Object` prints nothing, and the version is the new one.
3. Check the GPU from a segmentation container, since the update replaces the engine that hands the GPU to
   containers:

   % check: skip runs on the dev box
   ```powershell
   docker exec viking-segmentation-<model>-1 nvidia-smi --query-gpu=name,memory.used --format=csv
   ```

   Normal: the GPU's name and the memory the model uses.
4. Check that **Settings > General > Start Docker Desktop when you sign in** and **Settings > Resources > WSL
   integration** (Ubuntu on) are unchanged.
5. Check the public names from off the campus network:
   [Check the services each day](check-the-services-each-day.md), steps 4 and 5.
6. Tell the training run's owner they can resume, and tell users the services are back.

Delete the before and after files when done.

## Going back

Docker Desktop has no command to go back to the previous version. If the new version breaks the services, install
the previous version from its release-notes entry over it (untested here); the containers, images and volumes stay
in Docker's virtual disk. Report the problem to the people who run the dev box before trying.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `error during connect: ... open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.` | The engine has not started yet, or Docker Desktop did not start after a Windows restart. | Wait two minutes; then sign in as the account that runs it, or start it from the Start menu. |
| `could not select device driver "" with capabilities: [[gpu]]` when a segmentation model starts | GPU support in the new engine or the Windows NVIDIA driver is not working. | [Operate the segmentation server](operate-the-segmentation-server.md), **Check the GPU**; if it worked before, go back to the previous version. |
| A container `Exited` that was `Up` in `before-update-containers.txt` | It has no restart policy (Nornir dev), was stopped by hand, or it failed to start. | The first two: its owner starts it. A training run that was going in the training container does not resume either: its owner resumes it. The second: `docker logs --tail 100 <name>` and the recovery page's step for that service. |
| `Compare-Object` lists a changed image | Someone rebuilt or pulled during the window, or a compose project was recreated. | Find who; [Roll back an image](roll-back-an-image.md) if the new image is wrong. |
| Gallery or correction service `Restarting`, log mentions `/data-local` or `/corrections` | Ubuntu in WSL started after Docker. | It recovers on the next retry; see the recovery page, step 1. |
