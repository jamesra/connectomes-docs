---
page-kind: how-to
sources:
  - "connectomes-deploy:stack.ps1 (Invoke-ComposeStack: up/restart/config arguments, Assert-StackReady, Save-StackConsoleLog only before restart, rebuild and down; -Root with -Target refused (782a29f); Invoke-Doctor)"
  - "connectomes-deploy:lib/StackLib.ps1 (Get-StackComposeBaseArgs, Get-StackEnvironment, Get-StackEnvFileArgs, Test-StackRequired messages, Get-StackComposeOverlays)"
  - "connectomes-deploy:lib/DotEnv.ps1 (Parse-NornirEnvLine, Read-NornirEnvFile: '<file> line <n>: Unclosed double quote in the value of <key>', the `$` warning; 782a29f)"
  - "Viking:deploy/examples/example.*.run.env (the templates); Viking:deploy/stacks.psd1 (Example, Required)"
  - "Viking:Servers/IdentityServer/docker-compose-all.yml, Servers/GrpcAnnotationService/docker-compose.yml, Servers/GrpcSectionCorrectionService/docker-compose.yml (env_file: the run env)"
  - "connectomes-docs:source/how-to/back-up-the-server-data.md (the Run/ archives)"
  - "Rehearsal 2026-12-07 on the dev box at connectomes-deploy e5b5d73, Docker Compose 5.7.0: a scratch layout (-Root) with a throwaway registry and stack (alpine containers, own compose project): a run-env change and a host.env change, each followed by up (only the changed container recreated), the files put back from copies and up again (recreated, then a second up all Running); a key in the shell; '$' in values; an unclosed quote; the value-hiding diff against a tar archive and a copy. Then viking-proxy config on a second scratch layout with compose.backend.yaml and no VIKING_BACKEND_NETWORK (refused), then with it (exit 0); docker ps the same before and after. No live container, proxy, certificate or host was touched; the throwaway containers and network were removed."
---

# Undo a bad run-env or host.env change on one stack

Put a stack's settings back after an edit broke it: find what changed, put the old lines back, recreate, and check.

