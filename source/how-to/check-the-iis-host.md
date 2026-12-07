---
page-kind: how-to
sources:
  - Viking:.cursor/skills/deploy-iis-services/SKILL.md
  - Viking:deploy/Deploy-VikingIis.ps1
  - Viking:Scripts/Deploy-ExportApplication.ps1
  - Viking:Documentation/source/deployment/iis_legacy_services.rst
  - Viking:Servers/DataExport/web.config
  - Viking:Servers/DataExport/Program.cs
  - Viking:Servers/DataExport/Utils/ExportFile.cs
  - "IIS host, read-only inspection 2026-12-06: application list, pool list, log folder, backup folder names and sizes"
  - "Microsoft Learn: IIS log file format (W3C #Fields header, u_ex<yymmdd>.log, times in UTC)"
  - "Microsoft Learn: WAS event IDs 5002, 5009, 5010, 5011, 5021, 5057"
  - "Microsoft Learn: WCF returns SOAP faults with HTTP status 500"
---

# Check the IIS host's health

A read-only check of the Windows IIS host that serves each volume's annotation server, OData and Export: are the
application pools running, how many requests failed with a 500, what the event log says, and how full the disk is.
It ends with what can be deleted when the disk fills.

The IIS host is where Viking saves every traced location, link and structure, and where analysis scripts read them
(OData, Export). A stopped pool means a volume can't save; a run of 500s means saves or queries fail for someone.
[Check the services each day](check-the-services-each-day.md) only asks `https://websvc.<domain>/` for a status
below 500, which passes even when one volume's pool is stopped. Run this page once a week, and whenever an annotator
reports a failed save or an analysis script a failed query.

```{important}
Steps 1 to 5 change nothing. Step 6 deletes files (old deploy backups, leftover exports, old logs) and is
**untested** as written here. No step changes IIS settings, pools or applications. Step 1 was checked against the
host's configuration and steps 2 and 5 were run read-only over the host's admin share; steps 3 and 4 were not run
(they need a session on the host). Report what differs to the Docs session.
```

Every command runs on the IIS host in PowerShell 7 as administrator (reading the IIS configuration needs it).
Below, `<site>` is `Default Web Site` unless `VIKING_IIS_SITE_NAME` in the `viking-iis` run env says otherwise. How
the services are laid out: [How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md).

## 1. Application pools: every pool an application uses is started

% check: skip runs on the IIS host
```powershell
Import-Module WebAdministration
$site = 'Default Web Site'
$apps = Get-WebApplication -Site $site
$apps | Group-Object applicationPool | ForEach-Object {
  $pool = Get-Item "IIS:\AppPools\$($_.Name)" -ErrorAction SilentlyContinue
  [pscustomobject]@{
    Pool  = $_.Name
    State = if ($pool) { $pool.state } else { 'MISSING' }
    Apps  = ($_.Group.path | Sort-Object) -join ' '
  }
} | Sort-Object State, Pool | Format-Table -AutoSize -Wrap
```

Normal: every row is `Started`. Several volumes share some pools (for example one annotation pool for more than one
volume), so a stopped pool can take down more than the volume you were looking at: the `Apps` column lists them all.

| State | Meaning | What to do |
|---|---|---|
| `Stopped` | Stopped by hand, or IIS disabled it after repeated crashes (rapid-fail protection) | Step 3 says which. Starting it is a change: `Start-WebAppPool <pool>` in a quiet moment, after reading the event. |
| `MISSING` | An application names a pool that does not exist | Every request to those applications fails with 503. Compare with the last export in [Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md). |

Pools that no application uses don't appear here; they can be stopped without harm.

## 2. Each volume answers

For every volume application on the host, ask OData for the volume's scale and the annotation server for its
service page:

% check: skip runs against the live IIS host
```powershell
$base = 'https://websvc.<domain>'
$vols = ($apps | Where-Object { $_.path -match '^/[^/]+/OData$' }).path -replace '/OData$'
foreach ($v in $vols) {
  foreach ($p in 'OData/Scale()', 'Annotation/Service.svc') {
    try { $code = (Invoke-WebRequest "$base$v/$p" -UseBasicParsing -TimeoutSec 30).StatusCode }
    catch { $code = $_.Exception.Response.StatusCode.value__ }
    '{0,-30} {1,-24} {2}' -f $v, $p, $code
  }
}
```

