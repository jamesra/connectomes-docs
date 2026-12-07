---
page-kind: how-to
sources:
  - Viking:deploy/Deploy-VikingIis.ps1
  - Viking:deploy/examples/example.viking-iis.run.env
  - Viking:Scripts/Deploy-ExportApplication.ps1
  - Viking:Scripts/ConfigureIIS.ps1
  - Viking:Documentation/source/deployment/iis_legacy_services.rst
  - "Microsoft Learn: AppCmd.exe (list app, delete app, list apppool, stop apppool, delete apppool, add backup)"
  - "Microsoft Learn: IIS log file format (W3C #Fields header, u_ex<yymmdd>.log, times in UTC)"
---

# Retire a volume's IIS applications and pools

Remove one retired volume's applications (the volume, its `Annotation`, `OData` and `Export` children and its
`...Test` set) and the application pools only it used from the IIS host, without touching any other volume.

This is step 5 of [Retire a volume](retire-a-volume.md) in detail. Do it after that page's steps 2 and 3: the
database archive is confirmed and the volume is gone from Identity, so no annotator is sent to these applications
any more. Removing them deletes nothing traced: the annotations live in the database archive, and the volume's
settings (connection strings, scale) go into the export in step 4 below, so the volume can be served again exactly
as before ([Bring a retired volume back read-only](bring-a-retired-volume-back-read-only.md)).

```{important}
Steps marked **read-only** change nothing and can be run at any time. Steps marked **changes IIS** are
**untested** as written here: they follow the Viking scripts in `sources:`, the per-volume layout in
[Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md)
and Microsoft's `appcmd` documentation. Report what happens to the Docs session so the page can be fixed.
```

Every command runs on the IIS host in PowerShell 7 as administrator. Below, `<volume>` is the volume's IIS
application name (for example `RC2`) and `<site>` is `Default Web Site` unless `VIKING_IIS_SITE_NAME` in the
`viking-iis` run env says otherwise.

## 1. List the volume's applications (read-only)

Match the volume's paths exactly. A wildcard such as `/<volume>*` also catches other volumes whose names start the
same way (`/RC1*` matches `/RC10`).

% check: skip runs on the IIS host
```powershell
Import-Module WebAdministration
$site = 'Default Web Site'; $vol = '<volume>'
$mine = Get-WebApplication -Site $site | Where-Object {
  $_.path -in "/$vol", "/${vol}Test" -or $_.path -like "/$vol/*" -or $_.path -like "/${vol}Test/*"
}
$mine | Select-Object path, applicationPool, PhysicalPath | Format-Table -AutoSize
```

Expect `/<volume>` with `Annotation`, `OData` and `Export` children, and, if the volume had a test set,
`/<volume>Test` with the same children ([What the test set looks like](add-or-remove-a-volumes-test-iis-applications.md)).
A volume served read-only may have no `Annotation`. If nothing is listed, the applications are gone already; go to
step 9.

## 2. Find the pools other volumes share (read-only)

Pools are shared on this host: one pool can serve applications of several volumes, and a deleted or stopped shared
pool takes those volumes down too.

% check: skip runs on the IIS host
```powershell
$pools = $mine.applicationPool | Sort-Object -Unique
$others = Get-WebApplication -Site $site | Where-Object { $_.applicationPool -in $pools -and $_.path -notin $mine.path }
$others | Select-Object applicationPool, path | Format-Table -AutoSize
$own = $pools | Where-Object { $_ -notin $others.applicationPool }
"Pools only this volume uses: $($own -join ', ')"
```

| Pool | What happens to it |
|---|---|
| Listed in the first table (used by another application) | **Stays.** Only this volume's applications are removed from it. |
| In `Pools only this volume uses` | Stopped in step 6 and deleted in step 8. Usually `net9-<volume>` (Export) and, where the volume had its own, its .NET 4 pool. |

Write both lists in your notes; step 10 checks against them.

## 3. Check nothing still calls it (read-only)

