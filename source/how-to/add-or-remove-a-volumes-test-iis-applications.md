---
page-kind: how-to
sources:
  - Viking:.cursor/skills/deploy-iis-services/SKILL.md
  - Viking:Documentation/source/deployment/iis_legacy_services.rst
  - Viking:Scripts/Deploy-ExportApplication.ps1
  - Viking:deploy/Deploy-VikingIis.ps1
  - Viking:Servers/DataExport/web.config
  - Viking:Servers/DataExport/appsettings.json
  - "IIS host, read-only inspection 2026-12-06: the existing <volume>Test applications, their pools and folders"
  - "Microsoft Learn: AppCmd.exe (add app, add apppool, delete app, delete apppool, add backup)"
  - "Microsoft Learn: ASP.NET Core Module, one in-process application per application pool"
---

# Add or remove a volume's test (Debug) IIS applications

Give one volume a second set of IIS applications that run the Debug build of OData, the WCF annotation server and
Export, so a server fault can be reproduced with a full stack trace; and take that set away again.

Every deploy copies a Debug build next to the Release build (`C:\Services\Debug\<service>`,
[How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md)). Nothing serves it until a
test application points at it.

```{warning}
A test application copies the volume's `web.config`, so it uses **the same annotation database**. OData and Export
only read it. Anything saved through the test annotation application is a real edit to the volume's annotations,
the same as a save from Viking. Test with an account and a structure you can put back
([Restore one volume's annotation database](restore-a-volume-annotation-database.md) is the way back from a bad
write).
```

```{important}
Every step marked **changes IIS** is **untested** as written here: it follows the IIS host's existing test
applications (read 2026-12-06), the Viking scripts in `sources:` and Microsoft's `appcmd` documentation. The steps
marked **read-only** change nothing. Report what happens to the Docs session so the page can be fixed.
```

Every command runs on the IIS host in PowerShell 7 as administrator. Below, `<volume>` is the volume's IIS
application name (for example `RC1`), and `<site>` is `Default Web Site` unless `VIKING_IIS_SITE_NAME` says
otherwise. The site root is `C:\inetpub\wwwroot` and the deploy root `C:\Services`; use yours if they differ
(`Deploy-VikingIis.ps1 -Action Status` prints both).

## What the test set looks like

The host's existing test sets are a sibling application `/<volume>Test` beside `/<volume>`, with the same three
children:

| Application | Pool | Folder |
|---|---|---|
| `/<volume>Test` | `<volume>Test` (.NET v4.0) | `<site root>\<volume>Test`, holding a copy of the volume's `web.config` |
| `/<volume>Test/OData` | `<volume>Test` | `C:\Services\Debug\OData` |
| `/<volume>Test/Annotation` | `<volume>Test` | `C:\Services\Debug\AnnotationService` |
| `/<volume>Test/Export` | `net9-<volume>Test` (No Managed Code) | `<site root>\<volume>Test\Export`, whose `web.config` runs `C:\Services\Debug\Export\DataExport.dll` |

The test URLs are then `https://websvc.<domain>/<volume>Test/OData/...` and so on. Export needs its own pool: IIS
runs only one in-process ASP.NET Core application per pool.

Viking reaches a test annotation application only through a VikingXML whose `VolumeToEndpoint` names it
([Add a volume to the services](add-a-volume-to-the-services.md), step 1). OData and Export are reached by URL, which
is how most server faults are reproduced ([Debug the IIS services](debug-the-iis-services.md)).

## Add the test applications

### 1. See what exists (read-only)

% check: skip runs on the IIS host
```powershell
Import-Module WebAdministration
$site = 'Default Web Site'; $vol = '<volume>'; $test = "${vol}Test"
Get-WebApplication -Site $site | Where-Object { $_.path -match "^/$vol(Test)?(/|$)" } |
  Select-Object path, applicationPool, PhysicalPath | Format-Table -AutoSize
Get-Item "IIS:\AppPools\$test", "IIS:\AppPools\net9-$test" -ErrorAction SilentlyContinue | Select-Object name, state
```

If `/<volume>Test` is listed already, stop: compare it with the table above instead of adding a second one. Note the
volume pool's identity; step 4 needs it:

% check: skip runs on the IIS host
```powershell
$volPool = (Get-WebApplication -Site $site | Where-Object path -eq "/$vol").applicationPool
(Get-Item "IIS:\AppPools\$volPool").processModel | Select-Object identityType, userName
```

