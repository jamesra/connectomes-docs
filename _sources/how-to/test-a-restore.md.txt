---
page-kind: how-to
sources:
  - connectomes-deploy:Initialize-DockerHost.ps1
  - connectomes-deploy:stack.ps1
  - connectomes-deploy:host/example.targets.psd1
  - Viking:deploy/examples/example.viking-identity.run.env
  - Viking:deploy/examples/example.viking-annotation.run.env
  - Viking:deploy/examples/example.viking-corrections.run.env
  - Viking:Servers/IdentityServer/docker-compose-all.yml
  - Viking:Servers/IdentityServer/Identity.Configuration/SigningKeyRecovery.cs
  - Viking:.cursor/skills/deploy-identity-server/SKILL.md
  - Viking:Servers/GrpcAnnotationService/docker-compose.yml
  - Viking:Servers/AnnotationDatabase/dbo/Tables/Structure.sql
  - Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql
  - Viking:Servers/AnnotationDatabase/dbo/Tables/LocationLink.sql
  - Viking:Servers/AnnotationDatabase/dbo/Tables/StructureLink.sql
---

# Test a restore

Prove that last night's backups can be restored, on a scratch host and a scratch SQL Server, without touching the
running services.

A backup nobody has restored is a hope, not a backup. The annotation databases hold every structure, synapse and
gap junction annotators traced; this test shows they come back complete. What to back up and the restore itself:
[Back up the server data](back-up-the-server-data.md).

```{important}
Nobody has run this procedure end to end yet. Steps marked **Untested** follow from the code and the back-up page
but have not been tried; report what happens to the Docs session so the page can be fixed.
```

You need: a scratch Ubuntu server set up as in [Set up the server hosts, step 2](set-up-server-hosts.md) that users
cannot reach, the newest web-host archive (`viking-web-<date>.tgz`), the newest Identity archive from the [dev box](../reference/host-layout.md#dev-box)
that runs Identity (`identity-<stamp>.zip`, made in
[Update the Identity server safely](update-the-identity-server-safely.md), step 2) and the `.bak` files from the same
night.

The test starts Identity from the web host's `viking-identity` stack on the scratch host. It runs the same image as
the working Identity on the dev box, so it shows whether the restored databases and keys belong together.

## 1. Check the archives

On the scratch host:

```bash
tar -tzf viking-web-<date>.tgz | grep -E 'host.env|run.env' | head -n 20
unzip -l identity-<stamp>.zip | grep DataProtectionKeys/
```

Expect `Run/_host/host.env` and a `Run/<stack>/<stack>.run.env` for every web stack, then at least one file under
`DataProtectionKeys/`. No key files there means a restored Identity signs everyone out.

## 2. Restore the databases on a scratch SQL Server

**Untested.** Never restore over the production databases: use a SQL Server only this test uses. On the scratch
host, with the `.bak` files in `~/bak`:

```bash
docker run -d --name restore-sql -e ACCEPT_EULA=Y -e MSSQL_SA_PASSWORD='<new password>' \
  -p 127.0.0.1:1433:1433 -v ~/bak:/bak mcr.microsoft.com/mssql/server:2022-latest
docker exec -it restore-sql /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P '<new password>' -C
```

In `sqlcmd`, for each database `<db>`:

```sql
RESTORE FILELISTONLY FROM DISK = N'/bak/<db>.bak';
GO
RESTORE DATABASE [<db>] FROM DISK = N'/bak/<db>.bak'
  WITH MOVE N'<data file>' TO N'/var/opt/mssql/data/<db>.mdf',
       MOVE N'<log file>' TO N'/var/opt/mssql/data/<db>_log.ldf', CHECKSUM, STATS = 10;
GO
```

`<data file>` and `<log file>` are the `LogicalName` values `FILELISTONLY` prints.

## 3. Compare the annotation counts

**Untested.** In each restored annotation database:

```sql
SELECT (SELECT COUNT(*) FROM Structure) AS structures, (SELECT COUNT(*) FROM Location) AS locations,
       (SELECT COUNT(*) FROM StructureLink) AS structure_links, (SELECT COUNT(*) FROM LocationLink) AS location_links;
GO
```

Ask the SQL Server owner to run the same query on the production database. Each restored count should be close to,
and not above, the live one: annotators keep tracing after the backup. A restored count far below the live one means
the backup is old or incomplete.

## 4. Restore the host folders

**Untested.**

1. Create the web layout on the scratch host:

   ```bash
   pwsh /srv/connectomes-deploy/Initialize-DockerHost.ps1 -Role web -VikingRepoRoot /srv/src/Viking -SetUserEnv
   ```

2. Unpack the archive over it:

   ```bash
   sudo tar -xzf viking-web-<date>.tgz -C /srv/docker
   ```

3. Put the dev box's data-protection keys where the `viking-identity` stack reads them:

   ```bash
   sudo unzip -o identity-<stamp>.zip 'DataProtectionKeys/*' -d /srv/docker/Data/viking-identity
   ```

4. **Before starting any stack**, point every run env at the scratch SQL Server. The restored files name the
   production server and its login, so a stack started now would write to production.
   - `Run/viking-identity/viking-identity.run.env`: `SQL_SERVER_HOST`, `SQL_SERVER_PORT`, `SQL_SERVER_USER`,
     `SQL_SERVER_PASSWORD`, and `SQL_SERVER_IDENTITY_DB`, `SQL_SERVER_GRANTS_DB` set to the names you restored (the
     dev box Identity's databases, not the placeholder's).
   - `Run/viking-annotation/viking-annotation.run.env`: `ConnectionStrings__AnnotationConnection`.
   - `Run/viking-corrections/viking-corrections.run.env`: every `AnnotationConnections__<database>` and
     `AnnotationConnectionTemplate`.
5. In `Run/_host/host.env`, set `NORNIR_DOCKER_HOST_STACKS=viking-identity`, so `all` starts nothing else. Leave
   `viking-proxy` and `viking-certs` off: the scratch host must not answer the public names or request certificates.

## 5. Start Identity on the restored data

**Untested.**

1. Add the scratch host to `Run/_host/targets.psd1` on the dev box (called `<scratch>` below), then copy the certificate
   to it:

   ```powershell
   stack.ps1 certs push -From web -Target <scratch>
   ```

2. Start Identity and read its log:

   ```powershell
   stack.ps1 viking-identity up -Target <scratch>
   stack.ps1 viking-identity logs -Target <scratch> -Tail 500
   ```

3. The pair is good when the log has no `Deleting IdentityServer signing key <kid> because its data-protection key
   is not in the key ring.` That line means the `DataProtectionKeys` and the grants database are from different
   times: in a real restore every user would have to sign in again (see the back-up page).
4. Stop it and remove the scratch SQL Server when done:

   ```powershell
   stack.ps1 viking-identity down -Target <scratch>
   ```

   ```bash
   docker container rm -f restore-sql
   ```

## 6. Open a volume in Viking

**Untested, and not yet possible as a self-contained test.** The Viking client annotators use reads annotations
through the IIS services, which point at the production databases, and it signs in at the production Identity. A
scratch test would need an IIS site and an Identity reachable under test names, pointed at the restored databases;
nothing in the deploy tooling sets that up today. Until it does, steps 3 and 5 are the proof the data came back.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Deleting IdentityServer signing key ...` in the Identity log | Keys and grants database from different times. | Back them up together ([Back up the server data](back-up-the-server-data.md)). |
| `Conflict. The container name "/restore-sql" is already in use` | A previous test left its SQL Server. | `docker container rm -f restore-sql`, then step 2 again. |
