---
page-kind: reference
sources:
  - Viking:Servers/ConnectomeODataV4/Web.config
  - Viking:Servers/proxy/templates/stream.conf.template
  - Viking:Servers/proxy/templates/http.conf.template
  - Viking:Servers/proxy/nginx.conf
  - Viking:Scripts/Deploy-ExportApplication.ps1
  - Viking:Servers/DataExport/Controllers/MorphologyController.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ReviewFeed/ReviewChangeFeedBackfill.cs
  - Viking-Net4.8:Clients/Common/HttpClientFactory.cs
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/location_source.py
  - Sam2Trainer:annotation-gallery/converter/odata.py
  - connectomes-docs:scripts/check_examples.py
  - "Microsoft Learn: IIS <logFile> logExtFileFlags defaults; W3C field names (c-ip, cs-username, cs(User-Agent), time-taken)"
---

# Who calls a volume's OData

How to read the IIS logs to find which scripts, people and agents query a volume's OData service, and how much: the
log fields, what each caller looks like in them, and a read-only PowerShell summary.

Use it before changing or retiring an OData address, when OData is slow, or to find whose script fails with a 500.
Every analysis of a volume's cells and synapses that reads OData shows up here, so it also tells you whose results an
OData change would affect. To see only the failures, use step 3 of [Check the IIS host's health](../how-to/check-the-iis-host.md).

## The log

IIS writes one file per day, `u_ex<yymmdd>.log`, under `C:\inetpub\logs\LogFiles\W3SVC<site id>` on the IIS host,
with times in UTC. Each line is one request; the `#Fields:` line at the top of each file names the columns. OData
requests are the lines whose `cs-uri-stem` starts `/<volume>/OData`.

| Field | Holds | For OData |
|---|---|---|
| `date`, `time` | When the request ended (UTC) | |
| `cs-uri-stem` | The path: `/<volume>/OData/<entity set>...` | Volume and entity set (`Locations`, `Structures(180)/Children`, `Scale()`) |
| `cs-uri-query` | Everything after `?` | The query: `$filter`, `$select`, `$expand`. Often the best clue to which program it is (below). Can hold annotator user names and cell labels. |
| `cs-username` | The signed-in user | Always `-`: OData asks for no sign-in (its `Web.config` sets no authentication). |
| `c-ip` | The address the connection came from | Not the caller's own address for most callers (below). |
| `cs(User-Agent)` | The program's name and version, spaces as `+` | The main way to tell callers apart. `-` when the program sends none. |
| `sc-status`, `sc-substatus` | HTTP status | `200` answered, `500` the query failed. |
| `time-taken` | Milliseconds to answer | Which callers load the server. |

These are IIS's default fields. `cs-bytes` and `sc-bytes` are on by default from the February 2026 Windows update (Windows 11, Windows Server 2019 and later); on an older host they are logged only if someone turned them on.

## Why `c-ip` rarely names the caller

The IIS host takes connections only from the web host ([Ports and remote access](ports-and-remote-access.md)). The
web host's proxy passes HTTPS for `websvc.<domain>` straight through without opening it (TLS passthrough by name,
`proxy_protocol off`), so IIS sees the web host's address as `c-ip` for every outside caller, and the proxy itself
writes no log line for these connections. Only plain-HTTP requests (when `VIKING_HTTP_UPSTREAM_WEBSVC` is set) carry
the real address, in an `X-Forwarded-For` header that IIS doesn't log by default.

So, in practice:

| `c-ip` is | Means |
|---|---|
| The web host's address | Someone outside: a person's script, a Viking client, a segmentation server or gallery on another host, the docs build. Tell them apart by `cs(User-Agent)`, query and time. |
| The IIS host's own address (or `::1`, `127.0.0.1`) | A service on the IIS host, usually Export calling OData server to server (its `ODataURL`). Export may also go out through the web host, depending on how `websvc.<domain>` resolves on the IIS host. |
| Any other address | A caller that reaches the IIS host directly, bypassing the proxy. |