Analysis scripts call OData and Export by URL, without Identity, so removing the volume from Identity does not stop
them. Count the last seven days' requests to the volume's paths in the IIS logs (no addresses or query strings are
printed):

% check: skip runs on the IIS host
```powershell
$s = Get-Website $site
$logDir = Join-Path ([Environment]::ExpandEnvironmentVariables($s.logFile.directory)) "W3SVC$($s.id)"
$since = (Get-Date).ToUniversalTime().AddDays(-7)
$rows = foreach ($file in Get-ChildItem $logDir -Filter 'u_ex*.log' | Where-Object LastWriteTime -gt $since) {
  $fields = $null
  $reader = [IO.StreamReader]::new([IO.FileStream]::new($file.FullName, 'Open', 'Read', 'ReadWrite'))
  while ($null -ne ($line = $reader.ReadLine())) {
    if ($line.StartsWith('#Fields: ')) { $fields = $line.Substring(9).Split(' '); continue }
    if ($line.StartsWith('#') -or -not $fields) { continue }
    $v = $line.Split(' ')
    $stem = $v[[array]::IndexOf($fields, 'cs-uri-stem')]
    $first = $stem.Split('/')[1]
    if ($first -ne $vol -and $first -ne "${vol}Test") { continue }
    [pscustomobject]@{ Path = ($stem.Split('/') | Select-Object -First 3) -join '/'; Day = $v[0] }
  }
  $reader.Dispose()
}
$rows | Group-Object Path, Day | Select-Object Count, Name | Sort-Object Name | Format-Table -AutoSize
```

Normal: nothing, or a few requests on the days before Identity was changed. Requests every day after it mean
someone still uses the volume, most often an analysis script reading OData. Tell the volume owner before going on:
once the applications are gone, those requests answer 404.

## 4. Back up the volume's IIS configuration (writes a backup only)

Run steps 2 and 3 of [Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md):
the export of this volume's applications, pools and `web.config` files into encrypted storage, and an
`appcmd add backup` snapshot of the whole configuration. That export is what
[Bring a retired volume back read-only](bring-a-retired-volume-back-read-only.md) restores from. Check its file list
shows one `app-...` file per application from step 1 and one `pool-...` file per pool from step 2, each with a
length above zero. Don't go on without it.

## 5. Take the volume out of the IIS run env (changes the run env)

Remove `<volume>` from `VIKING_IIS_VOLUMES` in `Run/viking-iis/viking-iis.run.env` on the IIS host. Every
`Deploy-VikingIis.ps1 -Action Export` creates the Export application and the `net9-<volume>` pool again for each
volume in that list. Then check, in a new shell:

% check: skip runs on the IIS host
```powershell
.\deploy\Deploy-VikingIis.ps1 -Action Status
```

The `Volumes` line no longer names the volume.

## 6. Stop the pools only it uses, and wait (changes IIS; untested; undone by starting them)

Stopping is the reversible half: the applications and their settings stay, and requests to them answer 503.

% check: skip runs on the IIS host
```powershell
$appcmd = "$env:windir\system32\inetsrv\appcmd.exe"
foreach ($p in $own) { & $appcmd stop apppool /apppool.name:"$p" }
```

