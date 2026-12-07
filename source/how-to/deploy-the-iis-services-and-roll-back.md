---
page-kind: how-to
sources:
  - Viking:.cursor/skills/deploy-iis-services/SKILL.md
  - Viking:deploy/Deploy-VikingIis.ps1
  - Viking:Scripts/Deploy-ExportApplication.ps1
  - Viking:Servers/ConnectomeODataV4/ConnectomeODataV4.csproj
  - Viking:Servers/ConnectomeODataV4/Web.config
  - Viking:Servers/DataExport/DataExport.csproj
  - Viking:Servers/DataExport/web.config
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotationService.csproj
  - Viking-Net4.8:Servers/AnnotationService/DeployProduction.cmd
  - "Microsoft Learn: robocopy (exit codes 0-7 success, 8 or more failure)"
  - "Microsoft Learn: ASP.NET Core Module, app_offline.htm (in-process hosting locks the app's assemblies)"
---

# Deploy the IIS services and roll back

Copy a new build of OData, Export or the WCF annotation server to the IIS host, with a backup first, check it, and
put the backup back if it breaks.

The WCF annotation server is where Viking saves every traced location, link and structure; OData and Export are how
annotations are read and exported for analysis. One copy of the binaries serves every volume, so a bad deploy breaks
saving or querying on **all** volumes at once. Why the deploy works this way, and which files it never overwrites:
[How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md). The maintained procedure
is the `deploy-iis-services` skill in the Viking repository (`.cursor/skills/deploy-iis-services/SKILL.md`); this
page is the operator's version of it.

```{important}
Steps 1, 2 and 6 are **read-only**. Steps 3, 4, 5 and 7 change the files IIS runs and are **untested** as written
here: they follow the skill and the scripts in `sources:`. Report what happens to the Docs session so the page can
be fixed.
```

Every command runs on the build machine in PowerShell 7, as a user who can write to the IIS host's `Services`
share. Below, `$root` is that share, `\\<iis-host>\Services` (`C:\Services` on the host itself, the
`VIKING_IIS_DEPLOY_ROOT` of the `viking-iis` run env), and `<volume>` is a volume such as `RC1`.

## Which service, which source

| Service | Repository and branch | Build output | Target folder (Release and Debug) |
|---|---|---|---|
| OData | Viking `dev`, `Servers\ConnectomeODataV4` | `bin\<Config>\net48` | `<Config>\OData\bin` |
| WCF annotation server | Viking-Net4.8 `Net4.8`, `Servers\AnnotationService\AnnotationService` | `bin\<Config>\net48` | `<Config>\AnnotationService\bin` |
| Export | Viking `dev`, `Servers\DataExport` | a `dotnet publish` folder | `<Config>\Export` |

