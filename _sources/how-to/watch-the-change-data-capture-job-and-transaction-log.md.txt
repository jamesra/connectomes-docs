---
page-kind: how-to
sources:
  - Viking:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql
  - Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql
  - Viking:Servers/AnnotationDatabase/dbo/Tables/Structure.sql
---

# Watch the change-data-capture job and transaction log

A weekly read-only check, run by the database owner, that each volume's change-data-capture job is running, its
transaction log is not growing without bound, and the captured history still fits on the disk.

```{important}
Untested. No agent can reach the annotation SQL Server (a sign-in from the [dev box](../reference/host-layout.md#dev-box) was refused), so these
queries were written from `CreateUpdateDatabase.sql` (Viking `dev`) and standard SQL Server views, not run on a live
volume. Every query only reads. The database owner runs them; fixes that change the server are theirs too.
```

Every edit an annotator makes is written to the volume's transaction log first. Change data capture (set up by
`DBVersion` 18 and 27, see [Recover annotation history](recover-annotation-history-from-change-data-capture.md),
"What is captured") reads that log with a SQL Server Agent job and copies each change into `cdc.*` tables. Two
things follow:

- **While the capture job is stopped or behind, the log cannot be reused**, even in the `SIMPLE` recovery model that
  `CreateUpdateDatabase.sql` sets. The log file grows until the disk is full; then the database refuses every write,
  and annotators' saves fail.
- **The captured history is never deleted.** The schema script drops the capture cleanup job (`DBVersion` 20 and
  27) so the history of every tracing is kept. The `cdc.*` tables grow with every edit, for ever.

This page is an addition to [Check the services each day](check-the-services-each-day.md). Once a week is enough
unless step 1 shows a problem.

## 1. Is any log waiting on capture?

On the annotation SQL Server, in any database:

% check: skip needs the SQL Server
```sql
SELECT name, recovery_model_desc, is_cdc_enabled, log_reuse_wait_desc
  FROM sys.databases
 WHERE is_cdc_enabled = 1
 ORDER BY name;
```

One row per volume with capture on. Read `log_reuse_wait_desc`:

| Value | Means | Act |
|---|---|---|
| `NOTHING`, `CHECKPOINT` | Normal. | None. |
| `ACTIVE_TRANSACTION` | A long transaction is open (a big merge, a schema update). | Normal for minutes; if it lasts hours, find the session (`sys.dm_tran_active_transactions`). |
| `LOG_BACKUP` | The database is in `FULL` recovery and waits for a log backup. | Normal between log backups. If it persists, no log backups run: set them up with [Back up the annotation transaction log](back-up-the-annotation-transaction-log.md). `CreateUpdateDatabase.sql` creates volumes in `SIMPLE`. |
| `REPLICATION` | The capture job is stopped or behind. | Steps 2 and 3. |

## 2. How full is each log?

% check: skip needs the SQL Server
```sql
DBCC SQLPERF(LOGSPACE);
```

One row per database: `Log Size (MB)` and `Log Space Used (%)`. Note the sizes each week. A log that only grows,
or sits above about 80 % used with `REPLICATION` in step 1, is filling.

## 3. Is the capture job running, and keeping up?

The SQL Server Agent runs the capture job; if the Agent is stopped, nothing is captured:

% check: skip needs the SQL Server
```sql
SELECT servicename, status_desc, last_startup_time FROM sys.dm_server_services;
```

Normal: the `SQL Server Agent (...)` row is `Running`.

Each volume has a job named `cdc.<database>_capture` that runs all the time:

% check: skip needs the SQL Server
```sql
SELECT j.name, ja.start_execution_date, ja.stop_execution_date
  FROM msdb.dbo.sysjobs j
  JOIN msdb.dbo.sysjobactivity ja ON ja.job_id = j.job_id
 WHERE j.name LIKE 'cdc.%[_]capture'
   AND ja.session_id = (SELECT MAX(session_id) FROM msdb.dbo.syssessions)
 ORDER BY j.name;
```

Normal: a `start_execution_date` and an empty `stop_execution_date` (running). A `stop_execution_date` means the
job ended; a volume with no row has no capture job.

Then, in each volume's database, the last few log scans:

% check: skip needs the SQL Server
```sql
SELECT TOP (5) session_id, start_time, end_time, tran_count, latency, error_count
  FROM sys.dm_cdc_log_scan_sessions
 ORDER BY session_id DESC;
SELECT TOP (5) session_id, entry_time, error_number, error_message
  FROM sys.dm_cdc_errors
 ORDER BY entry_time DESC;
```

Normal: recent `end_time` (the job scans every few seconds while edits arrive), `latency` (seconds between a change
and its capture) small, `error_count` 0, and no recent rows in `sys.dm_cdc_errors`. These views are reset when SQL
Server restarts.

## 4. How big is the captured history?

In each volume's database:

% check: skip needs the SQL Server
```sql
SELECT OBJECT_NAME(ps.object_id) AS change_table,
       SUM(ps.reserved_page_count) * 8 / 1024 AS reserved_mb,
       SUM(CASE WHEN ps.index_id IN (0, 1) THEN ps.row_count ELSE 0 END) AS change_rows
  FROM sys.dm_db_partition_stats ps
 WHERE OBJECT_SCHEMA_NAME(ps.object_id) = 'cdc'
 GROUP BY ps.object_id
 ORDER BY reserved_mb DESC;
```

The largest is usually `Location_CT` (every shape edit). Record the total each week and compare it with the free
space on the data drive. Do not add a cleanup job or delete rows to save space: that destroys the edit history
annotators may need back. A growing history is a disk-space decision for the lab lead.

## When something is wrong

Only the database owner changes the server.

| What you see | Cause | Fix |
|---|---|---|
| `log_reuse_wait_desc` = `REPLICATION`, Agent `Stopped` | SQL Server Agent not running (often after a server restart with the Agent set to manual start). | Start the Agent and set it to start automatically; the capture jobs resume and the log is reused again. |
| `REPLICATION`, Agent running, the capture job has a `stop_execution_date` | The capture job stopped. | In that database: `EXEC sys.sp_cdc_start_job @job_type = N'capture';` |
| Recent rows in `sys.dm_cdc_errors` | Capture failed on a log record. | Read `error_message`; fix that first, then start the job. |
| `The transaction log for database '<db>' is full due to 'REPLICATION' and the holdup lsn is (<lsn>).` (error 9002; SQL Server 2019 and older end after `'REPLICATION'.`) in the SQL Server log or in Viking save errors | The log filled while capture was stopped. | Free or add space on the log drive, then start the Agent or job as above. Do not switch capture off to free the log: that deletes the volume's history. |
| `The transaction log for database '<db>' is full due to 'LOG_BACKUP'.` | `FULL` recovery with no log backups. | The database owner takes a log backup (`BACKUP LOG [<db>] TO DISK = N'<file>.trn'`), then decides between regular log backups and the `SIMPLE` model `CreateUpdateDatabase.sql` sets. |
| `cdc` tables near the free disk space | History kept for ever by design. | Ask the lab lead before anything is removed. |

To read the captured history itself, see
[Recover annotation history from change data capture](recover-annotation-history-from-change-data-capture.md).
