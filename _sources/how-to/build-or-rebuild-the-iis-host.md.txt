---
page-kind: how-to
sources:
  - Viking:Documentation/source/deployment/iis_legacy_services.rst
  - Viking:Documentation/source/server/IIS/IISServerConfig.png
  - Viking:Servers/VolumeAnnotationServices/Dockerfile
  - Viking:Servers/DataExport/DataExport.csproj
  - Viking:Servers/DataExport/web.config
  - Viking:Servers/ConnectomeODataV4/ConnectomeODataV4.csproj
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/web.config
  - Viking:deploy/Deploy-VikingIis.ps1
  - Viking:deploy/stacks.psd1
  - Viking:Scripts/Deploy-ExportApplication.ps1
  - Viking:Scripts/Deploy-ExportPortal.ps1
  - Viking:Scripts/Diagnose-ExportDeployments.ps1
  - Viking:Scripts/FixIISPermissions.ps1
  - "Viking commit 4c1c6a979: Scripts/ConfigureIIS.ps1 and -Action ConfigureIIS retired"
  - "Microsoft Learn: Install-WindowsFeature; Host ASP.NET Core on Windows with IIS (install the Hosting Bundle after IIS); HTTP Redirects <httpRedirect>"
---

# Build or rebuild the IIS host

The order, and the check after each part, for bringing up the Windows {term}`IIS` host from a bare server: Windows
features, runtimes, certificate, shared binaries, each volume's pools and applications, Export, test sets and the
Export Portal. Each part has its own page; this one is the running order.

The {term}`IIS host` serves what Viking opens for each volume: the WCF annotation server (where every traced location, link
and structure is saved), OData and Export (how annotations are read and exported for analysis). Use this page for a
new host, or to replace one that was lost; inside a whole-site recovery it is step 5 of
[Recover the whole site after losing several hosts](recover-the-whole-site.md). Why the services are laid out this
way: [How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md).

```{important}
Steps marked **read-only** change nothing. Every other step changes the new host and is **untested** as written
here: it follows the pages it links, the Viking scripts and the Microsoft documentation in `sources:`. Nothing on
this page touches another host, SQL Server or the domain. Report what happens to the Docs session so the page can be
fixed.
```

% check: skip-inline retired names
There is no single setup script. `Scripts\ConfigureIIS.ps1` and `Deploy-VikingIis.ps1 -Action ConfigureIIS` were
retired (Viking commit `4c1c6a979`): they built site-root `odata` and `dataexport` applications that no volume uses.
Don't use a copy of them. Every command below runs on the IIS host in an elevated PowerShell 7, unless the step says
otherwise.

## The order

| Step | Part | Why here |
|---|---|---|
| 1 | Take stock | You need the old host's settings before you can rebuild them. |
| 2 | Windows features and runtimes | Everything else runs on them; the .NET 9 Hosting Bundle must come after IIS. |
| 3 | Certificate | The WCF annotation server won't start without it. |
| 4 | Shared binaries and folder rights | Every volume's applications point at them. |
| 5 | Each volume's pools and applications | The volume answers from here on. |
| 6 | Each volume's Export | Needs the binaries (4) and the volume folder (5). |
| 7 | Test sets (optional) | Need the Debug binaries (4) and the volume (5). |
| 8 | The Export Portal | Calls each volume's Export (6). |
| 9 | Final check and the proxy | Only now send traffic to the host. |

## 1. Take stock (read-only)

Collect, before you start:

1. **The per-volume export** of the old host's IIS configuration (pools, applications, connection strings and scale
   settings), and the latest whole-configuration snapshot:
   [Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md),
   steps 2 and 3. Without them you rebuild each volume by hand in step 5.
2. **Each volume's scale** (X, Y and Z nm per pixel). Every length, area and distance a scientist measures through
   OData or Export is computed from these settings, not from the database:
   [Create and register a volume database](create-and-register-a-volume-database.md), step 8.
