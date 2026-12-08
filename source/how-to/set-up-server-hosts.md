---
page-kind: how-to
sources:
  - connectomes-deploy:bootstrap-ubuntu.sh
  - connectomes-deploy:Initialize-DockerHost.ps1
  - connectomes-deploy:stack.ps1
  - connectomes-deploy:lib/StackLib.ps1
  - connectomes-deploy:host/example.host.env
  - connectomes-deploy:host/example.targets.psd1
  - Viking:deploy/stacks.psd1
  - Viking:deploy/Deploy-VikingIis.ps1
  - Viking:deploy/examples/example.viking-docs.run.env
  - Viking:Servers/docs/docker-compose.yml
  - Sam2Trainer:deploy/stacks.psd1
---

# Set up the server hosts

Bring up the compute, web and IIS hosts behind `connectomes.pitt.edu` from bare machines to running stacks, driven
from one Windows dev box.

| Host | Machine | Stacks |
|---|---|---|
| compute | Ubuntu server with an NVIDIA GPU | `nornir-build`, `nornir-dashboard`, `viking-certs` (receives the web host's certificate), `viking-segmentation` |
| web | Ubuntu server | `viking-proxy`, `viking-docs`, `viking-certs`, `viking-identity`, `viking-annotation`, `viking-corrections` |
| iis | Windows Server with IIS | `viking-iis` |
| dev box | Windows with Docker Desktop and PowerShell 7 | deploys to all of them with `-Target <name>` |

What each stack is: [stack.ps1 commands](../reference/stack-commands.md). The folders this creates:
[Host layout](../reference/host-layout.md). Every public name is `<service>.connectomes.pitt.edu` and resolves to
the web host, whose proxy passes each TLS connection on unopened.

## 1. Request what takes time

Send the DNS, firewall, certificate and account requests first:
[Accounts and tokens, step 1](accounts-and-tokens.md). The firewall rules are in
[Ports and remote access](../reference/ports-and-remote-access.md).

## 2. Prepare each Ubuntu server

On the compute host, install the NVIDIA driver first: `sudo ubuntu-drivers install`, then reboot.

On each server, logged in as the account you will deploy as (it must be able to `sudo`):

1. Install Docker, PowerShell 7 and the rest:

   ```bash
   curl -fsSL https://raw.githubusercontent.com/jamesra/connectomes-deploy/main/bootstrap-ubuntu.sh -o bootstrap-ubuntu.sh
   sudo bash bootstrap-ubuntu.sh --gpu        # compute host
   sudo bash bootstrap-ubuntu.sh --open-web   # web host
   ```

   Log out and back in (this adds you to the `docker` group).

   The script also sets two Docker defaults in `/etc/docker/daemon.json`, keeping the keys already there (the
   NVIDIA runtime) and any value already set: a size limit on each container's console log, so long-running
   containers can't fill the disk, and the address pools Docker takes new networks from, so a network created
   without a subnet never takes a range the site's LAN uses
   ([Before creating a Docker network on a shared host](before-creating-a-docker-network-on-a-shared-host.md)).
   On a new server it restarts Docker to apply them. When containers already run, it prints
   `containers are running, so the daemon was NOT restarted.`: run `sudo systemctl restart docker` at a quiet
   moment, then `stack <stack> restart` for each stack, since only containers created after the restart get the log
   limit (`nornir-build`'s `restart` keeps its container: use `rebuild` when no build runs).
2. Clone connectomes-deploy:

   ```bash
   git clone https://github.com/jamesra/connectomes-deploy.git /srv/connectomes-deploy
   ```

3. Clone the source checkouts the host's stacks run from.

   Compute host:

   ```bash
   git clone --recurse-submodules https://github.com/jamesra/nornir.git /srv/src/nornir
   git clone --recurse-submodules https://github.com/jamesra/Sam2SegmentationTrainer.git /srv/src/Sam2Trainer
   ```

   Both hosts also need Viking (it defines `viking-certs` and the web host's stacks; only its `gRPC_Protos`
   submodule is needed):

   ```bash
   git clone -b dev https://github.com/jamesra/Viking.git /srv/src/Viking
   git -C /srv/src/Viking submodule update --init gRPC_Protos
   ```

4. Create the host layout.

   Compute host:

   ```bash
   pwsh /srv/connectomes-deploy/Initialize-DockerHost.ps1 -Role compute -NornirRepoRoot /srv/src/nornir -VikingRepoRoot /srv/src/Viking -SetUserEnv
   ```

   Web host:

   ```bash
   pwsh /srv/connectomes-deploy/Initialize-DockerHost.ps1 -Role web -VikingRepoRoot /srv/src/Viking -SetUserEnv
   ```

5. Compute host only: `Initialize-DockerHost.ps1` has no option for the Sam2Trainer checkout. Set it in
   `/srv/docker/Run/_host/host.env`:

   ```text
   SAM2TRAINER_REPO_ROOT_HOST=/srv/src/Sam2Trainer
   ```

   Then run step 4 again so it copies the `viking-segmentation` templates.
6. Log out and back in. `stack` is now an alias for `pwsh /srv/docker/stack.ps1`.

## 3. Prepare the dev box

In PowerShell 7, with the connectomes-deploy, Nornir and Viking checkouts cloned under `D:\src\git`. A machine
that only deploys and runs no stack is set up with
[Set up a new operator machine](set-up-a-new-operator-machine.md) instead; then go on at step 4.

1. Create the layout and the targets file:

   ```powershell
   D:\src\git\connectomes-deploy\Initialize-DockerHost.ps1 -Role dev -NornirRepoRoot D:\src\git\nornir -VikingRepoRoot D:\src\git\Viking -WithTargets -SetUserEnv
   ```

   `-SetUserEnv` adds no `stack` alias on Windows. Add `D:\Docker` to your `PATH` and open a new shell, so
   `stack.ps1` in the steps below runs the launcher from any folder.

2. Edit `D:\Docker\Run\_host\targets.psd1`: `Ssh`, `Root` and `Repos` for each target. The compute target's
   `Repos` includes the Sam2Trainer checkout (`SAM2TRAINER_REPO_ROOT_HOST`), so `-Sync` updates it too; check its path.
3. Set up key login to every server and turn off password login:
   SSH access in [Ports and remote access](../reference/ports-and-remote-access.md). The IIS host needs Windows OpenSSH with `pwsh`
   as its default shell (same section).

## 4. Fill in the settings

On each host, `Initialize-DockerHost.ps1` copied a template into every file below. Edit them on that host.

- `Run/_host/host.env`: `VIKING_DOMAIN`, `TLS_MODE`, `TLS_EMAIL`. On the compute host `TLS_MODE=manual`: its
  `viking-certs` only receives the web host's certificate. On the web host also `VIKING_COMPUTE_HOST` and
  `VIKING_IIS_HOST` (LAN names or addresses the proxy uses). The checkout paths and `NORNIR_DOCKER_HOST_STACKS` are
  already filled in.
- `Run/<stack>/<stack>.run.env` for every stack the host runs. Each key is described in the template; Viking
  service keys are in the [Viking deployment pages](../reference/viking/server/deployment/toctree.rst).
- Web host: `DOCS_REPO` and `DOCS_SYNC_UID` in `Run/viking-docs/viking-docs.run.env`
  ([Restore the documentation site on a new web host](restore-the-documentation-site-on-a-new-web-host.md), step 3).
- Compute host: the NAS shares ({ref}`appliance-nas-shares`).
- Accounts and generated secrets: [Accounts and tokens, steps 2 to 4](accounts-and-tokens.md).
- Web host, two names from the management site of the Identity these stacks use: `IdentityServer__AnnotationServerName`
  in `viking-annotation.run.env` (the annotation server, for example `RC1`) and `CorrectionService__Name` in
  `viking-corrections.run.env` (create the Correction Service resource first:
  [Section correction](../reference/viking/server/deployment/corrections.rst)).

Web host, before the first `viking-identity` start: put the Identity data-protection keys from the machine where
Identity ran before into `/srv/docker/Data/viking-identity/DataProtectionKeys/`. Without them every user is signed
out. They are not in git.

## 5. Check every host

```powershell
stack.ps1 doctor -Target all
```

Fix every `[FAIL]` line. Certificate lines fail until step 6, and DNS lines warn until the DNS request is done.

## 6. Start the web host and get the certificate

1. Start the proxy (Let's Encrypt checks the name through it on port 80), then get and check the certificate:

   ```powershell
   stack.ps1 viking-proxy up -Target web
   stack.ps1 certs letsencrypt -Target web
   stack.ps1 certs status -Target web
   ```

   Without port 80, use `TLS_MODE=acme-eab` and `stack.ps1 certs acme-eab -Target web`, or install Pitt IT's
   certificate with `stack.ps1 certs manual -Target web -Cert <crt> -Key <key> -Chain <chain>`
   ([Viking TLS](../reference/viking/server/deployment/tls.rst)).
2. Copy the certificate to the hosts that terminate TLS themselves (every target with `CertPush = $true`: compute
   and iis):

   ```powershell
   stack.ps1 certs push -From web
   ```

3. Start the rest of the web host:

   ```powershell
   stack.ps1 all up -Target web
   ```

4. Check the documentation site and send the bare domain to it:
   [Restore the documentation site on a new web host](restore-the-documentation-site-on-a-new-web-host.md), steps 5
   to 9.

## 7. Start the compute host

Start the dashboard first, so the build container joins its network:

```powershell
stack.ps1 nornir-dashboard up -Target compute
stack.ps1 nornir-build up -Target compute
stack.ps1 viking-certs up -Target compute
stack.ps1 viking-segmentation up -Target compute
```

`viking-segmentation up` starts the default model. Add the others on the compute host with
`stack viking-segmentation model <prefix> <file.pt>`
([Viking segmentation](../reference/viking/server/deployment/segmentation.rst)).

## 8. Deploy the IIS host

There is no single deploy command for the IIS host. `stack.ps1 viking-iis deploy -Target iis` runs only
`Deploy-VikingIis.ps1 -Action Annotation` (it copies the WCF annotation server's binaries to `Release`); it creates
no pools or applications and copies neither OData nor Export. Follow
[Build or rebuild the IIS host](build-or-rebuild-the-iis-host.md) in its order: Windows features and runtimes, the
certificate, the shared binaries
([Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md), steps 1 to 4), each volume's
pools and applications, then each volume's Export, test sets and the Export Portal.

`certs push` in step 6 already installed the certificate there; after changing the PFX by hand, run
`stack.ps1 certs install-iis -Target iis`. What runs on the host:
[IIS legacy services](../reference/viking/server/deployment/iis_legacy_services.rst).

## 9. Final check

```powershell
stack.ps1 doctor -Target all
stack.ps1 all status -Target all
```

Every line should be `[OK]` and every health URL green. From here on, updates are
[Deploy and update stacks](deploy-and-update-stacks.md); problems are
[Troubleshoot the server hosts](troubleshoot-server-hosts.md).
