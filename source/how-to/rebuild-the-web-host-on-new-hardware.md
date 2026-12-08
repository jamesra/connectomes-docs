---
page-kind: how-to
sources:
  - "connectomes-deploy:stack.ps1 at ed29d0e (Invoke-CertsTool: certs letsencrypt|acme-eab run --once then up -d, the 'Set TLS_MODE=... in host.env' reminder, push -From <target> fetches from that target first and pushes to -Target or every CertPush target; compose actions: up = up -d and builds a missing image, restart = up -d --force-recreate)"
  - "connectomes-deploy:lib/DockerHostCerts.ps1 at ed29d0e (Receive-DockerHostCertificate; Send-DockerHostCertificate: on a host where viking-certs runs it leaves the restart to the renewer; Install-PushedCertificateLinux: key files 644 unless the target has CertKeyGid)"
  - "connectomes-deploy:Initialize-DockerHost.ps1 at ed29d0e (-Role web, -VikingRepoRoot, -SetUserEnv)"
  - "connectomes-deploy:host/example.host.env and host/example.targets.psd1 at ed29d0e (NORNIR_DOCKER_HOST_STACKS, VIKING_COMPUTE_HOST, VIKING_IIS_HOST, TLS_MODE, TLS_KEY_GID; web target CertPush = $false)"
  - "connectomes-deploy:stacks/viking-proxy/compose.macvlan.yaml and stacks/viking-identity/compose.macvlan.yaml at ed29d0e (PROXY_LAN_PARENT, IDENTITY_LAN_*; Identity joins the proxy's macvlan network)"
  - "Viking:deploy/stacks.psd1 at f73d7ea3a (viking-proxy DataDirs models.d; viking-certs DataDirs names.d, Required TLS_MODE; viking-docs joins viking-proxy_default; viking-identity Required keys and secret files)"
  - "Viking:Servers/certbot/renew-loop.sh at f73d7ea3a (publish_lineage keeps a published certificate newer than the lineage; manual mode re-derives the files and sets key modes from TLS_KEY_GID every cycle; names.d read every cycle)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs at f73d7ea3a (InitializeDatabase: Database.Migrate() for both Identity databases at start)"
  - "Written from the code at the commits above and the pages linked. Not rehearsed on a real web host; no host, container, proxy, certificate or DNS record was changed for this page."
---

# Rebuild the web host on new hardware

Put a new machine in place of a lost web host: restore its settings, start the proxy, get the certificate back,
then the placeholder Identity and the documentation site, in an order that keeps the load balancer's {term}`health checks <health check>`
passing.

Use it when one web host is gone for good (dead disk or board, a machine sent away). If it may come back after a
restart, use [Recover a host after a reboot or power cut](recover-a-host-after-a-reboot.md). When other hosts are
lost too, follow [Recover the whole site after losing several hosts](recover-the-whole-site.md); its step 4 sends you
here.

Placeholders: `<date>` is the date of the newest `viking-web-<date>.tgz` archive, `<host name>` the LAN name of the
new machine, `<domain>` the `VIKING_DOMAIN`. Commands run on the dev box in PowerShell 7 unless a step says "on the
web host".

```{note}
Written from the code and the linked pages, not rehearsed on a real web host. Rehearse the parts you can on a scratch
layout first ([Rehearse a stack change on a scratch layout](rehearse-a-stack-change-on-a-scratch-layout.md)).
```

## What stops while it is gone

