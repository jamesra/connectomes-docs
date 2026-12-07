---
page-kind: how-to
sources:
  - "connectomes-deploy:Initialize-DockerHost.ps1 at fe8edf3 (-Root, -Role dev preset nornir-dashboard, -WithTargets copies example.targets.psd1, -SetUserEnv on Windows and in ~/.profile with the stack alias on Linux, -SkipDoctor; default root D:\\Docker or /srv/docker; never overwrites a file). Rehearsed with -Root on a scratch folder."
  - "connectomes-deploy:stack.ps1 at fe8edf3 (remote dispatch runs before the local stack list is read; Invoke-OnTargets, Sync-TargetRepos checks only local checkouts named in host.env, Send-ImagesToTarget needs local images and Docker; certs push -From relays the key through a temporary folder it removes; secrets copy -From <target> -To <target> passes the value through memory; Get-HostStackKeys message; Invoke-Doctor checks the local machine as a host; the -Root and -Target refusal)"
  - "connectomes-deploy:lib/StackLib.ps1 at fe8edf3 (Get-DockerHostLayout, Import-DockerTargets, Get-RemotePwshCommand, Invoke-Ssh)"
  - "connectomes-deploy:host/example.targets.psd1 and host/example.host.secrets.env at fe8edf3"
  - "connectomes-deploy:README.md at fe8edf3 (scripts/ on PATH)"
  - "Written from the code at the commit above. No host, target file, container or account was changed for this page."
---

# Set up a new operator machine

Make a Windows or Linux machine that deploys the stacks to the hosts with `stack.ps1 -Target` but runs no service
itself and holds no host secrets.

