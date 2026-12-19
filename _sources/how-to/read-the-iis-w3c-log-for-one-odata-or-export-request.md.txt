---
page-kind: how-to
sources:
  - "Microsoft Learn: IIS <logFile> (logExtFileFlags defaults; W3C time stamps are UTC whatever localTimeRollover says; TimeTaken starts when HTTP.sys receives the first byte and stops at the last send completion, not across the network; from the February 2026 Windows update BytesRecv and BytesSent are default on Windows 11 and Windows Server 2019 and later)"
  - "Microsoft Learn: HTTP status codes in IIS (KB 943891: 400.x, 401.x not in the log, 403.x, 404.0-404.20, 500.0, 500.11-500.19, 503.0, 503.2)"
  - "Microsoft Learn: Troubleshooting 502 errors in ARR (sc-win32-status 64, ERROR_NETNAME_DELETED: the client disconnected before the request completed)"
  - "Windows net helpmsg 64, 121, 995, 1236 (run on the dev box 2026-12-07)"
  - Viking:Servers/DataExport/web.config
  - "Viking:Servers/DataExport/Controllers/NetworkController.cs, MorphologyController.cs, MotifController.cs (GET and POST routes per format)"
  - "Viking:Servers/DataExport/Utils/RequestVariables.cs (ids from id, ids, $id, $ids in the query, or from the POST body)"
  - Viking:Servers/DataExport/appsettings.json
  - Viking:Servers/ConnectomeODataV4/Web.config
  - "No IIS log was reachable read-only for this page: the field order and example lines follow the W3C header IIS writes by default, with documentation addresses. The commands were not run on the IIS host."
---

(read-iis-log-one-request)=

# Read the IIS W3C log for one OData or Export request

Find the one line in the {term}`IIS` host's request log that belongs to a scientist's failed or slow OData query or Export
download, and read its status, sub-status, Windows status and time taken.

An analysis that reads a volume's cells and synapses through OData or Export is only as complete as the answers it
got. One line in the IIS log says whether a query failed on the server, was refused before it ran, or finished on the
server after the script had given up, and how long the server worked on it. That tells you whether the scientist
should re-run, shorten the query, or wait for a fix.

