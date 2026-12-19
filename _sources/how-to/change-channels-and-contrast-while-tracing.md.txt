---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs at 42aea291e"
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (KeyTable, SetOverlayVisiblity, AdjustCrushContrast, CrushDisplayWindowFor)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/State.cs (CrushContrast, MinCrushContrast, MaxCrushContrast)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/CrushContrastStore.cs (Get converts a window saved under other crush settings, else Auto)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (Del, Insert, Backspace help entries)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Properties/Settings.Designer.cs (PolygonOpacityParentless, CircleOpacityParentless)
  - Viking-Net4.8:Clients/WebAnnotationWPFControls/Forms/AnnotationPreferencesDialog.xaml
  - "connectomes-docs:source/how-to/view-molecular-channels.md"
---

# Change channels and contrast while tracing

How to see the membranes clearly while you trace: hide annotations for a moment, brighten or darken the image with
the keyboard, and check a cell's molecular channel without losing your place.

Everything on this page changes only what your screen shows. The images on the server, your annotations and other
annotators' views stay as they are. The full controls for channels and contrast, and which RC1 sections carry
molecular ({term}`CMP`) channels, are in [View the molecular channels](view-molecular-channels.md).

## See the image under the annotations

| To | Do this |
|---|---|
| Hide all annotations for a moment | Hold **Space**. They come back when you let go. |
| See only the annotations | Hold **Ctrl+Space**. |
| Hide one annotation or link to reach what is under it | Point at it and press **Del**. It fades back after the **Hide annotation time** (30 s by default); point at its place and press **Insert** to bring it back early. |
| See membranes through every traced cell | Lower **Polygon Opacity (Parentless)** in **Edit → Annotation Preferences → Visuals** (default 0.5). |

The opacity and hide time are listed with the other settings in
[Viewer and Annotation Preferences](../reference/viewer-and-annotation-preferences.md).

## Brighten or darken the image quickly

1. Press **Ctrl+Shift+=** to brighten or **Ctrl+Shift+Minus** to darken. The **+** and **-** keys of the
   number pad work too. Each press changes the brightness by about a fifth (a quarter of a doubling), from a quarter
   of the normal brightness to 16 times it.
2. Press **Ctrl+Shift+0** to go back to normal.

The keys work on every section whose image is quantized (the channel named `TEM.Quantized` on RC1), on top of any
setting from **Section → Contrast...**. They last until Viking closes and are not saved.

To change one section's black point, white point and gamma, and keep it on this computer, use **Section →
Contrast...** as in [View the molecular channels](view-molecular-channels.md), "Adjust the contrast". Use it when one section
is much darker or lighter than its neighbours, so a neurite looks the same as you step through. When a section's
quantized images are rebuilt with different settings, Viking moves your saved setting to the new images so it shows
the same brightness range, or sets it back to **Auto** when that range no longer fits.

## Check a cell's molecular channel and come back

1. Place a location of the cell you are tracing. **Backspace** returns to the location you placed last.
2. Step to the nearest section that carries a channel (the table in
   [View the molecular channels](view-molecular-channels.md), "Which RC1 sections carry colour"), with **Ctrl+G** or
   **+** and **-**.
3. Read the colour over the cell. To judge one molecule on its own, show that channel alone as in
   "Look at one channel on its own" in [View the molecular channels](view-molecular-channels.md).
4. Press **Backspace** to return to the location you placed last. Press **Enter** (or **F3**) to place the next location
   on this section, linked to that one, so the trace carries on where you left it.

Write what you saw in the cell's notes or tags, so the next annotator doesn't repeat the check
([Label, tag and add notes](label-tag-and-note-a-structure.md)).

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| **Ctrl+Shift+=** changes nothing | The section's image is not quantized, or a CMP channel is on screen | Choose **Section → Channel → TEM.Quantized**; on volumes without quantized images, the keys have no effect |
| **Section → Contrast (needs a quantized channel)** is greyed out; if you reach it anyway, a box says "The channel on screen is not a quantized channel that Viking can adjust. Pick a quantized channel under Section → Channel, then try again." | The channel on screen is not a quantized one Viking can adjust (a CMP channel, for example) | Choose **Section → Channel → TEM.Quantized**, then try again |
| The image is too bright or dark after restarting Viking | A **Section → Contrast...** setting is saved for that section | Open **Section → Contrast...** and click **Auto** |
| **Backspace** goes somewhere else | It returns to the location you placed last, not the one you looked at | Use **Ctrl+C** before you leave and **Ctrl+G** to come back ([Share a location](share-a-location.md)) |
| Other contrast problems | | [View the molecular channels](view-molecular-channels.md#molecular-channels-troubleshooting) |