`<Config>` is `Release` (what every volume runs) and `Debug` (a volume's test set, such as `/RC1Test`, where it has
one: [Add or remove a volume's test IIS applications](add-or-remove-a-volumes-test-iis-applications.md)). Deploy both, each to its own folder.

## 1. Check the commit (read-only)

Deploy only committed code from the main checkout: an uncommitted fix is overwritten by the next deploy and the bug
returns on every volume.

```powershell
git -C D:\src\git\Viking status --short Servers
git -C D:\src\git\Viking log -1 --format='%h %s'
```

For the WCF server use the Viking-Net4.8 checkout. Note the commit for the report in step 6.

## 2. Build both configurations (read-only on the server)

```powershell
cd D:\src\git\Viking
dotnet build Servers\ConnectomeODataV4\ConnectomeODataV4.csproj -c Release -nologo -v q
dotnet build Servers\ConnectomeODataV4\ConnectomeODataV4.csproj -c Debug -nologo -v q
```

The same two lines with `Servers\AnnotationService\AnnotationService\AnnotationService.csproj` in Viking-Net4.8 for
the WCF server. Export is published, not built:

```powershell
$out = "$env:TEMP\viking-export"
foreach ($c in 'Release', 'Debug') {
  dotnet publish Servers\DataExport\DataExport.csproj -c $c -o "$out-$c" -nologo -v q
}
```

Then compare the binding redirects (OData and the WCF server only). The server's `Web.config` is kept by the
deploy, so its redirects must still match the build; a missing one is an HTTP 500 with
`Could not load file or assembly` on the first request. This prints only assembly names and versions, not the
connection strings:

% check: skip needs the IIS share
```powershell
function Get-BindingRedirect([string]$Path) {
  [xml]$x = Get-Content -LiteralPath $Path
  Select-Xml -Xml $x -XPath '//a:dependentAssembly' -Namespace @{ a = 'urn:schemas-microsoft-com:asm.v1' } |
    ForEach-Object { [pscustomobject]@{ Name = $_.Node.assemblyIdentity.name; NewVersion = $_.Node.bindingRedirect.newVersion } }
}
$root      = '\\<iis-host>\Services'
$repoCfg   = 'D:\src\git\Viking\Servers\ConnectomeODataV4\Web.config'
$serverCfg = "$root\Release\OData\Web.config"
Compare-Object (Get-BindingRedirect $repoCfg) (Get-BindingRedirect $serverCfg) -Property Name, NewVersion
```

No output means they match. Any line is a redirect to change in the server's `<runtime>` section in step 4, after
the backup. For the WCF server use its repository `web.config` and `$root\<Config>\AnnotationService\web.config`.

## 3. Back up each target folder (changes the share; untested)

Back up **before** any change, including a redirect edit, so the backup is the state that last worked:

% check: skip needs the IIS share
```powershell
$root = '\\<iis-host>\Services'
$ts = Get-Date -Format 'yyyyMMdd-HHmmss'
$svc = 'OData'          # or AnnotationService, or Export
foreach ($c in 'Release', 'Debug') {
  robocopy "$root\$c\$svc" "$root\_$($svc.ToLower())-$($c.ToLower())-backup-$ts" /E /R:1 /W:1 /NFL /NDL /NJH /NP
  if ($LASTEXITCODE -ge 8) { throw "backup $c failed" }
}
$global:LASTEXITCODE = 0
"Backup stamp: $ts"
```

Write down the stamp; step 7 needs it. robocopy exit codes 0 to 7 are success, 8 or more is a failure.

## 4. Copy the build (changes every volume; untested)

[Tell the annotators](tell-users-about-a-change.md) first: copying into `bin` restarts the application, and saves made in that minute can fail.
If step 2 listed redirect differences, edit only the `<runtime>` section of the server's `Web.config` now, by hand,
without printing the rest of the file.

Never use `/MIR` or `/PURGE`: they delete the server-owned files (connection strings, `SqlServerTypes`, Export's
`logs` and `Output`).

**OData:**

% check: skip needs the IIS share
```powershell
foreach ($c in 'Release', 'Debug') {
  robocopy "D:\src\git\Viking\Servers\ConnectomeODataV4\bin\$c\net48" "$root\$c\OData\bin" /E /R:2 /W:2 /NFL /NDL /NJH /NP
  if ($LASTEXITCODE -ge 8) { throw "deploy $c failed" }
}
$global:LASTEXITCODE = 0
```

**WCF annotation server:**

% check: skip needs the IIS share
```powershell
foreach ($c in 'Release', 'Debug') {
  robocopy "D:\src\git\Viking-Net4.8\Servers\AnnotationService\AnnotationService\bin\$c\net48" `
    "$root\$c\AnnotationService\bin" /E /R:2 /W:2 /NFL /NDL /NJH /NP /XF web.config webText.config
  if ($LASTEXITCODE -ge 8) { throw "deploy $c failed" }
}
$global:LASTEXITCODE = 0
```

`Deploy-VikingIis.ps1 -Action Annotation` also copies the WCF server, but only to `Release`, without a backup, and
(reading the code) its default source folder is `bin`, whose files sit one level down in `bin\Release\net48`, which
it doesn't copy into. Use the lines above.

**Export:**

% check: skip needs the IIS share
```powershell
foreach ($c in 'Release', 'Debug') {
  robocopy "$out-$c" "$root\$c\Export" /E /R:2 /W:2 /NFL /NDL /NJH /NP `
    /XF web.config appsettings*.json /XD logs Output Resources
  if ($LASTEXITCODE -ge 8) { throw "deploy $c failed" }
}
$global:LASTEXITCODE = 0
```

Export runs in-process under IIS (`hostingModel="inprocess"`), so the running volumes may hold `DataExport.dll`
open and robocopy then fails on it (troubleshooting table). Each volume's `<volume>\Export` folder keeps its own
copies of `Content` and `Resources`; this copy does not update them. If the change touches those folders, read
"What `-Action Export` deletes" below.

## 5. Wait for the restart

The first request after the copy starts the application again. Allow a minute before step 6.

## 6. Check (read-only)

For one volume, from any machine:

% check: skip needs the live IIS host
```powershell
$base = 'https://websvc.<domain>/<volume>'
foreach ($p in 'OData/Scale()', 'Annotation/Service.svc', 'Export/') {
  try { $r = Invoke-WebRequest "$base/$p" -UseBasicParsing; "$p -> $($r.StatusCode)" }
  catch { "$p -> $($_.Exception.Response.StatusCode.value__) $($_.Exception.Message)" }
}
```

Normal: `200` for each; `Scale()` returns the volume's X, Y and Z scale. Then run a real client: open the volume in
Viking, move one annotation and move it back (the save goes through the WCF server), and run one OData query the way
your analysis does ([Query annotations with OData](query-annotations-with-odata.md)). A hand-typed request can pass
where the client's query fails. Record the commit, the target folders and the backup stamp.

## 7. Roll back (changes every volume; untested)

When step 6 fails and the fix is not quick, put the backup back. List the backups:

% check: skip needs the IIS share
```powershell
Get-ChildItem $root -Directory -Filter '_*-backup-*' | Sort-Object Name | Select-Object Name, LastWriteTime
```

Then, for the stamp from step 3:

% check: skip needs the IIS share
```powershell
$ts = '<stamp>'
$svc = 'OData'          # the service you deployed
foreach ($c in 'Release', 'Debug') {
  robocopy "$root\_$($svc.ToLower())-$($c.ToLower())-backup-$ts" "$root\$c\$svc" /E /R:2 /W:2 /NFL /NDL /NJH /NP
  if ($LASTEXITCODE -ge 8) { throw "rollback $c failed" }
}
$global:LASTEXITCODE = 0
```

This brings back every file as it was at the backup, server-owned files included (connection strings, redirects).
It does not delete files the deploy **added** (a new DLL). They are usually harmless; to see them:

% check: skip needs the IIS share
```powershell
$bk = "$root\_$($svc.ToLower())-release-backup-$ts"
$now = "$root\Release\$svc"
Compare-Object (Get-ChildItem $bk -Recurse -File | ForEach-Object { $_.FullName.Substring($bk.Length) }) `
               (Get-ChildItem $now -Recurse -File | ForEach-Object { $_.FullName.Substring($now.Length) }) |
  Where-Object SideIndicator -eq '=>'
```

For Export, new files under `logs` and `Output` show up here too; they are the service's own, not the deploy's.
Repeat step 6. Keep the backup folder until the next deploy has passed step 6; then delete old backups by their
exact names ([Free disk space on a host](free-disk-space-on-a-host.md)).

(what-action-export-deletes)=
## What `-Action Export` deletes

`Deploy-VikingIis.ps1 -Action Export` is not a binary deploy. It runs `Scripts\Deploy-ExportApplication.ps1` on
the IIS host, as administrator, once per volume, and rebuilds the volume's Export application. Reading the code
(Viking `dev`), for each volume it:

1. **removes** the IIS application `/<volume>/Export` and stops the pool `net9-<volume>`;
2. **deletes** every file and folder in `<site root>\<volume>\Export` except `logs` and `Output`: `web.config`,
   `appsettings.json`, `Content`, `Resources` and anything else there. `logs` and `Output` (users' finished exports)
   are kept;
3. writes `web.config` and `appsettings.json` again from `<Release>\Export`, pointing `web.config` at
   `<Release>\Export\DataExport.dll` and setting only `VolumeURL` and `ODataURL` in `appsettings.json`. From Viking
   `5d493dad` it also keeps the old file's `Corrections` section (which correction set the Morphology export
   applies) and prints `Corrections kept from the previous deployment (StosGroup '<group>')`, or warns
   `No previous Corrections section` when there was none; older checkouts drop it. Any other per-volume edit in those
   two files is lost;
4. copies `Content` and `Resources` from `<Release>\Export`;
5. creates the pool `net9-<volume>` (No Managed Code) **only if it is missing**; an existing pool keeps its identity,
   recycling and limits. Then it creates the application on that pool and restarts the pool.

It does not touch OData, the WCF server, the site-root `/Export` application (the Export Portal), the binaries in
`<Release>\Export` or the database.

Before running it:

1. Back up the volume's `web.config` and `appsettings.json` from `<volume>\Export` if they hold edits of your own
   (on a checkout older than `5d493dad`, the `Corrections` section too).
2. Take the per-volume export in
   [Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md).
3. Dry-run it on the IIS host, in a Viking checkout on `dev`:

   % check: skip runs on the IIS host
   ```powershell
   .\deploy\Deploy-VikingIis.ps1 -Action Export -Volume <volume> -DeployRoot C:\Services -UrlBase https://websvc.<domain>/ -WhatIf
   ```

   It prints one `What if:` line per volume and changes nothing. `-DeployRoot` and `-UrlBase` are needed unless the
   `viking-iis` run env is exported (`VIKING_IIS_DEPLOY_ROOT`, and `VIKING_IIS_URL_BASE` or
   `VIKING_HOSTNAME_WEBSVC`). Then the same line without `-WhatIf`.

If the existing `net9-<volume>` pool has a CLR version set, the script warns
`Pool 'net9-<volume>' has managedRuntimeVersion ...` and leaves it; set it to **No Managed Code** in IIS Manager.
After a real run, check that `/<volume>/Export` points at `<volume>\Export` with the pool `net9-<volume>`
([Check the IIS host's health](check-the-iis-host.md), step 1, lists the applications). Repairing one volume's
Export, step by step: [Diagnose and repair a volume's Export application](diagnose-and-repair-a-volumes-export-application.md).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `backup Release failed` / `deploy Release failed`, robocopy `ERROR 5 (0x00000005) Access is denied.` | No write access to the share. | Use an account that can write to `\\<iis-host>\Services`. |
| robocopy `ERROR 32 (0x00000020) ... The process cannot access the file because it is being used by another process.` on `DataExport.dll` | An Export application runs in-process and holds the DLL (untested). | Put an `app_offline.htm` file in each `<volume>\Export` folder, copy, then delete those files; or recycle the `net9-<volume>` pools in a quiet moment. |
| HTTP 500 with `Could not load file or assembly '<name>, Version=...'` | A binding redirect in the server's `Web.config` no longer matches the build. | Step 2's comparison, then edit the `<runtime>` section; or roll back (step 7). |
| `Service.svc` answers 500 with `X.509 certificate` in the error | The certificate, not the deploy. | [Install and renew the IIS certificate](install-and-renew-the-iis-certificate.md). |
| `Export/` answers 500.30 or 500.31 | The .NET 9 hosting bundle or runtime is missing, or the app failed to start. | Read `<volume>\Export\logs\stdout_*.log` on the IIS host; [Debug the IIS services](debug-the-iis-services.md). |
| `Build output not found: <path>` from `Deploy-VikingIis.ps1 -Action Annotation` | The WCF server was not built, or `-AnnotationSourceBin` is wrong. | Use step 4's robocopy lines. |
| `No volumes. Pass -Volume RC1,RC2 or set VIKING_IIS_VOLUMES.` | `-Action Export` without `-Volume`. | Pass `-Volume <volume>`. |
| `DeployRoot is not set. Pass -DeployRoot or set VIKING_IIS_DEPLOY_ROOT in the viking-iis run env.` (or `UrlBase is not set. ...`) | `-Action Export` without the run env exported. | Pass `-DeployRoot C:\Services -UrlBase https://websvc.<domain>/`. |
| `Could not find IIS site containing parent folder: <path>` | No IIS site's physical path is a prefix of `<site root>\<volume>`. Before Viking `753e7467`, a site stored as `%SystemDrive%\inetpub\wwwroot` did not match `C:\inetpub\wwwroot` (a fresh IIS stores it that way). | Compare the two paths the script prints. Deploy from a checkout at `753e7467` or later. |
| `Parent folder does not exist: <path>` | `-Action Export` with a volume folder that is not under the site root. If `<path>` starts with `%SystemDrive%`, the script is older than Viking `753e7467`, which expands it. | Check the name, and `-SiteRoot` / `VIKING_IIS_SITE_ROOT`. |
| `This script must be run as Administrator` | `-Action Export` not elevated, or not on the IIS host. | Run it on the IIS host in an elevated PowerShell 7. |
| Works in a browser, fails in Viking or an analysis script | The client's query differs from the hand-typed one. | Step 6's real-client check; print the inner `DataServiceClientException` message. |
