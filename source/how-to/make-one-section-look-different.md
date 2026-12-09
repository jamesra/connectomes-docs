---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (Section setter: transform and channel carried to the next section; menuSection_DropDownOpening; useSectionSpecificTransformsToolStripMenuItem_Click)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs (Section menu)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/State.cs (UseSectionSpecificTransform, not saved)
  - Viking-Net4.8:Clients/Viking/NGVV/ViewModels/SectionViewModel.cs (ActiveTileTransform, ReferenceSectionAbove, ReferenceSectionBelow, GetSectionToDrawForChannel)
  - Viking-Net4.8:Clients/Viking/NGVV/ViewModels/VolumeViewModel.cs (ApplyPersistedSectionReferences)
  - Viking-Net4.8:Clients/VolumeModel/Volume.cs (GetReferenceSectionAbove, GetReferenceSectionBelow)
  - Viking-Net4.8:Clients/Viking.UI.WPF/PropertyPages/SectionGeneralPageView.xaml* (Reference Above, Reference Below, SaveChanges)
  - Viking-Net4.8:Clients/Viking.UI.WPF/PropertyPages/SectionChannelsPageView.xaml* (SaveChanges)
  - Viking-Net4.8:Clients/Viking.UI.WPF/Controls/ChannelPickerControl.xaml* (Selected, Above, Below, Fixed...; White, Red, Green, Blue, Custom...)
  - Viking-Net4.8:Clients/Viking.UI.WPF/Models/SectionReferenceSettings.cs (section-references.json)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/SectionAnnotationsView.cs (adjacent annotations from the reference sections)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (OnReferenceSectionChanged)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/CrushContrastStore.cs
  - viking-net48:Clients/Viking/NGVV/UI/Forms/GoToLocationForm.Designer.cs at 1a5191e21
  - viking-net48:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs at 1a5191e21
---

# Make one section look different

How to give one section in Viking its own mosaic, channels, neighbours or contrast while the other sections stay as
they are.

Everything here changes only your screen. The images on the server, the annotations and other people's views stay
as they are. By default Viking carries your choices from section to section; the steps below pin a choice to one
section.

| To change on one section | Use | Kept after a restart |
|---|---|---|
| Which mosaic is drawn | **Section → Section Specific Transforms**, then **Section → Channel** | No |
| Which channels are drawn, and in which colours | **Properties → Channels**, **Multi-channel** | Yes |
| Which sections count as the one above and below | **Properties → General**, **Reference Above** and **Reference Below** | Yes |
| Black point, white point and gamma | **Section → Contrast...** | Yes |

## Keep a different mosaic on one section

Use this to compare a seam on another mosaic while its neighbours stay on the one the volume is built from.

1. Go to the section, for example RC1 section 184 (**Commands → Go to X, Y, Z**, **Z:** `184`, **Go**).
2. Choose **Section → Section Specific Transforms** so it is ticked.
3. Choose **Section → Channel → TEM.Quantized.Pyramid → Translated_Stage**.
4. Step to another section with **=** or **-**: it stays on its own mosaic (**Grid** on RC1). Step back to 184:
   it is still on **Translated_Stage**.
5. When you are done, choose **Grid** again on 184, then untick **Section → Section Specific Transforms**.

Without step 2, the mosaic you choose follows you to every section you step to. Both the tick and the per-section
choice last until Viking closes. What each mosaic is and how to read a seam: [Check a registration with the mesh
views](check-a-registration-with-the-mesh-views.md), "Keep a different mosaic on each section".

Go back to the default mosaic before you trace: annotations were drawn on it, so on another mosaic the tissue can sit
beside them.

## Give one section its own channels

**Section → Channel** also follows you: the next section draws the same channel if it has one, and its default
channel if not. To give one section a fixed set of channels instead:

1. In the panel on the left, open the **Sections** tab, right-click the section and choose **Properties**.
2. Open the **Channels** tab and choose **Multi-channel**.
3. Set each row: **Channel**, **Section** (**Selected** for this section, **Above**, **Below**, or **Fixed...**
   with a number in **Fixed #**) and **Color** (**White** draws the grey background, other colours are blended
   over it). **Add Channel** adds a row, **Delete** removes one.
