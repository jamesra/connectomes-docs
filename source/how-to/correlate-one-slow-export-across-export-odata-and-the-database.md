---
page-kind: how-to
sources:
  - "Viking:Servers/DataExport/Controllers/NetworkController.cs (ODataURL; dot uses the graph, tlp and gml the graph with spatial data)"
  - "Viking:AnnotationVizLibODataClient/ODataNeuronFactory.cs (StructureTypes, then Network, NetworkChildStructures and NetworkLinks in parallel)"
  - "Viking:AnnotationVizLibODataClient/ODataSpatialDataFactory.cs (NetworkSpatialData and NetworkEdgeSpatialData)"
  - "Viking:AnnotationVizLibODataClient/ODataMorphologyFactory.cs (Scale; Structures, Locations and StructureLocationLinks per structure, at most 4 in flight, VIKING_ODATA_MAX_CONCURRENT; ExecuteAllPagesWithRetry: 5 attempts on 502, 503, 504, Bad Gateway, Gateway Time-out or 'timed out', waits 500 x attempt^2 ms, Console.WriteLine 'OData transient failure (attempt n/5), retry in <ms>ms: ...'; since Viking d25bee825)"
  - "Viking:AnnotationVizLibODataClient/ODataMotifFactory.cs (StructureTypes, StructureLinks, Structures in batches)"
  - "Viking:Servers/ConnectomeODataV4/Controllers/StructuresController.cs, StructureLinksController.cs, StructureSpatialCachesController.cs (Network* routes call stored procedures through EF6)"
  - "Viking:Servers/ConnectomeDataModel/Model/ConnectomeEntities.cs (SelectNetworkStructures and the other network procedures)"
  - "Viking:Servers/AnnotationDatabase/dbo/Stored Procedures/SelectNetworkStructures.sql, SelectNetworkChildStructures.sql, SelectNetworkStructureLinks.sql, SelectNetworkStructureSpatialData.sql, SelectNetworkChildStructureSpatialData.sql"
  - "Viking:Servers/ConnectomeODataV4/Global.asax.cs (logger: AddConsole only)"
  - "Viking:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql (DBVersion 82: Query Store on, 10-minute intervals, stale after 30 days, at most 1000 MB, flush every 3000 s)"
  - "Microsoft Learn: sys.query_store_runtime_stats, sys.query_store_runtime_stats_interval, sys.query_store_query (VIEW DATABASE STATE; VIEW DATABASE PERFORMANCE STATE from SQL Server 2022; durations in microseconds; execution_type 0 Regular, 3 Aborted, 4 Exception; in-memory and flushed rows for the current interval; object_id only for statements in a module)"
  - "RC1 OData, 2026-12-07: the three $count URLs in step 5 answered 200 (333 cells, 5475 child structures, 1518 locations for cell 180)."
  - "Not run: the IIS host scripts (no session on the host) and the Query Store query (no SQL login on any volume's database for this page; the run on the local test SQL Server was not allowed)."
---

(correlate-slow-export)=

# Correlate one slow export across Export, OData and the database by time

Follow one slow Export download from its IIS line to the OData calls it made and the database's statistics for the
same minutes, and say where the time went. Every step reads only.

A scientist who waits twenty minutes for a Network or Morphology export of a few cells needs one of three answers:
the export asked for more than it looked (many cells, thousands of locations), the database was slow for everyone at
that time, or one hop between Export and OData retried or stalled. Each has a different fix, and only the first one is
theirs.

There is no request ID shared by Export, OData and SQL Server. The only key across them is **time**, so every step
works in UTC ([What each server log records, and what it never records](../explanation/what-each-server-log-records-and-what-it-never-records.md)).

This page puts other pages together and adds the timeline and the database side:

- Reading one IIS line: [Read the IIS W3C log for one OData or Export request](read-the-iis-w3c-log-for-one-odata-or-export-request.md).
- Reading Export's own file: [Read the Export service's log for one failed export](read-the-export-services-log-for-one-failed-export.md).
- An export that **failed** rather than was slow: start on that page.

