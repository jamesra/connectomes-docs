---
page-kind: how-to
sources:
  - "connectomes-deploy:stack.ps1 (Invoke-Doctor: the checks and their order; Write-Check [OK  ]/[WARN]/[FAIL]/[INFO]; exit 1 on any FAIL; Get-HostStackKeys; Invoke-OnTargets for -Target)"
  - "connectomes-deploy:lib/StackLib.ps1 (Test-StackRequired, Get-StackRegistryHelp, Get-StackComposeOverlays, Get-StackComposeBaseArgs); at 786b79d: RequiredKeyHints and the VIKING_ANNOTATION_CLIENT_SECRET = IDENTITY_SERVER_API_SECRET check"
  - "Rehearsal 2026-12-08 at connectomes-deploy 786b79d and Viking 11831bf02: a scratch web layout (-Root, process environment only) with viking-identity, viking-annotation and viking-corrections, dummy unequal values for the two annotation secrets; doctor printed the CorrectionService__Name and the must-equal lines above. No host was changed."
  - "connectomes-deploy:lib/DockerHostCerts.ps1 (Test-DockerHostCertificate messages: under 14 days FAIL, under 30 WARN; world-readable key on Linux)"
  - "connectomes-deploy:stack.ps1 at 6e71d9b (Invoke-Doctor: operator branch prints pwsh OK only, #Requires -Version 7.2; targets-file FAIL with and without a file; docker ps for the proxy probe and segmentation ports only when the engine answered; TLS env from the first viking-* stack; DNS skips wildcard names; DOCKER-USER segmentation-port check; upstream catch 'did not answer (<reason>)')"
  - "connectomes-deploy:lib/StackLib.ps1 at 6e71d9b (Get-RepoRootFromEnv: legacy repo-root warning once per run; Get-CertificateHostnames)"
  - "Rehearsal 2026-12-08 at connectomes-deploy 6e71d9b (git archive) and Viking 594d196f2 on the dev box, Docker removed from the process PATH: stack.ps1 doctor -Root on scratch layouts, operator layouts with no targets file, a file without a Targets table and an empty table, and a web layout with viking-proxy, no certificate and upstreams that refuse, don't resolve and are a container name. Copied: both targets FAIL lines, the upstream 'did not answer (<reason>)' lines, one legacy-root warning per run, and the run finishing with its count. No container, host or Docker engine was touched."
  - "Rehearsal 2026-12-08 at connectomes-deploy 786b79d on the dev box, Docker kept out of PATH (none, then a stub that always fails): stack.ps1 doctor -Root on throwaway layouts under a scratch folder, an operator layout with and without a targets file, and a web layout with viking-proxy, a 10-day self-signed certificate for an example.invalid name, and upstreams that refuse, don't resolve, and are a container name. Copied: the operator lines, the engine and compose FAIL lines, the cert lines, the upstream error lines. No container, host or Docker engine was touched."
  - "connectomes-deploy:Initialize-DockerHost.ps1 (existing files are never overwritten)"
  - "connectomes-deploy:host/example.host.env, host/example.targets.psd1"
  - "Viking:deploy/stacks.psd1 (Required, Secrets, HealthUrl per Viking stack)"
  - "Rehearsal 2026-12-07 on the dev box at connectomes-deploy 2024de6: stack.ps1 doctor -Root on three throwaway layouts in a scratch folder (no layout; a web layout with viking-proxy and viking-identity, empty settings, then a macvlan overlay; a compute layout with nornir-build and viking-segmentation without the Sam2Trainer checkout). No container was started, changed or entered; the live hosts were not touched."
---

# Read `stack.ps1 doctor` output line by line

Read every line the doctor prints, in the order it prints them, and fix each `[FAIL]` and `[WARN]` before you start
or update a stack.

`stack.ps1 doctor` only reads. It checks the host's folders and settings, Docker, each stack's configuration, the GPU,
the certificate, DNS and the proxy's upstreams. It does not check that containers run or answer: that is
`stack.ps1 all status` ([Check the services each day](check-the-services-each-day.md), step 2). Every option is in
[stack.ps1 commands](../reference/stack-commands.md).

(doctor-run)=

## 1. Run it

On the dev box, for one host or all of them:

```powershell
stack.ps1 doctor -Target web
stack.ps1 doctor -Target all
```

