---
page-kind: how-to
sources:
  - Viking:.cursor/skills/deploy-identity-server/SKILL.md
  - Viking:Servers/IdentityServer.Dockerfile
  - Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs
  - Viking:Servers/IdentityServer/IdentityServerStandalone/appsettings.Docker.json
  - Viking:Servers/IdentityServer/Identity.Configuration/SigningKeyRecovery.cs
  - Viking:Servers/IdentityServer/Identity.Configuration/SharedIdentityDataProtection.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Program.cs
  - "Workstation:D:/Docker/Builds/IdentityServer/docker-compose.legacy.yml (mounts, checked with docker inspect 2026-12-06)"
  - Viking:Servers/IdentityServer/scripts/wait-for-sql.sh
  - Viking:Servers/Identity.DataContext/Startup.cs
  - Viking:Servers/Identity.DataContext/Migrations/20261116221121_RemoveConnectomes.cs
  - Viking:Servers/IdentityServer/docker-compose-all.yml
  - Viking:deploy/stacks.psd1
  - connectomes-deploy:stack.ps1
---

# Update the Identity server safely

Roll a new Identity build out so that, if it goes wrong, accounts, groups and volume grants can be put back exactly
as they were.

Identity holds who may open, annotate and review each volume. It changes its own database schema when its container
starts, and some of those changes delete rows. Rolling the image back does not undo them; only restoring the
databases does. So every Identity update starts with a backup.

(which-identity)=
## Which Identity

The Identity that annotators sign in to is `identity.codepharm.net`. It runs in Docker Desktop on a Windows
workstation, built from that machine's Viking checkout (`D:\src\git\Viking`, branch `dev`) with the compose file and
env files in `D:\Docker\Builds\IdentityServer`:

| File or folder | Holds |
|---|---|
| `D:\Docker\Builds\IdentityServer\docker-compose.legacy.yml` | The service, its ports (5001 sign-in, 6001 WebApi, 4001 management site) and mounts |
| `D:\Docker\Builds\IdentityServer\.env.All`, `.env.All.Production`, `.env.All.Docker` | SQL login, ports, client secrets. Hold secrets: never print them. |
| `D:\src\git\Viking\Servers\IdentityServer\DataProtectionKeys` | The data-protection keys |
| `D:\src\git\Viking\Servers\IdentityServer\logs\` | Log files of the three apps |

The container is `identityserver-identity-all-services-1`, the image `identity-all-services:latest`. Leave the
`identity-certbot-renewer` container in the same project alone.

The `viking-identity` stack on the web host (`identity.connectomes.pitt.edu`) is a placeholder for network tests;
see the last section of this page.

Every command below runs on the workstation, in PowerShell 7, unless it says "in SQL".

## What changes the databases

At start, Identity applies every Entity Framework migration the database does not have yet, to two databases:

| Database (env key) | Migrations in Viking |
|---|---|
| `SQL_SERVER_IDENTITY_DB`: accounts, groups, volumes, grants | `Servers/Identity.DataContext/Migrations` |
| `SQL_SERVER_GRANTS_DB`: tokens and signing keys | `Servers/IdentityServer/IdentityServerStandalone/Data/Migrations` |

A migration's `Down` step restores the schema, not deleted rows. For example `RemoveConnectomes` deletes every
grant and group assignment on a connectome; going back needs the backup.

## 1. See whether this update migrates

1. Find the commit the running image was built from (`<old>`): its `org.opencontainers.image.revision` label.
   A trailing `-dirty` means `Servers` had uncommitted edits at the build.

   ```powershell
   docker image inspect identity-all-services:latest --format '{{index .Config.Labels "org.opencontainers.image.revision"}}'
   ```

   An image built before the label was set (before 2026-12-06) prints nothing. Use its build time:

   ```powershell
   docker image inspect identity-all-services:latest --format '{{.Created}}'
   git -C D:\src\git\Viking log -1 --format=%h --until=<that time> dev
   ```

2. The build uses the live checkout, including uncommitted files under `Servers`, so `<new>` is the checkout as it
   is now. Check that nobody else has uncommitted work there:

   ```powershell
   git -C D:\src\git\Viking status --short -- Servers
   ```

   Anything listed goes live with your update. Wait for its owner to commit it, or agree that it goes too.
3. List the new migrations:

   ```powershell
   git -C D:\src\git\Viking log --oneline <old>..HEAD -- Servers/Identity.DataContext/Migrations Servers/IdentityServer/IdentityServerStandalone/Data/Migrations
   ```

   No output (and no uncommitted migration in step 2): the schema does not change, and a rollback is only the image
   (step 6, first case). Otherwise, read each new migration's summary comment to see what it deletes.
4. In SQL (you, or the SQL Server owner), record what each of the two databases has applied:

   ```sql
   SELECT MigrationId FROM __EFMigrationsHistory ORDER BY MigrationId;
   ```

## 2. Back up

Take all of these from the same moment, right before the update:

1. Copy-only backups of the Identity and grants databases
   ([Back up the server data, databases](back-up-the-server-data.md)).
2. The files the container mounts from the workstation. They hold secrets: write both archives to encrypted
   storage, not a shared folder, and never print the files to check them.

   | What | Where | Why it matters |
   |---|---|---|
   | Data-protection keys | `D:\src\git\Viking\Servers\IdentityServer\DataProtectionKeys` | They unlock the signing keys in the grants database. A grants backup without them signs everyone out. |
   | TLS certificate | Docker volume `identityserver_identity-letsencrypt` (mounted at `/etc/letsencrypt`) | Identity wraps (encrypts) each data-protection key with the certificate it ran with when the key was made, so a key can be read only with that certificate's private key. Restored keys without their certificate are as good as lost. Take the whole volume: its `archive` folder keeps the earlier certificates and keys. |
   | `secrets.json` | `D:\Docker\mounted-configs\IdentityServer\secrets.json` | Read last by the management site, so it overrides the other settings: its client secret, the mail account that sends invitations and password resets, and the certificate paths. |
   | `Duende_License.key` | `D:\Docker\mounted-configs\IdentityServer\Duende_License.key` | The IdentityServer licence. Without it sign-in runs in trial mode ([Set up and check the Duende licence key](set-up-and-check-the-duende-licence-key.md)). |
   | Env files | `D:\Docker\Builds\IdentityServer\.env.All`, `.env.All.Production`, `.env.All.Docker` | SQL login, ports and client secrets. |

   % check: skip runs on the workstation that hosts Identity
   ```powershell
   $stamp = Get-Date -Format yyyyMMdd-HHmm
   $out = '<encrypted folder>'
   Compress-Archive -DestinationPath "$out\identity-$stamp.zip" -Path D:\src\git\Viking\Servers\IdentityServer\DataProtectionKeys, D:\Docker\Builds\IdentityServer\.env.All, D:\Docker\Builds\IdentityServer\.env.All.Production, D:\Docker\Builds\IdentityServer\.env.All.Docker, D:\Docker\mounted-configs\IdentityServer\secrets.json, D:\Docker\mounted-configs\IdentityServer\Duende_License.key
   docker run --rm --entrypoint tar -v identityserver_identity-letsencrypt:/le:ro -v "${out}:/out" identity-certbot-renewer:latest -czf "/out/identity-letsencrypt-$stamp.tgz" -C /le .
   ```

   The second command reads the certificate volume read-only in a throwaway container from the renewer's image; the
   running containers are not touched. Untested as written: reading the volume with that image's `tar` was checked
   (2026-12-06), writing the archive was not. Check that both files exist and are not empty:
   `Get-Item "$out\identity-$stamp.zip", "$out\identity-letsencrypt-$stamp.tgz" | Select-Object Name, Length`.
3. Keep the running image under a second name, so step 6 can go back to it:

   ```powershell
   docker tag identity-all-services:latest identity-all-services:before-$stamp
   ```

## 3. Check the settings

Every `${...}` name in `Servers/IdentityServer/IdentityServerStandalone/appsettings*.json` must have a line in
`D:\Docker\Builds\IdentityServer\.env.All.Docker` or `.env.All` (an empty value is fine); otherwise Identity throws at start on the
unresolved name. Compare the names only, never the values:

% check: skip runs on the workstation that hosts Identity
```powershell
$used = Select-String -Path D:\src\git\Viking\Servers\IdentityServer\IdentityServerStandalone\appsettings*.json -Pattern '\$\{(\w+)\}' -AllMatches | ForEach-Object { $_.Matches.Groups | Where-Object Name -eq 1 } | ForEach-Object Value | Sort-Object -Unique
$have = Select-String -Path D:\Docker\Builds\IdentityServer\.env.All, D:\Docker\Builds\IdentityServer\.env.All.Docker -Pattern '^(\w+)=' | ForEach-Object { $_.Matches[0].Groups[1].Value }
$used | Where-Object { $_ -notin $have }
```

Every name it prints needs a line. A new client secret gets its value as in
[Rotate a secret, step 2a](rotate-a-secret.md).

## 4. Deploy

`restart_omni.cmd` in the same folder does the same (it also sets `SOURCE_REVISION` and pulls the .NET base
images), but stays attached and blocks the shell, so run the steps detached. The same steps are in the
`deploy-identity-server` skill:

% check: skip runs on the workstation that hosts Identity
```powershell
$d = 'D:\Docker\Builds\IdentityServer'
$env:DUENDE_KEY_PATH = 'D:\Docker\mounted-configs\IdentityServer\Duende_License.key'
$env:IDENTITY_BUILD_CONTEXT = 'D:/src/git/Viking/Servers'
Set-Location D:\src\git\Viking\Servers
# The image's revision label: the Viking commit, "-dirty" when Servers has local edits.
$env:SOURCE_REVISION = (git rev-parse --short HEAD) + $(if (git status --porcelain -- .) { '-dirty' } else { '' })
$a = '-f', "$d\docker-compose.legacy.yml", '--env-file', "$d\.env.All", '--env-file', "$d\.env.All.Production", '--env-file', "$d\.env.All.Docker"
$log = "$d\_deploy-$(Get-Date -Format yyyyMMdd)-<topic>.log"
docker-compose @a build --pull *> $log
docker-compose @a up -d *>> $log
```

`--pull` fetches a fresh .NET base image, so security fixes arrive with the build. Stop after `build` if it
fails: the running container is untouched. `up -d` recreates only
`identityserver-identity-all-services-1`. The `appsettings` files are mounted from the checkout, not baked into
the image, so the settings change with the code.

The container waits up to 15 minutes for SQL Server (`SQL_WAIT_TIMEOUT_SECONDS`, default 900), then migrates and
starts. Users cannot sign in until it is up.

## 5. Check it

1. For about 30 seconds HTTPS fails (`The SSL connection could not be established`) and the health is `starting`;
   that is normal. Then:

   % check: skip runs on the workstation that hosts Identity
   ```powershell
   Invoke-WebRequest https://identity.codepharm.net:4001/ -UseBasicParsing
   docker logs --tail 50 identityserver-identity-all-services-1
   ```

   Expect `200`, and in the log `SQL Server is ready at <host>:<port>`, then `[MGMT]` requests and no exceptions.
   There must be no `Deleting IdentityServer signing key`: that means the data-protection keys did not match the
   grants database, and every user must sign in again.
2. Sign in at `https://identity.codepharm.net:4001/` and open **My Access**; then open a volume in Viking
   ([Check the services each day, step 4](check-the-services-each-day.md)).