## What known callers look like

| Caller | `cs(User-Agent)` | `cs-uri-query` looks like |
|---|---|---|
| Viking, Review tab (fills the change feed when the tab opens or a filter is applied) | `-` (.NET `HttpClient` sends none) | `Locations`, `$orderby=LastModified desc&$top=<n>`, often with a `$filter` on user names |
| Segmentation server (neighbouring outlines for a prompt) | `Sam2Seg/<version>` from the release after Sam2Trainer `ce7aa3e`; before it `Python-urllib/3.<minor>` | `Locations` with `$select=ID,ParentID,TypeCode,Z,X,Y,MosaicShape,LastModified,Radius` and `$expand=Parent(...)` |
| Segmentation gallery and training-set converter | `Sam2Gallery` from the release after Sam2Trainer `ce7aa3e`; before it `Python-urllib/3.<minor>` | `Locations?$filter=...&$select=ID&$orderby=ID`, and `$count=true&$top=1&$select=ID` |
| Export (network, morphology and Motif exports) | Set by the .NET OData client; check with a known export (below) | Whatever the export needs; arrives seconds after a request to `/<volume>/Export` |
| This site's example check (CI, RC1 only) | `connectomes-docs-example-check` | The queries on [Query annotations with OData](../how-to/query-annotations-with-odata.md) |
| A scientist's Python script | `python-requests/<version>` or `Python-urllib/3.<minor>` | Varies; often paged `Locations` or `Structures` queries |
| A browser | `Mozilla/5.0+(...)` | Hand-typed queries, few and irregular |
| `curl`, and most AI agent sessions | `curl/<version>`, or the Python names above | Agents use the same tools as scripts; tell them apart by time and query |

The table names only the callers whose code this site checked. To identify any other one, make one request yourself
from the suspected program or machine with a marker you can find, then look for it:
`https://websvc.<domain>/<volume>/OData/Scale()?marker=<your initials><time>`.

## Summary script (read-only)