On a host itself, leave out `-Target`. With `-Target`, each host's output starts with `==== <target> (<ssh login>)
====`, and a host with a `[FAIL]` adds `WARNING: [<target>] exit 1` at the end. The command exits 1 when any line on
any host is `[FAIL]`.

Each line starts with one tag:

- `[OK  ]`: the check passed.
- `[INFO]`: a fact, not a check (the host name, the layout root, the targets).
- `[WARN]`: works now, or can't be checked from here. Read its row below; some are normal.
- `[FAIL]`: counted in `<n> problem(s).` at the end. Fix it before `up`, `restart` or `rebuild`;
  `stack.ps1 <stack> up` refuses a stack whose settings fail.

The last line is `All checks passed.` or `<n> problem(s).`

(doctor-order)=

## 2. Read the sections in order

The doctor prints its checks in this order. A failure early on often causes the later ones: fix from the top.

1. The layout folders and `host.env`.
2. On an operator machine: ssh, git, pwsh and the targets, then the count. Nothing below.
3. Docker and the compose plugin.
4. Each stack in `NORNIR_DOCKER_HOST_STACKS`: its settings, its compose files, its launcher.
5. The GPU, when the host runs `nornir-build`, `viking-segmentation` or another GPU stack.
6. The certificate and DNS, when the host runs any `viking-*` stack.
7. The proxy's upstreams, when the host runs `viking-proxy`.
8. On Linux: the ufw note, the segmentation ports, sshd.
9. The targets, then the count.

(doctor-layout)=

## 3. Layout and host.env

| Line | Cause | Fix |
|---|---|---|
| `[INFO] host: <name>  os: <description>  pwsh: <version>` | The machine the doctor runs on. | With `-Target`, check it is the host you meant. |
| `[INFO] layout root: <path>` | The layout folder the doctor read: `-Root`, else `NORNIR_DOCKER_USER_ROOT`, else the default. | Check it is the host's layout. |
| `[OK  ] Run/ exists` (also `Data/`, `Certs/`, `Work/`, `Logs/`), `[OK  ] host.env present` | The layout is there. | Nothing. |
| `[OK  ] Viking checkout on dev (<path>)` | The Viking checkout named in `VIKING_REPO_ROOT_HOST` is on `dev`. No line when that variable is unset, the folder is missing or `git` isn't installed. | Nothing. |
| `[FAIL] <root>/Run missing (run Initialize-DockerHost.ps1)` (also `Data`, `Certs`, `Work`, `Logs`) | The layout was never made on this host, or `NORNIR_DOCKER_USER_ROOT` points somewhere else. | `[INFO] layout root:` shows the folder the doctor used. If it is wrong, correct `NORNIR_DOCKER_USER_ROOT`; if it is right, run `Initialize-DockerHost.ps1 -Role <role>` ([Set up the server hosts](set-up-server-hosts.md)). It never overwrites an existing file. |
| `[FAIL] <root>/Run/_host/host.env missing (copy host/example.host.env)` | No machine settings. | `Initialize-DockerHost.ps1` copies it; then fill it in. |
| `[WARN] Viking checkout <path> is on '<branch>', not dev: ...` | The Viking checkout this host deploys from is on the wrong branch. Every `viking-*` stack is defined on `dev`. | Run the `git ... checkout dev` the line prints. |
| `[FAIL] NORNIR_DOCKER_HOST_STACKS is empty in .../host.env; list the stacks this host runs (comma separated).` | `host.env` doesn't say which stacks this host runs, so nothing per stack is checked. | Fill it in, or run `Initialize-DockerHost.ps1 -Role <role>`. |

A `WARNING: NORNIR_MONOREPO_ROOT is deprecated for the host repo path; set NORNIR_REPO_ROOT_HOST in host.env.` line
(once, before the first tag) comes from your shell's environment or `host.env`, not from a
check: rename the variable ([Troubleshoot the server hosts](troubleshoot-server-hosts.md)).

(doctor-operator)=

## 4. Operator machine

On a machine whose `host.env` says `NORNIR_DOCKER_HOST_STACKS=none` (the dev box set up as an operator machine), the
doctor checks only what deploying to the hosts needs, then stops: no Docker, stack, certificate or proxy lines.

| Line | Cause | Fix |
|---|---|---|
| `[INFO] operator host (NORNIR_DOCKER_HOST_STACKS=none): checking ssh, git, pwsh and targets only` | This machine runs no stacks. | Nothing. |
| `[OK  ] ssh found` (also `scp`, `git`) / `[FAIL] <tool> not found (needed to deploy to targets)` | Whether the tool is on `PATH`. | Install OpenSSH or Git ([Set up a new operator machine](set-up-a-new-operator-machine.md)). |
| `[OK  ] pwsh <version>` | The PowerShell running `stack.ps1`. It needs 7.2 or later; Windows PowerShell 5 refuses the script before the doctor starts. | Nothing; otherwise run it from `pwsh`. |
| `[OK  ] targets: <names>` | The targets in `Run/_host/targets.psd1`. | Nothing. |
| `[FAIL] no targets file <path> (copy host/example.targets.psd1)` | No `targets.psd1` in this layout. | [Set up the operator machine's targets file](set-up-the-operator-machines-targets-file.md). |
| `[FAIL] <path> has no 'Targets = @{ ... }' table, or it is empty (see host/example.targets.psd1)` | The file is there, but its entries are not inside `Targets = @{ ... }`, or that table has no entries. | Compare it with the example in [Set up the operator machine's targets file](set-up-the-operator-machines-targets-file.md). |

(doctor-docker)=

## 5. Docker

| Line | Cause | Fix |
|---|---|---|
| `[OK  ] docker engine <version>`, `[OK  ] docker compose <version>` | Docker answers. | Nothing. |
| `[FAIL] docker CLI not installed (Ubuntu: bootstrap-ubuntu.sh; Windows: Docker Desktop)` | No Docker on this host. | [Set up the server hosts](set-up-server-hosts.md). |
| `[FAIL] docker engine not reachable (is the service running / are you in the docker group?)` | The daemon is down, or your user can't reach it. | Linux: `systemctl status docker`; a user just added to the `docker` group must log in again. On the dev box: Docker Desktop is stopped ([Recover the dev box after a Docker Desktop or WSL restart](recover-the-dev-box-after-a-docker-desktop-or-wsl-restart.md)). |
| `[FAIL] docker compose v2 plugin missing` | Only the old `docker-compose` is installed. | Install the compose plugin (`bootstrap-ubuntu.sh` does). |

When the engine is not reachable or there is no `docker` command, the doctor skips every check that needs Docker
(compose config, the GPU runtime, probing upstreams from inside the proxy, the segmentation ports), so they show no
line at all, and finishes with its count.

(doctor-stacks)=

## 6. Each stack

Each line names its stack in brackets.

| Line | Cause | Fix |
|---|---|---|
| `[OK  ] [<stack>] configuration complete` | Every required key is set and every secret file exists. | Nothing. |
| `[OK  ] [<stack>] compose config valid` | Docker merged the stack's compose files with its settings. Checked only when the engine answers. | Nothing. |
| `[OK  ] [<stack>] launcher <script>` | A script-run stack (`nornir-build`) found its start script. | Nothing. |
| `[FAIL] [<stack>] <KEY> is empty or a placeholder (Run/<stack>/<stack>.run.env, its secrets/secrets.env, or host.env)` | A required key is empty or still `REPLACE_WITH_...`. | Generated secrets: `stack.ps1 secrets new <stack>`. An existing account's password (`SQL_SERVER_PASSWORD`) and other keys: set by hand ([Accounts and tokens](accounts-and-tokens.md)). |
| `[FAIL] [viking-corrections] CorrectionService__Name is empty or a placeholder (Run/viking-corrections/viking-corrections.run.env, its secrets/secrets.env, or host.env): choose a name now; after Identity is up, create the CorrectionService resource with that name in the Identity management site and assign its volumes` | The service's name in Identity is still the template's placeholder. It is a name you choose; the Identity resource can come later. | Write the name, then create the resource after Identity is up ([Set up the server hosts](set-up-server-hosts.md), step 4). |
| `[FAIL] [viking-annotation] IdentityServer__AnnotationServerName is empty or a placeholder (Run/viking-annotation/viking-annotation.run.env, its secrets/secrets.env, or host.env): choose a name now (e.g. RC1); after Identity is up, create the AnnotationServer resource with that name in the Identity management site` | The annotation server's name in Identity is empty. The example file ships `RC1`, so this appears only when the value was cleared. | Write the name, then create the resource after Identity is up ([Set up the server hosts](set-up-server-hosts.md), step 4). |
| `[FAIL] [viking-annotation] VIKING_ANNOTATION_CLIENT_SECRET must equal viking-identity's IDENTITY_SERVER_API_SECRET (copy it; don't generate a new one)` | The annotation server's client secret is not Identity's API secret, often because `secrets new viking-annotation` generated one. Identity would refuse it. | Copy `IDENTITY_SERVER_API_SECRET` into `VIKING_ANNOTATION_CLIENT_SECRET` in `Run/_host/secrets/secrets.env` without printing it ([Accounts and tokens](accounts-and-tokens.md), step 4.4), then restart `viking-annotation`. |
| `[FAIL] [<stack>] missing secret file <root>/Run/<stack>/secrets/<file>` | A secret file the stack mounts is not there, e.g. Identity's `secrets.json` or `Duende_License.key`. | [Accounts and tokens](accounts-and-tokens.md); the licence: [Set up and check the Duende licence key](set-up-and-check-the-duende-licence-key.md). |
| `[FAIL] [<stack>] missing <root>/Run/<stack>/<stack>.run.env (copy from <example>)` | The stack's settings file was never copied. | `Initialize-DockerHost.ps1` copies it. |
| `[FAIL] [<stack>] <VAR> is not set in host.env (this stack runs from that checkout)` | The checkout the stack is built from isn't named in `host.env`. | Set it in `Run/_host/host.env`. |
| `[FAIL] [<stack>] STACK_COMPOSE_OVERLAYS names a missing file: <path>` | A host overlay in the run env points at a file that isn't in the connectomes-deploy checkout. | Fix the path, or pull the checkout. |
| `[FAIL] [<stack>] compose config: <first lines of Docker's error>` | Docker can't merge the compose files with these settings. The text after `compose config:` is Docker's own; it names the key. | E.g. `required variable PROXY_LAN_IP is missing a value`: set that key in the run env. |
| `[FAIL] [<stack>] launcher missing: <path>` | A script-run stack (`nornir-build`) can't find its start script in the checkout. | Pull the checkout, or correct `NORNIR_REPO_ROOT_HOST`. |
| `[FAIL] stack '<stack>' in NORNIR_DOCKER_HOST_STACKS is not in any registry` | The registry file that defines it wasn't read. The lines under it say which files were read (`ok`) and which were not (`not read`), and why. | Do what the last lines say: clone the checkout, or set its `*_REPO_ROOT_HOST` in `host.env`. `viking-segmentation` comes from the {term}`Sam2Trainer` checkout, the other `viking-*` stacks from Viking on `dev`. |

