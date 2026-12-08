---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21"
  - "connectomes-docs:media/scripts/small_structure_figures.py (the figures: volume-oriented views fitted from OData circles, Viking's Auto contrast, two Ctrl+Shift+Plus steps)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (StepNSections; AdjustCrushContrast: x 2^0.25 per press; CrushDisplayWindowFor: white = black + (white - black) / CrushContrast)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/State.cs (CrushContrast 1, MinCrushContrast 0.25, MaxCrushContrast 16)"
  - "Viking-Net4.8:Clients/Viking/NGVV/Util/SectionStepper.cs (Plus and Minus skip section numbers the volume lacks)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (annotations of the adjacent sections are drawn with the section's own)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Shift+Q Toggle Questionable Tag, a location tag)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structure 164992, Locations 1414692-1414694; circles near them on sections 236-241; 2026-12-06)"
---

# Judge a small structure: zoom, contrast and adjacent sections

How to decide what a small dark or round profile is before you mark it: zoom in past your tracing zoom, change the
contrast, and step through the sections above and below.

Why it matters: a vesicle, a pit or a small synapse is often 50 to 200 nm across, so it shows on one to three
70 nm sections. On one section a dense-core vesicle, a cut-across process and a fold of membrane can look alike. A
wrong call puts an organelle, or a connection, into the cell that the tissue doesn't hold, and every export and
analysis built on the cell carries it. What each type looks like is in
[Recognise organelles in the tissue](../explanation/recognise-organelles.md) and
[Recognise structures in the tissue](../explanation/recognise-structures.md); this page is the routine for checking
one profile.

The example below is dense core vesicle 164992 in AII amacrine cell 2610 on RC1. To open it in Viking, press **F12**
(**Go to Location ID**) and enter `1414692`. The images are drawn in the registered volume's orientation, as Viking shows
them; each has a scale bar.

Every step changes only what your screen shows. Images on the server and annotations stay as they are.

## 1. Zoom in

````{container} structure-pair

```{image} ../_static/figures/small-structure/zoom-out.jpg
:alt: Electron micrograph, RC1 section 238, zoomed out: neurites and their membranes over about 6 micrometres; a small yellow square in the middle marks the area of the zoomed-in view; inside it the vesicle is only a dark dot.
:target: ../_static/figures/small-structure/zoom-out.jpg
```

```{image} ../_static/figures/small-structure/zoom-in.jpg
:alt: The same place zoomed in about ten times: a round vesicle about 130 nanometres across with a dark core sits in the middle, larger than the pale vesicles near it.
:target: ../_static/figures/small-structure/zoom-in.jpg
```
````

1. Point at the profile and roll the mouse wheel away from you. The view zooms round the pointer.
2. Zoom until the membranes near the profile are several screen pixels thick, about the right-hand image. At the
   left-hand zoom the vesicle is a dark dot; zoomed in, its round outline, its pale rim and its dark core show, and
   so does its size against the clear vesicles round it.
3. Hold **Space** while you look, so the annotations don't cover the profile. They come back when you let go.

Past full resolution (2.18 nm per pixel on RC1) the image only gets larger, not sharper. The right-hand image is
about 2.5 times full resolution.

## 2. Change the contrast

````{container} structure-pair

```{image} ../_static/figures/small-structure/contrast-default.jpg
:alt: Zoomed-in electron micrograph at Viking's default contrast: the dense-core vesicle in the middle and the membranes around it.
:target: ../_static/figures/small-structure/contrast-default.jpg
```

```{image} ../_static/figures/small-structure/contrast-brighter.jpg
:alt: The same view two steps brighter: the cytoplasm turns paler, so the membranes and the vesicle's grey rim stand out more; the black core looks the same.
:target: ../_static/figures/small-structure/contrast-brighter.jpg
```
````

1. Press **Ctrl+Shift+=** to brighten, one step at a time; **Ctrl+Shift+Minus** darkens. The right-hand image is
   two steps brighter.
