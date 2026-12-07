---
page-kind: how-to
sources:
  - Viking:deploy/Deploy-VikingIis.ps1
  - Viking:Scripts/ConfigureIIS.ps1
  - Viking:Scripts/Deploy-ExportApplication.ps1
  - Viking:Servers/VolumeAnnotationServices/Dockerfile
  - Viking:deploy/examples/example.viking-iis.run.env
  - Viking:.cursor/skills/deploy-iis-services/SKILL.md
  - Viking:Documentation/source/deployment/iis_legacy_services.rst
  - connectomes-deploy:stack.ps1
---

# Run Deploy-VikingIis.ps1 -Action ConfigureIIS safely

Know what `Deploy-VikingIis.ps1 -Action ConfigureIIS` deletes and resets on the IIS host before you run it, back up
first, and check the result.

```{warning}
`-Action ConfigureIIS` is destructive and restarts all of IIS. It:

- **deletes and recreates** the application pools `ConnectomeODataPool` and `DataExportPool`, and the applications
  `/odata` and `/dataexport` at the root of the site. Any setting you made on them by hand is lost: a pool that ran
  as a domain account goes back to `ApplicationPoolIdentity`, and the applications point at
  `<WebRoot>\odata` and `<WebRoot>\dataexport` again;
- **deletes** `iisstart.*` and `index.html` in the web root;
- adds the `.json` and `.wasm` MIME types for the **whole server**;
- grants `IIS_IUSRS` read and execute on `<WebRoot>\odata` and `<WebRoot>\dataexport`;
- turns on **detailed error pages** for the whole site (`httpErrors errorMode="Detailed"`), so remote callers see
  stack traces and file paths in every error page, on every volume;
- runs `iisreset /restart`: every volume's annotation server, OData, export and tiles stop for the restart, and
  Viking saves made during it fail.

It does not touch the WCF annotation application, the per-volume applications (`/<volume>/OData`,
`/<volume>/Annotation`, `/<volume>/Export`), their pools, the volume `web.config` files or `C:\Services`.
```

## Do you need it?

`ConfigureIIS` sets up the single-site layout of the Windows container (`Servers/VolumeAnnotationServices`): one
`/odata` and one `/dataexport` application at the site root. The volumes annotators use run from per-volume
applications under `/<volume>/` that point at `C:\Services\Release`
([How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md)). `ConfigureIIS` creates
none of those.

| You want to | Use instead |
|---|---|
| Publish a new volume | [Add a volume to the services](add-a-volume-to-the-services.md) |
| Deploy new OData, export or annotation binaries | [Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md); background in [How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md) |
| (Re)create a volume's `Export` application | `Deploy-VikingIis.ps1 -Action Export` ([Add a volume to the services](add-a-volume-to-the-services.md), step 3) |
| Install a renewed certificate | [Install and renew the IIS certificate](install-and-renew-the-iis-certificate.md) |
| Put back a lost volume's pools and applications | [Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md), step 4 |

Run `ConfigureIIS` only on a host that is meant to serve that single-site layout, or on a new IIS host before any
volume is added. On the production host, plan a time when nobody is tracing.

```{note}
`-Action Export` runs `Scripts\Deploy-ExportApplication.ps1`, which deletes and recreates the volume's `Export`
folder (with its `logs` and `Output`) and application. Problems with the IIS application paths it uses were
reported to the script's owner; until they are fixed, run step 1 below after an `-Action Export` and check that
`/<volume>/Export` points at `<volume>\Export` with the pool `net9-<volume>`.
```

Every command runs on the IIS host in PowerShell 7 as administrator, in the Viking checkout
(`VIKING_REPO_ROOT_HOST` in `host.env`). Steps 1 to 3 change nothing in IIS. Step 4 is the real run and is
**untested** as written here: it follows the scripts in `sources:`. Report what happens to the Docs session so the
page can be fixed.

## 1. Record what will be reset (read-only)

% check: skip runs on the IIS host
```powershell
Import-Module WebAdministration
$site = 'Default Web Site'   # VIKING_IIS_SITE_NAME, if set
Get-WebApplication -Site $site | Select-Object Path, applicationPool, PhysicalPath
'ConnectomeODataPool', 'DataExportPool' | ForEach-Object {
  if (Test-Path "IIS:\AppPools\$_") {
    $p = Get-Item "IIS:\AppPools\$_"
    [pscustomobject]@{ Pool = $p.name; Runtime = $p.managedRuntimeVersion
      Identity = $p.processModel.identityType; User = $p.processModel.userName }
  } else { "$_ does not exist" }
}
Get-WebConfigurationProperty -PSPath "MACHINE/WEBROOT/APPHOST/$site" `
  -Filter system.webServer/httpErrors -Name errorMode
