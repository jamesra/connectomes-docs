---
page-kind: how-to
sources:
  - Viking:Servers/ExportPortal/index.html
  - Viking:Servers/ExportPortal/js/portal.js
  - Viking:Scripts/Deploy-ExportPortal.ps1
  - Viking:Scripts/Diagnose-ExportDeployments.ps1
  - Viking:Scripts/Deploy-ExportApplication.ps1
  - Viking:deploy/Deploy-VikingIis.ps1
  - "IIS host, read-only inspection: site-root /Export application, pool net9-ExportPortal, folder C:\\inetpub\\wwwroot\\Export"
  - "https://websvc.codepharm.net/Export/ fetched read-only 2026-12-06: every file matched Viking dev"
---

# Deploy and check the Export Portal

Copy a new version of the Export Portal to the IIS host, check that it serves the files in the Viking repository,
and put the old version back if it doesn't.

The [Export Portal](https://websvc.codepharm.net/Export/) is the page where scientists choose a volume, a list of
cells and an export type (Network, Morphology, Motif) and download the file
([Export annotations](export-annotations.md)). It is static HTML, CSS and JavaScript: it builds the URL and calls each
volume's own Export service (`/<volume>/Export`, the DataExport program). It holds no data and no settings, and
changing it changes no export. A broken portal only stops people from building the URL; export URLs typed by hand
or used in scripts keep working.

Two different IIS applications are called "Export":

| Application | What it is | Pool | Folder | Deployed by |
|---|---|---|---|---|
| `/Export` (site root) | The Export Portal, static files | `net9-ExportPortal` | `C:\inetpub\wwwroot\Export` | this page |
| `/<volume>/Export` | DataExport for one volume (.NET 9) | `net9-<volume>` | `C:\inetpub\wwwroot\<volume>\Export` | [Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md) |

The site root (`https://websvc.codepharm.net/`) redirects to `/Export/`.

```{important}
Steps 1 to 3 and 6 change nothing. Steps 4 and 5 replace the files in `C:\inetpub\wwwroot\Export` and are
**untested** as written here: they follow `Scripts\Deploy-ExportPortal.ps1`. The script changes files only, not
IIS applications or pools. Report what happens to the Docs session so the page can be fixed.
```

## 1. Find the source

The portal lives in the Viking repository, branch `dev`, folder `Servers\ExportPortal`:

| File | What it holds |
|---|---|
| `index.html` | The page |
| `css\portal.css` | The styles |
| `js\portal.js` | Everything it does: the volume list, the ID and label parsing, the URL it builds, the download |
| `img\*.jpg`, `img\*.png` | The banner and the pictures of each export type |

There is no build step: the files in the repository are the files IIS serves.

The volume list is the list `SEED_VOLUMES` near the top of `js\portal.js`, merged with the volumes the Identity
server grants to the Anonymous group. To offer a new volume in the portal, add its name to `SEED_VOLUMES` in a
Viking commit; its Export application must already exist
([Add a volume to the services](add-a-volume-to-the-services.md)).

## 2. Try the change on your own computer (read-only)

Open `Servers\ExportPortal\index.html` from your Viking checkout in a browser (double-click it). Opened from a file,
the page calls the production services at `https://websvc.codepharm.net`, so what you see is your new page against
the real volumes. Add `?root=https://<other host>` to the address to point it at another host.

Opened from a file, the page can't test which volumes answer (the browser blocks the requests), so the status line
reads `Targeting https://websvc.codepharm.net. Availability was not checked because that is a different origin from
this page.` That is normal here.

Build a small export, for example a Network export of RC1 cell 180 with one hop, and check the URL it shows and the
file it downloads.

## 3. Compare what is served now (read-only)

Before deploying, see whether the live portal already matches the repository. Run this in PowerShell 7 on any
computer with a Viking checkout; put your checkout's path in the first line:

```powershell
$repo = 'D:\src\git\Viking\Servers\ExportPortal'
$base = 'https://websvc.codepharm.net/Export'
Get-ChildItem $repo -Recurse -File | ForEach-Object {
  $rel = $_.FullName.Substring($repo.Length + 1).Replace('\', '/')
  $tmp = New-TemporaryFile
  try {
    Invoke-WebRequest "$base/$rel" -OutFile $tmp -ErrorAction Stop
    $same = (Get-FileHash $_.FullName).Hash -eq (Get-FileHash $tmp).Hash
    [pscustomobject]@{ File = $rel; Served = if ($same) { 'same' } else { 'DIFFERENT' } }
  } catch {
    [pscustomobject]@{ File = $rel; Served = "MISSING ($($_.Exception.Message))" }
  } finally { Remove-Item $tmp }
} | Format-Table -AutoSize
```

Output when the live portal matches the repository:

% check: skip output, not a command
```text
File               Served
----               ------
index.html         same
css/portal.css     same
img/banner.jpg     same
img/morphology.jpg same
img/motif.jpg      same
img/network.jpg    same
img/tulip.png      same
js/portal.js       same
```

`DIFFERENT` on every text file but no image usually means your checkout has Windows line endings and the deployed
copy has Unix ones (or the reverse); compare one file by eye before deploying over it.

## 4. Dry-run the deploy (read-only)

On the IIS host, in an elevated PowerShell 7, in a Viking checkout on `dev` that you have just pulled:

% check: skip runs on the IIS host
```powershell
git pull
.\Scripts\Deploy-ExportPortal.ps1 -WhatIf
```

It prints `Source:` and `Destination:` and one `What if:` line per action. A real run will:

1. check that `index.html`, `css`, `js` and `img` exist in the source, and that each `.jpg` and `.png` starts with a
   valid image header (a corrupt image would show as a blank banner and log no error anywhere);
2. copy the current contents of `C:\inetpub\wwwroot\Export` to `C:\Services\_export-portal-backup-<date>-<time>`;
3. delete leftovers of the DataExport copy that used to live at `/Export` (`appsettings*.json`, `Content`,
   `Resources`, `Output`, `logs`) and the old `web.config`;
4. copy `index.html`, `css`, `js` and `img`;
5. write a new `web.config` that serves the folder as plain files, turns off the site root's redirect for this
   application (otherwise `/Export/` would redirect to itself), and lets browsers cache the files for 10 minutes.

## 5. Deploy (changes the IIS host's files; untested)

Choose a moment when nobody is mid-export (an export already running on a volume's Export service is not affected,
but a person on the portal page may need to reload it). Then, in the same shell:

% check: skip runs on the IIS host
```powershell
.\Scripts\Deploy-ExportPortal.ps1
```

It ends with `Deployed. Verify:` and the two URLs step 6 checks. Write down the backup folder it printed
(`Backed up previous contents to ...`).

A warning `Still in use, left in place: ...` means IIS still held a leftover file open. It does no harm; run the
script again later to remove it.

Running it from another computer over the administrative share (`-Destination \\<iis-host>\c$\inetpub\wwwroot\Export`)
also works. The backup goes to `\\<iis-host>\c$\Services`, on the IIS host.

## 6. Check (read-only)

1. Run step 3 again: every row is `same`.
2. `https://websvc.codepharm.net/` redirects to the portal:

   % check: skip prints a status code, needs network access
   ```powershell
   curl.exe -s -o NUL -w "%{http_code} %{redirect_url}`n" https://websvc.codepharm.net/
   ```

   Expected: `302 https://websvc.codepharm.net/Export/`.
3. Open `https://websvc.codepharm.net/Export/` and reload it without the cache (Ctrl+F5); the browser may keep the
   old files for up to 10 minutes otherwise. The status line under the volume list reads
   `<n> of <m> volumes responding.` A volume that is listed as unverified has a stopped or missing OData application:
   [Check the IIS host's health](check-the-iis-host.md), step 2.
4. Download a small export (RC1, Network, cell 180, one hop) and open the file.

A volume listed without `— did not respond` after its name means its OData answers. It doesn't prove that its Export service works: DataExport answers its help
page with HTTP 200 even when every export fails. Step 4 is the real test.

## 7. Roll back (changes the IIS host's files; untested)

Copy the backup from step 5 back over the folder, on the IIS host:

% check: skip runs on the IIS host
```powershell
robocopy C:\Services\_export-portal-backup-<date>-<time> C:\inetpub\wwwroot\Export /E
```

Then step 6. Delete old backup folders by their exact names once a newer deploy has passed step 6
([Free disk space on a host](free-disk-space-on-a-host.md)).

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `Portal source not found: <path>` | The script was not run from a Viking checkout, or `-Source` is wrong. | Run it from the checkout's root, or pass `-Source <checkout>\Servers\ExportPortal`. |
| `Portal source is incomplete, missing '<item>' in: <path>` | A partial checkout or a deleted folder. | `git status` in the checkout; restore the folder. |
| `These images are corrupt and would render blank: <names>` | An image in `img` is not a real JPEG or PNG (often a Git LFS pointer or a failed download). | Restore the file from Git and run again. Nothing was copied. |
| `/Export/` redirects to itself until the browser gives up | The application's `web.config` is missing or has no `<httpRedirect enabled="false" />`. | Run the script again; it writes that file. |
| `/Export/` answers 500.30 or 500.31, or shows a DataExport help page | The folder still holds the old DataExport `web.config` (the `aspNetCore` handler). | Run the script again. |
| `/Export/` answers 403 or a directory listing | `index.html` is missing from the folder. | Run the script again; step 3 shows what is missing. |
| Every request under `/Export/` answers 503 | The `net9-ExportPortal` pool is stopped. | [Check the IIS host's health](check-the-iis-host.md), step 1. |
| `No volumes responded, so every entry below is listed as unverified.` | Every volume's OData is down, or the portal is served from a different host name than the volumes. | Check one volume: `https://websvc.codepharm.net/RC1/OData/`. |
| `... The identity service did not respond, so this list comes from the built-in set.` | The Identity server's permissions API did not answer. Exports still work. | [Check the services each day](check-the-services-each-day.md). |
| `The export request failed. If this volume is newly deployed its export service may not be configured yet.` | The volume's Export service, not the portal. | [Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md) and [Debug the IIS services](debug-the-iis-services.md). |
| The page still shows the old version | Browser cache (10 minutes). | Ctrl+F5, or wait. |

`Scripts\Diagnose-ExportDeployments.ps1 -Repair` repairs the per-volume Export applications and skips the site-root
`/Export`; this page is the only way to change the portal.

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
