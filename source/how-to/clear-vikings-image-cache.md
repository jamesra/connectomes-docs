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

Viking saves every image tile it downloads on your computer and draws it from there the next time. That makes
stepping through sections fast. The signed release (1.2.152) never asks the server whether a cached tile changed, so
when an operator rebuilds a section's images (new contrast, a replaced mosaic, a restored section), it keeps showing
the old tiles until you clear the cache. From 1.2.153 ([Viking versions](install-viking.md#viking-versions); Viking
Test builds so far) Viking checks each cached tile with the server in the background after drawing it, and swaps in
the new tile when the server's copy is newer. There you rarely need to clear the cache: a tile may show old for a
moment, then update. Clearing changes nothing on the server and nothing in the annotations.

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

On the signed release (1.2.152) steps 2 and 3 differ: Viking waits with a busy cursor until the cache is deleted,
then shows a **Success** box, `Texture cache was cleared at` and the folder. Click **OK**.

From 1.2.153 a large cache takes a while to delete and Viking stays usable meanwhile. Expect the first pass through each section to
load at network speed again.

## What it removes and what it keeps

The cache for each volume is in a folder named after the volume, for RC1:

```text
%LOCALAPPDATA%\Viking\Cache\RC1\
```

**Volume → Clear Image Cache** empties only the `Textures` folder in it: the image tiles of the open volume. Other
volumes' tiles, your bookmarks, your per-section settings and your contrast settings stay (from Viking 1.2.157 those
are kept outside the cache altogether: [Your own files](../reference/vikings-local-files.md#your-own-files)). What else the folder holds,
which files are safe to delete, how to free disk space and how Viking trims the cache by itself:
[Viking's local files](../reference/vikings-local-files.md#the-cache-one-folder-per-volume).

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| Status bar: **Image cache could not be fully cleared.** and a box **Exception clearing cache**: "An exception occurred deleting the cache at ... You may continue to use Viking but cached files may remain intact." | A tile file was open or locked, often by another Viking window or a virus scanner | Close other Viking windows, open the volume again and clear again. Viking deletes the remains of an earlier unfinished clear each time. |
| The section still looks old after clearing | The operators' rebuild has not reached the image server yet, or a different channel or mosaic is on screen | Ask the operator whether the rebuild is finished; check **Section → Channel** shows the default |
| Everything is black for a while after clearing | Tiles are downloading | Wait a few seconds; black that stays is missing image ([Recognise damaged and missing sections](recognise-damaged-and-missing-sections-while-tracing.md)) |
| **Volume → Clear Image Cache** is greyed out | A clear is still running | Wait for **Image cache cleared.** |
