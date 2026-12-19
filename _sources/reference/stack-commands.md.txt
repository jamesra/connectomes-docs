---
page-kind: reference
sources:
  - "connectomes-deploy:stack.ps1 at 8813d9e (Invoke-OnTargets: a failed -Sync skips that host, sets exit 1, and the loop continues; the all-actions loop stops at the first failure unless the action is status; Test-StackHealth result is discarded)"
  - "connectomes-deploy:stack.ps1 at 86a22cc (down -Service; script stacks refuse -Service); earlier: (Get-LogsOptions: --tail, --timestamps, --since, --until, -f for compose and plain-container stacks; Show-ComposeRendered and Hide-ComposeSecrets: config -Render and env, SecretNamePattern, connection-string passwords; Show-StackSecrets: secrets list; Test-OperatorHost and the operator doctor; certs reissue (440f9f4); Save-StackConsoleLog before restart, rebuild, down and model (81be969); -Service help (eaf5d8f)); at 6e71d9b: Invoke-Doctor DNS loop over Get-CertificateHostnames (lib/StackLib.ps1) and the DOCKER-USER segmentation-port check"
  - "Read-only runs on the dev box, 2026-12-07: stack.ps1 nornir-dashboard env, stack.ps1 secrets list nornir-dashboard (names and states only)"
  - connectomes-deploy:lib/StackLib.ps1
  - connectomes-deploy:lib/DockerHostCerts.ps1
  - connectomes-deploy:stacks.psd1
  - connectomes-deploy:host/example.host.env
  - connectomes-deploy:host/example.targets.psd1
  - Viking:deploy/stacks.psd1
  - Sam2Trainer:deploy/stacks.psd1
  - nornir:nornir-docker/dev-stacks.psd1
---

# stack.ps1 commands

Every stack, action, tool and option of `stack.ps1`, the one command that starts, stops and inspects every Nornir and
Viking server stack, on this machine or on a remote host.

For the everyday tasks in order, see [Deploy and update stacks](../how-to/deploy-and-update-stacks.md).
`Get-Help <root>/stack.ps1 -Full` prints the script's own help.

```none
stack.ps1 [<stack>|all|<tool>] [<action>] [-Target <name>|all] [-Sync] [-Images build|ghcr|load]
          [-Profile <p>[,<p>]] [-Service <svc>] [-Follow] [-Tail <n>]
          [-Since <time>] [-Until <time>] [-Render] [-Force] [-Days <n>] [-From <target>]
          [-Root <path>] [-Cert <file> -Key <file> [-Chain <file>] [-PfxPassword <pw>]] [-- <command for exec>]
```

- No arguments runs `list`. A stack with no action runs `status`.
- Stack and action may come in either order: `stack.ps1 viking-identity up` = `stack.ps1 up viking-identity`.
- Options are `-Name value`. A compose stack's action other than `exec`, `model` and `deploy` refuses any other
  argument with `Unexpected arguments for '<stack> <action>': ... Nothing was run.` `-WhatIf` and `-Confirm` are
  refused with "stack.ps1 has no -WhatIf: nothing was run." before `-Sync` or any remote work.
- `all` means the stacks in this host's `NORNIR_DOCKER_HOST_STACKS`, in that order (`down` runs in reverse). The list
  is in dependency order (`viking-proxy`, then `viking-certs`, then `viking-identity`, and so on), so a stack that
  fails would leave the stacks after it without what they need: `all` stops at the first failure and prints
  `WARNING: <stack> failed (exit <n>); stopping.` Only `all status` does not stop: it reports every stack. On an {term}`operator machine` (`NORNIR_DOCKER_HOST_STACKS=none`), `all` without
  `-Target` runs nothing.
- On Ubuntu, after `Initialize-DockerHost.ps1 -SetUserEnv` and a new terminal, `stack` is an alias (in `~/.bashrc`) for
  `pwsh <root>/stack.ps1`.

## Stacks

A stack key is also its `Run/<stack>/` folder name and its compose project name. `stack.ps1 list` prints the
stacks of every loaded registry; the `ThisHost` column marks those in `NORNIR_DOCKER_HOST_STACKS`.

