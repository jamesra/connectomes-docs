---
page-kind: how-to
sources:
  - "connectomes-deploy:stack.ps1 at 11d4f90 (Invoke-OnTargets: 'Unknown target' message; Invoke-ScriptStack: pull for nornir-build, no build action for script stacks; Invoke-ModelAction: model with no arguments regenerates every row and starts them with --force-recreate; Invoke-Doctor: configuration complete, compose config valid, the viking-proxy upstream probe lines, 'nvidia container runtime not registered with docker (...)'; Invoke-CertsTool push and status)"
  - "connectomes-deploy:lib/DockerHostCerts.ps1 at 11d4f90 (Test-DockerHostCertificate: 'no certificate at <dir> (stack.ps1 certs letsencrypt | acme-eab | manual)', the cert line and its FAIL/WARN thresholds)"
  - "connectomes-deploy:lib/StackLib.ps1 at 11d4f90 (Test-StackRequired: '<KEY> is empty or a placeholder (...)')"
  - "connectomes-deploy:bootstrap-ubuntu.sh at 11d4f90 (--gpu, --harden-ssh)"
  - "connectomes-deploy:stack.ps1 at ed29d0e (Invoke-Doctor: the two segmentation-port firewall warnings)"
  - "connectomes-deploy:host/example.host.secrets.env at 11d4f90 (GITHUB_TOKEN; docker login ghcr.io once per host)"
  - "Sam2Trainer:SegmentationServer/rebuild-and-start.ps1 at e7060de (upstream host = SEGMENTATION_UPSTREAM_HOST, else VIKING_COMPUTE_HOST; the 'Row ... is published, but neither ...' refusal; model with no prefix regenerates every row)"
  - "Sam2Trainer:deploy/stacks.psd1 at e7060de and deploy/examples/example.viking-segmentation.models.json (models.json rows, SAM2_CHECKPOINT, SEGMENTATION_MODEL_HOST)"
  - "Viking:Servers/proxy/docker-compose.yml at f73d7ea3a (VIKING_UPSTREAM_SEGMENTATION and _SEGMENTATIONDEMO default to VIKING_COMPUTE_HOST:40443/40444)"
  - "Viking:Servers/proxy/templates/stream.conf.template at f73d7ea3a (resolver valid=30s; models.d/*.map included)"
  - "Written from the code at the commits above; no host, target file, proxy, container or certificate was changed for this page."
---

# Replace a failed compute host

Put a new machine in place of a compute host that is gone: restore its settings and models from the last archive,
give it the certificate, start its stacks, point the web host's proxy at it, and check.

Use it when the machine will not come back (dead disk or board, sent away for repair). If it may come back after a
restart, use [Recover a host after a reboot or power cut](recover-a-host-after-a-reboot.md) first. The web host, the IIS host and Identity have their
own order: [Recover the whole site after losing several hosts](recover-the-whole-site.md).

Placeholders: `<new>` is the new machine's target key on the dev box (keep the old key, for example `compute`, when
the name stays); `<host name>` the LAN name the web host and the dev box use for it; `<date>` the archive's date.
Commands run on the dev box in PowerShell 7 unless a step says otherwise.

## What stops while it is gone

| Service | Effect | Lost? |
|---|---|---|
| Segmentation (`viking-segmentation`) | Pen Mode proposals and gallery segment requests fail. Annotators can still draw outlines by hand. | Nothing: annotations are on the SQL Server. |
| Nornir builds (`nornir-build`) and the build dashboard | Running builds stopped where they were. | Output already written to the NAS stays. |

## Before you start

1. **Run it as an incident** and tell users that segmentation is down
   ([Run an incident from first report to all-clear](run-an-incident-from-first-report-to-all-clear.md),
   [Tell users about a change](tell-users-about-a-change.md)).
2. **Note what the old host ran.** On the dev box, its row (`Stacks`) and its entry in
   `D:\Docker\Run\_host\targets.psd1`:

   ```powershell
   stack.ps1 targets
   ```

