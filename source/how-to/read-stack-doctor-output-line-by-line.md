---
page-kind: how-to
sources:
  - "connectomes-deploy:stack.ps1 (Invoke-Doctor: the checks and their order; Write-Check [OK  ]/[WARN]/[FAIL]/[INFO]; exit 1 on any FAIL; Get-HostStackKeys; Invoke-OnTargets for -Target)"
  - "connectomes-deploy:lib/StackLib.ps1 (Test-StackRequired, Get-StackRegistryHelp, Get-StackComposeOverlays, Get-StackComposeBaseArgs); at 786b79d: RequiredKeyHints and the VIKING_ANNOTATION_CLIENT_SECRET = IDENTITY_SERVER_API_SECRET check"
  - "Rehearsal 2026-12-08 at connectomes-deploy 786b79d and Viking 11831bf02: a scratch web layout (-Root, process environment only) with viking-identity, viking-annotation and viking-corrections, dummy unequal values for the two annotation secrets; doctor printed the CorrectionService__Name and the must-equal lines above. No host was changed."
  - "connectomes-deploy:lib/DockerHostCerts.ps1 (Test-DockerHostCertificate messages)"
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
2. Docker and the compose plugin.
3. Each stack in `NORNIR_DOCKER_HOST_STACKS`: its settings, its compose files, its launcher.
4. The GPU, when the host runs `nornir-build`, `viking-segmentation` or another GPU stack.
5. The certificate and DNS, when the host runs any `viking-*` stack.
6. The proxy's upstreams, when the host runs `viking-proxy`.
7. sshd and the firewall note, on Linux.
8. The count.

(doctor-layout)=

## 3. Layout and host.env

| Line | Cause | Fix |
|---|---|---|
| `[FAIL] <root>/Run missing (run Initialize-DockerHost.ps1)` (also `Data`, `Certs`, `Work`, `Logs`) | The layout was never made on this host, or `NORNIR_DOCKER_USER_ROOT` points somewhere else. | `[INFO] layout root:` shows the folder the doctor used. If it is wrong, correct `NORNIR_DOCKER_USER_ROOT`; if it is right, run `Initialize-DockerHost.ps1 -Role <role>` ([Set up the server hosts](set-up-server-hosts.md)). It never overwrites an existing file. |
| `[FAIL] <root>/Run/_host/host.env missing (copy host/example.host.env)` | No machine settings. | `Initialize-DockerHost.ps1` copies it; then fill it in. |
| `[WARN] Viking checkout <path> is on '<branch>', not dev: ...` | The Viking checkout this host deploys from is on the wrong branch. Every `viking-*` stack is defined on `dev`. | Run the `git ... checkout dev` the line prints. |
| `[FAIL] NORNIR_DOCKER_HOST_STACKS is empty in .../host.env; list the stacks this host runs (comma separated).` | `host.env` doesn't say which stacks this host runs, so nothing per stack is checked. | Fill it in, or run `Initialize-DockerHost.ps1 -Role <role>`. |

A `WARNING: NORNIR_MONOREPO_ROOT is deprecated ...` line before the first tag comes from your shell's environment or
`host.env`, not from a check: rename the variable ([Troubleshoot the server hosts](troubleshoot-server-hosts.md)).

(doctor-docker)=

## 4. Docker

| Line | Cause | Fix |
|---|---|---|
| `[FAIL] docker CLI not installed (Ubuntu: bootstrap-ubuntu.sh; Windows: Docker Desktop)` | No Docker on this host. | [Set up the server hosts](set-up-server-hosts.md). |
| `[FAIL] docker engine not reachable (is the service running / are you in the docker group?)` | The daemon is down, or your user can't reach it. | Linux: `systemctl status docker`; a user just added to the `docker` group must log in again. On the dev box: Docker Desktop is stopped ([Recover the dev box after a Docker Desktop or WSL restart](recover-the-dev-box-after-a-docker-desktop-or-wsl-restart.md)). |
| `[FAIL] docker compose v2 plugin missing` | Only the old `docker-compose` is installed. | Install the compose plugin (`bootstrap-ubuntu.sh` does). |

When the engine is not reachable, the doctor skips every compose check below, so they show no line at all.

(doctor-stacks)=

## 5. Each stack

Each line names its stack in brackets.

| Line | Cause | Fix |
|---|---|---|
| `[OK  ] [<stack>] configuration complete` | Every required key is set and every secret file exists. | Nothing. |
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

## 6. GPU (compute host)