3. **The list of volumes**: the `VIKING_IIS_VOLUMES` line of the `viking-iis` run env
   (`Run\viking-iis\viking-iis.run.env`), and each volume's test set if it had one.
4. **The pool account** (when the databases are on another machine) and its password, from your password manager.
   See when it expires before you rely on it:
   [Change an IIS pool account's password](change-an-iis-pool-accounts-password.md#see-when-the-password-expires).
5. **The certificate**: `cert.pfx` from the web host
   ([Install and renew the IIS certificate](install-and-renew-the-iis-certificate.md)).
6. **Network**: the host's ports ([Ports and remote access](../reference/ports-and-remote-access.md): 443 and 22
   from the web host and campus, 1433 out to SQL Server), and the database owner's confirmation that this host's
   pool account may sign in to each annotation database.

## 2. Windows features and runtimes (changes the host; untested)

On Windows Server joined to the domain (the pools that reach SQL Server run as a domain account), with OpenSSH
installed ([Ports and remote access](../reference/ports-and-remote-access.md)):

% check: skip runs on the new IIS host
```powershell
Install-WindowsFeature Web-Server, Web-Default-Doc, Web-Static-Content, Web-Http-Errors, Web-Http-Redirect,
  Web-Http-Logging, Web-Request-Monitor, Web-Stat-Compression, Web-Filtering,
  Web-Net-Ext45, Web-Asp-Net45, Web-ISAPI-Ext, Web-ISAPI-Filter, NET-WCF-HTTP-Activation45,
  Web-Mgmt-Console, Web-Scripting-Tools
```

| Feature | Needed by |
|---|---|
| `Web-Server` and the common HTTP features | Everything |
| `Web-Http-Redirect` | The site root's redirect to the Export Portal (step 8) |
| `Web-Net-Ext45`, `Web-Asp-Net45`, `Web-ISAPI-Ext`, `Web-ISAPI-Filter` | OData and the WCF annotation server (.NET Framework 4.8) |
| `NET-WCF-HTTP-Activation45` | The WCF annotation server (`Service.svc`) |
| `Web-Mgmt-Console`, `Web-Scripting-Tools` | IIS Manager, and the `WebAdministration` module every script uses |

The old host also had Basic Authentication, IP and Domain Restrictions, Tracing and ASP.NET 3.5 installed
(`IISServerConfig.png` in `sources:`); nothing in the current code needs them. Add them only if the old host's
snapshot uses them.

Then install the **ASP.NET Core 9 Hosting Bundle** (`dotnet-hosting-9.<n>-win.exe` from Microsoft's .NET 9 download
page). DataExport targets `net9.0` and runs in-process in IIS through the ASP.NET Core Module. Install it **after**
IIS; installed before, it doesn't register the module, and you must run its installer again with **Repair**. Restart
IIS afterwards (`net stop was /y`, then `net start w3svc`).

**Check (read-only):**

% check: skip runs on the new IIS host
```powershell
Get-WindowsFeature Web-Server, Web-Http-Redirect, Web-Asp-Net45, NET-WCF-HTTP-Activation45 |
  Select-Object Name, InstallState
dotnet --list-runtimes | Select-String 'Microsoft.AspNetCore.App 9\.'
Import-Module WebAdministration
Get-WebGlobalModule | Where-Object Name -like 'AspNetCoreModule*' | Select-Object Name
```

Every feature `Installed`, one `Microsoft.AspNetCore.App 9.x` line, and `AspNetCoreModuleV2` listed.

## 3. Certificate (changes the host; untested)

[Install and renew the IIS certificate](install-and-renew-the-iis-certificate.md), steps 3 to 5: import `cert.pfx`
into the machine store and bind it to HTTPS on the site. From the dev box, `stack.ps1 certs install-iis -Target iis`
does the same. Its step 2 says how the WCF annotation server finds the certificate; check that this certificate
matches, or the annotation server fails on its first request.

**Check:** step 5 of that page.

