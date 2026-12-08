---
page-kind: reference
sources:
  - connectomes-deploy:Initialize-DockerHost.ps1
  - connectomes-deploy:lib/StackLib.ps1
  - connectomes-deploy:lib/DockerHostCerts.ps1
  - connectomes-deploy:stack.ps1
  - connectomes-deploy:bootstrap-ubuntu.sh
  - nornir:nornir-docker/start-nornir-build.ps1
---

# Host layout

The folders every server host keeps under one root, which file holds what, and the variables `stack.ps1` gives each
{term}`stack`.

(dev-box)=
The **dev box** is the Windows machine operators deploy from: it holds `Run/_host/targets.psd1` and runs
`stack.ps1 -Target <name>` against the other hosts. A machine that only deploys, and runs no stack, is an
{term}`operator machine`; it holds the same `targets.psd1`.

Every machine that runs a {term}`stack` (dev box, compute host, web host, IIS host) has the same tree under one root,
the {term}`layout root` (`NORNIR_DOCKER_USER_ROOT`): `D:\Docker` on Windows, `/srv/docker` on Ubuntu. `Initialize-DockerHost.ps1` creates it
and copies the templates in; it never replaces a settings or secrets file or a value already set (it fills empty
keys in `host.env` and writes its own launchers again), so re-run it after adding a stack to a host. Nothing under
the root is in git. Set-up steps: [Set up the server hosts](../how-to/set-up-server-hosts.md).

## The tree

```text
<root>/
  stack.ps1                         forwarding launcher -> <DEPLOY_REPO_ROOT_HOST>/stack.ps1
  Run/
    _host/
      host.env                      settings for every stack on this host
      secrets/secrets.env           secrets for every stack on this host (GITHUB_TOKEN, VIKING_*_CLIENT_SECRET)
      targets.psd1                  remote targets (only on the machine you deploy from)
    <stack>/
      <stack>.run.env               settings for one stack
      secrets/                      that stack's secret files and secrets.env
    nornir-net-mounts/              NAS shares for nornir-build
      net-mounts/nas-mounts.tsv
      secrets/net-creds/*.cred
      .run.nornir-net-mounts.env
  Builds/<stack>/                   build-time env for docker-build.ps1; forwarding launchers
  Data/<stack>/                     data a service keeps across rebuilds
  Certs/<cert-name>/                the one TLS certificate
  Work/nornir-build-<version>-<stamp>/   one /workspace per nornir-build container
  Logs/<stack>/                     persistent logs
  Projects/<topic>/                 nornir-build scripts and records that outlive a rebuild
```

## What goes where

| Folder | Contents and rules |
|---|---|
| `stack.ps1` | A generated launcher that finds the connectomes-deploy checkout (`DEPLOY_REPO_ROOT_HOST`) at run time, so it keeps working after `git pull`. Never copy the real `stack.ps1` here: it loads helper files next to it. |
| `Run/_host/` | Settings for the whole host ({term}`host.env`): which stacks it runs, the domain, the TLS mode (how the host gets its certificate: Let's Encrypt, a CA's ACME service, or a certificate you install), the checkout paths. |
| `Run/<stack>/` | One folder per stack key (also the compose project name). `<stack>.run.env` holds settings; `secrets/` holds anything secret. |
| `Builds/<stack>/` | Build-time overrides for `docker-build.ps1` (`build.env`, `.build.<id>.env`; read from the folder you run it in). `Builds/nornir-build/` also holds forwarding launchers for `start-nornir-build.ps1` and `start-dashboard.ps1`. |
| `Data/<stack>/` | Data a service must keep across `rebuild`: segmentation models (`Data/viking-segmentation/models`), Identity data-protection keys. Back it up. |
| `Certs/<cert-name>/` | Written only by `viking-certs` or `stack.ps1 certs manual`: `cert.pem`, `chain.pem`, `fullchain.pem`, `privkey.pem`, `cert.pfx` (for IIS), `.renewed-at`. Every TLS container mounts `Certs/` read-only. |
| `Work/` | Scratch `/workspace` folders of `nornir-build` containers. `stack.ps1 prune` removes old ones. Build one {term}`volume` from one host at a time: {term}`VolumeData.xml` saves are not locked across machines. |
| `Logs/<stack>/` | Host-side logs. `nornir-build` mounts `Logs/nornir-build` at `/var/log/nornir` (`NORNIR_LOG_ROOT`). |
| `Projects/` | Mounted at `/projects` in every `nornir-build` container; `prune` never touches it. `NORNIR_DOCKER_PROJECTS_ROOT` moves it. Volume backups go to the NAS, not here. |

