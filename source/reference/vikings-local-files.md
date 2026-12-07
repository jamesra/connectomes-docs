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
  - "Viking-Net4.8 dd98fbd22, Viking b2d716d46: Clients/Common/UserDataPaths.cs (%APPDATA%\\Viking\\Volumes\\<volume>\\Bookmarks, section-references.json, CrushContrast.xml), Clients/Viking/NGVV/Util/UserDataMigration.cs (move at startup, traced), Clients/Viking/NGVV/Util/SettingsArchive.cs; from 1.2.157 (VikingChangelog.md)"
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
| `%LOCALAPPDATA%\Viking\` | The installed program **and** Viking's data (image cache, preferences, logs) |
| `%APPDATA%\Viking\` | From Viking 1.2.157 ([not yet released](../how-to/install-viking.md#viking-versions)): what you made yourself, bookmarks, per-section settings and contrast ([Your own files](#your-own-files)) |
| `%LOCALAPPDATA%\VikingTest\` | The program only, when Viking Test is installed. Viking Test keeps its data in the two `Viking\` folders above, shared with Viking |
| `%TEMP%\` | Short-lived diagnostic files |

Paste the folder into File Explorer's address bar to open it. `%LOCALAPPDATA%` is usually
`C:\Users\<you>\AppData\Local`, and `%APPDATA%` is usually `C:\Users\<you>\AppData\Roaming`.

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

The cache, preferences and logs below sit inside this folder, so uninstalling Viking probably deletes them too (not
tested). Before Viking 1.2.157 your bookmarks, section settings and `CrushContrast.xml` were here as well; from 1.2.157
they are in `%APPDATA%\Viking\`, outside the install folder ([Your own files](#your-own-files)). To keep your
preferences too, export them first: [Move your Viking bookmarks and settings to a new computer](../how-to/move-viking-to-a-new-computer.md).

## Settings and preferences

| In `%LOCALAPPDATA%\Viking\` | Holds | Safe to delete? |
|---|---|---|
| `Viking.exe_Url_<code>\<version>\user.config` | Your preferences: everything in [Viewer and Annotation Preferences](viewer-and-annotation-preferences.md), the volume addresses you opened, the sign-in server. One folder per installed version; a new version copies the newest settings forward on first start | Old version folders: yes. All of them: only to reset every preference to its default |
| `CrushContrast.xml` | Before Viking 1.2.157 only: contrast from **Section → Contrast...**. From 1.2.157 it is in `%APPDATA%\Viking\` ([Your own files](#your-own-files)) | Only to reset contrast for every volume |
| `Viking\<version>\ChangelogShown` | Marks that the change log was shown for that version | Yes; the change log opens again once |

A remembered sign-in is not a file here: it is in Windows Credential Manager as `Viking_UserCredentials`
(**Control Panel → Credential Manager → Windows Credentials**). Untick **Remember my credentials** at sign-in, or remove it there.
Viking also registers `viking://` links for your Windows user ([Share a location](../how-to/share-a-location.md)).

(your-own-files)=
## Your own files: bookmarks, section settings, contrast

What you made yourself and nobody else has: no server keeps a copy. Where they are depends on the Viking version.

| What | From Viking 1.2.157 ([not yet released](../how-to/install-viking.md#viking-versions)) | Before 1.2.157 | Safe to delete? |
|---|---|---|---|
| Your bookmarks ([Bookmarks and measuring](../how-to/bookmarks-and-measuring.md)): `Bookmarks.xml`, and `BookmarksUndo01.xml` for **Undo Bookmark Change** | `%APPDATA%\Viking\Volumes\<volume>\Bookmarks\` | `%LOCALAPPDATA%\Viking\Cache\<volume>\Bookmarks\` | **No**: only on this computer. To keep a copy, export them (**Export → XML...**) |
| Per-section channel sets and reference sections ([Make one section look different](../how-to/make-one-section-look-different.md)) | `%APPDATA%\Viking\Volumes\<volume>\section-references.json` | `%LOCALAPPDATA%\Viking\Cache\<volume>\section-references.json` | **No**: only on this computer |
| Contrast from **Section → Contrast...** ([View the molecular channels](../how-to/view-molecular-channels.md)), all volumes | `%APPDATA%\Viking\CrushContrast.xml` | `%LOCALAPPDATA%\Viking\CrushContrast.xml` | Only to reset contrast for every volume |

`<volume>` is the volume's name, for example `RC1`. From 1.2.157 clearing the image cache, cache trimming and
uninstalling Viking do not touch these files. **File → Export settings...** copies all of them, with your preferences,
into one `.zip` ([Move your Viking bookmarks and settings to a new computer](../how-to/move-viking-to-a-new-computer.md)).

**The move from the old place.** The first time Viking 1.2.157 or later starts, it moves the files from the old place
to the new one, before it opens a volume. For each file:

- Nothing at the new place yet: the file is moved.
- The old file is newer than the one at the new place: it replaces it.
- The file at the new place is newer: the old file is deleted if it is identical, and otherwise left where it was.
  Viking tries again at every start, so a file left behind stays until you deal with it (see Troubleshooting).

Each step is written to the session log (see Logs, below) in lines containing `User data:`.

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
| `Bookmarks\`, `section-references.json` | Before Viking 1.2.157 only: your bookmarks and section settings. From 1.2.157 they are moved out ([Your own files](#your-own-files)) | **No**, on a version before 1.2.157 |

To free space, clear the image cache of volumes you no longer open, or delete their whole `Cache\<volume>\` folder.
Close Viking first; with Viking closed this is safe, and Viking creates the folder again the next time you open the
volume. Before Viking 1.2.157, deleting the folder also deletes that volume's bookmarks and section settings.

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
| Session log line `User data: kept <old file>; <new file> is newer and differs` | Both places held a different copy, and the one at the new place is newer, so Viking kept it and left the old one | Nothing, if your bookmarks look right. To use the old copy instead, close Viking and copy the old file over the new one (or import its bookmarks with **Import into**, [Share a location](../how-to/share-a-location.md)); then delete the old file |
| Session log line `User data: could not move the user files to ...` | A file was locked or not writable | Close every Viking window and start Viking again |
| Tiles look old after a rebuild | Cached tiles (1.2.152 never rechecks them; from 1.2.153 they update in the background) | [Clear Viking's image cache](../how-to/clear-vikings-image-cache.md) |
| Preferences back to defaults after an update | The new version found no settings to copy forward | Set them again; keep the old `Viking.exe_Url_*` folders until the new version has started once |
| `%LOCALAPPDATA%\Viking\Logs` holds hundreds of files | Viking before 1.2.157 never removes session logs | Delete the old ones, or update Viking |