Use it after an edit to `Run/<stack>/<stack>.run.env`, `Run/<stack>/secrets/secrets.env`, `Run/_host/host.env` or
`Run/_host/secrets/secrets.env` left a stack failing, refusing to start, or acting differently. For a bad image, see
[Roll back an image](roll-back-an-image.md); for a bad overlay on the VLAN, that page's
[Roll back](give-the-proxy-and-identity-their-own-address-on-the-public-vlan.md#vlan-roll-back). How the files are
combined: [How stack.ps1 builds a stack's compose command](../explanation/how-stack-ps1-builds-a-stacks-compose-command.md).

These files hold passwords and client secrets. Every command below hides the values; don't `cat` the files or
`printenv` a secret key, and don't paste a line into chat or a ticket.

The commands run on the host, in the layout root: `/srv/docker` on the web and compute hosts, `D:\Docker` on the dev
box. `<stack>` is the stack key, for example `viking-annotation`.

(undo-env-find)=

## 1. Find what changed

1. Which files changed, and when:

   ```bash
   ls -l --time-style=full-iso /srv/docker/Run/_host/host.env /srv/docker/Run/_host/secrets/secrets.env /srv/docker/Run/<stack>/<stack>.run.env /srv/docker/Run/<stack>/secrets/secrets.env
   ```

2. Which containers were recreated since: the `CREATED` column of

   ```bash
   stack.ps1 <stack> ps
   ```

   A `host.env` change reaches every stack on the host that reads the key. Run `ps` for each stack in
   `NORNIR_DOCKER_HOST_STACKS` that was recreated after the file's time.
3. Compare the file with an older copy, values hidden. With your own copy from before the edit:

   ```bash
   diff /srv/docker/Run/<stack>/<stack>.run.env.<date> /srv/docker/Run/<stack>/<stack>.run.env | sed -E 's/^([<>] *#?[A-Za-z0-9_]+)=.*/\1=<hidden>/'
   ```

   With the nightly archive of `Run/` ([Back up the server data](back-up-the-server-data.md)):

   ```bash
   diff <(tar -xzOf ~/viking-web-<date>.tgz Run/<stack>/<stack>.run.env) /srv/docker/Run/<stack>/<stack>.run.env | sed -E 's/^([<>] *#?[A-Za-z0-9_]+)=.*/\1=<hidden>/'
   ```

   Lines with `<` are the old file, `>` the current one. On the dev box:

   ```powershell
   Compare-Object (Get-Content <old copy>) (Get-Content D:\Docker\Run\<stack>\<stack>.run.env) | ForEach-Object { '{0} {1}' -f $_.SideIndicator, ($_.InputObject -replace '=.*', '=<hidden>') }
   ```

   `<=` is the old file, `=>` the current one.
4. No copy? The stack's template shows the defaults and which keys are required: `deploy/examples/example.<stack>.run.env`
   in the Viking checkout, or `Example` in the stack's registry entry.

Now you know which keys changed. Look at a non-secret value in the old copy with `grep '^<KEY>=' <file>`.

(undo-env-rehearse)=

## 2. Rehearse on a throwaway layout

Check the repaired files before the live stack reads them. This touches no container: `config` only merges and
checks.

1. Copy the host's settings and the stack's folder into a scratch layout on the same host. It holds secrets: keep it
   private and delete it at the end.

   ```bash
   mkdir -m 700 $HOME/rehearse && mkdir -p $HOME/rehearse/Run
   cp -a /srv/docker/Run/_host /srv/docker/Run/<stack> $HOME/rehearse/Run/
   ```

2. Make the repair in `$HOME/rehearse/Run/...` (step 3 below says what).
3. Check it against the scratch layout:

   ```bash
   stack.ps1 <stack> config -Root $HOME/rehearse
   ```

   It prints the `docker compose` line it would run, then nothing more and exit 0 when the settings merge. A
   refusal looks like this (rehearsal of `viking-proxy` with `compose.backend.yaml` and no network key):

   % check: skip sample output from a rehearsal, not a command
   ```text
   error while interpolating networks.backend.name: required variable VIKING_BACKEND_NETWORK is missing a value: VIKING_BACKEND_NETWORK (the shared Docker network) must be set for this overlay
   ```

   Fix it in the scratch copy and run `config` again. Run this on the host itself: `stack.ps1` refuses `-Root` together with `-Target`.
4. Delete the scratch layout:

   ```bash
   rm -r -- "$HOME/rehearse"
   ```

(undo-env-put-back)=

## 3. Put the old lines back

1. Keep a copy of the broken file for later: `cp -p <file> <file>.bad-<date>`. It holds secrets too; delete it once
   you're done.
2. Either edit only the changed keys back to their old values, or copy the whole old file over the current one with
   `cp -p`, then check its mode: `chmod 600` for a `secrets.env`
   ([Host layout](../reference/host-layout.md), "Permissions").
3. Keys that only `stack.ps1` reads belong in the same file: `STACK_COMPOSE_OVERLAYS`, `STACK_PROFILES`,
   `STACK_HEALTH_EXEC_SERVICE`. Comment a line out with `#` to go back to the default.
4. Check the live files:

   ```bash
   stack.ps1 <stack> config
   ```

(undo-env-recreate)=

## 4. Recreate

`up` recreates only the containers whose settings changed; `restart` recreates all of them and first saves their
console logs to `Logs/<stack>/`. Run `restart` instead of `up` if you need the bad run's logs kept.

From the dev box:

```powershell
stack.ps1 <stack> up -Target <target>
```

For a `host.env` change, do the same for each stack you found in step 1. A recreated container drops its open
connections: Viking users of that service see a short error and retry
([Plan a maintenance window](plan-a-maintenance-window.md)).

(undo-env-check)=

## 5. Check

1. Run `up` again. Every container line now says `Running`, none `Recreate`: the containers match the files.
2. The health check and the container list:

   ```powershell
   stack.ps1 <stack> status -Target <target>
   ```

3. The host's settings: `stack.ps1 doctor -Target <target>`; no `[FAIL]` for the stack
   ([Read stack.ps1 doctor output line by line](read-stack-doctor-output-line-by-line.md)).
4. On `viking-identity`, `viking-annotation` and `viking-corrections` the whole run env is the container's
   environment. Check one non-secret key you put back:

   ```powershell
   stack.ps1 <stack> exec -Target <target> -Service <service> -- printenv <KEY>
   ```

5. Do what failed before (a sign-in, opening a volume in Viking, a segmentation request), from where users are.
6. Delete the `.bad-<date>` copy and any scratch layout.

(undo-env-troubleshooting)=

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `<file> line <n>: Unclosed double quote in the value of <key>` (or `single quote`) on every action | A value opened with `"` or `'` and not closed. | Close the quote on that line. |
| `[<stack>] <KEY> is empty or a placeholder (Run/<stack>/<stack>.run.env, its secrets/secrets.env, or host.env)`, then `Stack <stack> is not configured. Fix the items above (stack.ps1 doctor lists everything).` | A required key is empty, missing, or still `REPLACE_...`. | Put its value back; `stack.ps1 secrets new <stack>` fills only empty or placeholder secrets, never SQL passwords ([Accounts and tokens](accounts-and-tokens.md)). |
| `STACK_COMPOSE_OVERLAYS names a missing file: <path>` | A typo, or the overlay isn't in this host's connectomes-deploy checkout. | Fix the path, or comment the line out. |
| `error while interpolating ...: required variable <KEY> is missing a value: ...` | An overlay or compose file needs a key the files don't set. | Set it, or remove the overlay that needs it. |
| `<file> line <n>: <key> contains $; compose interpolates it unless the value is in single quotes.`, or compose's `The "<name>" variable is not set. Defaulting to a blank string.` | A value in the run env contains `$name`; compose reads it as a variable on `env_file:` stacks, so the container gets a shortened value. | Put the value in single quotes: `KEY='ab$cd'`. |
| `up` says `Running` for every container but the old value is still in use | The value is in a file this container doesn't read, or the stack reads it at start only from a file you didn't change. | Check which file the key belongs in ([How stack.ps1 builds a stack's compose command](../explanation/how-stack-ps1-builds-a-stacks-compose-command.md#compose-cmd-settings)); then `restart`. |
| A container from a profile you turned off still runs | Compose acts only on services whose profile is on, for `up` and `down`. | `stack.ps1 <stack> down -Profile <profile> -Target <target>`, then `up`. The whole stack stops briefly. |
| A value set in your shell is used, or a test value comes back | A key only in your shell still reaches compose when a compose file names it. | Open a fresh shell and run `up` again. |
| `up` recreated a container you didn't expect | Its settings changed too: a `host.env` key it reads, or a `STACK_*` key on an `env_file:` stack. | Expected. Compare the files again (step 1). |
| `nornir-build` or another script stack still has the old value | Script stacks take their settings when the container is created; `up` leaves a running one alone. | `stack.ps1 nornir-build rebuild -Target <target>` once no build runs ([Run the build appliance](run-the-build-appliance.md)). |