Checkouts are outside the root. On Ubuntu `bootstrap-ubuntu.sh` creates `/srv/connectomes-deploy` and `/srv/src`
(you clone into them); on Windows any path works (for example `D:\src\git\connectomes-deploy`).

## Permissions

On Ubuntu `bootstrap-ubuntu.sh` makes the deploy user own `/srv/docker`, `/srv/connectomes-deploy` and `/srv/src`.

| Path | Mode | Set by |
|---|---|---|
| `Run/_host/secrets/`, `Run/<stack>/secrets/`, `Run/nornir-net-mounts/secrets/net-creds/` | `700` | `Initialize-DockerHost.ps1` |
| `Run/_host/secrets/secrets.env`, copied secret templates, `*.cred` | `600` | `Initialize-DockerHost.ps1` |
| `Run/<stack>/secrets/secrets.env` (when created) | `600` | `stack.ps1 secrets new` |
| `Certs/<name>/` and its `*.pem`, `cert.pfx` | `755` / `644` | `stack.ps1 certs manual` |
| `stack.ps1` and the other launchers | `755` | `Initialize-DockerHost.ps1` |

Files you copy in by hand keep their mode: `chmod 600` them. On a shared Windows machine, restrict `D:\Docker\Run` to
your account with `icacls`.

## Settings merge order

For each stack `stack.ps1` reads these files; a later file wins for the same key:

1. `Run/_host/host.env`
2. `Run/_host/secrets/secrets.env`
3. `Run/<stack>/<stack>.run.env`
4. `Run/<stack>/secrets/secrets.env`

Compose stacks get the files as `--env-file` arguments in this order, and every merged value is also set in the
process environment while compose runs. Script stacks (`nornir-build`, `nornir-dashboard`, `nornir-dev`,
`nornir-cursor-worker`) get the merged values as environment. For these keys the files win over a value already set
in your shell; only the checkout paths (`*_REPO_ROOT_HOST`) are read from the shell, and only when the files
leave them empty.

A value with `$` must be in single quotes (`KEY='ab$cd'`): compose reads `$name` in an unquoted or double-quoted value
as a variable, warns `The "name" variable is not set. Defaulting to a blank string.`, and the service gets `ab`.
`stack.ps1` warns `<file> line <n>: <KEY> contains $; compose interpolates it unless the value is in single quotes.`

Every key: [Nornir configuration reference](https://nornir.github.io/deployment/configuration_reference.html) (Nornir
and host keys) and the [Viking deployment pages](viking/server/deployment/toctree.rst) (Viking service keys).

## Variables stack.ps1 adds

Compose files use these instead of fixed paths. Paths use forward slashes (`D:/Docker/...`).

| Variable | Value |
|---|---|
| `NORNIR_DOCKER_USER_ROOT` | The layout root. |
| `STACK_NAME` | The stack key, for example `viking-identity`. |
| `STACK_RUN_DIR` | `<root>/Run/<stack>` |
| `STACK_SECRETS_DIR` | `<root>/Run/<stack>/secrets` |
| `STACK_DATA_DIR` | `<root>/Data/<stack>` |
| `STACK_LOGS_DIR` | `<root>/Logs/<stack>` |
| `DOCKER_CERTS_DIR` | `<root>/Certs` |
| `DOCKER_WORK_DIR` | `<root>/Work` |
| `DEPLOY_REPO_ROOT_HOST` | connectomes-deploy checkout (default: the one that holds `stack.ps1`). |
| `NORNIR_REPO_ROOT_HOST`, `VIKING_REPO_ROOT_HOST` | Nornir and Viking checkouts (unset when the host has none). |
| `STACK_SOURCE_REVISION` | HEAD commit of the stack's checkout, `-dirty` when it has changes; stamped on built images. |
| `VIKING_HOSTNAME_<SERVICE>` | `<sub>.<VIKING_DOMAIN>` for each service not set in `host.env`. |
| `VIKING_IDENTITY_URL`, `VIKING_IDENTITY_API_URL` | `https://<identity host>/` and `.../webapi/`. |
| `TLS_CERT_NAME` | `VIKING_DOMAIN` unless set. |

`NORNIR_DOCKER_USER_ROOT`, `STACK_*` and `DOCKER_*` are always recomputed from the layout root; values for them in env
files are replaced. The others are filled in only when empty.
