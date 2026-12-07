---
page-kind: how-to
sources:
  - "Viking-Net4.8:Clients/Viking/Viking/Services/SettingsManager.cs (settings upgraded and saved at every first start of a version)"
  - "Viking-Net4.8:Clients/Viking/Viking/Properties/Settings.Extensions.cs (UpgradeRequired; segmentation service list)"
  - "Viking-Net4.8:Clients/Viking/NGVV/Properties/Settings.Designer.cs, Clients/Viking/WebAnnotation/Properties/Settings.Designer.cs, Clients/Viking/MeasurementExtension/Properties/Settings.Designer.cs, Clients/Viking.UI.WPF/Properties/Settings.Designer.cs (the settings classes kept in user.config)"
  - "Viking-Net4.8:Clients/Viking/LocalBookmarks/Global.cs (Cache\\<volume>\\Bookmarks)"
  - "Viking-Net4.8:Clients/Viking.UI.WPF/Models/SectionReferenceSettings.cs (section-references.json in the volume's cache folder)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/CrushContrastStore.cs (%LOCALAPPDATA%\\Viking\\CrushContrast.xml)"
  - "Viking-Net4.8:Clients/Viking.UI.WPF/ViewModels/LoginViewModel.cs and Clients/Viking/NGVV/Services/WindowsCredentialManager.cs (sign-in kept in Windows Credential Manager)"
  - "Viking-Net4.8 dd98fbd22 (from 1.2.157, VikingChangelog.md): Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (CreateFileMenu, ExportSettings, ImportSettings: confirm, Application.Restart), Clients/Viking/NGVV/Util/SettingsArchive.cs (manifest.json format 1, settings/, userdata/; hotkeys left out; files not in the archive kept), Clients/Viking/NGVV/Util/UserDataMigration.cs"
  - "Commands run 2026-12-06 in Windows PowerShell 5.1 and PowerShell 7 against a copy of the folder layout"
---

# Move your Viking bookmarks and settings to a new computer

Copy your bookmarks, per-section settings, contrast and preferences from one Windows computer to another, so Viking
on the new one opens the way you left it.

