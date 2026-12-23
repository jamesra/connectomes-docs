---
page-kind: tutorial
sources:
  - "viking-net48:Clients/WebAnnotationWPFControls/Forms/GoToActionForm.xaml.cs at c5829f385"
  - "viking-net48:Clients/Viking.UI.WPF/Controls/SegmentationServiceSelectionControl.xaml at c5829f385"
  - "viking-net48:Clients/Viking.UI.WPF/ViewModels/VolumeSelectionViewModel.cs at c5829f385"
  - "viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21"
  - "viking-net48:Clients/Viking/Viking.UI.WPF/Forms/FindStructureNumberForm.xaml at 1a5191e21"
  - Viking-Net4.8:Clients/Viking.UI.WPF/Controls/LoginControl.xaml
  - Viking-Net4.8:Clients/Viking.UI.WPF/Controls/VolumeSelectionControl.xaml
  - Viking-Net4.8:Clients/Viking.UI.WPF/Controls/SegmentationServiceSelectionControl.xaml
  - Viking-Net4.8:Clients/Viking.UI.WPF/ViewModels/LoginViewModel.cs
  - Viking-Net4.8:Clients/Viking.UI.WPF/ViewModels/VolumeSelectionViewModel.cs
  - Viking-Net4.8:Clients/Viking.UI.WPF/LoginWindow.xaml.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/VikingMain.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Command/Command.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureGoTo.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureLocationRow.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationCircleView.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/View/OverlappedLinkCircleView.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/ViewModel/StructureLink.cs
  - "Identity:https://identity.codepharm.net:6001/Permissions/UserAccessibleVolumeTree (anonymous)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ Structures(180, 847, 11942), StructureLinks, Locations"
  - "connectomes-docs:media/scripts/viking_clips/clips/*.yaml"
  - "Papers:27447117 (Lauritzen et al. 2019, CBb6 cells drive AI amacrine cells)"
---

# Your first Viking session: cell 180 in RC1

In about 20 minutes you will open the RC1 volume without an account, move around a {term}`section` and through the
stack of sections, find cell 180, and follow it to one of its {term}`synapse`s and one of its
{term}`gap junction`s.

You need a Windows PC with Viking installed. If you don't have it yet, follow [Install Viking](../how-to/install-viking.md)
first, then come back.

RC1 is a block of rabbit retina cut into 70 nm sections and imaged by electron microscopy at 2.18 nm per pixel
([Example volumes](../reference/example-volumes.md)). Cell 180 is one of its traced cells.

## 1. Log in without an account

1. Start Viking from the Start menu. The **Viking Login** window opens.
2. Click **Anonymous**. If you have an account, sign in as described in
   [Connect to a volume and log in](../how-to/connect-to-a-volume.md) instead.

You should see the window switch to the **Select Volume** page. An anonymous session can view volumes but not
annotate, so nothing you do in this tutorial changes the data.

## 2. Open RC1

1. Under **Available Volumes**, click the arrow beside **Jones Lab** to open it.
2. Click **RC1**. Under **Selected URL:** you should see an address ending in `SliceToVolume.VikingXML`, and below it
   the description "The original Rabbit Retinal Connectome, Control Animal...".
3. Ignore **Advanced: Enter Volume URL Manually** below the list. It is open because you are anonymous; you need it only
   to open a volume that is not in the list.
4. Click **Select**. Viking checks the volume and asks Identity for your access, which takes a few seconds.
5. On **Select Segmentation Service**, click **None**. The page says: "Optional: a segmentation service outlines cells
   for you. Choose None to view and annotate by hand." **None** changes nothing in the data.

A small window shows the volume loading, then the main window opens, titled "RC1 — Viking" and the version. On the
first start of a new Viking version a **Viking Change Log: what's new in** *version* window opens over it; close it.
You should see one whole section, section 1, filled with round cell bodies. Section 1 is in colour: its colours come from small-molecule
markers imaged on that section ({term}`CMP`). Most cell bodies carry a coloured disc with a label such as "C 180".

If a step fails, look up the message under "If it doesn't work" in
[Connect to a volume](../how-to/connect-to-a-volume.md).

## 3. Move around and zoom

1. Roll the mouse wheel away from you to zoom in, towards you to zoom out. The view zooms around the mouse pointer.
2. Hold the right mouse button and drag to move the view. A right double-click on a coloured disc opens its menu
   instead (press Esc to close it); a middle double-click does the same.
3. The arrow keys also move the view, a quarter of the screen per press.
4. Zoom in on one cell body until the scale bar at the bottom right reads 1 µm or less. (If there is no scale bar,
   tick **Measurement → Show Scale Bar**.)

If you forget a key, **Help → Command Help Window** lists the keys and mouse actions that work right now. None of
this moves or changes any annotation.

You should see the cell's membrane as a dark line around it, and the grainy texture of its nucleus. Hold the
space bar to hide the coloured discs and see only the tissue; let go to bring them back.