Run on the IIS host in PowerShell 7 as administrator. It reads the logs shared (IIS keeps today's file open) and
changes nothing. Set the first two lines:

% check: skip runs on the IIS host
```powershell
$days = 7          # how far back to read
$volume = '*'      # one volume, e.g. 'RC1', or '*' for all
Import-Module WebAdministration
$s = Get-Website 'Default Web Site'
$logDir = Join-Path ([Environment]::ExpandEnvironmentVariables($s.logFile.directory)) "W3SVC$($s.id)"
$since = (Get-Date).ToUniversalTime().AddDays(-$days)
$odata = foreach ($file in Get-ChildItem $logDir -Filter 'u_ex*.log' | Where-Object LastWriteTime -gt $since.AddDays(-1)) {
  $f = $null
  $reader = [IO.StreamReader]::new([IO.FileStream]::new($file.FullName, 'Open', 'Read', 'ReadWrite'))
  while ($null -ne ($line = $reader.ReadLine())) {
    if ($line.StartsWith('#Fields: ')) {
      $f = @{}; $names = $line.Substring(9).Split(' ')
      for ($i = 0; $i -lt $names.Count; $i++) { $f[$names[$i]] = $i }
      continue
    }
    if ($line.StartsWith('#') -or -not $f) { continue }
    $v = $line.Split(' ')
    $parts = $v[$f['cs-uri-stem']].Split('/')    # '', volume, 'OData', entity set, ...
    if ($parts.Count -lt 3 -or $parts[2] -ne 'OData' -or $parts[1] -notlike $volume) { continue }
    $when = [datetime]::Parse("$($v[0]) $($v[1])")
    if ($when -lt $since) { continue }
    [pscustomobject]@{
      When   = $when
      Caller = $v[$f['c-ip']]
      Agent  = $v[$f['cs(User-Agent)']]
      Volume = $parts[1]
      Entity = if ($parts.Count -gt 3) { ($parts[3] -replace '\(.*$', '') } else { '(service document)' }
      Status = [int]$v[$f['sc-status']]
      Ms     = [int]$v[$f['time-taken']]
      Query  = $v[$f['cs-uri-query']]
    }
  }
  $reader.Dispose()
}
"{0} OData requests since {1:u}" -f @($odata).Count, $since
```

Then one row per caller (address and program):

% check: skip runs on the IIS host
```powershell
$odata | Group-Object Caller, Agent | Sort-Object Count -Descending | ForEach-Object {
  $g = $_.Group
  [pscustomobject]@{
    Requests = $_.Count
    Caller   = $g[0].Caller
    Agent    = $g[0].Agent
    Volumes  = ($g.Volume | Sort-Object -Unique) -join ' '
    Entities = ($g | Group-Object Entity | Sort-Object Count -Descending | Select-Object -First 3 |
                ForEach-Object { "$($_.Name) $($_.Count)" }) -join ', '
    Errors   = @($g | Where-Object Status -ge 500).Count
    Minutes  = [math]::Round(($g.Ms | Measure-Object -Sum).Sum / 60000, 1)
    'Last (UTC)' = ($g.When | Measure-Object -Maximum).Maximum.ToString('yyyy-MM-dd HH:mm')
  }
} | Format-Table -AutoSize -Wrap
```

Example output (a test log; addresses from the documentation ranges):

% check: skip output, not a command
```text
Requests Caller       Agent                          Volumes Entities     Errors Minutes Last (UTC)
-------- ------       -----                          ------- --------     ------ ------- ----------
      40 198.51.100.7 Python-urllib/3.12             RC1     Locations 40      0    0.10 2026-12-06 23:50
      10 198.51.100.7 -                              RC1     Locations 10      0    0.00 2026-12-07 00:47
       5 198.51.100.7 python-requests/2.32.3         RC2     Structures 5      1    0.20 2026-12-06 21:40
       1 203.0.113.5  connectomes-docs-example-check RC1     Scale 1           0    0.00 2026-12-06 23:49
```

`Minutes` is the server time spent answering that caller; a caller with many minutes is the one loading OData.

To see what one caller asks, put its `Caller` and `Agent` values in the first line. Numbers become `#` and quoted
text `'...'`, so the same query for different cells counts once and no user names or labels are printed:

% check: skip runs on the IIS host
```powershell
$caller = '<Caller from the table>'; $agent = '<Agent from the table>'
$odata | Where-Object { $_.Caller -eq $caller -and $_.Agent -eq $agent } | ForEach-Object {
  # Numbers and quoted text become '#' and '...', so one query with different IDs counts once.
  $shape = [uri]::UnescapeDataString($_.Query.Replace('+', ' ')) -replace "'[^']*'", "'...'" -replace '\d+', '#'
  "$($_.Entity) ? $shape"
} | Group-Object | Sort-Object Count -Descending | Select-Object -First 10 Count, Name | Format-Table -AutoSize -Wrap
```

% check: skip output, not a command
```text
Count Name
----- ----
   10 Locations ? $orderby=LastModified desc&$top=#&$filter=Username eq '...'
```

Compare the shapes with the table of known callers. The log lines themselves hold addresses, user names and cell
labels: keep them on the host, and paste only the summary into a ticket or chat.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `0 OData requests since ...` | Wrong site, or a `$volume` that doesn't match the volume's folder name in the path | Check `Get-Website` for the site that serves `websvc`; set `$volume = '*'` first. |
| `Index operation failed; the array index evaluated to null.` | A log file whose `#Fields:` line lacks `c-ip`, `cs(User-Agent)` or `time-taken`: someone changed the logged fields | Turn the field back on in IIS Manager (**Logging > Select Fields**); that is a change to IIS, so agree it first. |
| `The process cannot access the file '...u_ex<date>.log' because it is being used by another process.` | The file was opened without sharing | Use the script above, which opens it shared. |
| Every outside caller has the same `c-ip` | TLS passthrough at the web host (above) | Expected; tell callers apart by `cs(User-Agent)` and query. |
