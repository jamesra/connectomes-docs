---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (menuClearTextureCache_Click, TileCacheFullPath)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs (Volume menu: Transform, Clear Image Cache)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/State.cs (CachePath, GetVolumeCachePath, TextureCachePath, ClearTextureCache)
  - Viking-Net4.8:Clients/Viking/NGVV/Threading/TextureReaderV2.cs (TryLoadingFromDiskOnly: a cached tile is used without asking the server)
  - Viking-Net4.8:Clients/Viking/NGVV/TextureCache.cs (LocalTextureCache, MaxCacheSize)
  - Viking-Net4.8:Clients/VolumeModel/TilesToSectionMapping.cs (mosaic transforms revalidated with Last-Modified)
  - Viking-Net4.8:Clients/VolumeModel/VolumePaths.cs (LocalVolumeDir, StosCacheDir)
  - Viking-Net4.8:Clients/Viking/LocalBookmarks/Global.cs (Bookmarks folder)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Global.cs (WebAnnotation\UserSettings.xml)
  - Viking-Net4.8:Clients/Viking.UI.WPF/Models/SectionReferenceSettings.cs (section-references.json)
---

# Clear Viking's image cache when tiles look stale

How to make Viking download a volume's images again after the operators rebuilt them, and what the cache holds.

Viking saves every image tile it downloads on your computer and draws it from there the next time, without asking
the server whether the tile changed. That makes stepping through sections fast, but when an operator rebuilds a
section's images (new contrast, a replaced mosaic, a restored section), Viking keeps showing the old tiles until you
clear the cache. Clearing changes nothing on the server and nothing in the annotations.

## When to clear it

| What you see | Likely cause |
|---|---|
| An operator says a section was rebuilt, and it looks the same to you | Old tiles from your cache |
| A section's contrast differs from what others see at the same place | Your cache holds tiles from before a contrast change |
| Part of a section looks different from the rest after zooming in or out, with a straight edge between them | Tiles from before and after a rebuild, at different zoom levels |
| A section's images sit beside its annotations after an operator moved the annotations to a new mosaic | New placement, old tiles |

Viking checks the mosaic and registration files against the server each time you open a volume, so placement
updates on its own; only the tile images need clearing. If the problem is the same on a colleague's computer with a
clear cache, it is in the volume: [Report a bad section or registration](report-a-bad-section.md).

## Clear the cache

1. Open the volume whose images are stale.
2. In the menu bar of Viking's main window, choose **Volume → Clear Image Cache**. The status bar says
   **Clearing image cache...**; the menu item is greyed out until it finishes.
3. Keep working. Tiles on screen download again as they are drawn. When the status bar says **Image cache cleared.**
   it is done.

A large cache takes a while to delete; Viking stays usable meanwhile. Expect the first pass through each section to
load at network speed again.

## What it removes and what it keeps

The cache for each volume is in a folder named after the volume, for RC1:

```text
%LOCALAPPDATA%\Viking\Cache\RC1\
```

**Volume → Clear Image Cache** empties only the `Textures` folder in it: the image tiles of the open volume. Other
volumes' tiles stay. These stay too:

| In `%LOCALAPPDATA%\Viking\Cache\<volume>\` | Holds | Kept because |
|---|---|---|
| `Bookmarks\` | Your bookmarks ([Bookmarks and measuring](bookmarks-and-measuring.md)) | Only on this computer |
| `WebAnnotation\UserSettings.xml` | A copy of the volume's annotation actions and hotkeys, downloaded from the server | No: downloaded again when missing or when the server's copy is newer |
| `section-references.json` | Per-section channel sets and reference sections ([Make one section look different](make-one-section-look-different.md)) | Only on this computer |
| `Stos\` and `*.cache` files | Downloaded registration and mosaic transforms | Viking checks them against the server and refreshes them itself |

Don't delete the whole volume folder by hand: you would lose your bookmarks and section settings, and gain nothing.
Contrast settings from **Section → Contrast...** are in `%LOCALAPPDATA%\Viking\CrushContrast.xml` and are not touched
([View the molecular channels](view-molecular-channels.md), "Adjust the contrast").

To free disk space, clear the cache of a volume you no longer open: open it and clear as above. Viking also trims the
tile cache by itself, removing the tiles used longest ago when it grows past about 1 GB. From Viking 1.2.157 it trims only
`Textures\`. Before 1.2.157 trimming could also delete files beside it (bookmarks, `section-references.json`,
`UserSettings.xml`) once the cache passed 1 GB; back up `Bookmarks\` if you rely on them
([Viking's local files](../reference/vikings-local-files.md)).

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| Status bar: **Image cache could not be fully cleared.** and a box **Exception clearing cache**: "An exception occurred deleting the cache at ... You may continue to use Viking but cached files may remain intact." | A tile file was open or locked, often by another Viking window or a virus scanner | Close other Viking windows, open the volume again and clear again. Viking deletes the remains of an earlier unfinished clear each time. |
| The section still looks old after clearing | The operators' rebuild has not reached the image server yet, or a different channel or mosaic is on screen | Ask the operator whether the rebuild is finished; check **Section → Channel** shows the default |
| Everything is black for a while after clearing | Tiles are downloading | Wait a few seconds; black that stays is missing image ([Recognise damaged and missing sections](recognise-damaged-and-missing-sections-while-tracing.md)) |
| **Volume → Clear Image Cache** is greyed out | A clear is still running | Wait for **Image cache cleared.** |