Normal: `200` on every line. A volume that has no `Annotation` application (read-only, or OData only) prints `404`
on that line, and that is normal for it. A `503` is a stopped pool (step 1); a `500` on `Scale()` is usually the
volume's `web.config` (missing scale or connection string;
[Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md),
Troubleshooting). This is the same check as step 6 of
[Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md), for every volume at once.

## 3. Recent 500s in the IIS logs

IIS writes one log file per site per day, `u_ex<yymmdd>.log`, in UTC, under `C:\inetpub\logs\LogFiles\W3SVC<site id>`.
This counts the last 24 hours' responses of 500 or more, by status and by the first two parts of the path (volume
and service). It prints no addresses or query strings:

% check: skip runs on the IIS host
```powershell
$s = Get-Website $site
$logDir = Join-Path ([Environment]::ExpandEnvironmentVariables($s.logFile.directory)) "W3SVC$($s.id)"
$since = (Get-Date).ToUniversalTime().AddHours(-24)
$rows = foreach ($file in Get-ChildItem $logDir -Filter 'u_ex*.log' | Where-Object LastWriteTime -gt $since.AddDays(-1)) {
  $fields = $null
  # IIS keeps today's file open: share it for reading.
  $reader = [IO.StreamReader]::new([IO.FileStream]::new($file.FullName, 'Open', 'Read', 'ReadWrite'))
  while ($null -ne ($line = $reader.ReadLine())) {
    if ($line.StartsWith('#Fields: ')) { $fields = $line.Substring(9).Split(' '); continue }
    if ($line.StartsWith('#') -or -not $fields) { continue }
    $v = $line.Split(' ')
    $status = [int]$v[[array]::IndexOf($fields, 'sc-status')]
    if ($status -lt 500) { continue }
    $when = [datetime]::Parse("$($v[0]) $($v[1])")
    if ($when -lt $since) { continue }
    $stem = $v[[array]::IndexOf($fields, 'cs-uri-stem')]
    [pscustomobject]@{
      Status = "$status.$($v[[array]::IndexOf($fields, 'sc-substatus')])"
      Path   = ($stem.Split('/') | Select-Object -First 3) -join '/'
      Last   = $when
    }
  }
  $reader.Dispose()
}
$rows | Group-Object Status, Path | Sort-Object Count -Descending |
  Select-Object Count, @{ n = 'Status, path'; e = { $_.Name } }, @{ n = 'Last (UTC)'; e = { ($_.Group.Last | Measure-Object -Maximum).Maximum } } |
  Format-Table -AutoSize
```

Example output (one day on the host, 2026-12-06):

% check: skip output, not a command
```text
Count Status, path           Last (UTC)
----- ------------           ----------
   35 500.0, /RC1/Annotation 12/6/2026 12:28:52 PM
    5 500.0, /RC1/OData      12/6/2026 11:46:10 PM
```

How to read it:

- **`/<volume>/Annotation`, a few a day:** the WCF annotation server answers every SOAP fault (a refused edit, a
  permission error, a conflict) with HTTP 500, so these are not all failures. A rise against last week, or a cluster
  in one hour, is the signal: ask the annotators who were saving then, and read step 4.
- **`/<volume>/OData`:** OData is read-only; every 500 is a query that failed. With `Could not load file or assembly`
  in the error it is a binding redirect after a deploy
  ([Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md), Troubleshooting).
- **`/<volume>/Export`, 500.30 to 500.38:** the .NET 9 Export application did not start. Read its `stdout` log
  (step 4).
- **503 on everything under one volume:** its pool is stopped (step 1).

IIS writes the log in batches, so the last minute may be missing.

## 4. The event log

The System log records pools that IIS stopped or restarted; the Application log records unhandled exceptions in the
.NET Framework services (OData, the WCF server) and start-up failures of Export.

% check: skip runs on the IIS host
```powershell
$since = (Get-Date).AddDays(-7)
Get-WinEvent -FilterHashtable @{ LogName = 'System'; ProviderName = 'Microsoft-Windows-WAS'; StartTime = $since } -ErrorAction SilentlyContinue |
  Select-Object TimeCreated, Id, @{ n = 'Message'; e = { ($_.Message -split "`n")[0] } } | Format-Table -AutoSize -Wrap