4. Click **OK**.

The set is saved on this computer and loaded the next time you open the volume. Other sections are unchanged. Which
RC1 sections carry molecular channels, and how to view one channel alone, is in
[View the molecular channels](view-molecular-channels.md), "Change a section's colours". To remove the set, choose
**Greyscale** on the same tab, click **OK** and restart Viking.

### Example: see the section below through this one

A two-row set shows the section below in colour over this one, so you can see how well the two line up.

1. On RC1 section 184, open **Properties → Channels** and choose **Multi-channel**.
2. Row 1: **Channel** `TEM.Quantized`, **Section** **Selected**, **Color** **White**.
3. Row 2: **Add Channel**, then **Channel** `TEM.Quantized`, **Section** **Below**, **Color** **Blue**.
4. Click **OK**. Membranes of the section below show in blue; where they lie beside this section's membranes
   instead of under them, the two sections are offset there.

Use blue or a custom colour rather than red against green, so the overlay reads for colour-blind viewers too. Remove
the set when you are done, as above: the section otherwise keeps this look every time you open RC1.

<!-- media wanted: RC1 section 184 at about magnification 4 with the two-row set (white + blue below), one still,
annotations hidden (Space), cropped to the image. -->

## Choose which sections count as above and below

The section above and below are the next section numbers the volume has. They decide which annotations Viking draws
as the adjacent ones (the circles with arrows) and what **Above** and **Below** mean in a channel set. Change them on
one section to look past a {term}`damaged section` to the next good one:

1. Go to the section, then in the **Sections** tab right-click it and choose **Properties**.
2. On the **General** tab, pick a number under **Reference Above** and under **Reference Below**.
3. Click **OK**. The adjacent annotations change at once.

For example, if section 205 of RC1 were torn, set **Reference Below** on 207 to 204, and 204's annotations show as
the adjacent ones on 207 (206 is missing in RC1, so 205 is 207's default neighbour below). Carrying a cell across is
then done as in [Recognise damaged and missing sections](recognise-damaged-and-missing-sections-while-tracing.md), "Carry a cell across a damaged section".

The choice is saved on this computer. To undo it, pick the next section numbers again (one above, one below) and
click **OK**; a section on its defaults is not saved. Change the references of the section on screen: the adjacent
annotations of another section may not update until Viking restarts.

## Give one section its own contrast

**Section → Contrast...** sets the black point, white point and gamma of the section and channel on screen, and keeps
them on this computer. The steps are in [View the molecular channels](view-molecular-channels.md), "Adjust the contrast";
quick brightness keys that apply to every section are in
[Change channels and contrast while tracing](change-channels-and-contrast-while-tracing.md).

## Where the settings are kept

Both are files on this computer only: channel sets and reference sections in `section-references.json`, one per
volume, and contrast in `CrushContrast.xml`, one for all volumes. Where they are:
[Your own files](../reference/vikings-local-files.md#your-own-files).

**Volume → Clear Image Cache** does not remove either ([Clear Viking's image cache](clear-vikings-image-cache.md)).
**File → Export settings...** takes both to another computer
([Move your Viking bookmarks and settings to a new computer](move-viking-to-a-new-computer.md)).

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| The mosaic changes when you step sections | **Section Specific Transforms** is off | Tick it, then choose the mosaic again |
| A section looks different every time you open the volume | A **Multi-channel** set, reference sections or a contrast setting is saved for it | Open its **Properties**: choose **Greyscale** on **Channels**, the next numbers on **General**; click **Auto** in **Section → Contrast...**; restart |
| **Above** or **Below** in a channel set draws nothing | There is no section above or below (the first or last section), or the reference is unset | Pick a number on the **General** tab |
| The tissue sits beside the annotations | Another mosaic is chosen on this section | Choose the default mosaic (**Grid** on RC1) |
| **TEM.Quantized.Pyramid** has no submenu | The section has only one mosaic | Nothing to choose on this section |