2. Look at the grey parts: the rim of a vesicle or pit, the coat of a coated pit, a thin membrane against the
   cytoplasm. Brightening turns the cytoplasm paler, so grey edges stand out. A part that is already black (the core
   here) does not change.
3. Press **Ctrl+Shift+0** to go back to normal before you trace on.

Each step brightens by about a fifth. The keys work only on quantized sections (the `TEM.Quantized` channel on RC1)
and last until Viking closes. To fix one section that is darker or lighter than its neighbours, use **Section →
Contrast...** instead; both are in
[Change channels and contrast while tracing](change-channels-and-contrast-while-tracing.md).

## 3. Step through the adjacent sections

```{image} ../_static/figures/small-structure/adjacent-sections.jpg
:alt: Six electron micrographs of the same place on RC1 sections 236 to 241, in two rows of three, yellow ticks pointing at the centre. The dark-cored vesicle shows at the centre on sections 238, 239 and 240, labelled circled; on 236, 237 and 241 the centre holds membranes and cytoplasm but no dark-cored vesicle.
:target: ../_static/figures/small-structure/adjacent-sections.jpg
```

1. Keep the pointer on the profile and press **=** to step up one section, **Minus** to step down. The view
   stays on the same place in the volume.
2. Step two or three sections each way, and back. Watch the profile appear, grow, shrink and disappear.
3. Hold **Space** on each section: Viking draws the annotations of the adjacent sections with the section's own,
   and they can hide what is under them.

What the steps tell you:

| On the adjacent sections the profile | It is likely | Example |
|---|---|---|
| Shows on one to three sections, round on each, then is gone | A vesicle, pit or other small organelle | The dense-core vesicle above: on 238, 239 and 240 only |
| Keeps going, moving a little each section | A process or a tube cut across | A thin neurite; a cilium, which runs for dozens of sections |
| Opens onto the cell membrane on one section, closed on the next | A pit at the membrane (caveola, coated pit) | [Recognise organelles in the tissue](../explanation/recognise-organelles.md) |
| Is a dark band along a membrane for several sections, with vesicles behind it | A synapse | [Trace a synapse that spans several sections](trace-a-synapse-that-spans-several-sections.md) |

**Plus** and **Minus** skip section numbers the volume doesn't have, so check which section you are on.
When a neighbour is damaged or missing, judge from the next good one
([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)).

## 4. Mark it, or say you're unsure

1. Mark the structure on each section where it shows, one annotation per section, linked as
   [Mark organelles and markers](mark-organelles-and-markers.md) describes. For the vesicle above that is three
   circles, on 238, 239 and 240.
2. If you still can't tell, mark your best guess and press **Shift+Q** over it (the Questionable tag on that
   location), and write what you saw in a note, so a reviewer looks again
   ([Label, tag and add notes](label-tag-and-note-a-structure.md)).

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| The profile moves off the pointer when you step sections | Sections are registered to each other only as well as the volume's transform; a small offset is normal | Follow the profile with the pointer; if the whole view jumps, see [Check a registration with the mesh views](check-a-registration-with-the-mesh-views.md) |
| The image is soft when zoomed in | You are past full resolution, or the full-resolution tiles are still loading | Wait a moment; zoom out until the image is sharp, then judge from the shape |
| **Ctrl+Shift+=** changes nothing | The section's image is not quantized, or a molecular channel is on screen | [Change channels and contrast while tracing](change-channels-and-contrast-while-tracing.md) |
| **=** jumps two sections | The volume has no section with the number between | Normal; see step 3 |

## How these images were made

[`media/scripts/small_structure_figures.py`](https://github.com/jamesra/connectomes-docs/blob/main/media/scripts/small_structure_figures.py)
reads the vesicle's circles and the circles near it on each section from RC1's public OData service, fits each
section's map from volume to section coordinates from them, and samples the section's tiles from RC1's public tile
server in Viking's default contrast. It only reads annotations. To make a figure of your own in Viking, see
[Make figures from a volume](capture-images-and-frames.md).

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