Then run [Check the IIS host's health](check-the-iis-host.md) steps 1 and 2: every other volume still answers `200`,
and every pool any other application uses is `Started`. Leave it a day or more, as the volume owner chooses: if
someone reports a missing volume, `& $appcmd start apppool /apppool.name:"<pool>"` puts it back at once.

A pool that other volumes share is not stopped; this volume's applications on it keep answering until step 7.

## 7. Delete the applications, children first (changes IIS; untested)

Re-run step 1 first, so `$mine` is current. Then:

% check: skip runs on the IIS host
```powershell
$mine | Sort-Object { $_.path.Length } -Descending | ForEach-Object {
  & $appcmd delete app "$site$($_.path)"
}
```

Each line prints `APP object "<site>/<path>" deleted`. Deleting an application removes it from the IIS
configuration only. Its folder and the shared binaries in `C:\Services\Release` and `C:\Services\Debug` stay; the
binaries serve every other volume.

## 8. Delete the pools only it used (changes IIS; untested)

Only the pools step 2 printed under `Pools only this volume uses`. Check again that nothing uses them now:

% check: skip runs on the IIS host
```powershell
Get-WebApplication -Site $site | Where-Object applicationPool -in $own | Select-Object path, applicationPool
```

No output means none does. Then:

% check: skip runs on the IIS host
```powershell
foreach ($p in $own) { & $appcmd delete apppool "$p" }
```

A pool that runs as a domain account stores that account's password; deleting the pool removes the stored copy, not
the account. Tell whoever manages the account if no other pool uses it.

## 9. Archive the volume's folders (changes files; untested)

The volume folder (step 1's `PhysicalPath` for `/<volume>`, normally `C:\inetpub\wwwroot\<volume>`) and its test
folder hold `web.config` with the connection strings, and the `Export` settings. Step 4's export already has copies;
the folders should not stay on the host with live connection strings in them. First look at what they hold:

% check: skip runs on the IIS host
```powershell
$dirs = @('C:\inetpub\wwwroot\<volume>', 'C:\inetpub\wwwroot\<volume>Test') | Where-Object { Test-Path $_ }
foreach ($d in $dirs) {
  Get-ChildItem $d | Select-Object Name, @{ n = 'MB'; e = { [int]((Get-ChildItem $_.FullName -Recurse -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum / 1MB) } }
}
```

Expect `web.config` and `Export` (with `logs`, `Output`, `Resources`) only, a few MB in all. If a folder holds
anything else (images, a `.VikingXML`, a large folder), stop and ask the volume owner: images stay where they are
([Retire a volume, step 6](retire-a-volume.md)). Otherwise move each folder into the
encrypted archive beside step 4's export, dry run first:

% check: skip runs on the IIS host
```powershell
foreach ($d in $dirs) { Move-Item -LiteralPath $d -Destination '<encrypted folder>' -WhatIf }
foreach ($d in $dirs) { Move-Item -LiteralPath $d -Destination '<encrypted folder>' }
```

## 10. Check (read-only)

1. Step 1 lists nothing.
2. `Get-Item "IIS:\AppPools\<pool>"` fails for each pool step 8 deleted, and every shared pool from step 2 is
   still listed and `Started`.
3. [Check the IIS host's health](check-the-iis-host.md) steps 1 and 2: no `MISSING` pool, and every remaining
   volume answers `200`.
4. `https://websvc.<domain>/<volume>/OData/` answers 404.

## Undo

Before step 7, start the pools again (step 6). After it, restore the applications, pools and folder from step 4's
export with [Back up and restore the IIS host's per-volume configuration, step 4](back-up-and-restore-the-iis-volume-configuration.md),
and add the volume back to `VIKING_IIS_VOLUMES`. The database must be online or restored first
([Retire a volume](retire-a-volume.md), "Bring a retired volume back").

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `ERROR ( message:Cannot find APP object with identifier ... )` from `delete app` | Path typed wrong, or already deleted. | Step 1 again; use the paths it prints. |
| `ERROR ( message:Cannot find APPPOOL object with identifier ... )` | The pool was deleted already, or the name has a typo. | `& $appcmd list apppool` and compare with step 2's notes. |
| Another volume answers 503 after step 6 or 8 | A pool it uses was stopped or deleted: it was shared after all. | Start it (`& $appcmd start apppool /apppool.name:"<pool>"`); if deleted, add it back from step 4's `pool-<pool>.xml` ([restore, step 4.3](back-up-and-restore-the-iis-volume-configuration.md)). |
| `Move-Item : The process cannot access the file ... because it is being used by another process.` | A worker process still holds a file in the folder. | Step 8 not done, or a shared pool still runs: `& $appcmd recycle apppool /apppool.name:"<pool>"` for the pool, then move again. |
| The Export application or `net9-<volume>` is back after a deploy | `<volume>` is still in `VIKING_IIS_VOLUMES`, or `-Volume` was passed by hand. | Step 5, then steps 7 and 8 for those two. |