| Stack | Engine | Usual host | What it is | Registry |
|---|---|---|---|---|
| `nornir-build` | script | compute | {term}`Build appliance <build appliance>` container (`nornir:cupy` or `nornir:prod`) with its own NAS mounts. [Run the build appliance](../how-to/run-the-build-appliance.md) | connectomes-deploy |
| `nornir-dashboard` | script | compute, dev box | Mosquitto broker and build dashboard. [Watch builds on the dashboard](../how-to/watch-builds-on-the-dashboard.md) | connectomes-deploy |
| `viking-proxy` | compose | web | nginx: TLS passthrough by name on 443; {term}`ACME` HTTP-01 and https redirect on 80 | Viking |
| `viking-certs` | compose | web | The one certificate renewer (`letsencrypt`, `acme-eab`; idle in `manual`) | Viking |
| `viking-identity` | compose | web | Duende IdentityServer: sign-in, WebApi, management site | Viking |
| `viking-annotation` | compose | web | gRPC annotation service | Viking |
| `viking-corrections` | compose | web | gRPC section-correction service | Viking |
| `viking-docs` | compose | web | Documentation site on the bare domain (nginx on 8450, passed through by `viking-proxy`) | Viking |
| `viking-iis` | iis | iis | Legacy IIS sites behind `websvc.<domain>` | Viking |
| `viking-segmentation` | compose | compute | SAM2 segmentation servers (GPU): the default model plus one per row of `Run/viking-segmentation/models.json` | {term}`Sam2Trainer` |
| `nornir-dev` | script | dev box | Nornir programmer shell. [Start the Nornir programmer shell](../how-to/nornir-programmer-shell.md) | Nornir |
| `nornir-cursor-worker` | script | dev box | Cursor self-hosted agent worker. [Run the Cursor worker](../how-to/run-the-cursor-worker.md) | Nornir |
| `review-kit` | compose | dev box | Internal review service (LAN only) | agent-hub |

Registries: connectomes-deploy `stacks.psd1`, plus those named by `STACK_EXTRA_REGISTRIES` in `host.env`. The
default reads `<VIKING_REPO_ROOT_HOST>/deploy/stacks.psd1`, `<NORNIR_REPO_ROOT_HOST>/nornir-docker/dev-stacks.psd1`
and `<SAM2TRAINER_REPO_ROOT_HOST>/deploy/stacks.psd1`; a registry whose checkout variable is unset is skipped, and
`none` reads only connectomes-deploy's own.

The SAM2 annotation gallery (`gallery`, `gallery-tem`, `gallery-sem`) is not a `stack.ps1` stack: start it from the
Sam2Trainer repository; the proxy routes those names to port 8442 on the web host.

## Stack actions

