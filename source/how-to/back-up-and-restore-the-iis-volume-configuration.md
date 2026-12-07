---
page-kind: how-to
sources:
  - Viking:Documentation/source/deployment/iis_legacy_services.rst
  - Viking:Scripts/ConfigureIIS.ps1
  - Viking:Scripts/Deploy-ExportApplication.ps1
  - Viking:deploy/Deploy-VikingIis.ps1
  - Viking:deploy/examples/example.viking-iis.run.env
  - Viking:Servers/WebAppSettings/AppSettings.cs
  - Viking:Servers/WebAppSettings/Web.config
  - "Microsoft Learn: Getting Started with AppCmd.exe, Managing Backups (appcmd add/list/restore backup)"
  - "Microsoft Learn: Configuration History <configHistory> (default path %SystemDrive%\\inetpub\\history, 10 kept)"
  - "Microsoft Learn: Shared Configuration with IIS 7, Appendix 3 (iisConfigurationKey, iisWasKey)"
---

# Back up and restore the IIS host's per-volume configuration

Save each volume's IIS settings (application pools, applications, connection strings and scale settings) so a lost
or broken volume can be served again exactly as before.

The IIS deploy copies binaries and never writes these settings
([How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md)), and the database and
host backups ([Back up the server data](back-up-the-server-data.md)) do not include them. They are typed in by hand
when a volume is added ([Add a volume to the services, step 3](add-a-volume-to-the-services.md)). The scale settings
matter most: OData's `Scale()` and every export read them, not the database, so a wrong value silently changes every
length, area and distance a scientist measures in that volume.

```{important}
The read-only steps (marked **read-only**) change nothing on the host and can be run at any time. Steps 2 and 3 only
write files to your backup folder. The restore (step 4) changes IIS and is **untested**: it follows the Microsoft
documentation for `appcmd` and the Viking scripts in `sources:`. Report what happens to the Docs session so the page
can be fixed.
```

Every command runs on the IIS host in PowerShell 7 as administrator. Below, `<volume>` is the volume's IIS folder
and application name (for example `RC1`) and `<site>` the IIS site, `Default Web Site` unless your
`VIKING_IIS_SITE_NAME` says otherwise.

## What belongs to one volume

| What | Where | Holds |
|---|---|---|
| Volume application | IIS configuration (`applicationHost.config`), path `/<volume>` | Its physical folder and application pool |
| Child applications | IIS configuration, `/<volume>/Annotation`, `/<volume>/OData`, `/<volume>/Export`, and any `...Test` | Each one's pool and its folder under `C:\Services\Release` or `C:\Services\Debug` (Export: the volume's own `Export` folder) |
| Application pools | IIS configuration | The volume's .NET 4 pool, the annotation pool if separate, `net9-<volume>` for Export. A pool that runs as a domain account stores that account's password. |
| Volume `web.config` | The volume folder, for example `C:\inetpub\wwwroot\<volume>\web.config` | Connection strings (`VikingDatabaseConnection`, `VikingApplicationServices`) and the application settings every child inherits: `XScaleValue`, `YScaleValue`, `ZScaleValue`, their `...ScaleUnits`, the name of the connection string to use, `EndpointURL` and others |
| Export settings | `<volume folder>\Export\web.config` and `appsettings.json` | Written by `Deploy-ExportApplication.ps1` (`VolumeURL`, `ODataURL`, path to the Export binaries) |

```{warning}
The connection strings, `EndpointPassword`, `IdentityServerClientSecret` and pool passwords are secrets. Never print
`web.config`, `applicationHost.config` or an `appcmd ... /config` export to the screen, a log, a ticket or chat.
Write them only into encrypted storage. The checks below print names and scale values, never other values.
```

The shared binaries and their server-owned files (`C:\Services\Release\...`) are not per-volume; the deploy backs
them up itself before each copy ([How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md)).

## 1. List what the volume has (read-only)