Get-WinEvent -FilterHashtable @{ LogName = 'Application'; Level = 2, 3; StartTime = $since } -ErrorAction SilentlyContinue |
  Where-Object ProviderName -match 'ASP\.NET|AspNetCore|W3SVC' |
  Group-Object ProviderName, Id | Select-Object Count, Name | Format-Table -AutoSize
```

No output from the first command is normal. The System (WAS) events that need action:

| Event ID | Meaning | First step |
|---|---|---|
| 5002 | IIS disabled a pool after repeated crashes | The Application log events just before it say why; then start the pool. |
| 5021, 5057 | The pool's account is not valid (password changed or expired) | [Change an IIS pool account's password](change-an-iis-pool-accounts-password.md), step 5.1. |
| 5009, 5011 | A worker process ended unexpectedly | Read the Application log at the same minute. |
| 5010 | A worker process did not answer IIS's ping | Usually a hung request; once is noise, many is a problem in the service. |

In the Application log, `ASP.NET 4.0.30319.0` event 1309 is an unhandled exception in OData or the WCF server: its
message names the URL and the exception. Open one in Event Viewer rather than printing all of them; the messages can
hold query text. `IIS AspNetCore Module V2` events are Export failing to start; its own log is
`<volume folder>\Export\logs\stdout_*.log`, one file per process start (`stdoutLogFile=".\logs\stdout"` in Export's
`web.config`).

## 5. Disk space

% check: skip runs on the IIS host
```powershell
Get-Volume | Where-Object DriveLetter | Select-Object DriveLetter, @{ n = 'SizeGB'; e = { [int]($_.Size / 1GB) } },
  @{ n = 'FreeGB'; e = { [int]($_.SizeRemaining / 1GB) } } | Format-Table -AutoSize
```

Act at about 85 % full, as on the other hosts. Then measure the folders that grow on their own:

% check: skip runs on the IIS host
```powershell
function Get-FolderSize([string]$Path) {
  $f = Get-ChildItem $Path -Recurse -File -ErrorAction SilentlyContinue
  [pscustomobject]@{ Folder = $Path; Files = $f.Count; MB = [int](($f | Measure-Object Length -Sum).Sum / 1MB)
    Oldest = ($f | Sort-Object LastWriteTime | Select-Object -First 1).LastWriteTime }
}
$exportDirs = ($apps | Where-Object path -like '*/Export').PhysicalPath
@($logDir) + (Get-ChildItem C:\Services -Directory -Filter '_*' | ForEach-Object FullName) +
  ($exportDirs | ForEach-Object { "$_\Output"; "$_\logs" }) |
  ForEach-Object { Get-FolderSize $_ } | Sort-Object MB -Descending | Format-Table -AutoSize