An operator machine replaces the [dev box](../reference/host-layout.md#dev-box) as the place you deploy from, or
adds a second one (a laptop, a second operator). Everything it does goes over SSH to the hosts; each host keeps its
own settings, secrets, certificate and registry login. A machine that also runs services is a host: set it up with
[Set up the server hosts](set-up-server-hosts.md) instead.

Placeholders: `<host>` is a target key in `targets.psd1` (for example `web`), `<root>` this machine's layout root.

## What it holds, and what it must not

| Holds | Must not hold |
|---|---|
| A connectomes-deploy checkout | A copy of any host's `Run/_host/secrets/secrets.env` values or `Run/<stack>/secrets/` |
| `<root>/Run/_host/targets.psd1` (names and paths, no secrets) | The certificate's private key (`<root>/Certs/` stays empty) |
| Your own SSH private key, with a passphrase | Someone else's key, or a key without a passphrase |
| Optional: Viking, Nornir and Sam2Trainer checkouts you change code in | Host archives, database backups, Identity's data-protection keys |
| Optional: a GitHub token, only if this machine publishes images | A host's GitHub token |

If the machine is lost, delete its key's line from the deploy account's `~/.ssh/authorized_keys` on every Linux host,
and from `administrators_authorized_keys` on the IIS host, the same day.

The Windows commands below use the default root `D:\Docker`; use your own `<root>` if you chose another.

## 1. Install the tools

- **Windows:** PowerShell 7, Git for Windows. The OpenSSH client is part of Windows.
- **Linux:** `pwsh` (PowerShell 7), `git`, `openssh-client`.

Docker is not needed. Only `-Images load` (send images that exist on this machine) and building images locally use
it; with `-Images build` (the default) or `-Images ghcr` each host builds or pulls its own.

## 2. Clone connectomes-deploy

Windows:

```powershell
git clone https://github.com/jamesra/connectomes-deploy.git D:\src\git\connectomes-deploy
```

Linux:

```bash
git clone https://github.com/jamesra/connectomes-deploy.git ~/src/connectomes-deploy
```

The other checkouts are optional. `-Sync` fast-forwards the hosts' checkouts either way. When this machine has a
checkout of the same repository (named in its `host.env`), `-Sync` first refuses if your local branch is not pushed,
which stops you deploying work that only exists here. Clone Viking, Nornir or Sam2Trainer only if you change code
on this machine.

## 3. Create the layout and the targets file

Windows (with no `D:` drive, add `-Root C:\Docker`):

```powershell
D:\src\git\connectomes-deploy\Initialize-DockerHost.ps1 -WithTargets -SetUserEnv -SkipDoctor
```

Linux (a folder in your home, so no `sudo` is needed):

```bash
pwsh ~/src/connectomes-deploy/Initialize-DockerHost.ps1 -Root ~/docker -WithTargets -SetUserEnv -SkipDoctor
```

It prints `copied ... targets.psd1 (edit it)` and the files it made. `-SkipDoctor` leaves out the local check, which
would fail here (step 6).

Then open `<root>/Run/_host/host.env` and empty the stack list, so this machine runs nothing:

```text
NORNIR_DOCKER_HOST_STACKS=
```

A `stack.ps1 all ...` command that forgets `-Target` now stops with
`NORNIR_DOCKER_HOST_STACKS is empty in <path>; list the stacks this host runs (comma separated).` instead of starting
stacks here. A single-stack command without `-Target` still tries to run on this machine, and fails only because
Docker or the stack's checkout is missing here; check every command for `-Target` before you press Enter. The `Run/nornir-dashboard/` folder the default preset made holds only a template; leave it.

Log out and back in (Windows: open a new PowerShell). On Linux, `stack` is now an alias for `<root>/stack.ps1`. On
Windows, run `<root>\stack.ps1`, or put `<root>` on your `PATH` so `stack.ps1` works from any folder as the other
pages write it.

## 4. Fill in the targets file

Replace the template's entries in `<root>/Run/_host/targets.psd1`:

- **From an operator who already deploys:** copy their `Run/_host/targets.psd1`. It holds names and paths only.
- **From scratch:** one entry per host, fields as in
  [Add a new host to the deployment](add-a-new-host-to-the-deployment.md), step 5.

## 5. Give your key to every host

1. Make your own key, with a passphrase, and load it into the SSH agent so `stack.ps1` doesn't prompt for each
   command: SSH access in [Ports and remote access](../reference/ports-and-remote-access.md).
2. Send the public key (`.pub`) to an operator who can already log in. They add it to the deploy account of each
   Linux host and to `administrators_authorized_keys` on the IIS host (same section). Never copy a private key
   between machines or people.

## 6. Check

```powershell
stack.ps1 targets
stack.ps1 doctor -Target all
stack.ps1 all status -Target all
```

- `targets` lists every host you will deploy to.
- `doctor -Target all` runs on each host with no password prompt. Its `[WARN]` lines are about the hosts:
  [Read stack.ps1 doctor output line by line](read-stack-doctor-output-line-by-line.md).
- `all status` shows each host's containers.

Don't run `stack.ps1 doctor` without `-Target` here: it checks this machine as a host and reports
`[FAIL] docker CLI not installed ...` and the empty stack list. Both are expected.

From here, deploy as in [Deploy and update stacks](deploy-and-update-stacks.md).

## 7. Keep it clean

- **Shared client secrets:** copy them host to host, never through a file here:

  ```powershell
  stack.ps1 secrets copy VIKING_SEGMENTATION_CLIENT_SECRET -From web -To compute
  ```

  `-From local` or `-To local` would read or write this machine's secrets file; don't use `local` here.
- **The certificate:** `stack.ps1 certs push -From web` fetches it into a private temporary folder and removes it
  afterwards. Check that no copy stayed:

  ```powershell
  Get-ChildItem D:\Docker\Certs
  ```

  Nothing should be listed.
- **The secrets file** (`Run/_host/secrets/secrets.env`) should have no values. List the names of keys that have
  one, without the values:

  ```powershell
  Select-String -Path D:\Docker\Run\_host\secrets\secrets.env -Pattern '^\w+=.' | ForEach-Object { ($_.Line -split '=')[0] }
  ```

  It prints nothing on a clean operator machine; `GITHUB_TOKEN` only if this machine publishes images.
- **Publishing images** from this machine needs Docker and a token with `write:packages`:
  [Release Nornir images](release-nornir-images.md) and
  [Publish and pin a release image set](publish-and-pin-a-release-image-set.md). The hosts' own pull tokens are on
  [Check and renew the hosts' registry tokens](check-and-renew-the-hosts-registry-tokens.md).

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `No targets file at <path>` (from `stack.ps1 targets`) | No `targets.psd1` in this layout, or `NORNIR_DOCKER_USER_ROOT` points at another root. | Step 3, then step 4; open a new shell after `-SetUserEnv`. |
| `No targets defined. Copy host/example.targets.psd1 to <path>.` | The same, from a command with `-Target`. | Step 4. |
| `Unknown target '<host>'. Known: ...` | No entry with that key. | Use a key from the list, or add the entry (step 4). |
| `NORNIR_DOCKER_HOST_STACKS is empty in <path>; list the stacks this host runs (comma separated).` | An `all` command had no `-Target`, so it ran against this machine. | Add `-Target <host>`. |
| `Permission denied (publickey)` | Your key is not on that host, or not loaded in the SSH agent. | Step 5. |
| `<KEY> (<path>) branch '<branch>' is not pushed (HEAD != upstream). Push before -Sync.` | A local checkout named in this machine's `host.env` has commits that aren't pushed. | Push them, or drop `-Sync`. |
| `Image <image> not present locally; skipping` | `-Images load` on a machine without the image (or without Docker). | Use `-Images ghcr` or the default `build`. |
| `-Root and -Target together: ...` | `-Root` names a layout on this machine; the target uses its own. | Drop `-Root`. |
| `Not found: <path> (set DEPLOY_REPO_ROOT_HOST in Run/_host/host.env)` | The connectomes-deploy checkout moved. | Fix `DEPLOY_REPO_ROOT_HOST` in `<root>/Run/_host/host.env`. |