### 2. Check the Debug build is current (read-only)

The test set is only useful if Debug holds the same commit as Release. Both are copied by every deploy
([Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md)); compare the main assemblies:

% check: skip runs on the IIS host
```powershell
'OData\bin\ConnectomeODataV4.dll', 'AnnotationService\bin\AnnotationService.dll', 'Export\DataExport.dll' | ForEach-Object {
  $r = Get-Item "C:\Services\Release\$_" -ErrorAction SilentlyContinue
  $d = Get-Item "C:\Services\Debug\$_" -ErrorAction SilentlyContinue
  '{0,-46} Release {1:yyyy-MM-dd HH:mm}  Debug {2:yyyy-MM-dd HH:mm}' -f $_, $r.LastWriteTime, $d.LastWriteTime
}
```

Dates more than a few minutes apart mean the last deploy skipped Debug: deploy both first.

### 3. Snapshot the IIS configuration (writes a backup only)

% check: skip runs on the IIS host
```powershell
$appcmd = "$env:windir\system32\inetsrv\appcmd.exe"
& $appcmd add backup "viking-$(Get-Date -Format yyyyMMdd-HHmm)"
```

How to restore from it: [Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md),
step 4.

### 4. Create the folder and the pool (changes IIS; untested)

Copy the volume's `web.config` file to file. It holds the connection strings: don't open or print it.

% check: skip runs on the IIS host
```powershell
$root = 'C:\inetpub\wwwroot'
New-Item -ItemType Directory "$root\$test" | Out-Null
Copy-Item "$root\$vol\web.config" "$root\$test\web.config"
& $appcmd add apppool /name:$test /managedRuntimeVersion:v4.0
```

If step 1 showed the volume pool's `identityType` as `SpecificUser` (the account that may reach the database), set
the same account on the new pool in IIS Manager (**Application Pools >** `<volume>Test` **> Advanced Settings >
Identity**), typing the password there, not in the shell. Without it, OData and the annotation server can't sign in
to SQL Server.

### 5. Add the application and its OData and annotation children (changes IIS; untested)

% check: skip runs on the IIS host
```powershell
& $appcmd add app /site.name:$site /path:/$test /physicalPath:"$root\$test" /applicationPool:$test
& $appcmd add app /site.name:$site /path:/$test/OData /physicalPath:C:\Services\Debug\OData /applicationPool:$test
& $appcmd add app /site.name:$site /path:/$test/Annotation /physicalPath:C:\Services\Debug\AnnotationService /applicationPool:$test
```

Leave out the `Annotation` line if you don't need to debug saves; that keeps the test set read-only.

### 6. Add the Export child (changes IIS; untested)

Run `Scripts\Deploy-ExportApplication.ps1` from a Viking checkout on `dev` (from Viking `9145f9150` it addresses
`/<volume>Test/Export`, not the site-root `/Export` of the Export Portal). Give it the Debug binaries with
`-SourceFolder`; without it, it takes `C:\Services\Release\Export`:

% check: skip runs on the IIS host
```powershell
.\Scripts\Deploy-ExportApplication.ps1 -RelativePath $test -RootFolder $root `
  -SourceFolder C:\Services\Debug\Export -UrlBase https://websvc.<domain>/