% check: skip runs on the IIS host
```powershell
Import-Module WebAdministration
$site = 'Default Web Site'; $vol = '<volume>'
$apps = Get-WebApplication -Site $site | Where-Object { $_.Path -eq "/$vol" -or $_.Path -like "/$vol/*" }
$apps | Select-Object Path, applicationPool, PhysicalPath
$apps.applicationPool | Sort-Object -Unique | ForEach-Object {
  $p = Get-Item "IIS:\AppPools\$_"
  [pscustomobject]@{ Pool = $p.name; Runtime = $p.managedRuntimeVersion; Identity = $p.processModel.identityType; State = $p.state }
}
```

Expect the volume's application, its `Annotation`, `OData` and `Export` children, and the pools they use. A pool whose
`Identity` is `SpecificUser` stores a password: its export (step 2) is a secret.

Then the names in the volume's `web.config`, and the scale values:

% check: skip runs on the IIS host
```powershell
$dir = ($apps | Where-Object Path -eq "/$vol").PhysicalPath
[xml]$cfg = Get-Content (Join-Path $dir 'web.config')
$cfg.configuration.connectionStrings.add.name
$cfg.configuration.appSettings.add.key
$cfg.configuration.appSettings.add | Where-Object key -like '*Scale*' | Select-Object key, value
```

If `connectionStrings` prints nothing but the file has `EncryptedData`, the section was encrypted with
`aspnet_regiis`; it can be read only on this machine (see the table at the end).

Compare the scale with the database and with OData, as in
[Create and register a volume database, step 9](create-and-register-a-volume-database.md): open
`https://websvc.<domain>/<volume>/OData/Scale()`. Write the values in your backup notes; they are not secret.

## 2. Export the volume's IIS configuration

Write everything into one folder on encrypted storage, `<encrypted folder>`. Nothing in IIS changes.

% check: skip runs on the IIS host
```powershell
$appcmd = "$env:windir\system32\inetsrv\appcmd.exe"
$stamp = Get-Date -Format yyyyMMdd-HHmm
$out = "<encrypted folder>\iis-$vol-$stamp"
New-Item -ItemType Directory $out | Out-Null
# Applications, parent first: one file each, so each can be restored alone.
foreach ($a in $apps | Sort-Object { $_.Path.Length }) {
  $name = ($a.Path.Trim('/') -replace '/', '_')
  & $appcmd list app "$site$($a.Path)" /config /xml | Set-Content "$out\app-$name.xml"
}
# Application pools. May hold a pool account's password in plain text: never open these on screen.
foreach ($p in $apps.applicationPool | Sort-Object -Unique) {
  & $appcmd list apppool "$p" /config /xml | Set-Content "$out\pool-$p.xml"
}
# The volume folder's own settings (not Export\Output or Export\logs, which are generated).
Copy-Item (Join-Path $dir 'web.config') "$out\web.config"
Copy-Item (Join-Path $dir 'Export\web.config') "$out\Export.web.config" -ErrorAction SilentlyContinue
Copy-Item (Join-Path $dir 'Export\appsettings.json') "$out\Export.appsettings.json" -ErrorAction SilentlyContinue
Get-ChildItem $out | Select-Object Name, Length
```

Every file listed has a length above zero. Keep the export with the database backups of the same day, so a
restored database meets the settings it was served with.

## 3. Snapshot the whole IIS configuration

A full copy of `applicationHost.config` (every volume, pool, binding and module), kept on the host:

% check: skip runs on the IIS host
```powershell
& $appcmd add backup "viking-$stamp"
& $appcmd list backups
```

The snapshot is written to `%windir%\system32\inetsrv\backup\viking-<stamp>`; copy that folder into `$out` too.
IIS also keeps its own history of the last 10 configuration changes in `%SystemDrive%\inetpub\history`
(`CFGHISTORY_...`), checked every two minutes; `appcmd list backups` shows both.

Take steps 2 and 3 before any IIS change: adding or retiring a volume, `Deploy-VikingIis.ps1 -Action ConfigureIIS`
(which recreates its pools and applications), and Windows or IIS upgrades.