Zooming in on a cell body looks like this (10 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Open RC1 movie: Viking shows labelled cell bodies in RC1 and zooms in on cell 180. Text version below." poster="../_static/figures/landing/open-rc1-poster.jpg">
  <source src="../_static/figures/viking-clips/open-rc1.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/open-rc1.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/open-rc1.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: the view shows a field of cell bodies in RC1, each traced cell filled with a colour and labelled with
its number ("C 180"). It zooms in on cell 180 until the membranes around it and the texture of its nucleus are
visible.

## 4. Step through the sections

1. Press **+** to go up one section, **-** to go down one. Use the **+** and **-** keys of the number pad, or the **=**
   and **-** keys of the main keyboard without Shift: on the main keyboard, typing a **+** needs Shift, and Shift with
   **+** or **-** moves ten section numbers. The side
   buttons of a five-button mouse do the same: forward goes up, back goes down.
2. Press **+** a few times, slowly, and watch one cell.

You should see the section number on the left edge of the view count up. From section 2 the image is grey: only a
few sections (1, 30, 58, ...) carry the colour markers. Each cell body changes shape a little from one section to
the next, because each section is a slice 70 nm further into the tissue (10 s):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Move between sections movie: Viking steps up through seven serial sections of RC1 at the same place. Text version below." poster="../_static/figures/viking-clips/move-between-sections-still.png">
  <source src="../_static/figures/viking-clips/move-between-sections.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/move-between-sections.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/move-between-sections.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: Viking steps up through seven serial sections of RC1, one per second, at the same place. The section
number on the left counts up. Cell 180 is drawn on some sections; on the others a smaller circle marks where it
continues, and the neighbouring cells change shape from section to section.

Stop on any section below 20.

## 5. Go to cell 180

1. Click once on the image. Viking goes to the location of the structure nearest this click, so the jump lands on
   the part of the cell closest to where you are.
2. Press **F11** (or choose **Annotation → Go to Structure ID**). The **Enter Structure ID** box opens at the top right
   of the view.
3. Type `180` and press Enter (the **Go** button). The view jumps. The box stays open and keeps the number 180; the
   **OK** button would jump and close it.

You should see the view jump to cell 180's cell body and zoom in on it (9.5 s):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Go to cell 180 movie: the view jumps to cell 180's cell body in RC1 and pans to its neighbour, cell 179. Text version below." poster="../_static/figures/viking-clips/find-a-cell-still.png">
  <source src="../_static/figures/viking-clips/find-a-cell.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/find-a-cell.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/find-a-cell.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: the view starts on a crowd of labelled cell bodies in another part of RC1, jumps to cell 180 (labelled
"C 180", type CBb6), then pans right to its neighbour, cell 179.

## 6. Read what you see

Each coloured disc is one {term}`location`: where one {term}`structure` (here, a cell) is on this section. Around
and inside the disc for cell 180:

- **C 180**: "C" is the code of its {term}`structure type`, Cell, and 180 is the cell's number in RC1.
- **CBb6**: the cell's class, given by the annotators. CBb6 is one class of ON cone bipolar cell: a neuron that
  carries signals from cone photoreceptors to the inner retina
  ([Lauritzen et al. 2013](https://pubmed.ncbi.nlm.nih.gov/23042441/);
  [Webvision](https://www.webvision.pitt.edu/) for the anatomy).
- **The small line of text** (`<initials>: DONE Soma: 1.0`, the first tag a reviewer's initials): {term}`tag`s annotators attached. "Soma" is a tag on the whole cell
  (F2 toggles it); see [Confirm a soma](../how-to/confirm-a-soma-nucleus-size-and-the-sections-it-spans.md).
- **A small circle with an up or down arrow and a number, inside the disc**: the cell continues on that section, above
  (up) or below (down). These are {term}`location link`s: they chain the cell's outlines from section to section.
- **A smaller circle with an arrow, on its own**: a cell's outline on the section just above or below, shown here so
  you can see where cells continue.
- **A number shown in orange instead of black**: a loose end, an outline linked on fewer than two sides that nobody
  has marked as a real end of the cell.

Press **+** and **-** a few times here: the disc for cell 180 changes size and position as the slice moves through the
cell body.

To see where one outline continues, right double-click its disc (Esc closes the menu). The menu is in groups; the
**Links (section: location)** submenu lists every outline this one is linked to as "section: location number", lowest
section first, including links to sections far away that Viking never draws. **Go to** in that submenu jumps there.
Leave **Delete Link** alone: it edits the tracing (an anonymous session can't).

## 7. Follow cell 180 to a synapse

Cell 180's cell body starts on section 1. Its axon (the long fibre that carries the cell's output) runs on through the sections into the {term}`inner plexiform layer`,
where it makes synapses.

1. Press **F11** to bring the **Enter Structure ID** box forward, type
   `847` and press Enter (**Go**). Structure 847 is a ribbon synapse on cell 180.
2. Viking opens section 185 and zooms in very close. Roll the mouse wheel towards you until you can read the labels
   "C 180" and "CBb6" again.

You should see, at the edge of cell 180:

- a small green label **R 847**: the ribbon synapse, the release site of cell 180. A {term}`ribbon synapse` holds
  vesicles of transmitter (glutamate) on a dark ribbon;
- two brown curved lines labelled **PSD**: the postsynaptic densities on the two cells that receive this synapse,
  cell 94622 and cell 5303 (class "yAC Ai", a label given by the annotators for an amacrine cell of the rod pathway that CBb6 cells also drive;
  [Lauritzen et al. 2019](https://pubmed.ncbi.nlm.nih.gov/27447117/));
- faint white lines from R 847 to each PSD: the {term}`structure link`s. Each link records "cell 180 signals to this
  cell here". One ribbon feeding two partners like this is called a dyad.

Going to structure 847 and zooming out (9 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Synapse dyad movie: ribbon synapse 847 of cell 180 on section 185, linked to two postsynaptic densities on cells 94622 and 5303. Text version below." poster="../_static/figures/viking-clips/synapse-dyad-still.png">
  <source src="../_static/figures/viking-clips/synapse-dyad.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/synapse-dyad.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/synapse-dyad.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: section 185, very close in on the edge of cell 180. The view zooms out until the labels can be read:
the green ribbon R 847 on cell 180 (CBb6), and two brown PSDs joined to it by faint white lines, on cell 94622 and
cell 5303.

Section 185 is 184 sections, about 13 µm, from the cell body on section 1. No single image shows both. Only by
following the neurite section by section can anyone say that this synapse belongs to cell 180, and so that cell 180
drives cells 94622 and 5303. That chain of links, for every cell, is the circuit.

## 8. Find a gap junction

1. Press **F11**, type `11942` and press Enter (**Go**). Structure 11942 is a gap
   junction on cell 180.
2. Viking opens one of sections 255 to 259 and zooms in. Labels on small structures such as gap junctions show only
   close up: if you can't read them, roll the mouse wheel away from you to zoom in.

You should see a short bar of two parallel lines with blue ends, labelled **G 11942** and **G 11949**, where a thin
branch of cell 180 touches cell 6169 (class "GAC Aii", an AII amacrine cell). G is the type Gap Junction; one half
belongs to each cell, and a two-way structure link joins them.

Press **+** a few times: the junction continues on sections 255 to 259 (7.5 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Gap junction movie: the gap junction between cell 180 and cell 6169, stepped through sections 255 to 259. Text version below." poster="../_static/figures/viking-clips/gap-junction-sections-still.png">
  <source src="../_static/figures/viking-clips/gap-junction-sections.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/gap-junction-sections.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/gap-junction-sections.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: section 255, close in on the gap junction: a short bar with blue ends where a thin branch of cell 180
touches cell 6169 ("GAC Aii"). The view steps up one section at a time to 259; the bar is annotated again on each
section, a little moved, as the contact runs through about 350 nm of tissue.

A {term}`gap junction` is an electrical synapse: channels join the two membranes, so current flows both ways. AII
amacrine cells are coupled this way to ON cone bipolar cells such as cell 180; this is how signals from rods reach the
cone pathway in dim light ([Sigulinsky et al. 2020](https://pubmed.ncbi.nlm.nih.gov/32332119/);
[Webvision](https://www.webvision.pitt.edu/)).

## What you did

You opened RC1, moved within a section and through the stack, found cell 180 by its number, and followed it from its
cell body to a chemical synapse and an electrical synapse, each linked to a partner cell.

## Where next

- [Analyse cell 180's connections in Python](analyze-a-cell-network.md): every synapse and partner of cell 180 at
  once, without Viking.
- [Find a cell by its number](../how-to/find-a-cell.md): Go to Location ID (F12) and a cell's details without moving.
- [Structure types and links](../reference/structure-types-and-links.md): what parent, child and link mean, and how
  links are made.
- [Recognise structures in the tissue](../explanation/recognise-structures.md): what ribbons, synapses, gap junctions
  and adherens junctions look like in the electron micrograph, with and without their annotations.
- [Glossary](../reference/glossary.md): the terms used on this page.
- [Export annotations](../how-to/export-annotations.md): get cell 180's synapses and partners out of Viking as data.
- [From tissue to circuit](../explanation/tissue-to-circuit.md): how RC1 was built, from tissue block to volume.
- [Accounts and tokens](https://github.com/jamesra/connectomes-deploy/blob/main/guides/how-to/accounts-and-tokens.md): get an account, to trace cells yourself.
- [Trace a cell and its connections](../how-to/trace-a-cell-and-its-connections.md): with an account, place
  cells, follow them through the sections, and link their synapses and gap junctions.
- [Keyboard shortcuts](../reference/viking/client/shortcuts.md): every key Viking binds.

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
