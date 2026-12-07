---
page-kind: how-to
sources:
  - "Viking:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql (dev: every DBVersion step, guard and INSERT INTO DBVersion)"
  - Viking:Servers/AnnotationDatabase/dbo/Tables/DBVersion.sql
  - "Viking:Servers/ConnectomeDataModelCoreTests/SchemaDriftTests.cs (EF Core model kept in step with the replayed script)"
  - "Viking:Servers/ConnectomeDataModelCore/AnnotationContextProcedures.cs and AnnotationContext.ResidualField.cs (procedures and functions the gRPC service calls)"
  - "Viking:Servers/GrpcAnnotationService/Services/StructureService.cs (DeepDeleteStructure, MergeStructures; no version check at start)"
  - "Viking:Servers/ConnectomeODataV4/ConnectomeODataV4.csproj (EF6, ConnectomeDataModel project)"
  - Viking:Servers/ConnectomeDataModel/ConnectomeDataModel.edmx
  - "Viking-Net4.8:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql (an older copy; ends at a lower step)"
  - "Read-only checks on the dev box, 2026-12-06: both queries below against the test stack's AnnotationTest database; the PowerShell command against origin/dev"
---

# Check a volume's annotation schema version before publishing it

Find out, read-only, whether a volume's annotation database has every schema step the servers expect, before
you publish the volume or point a service at it.

The annotation servers are built against the newest schema. A database that is behind still opens, but calls
that touch a missing column or procedure fail. Annotators then see saves or queries fail on one volume only, and
an export can carry wrong values: before step 105 a structure's `Volume` was off by a factor of the xy scale
([Export annotations](export-annotations.md)).

```{important}
This page only reads. Deploying missing `DBVersion` steps is James's job: never run `CreateUpdateDatabase.sql`
(or any part of it) against a volume's database, and don't suggest a deploy to anyone else. Hand him the two
numbers from step 3.
```

## Who does what

| Who | Does |
|---|---|
| You (the operator) | Step 1, step 3, and the hand-off. |
| The database owner | Step 2: runs the read-only query with their own SQL login. You never need a login or a connection string for this page. |
| James | Deploys missing steps, if step 3 finds any. |

## When to check

- Before [Add a volume to the services](add-a-volume-to-the-services.md), for a database that was not made from
  today's script ([Create and register a volume database](create-and-register-a-volume-database.md) checks its own).