3. **Find the newest archive** of the host, `viking-compute-<date>.tgz`, where your backups are kept
   ([Back up the server data](back-up-the-server-data.md)). Check it holds the settings and the weights, without
   unpacking it:

   ```bash
   tar -tzf viking-compute-<date>.tgz | grep -E 'host.env|run.env|models.json'
   tar -tzf viking-compute-<date>.tgz | grep '^Data/viking-segmentation/models/'
   ```

   With no archive, fill in the settings again as for a new host
   ([Add a new host to the deployment](add-a-new-host-to-the-deployment.md), steps 3 and 4) and fetch each model's
   weights from where it was trained, or train it again ([Train a segmentation model](train-a-segmentation-model.md)).
4. **Choose the name.**
   - **Same name** (simplest): ask IT to move the old host's DNS record and address reservation to the new
     machine. The proxy then needs no change (step 9).
   - **New name**: step 9 points the web host's proxy at it, with a short restart every user notices.
5. **Send the network requests** for the new machine, as for any new host
   ([Add a new host to the deployment](add-a-new-host-to-the-deployment.md), "Before you start", item 3). With the
   same name and address, the existing firewall openings usually still apply; ask IT to confirm.
6. **If someone else may read the old disk** (a repair shop, a warranty return), replace what it held: revoke its
   `GITHUB_TOKEN` on GitHub and use a new one ([Set up accounts and tokens](accounts-and-tokens.md)); give each
   `VIKING_<CLIENT>_CLIENT_SECRET` it held a new value ([Rotate a secret](rotate-a-secret.md)); ask the NAS owner
   for a new password for the share login in `Run/nornir-net-mounts`.

## 1. Prepare the machine

Follow [Add a new host to the deployment](add-a-new-host-to-the-deployment.md), step 1: the NVIDIA driver,
`bootstrap-ubuntu.sh --gpu`, the connectomes-deploy clone and the checkouts the old host's stacks ran from. Use the
same paths as the old host (`/srv/src/...`), so the restored `host.env` points at them. Size a different machine
with [Size a new compute host](size-a-new-compute-host.md).

## 2. Create the layout

On the new machine, with the stacks from "Before you start", item 2:

```bash
pwsh /srv/connectomes-deploy/Initialize-DockerHost.ps1 -Role compute -Stacks nornir-build,nornir-dashboard,viking-certs,viking-segmentation -VikingRepoRoot /srv/src/Viking -SetUserEnv
```

`viking-certs` runs from the Viking checkout: without `-VikingRepoRoot` the script stops before writing anything.
Log out and back in. The templates it copies are replaced in step 3.

## 3. Restore Run/ and the models

1. Copy the archive to the deploy account's home on the new machine, then unpack it into the layout root:

   ```bash
   sudo tar -xzf ~/viking-compute-<date>.tgz -C /srv/docker
   ```

2. Check the owner of the restored folders:

   ```bash
   ls -l /srv/docker/Run /srv/docker/Data/viking-segmentation
   ```

   The deploy account must own them. If they show another account or a number, give them back:
   `sudo chown -R deploy: /srv/docker/Run /srv/docker/Data/viking-segmentation`.
3. Every secret file must keep mode `600` ([Host layout](../reference/host-layout.md), Permissions). This lists any
   that don't:

   ```bash
   find /srv/docker/Run -path '*secrets*' -type f ! -perm 600
   ```

4. Delete the archive from the home folder by its exact path: it holds secrets.

   ```bash
   rm ~/viking-compute-<date>.tgz
   ```

## 4. Check the restored settings

On the new machine. These lines hold paths and names, not secrets:

1. **Checkouts.** Each path must exist on the new machine:

   ```bash
   grep -E '^[A-Z0-9_]*REPO_ROOT_HOST=' /srv/docker/Run/_host/host.env
   ```

2. **Its own name**, used for the proxy map. Only for a new name: set `SEGMENTATION_UPSTREAM_HOST` (or
   `VIKING_COMPUTE_HOST` where it is set) to the new `<host name>`:

   ```bash
   grep -nE '^(SEGMENTATION_UPSTREAM_HOST|VIKING_COMPUTE_HOST)=' /srv/docker/Run/_host/host.env /srv/docker/Run/viking-segmentation/viking-segmentation.run.env
   ```

