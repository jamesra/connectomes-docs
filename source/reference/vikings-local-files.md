---
page-kind: reference
sources:
  - "Viking-Net4.8:Clients/Viking/Viking/VikingChannelIdentity.cs (PackId Viking and VikingTest)"
  - "Viking-Net4.8:Clients/Viking/Viking/PublishVelopack.ps1 (--packId)"
  - "Viking-Net4.8:Clients/Viking/Viking/Program.cs (VelopackApp.Build().Run(), CreateDebugListener: Logs\\<date>.log in every build)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/State.cs (CachePath, GetVolumeCachePath, TextureCachePath, GetTextureCachePath)"
  - "Viking-Net4.8:Clients/Viking/NGVV/TextureCache.cs (MaxCacheSize 1 GB; PopulateCache)"
  - "Viking-Net4.8 64ad05bc (texture cache indexes only Textures; from Viking 1.2.157)"
  - "Viking-Net4.8:Clients/VolumeModel/VolumePaths.cs (Stos, StosZip\\<StosGroup>, LocalVolumeDir)"
  - "Viking-Net4.8:Clients/VolumeModel/TilesToSectionMapping.cs (<section>_<mosaic>.cache, revalidated with Last-Modified)"
  - "Viking-Net4.8:Clients/VolumeModel/SectionToVolumeMapping.cs (<name> <transform>_stos.cache)"
  - "Viking-Net4.8:Clients/Viking/LocalBookmarks/Global.cs (Bookmarks folder)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs (WebAnnotation\\UserSettings.xml downloaded from the volume, CachedResourceIsValidAsync; fallback refreshed from 1.2.157, Net4.8 d5129f8b1)"
  - "Viking-Net4.8:Clients/Viking.UI.WPF/Models/SectionReferenceSettings.cs (section-references.json)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/CrushContrastStore.cs (CrushContrast.xml)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/ChangelogStartup.cs (LocalUserAppDataPath\\ChangelogShown)"
  - "Viking-Net4.8:Clients/Viking/Viking/Properties/Settings.Extensions.cs (user.config upgrade per version)"
  - "Viking-Net4.8:Clients/Viking/NGVV/ExitStallDump.cs (exit-stall-*.dmp, keeps the newest only)"
  - "Viking-Net4.8:Clients/Viking/Viking/UiHangWatchdog.cs (hang-*.txt, Debug builds, newest 50)"
  - "Viking-Net4.8:Clients/MonogameXNAGraphicsShared/GpuDeviceRemovedDiagnostics.cs (gpu-device-removed-*.log)"
  - "Viking-Net4.8:Clients/Viking.UI.WPF/ViewModels/LoginViewModel.cs and Clients/Viking/NGVV/Services/WindowsCredentialManager.cs (remembered sign-in in Windows Credential Manager, Viking_UserCredentials)"
  - "Viking-Net4.8:Clients/Viking/Viking/VikingProtocolRegistration.cs (HKCU Software\\Classes\\viking)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationCaptureEncoder.cs, SegmentationDiag.cs, Clients/Viking/WebAnnotation/View/PolygonViewTimingLog.cs (files in %TEMP%)"
---

# Viking's local files

What Viking keeps on your computer, what each file or folder holds, and whether it is safe to delete.

Nothing here is your annotations: every structure, location and link you draw is saved on the volume's server as you
work. The local files are downloads Viking keeps to be fast, your own view settings, and logs.

## Where they are

| Folder | Holds |
|---|---|
| `%LOCALAPPDATA%\Viking\` | The installed program **and** Viking's data (cache, settings, logs) |
| `%LOCALAPPDATA%\VikingTest\` | The program only, when Viking Test is installed. Viking Test keeps its data in `%LOCALAPPDATA%\Viking\` too, shared with Viking |
| `%TEMP%\` | Short-lived diagnostic files |

Paste the folder into File Explorer's address bar to open it. `%LOCALAPPDATA%` is usually
`C:\Users\<you>\AppData\Local`.

## The install folder

Written by the installer and the updater ([Install Viking](../how-to/install-viking.md)). Leave it alone; to remove
Viking, uninstall it from Windows **Settings → Apps**.

| In `%LOCALAPPDATA%\Viking\` | Holds | Safe to delete? |
|---|---|---|
| `Viking.exe` | The starter that runs the current version | No |
| `Update.exe` | The updater | No |
| `current\` | The installed version's program files | No |
| `packages\` | Downloaded update packages | Yes, while Viking is closed; the next update downloads again |
| `velopack.log` | The installer's and updater's log | Yes |

Your data folders below sit inside this folder, so uninstalling Viking probably deletes them too, bookmarks included
(not tested). Before you uninstall, copy `Cache\<volume>\Bookmarks\` and anything else you want to keep (section
settings, `CrushContrast.xml`).

## Settings and preferences

| In `%LOCALAPPDATA%\Viking\` | Holds | Safe to delete? |
|---|---|---|
| `Viking.exe_Url_<code>\<version>\user.config` | Your preferences: everything in [Viewer and Annotation Preferences](viewer-and-annotation-preferences.md), the volume addresses you opened, the sign-in server. One folder per installed version; a new version copies the newest settings forward on first start | Old version folders: yes. All of them: only to reset every preference to its default |
| `CrushContrast.xml` | Contrast from **Section → Contrast...** ([View the molecular channels](../how-to/view-molecular-channels.md)) | Only to reset contrast for every volume |
| `Viking\<version>\ChangelogShown` | Marks that the change log was shown for that version | Yes; the change log opens again once |

A remembered sign-in is not a file here: it is in Windows Credential Manager as `Viking_UserCredentials`
(**Control Panel → Credential Manager → Windows Credentials**). Untick **Remember my credentials** at sign-in, or remove it there.
Viking also registers `viking://` links for your Windows user ([Share a location](../how-to/share-a-location.md)).