| Action | Compose stacks | Script stacks |
|---|---|---|
| `up` | `compose up -d --remove-orphans`, then the health check | `nornir-build`: starts a kept, detached container `nornir-build`; starts it if stopped; does nothing if running. Dashboard: `start-dashboard.ps1`. |
| `down` | `compose down`; with `-Service`: `compose stop <svc>`, then `compose rm -f <svc>` | `nornir-build`: `docker stop -t 30`, then `docker rm -f`. Dashboard: `start-dashboard.ps1 -Down`. |
| `restart` | `compose up -d --force-recreate --remove-orphans` | `docker restart nornir-build` (`up` when absent) |
| `rebuild` | `compose build --pull`, then `up -d --force-recreate` | `nornir-build`: remove the container and `up` again (new `Work/` folder, picks up a pulled image). Dashboard: `start-dashboard.ps1 -Rebuild` (Mosquitto keeps running). |
| `build` | `compose build` (needs no secrets) | through the stack's compose files, when it has them |
| `pull` | `compose pull --ignore-buildable`, then pulls buildable services whose image names a registry (for example `VIKING_SEGMENTATION_IMAGE=ghcr.io/...`) | `nornir-build`: `docker-pull.ps1` (`nornir:prod`, `nornir:cupy`) |
| `push` | not supported | `nornir-build`: `docker-push.ps1` (maintainers) |
| `logs` | `compose logs --tail <Tail> --timestamps [--since <Since>] [--until <Until>] [-f] [<Service>]` | `docker logs` of `nornir-build` with the same options; the dashboard through its compose files |
| `ps`, `status` | `compose ps`; `status` also probes the health URL (`[OK  ]` below 500, `[FAIL]` otherwise; a `0.0.0.0` or `[::]` host is called on `127.0.0.1`; a URL variable unset in the run env skips the probe with `[WARN] health check skipped: <VAR> unset (set in <run env>)`) | `docker ps -a` for the container |
| `exec` | `compose exec <Service> <command after -->` | `docker exec -it nornir-build <command after -->` |
| `shell` | bash (or sh) in `<Service>` | `nornir-build`: bash in the running container, otherwise a new interactive `--rm` container |
| `config` | `compose config --quiet` (checks the merged settings and files). `config -Render` prints the rendered compose configuration as JSON instead, with secrets masked (below), and skips the required-key check. | through the stack's compose files, when it has them (`nornir-build` has none) |
| `env` | One row per service and variable: `Config` (the rendered compose file) and `Running` (the running container), each `<set>`, `<empty>`, `<placeholder>`, `-` (absent) or `(not running)`. Never prints a value. `-Service` limits it to one service. | through the stack's compose files, when it has them (`nornir-build` has none) |
| `deploy` | `viking-iis` only: runs Viking's IIS deploy script (`up` and `rebuild` are aliases) | not supported |
| `model` | Stacks with a models table (`viking-segmentation`): `model <prefix> <file>` adds or changes a row of `Run/<stack>/models.json` and starts that server; `model <prefix>` recreates it; `model` alone recreates every row; `model -Remove <prefix>` deletes it. | not supported |