## 4. Shared binaries and folder rights (changes the host; untested)

1. Copy all three services, Release and Debug, to `C:\Services` from the build machine:
   [Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md), steps 1 to 4. On a new host
   there is nothing to back up, and step 2's binding-redirect comparison has no server copy to compare with: take the
   `Web.config` files from the old host's backup of `C:\Services` if you have one, since they hold settings the
   deploy never writes ([How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md)).
2. Give each pool read access to the binaries, and Export's pools write access to their `logs` and `Output` folders.
   `Scripts\FixIISPermissions.ps1` does this for one Export application: set the three variables at its top
   (`$appPath`, `$binariesPath`, `$appPoolName`) and run it once per volume after step 6. It only adds rights
   (`icacls /grant`).

**Check (read-only):** the folders exist with the main assembly of each service:

% check: skip runs on the new IIS host
```powershell
'OData\bin\ConnectomeODataV4.dll', 'AnnotationService\bin\AnnotationService.dll', 'Export\DataExport.dll' |
  ForEach-Object { foreach ($c in 'Release', 'Debug') { '{0,-8} {1,-46} {2}' -f $c, $_, (Test-Path "C:\Services\$c\$_") } }
```

Every line ends in `True`.

## 5. Each volume's pools and applications (changes IIS; untested)

For every volume, either:

- **restore it** from the export of step 1:
  [Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md),
  step 4, and its section "On a new IIS host" (pool passwords may need typing again), or
- **create it** without an export: [Add a volume to the services](add-a-volume-to-the-services.md), step 3 (the volume
  folder and its `web.config`, the .NET 4 pool, the connection strings, the **Annotation** and **OData** child
  applications, and the scale settings from step 1).

If a pool runs as the domain account, set its identity and password:
[Change an IIS pool account's password](change-an-iis-pool-accounts-password.md), step 5.1 (the same password; no
domain change).