3. **Every model's weights are there.** The first list is the rows' files; each must be in the second:

   ```bash
   jq -r '.models[].model' /srv/docker/Run/viking-segmentation/models.json
   ls -R /srv/docker/Data/viking-segmentation/models
   ```

   The default model's file is `SAM2_CHECKPOINT` in the run env (`/models/<file>` in the container is the models
   folder). If `SEGMENTATION_MODEL_HOST` is set, the weights live there instead, and the archive did not hold them.

## 5. Log Docker in to GHCR

The archive restored `GITHUB_TOKEN`, but not Docker's login. Log in once
([Set up accounts and tokens](accounts-and-tokens.md), step 2), with the token as the password.

## 6. Point the dev box at the new machine

1. **Key login.** Put your public key in the deploy account's `~/.ssh/authorized_keys`, then turn off password login
   ([Ports and remote access](../reference/ports-and-remote-access.md), SSH access).
2. **Same name:** forget the old machine's host key, then connect once and accept the new one:

   ```powershell
   ssh-keygen -R <host name>
   ssh deploy@<host name> true
   ```

   Compare the fingerprint it shows with the one the new machine prints at its console:
   `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub`.

   **New name:** change `Ssh` in the old entry of `D:\Docker\Run\_host\targets.psd1` to the new name, or add an
   entry ([Add a new host to the deployment](add-a-new-host-to-the-deployment.md), step 5).
3. Check:

   ```powershell
   stack.ps1 targets
   ```

## 7. Push the certificate and run the doctor

```powershell
stack.ps1 certs push -From web -Target <new>
stack.ps1 certs status -Target <new>
stack.ps1 doctor -Target <new>
```

The status line `cert <name> issued by '...', expires <date> (<n> days)` must show `[OK  ]`. Fix every `[FAIL]` line
of the doctor ([Read stack.ps1 doctor output line by line](read-stack-doctor-output-line-by-line.md)); each stack
must show `[<stack>] configuration complete`.

## 8. Filter the segmentation ports and start the stacks

1. **Re-create the host's port filter.** The old machine's filter was not in the archive. Ask the server owner for
   the rules and put them on the new machine; item 5 checks them.
2. **Get the images.** `nornir-build` pulls its images; `viking-segmentation` builds from the {term}`Sam2Trainer` checkout
   (or pulls, when its run env names a published image):

   ```powershell
   stack.ps1 nornir-build pull -Target <new>
   stack.ps1 viking-segmentation build -Target <new> -Sync
   ```

3. **Start them**, the dashboard first so the build container joins its network:

   ```powershell
   stack.ps1 nornir-dashboard up -Target <new>
   stack.ps1 nornir-build up -Target <new>
   stack.ps1 viking-segmentation up -Target <new>
   ```

4. **Start every model row** and write the proxy map again with this machine's name. With no arguments, `model`
   regenerates every row from `models.json`:

   ```powershell
   stack.ps1 viking-segmentation model -Target <new>
   stack.ps1 viking-segmentation status -Target <new>
   ```

   Every `segmentation-<prefix>` container must be `Up`. A container that restarts over and over usually has no
   weights file (step 4.3).
5. **Check the port filter**, now that the ports are published:

   ```powershell
   stack.ps1 doctor -Target <new>
   ```

   It must show no firewall warning. Either of these means the filter is missing or unchecked:
   - `[WARN] segmentation ports <ports> are published on all addresses and DOCKER-USER has no rule for them`: item 1
     is not done.
   - `[WARN] segmentation ports <ports> are published on all addresses; could not read DOCKER-USER (needs sudo): confirm they are filtered`:
     the deploy account could not read the rules without a password. Ask the server owner to confirm the filter.

## 9. Point the proxy at it

**Same name:** nothing to change. The proxy looks the name up again every 30 seconds, so it reaches the new machine
once the DNS record moved. Go to step 10.

**New name** (users notice): on the web host,

