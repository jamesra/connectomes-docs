---
page-kind: how-to
sources:
  - Viking:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql
  - Viking:Servers/SQL/UtilityScripts/ChangeLogScratchPad.sql
  - Viking:Servers/AnnotationDatabase/dbo/Stored Procedures/SelectStructureChangeLog.sql
  - Viking:Servers/AnnotationDatabase/dbo/Stored Procedures/SelectStructureLocationChangeLog.sql
  - Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql
  - Viking:Servers/AnnotationDatabase/dbo/Tables/Structure.sql
  - Viking:Servers/AnnotationDatabase/dbo/Tables/DeletedLocations.sql
  - Viking:Servers/GrpcAnnotationService/Services/StructureService.cs
  - Viking:Servers/GrpcAnnotationService/Services/LocationService.cs
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureLocationsChangeLogPropertiesPage.cs
---

# Recover annotation history from change data capture

Read a volume's earlier annotation values (a location's shape before an edit, the rows of a deleted structure, who
changed what and when) from SQL Server change data capture, without restoring a backup.

```{important}
Untested. Nobody has run these queries on a live volume, and no agent can reach a volume's database to check that
its capture tables still exist. The steps follow the schema script and standard SQL Server change data capture. The
database owner runs every step; step 1 tells whether the volume has any history to read.
```

Every annotation is a row in the volume's database, and an edit overwrites the row. Change data capture keeps a copy
of each insert, update and delete, so a structure's tracing can be read back as it was before a bad edit. For one
lost structure this is quicker than [restoring the whole database](restore-a-volume-annotation-database.md), and it
loses nobody's later work.

## What is captured

`CreateUpdateDatabase.sql` (Viking `dev`) sets it up in these `DBVersion` steps:

| `DBVersion` | Does |
|---|---|
| 17 | Creates the role `ChangeTracker`. Only its members (and `db_owner`) can read the captured changes. |
| 18 | Turns capture on for the database, and for the tables `Location`, `Structure`, `StructureType`, `StructureLink` and `LocationLink`. |
| 19 | Adds `SelectStructureChangeLog` and `SelectStructureLocationChangeLog`. |
| 20 | Drops the cleanup job, so captured changes are never deleted. |
| 27 | Turns capture off and on again for `Location` (its columns had changed), and drops the cleanup job again. |

So:

- **Location history starts at `DBVersion` 27.** Turning capture off deleted the `Location` history captured before
  it. The other four tables keep history from `DBVersion` 18.
- **A table's captured columns are fixed when capture was turned on.** Columns added later, such as `Location.Width`
  (`DBVersion` 50), are not captured. Computed columns (`X`, `Y`, `VolumeX`, `VolumeY`, `Radius`) are always empty in
  the history; read `MosaicShape` and `VolumeShape` instead.
- **Capture runs as a SQL Server Agent job.** If the Agent is stopped, nothing new is recorded.
- **A database restored under another name, or on another server, loses its capture** unless the restore says
  `KEEP_CDC`.

The released Viking client and the gRPC annotation server don't show this history: the WCF
`GetStructureChangeLog` returns nothing, the gRPC change-log calls answer `Unimplemented`, and Viking's
"Location Change Log" page is switched off. SQL is the only way to read it.

## Who does what

