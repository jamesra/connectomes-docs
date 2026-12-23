---
page-kind: how-to
sources:
  - Viking:Servers/AnnotationDatabase/dbo/Tables/Structure.sql
  - Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql
  - Viking:Servers/AnnotationDatabase/dbo/Tables/LocationLink.sql
  - Viking:Servers/AnnotationDatabase/dbo/Tables/StructureLink.sql
  - Viking:Servers/AnnotationDatabase/dbo/Tables/DeletedStructures.sql
  - Viking:Servers/AnnotationDatabase/dbo/Tables/DeletedLocations.sql
  - Viking:Servers/AnnotationDatabase/dbo/Tables/DeletedLocationLinks.sql
  - Viking:Servers/AnnotationDatabase/dbo/Tables/DBVersion.sql
  - Viking:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/Identity/JwtMessageInspector.cs
---

# Restore one volume's annotation database after a bad edit

Put one volume's annotations back to how they were just before a bad edit (a mass delete, a wrong merge, a script run
on the wrong volume), and lose as little of everyone else's later tracing as possible.

The annotation database holds every cell, synapse and gap junction traced in the volume; a bad edit can remove months
of work in a second. Restoring it is done by the person who runs the SQL Server, from backups this page does not make
([Back up the server data](back-up-the-server-data.md)). This page is the order of work and who does each part.

```{important}
Nobody has run this procedure on a live volume yet. The queries were checked on the local test database
(`AnnotationTest`); the restore commands are standard SQL Server and depend on the backups the SQL Server has.
```

## Who does what

| Role | Does |
|---|---|
| **Reporter** (the annotator or lab lead who saw it) | Step 1: says what went wrong, where and when. Checks the result in Viking (step 8). |
| **Operator** | Steps 2 and 8: stops edits, coordinates, opens the volume again, rebuilds the correction maps, tells annotators what was lost. |
| **Database owner** (runs the SQL Server) | Steps 3 to 7: finds the moment, backs up, restores, swaps or copies back. Only this person changes the SQL Server. |
| **Schema maintainer** | Step 6 only when needed: deploys missing `DBVersion` steps. Nobody else runs `CreateUpdateDatabase.sql` on a volume's database. |

## 1. Report it

The reporter sends the operator, in one message:

- the volume (for example `RC1`);
- what happened, and the structure numbers involved (from Viking, or a
  [shared location](share-a-location.md));
- when, as closely as known, with the time zone;
- who made the edit, if known.

## 2. Stop edits

Every edit after the bad one makes the restore harder. The operator:

1. Asks the volume's annotators ([Tell users about a change](tell-users-about-a-change.md)) to stop editing and close Viking until told.
2. If people keep working, takes away **Annotate** and **Review** on the volume's annotation server
   ([Manage users and permissions](manage-users-and-permissions.md)), writing down who had them. The server reads
   rights from the sign-in token, so this takes effect when each person's token is next renewed, not at once.

## 3. Find the moment of the bad edit

The database owner, in the volume's database. Every time stored there is UTC. Set `@since` a little before the time
the reporter gave:

% check: skip needs the SQL Server

```sql
DECLARE @since datetime = '<yyyy-mm-ddThh:mm:ss UTC>';
SELECT 'structures' AS what, COUNT(*) AS n, MIN(DeletedOn) AS first_utc, MAX(DeletedOn) AS last_utc FROM DeletedStructures WHERE DeletedOn >= @since
UNION ALL SELECT 'locations', COUNT(*), MIN(DeletedOn), MAX(DeletedOn) FROM DeletedLocations WHERE DeletedOn >= @since
UNION ALL SELECT 'location links', COUNT(*), MIN(DeletedOn), MAX(DeletedOn) FROM DeletedLocationLinks WHERE DeletedOn >= @since;
SELECT Username, COUNT(*) AS locations, MIN(LastModified) AS first_utc, MAX(LastModified) AS last_utc
  FROM Location WHERE LastModified >= @since GROUP BY Username ORDER BY first_utc;
SELECT Username, COUNT(*) AS structures, MIN(LastModified) AS first_utc, MAX(LastModified) AS last_utc
  FROM Structure WHERE LastModified >= @since GROUP BY Username ORDER BY first_utc;
```

- Deletes are listed in `DeletedStructures`, `DeletedLocations` and `DeletedLocationLinks` with their UTC time.
  Deleting a structure deletes its locations with it.
- Changed rows carry the last editor (`Username`) and `LastModified`; the second and third queries show who edited
  what since then.

From these, pick the **restore point**: a time just before the first bad change. The rows by other people after it
are the work a whole-database restore would lose (step 5).