1. Copy the new machine's map in, check it and reload the proxy:
   [Route a segmentation model from a compute host to the web host's proxy](route-a-segmentation-model-from-a-compute-host-to-the-web-hosts-proxy.md),
   "On the web host".
2. Back up `host.env`, then change `VIKING_COMPUTE_HOST` to the new `<host name>` in an editor. If
   `Run/viking-proxy/viking-proxy.run.env` sets `VIKING_UPSTREAM_SEGMENTATION` or
   `VIKING_UPSTREAM_SEGMENTATIONDEMO` to the old name, change those too:

   ```bash
   cp /srv/docker/Run/_host/host.env /srv/docker/Run/_host/host.env.bak-$(date +%Y%m%d-%H%M%S)
   grep -n 'SEGMENTATION' /srv/docker/Run/viking-proxy/viking-proxy.run.env
   ```

3. A `host.env` change needs a restart, not a reload (every public name stops for a few seconds):

   ```bash
   stack.ps1 viking-proxy restart
   ```

## 10. Check

1. **The proxy reaches it.** From the dev box:

   ```powershell
   stack.ps1 doctor -Target web
   ```

   Every segmentation upstream reads `[viking-proxy] upstream <host name>:<port> reachable from <container>`.
2. **A model answers:** [Check which model answered an outline](check-which-model-answered-an-outline.md), for the
   default model and one row.
3. **A person segments.** In Viking, draw one outline with Pen Mode on a volume
   ([Draw and correct cell outlines: Pen Mode and segmentation](draw-outlines-pen-and-segmentation.md)).
4. **The NAS shares** are mounted for `nornir-build`:
   [Recover a host after a reboot or power cut](recover-a-host-after-a-reboot.md), step 2.
5. **Builds.** Tell build owners to start their builds again ([Run the TEM scripts](run-the-tem-scripts.md)).

## 11. Back to the routine

1. Take a new archive of the host as soon as it runs ([Back up the server data](back-up-the-server-data.md)).
2. Tell users segmentation is back, and close the incident.
3. The daily check covers the new machine through `targets.psd1`
   ([Check the services each day](check-the-services-each-day.md)).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!` from `ssh` or `stack.ps1 -Target` | The dev box still holds the old machine's host key for the same name. | Step 6.2. |
| `Unknown target '<new>'. Known: ...` | No entry with that key in the dev box's `targets.psd1`. | Step 6.2. |
| `viking-certs need a Viking checkout on branch dev: pass -VikingRepoRoot <path> (or set VIKING_REPO_ROOT_HOST in host.env). Nothing was written.` | Step 2 ran without `-VikingRepoRoot`. | Clone Viking (step 1), then run step 2 as shown. |
| `stack '<stack>' in NORNIR_DOCKER_HOST_STACKS is not in any registry` | A checkout path in the restored `host.env` does not exist on the new machine. | Step 4.1: clone it there, or correct the path. |
| `<KEY> is empty or a placeholder (Run/<stack>/<stack>.run.env, its secrets/secrets.env, or host.env)` | The archive is older than that key, or step 2's template replaced a file the archive did not have. | Fill it in ([Find where a stack's setting or secret is set](find-where-a-stacks-setting-or-secret-is-set.md)); a shared client secret comes from the Identity host with `secrets copy` ([Add a new host to the deployment](add-a-new-host-to-the-deployment.md), step 4). |
| `no certificate at <path> (stack.ps1 certs letsencrypt \| acme-eab \| manual)` | The certificate was not pushed. | Step 7. |
| `nvidia container runtime not registered with docker (...)` | The NVIDIA container toolkit is missing. | Run `bootstrap-ubuntu.sh --gpu` again after the driver is installed. |
| `denied` from a pull of `ghcr.io/...` | Docker is not logged in on the new machine. | Step 5. |
| `Row '<prefix>' is published, but neither SEGMENTATION_UPSTREAM_HOST nor VIKING_COMPUTE_HOST says where viking-proxy reaches this host. ...` | The segmentation settings name no host for the proxy map. | Step 4.2, then step 8.4 again. |
| `[viking-proxy] upstream <old host name>:<port> did not answer within 3 s from <container> (...)` | The proxy still names the old machine. | Step 9, new name. |
| `[viking-proxy] upstream <host name>:<port> did not answer within 3 s from <container> (...)` with the right name | DNS not moved yet, the port filter blocks the web host, or the row's container is down. | Ask IT about the DNS record; ask the server owner to check the filter (step 8.1); step 8.4. |