| Service | Effect |
|---|---|
| The documentation site, and every other name the proxy serves | Down. Which names public DNS sends to the proxy: [Containers](../explanation/architecture/containers.md), "Public entry". |
| The placeholder Identity (`viking-identity` stack) | Down. Nobody works on it; the working Identity runs on the [dev box](../reference/host-layout.md#dev-box). |
| Certificate renewal | Stops. The compute and IIS hosts keep serving their copies until those expire. |
| Annotations | Not affected: they are on SQL Server. |

How long the other hosts' certificates last without the web host:

```powershell
stack.ps1 certs status -Target compute
```

The `cert <name> ... expires <date> (<n> days)` line gives the deadline for step 8.

## The order

```{mermaid}
flowchart TB
    accTitle: Order to rebuild the web host
    accDescr: Restore the settings, start the proxy with its built-in landing page, get the certificate, push it to the other hosts, start the placeholder Identity, start the documentation site, then send the bare domain to it and check.
    A["1-5. Machine and<br/>settings"] --> B["6. Proxy, with<br/>its landing page"]
    B --> C["7. Certificate"]
    C --> D["8. Push to compute<br/>and IIS"]
    D --> E["9. Placeholder<br/>Identity"]
    E --> F["10. Documentation<br/>site"]
    F --> G["11. Check"]
```

The proxy goes first: every other stack on the host joins its network, and Let's Encrypt checks names through it.
The documentation site goes last, because the load balancer's health checks reach the proxy's default route, and
that route must lead to a live listener ([Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md)).

## Before you start

1. **Run it as an incident** and tell users what is down
   ([Run an incident from first report to all-clear](run-an-incident-from-first-report-to-all-clear.md),
   [Tell users about a change](tell-users-about-a-change.md)).
2. **Note what the old host ran**, from the dev box's `Run\_host\targets.psd1`:

   ```powershell
   stack.ps1 targets
   ```

3. **Find the newest archive**, `viking-web-<date>.tgz`, where your backups are kept
   ([Back up the server data](back-up-the-server-data.md)). It holds `Run/` only. Check without unpacking it:

   ```bash
   tar -tzf viking-web-<date>.tgz | grep -E 'host.env|viking-proxy.run.env|viking-identity.run.env|viking-docs.run.env|viking-certs'
   ```

   Without an archive, fill in the settings again ([Set up the server hosts](set-up-server-hosts.md), step 4) and
   follow [Restore the documentation site on a new web host](restore-the-documentation-site-on-a-new-web-host.md)
   from its step 2 for the documentation site.
4. **Ask IT for the network**, as for any new host ([Add a new host to the deployment](add-a-new-host-to-the-deployment.md),
   "Before you start", item 3). Keep the old addresses if you can: the load balancer and public DNS then need no
   change. When the proxy and Identity have their own addresses on the public {term}`VLAN`, the VLAN must also be trunked to
   the new machine's switch ports, with the same two MAC addresses allowed
   ([Give the proxy and Identity their own address on the public VLAN](give-the-proxy-and-identity-their-own-address-on-the-public-vlan.md),
   "Before you start").
5. **If someone else may read the old disk** (a repair shop, a warranty return), replace what it held: each host's
   `GITHUB_TOKEN`, the shared client secrets, the placeholder Identity's own secrets, and the ACME account key if
   `TLS_MODE` is `acme-eab` ([Rotate a secret](rotate-a-secret.md)). Do it after the rebuild, at a time you
   announce.

## 1. Prepare the machine

Follow [Set up the server hosts](set-up-server-hosts.md), step 2, for the web host: `bootstrap-ubuntu.sh --open-web`,
the connectomes-deploy clone and the Viking checkout with its `gRPC_Protos` submodule. Use the same paths as the
old host (`/srv/src/Viking`), so the restored `host.env` points at them.

## 2. Create the layout and restore Run/

On the web host:

1. Create the layout. The templates it copies are replaced by the archive:

   ```bash
   pwsh /srv/connectomes-deploy/Initialize-DockerHost.ps1 -Role web -VikingRepoRoot /srv/src/Viking -SetUserEnv
   ```

   Log out and back in.
2. Copy the archive to your home folder, unpack it, check owners and secret modes, then delete the copy (it holds
   secrets). The checks and the owner fix are those of
   [Replace a failed compute host](replace-a-failed-compute-host.md), step 3:

   ```bash
   sudo tar -xzf ~/viking-web-<date>.tgz -C /srv/docker
   ls -l /srv/docker/Run
   find /srv/docker/Run -path '*secrets*' -type f ! -perm 600
   rm ~/viking-web-<date>.tgz
   ```

## 3. Check the restored settings

On the web host. These commands print names and paths, not secrets.

1. **Checkouts.** Each path must exist on the new machine:

   ```bash
   grep -E '^[A-Z0-9_]*REPO_ROOT_HOST=' /srv/docker/Run/_host/host.env
   ```

2. **The network card.** A new machine often names its card differently. Compare the card in the proxy's run env
   with the machine's cards, and correct `PROXY_LAN_PARENT` (keep the `.<VLAN id>` part) if it is missing:

   ```bash
   grep -E '^PROXY_LAN_PARENT=' /srv/docker/Run/viking-proxy/viking-proxy.run.env
   ip -br link
   ```

   No line means the proxy has no VLAN overlay; nothing to change.
3. **Upstream names.** `VIKING_COMPUTE_HOST`, `VIKING_IIS_HOST` and every `VIKING_UPSTREAM_*` key must name hosts
   this machine can reach:

   ```bash
   grep -nE '^(VIKING_COMPUTE_HOST|VIKING_IIS_HOST)=' /srv/docker/Run/_host/host.env
   grep -nE '^VIKING_UPSTREAM_' /srv/docker/Run/viking-proxy/viking-proxy.run.env
   ```

4. **The documentation site's owner.** `DOCS_SYNC_UID` must be the deploy account's number on the new machine:

   ```bash
   id -u
   grep -E '^DOCS_SYNC_UID=' /srv/docker/Run/viking-docs/viking-docs.run.env
   ```

   Change it in an editor if they differ
   ([Restore the documentation site on a new web host](restore-the-documentation-site-on-a-new-web-host.md), step 5,
   says why).
5. **Hold the bare domain on the proxy's landing page.** If the proxy's run env sends the bare domain and the
   default route to `viking-docs`, comment both lines out for now; step 10 puts them back once the site answers:

   ```bash
   cp /srv/docker/Run/viking-proxy/viking-proxy.run.env /srv/docker/Run/viking-proxy/viking-proxy.run.env.bak-$(date +%Y%m%d-%H%M%S)
   grep -nE '^VIKING_UPSTREAM_(LANDING|DEFAULT)=' /srv/docker/Run/viking-proxy/viking-proxy.run.env
   ```

   Put `#` in front of each line it lists.
6. **The certificate mode** (a mode, not a secret), and, for `acme-eab`, that the account key is there by name:

   ```bash
   grep -E '^TLS_MODE=' /srv/docker/Run/_host/host.env /srv/docker/Run/viking-certs/viking-certs.run.env
   grep -oE '^TLS_EAB_[A-Z_]*=' /srv/docker/Run/viking-certs/secrets/secrets.env
   ```

   A `TLS_MODE` line in the run env wins over `host.env`.

## 4. Copy the files Run/ does not hold

The archive has no `Data/`. Two drop-in folders there matter, and the compute host keeps the source of both. On the
web host, after `stack.ps1 viking-proxy up` in step 6 has created the folders (or create them with `mkdir -p`):

1. **The segmentation routes** (`models.d`): copy the compute host's map in
   ([Route a segmentation model from a compute host to the web host's proxy](route-a-segmentation-model-from-a-compute-host-to-the-web-hosts-proxy.md),
   "On the web host", step 2).
2. **The certificate's extra names** (`names.d`): copy the compute host's names file (same page, step 3, the `scp`
   line only). The compute host's copy of the certificate lists every name the old one covered. Any name there that
   is in neither `names.d` nor a `VIKING_HOSTNAME_*` key was added by hand; write it into a file of your own in
   `names.d` ([Add a name to the shared certificate](add-a-name-to-the-shared-certificate.md), step 3.1). To read
   the list, on the compute host:

   ```bash
   openssl x509 -in /srv/docker/Certs/<name>/fullchain.pem -noout -ext subjectAltName
   ```

## 5. Point the dev box at the new machine

Follow [Replace a failed compute host](replace-a-failed-compute-host.md), step 6, with the `web` {term}`target`: your key
in the deploy account, the old host key forgotten, the `Ssh` entry changed for a new name. Then:

```powershell
stack.ps1 doctor -Target web
```

Fix every `[FAIL]` line except the certificate lines, which fail until step 7
([Read stack.ps1 doctor output line by line](read-stack-doctor-output-line-by-line.md)). If a run env names images
on `ghcr.io`, log Docker in first ([Set up accounts and tokens](accounts-and-tokens.md), step 2).

## 6. Start the proxy

```powershell
stack.ps1 viking-proxy up -Target web
stack.ps1 viking-proxy status -Target web
```

`status` ends with an `[OK  ] health ... -> 200` line. With the VLAN overlay, the health check runs inside the container,
and tests from the host itself fail by design; check from another machine as in
[Give the proxy and Identity their own address on the public VLAN](give-the-proxy-and-identity-their-own-address-on-the-public-vlan.md),
step 4. Then do step 4 above.

## 7. Get the certificate

Issue a new one with the restored mode from step 3.6 (`certs acme-eab` below; `certs letsencrypt` for that mode):

```powershell
stack.ps1 certs acme-eab -Target web
stack.ps1 certs status -Target web
```

`certs status` must show `[OK  ]` on the `cert <name> ...` line and `certificate covers all <n> hostnames`. The
command also starts `viking-certs`, which renews from now on. A new certificate has a new key. The working Identity
has its own certificate on the dev box, so this signs nobody out of their work.

**If it can't be issued yet** (no account key, the authority unreachable, port 80 closed for `letsencrypt`): serve
the certificate the compute host still holds, with the renewer in `manual` mode. Set `TLS_MODE=manual` in
`host.env` (and in the run env if it has the line), then:

```powershell
stack.ps1 certs push -From compute -Target web
stack.ps1 viking-certs up -Target web
stack.ps1 certs status -Target web
```

Within 5 minutes the renewer gives the key files the group from `TLS_KEY_GID` and restarts the services that load
the certificate. Go back to automatic renewal before that certificate expires:
[Install the shared certificate by hand when renewal fails](install-the-shared-certificate-by-hand-when-renewal-fails.md),
step 7.

## 8. Push the certificate to the other hosts

Only after a new certificate was issued in step 7; the copy from the compute host is already on them.

```powershell
stack.ps1 certs push -From web
```

On the compute host the segmentation containers restart for a few seconds. For the IIS host, finish with
[Install and renew the IIS certificate](install-and-renew-the-iis-certificate.md), steps 2 to 4.

## 9. Start the placeholder Identity

Its settings and secret files came back with `Run/`. Its data-protection keys are not needed: it holds no accounts
([Back up the server data](back-up-the-server-data.md)). If the database its run env names is gone too, point
`SQL_SERVER_IDENTITY_DB` and `SQL_SERVER_GRANTS_DB` at empty databases the login may create: Identity creates its
tables when it starts.

```powershell
stack.ps1 viking-identity up -Target web
stack.ps1 viking-identity status -Target web
```

`up` builds the image first when it is missing, which takes minutes. With the VLAN overlay, check sign-in's
discovery document from another machine
([Give the proxy and Identity their own address on the public VLAN](give-the-proxy-and-identity-their-own-address-on-the-public-vlan.md),
step 5.3).

Any other stack in the restored `NORNIR_DOCKER_HOST_STACKS` starts the same way, after Identity
(`stack.ps1 <stack> up -Target web`).

## 10. Start the documentation site

Follow [Restore the documentation site on a new web host](restore-the-documentation-site-on-a-new-web-host.md)
from step 4: start `viking-docs`, check its data folder's owner, read the sync log, wait for `(healthy)`. Its
step 8 puts back the two lines you commented out in step 3.5 here; step 9 checks the site through the proxy.

## 11. Check

1. **Every stack and upstream:**

   ```powershell
   stack.ps1 doctor -Target web
   stack.ps1 all status -Target web
   ```

   Every line `[OK  ]`, every `[viking-proxy] upstream <host>:<port> reachable from <container>` among them.
2. **Every host sends the same certificate:**
   [Check and push the shared certificate after each renewal](check-and-push-the-shared-certificate-after-each-renewal.md),
   steps 2 to 4.
3. **From outside the campus network**, through public DNS: the documentation site
   ([Check that the documentation site serves the latest build](check-and-roll-back-the-documentation-site.md),
   step 1), then [Check the services each day](check-the-services-each-day.md), steps 4 and 5. Say where each check
   ran from.

## 12. Back to the routine

1. Take a new archive of the host ([Back up the server data](back-up-the-server-data.md)).
2. Tell users the services are back, and close the incident.
3. If step 7 used the compute host's copy, put a reminder in the calendar for the switch back to automatic renewal.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!` from `ssh` or `stack.ps1 -Target web` | The dev box still holds the old machine's host key. | Step 5. |
| `stack '<stack>' in NORNIR_DOCKER_HOST_STACKS is not in any registry` | A checkout path in the restored `host.env` does not exist here. | Step 3.1. |
| `[viking-proxy] compose config: ... PROXY_LAN_IP (the reserved IP) must be set for the macvlan overlay` | The run env names the overlay but lost its keys. | Fill them in ([VLAN page](give-the-proxy-and-identity-their-own-address-on-the-public-vlan.md), step 1). |
| The proxy starts, but nothing answers on its address from another machine | The VLAN is not trunked to the new ports, the MAC is not allowed, or `PROXY_LAN_PARENT` names a card this machine lacks. | Step 3.2; ask IT about the switch ports (Before you start, item 4). |
| `[FAIL] no certificate at <path> (stack.ps1 certs letsencrypt \| acme-eab \| manual)` | No certificate yet. | Step 7. |
| `[FAIL] certificate does not cover: <names> (SAN: ...)` from `certs status` | `names.d` was not restored before the certificate was issued. | Step 4.2, then `stack.ps1 viking-certs restart -Target web` and step 8. |
| `[viking-proxy] upstream <host>:<port> did not answer within 3 s from <container> (...)` | That service's host is down, or `models.d` was not copied. | Step 4.1; check that host. |
| `network viking-proxy_default declared as external, but could not be found` | A stack was started before the proxy. | Step 6, then start that stack again. |
| Sync log: `mkdir: can't create directory '/data/releases': Permission denied` | `DOCS_SYNC_UID` is the old machine's number. | Step 3.4. |
| The bare domain shows "Connectomics services for the Viking client." after step 10 | The two lines of step 3.5 are still commented out. | [Restore the documentation site](restore-the-documentation-site-on-a-new-web-host.md), step 8. |