3. In SQL, run the step 1 query again. The new migrations from step 1 are now listed.

## 6. Roll back

Choose by what step 5.3 showed. In both cases set `$d`, `$a` and the two `$env:` lines as in step 4 first.

**No new migration applied** (the `__EFMigrationsHistory` lists are unchanged): go back to the old image.

% check: skip runs on the workstation that hosts Identity
```powershell
docker tag identity-all-services:before-<stamp> identity-all-services:latest
docker-compose @a up -d --force-recreate --no-build
```

The `appsettings` files still come from the checkout. If the update changed them, revert the commit in Viking
instead and deploy again (step 4).

**A migration ran:** the old code may not run on the new schema.

1. Stop Identity, so nothing writes to the databases:

   ```powershell
   docker stop identityserver-identity-all-services-1
   ```

2. Have the SQL Server owner restore the Identity and grants databases from step 2.
3. Put back the data-protection keys from the same archive: replace
   `D:\src\git\Viking\Servers\IdentityServer\DataProtectionKeys` with the archive's `DataProtectionKeys` folder.
   Identity unwraps the keys only with the certificate it is running with now; it does not try the older ones in the
   volume's `archive` folder. If the certificate changed since the keys were written, users are signed out
   ([Moving the working Identity off the workstation](../explanation/moving-identity-off-the-workstation.md)).
   Restore it from the step 2 `.tgz` only if the volume was lost
   ([Recover the whole site, the workstation](recover-the-whole-site.md#the-workstation)).
4. Revert the commit in Viking, push, and deploy (step 4), or go back to the old image as in the first case.
5. Check as in step 5. Accounts or grants made between the backup and the rollback are lost; ask their owners to
   redo them.

When the update is good, remove the extra image name: `docker rmi identity-all-services:before-<stamp>`.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `ERROR: Timed out after <n>s waiting for SQL Server at <host>:<port>` | SQL Server is down or unreachable from the workstation. | Fix SQL Server or the network, then `docker restart identityserver-identity-all-services-1`. |
| `Deleting IdentityServer signing key <kid> because its data-protection key is not in the key ring.` | `DataProtectionKeys` and the grants database are from different times, or the keys folder was lost. | Restore both from the same backup (step 6), or accept that users sign in again. |
| `Invalid column name '<column>'` in the log after a rollback | Old code on a migrated schema. | Restore the databases (step 6, second case). |
| Identity throws at start on an unresolved `${VIKING_...}` name | A name in `appsettings*.json` has no line in `.env.All.Docker`. | Step 3, then `docker-compose @a up -d`. |
| `The SSL connection could not be established` for more than a minute | Identity is still waiting for SQL Server, or failed to start. | Read `docker logs --tail 200 identityserver-identity-all-services-1`. |
| Health stays `starting` for minutes | Normal while it waits for SQL Server; the health check allows 16 minutes. | Read the log for the wait lines. |

## The placeholder on the web host

The web host runs the same Identity image as the `viking-identity` stack, at `identity.connectomes.pitt.edu`. It is
used only to test the network path; nobody signs in to it for work. Update it from the dev box with
`stack.ps1 viking-identity rebuild -Target web -Sync` ([Deploy and update stacks](deploy-and-update-stacks.md)). Its
data-protection keys are in `/srv/docker/Data/viking-identity/DataProtectionKeys` and its settings in
`Run/viking-identity/viking-identity.run.env`; `stack.ps1 viking-identity config -Target web` checks them. Steps 1, 2
and 6 above apply to it too if it ever holds real accounts.
