---
page-kind: how-to
sources:
  - Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs
  - Viking:Servers/IdentityServer/docker-compose-all.yml
  - Viking:Servers/IdentityServer/docker-compose.yml
  - Viking:Servers/IdentityServer.Dockerfile
  - Viking:deploy/stacks.psd1
  - Viking:deploy/examples/example.viking-identity.run.env
  - Viking:.gitignore
---

# Set up and check the Duende licence key

Put the Duende IdentityServer licence key where the sign-in server reads it, and confirm from the log which file it
loaded.

Identity is built on Duende IdentityServer, which needs a licence in production. Without one it runs in trial mode:
it logs a warning at start, an error after 500 requests, and Duende says a later version will stop serving until a
restart. Sign-in still works today, so a missing key is easy to miss; the log is the only place it shows.

```{warning}
The key is a secret. Never print it (`cat`, `Get-Content`, `docker exec ... cat`), paste it into chat or a log, or
commit it. Every step below checks that the file exists and is not empty, never what it holds.
```

## Which file the server reads

From Viking `dev` commit `82c4f38b`, the sign-in server (`IdentityServerStandalone`) reads the key once, at start:

1. the file named by `DUENDE_KEY_PATH`, if that file exists inside the container (or on the machine, outside Docker);
2. otherwise `/app/Duende_License.key`, where every compose file mounts the key.

In Docker, `DUENDE_KEY_PATH` is the *host* path the compose file mounts from, so it does not exist inside the
container and the server falls through to `/app/Duende_License.key`. That is normal.

Builds before `82c4f38b` read the key only when `HOSTING_ENVIRONMENT` was `Local`, so every Docker deploy ran in
trial mode, whatever file was mounted. Those need a rebuild (step 4).

Where each deploy expects the file on the host:

| Deploy | Host file | Overridden by |
|---|---|---|
| `viking-identity` stack (`stack.ps1`) | `<root>/Run/viking-identity/secrets/Duende_License.key` | `DUENDE_KEY_PATH` in `viking-identity.run.env` |
| Working Identity on the workstation (legacy compose) | `D:\Docker\mounted-configs\IdentityServer\Duende_License.key` | `DUENDE_KEY_PATH` in the shell that runs `docker-compose` ([Update the Identity server safely](update-the-identity-server-safely.md), step 4) |
| Run outside Docker (debugging) | The file `DUENDE_KEY_PATH` names | |

Only the sign-in process uses the key; the WebApi and the management site in the same container don't.

## 1. Get the key

Download it from your account at duendesoftware.com ([Accounts and tokens](accounts-and-tokens.md), step 6). Save
it straight to the host file in the table above, not to a checkout or your Downloads folder.

## 2. Check the file is in place and stays out of git

On the host, in PowerShell 7 (stack host shown; use the workstation path for the working Identity):

% check: skip needs the Identity host's secrets folder
```powershell
$root = '/srv/docker'   # the host's root: /srv/docker on Ubuntu, D:\Docker on Windows
$key = "$root/Run/viking-identity/secrets/Duende_License.key"
(Get-Item $key).Length -gt 0
```

`True` means the file is there and not empty. The Viking repo ignores every `*.key` file, so a copy left in a
checkout is not staged by accident; check anyway that no key is tracked:

```powershell
git -C D:\src\git\Viking ls-files '*Duende*' '*.key'
```

Normal: no output.

## 3. Check the container sees the file

The stack: `stack.ps1` refuses to start `viking-identity` when the file is missing (`missing secret file
.../Run/viking-identity/secrets/Duende_License.key`). On the working Identity:

% check: skip runs on the workstation that hosts Identity
```powershell
docker exec identityserver-identity-all-services-1 sh -c 'test -s /app/Duende_License.key && echo present || echo missing-or-empty'
```

`present` is normal. `missing-or-empty` means the mount points at a missing host file: Docker then mounts an empty
folder or file in its place. The older single-service `docker-compose.yml` mounts `/dev/null` when
`DUENDE_KEY_PATH` is unset, which gives an empty file and trial mode.

## 4. Deploy a build that loads it

The key is read only at start, so after putting a new or renewed key in place, restart the container. If the build
predates `82c4f38b`, rebuild first:

- stack: [Deploy and update stacks](deploy-and-update-stacks.md);
- working Identity: [Update the Identity server safely](update-the-identity-server-safely.md).

To see which commit an image was built from:

% check: skip runs on the workstation that hosts Identity
```powershell
docker inspect identityserver-identity-all-services-1 --format '{{index .Config.Labels "org.opencontainers.image.revision"}}'
```

An empty answer means the image was built without `SOURCE_REVISION`; use the log check in step 5 instead.

## 5. Confirm which key was loaded

Read the start-up lines of the sign-in process (prefix `[IS]`):

% check: skip runs on the workstation that hosts Identity
```powershell
docker logs identityserver-identity-all-services-1 2>&1 | Select-String 'Duende license|license key|trial'
```

On a stack host: `stack.ps1 viking-identity logs -Target <host> -Tail 2000`, and look for the same words.

| Line | Means |
|---|---|
| `Duende license key read from "/app/Duende_License.key"` | Licensed. The path says which file was used. |
| `Duende license key file "<path>" is empty` | That file exists but is empty; the server tries the next one. |
| `Failed to read the Duende license key from "<path>"` | The file exists but could not be read (permissions). |
| `No Duende license key found (DUENDE_KEY_PATH "<path>", "/app/Duende_License.key"); running in trial mode` | Neither file exists in the container: fix the mount (step 3). |
| `You do not have a valid license key for the Duende software. ...` (Duende's own warning) | Running unlicensed. With none of the lines above, the build predates `82c4f38b`: rebuild (step 4). |
| `You are using IdentityServer in trial mode and have exceeded the trial threshold of 500 requests ...` | Unlicensed and past the trial limit. Fix as above, then restart. |

The paths in the first four lines are file names only; the key itself is never logged.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| Key file in place, `test -s` says `present`, but Duende's "valid license key" warning and no `read from` line | Image built before `82c4f38b`. | Rebuild and redeploy (step 4). |
| `missing secret file .../Run/viking-identity/secrets/Duende_License.key` from `stack.ps1` | Key not copied to the host. | Step 1. |
| `running in trial mode` after renewing the licence | Old file replaced by an empty one, or the container not restarted. | Step 2, then restart the container. |

Related: [Upgrade Duende IdentityServer](upgrade-duende-identityserver.md) (a new Duende version can change what the
licence covers), [Rotate a secret](rotate-a-secret.md).
