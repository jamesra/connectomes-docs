---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking/LocalBookmarks/FolderTreeControl.cs at 1a5191e21"
  - "Viking-Net4.8:Clients/Viking/Viking/Services/SettingsManager.cs (settings upgraded and saved at every first start of a version)"
  - "Viking-Net4.8:Clients/Viking/Viking/Properties/Settings.Extensions.cs (UpgradeRequired; segmentation service list)"
  - "Viking-Net4.8:Clients/Viking/NGVV/Properties/Settings.Designer.cs, Clients/Viking/WebAnnotation/Properties/Settings.Designer.cs, Clients/Viking/MeasurementExtension/Properties/Settings.Designer.cs, Clients/Viking.UI.WPF/Properties/Settings.Designer.cs (the settings classes kept in user.config)"
  - "Viking-Net4.8:Clients/Viking/LocalBookmarks/Global.cs (Cache\\<volume>\\Bookmarks)"
  - "Viking-Net4.8:Clients/Viking.UI.WPF/Models/SectionReferenceSettings.cs (section-references.json in the volume's cache folder)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/CrushContrastStore.cs (%LOCALAPPDATA%\\Viking\\CrushContrast.xml)"
  - "Viking-Net4.8:Clients/Viking.UI.WPF/ViewModels/LoginViewModel.cs and Clients/Viking/NGVV/Services/WindowsCredentialManager.cs (sign-in kept in Windows Credential Manager)"
  - "Viking-Net4.8 dd98fbd22 (from 1.2.157, VikingChangelog.md): Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (CreateFileMenu, ExportSettings, ImportSettings: confirm, Application.Restart), Clients/Viking/NGVV/Util/SettingsArchive.cs (manifest.json format 1, settings/, userdata/; hotkeys left out; files not in the archive kept), Clients/Viking/NGVV/Util/UserDataMigration.cs"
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
| Contrast of quantized channels | `CrushContrast.xml` | Contrast goes back to Auto |
| Preferences, volume addresses, segmentation service, favourite structures | `user.config` | Every [preference](../reference/viewer-and-annotation-preferences.md) goes back to its default |

Where each file is:
[Viking's local files](../reference/vikings-local-files.md#your-own-files).

The image cache is left behind; Viking downloads tiles again as you look at them. Your sign-in is not moved: it is in
Windows Credential Manager, and you sign in again on the new computer.

If the old computer's Viking has no **File → Export settings...**, update it first
([Install Viking](install-viking.md)). At its first start it moves your bookmarks, section settings and contrast to
where the export reads them.

## Export and Import settings

**File → Export settings...** saves your preferences, bookmarks, per-section settings and contrast in one `.zip`.
**File → Import settings...** loads that file on another computer. Annotation hotkeys are not in it: Viking downloads
them from each volume when you open it.

On the old computer:

1. Choose **File → Export settings...**.
2. Pick a folder and click **Save**. The suggested name is `Viking settings <date>.zip`.
3. Copy the `.zip` to the new computer (USB stick, OneDrive, email to yourself).

On the new computer:

1. [Install Viking](install-viking.md) and start it.
2. Choose **File → Import settings...** and pick the `.zip`.
3. Viking asks whether to replace your preferences, bookmarks, section references and contrast settings with the ones
   exported, and says which Viking exported them and when. Click **Yes**.
4. Viking restarts with the imported settings. Sign in, and tick **Remember my credentials** if you want it to
   remember you.
5. Check: open a volume, then the **Bookmarks** tab. Your bookmarks and folders are there.

Import replaces the new computer's bookmarks of the same volume; it does not merge them. If the new computer has
bookmarks you want to keep, export them first (**Export → XML...** on the top folder) and bring them back with
**Import Bookmark File into This Folder...** afterwards ([Share a location](share-a-location.md)). Files the `.zip` does not hold are kept.

If the file is not a Viking settings export, or a newer Viking made it, Viking shows
`Viking could not import the settings from <file>: <reason>`. The message says whether anything changed: either
`Nothing was changed; your current settings stay in use.` or `Some settings may already be imported. Restart Viking to use them, or import the file again.` Export again from a Viking of the same or an older version.

## Only the bookmarks

To move just the bookmarks: on the old computer, right-click the top folder on the **Bookmarks**
tab and choose **Export → XML...**; on the new one, import that file ([Share a location](share-a-location.md)). Do it
once per volume.

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| `Viking could not import the settings from <file>: <reason>` | The file is not a Viking settings export, or a newer Viking made it | Follow the second sentence of the message; export again from a Viking of the same or an older version |
| No bookmarks for a volume | The volume's name differs on the two computers | Import that volume's XML export into the right volume ([Share a location](share-a-location.md)) |
