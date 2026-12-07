---
page-kind: how-to
sources:
  - "Viking:Servers/DataExport/web.config (stdoutLogEnabled, stdoutLogFile=.\\logs\\stdout, hostingModel inprocess, arguments C:\\Services\\Release\\Export\\DataExport.dll)"
  - "Viking:Servers/DataExport/appsettings.json (Logging: Default Information, Microsoft.AspNetCore Warning)"
  - "Viking:Servers/DataExport/Program.cs (WebApplication.CreateBuilder, so Console and EventLog providers; 'Created directory', 'Could not create directory ... Ensure app pool has write permissions.'; 404 fallback)"
  - "Viking:Servers/DataExport/Utils/IdRequestExceptionMiddleware.cs ('Rejected export request inputs: {Reason}', ProblemDetails title 'The export request inputs were rejected.')"
  - "Viking:Servers/DataExport/Utils/RequestVariables.cs (every IdRequestException message and status; MaxBodyBytes, MaxIdCount)"
  - "Viking:Servers/DataExport/Controllers/MorphologyController.cs (correction-field log lines, Viking 6f461a4d and 5d493dad)"
  - "Viking:Servers/DataExport/Controllers/MotifController.cs (5-minute limit and 503 message, Viking 9a8ebb44)"
  - "Viking:AnnotationVizLibODataClient/ODataMotifFactory.cs, ODataNeuronFactory.cs, ODataMorphologyFactory.cs ('Failed to ...' messages that wrap OData errors)"
  - "IIS host, read-only over its admin share, 2026-12-07: every volume's Export logs folder (file names, sizes, dates, the line kinds and messages quoted here), the Export DataExport.dll product version, and the W3C log files' first and last UTC times. Nothing was changed. The Application event log could not be read from outside the host."
  - "Microsoft Learn: Logging in .NET and ASP.NET Core (default providers of WebApplication.CreateBuilder; the EventLog provider logs Warning and above to the Application log, source .NET Runtime)"
  - "Microsoft Learn: ASP.NET Core Module stdout log (one file per process start)"
---

(read-export-log)=

# Read the Export service's log for one failed export

Find the lines the Export service wrote about one failed Network, Morphology or Motif export, and read what went
wrong: a rejected request, an OData query that failed behind it, or a fault in the service.

An export is the file a scientist's analysis starts from: the cells, synapses and gap junctions of a circuit, or a
cell's shape. When one fails, the question is whether the request was wrong, the volume's OData could not answer, or
the Export service itself is broken, because each has a different fix and a different message for the scientist.

What the other pages cover:

- The request line in the IIS log, with its status and time taken:
  [Read the IIS W3C log for one OData or Export request](read-the-iis-w3c-log-for-one-odata-or-export-request.md).
  Start there; this page continues from that line.
