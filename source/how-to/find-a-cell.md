---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21"
  - "viking-net48:Clients/Viking/Viking.UI.WPF/Forms/FindStructureNumberForm.xaml at 1a5191e21"
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureGoTo.cs
  - Viking-Net4.8:Clients/WebAnnotationWPFControls/Forms/GoToActionForm.xaml*
---

# Find a cell by its number

How to jump to a cell, or any other {term}`structure`, when you know its number, and to one {term}`location` when you
know the location's number.

Structure and location numbers belong to one volume: number 180 in RC1 is a different structure, or none, in another
volume. Open the right volume first ([Connect to a volume](connect-to-a-volume.md)).

## Go to a structure

1. Click once on the section near where you want to look. Viking goes to the structure's location nearest the last
   place you clicked, counting the distance across sections too. The **Enter Structure ID** box says so: "Goes to the
   structure's location nearest the point you last clicked on this section."
2. Press **F11**, or choose **Annotation → Go to Structure ID**. The **Enter Structure ID** box opens at the top right of
   the viewer.
3. Type the structure number, for example `180`. **Go** and **OK** become available once Viking finds that number in
   the volume.
4. Press Enter or click **Go** to jump there and keep the box open for the next number. Click **OK** to jump and close
   it. Hover over a button for the same hint: **OK** is "Go to this ID and close the window", **Go** is "Go to this ID
   and keep the window open for the next one (Enter)".

What you'll see (10 s, captioned, no sound):

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Find a cell movie: 180 is typed in the Enter Structure ID box and the view jumps to cell 180 in RC1. Text version below." poster="../_static/figures/viking-clips/find-a-cell-still.png">
  <source src="../_static/figures/viking-clips/find-a-cell.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/find-a-cell.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/find-a-cell.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: the view starts on a crowd of labelled cell bodies in another part of RC1. The **Enter Structure ID** box
opens at the top right and `180` is typed in. The view then jumps to cell 180 (labelled "C 180", type CBb6) and pans
right to its neighbour, cell 179.

## Go to a location

1. Press **F12**, or choose **Annotation → Go to Location ID**. The **Enter Location ID** box opens.
2. Type the location number and press Enter or click **Go** (the box stays open for the next number). Click **OK** to
   jump and close the box. Viking opens that location's section and centres on it.

What you'll see (7 s, captioned, no sound): the **Enter Location ID** box at the bottom right with `22544` typed in,
then the jump to that location.

```{raw} html
<video controls muted playsinline preload="none" width="800" style="width:100%;height:auto" aria-label="Go to a location movie: 22544 is typed in the Enter Location ID box and the view jumps to that location. Text version below." poster="../_static/figures/viking-clips/go-to-location-id-still.png">
  <source src="../_static/figures/viking-clips/go-to-location-id.webm" type="video/webm">
  <source src="../_static/figures/viking-clips/go-to-location-id.mp4" type="video/mp4">
  <track kind="captions" src="../_static/figures/viking-clips/go-to-location-id.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: the view starts on labelled cell bodies in another part of RC1, the box opens with `22544` typed in, and
the view jumps to section 185, close in on a ribbon synapse at the edge of cell 180, with cells 94622 and 6169 beside
it.

(find-a-cell-open-structure)=
## See a structure's details without moving

**Annotation → Open Structure** asks for a structure number and opens its properties window without moving the
view. If the number is not in this volume, Viking shows a **Structure not found** box that says "There is no structure #{number} in this volume" and to check that the right volume is open.

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
