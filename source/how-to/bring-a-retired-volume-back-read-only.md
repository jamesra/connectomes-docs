---
page-kind: how-to
sources:
  - Viking:Servers/Identity.Models/Special.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.Extensions/Services/PermissionService.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Controllers/AnnotationContextsController.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Views/GrantedPermissions/EditContext.cshtml
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs
  - Viking:Servers/WebAppSettings/AppSettings.cs
  - Viking:deploy/Deploy-VikingIis.ps1
  - Viking:Servers/GrpcSectionCorrectionService/CorrectionRebuildRunner.cs
---

# Bring a retired volume back as a read-only public volume

Serve a volume that was [retired](retire-a-volume.md) again, so anyone can open it in Viking and query it through
OData, while nobody can change its annotations.

A retired volume's cells, synapses and gap junctions are kept in an archived database. Publishing them read-only
lets other scientists check and cite the circuitry without the risk that a stray edit changes the record a paper
relies on. Do it only when the volume's owner (the lab lead, or James) has decided that the volume and its
annotations may be public.

```{important}
Untested end to end. The read-only checks (marked **read-only**) change nothing. The other steps follow from the
code in `sources:` and from the pages linked; report what happens to the Docs session so the page can be fixed.
```

Below, `<volume>` is the annotation context's name and `<database>` the annotation database's name, as recorded at
retirement.

## Who does what

| Role | Does |
|---|---|
| **Volume owner** | Decides the volume becomes public; confirms the result (step 7). |
| **Database owner** (runs the SQL Server) | Steps 1 and 2. Only this person changes the SQL Server. |
| **James** | Deploys missing `DBVersion` steps, if step 1.3 finds any. |
| **Operator** | Steps 3 to 7; administrator of the volume's organizational unit in Identity. |

## Before you start

You need what the retirement kept ([Retire a volume, steps 2 and 5](retire-a-volume.md)):

- the database archive (`<database>_ARCHIVE_<yyyymmdd>.bak`) and its recorded schema version, or the database
  still on the server, offline;
- the volume's IIS settings: its folder with `web.config`, or an export from
  [Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md);
- the VikingXML URL. Its images must still be served.

## 1. Bring the database back

**Database owner.**

1. If the database is still on the server, offline: `ALTER DATABASE [<database>] SET ONLINE;`. Otherwise restore the
   archive under its old name, with the commands in
   [Restore one volume's annotation database, step 5](restore-a-volume-annotation-database.md) (restore under
   `<database>`, not `<database>_restore`).
2. Do not start its capture job again: nothing will be edited, so there is no history to capture.
3. **Read-only:** compare the schema version with a volume in service:

   % check: skip needs the SQL Server
   ```sql
   SELECT MAX(DBVersionID) FROM [<database>].dbo.DBVersion;
   SELECT MAX(DBVersionID) FROM [<live database>].dbo.DBVersion;  -- any volume in service
   ```

   If `<database>` is lower, ask James to deploy the missing `DBVersion` steps before step 2; the IIS services
   expect the current schema.
4. If the database was restored on a different SQL Server, give the services' logins access again
   ([Create and register a volume database, step 6](create-and-register-a-volume-database.md)).

## 2. Make the database read-only (optional, untested)

**Database owner.** Identity grants (step 5) already stop edits: the annotation server demands **Annotate** for
every write. A read-only database adds a second lock that no mistaken grant can open:

% check: skip needs the SQL Server
```sql
ALTER DATABASE [<database>] SET READ_ONLY WITH ROLLBACK IMMEDIATE;
```

Nobody has checked that every read the WCF annotation server, OData and Export make works on a read-only database.
If step 7 fails with `Failed to update database "<database>" because the database is read-only.` on a read, set it
back with `SET READ_WRITE` and rely on the grants; report the failing request to the Docs session.

## 3. Serve it from IIS again

On the IIS host, restore the volume's folder, pool and applications from the export
([Back up and restore the IIS host's per-volume configuration, step 4](back-up-and-restore-the-iis-volume-configuration.md)).
Without an export, create them from the archived `web.config` as in
[Add a volume to the services, step 3](add-a-volume-to-the-services.md). To serve Export too, put `<volume>` back in
`VIKING_IIS_VOLUMES` in `Run/viking-iis/viking-iis.run.env`.

**Read-only check:** `https://websvc.<domain>/<volume>/OData/Scale()` gives the volume's scale (the values recorded
at retirement, or the database's, as in
[Create and register a volume database, step 9](create-and-register-a-volume-database.md)). A wrong scale changes every
length a reader measures.

## 4. Put the annotation link back in the VikingXML

Retirement removed `VolumeToEndpoint` so Viking would open the images alone. Add it back, pointing at the IIS
address of step 3 ([Add a volume to the services, step 1](add-a-volume-to-the-services.md)); also in `About.xml`, if
the volume has one, so a later VikingXML export keeps it.

## 5. Create the context and make it public

In the Identity management site:

1. Create the annotation context again ([Add a volume to the services, step 4](add-a-volume-to-the-services.md),
   **Create Volume**), with the same name and VikingXML URL. The annotation server `<database>` still exists from
   before retirement, with no grants; the catalog sync links the context to it.
2. **Resources > Annotation Contexts >** `<volume>` **> Manage Permissions**:
   - under **Access to this volume**, switch on **Access** for **Anonymous**;
   - under **Annotation database**, switch on **Read** for **Anonymous**, and nothing else;
   - click **Update Permissions**.

   **Anonymous** is every caller, signed in or not; a grant to it makes the volume public
   ([Manage users and permissions](manage-users-and-permissions.md)).
3. **Resources > Annotation Servers >** `<database>` **> Manage Permissions:** check that no user or group holds
   **Annotate** or **Review**. Grants there apply to every context on this database.

## 6. Section corrections (optional)

Assign the volume's correction service only if readers should see corrected positions
([Add a volume to the services, step 6](add-a-volume-to-the-services.md)); the maps are rebuilt from the
annotations and only read the database. Leave segmentation unassigned: nobody traces in a read-only volume.

## 7. Check it (read-only)

1. In a private browser window, without signing in, open
   `https://websvc.<domain>/<volume>/OData/Structures?$top=1`: it answers with one structure.
2. In Viking, open the volume from **Available Volumes** with an account that has no grants of its own: the
   annotations load.
3. With that account, try to create a structure: the save is refused.
4. The volume owner opens a few cells they know and confirms they look as they did at retirement.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `This volume has no annotation database, so it has no annotations. Access is its only permission.` | The VikingXML has no `VolumeToEndpoint`, so the context is image-only. | Step 4, then **Re-read VikingXML** on the context page. |
| The volume is listed, but Viking shows no annotations | No **Read** for Anonymous on the annotation database. | Step 5.2. |
| A signed-in user can still save | Someone holds **Annotate** on the annotation server, directly or through a group. | Step 5.3; step 2 prevents it at the database. |
| `Failed to update database "<database>" because the database is read-only.` when someone saves | Step 2 working as intended. | None. |
| `XScaleValue not configured in AppSettings or environment variables` | The volume's `web.config` lost its scale settings. | Step 3, from the export or the archived `web.config`. |
| `Skipping <database>: no annotation SQL mapping and no OData endpoint.` in the correction log | The correction service was assigned before IIS served the volume. | Step 3, then wait for the next pass. |
