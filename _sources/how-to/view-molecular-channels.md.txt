---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs at 42aea291e"
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/CrushContrastWindow.xaml*
  - Viking-Net4.8:Clients/Viking/NGVV/UI/CrushContrastStore.cs
  - Viking-Net4.8:Clients/Viking/NGVV/ViewModels/SectionViewModel.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/VolumeControls/SectionList.cs
  - Viking-Net4.8:Clients/Viking.UI.WPF/PropertyPages/SectionChannelsPageView.xaml*
  - Viking-Net4.8:Clients/Viking.UI.WPF/Controls/ChannelSetupControl.xaml*
  - Viking-Net4.8:Clients/Viking.UI.WPF/Controls/ChannelPickerControl.xaml*
  - Viking-Net4.8:Clients/Viking.UI.WPF/Models/SectionReferenceSettings.cs
  - Viking-Net4.8:Clients/VolumeModel/ChannelInfo.cs
  - Viking-Net4.8:Documentation/source/Client/useage.rst
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML <ChannelInfo>, <Tileset>"
  - "Anderson et al. 2011, Mol Vis 17:355-379 (PMID 21311605): Methods, Figures 2 and 3"
  - "connectomes-docs:media/scripts/viking_clips/clips/cmp-channels.yaml"
  - viking-net48:Clients/Viking/NGVV/UI/Forms/GoToLocationForm.Designer.cs at 1a5191e21
  - viking-net48:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs at 1a5191e21
---

# View the molecular channels of RC1

How to see RC1's {term}`CMP` channels in Viking, read which molecule each colour is, adjust the contrast, and look
at one channel on its own.

## Why the channels matter

A traced cell's shape and synapses tell you a lot, but not always its class. RC1 also carries light-microscope
sections probed with antibodies against small molecules: GABA, glycine, glutamate, glutamine, taurine and AGB
(1-amino-4-guanidobutane, an activity marker: it enters neurons through open channels, so it labels cells that were
active during the experiment). Each class of cell holds its own mix: GABA marks many amacrine cells, glycine marks
other amacrine cells (such as AII) and the ON cone bipolar cells coupled to them, and glutamate is high in bipolar
cells. These sections are
registered with the electron microscope (TEM) sections, so Viking draws the molecule as a colour over the TEM image
and you can classify a cell by its molecular signature as well as by its shape
([Anderson et al. 2011](https://pubmed.ncbi.nlm.nih.gov/21311605/); [Webvision](https://www.webvision.pitt.edu/) for
the cell classes).

The optical images were captured at 70 nm per pixel, so the colour is soft at high zoom while the TEM stays sharp:
the colour says which cell a profile belongs to, not where a membrane is.

(which-rc1-sections-carry-colour)=
## Which RC1 sections carry colour

Only these sections have a channel set in the RC1 volume file; all others are greyscale TEM.

| Section | Channels drawn by default (colour) | Other channels on the section |
|---------|-----------------------------------|--------------------------------|
| 0 | Optical only, no TEM: GABA (red), glycine (green), glutamate (blue) | AGB, glutamine, taurine |
| 1 | TEM, with section 0's GABA (red), glycine (green), glutamate (blue) | |
| 30, 152, 277 | TEM + glycine (green) | |
| 58, 61, 184, 341 | TEM + GABA (red) | |
| 90, 212 | TEM + AGB (blue) | |
| 121 | TEM + taurine (orange) | |
| 131 | TEM only (no channel is drawn by default) | taurine |
| 371 | TEM + GABA (red), glycine (green), glutamate (blue) | AGB, aspartate, glutamine, taurine |

The status bar names the channels on screen after **Channels:**, each name in its channel's colour (white channels
are written in black). Channel names end in `.VikingTEM` (for example `GABA.VikingTEM`); `TEM.Quantized` is the
electron microscope image.

## See the colour

1. Open RC1 ([Your first Viking session](../tutorials/first-viking-session.md) shows how, without an account).
2. Choose **Commands → Go to X, Y, Z**, change **Z:** to `184` and click **Go**. Or press **+** and **-** (with
   Shift for ten sections) until the section number on the left edge reads 184.
3. Zoom to a magnification between about 50 and 15 (status bar, bottom). The profiles that hold GABA are red; bipolar
   cell terminals, glia and AII amacrine cells stay grey.

What you'll see (14 s, captioned, no sound; annotations are hidden in the movie):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Molecular channels movie: the GABA channel over the EM image of RC1 section 184, then on its own, then EM contrast settings. Text version below." poster="../_static/figures/viking-clips/cmp-channels-still.png">
  <source src="../_static/figures/viking-clips/cmp-channels.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/cmp-channels.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/cmp-channels.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version, one line per caption:

1. "Section 184: GABA channel in red over the EM image." Section 184 of RC1, in the inner plexiform layer: most
   neurite profiles are red, others stay grey.
2. "The GABA channel alone, in grey: brighter means more GABA." The same view with only the GABA channel, as in
   [Look at one channel on its own](#look-at-one-channel-on-its-own): GABA-rich profiles are white, the rest dark.
3. "Back to the section's own channels: GABA in red over the EM image." The colour returns and the view zooms in
   until single profiles and their membranes show; the red stays soft while the membranes are sharp.
4. "EM contrast: Viking's automatic window." The TEM under the colour at Viking's default contrast.
5. "EM contrast: a narrower window, membranes darker." A narrower black and white point, as set in
   [Adjust the contrast](#adjust-the-contrast): membranes and grey profiles darken and the inside of the red profiles
   brightens.

In Viking, coloured discs with numbers are annotations, not channels: hold the space bar to hide them.

## Adjust the contrast

The contrast editor works on the TEM image, including under the colour. The CMP colour itself has no contrast
control.

1. Choose **Section → Contrast...**. The **Contrast - Section 184** window opens with the TEM channel's
   histogram.
2. Drag **Black point** and **White point** to set the darkest and brightest grey. Changes show as you drag.
3. Leave **Auto** (beside **Gamma**) ticked to keep the median pixel at mid grey, or clear it and drag **Gamma**.
4. Click the **Auto** button at the bottom to forget your setting for this section and go back to the default (the
   darkest and brightest 0.1% of pixels clipped).
5. Click **Close**.

The setting is kept for that section and channel, on this computer only, in `CrushContrast.xml` ([Your own files](../reference/vikings-local-files.md#your-own-files)).
While the window is open it follows you to the next section. **Ctrl+Shift+=** and **Ctrl+Shift+Minus** brighten
and darken in steps; **Ctrl+Shift+0** undoes those steps.

## Look at one channel on its own

To judge how strong one molecule is in a cell, show that channel alone in grey (brighter means more of the molecule).

1. In the panel on the left, open the **Sections** tab, right-click the section (for example 184) and choose
   **Properties**.
2. Open the **Channels** tab, choose **Greyscale** under **Display mode:** and click **OK**. The section is drawn as
   TEM only.
3. Choose **Section → Channel**, then the channel, for example **GABA.VikingTEM**. The status bar shows its name.

**Greyscale** lasts until Viking closes; restart Viking to get the colour back.

## Change a section's colours

1. Open the section's **Properties → Channels** tab as above and choose **Multi-channel**.
2. Each row is one channel: **Channel** (its name), **Section** (**Selected** for the section on screen, **Above**,
   **Below**, or **Fixed...** with a number in **Fixed #**), and **Color**. A white channel is the grey background;
   coloured channels are blended over it.
3. Click **Add Channel** for another row, or **Delete** to remove one, then **OK**.

A **Multi-channel** set is saved on this computer for that section and loaded the next time you open the volume. To
go back to the set in the volume file, choose **Greyscale** (which removes the saved set) and restart Viking.

**Section → Setup Channels...** edits a default channel set for the whole volume, in the same rows. Every section
without a set of its own (all RC1 sections not in the table above) draws that set; the sections in the table keep
their own. A set with a single channel draws that channel.

(molecular-channels-troubleshooting)=
## If it doesn't work

| What you see | Why | What to do |
|--------------|-----|------------|
| The section is grey | Only the sections in the table above carry channels | Go to one of them |
| **Section → Contrast (needs a quantized channel)** is greyed out | The channel on screen is a CMP channel, not the TEM image | Choose **Section → Channel → TEM.Quantized** |
| A box titled **Contrast**: "The channel on screen is not a quantized channel that Viking can adjust. Pick a quantized channel under Section → Channel, then try again." | Same as above | Same as above |
| The contrast window shows "No histogram in the VikingXML" | The volume file has no histogram for this section | Set the points by eye; the sliders still work |
| The colour is blocky when you zoom in | The CMP images stop at downsample 32 (70 nm per pixel) | Zoom out to a magnification of 15 or more to read the colour |
| Your colour change came back after a restart | **Multi-channel** sets are saved on this computer | Choose **Greyscale** on the **Channels** tab, then restart |

## Related

- [Find a cell by its number](find-a-cell.md): jump to a cell, then check its colour here.
- [Glossary](../reference/glossary.md): {term}`CMP`, {term}`section`, {term}`downsample`.
- [Example volumes](../reference/example-volumes.md): RC1 and its papers.

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
