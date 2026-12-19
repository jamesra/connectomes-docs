---
page-kind: explanation
sources:
  - "viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21"
  - "connectomes-docs:media/scripts/organelle_gallery.py"
  - "connectomes-docs:media/scripts/structure_gallery.py (labels, scale bar, JPEG size)"
  - "Viking-Net4.8:Clients/VolumeModel/CrushInfo.cs (AutoRange, AutoGamma: the default contrast of a crushed section)"
  - "Viking-Net4.8:Clients/VolumeModel/TileGridMappingBase.cs (tile file names X###_Y###)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Tileset per section, CodeHistogram; 2026-12-06)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Locations 665349, 1414692, 1465300, 1414173, 1478336; their structures, parents and sections; StructureTypes notes; 2026-12-06)"
---

# Recognise organelles in the tissue

What five organelle types look like in RC1's electron micrographs, and the circle an annotator draws on each. This
page goes with [Recognise structures in the tissue](recognise-structures.md), which shows the synapses and junctions;
how to place an organelle, which parent it takes and which keys start it are in
[Mark organelles and markers](../how-to/mark-organelles-and-markers.md).

Each example shows the same crop twice: **Tissue**, the micrograph alone, and **Marked**, with the circle as the
annotator stored it (its centre and radius from OData) drawn in yellow. Every crop has a 250 nm scale bar; the crops
are enlarged one and a half to three times over full resolution (2.176 nm per pixel), because these organelles are
only 70 to 450 nm across. On a phone the two images are stacked; select an image to open it at full size.

The crops come from the section's own image, before registration, so the same place appears rotated when Viking
opens it in the registered volume. To see it in Viking, press **F12** (**Go to Location ID**) and enter the location ID
given under each example. The contrast is Viking's default for the section.

An organelle is a child of the cell it lies in and carries no signal between cells. Marking it tells others what the
dark or round profile is, so it is not mistaken for a synapse, a vesicle cloud or a process cut across. A section is
70 nm thick, so a small organelle may show on one or two sections only; check the sections above and below.

## Multivesicular body

````{container} structure-pair

```{image} ../_static/figures/organelle-gallery/multivesicular-body-tissue.jpg
:alt: Electron micrograph, RC1 section 245, in a ganglion cell: a round body about 0.4 micrometres across, bounded by a single membrane and filled with small round vesicles, beside a long band of membranes.
:target: ../_static/figures/organelle-gallery/multivesicular-body-tissue.jpg
```

```{image} ../_static/figures/organelle-gallery/multivesicular-body-marked.jpg
:alt: The same view with the annotator's thin yellow circle for multivesicular body 45513 drawn round the body.
:target: ../_static/figures/organelle-gallery/multivesicular-body-marked.jpg
```
````

Multivesicular body 45513 in ganglion cell 606, section 245 (location 665349); it is marked on sections 243 to 247.
Look for one membrane round a body several hundred nanometres across, holding many small vesicles inside it. A
mitochondrion is also bounded by membrane, but shows folded inner membranes (cristae), not loose vesicles. The circle
encloses the whole body.

## Dense-core vesicle

````{container} structure-pair

```{image} ../_static/figures/organelle-gallery/dense-core-vesicle-tissue.jpg
:alt: Electron micrograph, RC1 section 238, in an AII amacrine cell process: one round vesicle about 130 nanometres across with a very dark core, larger than the clear vesicles near it.
:target: ../_static/figures/organelle-gallery/dense-core-vesicle-tissue.jpg
```

```{image} ../_static/figures/organelle-gallery/dense-core-vesicle-marked.jpg
:alt: The same view with the annotator's thin yellow circle for dense core vesicle 164992 drawn round the dark vesicle.
:target: ../_static/figures/organelle-gallery/dense-core-vesicle-marked.jpg
```
````

Dense core vesicle 164992 in AII amacrine cell 2610, section 238 (location 1414692); marked on sections 238 to 240.
Look for a single vesicle with a dark, solid core, larger than the clear synaptic vesicles around it. Clear vesicles
are pale inside and gather at release sites; a dense-core vesicle usually lies alone. Size the circle to the vesicle,
including its pale rim.