| Line | Cause | Fix |
|---|---|---|
| `[OK  ] GPU: <name>, <driver>` | The driver answers. | Nothing. |
| `[WARN] nvidia-smi not on PATH (GPU stacks fall back to CPU or fail)` | No driver, often after a kernel update. | [Patch the OS, Docker or NVIDIA driver](patch-a-host.md). |
| `[WARN] nvidia-smi present but failed` | The driver is installed but not loaded, or the GPU fell off the bus. | `nvidia-smi` by hand for the error; [Find why the GPU reset and a segmentation server lost its CUDA context](find-why-the-gpu-reset-and-a-segmentation-server-lost-its-cuda-context.md). |
| `[WARN] nvidia container runtime not registered with docker (...)` | Containers can't see the GPU. | Run the two commands the line names, then restart Docker in a window ([Plan a maintenance window](plan-a-maintenance-window.md)). |

(doctor-certificate)=

## 7. Certificate and DNS

The doctor reads the certificate files in `Certs/<TLS_CERT_NAME>/` on this host. Every certificate line, its cause and
its fix: [Troubleshoot the server hosts](troubleshoot-server-hosts.md) (Certificates and DNS), and after a renewal
[Check and push the shared certificate after each renewal](check-and-push-the-shared-certificate-after-each-renewal.md).
Two lines are normal:

- `[WARN] privkey.pem is not readable by this user (group-restricted, TLS_KEY_GID); ...`: the key is protected as
  intended. The rest of the certificate is still checked.
- `[INFO] last installed/renewed: <time>`: when the renewer last wrote the files.

Then one line per public name in the certificate list (wildcards skipped):

| Line | Cause | Fix |
|---|---|---|
| `[OK  ] DNS <name> -> <address>` | The name resolves from this host. | Check the address is the one you expect. A check from inside campus doesn't prove the name works from outside. |
| `[WARN] DNS <name> does not resolve yet` | No DNS record for that name. | Normal for a name no service uses yet (a gallery that doesn't run). For a name people use, ask IT for the record. |

(doctor-proxy)=

## 8. Proxy upstreams (web host)

For each address the proxy forwards to, the doctor opens a TCP connection for at most 3 seconds. When a proxy
container is running, it opens it from inside that container, because that is where nginx connects from; with no
proxy running, it opens it from the host and skips container names, which resolve only inside Docker.

| Line | Cause | Fix |
|---|---|---|
| `[OK  ] [viking-proxy] upstream <host>:<port> reachable` (`from <container>` when probed inside) | Something listens there. | Nothing. It doesn't prove the service is healthy: `stack.ps1 <stack> status`. |
| `[WARN] [viking-proxy] upstream <host>:<port> did not answer within 3 s ...` | The service or its host is down, or a network ACL blocks the web host. | `stack.ps1 <stack> status -Target <host>` for that service; then [Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md). |
| `[WARN] [viking-proxy] neither VIKING_IIS_HOST nor VIKING_UPSTREAM_WEBSVC is set: websvc falls back to the proxy itself and loops ...` (also `DEFAULT`) | No IIS host is set, so those names would point back at the proxy. | Set the upstream the line names. The web host's default upstream must be a live listener for the load balancer's health checks: [Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md). |
| `[WARN] [viking-proxy] upstream <name>:<port> is a container name; start viking-proxy to probe it` | The upstream is a container on the backend network (for example `segmentation-<prefix>:443`) and the proxy is stopped. | Start the proxy, then run the doctor again. |
| `[WARN] [viking-proxy] macvlan overlay on, but no running proxy container to probe upstreams from` | The proxy is stopped, so the doctor can't test from its address. | Start the proxy, then run the doctor again ([Give the proxy and Identity their own address on the public VLAN](give-the-proxy-and-identity-their-own-address-on-the-public-vlan.md)). |

An upstream on port 9 (`127.0.0.1:9`, a deliberate "refuse") is not probed and prints nothing.

(doctor-linux)=

## 9. Linux lines and the end

| Line | Means | Act |
|---|---|---|
| `[INFO] ufw present: note Docker-published ports bypass ufw; ...` | A reminder, printed on every Linux host with ufw. | Nothing; [Ports and remote access](../reference/ports-and-remote-access.md) says which ports must be open. |
| `[OK  ] sshd active` / `[WARN] sshd not active (remote deploys need it)` | Whether `-Target` can reach this host. | Start `ssh` on the host if you deploy to it. |
| `[INFO] targets: <names>` | The targets in `Run/_host/targets.psd1` (the dev box). | Nothing. |
| `<n> problem(s).` | The count of `[FAIL]` lines; `[WARN]` lines are not counted. | Fix from the top and run the doctor again. |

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
