---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/UpdateVolumePositionsForm.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/VolumePositionUpdateLauncher.cs
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/VolumePositionUpdateJob.cs (TryRepairLocationType, TrySetRepairedShape)"
  - "James, review question q000959 (2026-12-06): analysts update volume positions from inside Viking"
---

# Update volume positions

Refresh the stored volume positions of a volume's annotations after a section's registration (`.stos`) changed, so
OData queries, exports and other programs match the new alignment. Needs Review rights.

Each annotation is stored in its section's mosaic coordinates. Its volume position (`VolumeX`, `VolumeY` in
[OData](query-annotations-with-odata.md)) is a copy, mapped through the volume's default transform. When a section is
re-registered, the copies are out of date until this command runs: queries that use `VolumeX`, `VolumeY` put those
annotations in the wrong place. Viking itself still draws them correctly, and opening a view by location ID is
always right. Annotations are not moved.

The command also repairs a location whose type doesn't match its stored shape (for example a circle type on a line
shape): it changes the type and width, and for a line saved as a polygon or the reverse it rebuilds the mosaic shape
from the same points. VikingAU `update-positions` does the same
([Refresh volume positions headless with VikingAU](refresh-volume-positions-headless-with-vikingau.md)).

1. Open the volume in Viking and wait until it has loaded.
2. Choose **Annotation > Update Volume Positions…**.
3. In **Sections**, enter the re-registered sections, for example `1-100, 250, 400-410`, or leave it blank for all
   sections. **Interpreted as:** shows the sections that will run; numbers missing from the volume are skipped.
4. Click **Start**. Progress shows in the status bar. Keep Viking open until the summary appears.

Run it once after each batch of registration work; see
[keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md).

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| The menu item is missing | Your account has no Review rights on this volume. | Ask a reviewer or the volume's administrator. |
| `The volume's default transform (...) is not loaded, so volume positions cannot be updated. Reopen the volume once it loads.` | Viking had not finished loading the transform. | Close and reopen the volume, wait, and try again. |
| `A volume position correction is already running. Cancel it and start a new one?` | A pass is still running. | **No** to let it finish; **Yes** to restart with the new sections. |
| `The status bar is already showing another task.` | Another long task is running. | Wait until it ends. |