Before `restart`, `rebuild`, `down` and a `model` change that recreates servers, a compose stack's console logs are
saved to `Logs/<stack>/<stack>-before-<action>-<time>.log` (the newest 20 are kept). It is always the whole stack's
log, also with `-Service`. `up`, `model -Remove` and the script stacks (`nornir-build`, `nornir-dashboard`) save
none. Finding and reading them:
[Find and read a stack's saved before-action console logs](../how-to/find-and-read-a-stacks-saved-before-action-console-logs.md).

`logs` always prints a timestamp (UTC) on each line. `-Since` and `-Until` take an absolute time
(`2026-12-07T14:15:00Z`) or a length back from now (`30m`, `2h`); with both, add a large `-Tail` to save a whole
incident window, since `-Tail` still applies:

```powershell
stack.ps1 viking-identity logs -Target web -Since 2026-12-07T14:15:00Z -Until 2026-12-07T15:00:00Z -Tail 100000
```

`config -Render` masks the services' environment variables whose names contain `SECRET`, `TOKEN`, `PASSWORD`,
`PASSWD`, `PWD`, `APIKEY`, `API_KEY` or `PRIVATE`, or end in `_KEY`: they show as `<set>`, `<empty>` or
`<placeholder>`. A `password=` or `pwd=` inside any other variable (a connection string) shows as `<hidden>`.
Everything else is printed as it is (host names, paths, ports), so keep its output out of tickets and chat, or redact
it first ([Redact stack output before you share it](../how-to/find-where-a-stacks-setting-or-secret-is-set.md#redact-stack-output-before-you-share-it)).
`env` prints no values at all.

- `exec` and `shell` use `-Service`, else the registry's `DefaultService`, else the stack's only service; a stack with
  several services and no `DefaultService` stops and names them. `logs` without `-Service` shows every service.
- `up`, `restart` and `rebuild` with `-Service` act on that one service only (`--no-deps`; `rebuild` builds only it); `down -Service` stops and removes only that service's container (its named volumes stay) and `up -Service` brings it back. Script stacks (`nornir-build`, `nornir-dashboard`) refuse `-Service` on `up`, `down`, `restart` and `rebuild` and run nothing;
  the rest of the stack is untouched. Use it after a bind-mounted file (a sidecar's script, an `appsettings.json`)
  changed on disk: the running container still sees the old file, and a restart or a recreate both load the new
  one; `restart -Service` also saves the console log first and applies any compose change
  ([Recreate one container after its bind-mounted file or setting changed](../how-to/recreate-one-container-after-its-bind-mounted-file-or-setting-changed.md)).
- `up`, `restart`, `rebuild` and `config` (not `config -Render` or `env`) first check the stack's required keys and secret files, and stop with the
  list of what is missing.
- `model` writes `Run/<stack>/compose.generated.yaml`, merged after the compose files on every later action.

## Tools

| Command | What it does |
|---|---|
| `list` | Registered stacks, engines, and which ones this host runs. |
| `targets` | The targets in `Run/_host/targets.psd1`. |
| `doctor` | Checks the layout folders, `host.env`, Docker and compose v2, each host stack's settings and `compose config`, launchers, the Viking checkout's branch, GPU runtime (GPU stacks), the certificate and its names, DNS for each name the certificate must cover (`TLS_HOSTNAMES` when set, else every `VIKING_HOSTNAME_*`, plus the names in viking-certs' `names.d`; wildcards skipped), the proxy's upstreams, and on Linux that `DOCKER-USER` filters every port a segmentation container publishes on all addresses, and sshd. Exit code 1 when any line is `[FAIL]`. On an operator machine (`NORNIR_DOCKER_HOST_STACKS=none`) it checks only `ssh`, `scp`, `git`, PowerShell 7 and the {term}`targets file`. |
| `secrets new <stack> [KEY ...]` | Gives a random value to the stack's required `*_SECRET`, `*_TOKEN` and `*_PASSWORD` keys that are empty, to keys still holding `REPLACE_WITH_GENERATED...`, and to any key named. Shared client secrets (`VIKING_<CLIENT>_CLIENT_SECRET`) go to `Run/_host/secrets/secrets.env`, the rest to the stack's `secrets/secrets.env` or where the placeholder is. Keeps keys that have a value; never generates SQL passwords or connection strings. Details: [Accounts and tokens](../how-to/accounts-and-tokens.md). |
| `secrets copy <KEY> -From <target> -To <target>` | Copies one shared client secret (`VIKING_<CLIENT>_CLIENT_SECRET`) from one host's `Run/_host/secrets/secrets.env` to another's over SSH, without printing it; `local` is this machine. Refuses any other key. |
| `secrets list [<stack>]` | Key names and their state (`set`, `empty`, `placeholder`), never values: the keys in `Run/_host/secrets/secrets.env`, in the stack's `secrets/secrets.env`, and the secret-looking keys of its run env (the same names `config -Render` masks, above). A secret the stack's registry entry requires or generates that no file sets is listed as `missing`, `(required, in no file)`. Without a stack: the host file and every stack in `NORNIR_DOCKER_HOST_STACKS`. |
| `certs status` | Installed certificate: key match, issuer, days left, intermediates, names covered, last renewal. |
| `certs letsencrypt` | One-off `viking-certs` issue by HTTP-01 (needs port 80 open to the web host and `viking-proxy` up), then starts the renewer. |
| `certs acme-eab` | The same against `TLS_ACME_SERVER` with External Account Binding. |
| `certs manual -Cert <pem> -Key <pem> [-Chain <pem>] [-PfxPassword <pw>] [-Force]` | Checks that key and certificate match, that it is valid now and covers every name (or `TLS_HOSTNAMES`), then writes `Certs/<name>/` (old files kept in `previous-<stamp>/`) and restarts the containers labelled `viking.tls-reload=true` that mount that folder. On a Windows host it only lists them; run `certs reload` yourself. Refuses a certificate that expires sooner than the installed one unless `-Force`. |
| `certs push [-From <target>] [-Target <name>]` | Copies `Certs/<name>/` to the given targets, or to every target with `CertPush = $true`, then reloads TLS there: `certs install-iis` on Windows; on Linux `certs reload`, unless a `viking-certs` runs there, which restarts the TLS containers itself within about 5 minutes. `-From` fetches the certificate from that target first, so it runs from the dev box; unless this machine already holds that certificate, the copy goes through a temporary folder that is deleted afterwards, so no private key stays here. |
| `certs reissue` | After a key leak: a new key and certificate now from the host's `TLS_MODE` (`letsencrypt`, `acme-eab` or `dns-cloudflare`; refused in `manual` mode, where you get a new pair from the issuer and use `certs manual`), old files kept in `previous-<stamp>/`, then the old certificate revoked. Then `certs push -From web`. [Reissue the shared certificate after a key leak](../how-to/reissue-the-shared-certificate-after-a-key-leak.md) |
| `certs reload` | Restarts running containers labelled `viking.tls-reload=true`. |
| `certs install-iis` | On the IIS host: imports `Certs/<name>/cert.pfx` and binds it to `VIKING_HOSTNAME_WEBSVC`. |
| `tunnel -Target <name>` | `ssh -N` with one `-L` forward per entry in that target's `Tunnels` ([Ports and remote access](ports-and-remote-access.md)). |
| `prune [-Days 14] [-Force]` | Lists `Work/nornir-build-*` (and old `mounted-configs/nornir-build-*`) folders older than `-Days`, skipping folders a running container mounts. `-Force` deletes them. |

## Options

| Option | Meaning |
|---|---|
| `-Target <name>`, `-Target a,b`, `-Target all` | Run the same arguments on each target over SSH (`pwsh <Root>/stack.ps1 ...`; arguments after `--` reach the remote command unchanged). The target uses its own layout and files; nothing from this machine's `Run/` is sent. `shell`, `exec` and `logs -Follow` get a TTY. `tunnel` and `certs push` run here instead. |
| `-Sync` | With `-Target`: for each checkout in the target's `Repos`, stop unless the local branch is pushed (HEAD equals its upstream) and warn about uncommitted changes; then `git pull --ff-only` and `git submodule update --recursive` on the target. Submodules not yet initialized there are not added. Hosts are independent of each other, so a host whose sync fails prints `-Sync failed, host skipped`, makes the final exit code 1, and the other targets still run; nothing runs on the skipped host. |
| `-Images build` | Default: the target builds its images. |
| `-Images ghcr` | Before `up`, `restart` or `rebuild`, run `pull` on the target (it must be logged in to {term}`GHCR`). `up` never pulls, so without `-Images ghcr` run `pull` first; then `up` recreates a container whose image changed. Use `up`, not `rebuild`, since `rebuild` builds again. With `all`, the target's `Stacks` list in `targets.psd1` says what to pull; an empty list warns `-Images ghcr: target '<key>' has no Stacks in targets.psd1, so no images are pulled or sent there.` (the same for `load`). |
| `-Images load` | `docker save` each image here and `docker load` it on the target, for hosts that cannot reach the registry. Images missing here are skipped with a warning. |
| `-Profile` | Extra compose profiles. |
| `-Service` | For `exec`, `shell`, `logs`, `env`; with `up`, `down`, `restart`, `rebuild` on a compose stack: that service only. |
| `-Follow`, `-Tail` | For `logs` (`-Tail` default 200). |
| `-Since`, `-Until` | For `logs`: only lines from or before that time, absolute (`2026-12-07T14:15:00Z`) or relative (`30m`, `2h`). Passed on with `-Target`. |
| `-Render` | For `config`: print the rendered configuration (secrets masked) instead of only checking it. |
| `-Days`, `-Force` | For `prune`; `-Force` also for `certs manual`, and passed on to the `model` script (needed for a change that re-issues the certificate). |
| `-Root` | Another layout root on this machine; refused together with `-Target`. |

## Exit codes

- A stack action exits with docker's or the launcher's exit code (0 on success).
- `all` exits with the first failing stack's code and stops there (`all status` keeps going and reports every stack).
- `status` and `up` exit 0 even when their health line is `[FAIL]`: the health check prints the result but does not
  change the exit code. Read the line.
- `doctor` exits 1 when any check is `[FAIL]`.
- With `-Target`, the exit code is the last non-zero code from any target (0 when all succeed). A target whose
  `-Sync` fails is skipped and counts as a failure (exit 1); the other targets still run.
- A configuration error (unknown stack, missing required key, unknown target) exits 1.