A `[FAIL]` for a key also stops `up`: `Stack <stack> is not configured. Fix the items above (stack.ps1 doctor lists
everything).`

(doctor-gpu)=

## 7. GPU (compute host)

| Line | Cause | Fix |
|---|---|---|
| `[OK  ] GPU: <name>, <driver>` | The driver answers. | Nothing. |
| `[WARN] nvidia-smi not on PATH (GPU stacks fall back to CPU or fail)` | No driver, often after a kernel update. | [Patch the OS, Docker or NVIDIA driver](patch-a-host.md). |
| `[WARN] nvidia-smi present but failed` | The driver is installed but not loaded, or the GPU fell off the bus. | `nvidia-smi` by hand for the error; [Find why the GPU reset and a segmentation server lost its CUDA context](find-why-the-gpu-reset-and-a-segmentation-server-lost-its-cuda-context.md). |
| `[OK  ] docker GPU runtime available` | Docker lists the `nvidia` runtime (always on Windows). Checked only when the engine answers. | Nothing. |
| `[WARN] nvidia container runtime not registered with docker (install nvidia-container-toolkit; nvidia-ctk runtime configure --runtime=docker)` | Containers can't see the GPU. | Run the two commands the line names, then restart Docker in a window ([Plan a maintenance window](plan-a-maintenance-window.md)). |

