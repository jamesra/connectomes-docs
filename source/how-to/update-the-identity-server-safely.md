---
page-kind: how-to
sources:
  - Viking:Servers/IdentityServer/docker-compose-all.yml
  - Viking:Servers/IdentityServer.Dockerfile
  - Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs
  - Viking:Servers/IdentityServer/Identity.Configuration/SigningKeyRecovery.cs
  - Viking:Servers/IdentityServer/scripts/wait-for-sql.sh
  - Viking:Servers/Identity.DataContext/Startup.cs
  - Viking:Servers/Identity.DataContext/Migrations/20261116221121_RemoveConnectomes.cs
  - Viking:deploy/stacks.psd1
  - Viking:.cursor/skills/deploy-identity-server/SKILL.md
  - connectomes-deploy:stack.ps1
---

# Update the Identity server safely

Roll a new Identity build out to the web host so that, if it goes wrong, accounts, groups and volume grants can be
put back exactly as they were.

Identity holds who may open, annotate and review each volume. It changes its own database schema when its container
starts, and some of those changes delete rows. Rolling the image back does not undo them; only restoring the
databases does. So every Identity update starts with a backup. Commands run on the dev box unless a step says "on
the host" or "in SQL".

## What changes the databases

At start, Identity applies every Entity Framework migration the database does not have yet, to two databases:

| Database (run env key) | Migrations in Viking |
|---|---|
| `SQL_SERVER_IDENTITY_DB`: accounts, groups, volumes, grants | `Servers/Identity.DataContext/Migrations` |
| `SQL_SERVER_GRANTS_DB`: tokens and signing keys | `Servers/IdentityServer/IdentityServerStandalone/Data/Migrations` |

A migration's `Down` step restores the schema, not deleted rows. For example `RemoveConnectomes` deletes every
grant and group assignment on a connectome; going back needs the backup.

## 1. See whether this update migrates

1. Note the commit the running image was built from ([Roll back an image, step 1](roll-back-an-image.md)). Call it
   `<old>`; the commit you will deploy is `<new>`.
2. In your Viking checkout, list the new migrations:

   ```bash
   git log --oneline <old>..<new> -- Servers/Identity.DataContext/Migrations Servers/IdentityServer/IdentityServerStandalone/Data/Migrations
   ```

   No output: the schema does not change, and a rollback is only the image (step 6, first case). Otherwise, read
   each new migration's summary comment to see what it deletes.
3. In SQL (you, or the SQL Server owner), record what each of the two databases has applied:

   ```sql
   SELECT MigrationId FROM __EFMigrationsHistory ORDER BY MigrationId;
   ```

## 2. Back up

Take all of these from the same moment, right before the update:

1. Copy-only backups of the Identity, grants and config databases
   ([Back up the server data, databases](back-up-the-server-data.md)).
2. On the web host, the data-protection keys and run envs:

   ```bash
   sudo tar -czf ~/viking-identity-$(date +%F).tgz -C /srv/docker Run/viking-identity Run/_host Data/viking-identity/DataProtectionKeys
   ```

   The keys unlock the signing keys in the grants database; a grants backup without them signs everyone out. The
   archive holds secrets: move it off the host to encrypted storage.

## 3. Check the settings

The new code may expect a setting or client secret the host does not have yet:

```powershell
stack.ps1 viking-identity config -Target web
stack.ps1 doctor -Target web
```

`config` checks the required values and secret files, then the merged compose settings, without starting anything. A
new shared client secret is generated with `stack.ps1 secrets new viking-identity <KEY>`
([Accounts and tokens](accounts-and-tokens.md)).

## 4. Deploy

Identity is built on the web host from its Viking checkout:

```powershell
stack.ps1 viking-identity rebuild -Target web -Sync
```

`-Sync` moves the host's checkout to the pushed commit. The `appsettings` files are mounted from that checkout, not
baked into the image, so the settings change with the code.

The container waits up to 15 minutes for SQL Server (`SQL_WAIT_TIMEOUT_SECONDS`, default 900), then migrates and
starts. Users cannot sign in until it is healthy.

## 5. Check it

1. Follow the log until the three apps run:

   ```powershell
   stack.ps1 viking-identity logs -Target web -Tail 300
   ```

   Expect `SQL Server is ready at <host>:<port>`. There must be no `Deleting IdentityServer signing key`: that
   means the data-protection keys did not match the grants database, and every user must sign in again.
2. `stack.ps1 viking-identity status -Target web`: the health URL (`/.well-known/openid-configuration`) answers
   below 500.
3. Sign in at `https://<identity host>/manage/` and open **My Access**; then open a volume in Viking
   ([Check the services each day, step 4](check-the-services-each-day.md)).
4. In SQL, run the step 1 query again. The new migrations from step 1 are now listed.

## 6. Roll back

Choose by what step 5.4 showed.

**No new migration applied** (the `__EFMigrationsHistory` lists are unchanged): roll back the image only.
Revert the bad commit in Viking, push, and `stack.ps1 viking-identity rebuild -Target web -Sync`. Re-tagging the old
image alone ([Roll back an image, step 3](roll-back-an-image.md)) leaves the new `appsettings` files in place, so
use it only when the update did not change them.

**A migration ran:** the old code may not run on the new schema.

1. Stop Identity, so nothing writes to the databases:

   ```powershell
   stack.ps1 viking-identity down -Target web
   ```

2. Have the SQL Server owner restore the Identity and grants databases (and config) from step 2.
3. On the host, put back the keys from the same archive:

   ```bash
   sudo tar -xzf ~/viking-identity-<date>.tgz -C /srv/docker Data/viking-identity/DataProtectionKeys
   ```

4. Revert the commit in Viking, push, and rebuild: `stack.ps1 viking-identity rebuild -Target web -Sync`.
5. Check as in step 5. Accounts or grants made between the backup and the rollback are lost; ask their owners to
   redo them.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `ERROR: Timed out after <n>s waiting for SQL Server at <host>:<port>` | SQL Server is down or unreachable from the web host. | Fix SQL Server or the firewall, then `stack.ps1 viking-identity restart -Target web`. |
| `Deleting IdentityServer signing key <kid> because its data-protection key is not in the key ring.` | `DataProtectionKeys` and the grants database are from different times, or the keys folder was lost. | Restore both from the same backup (step 6), or accept that users sign in again. |
| `Invalid column name '<column>'` in the log after a rollback | Old code on a migrated schema. | Restore the databases (step 6, second case). |
| Health stays `starting` for minutes | Normal while it waits for SQL Server; the health check allows 16 minutes. | Read the log for the wait lines. |
| `[viking-identity] <KEY> is empty or a placeholder (...)`, then `Stack viking-identity is not configured.` | The run env lacks a required value. | Add it to `Run/viking-identity/viking-identity.run.env` ([Accounts and tokens](accounts-and-tokens.md)). |