```

`C:\Services` is the deploy root (`VIKING_IIS_DEPLOY_ROOT`); use yours if it differs. What grows:

| Folder | What it is | Grows by |
|---|---|---|
| `C:\Services\_<service>-<config>-backup-<stamp>` | A whole copy of one service folder, taken before each deploy ([Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md), step 3) | Up to about 1 GB per deploy of Export, a few hundred MB for OData. Nothing deletes them. |
| IIS logs (`W3SVC<id>`) | One file per day | Several MB a day. IIS never deletes them. |
| `<volume>\Export\Output` | Exports while they stream to the caller | Nothing once Export is built from Viking 95a59f1f or later: each file is deleted when its response ends. The build deployed on 2026-12-07 does not delete them, so files collect there until Export is deployed again. |
| `<volume>\Export\logs` | Export's `stdout` log, one file per start | Small. |

## 6. Make room (deletes files; untested)

Delete only what step 5 listed, by exact path, after reading the list. Never delete `C:\Services\Release`,
`C:\Services\Debug`, a volume folder, or a volume's `Export` folder itself: they are what the volumes run from. The
general rules for every host are in [Free disk space on a host](free-disk-space-on-a-host.md).

**Old deploy backups.** Keep, for each service and configuration, the newest backup whose deploy passed its check,
and any backup newer than that. The rest can go. This lists every backup but the newest of each kind:

% check: skip runs on the IIS host
```powershell
$bk = Get-ChildItem C:\Services -Directory -Filter '_*' | ForEach-Object {
  if ($_.Name -match '^_(?<kind>.+?)-backup-(?<stamp>\d{8}-\d{6})$') {
    [pscustomobject]@{ Kind = $Matches.kind; Stamp = $Matches.stamp; Path = $_.FullName }
  } else { [pscustomobject]@{ Kind = '(by hand)'; Stamp = ''; Path = $_.FullName } }
}
$bk | Where-Object Kind -ne '(by hand)' | Group-Object Kind | ForEach-Object {
  $_.Group | Sort-Object Stamp -Descending | Select-Object -Skip 1
} | Select-Object Kind, Stamp, Path
$bk | Where-Object Kind -eq '(by hand)' | Select-Object Path
```

The date in the folder name is when the backup was taken. A backup folder's `LastWriteTime` is the date of the
files it copied, which can be years older, so don't sort by it. Folders that don't match the
`_<service>-<config>-backup-<yyyyMMdd-HHmmss>` pattern (older hand-made backups, `-replaced-` folders,
`_config-backup-*` copies of the IIS configuration) are listed separately: decide on each by hand. A copy of
`applicationHost.config` holds the pool passwords in encrypted form; keep the newest one, or an `appcmd add backup`
snapshot instead ([Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md),
step 3).

Then delete the ones you chose, one exact path each, with a dry run first:

% check: skip runs on the IIS host
```powershell
Remove-Item -LiteralPath 'C:\Services\_<kind>-backup-<stamp>' -Recurse -WhatIf
Remove-Item -LiteralPath 'C:\Services\_<kind>-backup-<stamp>' -Recurse
```

**Leftover exports.** Files in `Export\Output` older than a day belong to no running request:

% check: skip runs on the IIS host
```powershell
$old = $exportDirs | ForEach-Object { Get-ChildItem "$_\Output" -File -ErrorAction SilentlyContinue } |
  Where-Object LastWriteTime -lt (Get-Date).AddDays(-1)
$old | Measure-Object Length -Sum | Select-Object Count, @{ n = 'MB'; e = { [int]($_.Sum / 1MB) } }
$old | Remove-Item -WhatIf
```

Read the count, then run the last line again without `-WhatIf`.

**Old logs.** Keep at least 30 days of IIS logs (step 3 and any investigation of a reported failure need them) and
of Export's `stdout` logs. The same pattern, with the age you choose:

% check: skip runs on the IIS host
```powershell
$days = 90
$old = @(Get-ChildItem $logDir -Filter 'u_ex*.log') + ($exportDirs | ForEach-Object { Get-ChildItem "$_\logs" -Filter 'stdout_*.log' -ErrorAction SilentlyContinue }) |
  Where-Object LastWriteTime -lt (Get-Date).AddDays(-$days)
$old | Measure-Object Length -Sum | Select-Object Count, @{ n = 'MB'; e = { [int]($_.Sum / 1MB) } }
$old | Remove-Item -WhatIf
```

Run step 5 again afterwards and record the free space.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `Get-Item : Cannot find path 'IIS:\AppPools\...'` or `Get-WebApplication` prints nothing | Not elevated, or Windows PowerShell's module not loaded in PowerShell 7 | Run as administrator; `Import-Module WebAdministration -SkipEditionCheck`. |
| `The process cannot access the file '...u_ex<date>.log' because it is being used by another process.` | Today's log read without sharing (for example `Get-Content` in another script) | Use step 3's reader, which opens it shared. |
| Step 3 prints nothing but annotators see failures | The failures are not 500s (a 401 or 403 is a sign-in or permission problem), or they happened in another site's log | [Manage users and permissions](manage-users-and-permissions.md); check `Get-Website` for the site that serves `websvc`. |
| `Get-WinEvent : The RPC server is unavailable.` | `-ComputerName` from another machine; remote event log access is not open | Run step 4 on the IIS host. |
| Disk still full after step 6 | Something else grows: Windows Update, the tile folders, a database on the same disk | `Get-ChildItem C:\ -Directory -Force` and measure the largest; ask before deleting anything not listed here. |