```

Reading the code, it creates `$root\$test\Export` with `logs`, `Output` and `Resources`, copies `web.config` and
`appsettings.json` from the Debug folder, points `web.config` at `C:\Services\Debug\Export\DataExport.dll`, sets
`VolumeURL` to `https://websvc.<domain>/<volume>Test` and `ODataURL` to that plus `/OData`, copies `Content` and
`Resources`, creates the pool `net9-<volume>Test` (No Managed Code) if it is missing, and adds the application
`/<volume>Test/Export` on it. Run it again after a Debug deploy that changes `Content` or `Resources`; it keeps
`logs` and `Output`, and from Viking `5d493dad` the `Corrections` section of `appsettings.json`. A new test
application has none, so the script warns `No previous Corrections section` and its Morphology exports are
uncorrected until `Corrections:StosGroup` is set
([Switch a published volume's default transform safely](switch-a-volumes-default-transform.md), step 7).

`Deploy-VikingIis.ps1 -Action Export` is not the tool here: its source folder is `<DeployRoot>\Release\Export`
unless you pass `-ExportSourceFolder`.

`ODataURL` points at the test OData, so an Export fault and an OData fault show up in the same Debug build. Export
calls it server to server, so the IIS host must reach `websvc.<domain>` by that name. Without `Resources`, every
morphology export fails while network and motif exports work.

### 7. Check (read-only)

Step 1 again: the four applications and two pools in the table, all `Started`. Then:

% check: skip runs against the live IIS host
```powershell
$base = "https://websvc.<domain>/$test"
foreach ($p in 'OData/Scale()', 'Annotation/Service.svc', 'Export/') {
  try { "$p -> $((Invoke-WebRequest "$base/$p" -UseBasicParsing).StatusCode)" }
  catch { "$p -> $($_.Exception.Response.StatusCode.value__) $($_.Exception.Message)" }
}
```

Normal: `200` on each, and `Scale()` gives the same X, Y and Z scale as `https://websvc.<domain>/<volume>/OData/Scale()`.
A different scale means the `web.config` copy is not the volume's. Then
[Check the IIS host's health](check-the-iis-host.md) step 1: the volume's own applications are unchanged.

## Remove the test applications

### 1. List what will go (read-only)

% check: skip runs on the IIS host
```powershell
Import-Module WebAdministration
$site = 'Default Web Site'; $test = '<volume>Test'
$testApps = Get-WebApplication -Site $site | Where-Object { $_.path -eq "/$test" -or $_.path -like "/$test/*" }
$testApps | Select-Object path, applicationPool, PhysicalPath | Format-Table -AutoSize
$pools = $testApps.applicationPool | Sort-Object -Unique
Get-WebApplication -Site $site | Where-Object { $_.applicationPool -in $pools -and $_.path -notin $testApps.path } |
  Select-Object path, applicationPool
```

The last command lists **other** applications that use the same pools. On the host, a test pool also serves
another application; any pool listed there stays.

### 2. Snapshot the IIS configuration

As in step 3 above. Copy anything you want to keep from `<site root>\<volume>Test\Export\logs`.

### 3. Delete the applications, children first (changes IIS; untested)

% check: skip runs on the IIS host
```powershell
$appcmd = "$env:windir\system32\inetsrv\appcmd.exe"
$testApps | Sort-Object { $_.path.Length } -Descending | ForEach-Object { & $appcmd delete app "$site$($_.path)" }
```

### 4. Delete the pools no one else uses (changes IIS; untested)

Only the pools step 1's last command did **not** list:

% check: skip runs on the IIS host
```powershell
& $appcmd delete apppool "net9-$test"
& $appcmd delete apppool "$test"
```

### 5. Delete the folder (untested)

It holds a copy of the volume's connection strings, so don't leave it behind. Only the folder the application used;
the volume's own folder and `C:\Services\Debug` stay.

% check: skip runs on the IIS host
```powershell
Remove-Item -LiteralPath 'C:\inetpub\wwwroot\<volume>Test' -Recurse -WhatIf
Remove-Item -LiteralPath 'C:\inetpub\wwwroot\<volume>Test' -Recurse
```

### 6. Check (read-only)

`https://websvc.<domain>/<volume>Test/OData/` answers 404, and every line of
[Check the IIS host's health](check-the-iis-host.md) steps 1 and 2 for the volume itself is as before.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `ERROR ( message:Failed to add duplicate collection entry of type 'application' ... )` | The application exists already. | Step 1; compare it with the table rather than adding it again. |
| `ERROR ( message:Failed to add duplicate collection entry of type 'add' with unique key attribute 'name' set to '<pool>' )` | The pool exists already. | Use it only if no other application uses it (Remove, step 1); otherwise pick another name. |
| `ERROR ( message:Cannot find APP object with identifier ... )` from `delete app` | Path typed wrong, or already removed. | Remove, step 1, and use the paths it prints. |
| 503 on every test URL | The pool is stopped, often after a logon failure with a wrong pool identity. | Add, step 4: set the identity, then start the pool. |
| `Scale()` answers 500 on the test URL only | The `web.config` copy is missing or not the volume's. | Add, step 4 again (copy the file). |
| `Export/` answers 500.30 or 500.31 | The Export `web.config` does not point at an existing `DataExport.dll`, or the pool runs managed code. | Check the `arguments` path; the pool `net9-<volume>Test` must have an empty `.NET CLR version`. Read `Export\logs\stdout_*.log`. |
| `Export/` answers 500.35 | Two in-process ASP.NET Core applications share one pool. | Give Export its own pool (Add, step 6). |