## 4. Back up the database as it is now

Before restoring anything, the database owner takes a copy-only backup of the damaged database
([Back up the server data](back-up-the-server-data.md), "Back up the databases"). It keeps everyone's later work, so it
can still be copied back whichever way step 5 goes.

## 5. Restore a copy next to it

Restore under a new name, `<db>_restore`, never over the live database. With the full recovery model and log backups,
restore to the restore point:

% check: skip needs the SQL Server

```sql
RESTORE DATABASE [<db>_restore] FROM DISK = N'<full backup>.bak'
  WITH MOVE N'<data file>' TO N'<data folder>\<db>_restore.mdf',
       MOVE N'<log file>' TO N'<data folder>\<db>_restore_log.ldf', NORECOVERY;
RESTORE LOG [<db>_restore] FROM DISK = N'<log backup>.trn'
  WITH STOPAT = '<restore point, UTC converted to the SQL Server''s local time>', RECOVERY, KEEP_CDC;
```

Apply each log backup in order, the last with `STOPAT`. Without log backups, restore the last full backup before the
restore point (`WITH MOVE ..., RECOVERY, KEEP_CDC`); everything after that backup is lost from the copy.
`KEEP_CDC` keeps the edit history (change data capture); without it a database restored under a new name or on
another server may lose it. After the swap the database owner checks the capture job exists
([Back up the annotation transaction log](back-up-the-annotation-transaction-log.md) has the commands).
`RESTORE FILELISTONLY` gives the logical file names ([Test a restore](test-a-restore.md), step 2).

Check the copy has what was lost:

% check: skip needs the SQL Server

```sql
SELECT (SELECT COUNT(*) FROM [<db>].dbo.Structure) AS live, (SELECT COUNT(*) FROM [<db>_restore].dbo.Structure) AS restored;
SELECT ID FROM [<db>_restore].dbo.Structure S
  WHERE ID IN (<structure numbers from step 1>)
    AND NOT EXISTS (SELECT 1 FROM [<db>].dbo.Structure L WHERE L.ID = S.ID);
```

The second query lists the reported structures that the copy has and the live database lost.

## 6. Check the schema version

% check: skip needs the SQL Server

```sql
SELECT MAX(DBVersionID) FROM [<db>].dbo.DBVersion;
SELECT MAX(DBVersionID) FROM [<db>_restore].dbo.DBVersion;
```

If the copy is lower, a `DBVersion` step was deployed after the backup. Ask the schema maintainer to deploy the missing steps to the
copy before step 7; Viking and the services expect the live version.

## 7. Put it back

The operator and the reporter decide with the database owner, from step 3:

- **Swap the whole database** when nobody else edited after the restore point, or their edits are few and they
  agree to redo them. The database owner sets the live database to `SINGLE_USER WITH ROLLBACK IMMEDIATE`, renames it (it is kept, like the step 4 backup),
  and renames `<db>_restore` to `<db>`. The services find it by name, so nothing else changes.
- **Copy back only what was lost** when others did real work after the restore point. The database owner copies the
  lost rows from `<db>_restore` into the live database, keeping their numbers (`SET IDENTITY_INSERT`), in the order
  `Structure`, `Location`, `StructureLink`, `LocationLink`, and only rows whose numbers are not in the live database.
  This is hand-written SQL with no tested script yet: try it on a second restored copy first, and have the schema maintainer look at
  it before running it on the live database.

## 8. Open the volume again

The operator:

1. Gives back the rights taken in step 2.
2. Asks the reporter to open the volume in Viking and check the structures from step 1, with their locations and
   links.
3. Rebuilds the volume's correction maps
   ([Operate the section-correction service, step 3](operate-the-section-correction-service.md)); the service
   might not see that rows went back in time.
4. [Tells the annotators](tell-users-about-a-change.md) which edits were lost: everything after the restore point (swap), or nothing (copy back).
5. When everyone agrees it is right, the database owner drops `<db>_restore` and keeps the step 4 backup for a while.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `The STOPAT clause specifies a point too early to allow this backup set to be restored.` (restoring the full backup) | The full backup was taken after the restore point. | Use an older full backup. |
| `The log in this backup set begins at LSN <n>, which is too recent to apply to the database.` | A log backup is missing or out of order. | Apply every log backup since the full backup, in order. |
| `The database could not be exclusively locked to perform the operation.` when renaming | The services still hold connections. | `ALTER DATABASE [<db>] SET SINGLE_USER WITH ROLLBACK IMMEDIATE` first (database owner). |
| The restored structures show in Viking, but correction overlays look wrong | The correction maps were built from the bad state. | Step 8.3. |
