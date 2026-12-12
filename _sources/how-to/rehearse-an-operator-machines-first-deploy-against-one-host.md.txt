---
page-kind: how-to
sources:
  - "connectomes-deploy:stack.ps1 at 626ce0f (-WhatIf and -Confirm refused before anything runs; Invoke-OnTargets: '==== <key> (<Ssh>) ====', Sync-TargetRepos before every forwarded command, -Images ghcr runs pull first only for up, rebuild and restart, -Images load needs local images; config runs Assert-StackReady, config -Render and env do not; Hide-ComposeSecrets; Show-StackSecrets)"
  - "connectomes-deploy:lib/StackLib.ps1 at ec3887d (Get-RemotePwshCommand; Invoke-Ssh prints the ssh line in grey before it runs)"
  - "Rehearsal 2026-12-07 on the dev box: a scratch operator layout under D:/nornir-test-output (Initialize-DockerHost.ps1 -Role operator -Root, NORNIR_DOCKER_USER_ROOT set for the process only) with a targets file of unresolvable .invalid names: stack.ps1 targets, doctor, and '<stack> up -Target web -WhatIf', which printed ssh ... '& '/srv/docker/stack.ps1' 'viking-proxy' 'up' '-WhatIf'' and stopped only at DNS. No host was contacted."
---

# Rehearse an operator machine's first deploy against one host

Before the first `up` from a new {term}`operator machine`, run every read-only check against one host, so you know which
login, folder, settings and images that `up` will use.

`stack.ps1` has no dry run: it refuses `-WhatIf` and `-Confirm` before anything runs. The steps below use the
commands that only read.