## 4. Restore one volume (untested)

Use this when one volume's applications or settings are lost or wrong and the others are fine. A whole-server
restore (`appcmd restore backup`) would also roll back every other volume and stops IIS while it runs; keep it for
a host whose IIS configuration is lost as a whole.

1. **Read-only:** run step 1 and note what is missing or different from the export.
2. Put the volume folder's settings back (only if it is missing or wrong):

   % check: skip runs on the IIS host
   ```powershell
   New-Item -ItemType Directory -Force $dir | Out-Null
   Copy-Item "$out\web.config" (Join-Path $dir 'web.config')
   ```

3. Add any missing pool, then any missing application, parent first. `add ... /in` creates only what does not
   exist yet; it fails on a name that already exists, so remove or skip that one rather than forcing it:

   % check: skip runs on the IIS host
   ```powershell
   Get-Content "$out\pool-<pool>.xml" -Raw | & $appcmd add apppool /in
   Get-Content "$out\app-<volume>.xml" -Raw | & $appcmd add app /in
   Get-Content "$out\app-<volume>_OData.xml" -Raw | & $appcmd add app /in
   ```

   Repeat for `Annotation`, `Export` and each `...Test` file.
4. For Export, also put back its folder settings, then create the folder's `logs`, `Output` and `Resources`:

   % check: skip runs on the IIS host
   ```powershell
   New-Item -ItemType Directory -Force (Join-Path $dir 'Export\logs'), (Join-Path $dir 'Export\Output'), (Join-Path $dir 'Export\Resources') | Out-Null
   Copy-Item "$out\Export.web.config" (Join-Path $dir 'Export\web.config')
   Copy-Item "$out\Export.appsettings.json" (Join-Path $dir 'Export\appsettings.json')
   ```

5. **Read-only:** run step 1 again. The applications, pools, connection-string names and scale values match the
   export. Then:
   - `https://websvc.<domain>/<volume>/OData/` answers with the OData service document;
   - `https://websvc.<domain>/<volume>/OData/Scale()` gives the values in your notes;
   - the volume opens in Viking with its annotations ([Check the services each day](check-the-services-each-day.md)).

### On a new IIS host

Install IIS, the certificate and the binaries first ([Recover the whole site](recover-the-whole-site.md), the IIS
host), then step 4 for each volume. Pool passwords in `applicationHost.config` and an `aspnet_regiis`-encrypted
`connectionStrings` section are encrypted with keys that belong to the old machine (the `iisConfigurationKey` and
`iisWasKey` containers, and the machine's RSA key for `aspnet_regiis`). The `appcmd ... /xml` exports from step 2
carry the pool passwords in plain text, so they restore on any host; a copy of the old `applicationHost.config`
does not, unless those keys were exported from the old host (`aspnet_regiis -px ... -pri`). If neither is
available, set the pool account's password again in IIS Manager.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `ERROR ( message:Failed to add duplicate collection entry of type 'application' ... )` from `add app /in` | That application exists already. | Compare it with the export (step 1); remove it only if it is wrong, then add it again. |
| `ERROR ( message:Cannot find APP object with identifier ... )` from `list app` | The application path is not in IIS (typo, or already lost). | Run step 1; use the paths it prints. |
| HTTP 500 with `Could not load file or assembly` after a restore | The binding redirects in a shared `Web.config` under `C:\Services` differ from the build. | Not a per-volume setting: redeploy, as in [How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md). |
| `XScaleValue not configured in AppSettings or environment variables` (or another scale key) | The volume `web.config` lost its scale settings. | Step 4.2 from the export; see [Create and register a volume database, step 8](create-and-register-a-volume-database.md) for the values. |
| `Connection string <name> has a null ConnectionStringSettings value` | The connection string the volume names is missing from its `web.config`. | Step 4.2. |
| A pool starts, then stops; the System event log shows a logon failure for the pool identity | The pool's password did not survive the move to a new host. | Set the identity's password in IIS Manager (**Application Pools >** pool **> Advanced Settings > Identity**). |
