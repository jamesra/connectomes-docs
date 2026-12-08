---
page-kind: how-to
sources:
  - connectomes-deploy:stack.ps1
  - connectomes-deploy:bootstrap-ubuntu.sh
  - connectomes-deploy:.cursor/skills/operate-build-host/SKILL.md
  - nornir:nornir-docker/NornirDockerRun.ps1
  - nornir:nornir-docker/mount-network-shares.sh
  - nornir:nornir-docker/compose.dashboard.yaml
  - Viking:Servers/proxy/docker-compose.yml
  - Viking:Servers/certbot/docker-compose.yml
  - Viking:Servers/IdentityServer/docker-compose-all.yml
  - Viking:Servers/IdentityServer/scripts/wait-for-sql.sh
  - Viking:Servers/GrpcAnnotationService/docker-compose.yml
  - Viking:Servers/GrpcSectionCorrectionService/docker-compose.yml
  - Sam2Trainer:SegmentationServer/docker-compose.yml
---

# Recover a host after a reboot or power cut

Bring a server host back to normal after it restarted: check the {term}`NAS` shares and SQL Server, start what does not
start by itself, and check that every stack came back.

Commands run on the [dev box](../reference/host-layout.md#dev-box) in PowerShell 7 unless a step says "on the host". Each option is in
[stack.ps1 commands](../reference/stack-commands.md).

## What comes back by itself

Docker starts at boot (`bootstrap-ubuntu.sh` enables it), and it restarts every container whose restart policy is
`unless-stopped`, unless you had stopped that container yourself before the reboot.

| Stack | After a reboot |
|---|---|
| `viking-proxy`, `viking-certs`, `viking-annotation`, `viking-corrections` | Start by themselves. |
| `viking-identity` | Starts by itself, then waits up to 15 minutes for SQL Server before it serves sign-ins. |
| `viking-segmentation` | Starts by itself; waits up to 120 s for the certificate files, exits if they are missing, and Docker retries. Loading the model takes up to 10 minutes. |
| `nornir-dashboard` | Starts by itself. |
| `nornir-build` | **Does not start.** The container has no restart policy; it stays `Exited` until you run `up`. |
| `viking-iis` | IIS on the Windows host starts with Windows. |

Builds that were running in `nornir-build` stopped with the reboot. Nothing resumes them.

## 1. Wait for the host, then run the doctor

```powershell
stack.ps1 doctor -Target compute
```

Use the host's target name (`compute`, `web`, `iis`) or `all`. Fix every `[FAIL]` line first. After a kernel update
the GPU line often fails: see step 4.

## 2. Check SQL Server and the NAS from the host

Identity and the annotation service need SQL Server; builds need the NAS. Both are other machines that may have
rebooted too, often more slowly.

1. On the web host, check that SQL Server answers on its port (the same test Identity's start script makes):

   ```bash
   timeout 4 bash -c '</dev/tcp/<sql server>/1433' && echo open
   ```

2. On the compute host, check each NAS server from `Run/nornir-net-mounts/net-mounts/nas-mounts.tsv` on port 445:

   ```bash
   timeout 4 bash -c '</dev/tcp/<nas server>/445' && echo open
   ```

3. If the host also mounts a share itself (a line in `/etc/fstab`), check it is mounted:

   ```bash
   findmnt -t cifs
   ```

   Mount a missing one with `sudo mount <mount point>`. The container's shares are separate and are mounted in step 3.

Wait until every server answers before going on. `nornir-build` mounts its shares only when it starts, so a NAS
that is still down then leaves an empty, read-only folder in its place.

## 3. Start the build appliance

Start the dashboard first, so the build container joins its network and reports to it:

```powershell
stack.ps1 nornir-dashboard up -Target compute
stack.ps1 nornir-build up -Target compute
```

Then open the build shell and check the shares
([Run the build appliance, step 3](run-the-build-appliance.md)):

```bash
cat /run/nornir-offline-mounts
findmnt -t cifs
```

`/run/nornir-offline-mounts` lists the shares that were offline at start; it must be empty. If it is not, check
step 2 again, then `stack.ps1 nornir-build restart -Target compute`.

A share whose row has `x-required` stops the container when it is offline; `up` then fails with
`mount-network-shares: <target> is required (x-required / NORNIR_NET_MOUNTS_STRICT); stopping` in
`stack.ps1 nornir-build logs`.

## 4. Check the GPU (compute host)

The doctor in step 1 prints `[OK  ] GPU: <name>, <driver>` and `docker GPU runtime available`. If it prints
`nvidia-smi present but failed` or `nvidia-smi not on PATH`, the NVIDIA driver did not load, usually because a kernel
update arrived with the reboot. Fix it as in
[Patch the OS, Docker or the NVIDIA driver, step 5](patch-a-host.md).

Without the GPU, `nornir-build` starts on `nornir:prod` (CPU only, much slower) and the segmentation servers do
not start. After fixing the driver, run `stack.ps1 nornir-build rebuild -Target compute` and
`stack.ps1 viking-segmentation restart -Target compute`.

## 5. Check every stack came back

```powershell
stack.ps1 all status -Target all
```

Normal: every container `Up`, `(healthy)` where it has a health check, and every `health` line starting with `[OK  ]`. What each line
means: [Check the services each day, step 2](check-the-services-each-day.md).

| What you see | Do |
|---|---|
| `viking-identity` `(health: starting)` for several minutes | Normal while it waits for SQL Server. `stack.ps1 viking-identity logs -Target web -Tail 50` shows `... not ready yet (<n>s/900s)`. |
| `ERROR: Timed out after 900s waiting for SQL Server at <host>:<port>` | SQL Server was down for 15 minutes. When it answers (step 2), `stack.ps1 viking-identity restart -Target web`. |
| `viking-segmentation` `Restarting` | Read its log. Waiting for the certificate: `stack.ps1 certs push -From web`. No GPU: step 4. |
| A stack you expected is missing from `status` | It was stopped before the reboot. `stack.ps1 <stack> up -Target <host>`. |
| Every health line on one host fails | Docker did not start: on the host, `sudo systemctl status docker`. |

## 6. Check from outside and tell people

1. Do the outside check: [Check the services each day, step 4](check-the-services-each-day.md).
2. Tell the owners of builds that were running that the container restarted. They start their builds again
   ([Run the TEM scripts](run-the-tem-scripts.md)).

## The working Identity server

The working Identity runs on the dev box, not on the web host
([Which Identity](update-the-identity-server-safely.md#which-identity)). After that machine restarts,
Docker Desktop must be running for it to come back; its container also waits up to 15 minutes for SQL Server.
Check it with:

% check: skip runs on the dev box
```powershell
docker ps --filter name=identityserver-identity-all-services-1
Invoke-WebRequest https://identity.codepharm.net:4001/ -UseBasicParsing
```

The second command answers `200` once it is up.

For the dev box (Docker Desktop starts only when its account signs in), see
[Recover the dev box after a Docker Desktop or WSL restart](recover-the-dev-box-after-a-docker-desktop-or-wsl-restart.md).