Before you start: the machine is set up ([Set up a new operator machine](set-up-a-new-operator-machine.md)), its
{term}`targets file` is filled in ([Set up the operator machine's targets file](set-up-the-operator-machines-targets-file.md)),
and your key is on the host ([Add or remove an operator's SSH key on every host](add-or-remove-an-operators-ssh-key-on-every-host.md)).

Placeholders: `<host>` is the target key (choose a host whose stack can take a short restart, not the IIS host), and
`<stack>` the stack you will deploy. Every command runs on the operator machine in PowerShell 7. Don't add `-Sync` to
any of them: it fast-forwards the host's checkouts before the command runs, whatever the command is.

## 1. Check this machine

```powershell
stack.ps1 doctor
stack.ps1 targets
```

`doctor` ends with `[OK  ] targets: <your target keys>` and `All checks passed.`. In the `targets` row for
`<host>`, `Ssh`, `Os` and `Root` are the values you read from the host, and `Stacks` includes `<stack>`.

## 2. Check the host and see the command it runs

```powershell
stack.ps1 doctor -Target <host>
```

Read the first two lines before the rest:

1. `==== <host> (<login>) ====`: the login every `-Target <host>` command uses.
2. A grey line starting `ssh -o ConnectTimeout=15 <login> pwsh -NoLogo -NoProfile -Command` (your entry's `SshOptions`
   come before `-o`; an IIS host shows `-File` instead of `-Command`), followed by `<Root>/stack.ps1` and `doctor` in
   quotes: the exact command the host runs. Every later command prints the same line with its own arguments, `up`
   included, before it runs.

Then the host's own checks: `[INFO] layout root:` equals `Root`, and the `[<stack>]` line says
`configuration complete`. Any `[FAIL]`: [Read stack.ps1 doctor output line by line](read-stack-doctor-output-line-by-line.md).

## 3. Check the stack's secrets and settings by name

```powershell
stack.ps1 secrets list <stack> -Target <host>
stack.ps1 <stack> config -Target <host>
```

`secrets list` prints each key with `set`, `empty`, `placeholder` or `missing`, never a value. `config` prints
nothing after the grey lines when every required key and file is there; a red list ending in
`Stack <stack> is not configured.` names what `up` would stop on. Which file sets a key:
[Find where a stack's setting or secret is set](find-where-a-stacks-setting-or-secret-is-set.md).

## 4. Read the rendered configuration

`config -Render` prints the merged compose configuration `up` applies, with secret variables shown as `<set>`,
`<empty>` or `<placeholder>`. It still names hosts, addresses and paths, so write it to a redacted file, never to a
chat: the command is in [Redact stack output before you share it](find-where-a-stacks-setting-or-secret-is-set.md#redact-stack-output-before-you-share-it)
(the `config -Render -Target <host>` line).

Read in `redacted.txt`, for each service:

| Field | Look for |
|---|---|
| `image` | The image and tag you expect; a release pin, not a tag you don't know. |
| `environment` | No `<empty>` or `<placeholder>` for a key the service needs. |
| `volumes` | Sources under the host's `Root` (`<path>` after redaction; check the unredacted paths on screen). |
| `ports` | Only the ports in [Ports and remote access](../reference/ports-and-remote-access.md). |
| Services | The ones you expect; a service from an inactive profile is not in the file. |

Then compare it with what runs now:

```powershell
stack.ps1 <stack> env -Target <host>
```

## 5. Find what `up` would change

Follow [Check what stack.ps1 up would change on a host](check-what-stack-ps1-up-would-change-on-a-host.md):
section 1 for the commits `-Sync` brings to every checkout in the entry's `Repos` (not only the stack's), section 3
for images, section 4 for containers `up` would remove, and section 5 to choose between `up`, `rebuild` and
`restart`.

## 6. Before the real `up`

Read the whole command before you press Enter:

| Part | What it does on the host |
|---|---|
| `-Target <host>` | Without it, the command runs on this machine, which runs no stacks. |
| `-Sync` | `git pull --ff-only` in every `Repos` checkout first. Stops if your local checkout of one of them is not pushed. |
| `-Images` | `build` (the default) builds missing images on the host. `ghcr` pulls first. `load` sends images from this machine and needs Docker here. |
| `-WhatIf`, `-Confirm` | Not `stack.ps1` options: it stops with "stack.ps1 has no -WhatIf: nothing was run." Leave them out. |

Then, at a time the stack's users can lose a few seconds ([Plan a maintenance window](plan-a-maintenance-window.md)
for anything longer):

```powershell
stack.ps1 <stack> up -Target <host> -Sync
stack.ps1 <stack> status -Target <host>
stack.ps1 doctor -Target <host>
```

The grey `ssh` line names the login and `Root` from step 2. Compose prints `Running` for each container it left
alone and `Recreated` or `Started` for the ones it changed.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Unknown target '<host>'. Known: ...` | The key is not in this machine's `targets.psd1`. | [Set up the operator machine's targets file](set-up-the-operator-machines-targets-file.md). |
| `ssh: Could not resolve hostname <name>: ...`, then `WARNING: [<host>] exit 255 (ssh failed: check the name, port, host key and your key; try: ssh <login> true)` | `Ssh` names a host this machine can't resolve. | The same page, troubleshooting. |
| `WARNING: [<host>] exit 127 (pwsh not found on the target: install PowerShell 7 there)` | The host has no `pwsh` for a non-interactive login. | Install PowerShell 7 on the host. |
| `Permission denied (publickey).` | Your key is not on the host, or not in your SSH agent. | [Add or remove an operator's SSH key on every host](add-or-remove-an-operators-ssh-key-on-every-host.md). |
| `Stack <stack> is not configured. Fix the items above (stack.ps1 doctor lists everything).` | A required key or secret file is missing on the host. | The red lines above it name each one. |
| `-Root and -Target together: -Root is a layout on this machine, but -Target runs on the target with its own Root (targets.psd1). Drop one.` | `-Root` names a layout on this machine. | Drop `-Root`. |
| `<KEY> (<path>) branch '<branch>' is not pushed (HEAD != upstream). Push before -Sync.` | A local checkout named in this machine's `host.env` has unpushed commits. | Push them. |