| Role | Does |
|---|---|
| **Reporter** (annotator or lab lead) | Gives the structure numbers and a time range ([Restore one volume's annotation database, step 1](restore-a-volume-annotation-database.md)). |
| **Database owner** (runs the SQL Server) | Steps 1 to 5: reads the history. Only this person queries or changes the volume's database. |
| **Operator** | Step 6: decides with the reporter and the database owner how to put rows back. |

## 1. Check the volume has history

In the volume's database (for example `RC1`). These queries only read:

% check: skip needs the SQL Server

```sql
SELECT name, is_cdc_enabled, log_reuse_wait_desc FROM sys.databases WHERE name = DB_NAME();
SELECT capture_instance, OBJECT_NAME(source_object_id) AS source_table, create_date,
       sys.fn_cdc_map_lsn_to_time(start_lsn) AS history_starts
  FROM cdc.change_tables ORDER BY capture_instance;
SELECT DBVersionID, Description, ExecutionDate FROM DBVersion WHERE DBVersionID IN (18, 20, 27);
EXEC sys.sp_cdc_help_jobs;
```

Expect:

- `is_cdc_enabled` = `1`.
- Five capture instances, `Location`, `LocationLink`, `Structure`, `StructureLink` and `StructureType`. The
  `Location` row's `create_date` is close to the `ExecutionDate` of `DBVersion` 27.
- `sp_cdc_help_jobs` lists a `capture` job and no `cleanup` job. A `cleanup` job means someone added it back, and
  history older than its retention is gone.
- `log_reuse_wait_desc` is not `REPLICATION`. `REPLICATION` means the capture job is behind or stopped (see
  Troubleshooting).

Then see which columns each table's history has:

% check: skip needs the SQL Server

```sql
SELECT ct.capture_instance, cc.column_name, cc.column_type
  FROM cdc.captured_columns cc JOIN cdc.change_tables ct ON ct.object_id = cc.object_id
  ORDER BY ct.capture_instance, cc.column_ordinal;
```

`Invalid object name 'cdc.change_tables'` means capture is off for this database: there is no history to read.
Use [Restore one volume's annotation database](restore-a-volume-annotation-database.md) instead.

## 2. Read the history of one structure's locations

`__$operation` says what each row is: `1` delete (the row as it was deleted), `2` insert, `3` the row before an
update, `4` the row after it. The filter `all update old` returns both halves of each update; `all`, which the
stored procedures use, returns only the after half.

% check: skip needs the SQL Server

```sql
DECLARE @structure bigint = <structure number>;
DECLARE @from binary(10) = sys.fn_cdc_get_min_lsn('Location'),
        @to   binary(10) = sys.fn_cdc_get_max_lsn();
SELECT sys.fn_cdc_map_lsn_to_time(__$start_lsn) AS changed_at, __$operation AS op,
       ID, ParentID, Z, Username, LastModified,
       MosaicShape.STAsText() AS mosaic_shape
  FROM cdc.fn_cdc_get_all_changes_Location(@from, @to, N'all update old')
  WHERE ParentID = @structure
  ORDER BY __$start_lsn, __$seqval, __$operation;
```

- `changed_at` is the SQL Server's local time. `LastModified` and the `Deleted*` tables are UTC.
- `Username` is the editor stored on the row.
- To limit the range, set `@from` with
  `sys.fn_cdc_map_time_to_lsn('smallest greater than or equal', '<local time>')` and `@to` with
  `sys.fn_cdc_map_time_to_lsn('largest less than or equal', '<local time>')`.
- In an update row, a large column (`MosaicShape`, `VolumeShape`, `Overlay`, `Tags`) that the update did not
  change may be empty. Take its value from the latest earlier row of the same `ID` that has one.

The same history without the before half: `EXEC SelectStructureLocationChangeLog @structure_ID = <structure number>`.

## 3. Read the history of the structure itself

% check: skip needs the SQL Server

```sql
DECLARE @structure bigint = <structure number>;
SELECT sys.fn_cdc_map_lsn_to_time(__$start_lsn) AS changed_at, __$operation AS op,
       ID, TypeID, ParentID, Label, Notes, Verified, Confidence, Username
  FROM cdc.fn_cdc_get_all_changes_Structure(sys.fn_cdc_get_min_lsn('Structure'), sys.fn_cdc_get_max_lsn(), N'all update old')
  WHERE ID = @structure OR ParentID = @structure
  ORDER BY __$start_lsn, __$seqval, __$operation;
```

`ParentID = @structure` adds its child structures (its synapses and gap junctions). For links, query
`cdc.fn_cdc_get_all_changes_StructureLink` (`SourceID`, `TargetID`) and `cdc.fn_cdc_get_all_changes_LocationLink`
(`A`, `B`) the same way, with their own capture instance name in `sys.fn_cdc_get_min_lsn`.

## 4. Find what a bad edit removed

The rows a delete removed, as they were at that moment. Set the time a little before the time the reporter gave,
in the SQL Server's local time:

% check: skip needs the SQL Server

```sql
DECLARE @from binary(10) = sys.fn_cdc_map_time_to_lsn('smallest greater than or equal', '<local time>');
SELECT sys.fn_cdc_map_lsn_to_time(__$start_lsn) AS deleted_at, ID, ParentID, Z, Username
  FROM cdc.fn_cdc_get_all_changes_Location(@from, sys.fn_cdc_get_max_lsn(), N'all')
  WHERE __$operation = 1
  ORDER BY __$start_lsn;
```

Do the same for `Structure`, `StructureLink` and `LocationLink`. Compare the IDs with `DeletedStructures`,
`DeletedLocations` and `DeletedLocationLinks`, which hold the IDs and UTC times of deletes but not the rows.

## 5. Save what you found

Copy the rows to a table of their own, so later steps don't depend on the capture tables:

% check: skip needs the SQL Server

```sql
SELECT * INTO dbo.Recovered_<yyyymmdd>_Location
  FROM cdc.fn_cdc_get_all_changes_Location(<from>, <to>, N'all')
  WHERE __$operation = 1 AND ParentID IN (<structure numbers>);
```

Send the operator the structure numbers, the row counts per table and the time range. Don't send the rows in chat:
they hold user names.

## 6. Put rows back

Putting rows back is the copy-back of
[Restore one volume's annotation database, step 7](restore-a-volume-annotation-database.md), with the saved
`Recovered_*` tables as the source instead of a restored copy: same table order, same `IDENTITY_INSERT`, only IDs
the live database doesn't have, a trial on a restored copy first, and James reads the SQL before it runs on the live
database. Then rebuild the correction maps and have the reporter check the structures in Viking (step 8 there).

To keep the history in a restored copy too, restore it with `KEEP_CDC` on the final `RESTORE` (the one `WITH
RECOVERY`).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `Invalid object name 'cdc.change_tables'.` | Capture is off for this database (never on, or lost in a restore without `KEEP_CDC`). | No history; restore a backup instead. |
| `Invalid object name 'cdc.fn_cdc_get_all_changes_Location'.` | No capture instance by that name. | Use a name from step 1's `capture_instance` column. |
| `An insufficient number of arguments were supplied for the procedure or function cdc.fn_cdc_get_all_changes_ ...` | SQL Server's message for an LSN range outside the captured history, for example a time before `history_starts`. | Use `sys.fn_cdc_get_min_lsn('<instance>')` as the start, or a later time. |
| A permission error, or no rows although the structure was edited | Your login is not in `ChangeTracker` or `db_owner`; or the edit is older than `history_starts`. | Add your login to the role (database owner), or check `history_starts`. |
| No changes after a certain date; `log_reuse_wait_desc` is `REPLICATION` | The capture job or the SQL Server Agent stopped. The transaction log grows until it runs again. | Start the SQL Server Agent and the `cdc.<db>_capture` job (`sys.sp_cdc_start_job`). |
| `X`, `Y`, `Radius` are always empty | Computed columns are never captured. | Use `MosaicShape.STCentroid()` and the shapes. |
| `Width` is missing from the history | Added after `Location` capture was turned on (`DBVersion` 50). | Not recoverable from capture; use a backup. |