Your annotations need no copying: they are on the volume's server. What lives only on your computer is listed in
[Viking's local files](../reference/vikings-local-files.md); this page moves the parts you would miss:

| What | File | Without it |
|---|---|---|
| Bookmarks, per volume | `Bookmarks\` | Your saved spots are gone |
| Per-section channels and reference sections, per volume | `section-references.json` | Sections go back to the volume's channels |
| Contrast of crushed channels | `CrushContrast.xml` | Contrast goes back to Auto |
| Preferences, volume addresses, segmentation service, favourite structures | `user.config` | Every [preference](../reference/viewer-and-annotation-preferences.md) goes back to its default |

Where each file is, and where it was before Viking 1.2.157:
[Viking's local files](../reference/vikings-local-files.md#your-own-files).

The image cache is left behind; Viking downloads tiles again as you look at them. Your sign-in is not moved: it is in
Windows Credential Manager, and you sign in again on the new computer.

Choose the way by the Viking version on the old computer (it is in the Viking window title):

- **1.2.157 or later** ([not yet released](install-viking.md#viking-versions)): use the File menu, next section.
- **Before 1.2.157**: update Viking first if you can, then use the File menu. Otherwise copy the files with
  PowerShell ([Before Viking 1.2.157](#before-viking-1-2-157)).

## From Viking 1.2.157: Export and Import settings

**File → Export settings...** saves your preferences, bookmarks, per-section settings and contrast in one `.zip`.
**File → Import settings...** loads that file on another computer. Annotation hotkeys are not in it: Viking downloads
them from each volume when you open it.

On the old computer:

1. Choose **File → Export settings...**.
2. Pick a folder and click **Save**. The suggested name is `Viking settings <date>.zip`.
3. Copy the `.zip` to the new computer (USB stick, OneDrive, email to yourself).

On the new computer:

1. [Install Viking](install-viking.md) 1.2.157 or later and start it.
2. Choose **File → Import settings...** and pick the `.zip`.
3. Viking asks whether to replace your preferences, bookmarks, section references and contrast settings with the ones
   exported, and says which Viking exported them and when. Click **Yes**.
4. Viking restarts with the imported settings. Sign in, and tick **Remember my credentials** if you want it to
   remember you.
5. Check: open a volume, then the **Bookmarks** tab. Your bookmarks and folders are there.

Import replaces the new computer's bookmarks of the same volume; it does not merge them. If the new computer has
bookmarks you want to keep, export them first (**Export → XML...** on the top folder) and bring them back with
**Import into** afterwards ([Share a location](share-a-location.md)). Files the `.zip` does not hold are kept.

If the file is not a Viking settings export, or a newer Viking made it, Viking shows
`Viking could not import the settings: <reason>` and changes nothing. Export again from a Viking of the same or an
older version.

(before-viking-1-2-157)=
## Before Viking 1.2.157: copy the files by hand

These commands use the folders of Viking before 1.2.157. From 1.2.157 the bookmarks, section settings and contrast are
elsewhere ([Your own files](../reference/vikings-local-files.md#your-own-files)), so use the File menu instead.

### On the old computer

1. Close Viking.
2. Open **PowerShell** (Start menu, type `PowerShell`).
3. Paste these lines and press **Enter**:

   % check: skip copies the reader's own Viking files; checked by hand against a copy of the folder layout
   ```powershell
   $from = "$env:LOCALAPPDATA\Viking"
   $to = "$HOME\VikingSettings"
   New-Item -ItemType Directory -Force $to | Out-Null
   Get-ChildItem "$from\Viking.exe_Url_*\*\user.config" | Sort-Object LastWriteTime | Select-Object -Last 1 | Copy-Item -Destination $to
   if (Test-Path "$from\CrushContrast.xml") { Copy-Item "$from\CrushContrast.xml" $to }
   foreach ($volume in Get-ChildItem "$from\Cache" -Directory) {
       $keep = @(Get-ChildItem $volume.FullName | Where-Object Name -in 'Bookmarks', 'section-references.json')
       if ($keep) {
           New-Item -ItemType Directory -Force "$to\Cache\$($volume.Name)" | Out-Null
           $keep | Copy-Item -Destination "$to\Cache\$($volume.Name)" -Recurse
       }
   }
   Compress-Archive -Path "$to\*" -DestinationPath "$HOME\VikingSettings.zip" -Force
   Get-ChildItem $to -Recurse -File | Select-Object -ExpandProperty FullName
   ```

   It lists the files it copied, for example `...\VikingSettings\Cache\RC1\Bookmarks\Bookmarks.xml`, and writes
   `VikingSettings.zip` in your user folder (`C:\Users\<you>\`).
4. Copy `VikingSettings.zip` to the new computer (USB stick, OneDrive, email to yourself).

Each Viking version keeps its preferences in its own folder; the commands take the newest one, the version you used
last. If you use both Viking and Viking Test, start and close the one whose preferences you want just before step 3.

### On the new computer

1. [Install Viking](install-viking.md), start it once, and close it. The first start makes the folder your
   preferences go into.
2. Put `VikingSettings.zip` in your user folder (`C:\Users\<you>\`).
3. Open **PowerShell**, paste these lines and press **Enter**:

   % check: skip copies into the reader's own Viking folder; checked by hand against a copy of the folder layout
   ```powershell
   $from = "$HOME\VikingSettings"
   $to = "$env:LOCALAPPDATA\Viking"
   Expand-Archive "$HOME\VikingSettings.zip" $from -Force
   $config = Get-ChildItem "$to\Viking.exe_Url_*\*\user.config" | Sort-Object LastWriteTime | Select-Object -Last 1
   if (-not $config) { throw "Start Viking once and close it, then run these lines again." }
   Copy-Item "$from\user.config" $config.FullName
   if (Test-Path "$from\CrushContrast.xml") { Copy-Item "$from\CrushContrast.xml" $to }
   New-Item -ItemType Directory -Force "$to\Cache" | Out-Null
   if (Test-Path "$from\Cache") { Copy-Item "$from\Cache\*" "$to\Cache" -Recurse -Force }
   ```

4. Start Viking. Sign in, and tick **Remember my credentials** if you want it to remember you.
5. Check: open a volume, then the **Bookmarks** tab. Your bookmarks and folders are there.

If the new computer runs Viking 1.2.157 or later, Viking moves the copied bookmarks, section settings and contrast to
their new place when it starts (step 4).

This replaces any bookmarks the new computer already had for the same volume. If it has some you want to keep, skip
the `Cache` line and bring the old bookmarks in with **Import into** instead
([Share a location](share-a-location.md)).

## Only the bookmarks

To move just the bookmarks, without PowerShell: on the old computer, right-click the top folder on the **Bookmarks**
tab and choose **Export → XML...**; on the new one, import that file ([Share a location](share-a-location.md)). Do it
once per volume.

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| `Start Viking once and close it, then run these lines again.` | Viking has not been started on the new computer, so it has no preferences file yet | Start Viking once, close it, and run step 3 again |
| `Cannot find path 'C:\Users\<you>\AppData\Local\Viking\Cache' because it does not exist.` on the old computer | Viking never opened a volume there, so there are no bookmarks to copy | Nothing to move but preferences; the rest of the commands still ran |
| Preferences are back to their defaults after the move | Viking was open while you copied, and saved over the file when it closed | Close Viking and run step 3 again |
| No bookmarks for a volume | The volume's name differs on the two computers (the folder name under `Cache\` is the volume's name) | Copy the old folder's `Bookmarks\` into the new folder by hand, or import the XML export |
| Bookmarks vanished on the old computer before you moved | Viking before 1.2.157 ([not yet released](install-viking.md#viking-versions)) could delete them when it trimmed its cache | See [Viking's local files](../reference/vikings-local-files.md), "Automatic trimming" |
