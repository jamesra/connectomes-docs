---
page-kind: how-to
sources:
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Controllers/AnnotationContextsController.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Views/AnnotationContexts/Delete.cshtml
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Views/AnnotationServers/Details.cshtml
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Controllers/AnnotationServersController.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Views/CorrectionServices/Edit.cshtml
  - Viking:Servers/IdentityServer/Viking.Identity.Server.Extensions/Services/DefaultContextReplacement.cs
  - Viking:Servers/Identity.DataContext/ApplicationDbContext.cs
  - Viking:Servers/GrpcSectionCorrectionService/CorrectionRebuildRunner.cs
  - Viking:Servers/GrpcSectionCorrectionService/docker-compose.yml
  - Viking:deploy/Deploy-VikingIis.ps1
  - Viking:Scripts/ConfigureIIS.ps1
  - Viking:Documentation/source/deployment/iis_legacy_services.rst
---

# Retire a volume

Take a volume out of service (Identity, IIS, the correction and segmentation services, the backup jobs) and keep
its annotation database as an archive that can be restored.

Retiring removes the volume from Viking; it does not delete the annotations. The archive keeps every cell, synapse
and gap junction traced in it, so the volume can come back or be cited later. Retire only when the volume's owner
(the lab lead, or James) has decided it; tell its annotators first.

```{important}
Untested end to end. The read-only checks (marked **read-only**) change nothing and can be run at any time. The
steps that change Identity, IIS, SQL Server or a run env follow from the code and the pages linked; report what
happens to the Docs session so the page can be fixed.
```

This is [Add a volume to the services](add-a-volume-to-the-services.md) in reverse. Below, `<volume>` is the
annotation context's name and `<database>` the annotation database's name (the `VolumeToEndpoint Name` in the
VikingXML); they are often the same.

## Who does what

| Role | Does |
|---|---|
| **Volume owner** | Decides to retire; tells annotators; confirms the archive is good (step 2). |
| **Operator** | Steps 1, 3 to 6. Needs administrator rights on the volume's organizational unit in Identity. |
| **Database owner** (runs SQL Server) | Steps 2 and 7. Only this person changes the SQL Server. |

## 1. List what refers to the volume (read-only)

Note what you find; step 8 checks each item is gone.

1. **Identity:** **Resources > Annotation Contexts >** `<volume>`. Note the annotation server (database), its
   **Correction Service** and **Segmentation Services**, and who holds Access (**Manage Permissions**, read only, change nothing). Then
   **Resources > Annotation Servers >** `<database>`: if it lists other annotation contexts, they share this
   database, and the database is **not** retired; stop after step 3 and step 5 for this context only.
2. **Section corrections:** the status lists the volume's StosGroups
   ([Operate the section-correction service, step 2](operate-the-section-correction-service.md)). On the web host:

   ```bash
   grep -c "^AnnotationConnections__<database>=" /srv/docker/Run/viking-corrections/viking-corrections.run.env
   ls /srv/docker/Data/viking-corrections/corrections/
   ```

   The first prints `1` if the service reads the database directly. The second lists one folder of maps per
   database.
3. **IIS host**, in PowerShell as administrator:

   % check: skip runs on the IIS host
   ```powershell
   Import-Module WebAdministration
   Get-WebApplication -Site 'Default Web Site' | Where-Object Path -like '/<volume>*' | Select-Object Path, applicationPool, PhysicalPath
   $env:VIKING_IIS_VOLUMES
   ```

   Expect the volume's application and its `Annotation`, `OData` and `Export` children (plus `...Test` ones). Use the
   site name your host uses if it is not `Default Web Site`. `VIKING_IIS_VOLUMES` comes from
   `Run/viking-iis/viking-iis.run.env`; open that file if the variable is not set in this shell.
4. **SQL Server** (database owner): which backup jobs name the database, and its capture job:

   % check: skip needs the SQL Server
   ```sql
   SELECT j.name, s.step_name
     FROM msdb.dbo.sysjobs j JOIN msdb.dbo.sysjobsteps s ON s.job_id = j.job_id
    WHERE s.command LIKE N'%<database>%' OR j.name = N'cdc.<database>_capture';
   ```

## 2. Archive the database

**Database owner.** A last full backup, written outside the backup folder: the `Viking backup: cleanup` job deletes
every `.bak` there after 15 days ([Back up the annotation transaction log, step 2](back-up-the-annotation-transaction-log.md)).

1. Stop edits first, so the archive is the final state: on the annotation server's **Manage Permissions**, remove
   **Annotate** and **Review** (keep **Read**), and wait for the annotators to close the volume.
2. Back up and verify:

   % check: skip needs the SQL Server
   ```sql
   BACKUP DATABASE [<database>] TO DISK = N'<archive folder>\<database>_ARCHIVE_<yyyymmdd>.bak'
     WITH COPY_ONLY, CHECKSUM, COMPRESSION, INIT;
   RESTORE VERIFYONLY FROM DISK = N'<archive folder>\<database>_ARCHIVE_<yyyymmdd>.bak' WITH CHECKSUM;
   ```

   Expect `The backup set on file 1 is valid.`
3. Prove it restores: restore it under a new name on a scratch SQL Server and compare the counts, as in
   [Test a restore, steps 2 and 3](test-a-restore.md).
4. Copy the archive off the SQL host to two places (the NAS and other storage) and record where, with the
   database's schema version (`SELECT MAX(DBVersionID) FROM DBVersion;`). A later restore needs a SQL Server at
   least as new as this one.

Go on only when the volume owner has confirmed the archive.

## 3. Take it out of the services in Identity

In the Identity management site, as administrator of the volume's organizational unit:

1. **Resources > Correction Services >** the service **> Edit**: remove the context (or the group or unit that
   brought it in) from **Assigned resources**. Do the same under **Resources > Segmentation Services**. Removing a
   group or unit unassigns every context in it; remove only the context if it shares one.
2. **Resources > Annotation Contexts >** `<volume>` **> Delete Volume**. If the context is the default of its
   annotation database, the page asks for that database's new default: pick **No Default** when the database is
   being retired. Deleting removes every Access grant on the context and its open invitations, and cannot be
   undone. The image set is removed when no other context shows it.
3. **Resources > Annotation Servers >** `<database>` **> Manage Permissions**: remove every grant (Read, Annotate,
   Review). The management site has no delete for an annotation server, so its entry stays, with no context and
   no grants.

The segmentation server picks up the change within about 10 minutes (it reloads its volume list from Identity);
the correction service at its next pass.

## 4. Take it out of the correction service

On the web host, only if step 1.2 printed `1`:

1. Delete the `AnnotationConnections__<database>=` line from
   `/srv/docker/Run/viking-corrections/viking-corrections.run.env`.
2. Restart: `stack.ps1 viking-corrections restart -Target web`.

The maps in `Data/viking-corrections/corrections/<database>` are rebuilt from the annotations and are not needed
in the archive; delete that folder when the volume is gone from the status (step 8).

## 5. Take it out of IIS

On the IIS host, as administrator. **Untested.**

1. Remove `<volume>` from `VIKING_IIS_VOLUMES` in `Run/viking-iis/viking-iis.run.env`, so a later
   `Deploy-VikingIis.ps1 -Action Export` does not create its Export application again.
2. Remove the volume's applications and its application pool:

   % check: skip runs on the IIS host
   ```powershell
   Import-Module WebAdministration
   Get-WebApplication -Site 'Default Web Site' | Where-Object Path -like '/<volume>/*' | ForEach-Object { Remove-WebApplication -Site 'Default Web Site' -Name $_.Path.TrimStart('/') }
   Remove-WebApplication -Site 'Default Web Site' -Name '<volume>'
   Remove-WebAppPool -Name '<volume pool>'
   ```

   Take the pool name from step 1.3, and remove it only if no other application uses it.
3. Move the volume's folder (`C:\inetpub\wwwroot\<volume>`) into the encrypted archive: its `web.config` holds
   the connection strings and scale settings, which are needed to serve the volume again.

The binaries in the shared Debug and Release folders serve every volume; leave them
([How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md)).

## 6. The VikingXML and the images

The images and the `.VikingXML` stay on the NAS and web server; retiring the annotations does not move them. If the
images stay public, remove `VolumeToEndpoint` from the VikingXML (and from `About.xml`, if the volume has one) so
Viking opens it as an image-only volume instead of failing to reach the annotation service
([Add a volume to the services, step 1](add-a-volume-to-the-services.md)).

## 7. Take the database out of the backup jobs and offline

**Database owner**, after steps 3 to 5:

1. Remove `<database>` from `@list` in the `Viking backup: full` and `Viking backup: log` jobs. The jobs skip an
   offline database without an error, so a left-over name does no harm, but the list should show what is backed up.
2. In the database, drop its capture job, which would otherwise fail once the database is offline. The edit
   history already captured stays in the database and so in the archive:

   % check: skip needs the SQL Server
   ```sql
   USE [<database>];
   EXEC sys.sp_cdc_drop_job @job_type = N'capture';
   ```

3. Take the database offline. It stays on the server and can be brought back with `SET ONLINE`:

   % check: skip needs the SQL Server
   ```sql
   USE master;
   ALTER DATABASE [<database>] SET OFFLINE WITH ROLLBACK IMMEDIATE;
   ```

Dropping the database to free its disk is a separate decision for the volume owner, made once the archive copies
are confirmed and after a waiting period they choose.

## 8. Check it is gone (read-only)

Repeat step 1. Expected:

- Identity: no annotation context `<volume>`; the annotation server `<database>` has no grants.
- Correction status: no rows for the volume. Segmentation: the volume is not in its list.
- IIS: `Get-WebApplication` lists nothing for `/<volume>`; `https://websvc.<domain>/<volume>/OData/` no longer answers with the OData service document.
- SQL Server: the step 1.4 query returns no rows; `SELECT state_desc FROM sys.databases WHERE name = N'<database>';`
  answers `OFFLINE`.
- A former annotator signs in: the volume is gone from **My Access** and from Viking's volume list.

## Bring a retired volume back

To publish it for viewing only, follow [Bring a retired volume back read-only](bring-a-retired-volume-back-read-only.md).
To return it to full service:

Restore the archive under the same name ([Restore one volume's annotation database](restore-a-volume-annotation-database.md)
for the commands), or `ALTER DATABASE [<database>] SET ONLINE;` if it is still on the server, start its capture job
again (`EXEC sys.sp_cdc_add_job @job_type = N'capture';` in the database), and follow
[Add a volume to the services](add-a-volume-to-the-services.md) from step 1, with the archived `web.config` for
step 3.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| The **Delete Volume** page asks to choose a default for an annotation database | The context is that database's default. | Pick another context of the database, or **No Default** when retiring the database. |
| `Skipping <database>: no annotation SQL mapping and no OData endpoint.` in the correction log | The context is still assigned, but its IIS services are gone. | Step 3.1. |
| The capture job `cdc.<database>_capture` fails every few seconds | The database is offline and its capture job was not dropped. | Bring it online, step 7.2, then offline again. |
| Viking still lists the volume for someone | A context of another name points at the same VikingXML, or Viking's list is cached until sign-in. | Sign out and in; check **Annotation Contexts** for a second context. |