## Cilium

````{container} structure-pair

```{image} ../_static/figures/organelle-gallery/cilium-tissue.jpg
:alt: Electron micrograph, RC1 section 60, in an amacrine cell: a cilium cut across, a round profile about 250 nanometres across with a dark rim, sitting in a pale pocket of the cell.
:target: ../_static/figures/organelle-gallery/cilium-tissue.jpg
```

```{image} ../_static/figures/organelle-gallery/cilium-marked.jpg
:alt: The same view with the annotator's thin yellow circle for cilium 173157 drawn round the cross-section.
:target: ../_static/figures/organelle-gallery/cilium-marked.jpg
```
````

Cilium 173157 of amacrine cell 492, section 60 (location 1465300). Cut across, a cilium is a round profile about
250 nm wide with a ring of dark dots just inside its membrane (the microtubules), often in a pale pocket of the cell
membrane. It runs a long way: this one is marked on most sections from 52 to 98, about 3 µm. A process cut across is
usually larger and has no regular ring. Continue the cilium on each section where it shows, one circle per section.

## Caveola

````{container} structure-pair

```{image} ../_static/figures/organelle-gallery/caveola-tissue.jpg
:alt: Electron micrograph, RC1 section 137, in an AII amacrine cell: a small pale round pit, about 75 nanometres across, at the cell membrane where two processes meet.
:target: ../_static/figures/organelle-gallery/caveola-tissue.jpg
```

```{image} ../_static/figures/organelle-gallery/caveola-marked.jpg
:alt: The same view with the annotator's thin yellow circle for caveola 164868 drawn round the pit, in the centre of the view.
:target: ../_static/figures/organelle-gallery/caveola-marked.jpg
```
````

Caveola 164868 in AII amacrine cell 2610, section 137 (location 1414173). Look for a small, pale, round pit at or
just inside the cell membrane, a little larger than a synaptic vesicle, with a thin smooth rim and no dense coat. Caveolae are common in RC1's Müller glia ([Mark organelles and markers](../how-to/mark-organelles-and-markers.md)).

## Coated pit

````{container} structure-pair

```{image} ../_static/figures/organelle-gallery/coated-pit-tissue.jpg
:alt: Electron micrograph, RC1 section 280, at a Muller glial cell: a round pit about 130 nanometres across, joined to the membrane above it by a narrow neck, its rim darker than the membranes around it.
:target: ../_static/figures/organelle-gallery/coated-pit-tissue.jpg
```

```{image} ../_static/figures/organelle-gallery/coated-pit-marked.jpg
:alt: The same view with the annotator's thin yellow circle for coated pit 174723 drawn round the pit.
:target: ../_static/figures/organelle-gallery/coated-pit-marked.jpg
```
````

Coated pit 174723 of Müller cell 8894, section 280 (location 1478336). RC1's note for the type reads: "resemble
caveola in their size >50nm with a max diameter of 200nm. There is a small invagination of the neighboring cell and
a density around it that resembles that of clathrin." Tell it from a caveola by the darker, fuzzier rim (the coat).
Here the pit hangs from the membrane on a narrow neck.

## Find more examples

Each type's structures are listed in Viking's **Structure Types** tab
([List the structures of a type](../how-to/list-structures-by-type.md)), and the script in
[Mark organelles and markers](../how-to/mark-organelles-and-markers.md#check-a-volume) counts them in a volume.
Looking at several examples of a type, on adjacent sections, is the quickest way to learn it.

## How these images were made

[`media/scripts/organelle_gallery.py`](https://github.com/jamesra/connectomes-docs/blob/main/media/scripts/organelle_gallery.py)
reads each location from RC1's public OData service, fetches the full-resolution tiles around it from RC1's public
tile server, and cuts the crop in Viking's default contrast for that section. It only reads annotations. To make a
figure of your own in Viking, see [Make figures from a volume](../how-to/capture-images-and-frames.md).

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