- Before [Set up a gRPC annotation service for a new or WCF-only volume](set-up-a-grpc-annotation-service-for-a-new-volume.md).
- After a restore ([Restore one volume's annotation database](restore-a-volume-annotation-database.md)) or when
  [bringing a retired volume back](bring-a-retired-volume-back-read-only.md): the copy may predate a step.
- When one volume's saves, queries or exports fail and the others work.

## What each server expects

No server checks the version when it starts. Each one is built against a data model, and a missing schema object
shows only when a request needs it.

| Server | Built from | Model | Expects | When the database is behind |
|---|---|---|---|---|
| gRPC annotation service (VikingAU, the gRPC Viking client) | Viking `dev` | EF Core (`ConnectomeDataModelCore`), kept equal to the script by `SchemaDriftTests` | The highest step in Viking `dev`'s script | The call fails with status `Unknown`; the service log has the SQL message (table below) |
| OData (`ConnectomeODataV4`, on the IIS host) | Viking `dev` | EF6 database-first (`ConnectomeDataModel.edmx`) | The current schema, like the gRPC service | The query answers HTTP 500 |
| WCF annotation server (the released Viking) | Viking `Net4.8` | Its own copy of the model | Not the reference | Compare with Viking `dev` anyway: the Net4.8 copy of the script ends at an older step |

## 1. Find the step the servers expect

In PowerShell, on any machine with a Viking checkout. This reads `dev` as pushed, so an old local branch can't
mislead you:

```powershell
git -C D:\src\git\Viking fetch origin dev
(git -C D:\src\git\Viking show origin/dev:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql | Select-String -Pattern 'DBVersionID\s*=\s*(\d+)' -AllMatches).Matches | ForEach-Object { [int]$_.Groups[1].Value } | Measure-Object -Maximum | Select-Object -ExpandProperty Maximum
```

It prints one number, the **expected** step. Use Viking `dev`, not the `Net4.8` checkout: its copy of the script
is older.

## 2. Ask the database owner for the database's step

Send the database owner the volume's database name and one of these queries. Both only read.

One database, with the newest steps' descriptions:

% check: skip needs the annotation SQL Server
```sql
SELECT TOP 3 DBVersionID, Description, ExecutionDate
FROM [<database>].dbo.DBVersion
ORDER BY DBVersionID DESC;
```

```text
DBVersionID Description                                                   ExecutionDate
----------- ------------------------------------------------------------- -----------------------
106         DeepDeleteStructure deletes every structure below the delete  2026-12-07 00:03:22.937
105         Fix ufnStructureVolume units to nm^3 and recompute Structure  2026-12-07 00:03:22.933
104         Add udtParentChildLocationPairs and the nearest parent attac  2026-12-07 00:03:22.927
```

(Output from the {term}`test stack`'s `AnnotationTest`, rebuilt from the script that day.)

Every annotation database on the server at once, useful before a release or after a restore:

% check: skip needs the annotation SQL Server
```sql
SET NOCOUNT ON;
DECLARE @sql nvarchar(max) = N'';
SELECT @sql = @sql + N'SELECT N' + QUOTENAME(name, '''') + N' AS database_name, MAX(DBVersionID) AS db_version FROM '
    + QUOTENAME(name) + N'.dbo.DBVersion UNION ALL '
FROM sys.databases
WHERE state_desc = 'ONLINE' AND OBJECT_ID(QUOTENAME(name) + N'.dbo.DBVersion') IS NOT NULL;
IF @sql = N'' SELECT 'no database has a DBVersion table' AS result
ELSE BEGIN
  SET @sql = LEFT(@sql, LEN(@sql) - LEN(N' UNION ALL')) + N' ORDER BY database_name;';
  EXEC sp_executesql @sql;
END
```

It lists only online databases that have a `DBVersion` table, and only those the login may read: a volume missing
from the list is offline, retired, or not visible to that login.

## 3. Compare

| Database's highest `DBVersionID` | Means | Do |
|---|---|---|
| Equal to the expected step | Current. | Go on with the publish or the service set-up. |
| Lower | Steps are missing. | Stop. Send James the database name and both numbers; don't publish or point a service at it until he says it's done. Then repeat step 2. |
| Higher | Your Viking `dev` is behind, or a step was deployed from an unpushed script. | `git fetch` and repeat step 1. If it's still higher, tell James: the deployed step is not in `dev`. |
| `Invalid object name '<database>.dbo.DBVersion'` | Not an annotation database (wrong name), or it was never built by the script. | Check the name against the volume's connection string with the database owner, without printing the string. |

## Troubleshooting

The messages a server logs when a database is behind. They are SQL Server's own; the gRPC service writes them in
its log ([Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md)); for an OData 500,
see [Debug the IIS services](debug-the-iis-services.md).

| Message | Cause | Fix |
|---|---|---|
| `Invalid column name '<name>'.` | A step that adds a column has not run on this database. | Steps 1 to 3, then James. |
| `Could not find stored procedure 'dbo.<name>'.` | A step that adds a procedure (for example `DeepDeleteStructure`, used when a structure is deleted) has not run. | Steps 1 to 3, then James. |
| `Invalid object name 'dbo.<name>'.` | A missing table or table-valued function (for example `ResidualFieldCandidateLocations`, which the section-correction builder and OData's `Locations` read). | Steps 1 to 3, then James. |
| The numbers are equal but one call still fails | A step's guard row exists but the step failed partway, or the database was changed by hand. | Send James the message and the step numbers; don't rerun anything. |
