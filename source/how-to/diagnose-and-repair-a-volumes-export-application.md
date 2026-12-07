---
page-kind: how-to
sources:
  - Viking:Scripts/Diagnose-ExportDeployments.ps1
  - Viking:Scripts/Deploy-ExportApplication.ps1
  - Viking:deploy/Deploy-VikingIis.ps1
  - Viking:Servers/DataExport/web.config
  - Viking:Servers/DataExport/appsettings.json
  - "Microsoft Learn: ASP.NET Core Module, HTTP 500.30 (in-process start failure), 500.35 (multiple in-process applications in the same pool)"
  - "Microsoft Learn: AppCmd.exe (add backup, restore backup)"
---

# Diagnose and repair a volume's Export application

Find out why a volume's exports fail, or come back with the wrong volume's cells, with a read-only check of every
Export application on the IIS host, then fix what it finds.

Each volume has its own Export application, `/<volume>/Export`, which runs the shared DataExport program
([How the IIS services are deployed](../explanation/how-the-iis-services-are-deployed.md)). DataExport's routes
carry no volume name: it reads the volume from the `ODataURL` in the `appsettings.json` of the folder its
application points at. So the IIS wiring alone decides which volume an export comes from. When it is wrong, the help
page at `/<volume>/Export/` still answers normally while every export fails, or, worse, every volume silently exports
the same volume's cells and synapses. A Network or Morphology file from the wrong volume looks plausible, and an
analysis built on it describes a circuit that isn't in the tissue you asked about.

```{important}
Steps 1 to 3 and 6 change nothing. Steps 4 and 5 change IIS applications, pools and files and are **untested** as
written here: they follow `Scripts\Diagnose-ExportDeployments.ps1` and `Scripts\Deploy-ExportApplication.ps1`, read
on Viking `dev`. Report what happens to the Docs session so the page can be fixed.
```

This page is about the per-volume Export applications. The Export Portal at the site root (`/Export`) is static
files with its own page: [Deploy and check the Export Portal](deploy-and-check-the-export-portal.md).

## When to use this page