```

Note down:

- whether `/odata` and `/dataexport` exist, and which pool and folder each uses;
- each pool's `Identity`. `SpecificUser` means a domain account whose password you must type in again after the
  run (IIS Manager, **Application Pools >** pool **> Advanced Settings > Identity**). Don't print the password;
- the `errorMode` value (on a default IIS, `DetailedLocalOnly`). Step 5 puts it back.

Make sure every volume application in the list points somewhere other than `<WebRoot>\odata` or
`<WebRoot>\dataexport`, and that no volume uses `ConnectomeODataPool` or `DataExportPool`. If one does, that
volume's pool is reset too: stop and ask whoever set the host up.

## 2. Back up the IIS configuration

Take steps 2 and 3 of
[Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md)
for every volume: the per-volume export and the `appcmd add backup` snapshot of the whole IIS configuration. Also
copy anything you want to keep from the web root (`iisstart.*`, `index.html`). Without the snapshot there is no way
back to the pool identities and error mode IIS had before.

## 3. Dry run (read-only)

Check which site and web root the run will use:

% check: skip runs on the IIS host
```powershell
.\deploy\Deploy-VikingIis.ps1 -Action Status
.\deploy\Deploy-VikingIis.ps1 -Action ConfigureIIS -WhatIf
```

`Status` prints `WebRoot` and `SiteName`. The second line prints only
`What if: Performing the operation "Recreate odata/dataexport pools and applications, then iisreset" on target "<site> (<webroot>)".`
and changes nothing. The wrapper takes `WebRoot` and `SiteName` from `-WebRoot` and `-SiteName`, else from
`VIKING_IIS_WEBROOT` and `VIKING_IIS_SITE_NAME`, else `C:\inetpub\wwwroot` and `Default Web Site`.

```{important}
Use `-WhatIf` only on `Deploy-VikingIis.ps1`. `Scripts\ConfigureIIS.ps1` has no `-WhatIf`; called directly it
always runs for real.
```

Then check that both folders exist and hold the built services:

% check: skip runs on the IIS host
```powershell
Test-Path C:\inetpub\wwwroot\odata, C:\inetpub\wwwroot\dataexport
```

Both must print `True`. Reading the code, a missing folder makes the permission step fail after the pools and
applications were already recreated, so IIS is left half-configured (untested).

## 4. Run it (changes IIS; untested)

Tell the annotators that every volume will stop for a minute, then:

% check: skip runs on the IIS host
```powershell
.\deploy\Deploy-VikingIis.ps1 -Action ConfigureIIS -WebRoot C:\inetpub\wwwroot -SiteName 'Default Web Site'
```

Pass the values `Status` showed. The script ends with `IIS Configuration Complete!` after `iisreset`.

## 5. Put back what it reset

1. **Error pages.** Unless you want detailed errors for the whole site, set back the value from step 1 (on a
   default IIS, `DetailedLocalOnly`):

   % check: skip runs on the IIS host
   ```powershell
   Set-WebConfigurationProperty -PSPath "MACHINE/WEBROOT/APPHOST/$site" `
     -Filter system.webServer/httpErrors -Name errorMode -Value DetailedLocalOnly
   ```

2. **Pool identities.** Set the account of each pool that step 1 showed as `SpecificUser`.
3. **Web root files.** Copy back any start page you saved in step 2.

## 6. Check (read-only)

1. Step 1 again: `/odata` and `/dataexport` exist with their pools; the volume applications are unchanged; the
   `errorMode` is what you set.
2. For each volume: `https://websvc.<domain>/<volume>/OData/Scale()` answers with the volume's scale, and
   `https://websvc.<domain>/<volume>/Annotation/Service.svc` answers 200.
3. Open a volume in Viking and save one small edit ([Check the services each day](check-the-services-each-day.md)).

To undo everything, restore the snapshot from step 2 (`appcmd restore backup`, step 4 of
[Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md)
explains when a whole-server restore is the right choice). It does not bring back deleted web root files.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `A parameter cannot be found that matches parameter name 'WhatIf'` | `Scripts\ConfigureIIS.ps1` was called directly. | Dry-run through `Deploy-VikingIis.ps1` (step 3). |
| `Cannot find path '...\odata' because it does not exist.` from `Get-Acl` | The web root has no `odata` or `dataexport` folder. | The pools and applications were already recreated. Put the folders in place and run step 4 again, or restore the step 2 snapshot. |
| A pool starts, then stops; the System event log shows a logon failure | It ran as a domain account before and now runs as `ApplicationPoolIdentity` or lost its password. | Step 5.2. |
| Error pages on `websvc.<domain>` show stack traces to everyone | `errorMode` is now `Detailed`. | Step 5.1. |
| `https://websvc.<domain>/` answers 403 or 404 instead of the start page | `iisstart.*` and `index.html` were deleted. | Step 5.3. The daily check passes either way (it only needs a status below 500). |
| Requests fail for a minute after the run | `iisreset /restart` restarted every application. | Wait, then step 6. |