**Check (read-only):** [Check the IIS host's health](check-the-iis-host.md), steps 1 and 2: every pool `Started`, and
for each volume `OData/Scale()` answers with the scale in your notes. A different scale is wrong data, not a
cosmetic fault: fix it before step 6.

## 6. Each volume's Export (changes IIS; untested)

In a Viking checkout on `dev` on the IIS host, for the volumes in your list, dry run first:

% check: skip runs on the new IIS host
```powershell
.\deploy\Deploy-VikingIis.ps1 -Action Export -Volume <volume>,<volume> -DeployRoot C:\Services -UrlBase https://websvc.codepharm.net/ -WhatIf
```

Then the same line without `-WhatIf`. What it does for each volume:
[Diagnose and repair a volume's Export application](diagnose-and-repair-a-volumes-export-application.md), step 4.3.
Then item 2 of step 4 (`FixIISPermissions.ps1`) for each volume.

**Check (read-only):** step 2 of
[Diagnose and repair a volume's Export application](diagnose-and-repair-a-volumes-export-application.md): every
per-volume row says `none`. `odata-unreachable` here usually means the host can't yet reach
`websvc.codepharm.net` by name (the proxy is switched in step 9): it clears then, so run the check again after step
9.

## 7. Test sets (optional; changes IIS; untested)

For each volume that had a `/<volume>Test` set:
[Add or remove a volume's test IIS applications](add-or-remove-a-volumes-test-iis-applications.md), "Add the test
applications". **Check:** its step 7.

## 8. The Export Portal (changes IIS; untested)

The portal is the site-root application `/Export`, static files, on its own pool. `Deploy-ExportPortal.ps1` copies
files only, so create the folder, pool and application first, then turn on the site root's redirect to it:

% check: skip runs on the new IIS host
```powershell
$appcmd = "$env:windir\system32\inetsrv\appcmd.exe"
New-Item -ItemType Directory C:\inetpub\wwwroot\Export -Force | Out-Null
& $appcmd add apppool /name:net9-ExportPortal /managedRuntimeVersion:
& $appcmd add app /site.name:"Default Web Site" /path:/Export /physicalPath:C:\inetpub\wwwroot\Export /applicationPool:net9-ExportPortal
```

Then the site root's redirect, in IIS Manager: **Default Web Site > HTTP Redirect**, tick **Redirect requests to this
destination**, enter `/Export/`, tick **Only redirect requests to content in this directory (not subdirectories)**,
status code **Found (302)**, **Apply**. The old host's snapshot from step 1 holds its exact settings; match them if you
have it. The portal's own `web.config`, written by the deploy, turns the redirect off for `/Export`.

Then deploy the files: [Deploy and check the Export Portal](deploy-and-check-the-export-portal.md), steps 4 and 5.

**Check:** its step 6: `https://websvc.codepharm.net/` answers `302` to `/Export/`, and the portal lists the volumes.
Also check that the redirect did not catch a volume: `/<volume>/OData/` still answers `200`, not `302`.

## 9. Final check and the proxy

1. **Before the switch (read-only):** from the IIS host itself, with a hosts-file entry or `curl.exe --resolve`
   pointing `websvc.codepharm.net` at the new host, run step 6 of
   [Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md) for one volume: OData `Scale()`,
   `Annotation/Service.svc` and `Export/` each answer `200`.
2. **The switch (changes the web host; untested):** on the web host, set `VIKING_IIS_HOST` in `host.env` (or
   `VIKING_UPSTREAM_WEBSVC` in the `viking-proxy` run env) to the new host
   ([Ports and remote access](../reference/ports-and-remote-access.md), "How the proxy reaches each service") and
   redeploy `viking-proxy` ([Deploy and update stacks](deploy-and-update-stacks.md)). Remove any hosts-file entry from step 9.1.
3. **After the switch (read-only):** [Check the IIS host's health](check-the-iis-host.md), steps 1, 2 and 4;
   step 2 of [Diagnose and repair a volume's Export application](diagnose-and-repair-a-volumes-export-application.md)
   again; then open each volume in Viking and save one small edit, and download one small export
   ([Check the services each day](check-the-services-each-day.md)).
4. Take a fresh per-volume export and snapshot of the new host:
   [Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md),
   steps 2 and 3.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `Install-WindowsFeature : The term 'Install-WindowsFeature' is not recognized` | Not Windows Server (a Windows client has `Enable-WindowsOptionalFeature` with other names). | Use Windows Server. |
| Export answers HTTP 500.19 with error code `0x8007000d` | The ASP.NET Core Module is not installed; IIS can't read the `aspNetCore` section of Export's `web.config`. | Step 2: run the Hosting Bundle installer again (**Repair**), then restart IIS. |
| Export answers 500.30 or 500.31 | DataExport could not start: the runtime is missing or a file is wrong. | [Diagnose and repair a volume's Export application](diagnose-and-repair-a-volumes-export-application.md). |
| `Service.svc` answers `HTTP Error 404.3 - Not Found` (`... cannot be served because of the extension configuration`) | WCF HTTP Activation is not installed. | Step 2: `NET-WCF-HTTP-Activation45`. |
| `Service.svc` answers 500 with `X.509 certificate` in the error | The certificate the WCF server looks for is not in the machine store. | Step 3. |
| Every application of a volume answers 503 | Its pool stopped, often a logon failure of the pool account. | [A service account is locked or expired](recover-a-locked-or-expired-service-account.md), step 1. |
| `OData/Scale()` answers 500 with `XScaleValue not configured in AppSettings or environment variables` | The volume's `web.config` has no scale settings. | Step 5, with the scales from step 1. |
| Every URL on the host redirects to `/Export/` | The site root's redirect applies to subdirectories. | Step 8: tick **Only redirect requests to content in this directory**. |
| `/Export/` redirects to itself | The portal's `web.config` is missing. | [Deploy and check the Export Portal](deploy-and-check-the-export-portal.md), step 5. |