```{important}
The IIS host steps run there in PowerShell 7 as administrator, or on copies of the log files. They were **not** run
on the IIS host for this page. Step 6 needs a person with read access to Query Store on the volume's database; it was
**not** run on any volume's database. Report what differs to the Docs session.
```

(correlate-slow-export-line)=

## 1. Find the Export line and its window

Run steps 1 to 3 of [Read the IIS W3C log for one OData or Export request](read-the-iis-w3c-log-for-one-odata-or-export-request.md)
with `$path = '/<volume>/Export'`, and set `$hit` to the export's row.

The line's time is when the export **ended**, in UTC. It started `time-taken` milliseconds earlier:

% check: skip runs on the IIS host
```powershell
$end   = [datetime]"$($hit.date) $($hit.time)"
$start = $end - [timespan]::FromMilliseconds([int]$hit.'time-taken')
"Export {0}  {1:HH:mm:ss} to {2:HH:mm:ss} UTC  ({3:n0} s)" -f $hit.'cs-uri-stem', $start, $end, ([int]$hit.'time-taken' / 1000)
```

The file holds the local (Pacific) day, the times inside are UTC
([step 2 of that page](read-iis-log-one-request-file)). A long export near 16:00 Pacific can start in one file and end
in the next; the step 3 script reads both.

(correlate-slow-export-odata)=

## 2. List the OData calls inside the window

Export reads the volume through its OData, so its OData requests are in the same IIS log. Set the window from step 1
and run the step 3 script of the IIS page again from its `Import-Module` line, as in
[its step 7](read-iis-log-one-request-export).

Then put the rows on one timeline, each with its own start time, so overlaps and gaps show:

% check: skip runs on the IIS host
```powershell
$hits | ForEach-Object {
  $e = [datetime]"$($_.date) $($_.time)"
  [pscustomobject]@{
    Start  = ($e - [timespan]::FromMilliseconds([int]$_.'time-taken')).ToString('HH:mm:ss')
    End    = $e.ToString('HH:mm:ss')
    Sec    = [math]::Round([int]$_.'time-taken' / 1000, 1)
    Status = "$($_.'sc-status').$($_.'sc-substatus')"
    Win32  = $_.'sc-win32-status'
    From   = $_.'c-ip'
    Path   = $_.'cs-uri-stem'
  }
} | Sort-Object Start | Format-Table -AutoSize
```