(doctor-certificate)=

## 8. Certificate and DNS

The doctor reads `fullchain.pem` and `privkey.pem` in `Certs/<TLS_CERT_NAME>/` on this host and checks them against
the certificate's name list (`TLS_HOSTNAMES`, else every `VIKING_HOSTNAME_*`, plus the names other stacks add in
viking-certs' `names.d`), then looks up each name in DNS (not `*.` wildcards). It reads these settings as the first
`viking-*` stack in `NORNIR_DOCKER_HOST_STACKS` sees them, so that stack's `run.env` can override `host.env`. After
a renewal, also [Check and push the shared certificate after each renewal](check-and-push-the-shared-certificate-after-each-renewal.md).

| Line | Cause | Fix |
|---|---|---|
| `[FAIL] TLS_CERT_NAME is not set (host.env)` | No certificate name, so no folder to read. The other certificate lines are skipped. | Set it in `Run/_host/host.env`. |
| `[FAIL] no certificate at <root>/Certs/<name> (stack.ps1 certs letsencrypt \| acme-eab \| manual)` | Not issued yet, or not pushed to this host. The other certificate lines are skipped. | On the web host, issue it; on the compute and IIS hosts, `stack.ps1 certs push -From web` on the web host. |
| `[WARN] privkey.pem is not readable by this user (group-restricted, TLS_KEY_GID); key/certificate match not checked. Run doctor with sudo to check it.` | The key is protected as intended. The rest of the certificate is still checked. | Nothing. |
| `[FAIL] fullchain.pem/privkey.pem do not load as a matching pair: <error>` | The key is not this certificate's key, is encrypted, or a file is damaged. The other certificate lines are skipped. | [Install the shared certificate by hand when renewal fails](install-the-shared-certificate-by-hand-when-renewal-fails.md). |
| `[OK  ] cert <name> issued by '<issuer>', expires <date> (<n> days)` | 30 days or more left. | Nothing. |
| `[WARN] cert <name> issued by '<issuer>', expires <date> (<n> days)` | 14 to 29 days left: the renewer should have renewed it. | [Install the shared certificate by hand when renewal fails](install-the-shared-certificate-by-hand-when-renewal-fails.md). |
| `[FAIL] cert <name> issued by '<issuer>', expires <date> (<n> days) - renew now` | Under 14 days left. | The same, today. |
| `[FAIL] cert <name> issued by '<issuer>', expires <date> (-<n> days) - EXPIRED` | Clients refuse every name on it. | [Recover from an expired certificate on one host](recover-from-an-expired-certificate-on-one-host.md). |
| `[WARN] fullchain.pem has no intermediate certificates; some clients (gRPC, Viking desktop) will reject it` | Installed without the issuer chain. | `stack.ps1 certs manual ... -Chain <chain.pem>`. |
| `[FAIL] certificate does not cover: <names> (SAN: <names on the certificate>)` | A name in the list is missing from the certificate. | [Add a name to the shared certificate](add-a-name-to-the-shared-certificate.md); keep names one label under the domain, which a `*.<domain>` certificate covers; or narrow `TLS_HOSTNAMES`. |
| `[OK  ] certificate covers all <n> hostnames` | Every name in the list is on the certificate. | Nothing. |
| `[INFO] last installed/renewed: <time>` | When the renewer last wrote the files. | Nothing. |
| `[WARN] privkey.pem is world-readable (<mode>): set TLS_KEY_GID in host.env to the services' group so the key is 0640 (and CertKeyGid on certs push targets)` | Linux only: every local user can read the key. | Do what the line says. |

