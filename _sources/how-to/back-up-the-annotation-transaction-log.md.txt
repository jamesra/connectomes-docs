---
page-kind: how-to
sources:
  - Viking:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql
  - Viking:Documentation/source/deployment/sql.rst
  - Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql
---

# Back up the annotation transaction log and set a schedule

Set up scheduled full and transaction-log backups of the annotation databases, so a volume can be put back to any
minute, not only to last night; check the schedule runs; and restore to a point in time.

```{important}
Untested on the annotation SQL Server: no agent can sign in to it, and these steps change it, so only its owner runs
them. The read-only queries were run on the local test SQL Server (SQL Server 2022, database `AnnotationTest`), and
the error messages are SQL Server's own (`sys.messages`). The backup and restore commands are standard SQL Server;
the schedule is a starting point for the database owner to adjust.
```

The annotation databases hold every cell, synapse and gap junction annotators traced. A nightly full backup alone
loses up to a day of tracing when a database is lost or a bad edit must be undone. Log backups cut that to minutes,
and let [Restore one volume's annotation database](restore-a-volume-annotation-database.md) stop just before a bad
edit instead of at last night's backup. What else to back up: [Back up the server data](back-up-the-server-data.md).
Proving that backups restore: [Test a restore](test-a-restore.md).

## Why the databases need a change first

`CreateUpdateDatabase.sql` creates every volume's database in the `SIMPLE` recovery model. In `SIMPLE`, SQL Server
reuses the log as soon as changes are written to the data file, so there is nothing to back up:
`BACKUP LOG` fails with `The statement BACKUP LOG is not allowed while the recovery model is SIMPLE.` Point-in-time
restore needs the `FULL` model, and in `FULL` the log is kept until a log backup copies it. So:

- **Log backups must run before the switch, and keep running.** Without them a `FULL` database's log grows until
  the disk is full; then every save in Viking fails ([Watch the change-data-capture job and transaction
  log](watch-the-change-data-capture-job-and-transaction-log.md), `LOG_BACKUP`).
- **Change data capture keeps working.** In `FULL`, a log record is reused only after both the capture job and a
  log backup have read it.
- **The script sets `SIMPLE` only when it creates a database**, not on upgrades. A volume added later starts in
  `SIMPLE` again; switch it as in step 3.

Whether to switch is the database owner's decision, made with the lab lead: it trades disk space for backup files
against how much tracing a failure may lose.

## 1. See where things stand (read-only)

On the annotation SQL Server, in any database:

% check: skip needs the SQL Server
```sql
SELECT d.name, d.recovery_model_desc, d.log_reuse_wait_desc,
       MAX(CASE WHEN b.type = 'D' THEN b.backup_finish_date END) AS last_full,
       MAX(CASE WHEN b.type = 'I' THEN b.backup_finish_date END) AS last_differential,
       MAX(CASE WHEN b.type = 'L' THEN b.backup_finish_date END) AS last_log
  FROM sys.databases d
  LEFT JOIN msdb.dbo.backupset b ON b.database_name = d.name
 WHERE d.database_id > 4
 GROUP BY d.name, d.recovery_model_desc, d.log_reuse_wait_desc
 ORDER BY d.name;
```

One row per database. Today every annotation database should show `SIMPLE` and an empty `last_log`. A `last_full`
that is empty or old means no full backup either. Times are the SQL Server's local time.

Check the SQL Server Agent runs; it runs both the backups below and change data capture:

% check: skip needs the SQL Server
```sql
SELECT servicename, status_desc, startup_type_desc FROM sys.dm_server_services;
```

Normal: the `SQL Server Agent (...)` row `Running` and `Automatic`.

## 2. Create the backup jobs

A starting schedule:

| Job | When | Keeps |
|---|---|---|
| `Viking backup: full` | Every night at 01:00 | 14 days on the SQL host |
| `Viking backup: log` | Every 15 minutes | 14 days on the SQL host |
| `Viking backup: cleanup` | Every night at 03:00 | Deletes files older than 15 days, and backup history older than 60 days |

Fifteen minutes is the most tracing a lost database would cost. The cleanup's 15 days is one day more than the
full backups are kept: a log backup is useful only after a full backup still on disk, and with nightly fulls none
of the logs it keeps is older than the oldest full. Copy the folder off the SQL host every night as well (to the
NAS or other storage); a backup on the same disk as the database is lost with it.

In SQL Server Management Studio, under **SQL Server Agent > Jobs > New Job**, create each job with one step and one
schedule. In every script set `<backup folder>` (it must exist; SQL Server does not create it) and `@list`, the
annotation databases, comma separated (`RC1,RC2,...`).

**Full** (step type Transact-SQL script, database `master`):

% check: skip needs the SQL Server
```sql
DECLARE @dir nvarchar(260) = N'<backup folder>\', @list nvarchar(max) = N'<db1>,<db2>';
DECLARE @stamp nvarchar(20) = FORMAT(SYSDATETIME(), 'yyyyMMdd_HHmmss');
DECLARE @db sysname, @sql nvarchar(max), @failed nvarchar(max) = N'';
DECLARE dbs CURSOR LOCAL FAST_FORWARD FOR
  SELECT d.name FROM sys.databases d JOIN STRING_SPLIT(@list, ',') s ON d.name = LTRIM(RTRIM(s.value))
   WHERE d.state_desc = 'ONLINE';
OPEN dbs; FETCH NEXT FROM dbs INTO @db;
WHILE @@FETCH_STATUS = 0
BEGIN
  SET @sql = N'BACKUP DATABASE ' + QUOTENAME(@db) + N' TO DISK = N''' + @dir + @db + N'_FULL_' + @stamp
           + N'.bak'' WITH CHECKSUM, COMPRESSION, INIT;';
  BEGIN TRY EXEC (@sql); END TRY
  BEGIN CATCH SET @failed += @db + N': ' + ERROR_MESSAGE() + NCHAR(10); END CATCH
  FETCH NEXT FROM dbs INTO @db;
END
CLOSE dbs; DEALLOCATE dbs;
IF @failed <> N'' THROW 50000, @failed, 1;
```

**Log**: the same script with two changes: the cursor also requires `AND d.recovery_model_desc = 'FULL'`, and the
backup line becomes

% check: skip needs the SQL Server
```sql
  SET @sql = N'BACKUP LOG ' + QUOTENAME(@db) + N' TO DISK = N''' + @dir + @db + N'_LOG_' + @stamp
           + N'.trn'' WITH CHECKSUM, COMPRESSION, INIT;';
```

The `FULL` filter lets the log job run before every database has been switched: it skips those still in `SIMPLE`.

**Cleanup**: two steps. First, step type PowerShell:

% check: skip runs in the SQL Server Agent
```powershell
Get-ChildItem '<backup folder>' -File |
  Where-Object { $_.Extension -in '.bak', '.trn' -and $_.LastWriteTime -lt (Get-Date).AddDays(-15) } |
  Remove-Item
```

Then a Transact-SQL step in `msdb`, so the backup history does not grow for ever:

% check: skip needs the SQL Server
```sql
DECLARE @before datetime = DATEADD(day, -60, GETDATE());
EXEC msdb.dbo.sp_delete_backuphistory @oldest_date = @before;
```

Run the full job once by hand (**Start Job at Step**) and check the files appear before going on.

## 3. Switch a database to FULL

One database at a time, after the log job exists and a full backup of that database has just run:

% check: skip needs the SQL Server
```sql
ALTER DATABASE [<db>] SET RECOVERY FULL;
```

Then start the full job by hand. Until a full backup is taken after the switch, the database still behaves as in
`SIMPLE` and the log job reports `BACKUP LOG cannot be performed because there is no current database backup.` for
it. Do the same for each new volume's database after `CreateUpdateDatabase.sql` creates it.

## 4. Check it runs (read-only)

Daily, or as part of [Check the services each day](check-the-services-each-day.md). The query in step 1 shows
`FULL`, a `last_full` within a day and a `last_log` within the last 15 minutes for every annotation database. The
jobs' last outcome:

% check: skip needs the SQL Server
```sql
SELECT j.name, j.enabled, h.run_date, h.run_time, h.run_status, h.message
  FROM msdb.dbo.sysjobs j
  OUTER APPLY (SELECT TOP (1) run_date, run_time, run_status, message
                 FROM msdb.dbo.sysjobhistory
                WHERE job_id = j.job_id AND step_id = 0
                ORDER BY instance_id DESC) h
 WHERE j.name LIKE 'Viking backup:%'
 ORDER BY j.name;
```

`run_status` 1 is success, 0 failure (the `message` says why). `run_date` and `run_time` are numbers
(`20261206`, `11500` = 01:15:00).

Check that a backup file can be read without restoring it:

% check: skip needs the SQL Server
```sql
RESTORE VERIFYONLY FROM DISK = N'<backup folder>\<db>_FULL_<stamp>.bak' WITH CHECKSUM;
RESTORE HEADERONLY FROM DISK = N'<backup folder>\<db>_LOG_<stamp>.trn';
```

`VERIFYONLY` ends with `The backup set on file 1 is valid.` It proves the file is readable, not that the data in it
is right; only [Test a restore](test-a-restore.md) proves that.

## 5. Restore to a point in time

The order of work, who decides, and how to put the data back are in
[Restore one volume's annotation database](restore-a-volume-annotation-database.md). These are the commands for its
step 5, by the database owner. Always restore a copy under a new name; never over the live database.

1. Back up the log once more, so the newest changes are in a file:

   % check: skip needs the SQL Server
   ```sql
   BACKUP LOG [<db>] TO DISK = N'<backup folder>\<db>_LOG_tail.trn' WITH CHECKSUM, INIT;
   ```

2. List the files to restore: the last full backup before the restore point, then every log backup after it, in
   order. `@stopat` is the restore point in the SQL Server's local time:

   % check: skip needs the SQL Server
   ```sql
   DECLARE @db sysname = N'<db>', @stopat datetime = '<yyyy-mm-ddThh:mm:ss>';
   DECLARE @full_id int, @full_lsn numeric(25, 0);
   SELECT TOP (1) @full_id = backup_set_id, @full_lsn = last_lsn
     FROM msdb.dbo.backupset
    WHERE database_name = @db AND type = 'D' AND backup_finish_date <= @stopat
    ORDER BY backup_finish_date DESC;
   SELECT b.type, b.backup_finish_date, b.first_lsn, b.last_lsn, m.physical_device_name
     FROM msdb.dbo.backupset b
     JOIN msdb.dbo.backupmediafamily m ON m.media_set_id = b.media_set_id
    WHERE b.database_name = @db
      AND (b.backup_set_id = @full_id OR (b.type = 'L' AND b.last_lsn > @full_lsn))
    ORDER BY b.backup_set_id;
   ```

   You need the logs up to and including the first one that finished after `@stopat`. Each log's `first_lsn` equals
   the previous one's `last_lsn`; a gap means a file is missing.
3. Restore the full backup without recovering, then each log in order, the last with `STOPAT`:

   % check: skip needs the SQL Server
   ```sql
   RESTORE DATABASE [<db>_restore] FROM DISK = N'<full>.bak'
     WITH MOVE N'<data file>' TO N'<data folder>\<db>_restore.mdf',
          MOVE N'<log file>' TO N'<data folder>\<db>_restore_log.ldf', NORECOVERY, CHECKSUM;
   RESTORE LOG [<db>_restore] FROM DISK = N'<log 1>.trn' WITH NORECOVERY;
   -- ... every log in order ...
   RESTORE LOG [<db>_restore] FROM DISK = N'<last log>.trn'
     WITH STOPAT = '<yyyy-mm-ddThh:mm:ss>', RECOVERY, KEEP_CDC;
   ```

   `RESTORE FILELISTONLY FROM DISK = N'<full>.bak'` gives `<data file>` and `<log file>` (the `LogicalName`
   column).

`KEEP_CDC` keeps the copy's edit history (the `cdc.*` tables). Without it, a database restored under another name
or on another server loses its change-data-capture tables, and with them the history
[Recover annotation history](recover-annotation-history-from-change-data-capture.md) reads. It is allowed only on
the step that recovers the database. It does not create a capture job: if the copy later replaces the live database,
run `EXEC sys.sp_cdc_add_job @job_type = N'capture';` in it. Do not add a cleanup job; the schema drops it on
purpose so the history is kept.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `The statement BACKUP LOG is not allowed while the recovery model is SIMPLE. Use BACKUP DATABASE or change the recovery model using ALTER DATABASE.` | The database is still `SIMPLE`. | Step 3, or leave it out of the log job (the `FULL` filter does). |
| `BACKUP LOG cannot be performed because there is no current database backup.` | Switched to `FULL` without a full backup since. | Run the full job by hand. |
| `Cannot open backup device '<file>'. Operating system error 3(...)` | `<backup folder>` does not exist, or the SQL Server service account cannot write to it. | Create the folder; give the service account write access. |
| `The transaction log for database '<db>' is full due to 'LOG_BACKUP' ...` | `FULL` with the log job stopped or failing. | Step 4; start the log job. The log is reused after the next log backup. |
| `The log in this backup set begins at LSN <n>, which is too recent to apply to the database. ...` | A log backup was skipped or is missing. | Apply every log from the list in step 5.2, in order. |
| `The STOPAT clause specifies a point too early to allow this backup set to be restored. ...` | The full backup is newer than the restore point. | Use an older full backup. |
| `This backup set cannot be applied because it is on a recovery path that is inconsistent with the database. ...` | A log from another chain (for example after an earlier restore). | Use the files the step 5.2 query lists. |
| `SQL Server cannot load database '<db>' because Change Data Capture is enabled. ...` | `KEEP_CDC` on an edition without change data capture (Express, Web). | Restore on a Developer, Standard or Enterprise server. |
