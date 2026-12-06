---
page-kind: how-to
sources:
  - Viking:Documentation/source/deployment/sql.rst
  - Viking:Servers/IdentityServer/docker-compose-all.yml
  - Viking:Servers/IdentityServer/Identity.Configuration/SigningKeyRecovery.cs
  - Viking:Servers/GrpcSectionCorrectionService/docker-compose.yml
  - Viking:Servers/certbot/docker-compose.yml
  - Viking:deploy/stacks.psd1
  - Sam2Trainer:SegmentationServer/docker-compose.yml
  - Sam2Trainer:deploy/stacks.psd1
  - connectomes-deploy:Initialize-DockerHost.ps1
---

# Back up the server data

Know what must be copied off the server hosts so annotations, accounts and settings survive a lost disk or a bad
upgrade, and how to put them back.

There are **no automated backups** of the databases or the host folders yet. Until there are, take the copies below
by hand: on a schedule, and always before an upgrade or a move.

## What to keep

The annotations are the irreplaceable part: years of tracing that no rebuild can recreate. Everything else can be
rebuilt or re-issued, but some of it only with work.

| What | Where | Why |
|---|---|---|
| Annotation databases, one per volume | External SQL Server | Every structure, location and link annotators made. |
| Identity databases (`SQL_SERVER_IDENTITY_DB`, `SQL_SERVER_CONFIG_DB`, `SQL_SERVER_GRANTS_DB`) | External SQL Server | Accounts, groups, grants, volumes, clients and signing keys. |
| Identity data-protection keys | `<root>/Data/viking-identity/DataProtectionKeys` on the web host | Unlock the signing keys stored in the grants database. Keep them with that database's backup. |
| Settings and secrets | `<root>/Run/` on every host | `host.env`, every run env, client secrets, licence keys, `models.json`. Holds secrets: store the copy encrypted. |
| Segmentation models | `<root>/Data/viking-segmentation/models` (or `SEGMENTATION_MODEL_HOST`) on the compute host | Weights and their `<stem>.model.json`, unless you can fetch them again from where they were trained. |
| Volume images and build | The volume folders on the NAS | Nornir's output. Volume backups go to the NAS ([Host layout](../reference/host-layout.md)). |

Not needed: `Certs/` (issue again with `stack.ps1 certs letsencrypt` or `certs manual`), `Logs/`, `Work/`, every
`cache` folder under `Data/`, and `Data/viking-corrections/corrections` (the correction service rebuilds it from the
annotations).

`<root>` is `/srv/docker` on Ubuntu and `D:\Docker` on Windows.

## Back up the databases

The databases live on an external SQL Server, so this is done there, by whoever runs that server. For each database
(`<db>`), a full copy-only backup that does not disturb the server's own backup chain:

```sql
BACKUP DATABASE [<db>] TO DISK = N'<backup folder>\<db>.bak'
  WITH COPY_ONLY, CHECKSUM, INIT, STATS = 10;
RESTORE VERIFYONLY FROM DISK = N'<backup folder>\<db>.bak' WITH CHECKSUM;
```

Copy the `.bak` files off the SQL host.

## Back up the host folders

On the web host (Ubuntu), with the stacks running:

```bash
sudo tar -czf ~/viking-web-$(date +%F).tgz -C /srv/docker Run Data/viking-identity/DataProtectionKeys
```

On the compute host:

```bash
sudo tar -czf ~/viking-compute-$(date +%F).tgz -C /srv/docker Run Data/viking-segmentation/models
```

Move each archive off the host to encrypted storage; it holds secrets.

## Restore

1. Rebuild the host ([Set up the server hosts](set-up-server-hosts.md)) up to, but not including, starting
   the first stack.
2. Unpack the archive into the layout root:

   ```bash
   sudo tar -xzf viking-web-<date>.tgz -C /srv/docker
   ```

3. Have the SQL Server owner restore the databases (`RESTORE DATABASE ... FROM DISK = ...`) under the same names, or
   change the names in the run envs.
4. Issue or push the certificate, then start the stacks
   ([Deploy and update stacks](deploy-and-update-stacks.md)).
5. Check: `stack.ps1 doctor -Target all`, then sign in to the management site and open a volume in Viking.

Restore the Identity databases and `DataProtectionKeys` from the same point in time. With the grants database but
without its data-protection keys, Identity cannot unlock its stored signing keys: at start it deletes them and makes
new ones, so every user and service must sign in again. Accounts and grants are not lost.

## Upgrades

Back up first. Schema upgrades of the annotation databases (the `DBVersion` steps of Viking's
`CreateUpdateDatabase.sql`) are applied by the database owner, never by operators. Identity migrates its own
databases when its container starts, so an Identity image update needs the backup above before
`stack.ps1 viking-identity pull` or `rebuild`.
