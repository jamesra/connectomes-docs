---
page-kind: how-to
sources:
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs (Section menu: Channel, Section Specific Transforms, Show Mesh > Show Source Mesh and Show Target Mesh, Colorize Tiles, Show Tile Mesh)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (Section setter, menuSection_DropDownOpening, AddTransformsToSectionChannelPyramidMenuItem, OnSectionPyramidTransformClick, DrawSection, CaptureChannelKeyFor, menuVolume_DropDownOpening)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/State.cs (UseSectionSpecificTransform, ShowStosSourceMesh, ShowStosTargetMesh, ShowTileMesh)
  - Viking-Net4.8:Clients/Viking/NGVV/ViewModels/TriangulationViewModel.cs (MappedColor, ControlColor, LineOpacity, EdgeLines, Labels)
  - Viking-Net4.8:Clients/Viking/NGVV/ViewModels/TileView.cs (DrawMesh, TileLabel)
  - Viking-Net4.8:Geometry/Transforms/TriangulationTransform.cs (mapped space to control space)
  - Viking-Net4.8:Clients/VolumeModel/Section.cs (DefaultPyramidTransform from UseForVolume)
  - Viking-Net4.8:Clients/VolumeModel/MappingsManager.cs (GetMappingForSection)
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Pyramid TEM.Quantized.Pyramid; Transform Grid UseForVolume=true, Stage, Translated_Stage; StosGroup SliceToVolume1, SliceToVolumeLinear1; 2026-12-06)"
---

# Check a registration with the mesh views

How to draw the transforms behind the image in Viking, so you can tell whether a seam, a doubled membrane or a
jump between sections comes from the tissue or from how the volume was put together.

Every picture you trace on is made of camera {term}`tiles <tile>` placed by the section's {term}`mosaic`, then moved
into the volume by its {term}`slice-to-volume transform`
([Alignment theory](../explanation/alignment-theory.md) explains both). Both transforms are meshes of triangles.
Viking can draw those meshes over the image. Nothing on this page changes the images or the annotations; it changes
only what your screen shows.

Why it matters: a neurite that seems to end, split or jump may be a transform error, not biology. Linking across
one can join two different cells, and every synapse after that point is counted for the wrong cell.

All of these items are on the **Section** menu. Each is a switch: choose it again to turn it off. None is saved when
Viking closes.

## See the tiles of one section

1. Go to the place you want to check and zoom in until single tiles fill a good part of the view.
2. Choose **Section → Colorize Tiles**. Each tile is tinted its own colour.
3. Choose **Section → Show Tile Mesh**. Each tile's triangle mesh is drawn in a light colour of its own, and the
   tile's image file name is written at its centre.

What it tells you:

| What you see | Meaning |
|---|---|
| A seam, a doubled membrane or a cut-off structure that runs along a tile edge | A mosaic (tile) error. Report it with the tile names on both sides ([Report a bad section](report-a-bad-section.md)). |
| The same defect crossing the middle of a tile | Not a tile error. Look for a fold, a tear or dirt ([Recognise damaged and missing sections](recognise-damaged-and-missing-sections-while-tracing.md)). |
| Small triangles bent unevenly inside one tile | The mosaic's grid step warped that tile to fit its neighbours. A sharp bend next to a seam is worth reporting. |

The meshes are drawn only for the finest image level on screen, so zoom in if you see none.

## Compare the mosaic transforms

A section can have more than one mosaic. On RC1, **Section → Channel → TEM.Quantized.Pyramid** lists three:

| Mosaic | How the tiles are placed |
|---|---|
| **Stage** | Where the microscope stage reported each tile |
| **Translated_Stage** | Each tile shifted to match its neighbours |
| **Grid** | Each tile shifted and then warped by a grid. The volume is built from this one. |

1. Choose **Section → Channel → TEM.Quantized.Pyramid → Translated_Stage**, look at the seam, then choose **Grid**
   again.
2. If the seam is right on one mosaic and wrong on another, say which in your report.
3. Go back to **Grid** before you trace again. The volume's registration and the annotations were made for the
   mosaic the volume is built from, so on another mosaic the tissue can sit beside the annotations.

The pyramid shows a submenu only when the section has two or more mosaics. Other volumes may name their mosaics
differently; the one the volume is built from is the default.

### Keep a different mosaic on each section

By default the mosaic you choose follows you: step to another section (**=**, **-**) and Viking draws that
section with the same mosaic. Choose **Section → Section Specific Transforms** to change this: each section then
keeps the mosaic you last chose for it, and a section you have not changed shows its default. Use it to keep one
section on **Translated_Stage** while its neighbours stay on **Grid**.

## See how a section was moved into the volume

1. Check that **Volume → Transform** has a transform ticked (on RC1, **SliceToVolume1**). With **None** there is
   nothing to draw.
2. Under **Section → Show Mesh**, choose one or both meshes. The same point has the same number on both:
   - **Show Source Mesh**: the yellow mesh, where each point sits on the section's own, unregistered mosaic. Its
     labels start with **M** (`M12`) and sit just below each point.
   - **Show Target Mesh**: the green mesh, where the same point sits in the volume (the transform's control points).
     Its labels start with **C** (`C12`) and sit just above each point.

   The lines are see-through and the points are solid, so you can see the tissue under the mesh. A transform made on
   a regular grid is drawn as squares; any other mesh is drawn as triangles.
3. Zoom out until the whole section and its mesh fit on screen.

The distance from an **M** label to the **C** label with the same number (`M12` to `C12`) is how far
registration moved that part of the section.

What it tells you:

| What you see | Meaning |
|---|---|
| Green and yellow meshes have the same shape, offset or turned as a whole | The section was mostly shifted and rotated. Normal. |
| One region's points move much more, or in another direction, than their neighbours | The section is stretched there. Check a neurite crossing that region on the sections above and below before you link across. |
| Green squares or triangles that cross or fold over each other | A fold in the transform: the image there can be doubled or squeezed. Report it as a registration error ([Report a bad section](report-a-bad-section.md)). |
| The image extends past the edge of the mesh | That part is placed by a smooth fit, not by measured points ([Alignment theory](../explanation/alignment-theory.md), "Composing the volume"), and is less certain. |

Mesh lines are drawn over the image and annotations. Turn **Show Mesh** and **Show Tile Mesh** off before
**Capture Screen**, **Copy the view as an image** (**Ctrl+Shift+C**) or **Export Frames**: captures include them
([Make figures from a volume](capture-images-and-frames.md)).

<!-- media wanted: two RC1 screenshots at the same spot, one with Show Tile Mesh + Colorize Tiles over a tile corner, one zoomed out with both Show Mesh meshes on SliceToVolume1; crop out the yellow tile-name labels if they show a storage URL. -->

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| **Show Mesh** draws nothing | **Volume → Transform** is **None**, or the volume has no registration | Choose a transform under **Volume → Transform** |
| **Show Tile Mesh** draws nothing | You are zoomed out past the level the meshes are drawn at, or the tiles are still loading | Zoom in and wait for the image to sharpen |
| **TEM.Quantized.Pyramid** has no submenu | The section has only one mosaic | Nothing to compare on this section |
| The tissue sits beside the annotations | A mosaic other than the default is chosen on this section | Choose the default mosaic (**Grid** on RC1) again |
| The mosaic changes when you step sections | **Section Specific Transforms** is off, so your choice follows you | Turn it on, or choose the mosaic again |
| Mesh lines are in a saved picture | **Show Mesh** or **Show Tile Mesh** was on when you captured | Turn them off and capture again |