Then one line per name in the list (wildcards skipped):

| Line | Cause | Fix |
|---|---|---|
| `[OK  ] DNS <name> -> <address>` | The name resolves from this host. | Check the address is the one you expect. A check from inside campus doesn't prove the name works from outside. |
| `[WARN] DNS <name> does not resolve yet` | No DNS record for that name. | Normal for a name no service uses yet (a gallery that doesn't run). For a name people use, ask IT for the record. |

(doctor-proxy)=

## 9. Proxy upstreams (web host)

For each address the proxy forwards to, the doctor opens a TCP connection for at most 3 seconds. When a proxy
container is running, it opens it from inside that container, because that is where nginx connects from; with no
proxy running, it opens it from the host and skips container names, which resolve only inside Docker.

| Line | Cause | Fix |
|---|---|---|
| `[OK  ] [viking-proxy] upstream <host>:<port> reachable` (`from <container>` when probed inside) | Something listens there. | Nothing. It doesn't prove the service is healthy: `stack.ps1 <stack> status`. |
| `[WARN] [viking-proxy] upstream <host>:<port> did not answer within 3 s (route or ACL from this host, or the service is down)`, or `... within 3 s from <container> (route or ACL on the proxy's network, or the service is down)` | The service or its host is down, or a firewall or network ACL blocks the web host. | `stack.ps1 <stack> status -Target <host>` for that service; then [Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md). |
| `[WARN] [viking-proxy] upstream <host>:<port> did not answer (<reason>): route or ACL from this host, or the service is down`, e.g. reason `No connection could be made because the target machine actively refused it.` or `No such host is known.` | Probed from the host (no proxy running): nothing listens there, or the name doesn't resolve on this host. The reason's wording is the operating system's. | The same as the row above; for a name, check its DNS. |
| `[WARN] [viking-proxy] neither VIKING_IIS_HOST nor VIKING_UPSTREAM_WEBSVC is set: websvc falls back to the proxy itself and loops ...` (also `DEFAULT`) | No IIS host is set, so those names would point back at the proxy. | Set the upstream the line names. The web host's default upstream must be a live listener for the load balancer's health checks: [Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md). |
| `[WARN] [viking-proxy] upstream <name>:<port> is a container name; start viking-proxy to probe it` | The upstream is a container on the backend network (for example `segmentation-<prefix>:443`) and the proxy is stopped. | Start the proxy, then run the doctor again. |
| `[WARN] [viking-proxy] macvlan overlay on, but no running proxy container to probe upstreams from` | The proxy is stopped, so the doctor can't test from its address. | Start the proxy, then run the doctor again ([Give the proxy and Identity their own address on the public VLAN](give-the-proxy-and-identity-their-own-address-on-the-public-vlan.md)). |

An upstream on port 9 (`127.0.0.1:9`, a deliberate "refuse") is not probed and prints nothing.

(doctor-linux)=

## 10. Linux lines and the end

| Line | Means | Act |
|---|---|---|
| `[INFO] ufw present: note Docker-published ports bypass ufw; ...` | A reminder, printed on every Linux host with ufw. | Nothing; [Ports and remote access](../reference/ports-and-remote-access.md) says which ports must be open. |
| `[OK  ] DOCKER-USER filters segmentation ports <ports>` | A running segmentation container publishes ports on every address, and `DOCKER-USER` has a rule for each. | Nothing. No line when no segmentation container publishes a port. |
| `[WARN] segmentation ports <ports> are published on all addresses and DOCKER-USER has no rule for them` | Anyone who can route to the host can reach those ports. The rules live only in the host's iptables, so a rebuilt host loses them. | Add the rules ([Ports and remote access](../reference/ports-and-remote-access.md), Docker and ufw). |
| `[WARN] segmentation ports <ports> are published on all addresses; could not read DOCKER-USER (needs sudo): confirm they are filtered` | The deploy user can't run `sudo -n iptables`. | `sudo iptables -L DOCKER-USER -n` by hand. |
| `[OK  ] sshd active` / `[WARN] sshd not active (remote deploys need it)` | Whether `-Target` can reach this host. | Start `ssh` on the host if you deploy to it. |
| `[INFO] targets: <names>` | The targets in `Run/_host/targets.psd1` (the dev box). | Nothing. |
| `<n> problem(s).` / `All checks passed.` | The count of `[FAIL]` lines; `[WARN]` lines are not counted. | Fix from the top and run the doctor again. |

(doctor-example)=

## Example: a new web host before its settings are filled in

From a rehearsal on a throwaway layout (see `sources:`; how to make one:
[Rehearse a stack change on a scratch layout](rehearse-a-stack-change-on-a-scratch-layout.md)), with `viking-proxy`
and `viking-identity` and the example settings unchanged; paths and addresses shortened:

% check: skip sample output from a rehearsal, not a command
```text
[OK  ] [viking-proxy] configuration complete
[OK  ] [viking-proxy] compose config valid
[FAIL] [viking-identity] SQL_SERVER_USER is empty or a placeholder (Run/viking-identity/viking-identity.run.env, its secrets/secrets.env, or host.env)
[FAIL] [viking-identity] IDENTITY_SERVER_SECRET is empty or a placeholder (Run/viking-identity/viking-identity.run.env, its secrets/secrets.env, or host.env)
[FAIL] [viking-identity] missing secret file <root>/Run/viking-identity/secrets/Duende_License.key
[OK  ] [viking-identity] compose config valid
[FAIL] no certificate at <root>/Certs/<domain> (stack.ps1 certs letsencrypt | acme-eab | manual)
[OK  ] DNS identity.<domain> -> <address>
[WARN] DNS gallery.<domain> does not resolve yet
[WARN] [viking-proxy] neither VIKING_IIS_HOST nor VIKING_UPSTREAM_WEBSVC is set: websvc falls back to the proxy itself and loops (set VIKING_UPSTREAM_WEBSVC, e.g. 127.0.0.1:9 to refuse)
```

Read it top down: Identity's settings first (`stack.ps1 secrets new viking-identity`, then the SQL account and the
licence by hand), then the certificate, then the proxy's upstreams. The DNS warnings for galleries are normal while no
gallery runs. `compose config valid` with empty keys is not a contradiction: the compose files have defaults, the
registry's required list doesn't.