| What you see | Where |
|---|---|
| A volume's export answers HTTP 500, 500.30 or 500.35 | Viking, the portal, a script |
| The portal says `The export request failed. If this volume is newly deployed its export service may not be configured yet.` | The [Export Portal](https://websvc.codepharm.net/Export/) |
| Network and Motif exports work, every Morphology export fails | Any client |
| An export of volume A holds cells that belong to volume B | A file you downloaded |
| `/<volume>/Export/` shows the help page, but exports fail | A browser |

## 1. Get the script (read-only)

On the IIS host, in an elevated PowerShell 7, in a Viking checkout on `dev`:

% check: skip runs on the IIS host
```powershell
git pull
Get-Help .\Scripts\Diagnose-ExportDeployments.ps1 -Detailed
```

| Parameter | Default | What it sets |
|---|---|---|
| `-SiteName` | `Default Web Site` | The IIS site to inspect |
| `-UrlBase` | `https://websvc.codepharm.net/` | The public base URL each volume's `ODataURL` should start with |
| `-BinariesFolder` | `C:\Services\Release\Export` | The published DataExport binaries, and the `Content` and `Resources` that `-Repair` copies |
| `-LogLines` | `20` | How many lines of each application's newest `stdout` log to print |
| `-Repair` | off | Step 5. Leave it off for now. |

## 2. Run the diagnosis (read-only)

% check: skip runs on the IIS host
```powershell
.\Scripts\Diagnose-ExportDeployments.ps1
```

Without `-Repair` the script only reads: the IIS configuration, each Export folder's files and log, and one HTTP
`GET` to each configured `ODataURL`. The header says `Mode: report only`. For every application whose path ends in
`/Export` (test sets such as `/RC1Test/Export` included) it prints its folder and pool, one `[ OK ]` or `[FAIL]`
line per check, the `ODataURL`, and the end of its newest `stdout` log. It ends with a summary table.

Example summary (made-up state):

% check: skip output, not a command
```text
Application    Pool              ODataOk Faults
-----------    ----              ------- ------
/Export        net9-ExportPortal   False missing-resources,missing-content,missing-appsettings,odata-unreachable
/RC1/Export    net9-RC1             True none
/RC2/Export    RC2                  True pool-collision,pool-runtime
/RPC1/Export   net9-RPC1            True missing-resources
```

The `/Export` row is the Export Portal. It always reports these four faults, because it is static files with no
DataExport settings; ignore it here.

The log lines are DataExport's own output. Read them before you paste them into a ticket or chat.

## 3. Read the faults (read-only)

| Fault | What it means | What it does to exports | Fix |
|---|---|---|---|
| `shared-content-root` | The application points at the binaries folder (`C:\Services\Release\Export`) instead of `<site root>\<volume>\Export`. | Every application that does this reads the same `appsettings.json` and exports **the same volume**, whatever the URL says. | Step 4 or 5 |
| `wrong-content-root` | The application points at some other folder than `<site root>\<volume>\Export`. | It exports the volume named in that folder's `appsettings.json`. | Step 4 or 5 (but see the `%SystemDrive%` row in Troubleshooting) |
| `volume-mismatch` | `ODataURL` is not `<UrlBase><volume>/OData`. | Exports come from another volume, or fail. | Step 4 or 5 |
| `pool-collision` | The application's pool also runs another application. ASP.NET Core in-process hosting allows one application per pool. | The second one to start answers HTTP 500.35. The script's message says 500.30. | Step 4 or 5 |
| `pool-runtime` | The pool has a .NET CLR version set. DataExport needs **No Managed Code**. | The application may fail to start. | Step 4.1 |
| `pool-missing` | The application names a pool that does not exist. | Every request answers 503. | Step 4 or 5 |
| `missing-resources` | `Resources\ColorMapping` is empty or missing in the application's folder. | Every **Morphology** export fails; Network and Motif still work. | Step 4.2 |
| `missing-content` | `Content\index.html` is missing. | The help page at `/<volume>/Export/` is gone; exports may still work. | Step 4.2 |
| `missing-appsettings`, `bad-appsettings` | `appsettings.json` is missing or is not valid JSON. | DataExport has no volume; every export fails. | Step 4 or 5 |
| `odata-unreachable` | The IIS host got no answer from the `ODataURL` (the line says why: an HTTP status, a DNS or TLS error). DataExport calls OData server to server, so this is what each export will hit. | Every export fails. | Step 2 of [Check the IIS host's health](check-the-iis-host.md) for that volume's OData. If OData answers from outside but not from the IIS host, the host can't resolve or reach the public name. |

A volume whose row says `none` is wired correctly. If its exports still fail, the fault is in DataExport or the data:
[Debug the IIS services](debug-the-iis-services.md).

## 4. Fix one volume (changes IIS; untested)

Before any change:

1. Snapshot the IIS configuration and export the volume's settings: steps 2 and 3 of
   [Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md).
2. Copy anything you want to keep from `<site root>\<volume>\Export\Output` (finished exports) and `logs`.
3. Pick a moment when nobody is exporting from that volume: the pool restarts.

### 4.1 Pool runtime only

When `pool-runtime` is the only fault: in IIS Manager, **Application Pools >** the pool **> Basic Settings > .NET CLR
version > No Managed Code**, **OK**, then recycle the pool.

### 4.2 Missing `Resources` or `Content` only

Copy the two folders from the binaries folder into the volume's Export folder (adds and overwrites files, deletes
nothing):

% check: skip runs on the IIS host
```powershell
$vol = '<volume>'
foreach ($d in 'Content', 'Resources') {
  robocopy "C:\Services\Release\Export\$d" "C:\inetpub\wwwroot\$vol\Export\$d" /E /R:1 /W:1 /NFL /NDL /NJH /NP
}
```

robocopy exit codes 0 to 7 are success. No restart is needed; the next Morphology export reads the files.

### 4.3 Anything else: rebuild the volume's Export application

`Deploy-VikingIis.ps1 -Action Export` runs `Scripts\Deploy-ExportApplication.ps1` for the volumes you name. Reading
the code (Viking `dev`), for each volume it removes the application `/<volume>/Export`, replaces every file in
`<site root>\<volume>\Export` except `logs` and `Output`, writes `web.config` and `appsettings.json` from the
binaries folder with this volume's `VolumeURL` and `ODataURL` (any other per-volume edit in those two files is lost),
copies `Content` and `Resources`, creates the pool `net9-<volume>` only if it is missing (an existing pool keeps its
settings), and creates the application on that pool.

Dry run first, in the same Viking checkout:

% check: skip runs on the IIS host
```powershell
.\deploy\Deploy-VikingIis.ps1 -Action Export -Volume <volume> -DeployRoot C:\Services -UrlBase https://websvc.codepharm.net/ -WhatIf
```

It prints one `What if:` line per volume. Then the same line without `-WhatIf`. Without `-DeployRoot` or `-UrlBase`
(and without the `viking-iis` run env exported) it stops with `DeployRoot is not set.` or `UrlBase is not set.`

If the existing `net9-<volume>` pool has a CLR version set, the script warns
`Pool 'net9-<volume>' has managedRuntimeVersion ...` and leaves it: then step 4.1.

For a test set (`/<volume>Test/Export`, on the Debug build), don't use this script: it always takes the Release
binaries. Follow step 6 of
[Add or remove a volume's test IIS applications](add-or-remove-a-volumes-test-iis-applications.md) instead.

## 5. Repair every Export application at once (changes IIS; untested)

`-Repair` is for a host where many volumes are wired wrong, for example after a restore. Reading the code, it acts on
**every** per-volume Export application in the site, including those whose row says `none`, and skips only the
site-root `/Export`. For each one it:

1. creates `<site root>\<volume>\Export` with `logs` and `Output` if they are missing;
2. copies `Content` and `Resources` from `-BinariesFolder`, overwriting what is there;
3. copies `web.config` and `appsettings.json` from `-BinariesFolder` only if the folder has none;
4. points `web.config` at `<BinariesFolder>\DataExport.dll` and turns on the `stdout` log;
5. sets `VolumeURL` and `ODataURL` to `<UrlBase><volume>` and `<UrlBase><volume>/OData`, keeping the other keys;
6. creates the pool `net9-<volume>` if it is missing, sets it to No Managed Code, moves the application onto it and
   into the folder from step 1;
7. restarts that pool.

What to know before you run it:

- It makes no backup. Take the backups at the start of step 4 for every volume.
- Every volume's Export restarts; an export running at that moment fails.
- A test set's Export (`/<volume>Test/Export`) is moved onto the binaries in `-BinariesFolder`, the Release build by
  default, so it stops running the Debug build. Put it back afterwards with step 6 of
  [Add or remove a volume's test IIS applications](add-or-remove-a-volumes-test-iis-applications.md).
- It prints `Repointed to '<folder>' in dedicated pool '<pool>'` even when the IIS change failed (it discards
  `appcmd`'s output). Step 6 is the only proof.

% check: skip runs on the IIS host
```powershell
.\Scripts\Diagnose-ExportDeployments.ps1 -Repair
```

To undo: restore the snapshot (step 4 of
[Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md)).
Files it overwrote in the Export folders are not in that snapshot; the per-volume export from step 2 of that page
has the two settings files.

## 6. Check (read-only)

1. Run step 2 again. Every per-volume row says `none`.
2. Check that each volume's Export reads its own volume. OData's scale is per volume
   ([Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md)
   explains why it matters); compare it with your notes:

   % check: skip needs the live IIS host
   ```powershell
   Invoke-RestMethod 'https://websvc.codepharm.net/<volume>/OData/Scale()'
   ```

3. Download one small export of a cell you know in that volume, from the
   [Export Portal](https://websvc.codepharm.net/Export/) or by URL ([Export annotations](export-annotations.md)): a
   Network export with one hop, and a Morphology export of the same cell. Open both. The cell's ID, label and
   partners are the ones you see in Viking for that volume.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `This script must be run as Administrator` | The shell is not elevated. | Open PowerShell 7 with **Run as administrator**. |
| `Failed to load WebAdministration module: ...` | Not on the IIS host, or the IIS management scripting feature is missing. | Run it on the IIS host. |
| `No applications ending in /Export were found under site '<site>'.` | Wrong `-SiteName`, or no Export application exists yet. | `Get-Website` lists the sites; for a new volume, [Add a volume to the services](add-a-volume-to-the-services.md), step 3. |
| `appsettings.json could not be parsed: ...` | The file was edited by hand and is not valid JSON. | Step 4.3. |
| Every per-volume row shows `wrong-content-root`, and the expected path starts with `%SystemDrive%` | Reading the code: the script compares the site's root folder as text, and IIS can store it as `%SystemDrive%\inetpub\wwwroot` while the applications use `C:\...`. | Compare the two paths by eye; if they are the same folder, this fault is not real. Report it to the Viking session. |
| `[FAIL] OData endpoint reachable from this host (...)` with a DNS or connection error in the brackets | The IIS host can't resolve or reach the public name in `ODataURL`. | Fix name resolution on the IIS host (the DNS server or a hosts-file entry); exports need it. |
| `[FAIL] OData endpoint reachable from this host (HTTP 500)` | The volume's OData is broken, not Export. | [Debug the IIS services](debug-the-iis-services.md). |
| HTTP 500.30 after a fix | DataExport failed to start. The `stdout` log the script prints says why. | `Test-Path C:\Services\Release\Export\DataExport.dll` (the path in `web.config`'s `arguments`); redeploy Export if it is missing ([Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md)). |
| HTTP 500.30 or 500.31 and the log says the framework `Microsoft.AspNetCore.App` was not found | The .NET 9 Hosting Bundle is missing. | [Build or rebuild the IIS host](build-or-rebuild-the-iis-host.md), step 2. |
| Morphology exports still fail after 4.2 | DataExport reads the colour maps through the paths in `appsettings.json` (`DefaultLocationColorMapsPath` and the two others). | Check that those three files exist under the volume's `Export\Resources\ColorMapping`. |