Other pages cover the log as a whole: [Check the IIS host's health](check-the-iis-host.md), step 3, counts the
500s; [Who calls a volume's OData](../reference/who-calls-a-volumes-odata.md) sums requests by caller and explains
each field and why `c-ip` rarely names the caller. This page is for one request.

```{important}
Every step reads only. The commands run on the IIS host in PowerShell 7 as administrator, or on a copy of a log
file someone took from it; nothing changes IIS. They were written from Microsoft's documentation of the log and
were **not** run on the IIS host for this page: report what differs to the Docs session.
```

(read-iis-log-one-request-facts)=

## 1. Get the facts from the person who saw it

- **The exact URL**, as their script or browser sent it: volume, `OData` or `Export`, entity set or export kind.
- **The time**, with their time zone. IIS writes UTC ([Find the log line behind a reported
  failure](find-the-log-line-behind-a-failure.md), step 1, converts it).
- **What they got**: the HTTP status, the error text, a time-out in their script, or a file that was cut short.
- **The program** (Python `requests`, `urllib`, a browser, Viking): it shows in `cs(User-Agent)`.

If they used the [Export Portal](deploy-and-check-the-export-portal.md), the URL is the one it built; ask them to
copy it from the browser's address bar.

(read-iis-log-one-request-file)=

## 2. Pick the file

IIS writes one file per site per day, `u_ex<yymmdd>.log`, under `C:\inetpub\logs\LogFiles\W3SVC<site id>` (the
site's own folder setting can move it; the script below reads it from IIS). The times inside are UTC, but on the
volume server the file rolls over at **local** (Pacific) midnight: `u_ex261205.log` holds UTC 2026-12-05 08:00 to
2026-12-06 07:59, so a request at 17:30 Pacific on 6 December is in `u_ex261206.log`.

IIS writes lines in batches, so a request from the last minute may not be in the file yet.

(read-iis-log-one-request-find)=

## 3. Find the line

Set the first three lines: the UTC time, how many minutes either side to read, and the start of the path. The
script reads the `#Fields:` header of each file (IIS writes a new one whenever the logged fields change), so it
works whatever order the fields are in. It opens today's file shared, because IIS keeps it open.

% check: skip runs on the IIS host
```powershell
$when = [datetime]'2026-12-06 15:41:00'   # UTC
$minutes = 5
$path = '/RC1/OData/Locations'            # or '/RC1/Export/Network'
Import-Module WebAdministration
$s = Get-Website 'Default Web Site'
$logDir = Join-Path ([Environment]::ExpandEnvironmentVariables($s.logFile.directory)) "W3SVC$($s.id)"
$days = $when.AddMinutes(-$minutes), $when.AddMinutes($minutes) | ForEach-Object { 'u_ex{0:yyMMdd}.log' -f $_ } | Sort-Object -Unique
$hits = foreach ($name in $days) {
  $file = Join-Path $logDir $name
  if (-not (Test-Path $file)) { continue }
  $f = $null
  $reader = [IO.StreamReader]::new([IO.FileStream]::new($file, 'Open', 'Read', 'ReadWrite'))
  while ($null -ne ($line = $reader.ReadLine())) {
    if ($line.StartsWith('#Fields: ')) { $names = $line.Substring(9).Split(' '); continue }
    if ($line.StartsWith('#')) { continue }
    $v = $line.Split(' ')
    $row = [ordered]@{}
    for ($i = 0; $i -lt $names.Count; $i++) { $row[$names[$i]] = $v[$i] }
    $end = [datetime]"$($row['date']) $($row['time'])"
    if ([math]::Abs(($end - $when).TotalMinutes) -gt $minutes) { continue }
    if (-not $row['cs-uri-stem'].StartsWith($path, 'OrdinalIgnoreCase')) { continue }
    [pscustomobject]$row
  }
  $reader.Dispose()
}
$hits | Format-Table time, cs-method, cs-uri-stem, sc-status, sc-substatus, sc-win32-status, time-taken, 'cs(User-Agent)' -AutoSize
```

For a copy of a log on another machine, replace the three lines from `Import-Module` to `$logDir` with
`$logDir = '<folder that holds the copy>'`.

Pick the row with the scientist's program and status. To see one row in full, with the query decoded:

% check: skip runs on the IIS host
```powershell
$hit = $hits[0]
$hit
[uri]::UnescapeDataString($hit.'cs-uri-query'.Replace('+', ' '))
```

The query and the full row can hold annotators' user names and cell labels: keep them on the host, and paste only
the status, the time taken and the path into a ticket or chat.

(read-iis-log-one-request-fields)=

## 4. Read the line

With IIS's default fields the header and an OData line look like this (documentation addresses, one line wrapped
here):

% check: skip lines from an IIS log, not a command
```text
#Fields: date time s-ip cs-method cs-uri-stem cs-uri-query s-port cs-username c-ip cs(User-Agent) cs(Referer) sc-status sc-substatus sc-win32-status time-taken
2026-12-06 15:41:07 192.0.2.10 GET /RC1/OData/Locations $filter=ParentID+eq+4117&$select=ID,ParentID,Z,X,Y 443 - 192.0.2.20
    python-requests/2.32.3 - 500 0 0 31250
```

| Field | In the example | Read it as |
|---|---|---|
| `date`, `time` | `2026-12-06 15:41:07` | UTC, written when the request ended. It started about `time-taken` earlier. |
| `cs-method` | `GET` | OData and most exports are `GET`. A `POST` export carries its IDs in the body, which is not logged. |
| `cs-uri-stem` | `/RC1/OData/Locations` | Volume, service, entity set or export kind (`/RC1/Export/Network/gml`). |
| `cs-uri-query` | `$filter=...` | Everything after `?`, with spaces as `+` or `%20`. For an export, the `ids` and `hops`. |
| `c-ip` | `192.0.2.20` | Usually the web host, not the scientist ([Who calls a volume's OData](../reference/who-calls-a-volumes-odata.md)). |
| `cs(User-Agent)` | `python-requests/2.32.3` | The program, spaces as `+`; `-` when it sent none. |
| `sc-status`, `sc-substatus` | `500 0` | Read together as `500.0` (step 5). |
| `sc-win32-status` | `0` | A Windows error number; `0` is none (step 5). |
| `time-taken` | `31250` | Milliseconds from the first byte IIS received to the last byte it sent (step 6). |

`cs-username` is `-` for OData and Export: neither asks for a sign-in. If the IIS host's logging was set up after
Microsoft's February 2026 update, `sc-bytes` and `cs-bytes` may be logged too; the `#Fields:` line says.

(read-iis-log-one-request-status)=

## 5. Status, sub-status and Windows status

| `sc-status.sc-substatus` | Meaning for OData or Export | Next |
|---|---|---|
| `200.0`, `sc-win32-status` `0` | Answered in full. | If the scientist's script still failed, the problem is on their side or between (a proxy, their network). |
| `200.0` with `sc-win32-status` `64`, `995` or `1236` | The server finished but the connection was gone before the answer was sent: the script's own time-out, a closed browser tab, or a dropped connection. | Compare `time-taken` with the script's time-out; narrow the query or raise the time-out. |
| `304.0` | The browser's cached copy was still current. | Normal. |
| `400.0` | OData could not parse the query (a misspelt field, a bad `$filter`). | The response body names the problem: re-run the URL in a browser. [Query annotations with OData](query-annotations-with-odata.md). |
| `404.0` | No such path: a misspelt volume, entity set or export kind, or a volume with no such application. | Compare the stem with a working URL. |
| `404.14`, `404.15` | IIS refused the URL or query string as too long before OData saw it; usually a `$filter` listing many IDs. | Split the query into several shorter ones. |
| `500.0` | The query or export failed on the server. | The Application event log at the same minute ([Check the IIS host's health](check-the-iis-host.md), step 4). Export: its `stdout` log. |
| `500.19` | The application's `web.config` could not be read. Every request to it fails. | [Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md). |
| `500.30` to `500.38` on `/Export` | The Export application did not start. | [Diagnose and repair a volume's Export application](diagnose-and-repair-a-volumes-export-application.md). |
| `500.11`, `500.12` | The pool was shutting down or restarting. | Re-run; if it repeats, [Check the IIS host's health](check-the-iis-host.md), step 4. |
| `503.0` | The application's pool is stopped. | [Check the IIS host's health](check-the-iis-host.md), step 1. |
| `503.2` | Too many requests at once to that application. | Look for a caller sending many in parallel (step 7). |

To translate any `sc-win32-status`, run `net helpmsg <number>` on any Windows machine:

% check: skip output of a Windows command
```text
64   The specified network name is no longer available.
121  The semaphore timeout period has expired.
995  The I/O operation has been aborted because of either a thread exit or an application request.
1236 The network connection was aborted by the local system.
```

(read-iis-log-one-request-time)=

## 6. Time taken

`time-taken` is the server's view: it starts when the request's first byte arrived and stops when IIS handed the
last byte to the network. It does not include the time to reach the scientist, and the first request after a pool
starts is slower because the application loads.

To tell whether one request was unusually slow, compare it with the same path over the day:

% check: skip runs on the IIS host
```powershell
$all = foreach ($name in $days) {
  $reader = [IO.StreamReader]::new([IO.FileStream]::new((Join-Path $logDir $name), 'Open', 'Read', 'ReadWrite'))
  while ($null -ne ($line = $reader.ReadLine())) {
    if ($line.StartsWith('#Fields: ')) { $names = $line.Substring(9).Split(' '); $iStem = [array]::IndexOf($names, 'cs-uri-stem'); $iMs = [array]::IndexOf($names, 'time-taken'); continue }
    if ($line.StartsWith('#')) { continue }
    $v = $line.Split(' ')
    if ($v[$iStem] -eq $hit.'cs-uri-stem') { [int]$v[$iMs] }
  }
  $reader.Dispose()
}
$sorted = $all | Sort-Object
'{0} requests to {1}: median {2} ms, 95th percentile {3} ms; this one {4} ms' -f $sorted.Count, $hit.'cs-uri-stem',
  $sorted[[int]($sorted.Count / 2)], $sorted[[int]($sorted.Count * 0.95)], $hit.'time-taken'
```

A query far above the 95th percentile with a broad `$filter` or `$expand` is slow because of what it asks for. Many
requests slow at the same minutes mean the server was busy: step 7, then [Who calls a volume's
OData](../reference/who-calls-a-volumes-odata.md). Whole-volume exports (`Motif`, or any export without `ids`) run for
many minutes ([Export annotations](export-annotations.md)).

(read-iis-log-one-request-export)=

## 7. An Export request and the OData calls behind it

Export reads the volume through OData (the `ODataURL` in its settings), so one Export line has OData lines inside
its time window, from the IIS host's own address or the web host's ([Who calls a volume's
OData](../reference/who-calls-a-volumes-odata.md)). List them:

% check: skip runs on the IIS host
```powershell
$start = [datetime]"$($hit.date) $($hit.time)" - [timespan]::FromMilliseconds([int]$hit.'time-taken')
$path = '/' + $hit.'cs-uri-stem'.Split('/')[1] + '/OData'
$when = $start + ([datetime]"$($hit.date) $($hit.time)" - $start) / 2
$minutes = [math]::Ceiling([int]$hit.'time-taken' / 120000) + 1
```

Then run the step 3 script again from its `Import-Module` line. A `500.0` on one of those OData lines is the cause of
the export's failure; read that query as in steps 4 and 5. Lines from other callers in the same window show what
else loaded the server at that time.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| No line at all near the time | The wrong day's file (the file rolls over at local midnight), the wrong site, or IIS has not flushed the last minute | Use the local date for the file, UTC for the times inside; `Get-Website` for the site that serves `websvc.<domain>`; read again a minute later. |
| No line, and the time and file are right | The request never reached IIS: the proxy or the network refused it | [Read the proxy's logs for one name](read-the-proxys-logs-for-one-name.md). |
| `The process cannot access the file '...u_ex<date>.log' because it is being used by another process.` | The file was opened without sharing | Use the script above, which opens it shared. |
| Errors converting the date, or every row empty | A copy cut from the middle of a file, with no `#Fields:` line before its first request line | Copy the whole file, or add the `#Fields:` line from the top of the same file. |
| Many rows for one script run | Paged queries (`$skip`, `@odata.nextLink`) are one line each | Match the page that failed by status, not the first row. |

## Related

- [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md): which service and log to
  start with.
- [Debug the IIS services](debug-the-iis-services.md): reproduce a failing query against the Debug build.