(the-cache-one-folder-per-volume)=
## The cache: one folder per volume

`%LOCALAPPDATA%\Viking\Cache\<volume>\`, for example `Cache\RC1\`. The folder name is the volume's name.

| In `Cache\<volume>\` | Holds | Safe to delete? |
|---|---|---|
| `Textures\` | Image tiles, by channel and section. Usually the largest folder | Yes: use **Volume → Clear Image Cache** ([Clear Viking's image cache](../how-to/clear-vikings-image-cache.md)) |
| `<section>_<mosaic>.cache` | Each section's mosaic transform, as downloaded | Yes; Viking checks it against the server and downloads again |
| `<name> <transform>_stos.cache` | Each section's transform into the volume | Yes; rebuilt on the next open |
| `Stos\`, `StosZip\<StosGroup>\` | Downloaded registration (`.stos`) files and Viking's compiled copies | Yes; downloaded again (opening the volume is slower once) |
| `WebAnnotation\UserSettings.xml` | The volume's list of annotation actions (which structure type each create command makes), downloaded from the volume | Yes. From Viking 1.2.157 ([not yet released](../how-to/install-viking.md#viking-versions)) it is downloaded again when you open the volume, whether the volume names its file or uses the fallback file (RC1 today). Before 1.2.157 that holds only if the volume names its file; the fallback file is not downloaded again while the `WebAnnotation` folder exists: delete the whole folder ([How a volume's UserSettings.xml is served](../explanation/how-a-volumes-usersettings-xml-is-served-and-updated.md)) |
| `Bookmarks\` | Your bookmarks ([Bookmarks and measuring](../how-to/bookmarks-and-measuring.md)) | **No**: only on this computer. To keep a copy, export them (**Export → XML...**) |
| `section-references.json` | Per-section channel sets and reference sections ([Make one section look different](../how-to/make-one-section-look-different.md)) | **No**: only on this computer |

To free space, clear the image cache of volumes you no longer open, or delete their whole `Cache\<volume>\` folder
when you need none of its bookmarks or section settings. Close Viking first; with Viking closed this is safe, and
Viking creates the folder again the next time you open the volume.

### Automatic trimming

Viking trims a volume's tile cache by itself when it grows past about 1 GB, deleting the tiles used longest ago.

- **From Viking 1.2.157** ([not yet released](../how-to/install-viking.md#viking-versions)) trimming only deletes
  files in `Textures\`.
- **Before Viking 1.2.157** trimming could delete the least recently used files anywhere in `Cache\<volume>\`,
  including `Bookmarks\`, `section-references.json` and `WebAnnotation\UserSettings.xml`. If bookmarks or section
  settings vanished on an older version, this is the likely cause. Update Viking, and keep a copy of `Bookmarks\`.

## Logs

`%LOCALAPPDATA%\Viking\Logs\`, one file per session. From Viking 1.2.157 Viking keeps the newest 50 and deletes older
ones (never the log of another Viking that is still running); before 1.2.157 they were never deleted. All safe to
delete while Viking is closed. Send the newest when you report a problem
([Connect to a volume](../how-to/connect-to-a-volume.md), "Reporting a problem").

| File | Written | Kept |
|---|---|---|
| `<MM.dd.yyyy HH.mm.ss>.log` | One per Viking session | From 1.2.157 the newest 50 are kept; before that, never removed |
| `exit-stall-<date>-<process>.dmp` | When Viking hangs while closing: a memory dump for the developers | Only the newest |
| `gpu-device-removed-<date>.log` | When the graphics driver resets under Viking | Never removed |
| `hang-<date>.txt` | Developer (Debug) builds only, when the window freezes | Newest 50 |

## Temporary files

In `%TEMP%\`, all safe to delete while Viking is closed:

| File | Holds |
|---|---|
| `VikingSegmentation\segmentation_capture_latest.png` | The last image Viking sent to the segmentation service |
| `viking-seg-diag.log` | Segmentation diagnostics |
| `viking-polygon-view-timing.log`, `viking-polygon-view-last.txt` | Slow outline-drawing measurements |
| `viking-view-<code>.png` | A rendered picture of the view, made by **Ctrl+Shift+C** (copy the view as an image) |

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| Bookmarks or per-section settings gone after a long session, on a version before 1.2.157 | Old cache trimming deleted them | Update Viking; restore from a copy if you have one |
| Tiles look old after a rebuild | Cached tiles (1.2.152 never rechecks them; from 1.2.153 they update in the background) | [Clear Viking's image cache](../how-to/clear-vikings-image-cache.md) |
| Preferences back to defaults after an update | The new version found no settings to copy forward | Set them again; keep the old `Viking.exe_Url_*` folders until the new version has started once |
| `%LOCALAPPDATA%\Viking\Logs` holds hundreds of files | Viking before 1.2.157 never removes session logs | Delete the old ones, or update Viking |