Keep the rows whose `From` is the address the export's own OData calls come from
([Who calls a volume's OData](../reference/who-calls-a-volumes-odata.md)); the others are other callers at the same
time. Each export kind makes its own calls:

| Export | OData calls in the IIS log (`/<volume>/OData/...`) | Shape on the timeline |
|---|---|---|
| Network `dot` | `StructureTypes`, then `Network(IDs=...,Hops=...)`, `NetworkChildStructures(...)`, `NetworkLinks(...)` | The three network calls start together; the export ends soon after the slowest. |
| Network `tlp`, `gml` | As `dot`, plus `NetworkSpatialData(...)` and `NetworkEdgeSpatialData(...)` | As above. |
| Morphology | `Scale`, `Structures`, `Locations`, and one `StructureLocationLinks(...)` per structure with two or more locations | Many short calls, at most four at a time (`VIKING_ODATA_MAX_CONCURRENT` on the IIS host changes that). |
| Motif (whole volume) | `StructureTypes`, `StructureLinks`, `Structures` in batches | A few long calls; stopped at 5 minutes from Viking 9a8ebb44 ([Export page, step 1](read-export-log-request)). |

Paged answers are one row per page (`$skip` or a `nextLink`), so one call can be several rows.

(correlate-slow-export-retries)=

## 3. Look for retries in Export's file

From Viking d25bee825, Morphology retries an OData call that answered 502, 503 or 504 or timed out, up to five
attempts, waiting 0.5, 2, 4.5 and 8 seconds between them. Each retry writes one plain line to Export's stdout file,
with no level header and no time, so the entry script on the Export page skips it. Find the file for the export's
time with [step 3 of the Export page](read-export-log-file) (`$dir` and `$file` as there), then:

% check: skip runs on the IIS host
```powershell
Select-String -Path $file -Pattern 'OData (continuation )?transient failure' | ForEach-Object { $_.Line.Trim() }
```

A retry line reads `OData transient failure (attempt 2/5), retry in 2000ms: <message>`. On the timeline, the same
OData path then shows twice or more, the first with a 5xx status.

(correlate-slow-export-where)=

## 4. Say where the time went

Compare the export's seconds (step 1) with the OData rows (step 2):

| Timeline | Where the time went | Next |
|---|---|---|
| One or more OData rows nearly as long as the export | In OData, so in the query or the database | Steps 5 and 6. |
| OData rows short, few, and the export much longer | Inside Export after the data arrived (building the file, for Morphology also the section-correction service, which is not in this log), or sending a large file to a slow caller: `time-taken` ends at the last byte sent | `sc-bytes` on the Export line, if logged. A [`warn` correction entry](read-export-log-messages) in Export's file points at the correction service. |
| Retry lines (step 3), and 5xx OData rows | OData refused or dropped calls under load; each retry adds its wait | Other callers in the same minutes ([Who calls a volume's OData](../reference/who-calls-a-volumes-odata.md)); [Check the IIS host's health](check-the-iis-host.md), steps 1 and 4. |
| Many rows from other callers overlapping the export | The host or database was busy | Step 6 shows whether every query was slow then. |
| Export line `200.0` with `sc-win32-status` `64` | The caller gave up before the file was ready | Their time-out was shorter than the export; give them step 5's numbers. |

(correlate-slow-export-size)=

## 5. Size the request through OData

Anyone can do this from a browser, with no login: count what the export had to read. Take the `ids` and `hops` from
the Export line's `cs-uri-query` (for a POST, ask the scientist for the list). For cell 180 of RC1, one hop:

- Cells in the network: [`Network(IDs=[180],Hops=1)?$select=ID&$count=true&$top=0`](https://websvc.codepharm.net/RC1/OData/Network(IDs=%5B180%5D,Hops=1)?$select=ID&$count=true&$top=0)
- Their child structures (synapses, gap junctions): [`NetworkChildStructures(IDs=[180],Hops=1)?$select=ID&$count=true&$top=0`](https://websvc.codepharm.net/RC1/OData/NetworkChildStructures(IDs=%5B180%5D,Hops=1)?$select=ID&$count=true&$top=0)
- Locations of one cell (Morphology reads these): [`Locations?$filter=ParentID eq 180&$count=true&$top=0`](https://websvc.codepharm.net/RC1/OData/Locations?$filter=ParentID%20eq%20180&$count=true&$top=0)

Each answer's `@odata.count` is the number of rows. On 2026-12-07 these were 333 cells, 5475 child structures and
1518 locations. Two hops instead of one multiplies the network many times over: a slow export with `hops=2` or more is
usually its size. Tell the scientist the counts and suggest fewer hops or fewer seed cells.

(correlate-slow-export-db)=

## 6. Read the database's statistics for the same minutes (untested)

The volume's annotation database records, per 10-minute interval, how often each query ran and how long it took
(Query Store, turned on by schema step 82). It holds no line per request, no caller and no parameters, so it answers
one question: **were OData's queries slow for everyone in those minutes, or only this one?**

Reading it needs `VIEW DATABASE STATE` on that one database (`VIEW DATABASE PERFORMANCE STATE` from SQL Server 2022),
not an administrator role. Operators have no SQL login ([Check a volume's annotation schema version](check-a-volumes-annotation-schema-version-before-publishing-it.md),
"Who does what"): send this query, the database name and the UTC window from step 1 to the database owner.

% check: skip needs the volume's annotation database and a Query Store read permission
```sql
DECLARE @from datetimeoffset = '2026-12-06 15:20:00 +00:00';   -- export start, UTC
DECLARE @to   datetimeoffset = '2026-12-06 15:42:00 +00:00';   -- export end, UTC
SELECT TOP 15
  CONVERT(char(16), SWITCHOFFSET(i.start_time, '+00:00'), 120) AS interval_utc,
  COALESCE(OBJECT_NAME(q.object_id), '(ad hoc)')               AS [object],
  rs.execution_type_desc                                       AS outcome,
  SUM(rs.count_executions)                                     AS runs,
  CAST(MAX(rs.max_duration) / 1000 AS int)                     AS max_ms,
  CAST(SUM(rs.avg_duration * rs.count_executions) / 1000 AS bigint) AS total_ms,
  LEFT(REPLACE(REPLACE(t.query_sql_text, CHAR(13), ' '), CHAR(10), ' '), 80) AS query_start
FROM sys.query_store_runtime_stats rs
JOIN sys.query_store_runtime_stats_interval i ON i.runtime_stats_interval_id = rs.runtime_stats_interval_id
JOIN sys.query_store_plan p       ON p.plan_id = rs.plan_id
JOIN sys.query_store_query q      ON q.query_id = p.query_id
JOIN sys.query_store_query_text t ON t.query_text_id = q.query_text_id
WHERE i.start_time < @to AND i.end_time > @from
GROUP BY i.start_time, q.object_id, rs.execution_type_desc, t.query_sql_text
ORDER BY total_ms DESC;
```

Read the answer:

- **`object`** names the stored procedure for the network calls: `SelectNetworkStructures`,
  `SelectNetworkChildStructures`, `SelectNetworkStructureLinks`, `SelectNetworkStructureSpatialData`,
  `SelectNetworkChildStructureSpatialData`. Morphology's and Motif's queries are built by OData and show as
  `(ad hoc)`; `query_start` shows the table.
- **`max_ms`** close to the export's slowest OData row (step 2): the database was where the time went.
- **The same procedure in the intervals before and after** with a much lower `max_ms`: only this request was slow,
  which points back at its size (step 5).
- **Every row slow in that interval**: the database was busy for everyone; other callers' rows in step 2 say who.
- **`outcome` `Aborted`**: a query stopped because its caller went away, for example Export's OData call cancelled.

An interval is 10 minutes, so a short export shares its row with everything else in those minutes. Query Store drops
queries not run for 30 days and stops at 1000 MB; an older export cannot be read.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| No OData rows at all in the window | Export's `ODataURL` points at another volume or another host's OData | [Diagnose and repair a volume's Export application](diagnose-and-repair-a-volumes-export-application.md), `volume-mismatch`. |
| OData rows end after the Export line | The caller left, Export stopped waiting, and OData finished its queries anyway | Normal after a cancelled export; those OData rows often show `sc-win32-status` `64` or `995`. Widen `$minutes` to see them. |
| Step 6 stops with a permission error | The person running it lacks the read permission | The database owner runs it, or grants `VIEW DATABASE STATE` on that database to someone who will. |
| Step 6 returns no rows | Query Store is off or read-only on that database (schema step 82 missing, or it reached its size limit) | Ask the database owner for `SELECT actual_state_desc FROM sys.database_query_store_options;`. Turning it on is a database change for James. |
| Times in the database and the IIS log are minutes apart | One host's clock has drifted | [Clock sync on the hosts](../explanation/clock-sync-on-the-hosts-and-what-a-skewed-clock-breaks.md). |

## Related

- [Export annotations](export-annotations.md): the export URLs and their parameters.
- [Query annotations with OData](query-annotations-with-odata.md): more counting queries.
- [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md): which service and log to start with.