- Every export of a volume failing, or exports from the wrong volume:
  [Diagnose and repair a volume's Export application](diagnose-and-repair-a-volumes-export-application.md).
- How Export is deployed: [How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md).

```{important}
Every step reads only. The commands run on the IIS host in PowerShell 7 as administrator, or on copies of the log
files. The file names, line formats and messages below were read from the IIS host's own Export logs on 2026-12-07
over its admin share, without changing anything; the step 3 and 5 scripts were tested on those files that way, not
in a session on the host. The Application event log (step 6) could not be read from outside the host, so that step
follows Microsoft's documentation. Report what differs to the Docs session.
```

(read-export-log-what)=

## What the Export service writes

Each volume's Export application, `/<volume>/Export`, writes the console output of the Export program into its own
folder, `<site root>\<volume>\Export\logs` (`stdoutLogFile=".\logs\stdout"` in Export's `web.config`):

- **One file per process start**, `stdout_<yyyyMMddHHmmss>_<process id>.log`. The time in the name is when the
  process started, in UTC. The process stops after a while with no requests and starts again with the next one, so a
  volume collects many small files.
- **No time on any line.** The file's name and its last-write time bound when its lines were written.
- **No line per request.** A successful export writes nothing. The lines are: the process starting and stopping,
  every failure the service did not handle, every request it refused, and a few warnings.
- **No cell IDs.** The request's URL, with its `ids`, is only in the IIS log.

Each entry is a header line and an indented message:

% check: skip lines from an Export stdout log, not a command
```text
info: Microsoft.Hosting.Lifetime[0]
      Application started. Press Ctrl+C to shut down.
info: Microsoft.Hosting.Lifetime[0]
      Hosting environment: Production
info: Microsoft.Hosting.Lifetime[0]
      Content root path: C:\inetpub\wwwroot\RC1\Export
info: Microsoft.Hosting.Lifetime[0]
      Application is shutting down...
```

The header is the level (`info`, `warn`, `fail`, `crit`), the part of the program that wrote it, and an event
number in brackets. A file with only these four entries (about 340 bytes) is a process that started, served its
requests without a fault, and stopped. `Content root path` names the volume.

Export also sends every `warn`, `fail` and `crit` entry to the IIS host's Application event log (source
`.NET Runtime`), with a time stamp (step 6).

(read-export-log-request)=

## 1. Start from the request's IIS line

Find the request's line with steps 1 to 5 of
[Read the IIS W3C log for one OData or Export request](read-the-iis-w3c-log-for-one-odata-or-export-request.md),
with `$path = '/<volume>/Export'`. Note its UTC time, `sc-status`, `time-taken` and `cs-uri-query`.

The status says whether to read this log at all:

| IIS line | What happened | Export log |
|---|---|---|
| `500.0` | The export failed on the server. | One `fail` entry (step 5). |
| `400.0`, `413.0`, `415.0`, `501.0` | Export refused the request's IDs or body before reading anything. | One `info: DataExport.Controllers.IdRequestExceptionMiddleware` entry with the reason (step 5). |
| `503.0` on `/<volume>/Export/Motif/...`, `time-taken` about 300000 | From Viking 9a8ebb44: the whole-volume Motif export passed its 5-minute limit and was stopped. The caller got `The motif export passed its time limit of 5 minutes and was stopped. Try again later.` | Nothing. Read OData's lines in that window ([step 7 of the IIS page](read-iis-log-one-request-export)). |
| `503.0` on everything under the volume | The application's pool is stopped. | Nothing; [Check the IIS host's health](check-the-iis-host.md), step 1. |
| `500.30` to `500.38` | Export did not start. | The newest file says why; [Diagnose and repair a volume's Export application](diagnose-and-repair-a-volumes-export-application.md). |
| `404.0` | No such report or format (a misspelt URL). From Viking bb070ee6 Export answers its help page with 404; older builds answer it with 200. | Nothing. |
| `200.0` with `sc-win32-status` `64` and `sc-bytes` `0` | The caller gave up before the file was ready. | Usually nothing. |

```{note}
On the IIS host the W3C log files roll over at local (Pacific) midnight, not UTC midnight: `u_ex261205.log` holds
UTC times from 2026-12-05 08:00 to 2026-12-06 07:59. The times inside are UTC. Near a day's end, read both files.
```

(read-export-log-build)=

## 2. Check which Export build the volume runs

The lines a build writes change with the code, so note the build before you read. The application's `web.config`
names the program it runs; its product version ends in the Viking commit it was built from:

% check: skip runs on the IIS host
```powershell
$vol = 'RC1'
Import-Module WebAdministration
$dir = [Environment]::ExpandEnvironmentVariables((Get-WebApplication -Site 'Default Web Site' -Name "$vol/Export").PhysicalPath)
$dll = ([xml](Get-Content "$dir\web.config")).configuration.location.'system.webServer'.aspNetCore.arguments
$dir; $dll
(Get-Item $dll).VersionInfo.ProductVersion
```

The last line prints `1.0.0.0+<commit>`. Compare the commit with the Viking history
(`git -C Viking log --oneline <commit>..origin/dev -- Servers/DataExport AnnotationVizLibODataClient`): a message on
this page marked "from Viking `<commit>`" appears only if the build contains that commit.

(read-export-log-file)=

## 3. Pick the file for the time

Set `$when` to the IIS line's UTC time. This lists the two processes that started last before it; the one whose
`LastLineUtc` is after `$when` was running then (two can overlap for a moment when the pool recycles):

% check: skip runs on the IIS host
```powershell
$when = [datetime]'2026-12-05 23:52:00'   # UTC
Get-ChildItem "$dir\logs" -Filter 'stdout_*.log' | ForEach-Object {
  [pscustomobject]@{
    File        = $_.Name
    StartUtc    = [datetime]::ParseExact($_.Name.Split('_')[1], 'yyyyMMddHHmmss', $null)
    LastLineUtc = $_.LastWriteTimeUtc
    KB          = [math]::Round($_.Length / 1KB, 1)
  }
} | Where-Object StartUtc -le $when | Sort-Object StartUtc -Descending | Select-Object -First 2 | Format-Table -AutoSize
```

Example (RC1, 2026-12-07):

% check: skip output, not a command
```text
File                           StartUtc               LastLineUtc            KB
----                           --------               -----------            --
stdout_20261205234944_3988.log 12/5/2026 11:49:44 PM  12/6/2026 12:28:45 AM  10.3
stdout_20261117225546_3168.log 11/17/2026 10:55:46 PM 11/17/2026 11:28:47 PM 10.1
```

The first file covers 23:49 to 00:28 UTC; at 10 KB it holds more than the four start and stop entries.

The file of the process that is running now can show 0 bytes when it is listed (seen on the host on 2026-12-07):
its lines reach the file later. For a failure in the last hour, read the event log as well (step 6).

(read-export-log-entries)=

## 4. Keep the file on the host

An entry can hold the OData query that failed, with cell IDs and the OData service's own error text. Read it on the
host, and paste only the lines step 5 prints into a ticket or chat.

(read-export-log-read)=

## 5. List the entries that matter

This prints every entry except the routine `info` lines, with the message, the chain of causes (`--->`) and the
Export and AnnotationVizLib lines of the stack (the rest of a stack is .NET's own). It opens the file shared, so it
works on the running process's file too:

% check: skip runs on the IIS host
```powershell
$file = "$dir\logs\stdout_20261205234944_3988.log"
$reader = [IO.StreamReader]::new([IO.FileStream]::new($file, 'Open', 'Read', 'ReadWrite'))
$lines = while ($null -ne ($l = $reader.ReadLine())) { $l }
$reader.Dispose()
$n = 0
for ($i = 0; $i -lt $lines.Count; $i++) {
  if ($lines[$i] -notmatch '^(info|warn|fail|crit): (\S+)') { continue }
  $level, $category = $Matches[1], $Matches[2]
  if ($level -eq 'info' -and $category -notlike 'DataExport*') { continue }
  $n++
  "#$n $level $category"
  $j = $i + 1
  while ($j -lt $lines.Count -and $lines[$j] -notmatch '^(trce|dbug|info|warn|fail|crit): ') {
    $t = $lines[$j].Trim()
    if ($j -le $i + 2 -or $t.StartsWith('--->') -or $t -match '^at (DataExport|AnnotationVizLib)\.') {
      '   ' + ($t -replace ' in [A-Z]:\\.*$', '')
    }
    $j++
  }
}
```

The script reads only the logger's entries. Morphology exports also write plain
`OData transient failure (attempt <n>/5) ...` lines when they retry an OData call; list them with
`Select-String -Path $file -Pattern 'OData transient failure'`
([Correlate one slow export](correlate-one-slow-export-across-export-odata-and-the-database.md)).

Example: a Motif (whole-volume) export of RC1 that failed on 2026-12-05, on the build the host ran then:

% check: skip output, not a command
```text
#1 fail Microsoft.AspNetCore.Server.IIS.Core.IISHttpServer[2]
   Connection ID "17221764976675409138", Request ID "80004cf3-0000-ef00-b63f-84710c7967bb": An unhandled exception was thrown by the application.
   System.InvalidOperationException: Failed to load structures: System.Threading.Tasks.TaskCanceledException: A task was canceled.
   ---> Microsoft.OData.Client.DataServiceTransportException: System.Threading.Tasks.TaskCanceledException: A task was canceled.
   ---> System.Net.WebException: System.Threading.Tasks.TaskCanceledException: A task was canceled.
   at AnnotationVizLib.OData.ODataMotifFactory.LoadStructuresByIDsAsync(Container container, Int64[] structureIds, CancellationToken cancellationToken)
   at AnnotationVizLib.OData.ODataMotifFactory.FromODataAsync(Uri endpoint, CancellationToken cancellationToken)
   at DataExport.Controllers.MotifController.GetMotifGraphAsync()
   at DataExport.Controllers.MotifController.GetDot()
   at DataExport.Controllers.IdRequestExceptionMiddleware.InvokeAsync(HttpContext context)
```

Read it from the top:

1. **`fail ... IISHttpServer[2]` and `An unhandled exception was thrown by the application.`** The service did not
   handle the failure; the caller got HTTP 500. The `Request ID` is not in the W3C log, so match the entry to the
   IIS line by the file's time window and the report kind (next point).
2. **The `at DataExport.Controllers.<Report>Controller.<Action>` line** names the report and format:
   `MotifController.GetDot` is `/<volume>/Export/Motif/dot`. Several failures in one file are in the order they
   happened, like the IIS lines.
3. **The first exception line** says what failed: here loading the structures from OData. The table in step 7 lists
   each message.
4. **The `--->` lines** are the causes, outermost first. The last one is closest to the real fault.

A refused request is one entry:

% check: skip output, not a command
```text
#1 info DataExport.Controllers.IdRequestExceptionMiddleware[0]
   Rejected export request inputs: Send the structure ID list as a text/plain body, or as a multipart/form-data upload of a single .txt file.
```

The caller got the same text as the `detail` of a JSON answer titled `The export request inputs were rejected.`

(read-export-log-event)=

## 6. The same entry in the event log, with its time

Export also writes each `warn`, `fail` and `crit` entry to the Application event log, source `.NET Runtime` (the
default of ASP.NET Core's event log provider; Export's settings do not change it). The event has a time stamp,
which the file lacks, but does not name the volume. Read the events around the IIS line's time:

% check: skip runs on the IIS host
```powershell
$from = $when.ToLocalTime().AddMinutes(-2); $to = $when.ToLocalTime().AddMinutes(2)
Get-WinEvent -FilterHashtable @{ LogName = 'Application'; ProviderName = '.NET Runtime'; StartTime = $from; EndTime = $to } -ErrorAction SilentlyContinue |
  Select-Object @{ n = 'Utc'; e = { $_.TimeCreated.ToUniversalTime() } }, Id, LevelDisplayName,
    @{ n = 'Start'; e = { ($_.Message -split "`n" | Where-Object { $_.Trim() } | Select-Object -First 4) -join ' | ' } } |
  Format-List
```

`Get-WinEvent` takes local times; the script converts. `.NET Runtime` also reports crashes of any .NET program on
the host, so read the text: an Export entry carries the same category and message as the file.
Several volumes failing at the same second (for example when OData stopped) show as several events; the volume is in
the file you found in step 3.

(read-export-log-messages)=

## 7. What each message means

Messages of the Export service and of the OData client library it uses (Viking `dev`):

| First exception line, or entry | Report | What failed | Next |
|---|---|---|---|
| `Failed to load structures: ...`, `Failed to retrieve structure links: ...` | Motif | Reading the whole volume's structures or links from OData. | The cause lines below; OData's lines in the same window ([IIS page, step 7](read-iis-log-one-request-export)). |
| `Failed to fetch network structures: ...`, `Failed to fetch network child structures: ...`, `Failed to fetch network structure links: ...` | Network | Reading the requested cells, their child structures (synapses, gap junctions) or their links from OData. | As above. |
| `Failed to retrieve scale: ...`, `Failed to load structures by IDs: ...`, `Failed to load child structures of <id>: ...`, `Failed to load structures by type IDs: ...`, `Failed to load locations by IDs: ...`, `Failed to load structure location links: ...` | Morphology | Reading the volume's scale, the cells, their children, their locations or the links between locations. | As above. |
| `Microsoft.OData.Client.DataServiceQueryException: An error occurred while processing this request.` with no `Failed to` line above it | Any | An OData query made outside those helpers. | The `--->` lines. |
| `AppSettings:ODataURL not configured` (or `VolumeURL`, or one of the three colour-map paths) | Any | The volume's `appsettings.json` lacks the setting. | [Diagnose and repair a volume's Export application](diagnose-and-repair-a-volumes-export-application.md). |
| `Rejected export request inputs: <reason>` | Any | Export refused the request (table below). | Tell the scientist the reason; nothing is wrong on the server. |

The `--->` cause lines say why OData failed:

| Cause line | Meaning | Next |
|---|---|---|
| `DataServiceClientException: {"error":{"code":"","message":"An error has occurred.", ...` | OData answered with an error of its own; its text follows inside the JSON. | OData's IIS line at the same time ([IIS page, step 5](read-iis-log-one-request-status)), then its Application event log entry ([Check the IIS host's health](check-the-iis-host.md), step 4). |
| `DataServiceClientException: {"error":{"code":"","message":"The query specified in the URI is not valid. No connection string named 'ConnectomeEntities' could be found in the application config file.", ...` | The volume's OData application has no connection string. | [Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md). |
| `DataServiceClientException: <!DOCTYPE html ...` with `IIS 10.0 Detailed Error - 404.0 - Not Found` on the next lines | The `ODataURL` in this volume's Export settings points at an address with no OData application (a renamed or retired volume, a test volume). | [Diagnose and repair a volume's Export application](diagnose-and-repair-a-volumes-export-application.md): `volume-mismatch` or `odata-unreachable`. |
| `DataServiceTransportException` or `WebException` with `TaskCanceledException: A task was canceled.` | The OData request was cancelled before OData answered: a whole-volume read that ran too long, or a caller that left. | OData's line in that window: a long `time-taken` there means OData was slow. Ask the scientist to export fewer cells, or to retry when the host is quiet. |
| `HttpRequestException` with a name-resolution or TLS message | The IIS host could not reach the address in `ODataURL`. | Diagnose page, `odata-unreachable`. |

`Rejected export request inputs:` reasons, with the status in the IIS line:

| Reason (start) | Status | The request |
|---|---|---|
| `'<text>' is not a valid structure ID. IDs are non-negative whole numbers.` | 400 | Had a negative or too-large number in `ids`. |
| `'<text>' is not a structure ID, and selecting structures with an OData query is not supported yet.` | 501 | Had a word or query where an ID belongs. |
| `The request names <n> structures, which is more than the limit of 50000.` | 400 | Named too many cells. |
| `No structure IDs could be read from the request body.` | 400 | POSTed a body with no numbers in it. |
| `The structure ID list may not exceed 200 KB.` | 413 | POSTed too large a list. |
| `Send the structure ID list as a text/plain body, or as a multipart/form-data upload of a single .txt file.` | 415 | POSTed another content type (often a form without a file). |
| `Expected exactly one uploaded file containing structure IDs, but the request carried <n>.`, `The uploaded file must be a .txt file containing structure IDs.`, `The multipart request body could not be read.`, `The request body is not valid UTF-8 text.` | 400 | Uploaded the wrong file, or a broken upload. |

`warn` entries:

| Entry | Meaning |
|---|---|
| `Morphology positions are exported uncorrected: Corrections:StosGroup is not set. ...` | From Viking 5d493dad. This volume's Morphology exports carry positions without the section correction, once per process. Normal for a volume with no correction set; otherwise set `Corrections:StosGroup` ([Switch a published volume's default transform safely](switch-a-volumes-default-transform.md)). |
| `Correction service cannot be used ...` | From Viking 6f461a4d. The correction service did not answer, or had no correction for this volume; the line says which. Morphology positions fall back to a local copy or stay uncorrected ([Section-correction service messages](../reference/section-correction-service-messages.md)). |
| `Could not create directory <path>. Ensure app pool has write permissions.` | At start: the pool's account cannot write in the Export folder, so `logs` or `Output` is missing and exports fail. |
| `The WebRootPath was not found: <path>\Export\wwwroot. Static files may be unavailable.` | Seen only in logs from 2025, from older builds; the help page at `/<volume>/Export/` was missing. |

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| The `logs` folder is empty or missing | `stdoutLogEnabled` is `false` in this volume's `web.config`, or the pool's account cannot write there | Check `stdoutLogEnabled` in `$dir\web.config`; [Diagnose and repair a volume's Export application](diagnose-and-repair-a-volumes-export-application.md), step 5, turns it on. |
| A `500.0` in the IIS log, but no `fail` entry in any file for that time | The running process's file has not been written out yet (step 3) | Read the event log (step 6), or the file again after the pool recycles. |
| A `fail` entry, but no `500` IIS line near it | The caller had gone before the failure: IIS logged the request as `200` with `sc-win32-status` `64` | Match by the report in the stack and the time window. |
| `Get-WebApplication` prints nothing | Not elevated, or a volume name in the wrong case of path | Run as administrator; `Get-WebApplication -Site 'Default Web Site' \| Where-Object path -like '*/Export'` lists them. |
| `Exception calling "ParseExact"` in step 3 | A file in `logs` not named by IIS (a copy someone made) | Move it out of `logs`, or ignore it. |

## Related

- [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md): which service and log to
  start with.
- [Export annotations](export-annotations.md): the export URLs and their parameters.
- [Debug the IIS services](debug-the-iis-services.md): run Export on your own machine against RC1 to reproduce a
  failure.
