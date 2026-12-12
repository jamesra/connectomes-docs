---
page-kind: explanation
sources:
  - "connectomes-docs:media/scripts/structure_gallery.py"
  - "connectomes-docs:media/scripts/viking_clips/runner.py"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures, Locations, StructureLinks, StructureTypes; children of cell 180; 2026-12-06)"
  - "Viking-Net4.8:ab14ad1c (record mode, Release build)"
  - "Papers:32332119.pdf (Sigulinsky et al. 2020, J Neurosci: inhibitory AC input to ON CBC terminals; gap junction and adherens appearance; oblique gap junctions look like adherens)"
  - "Papers:21045860 (Matthews and Fuchs 2010, Nat Rev Neurosci: ribbon synapses encode graded signals with sustained release)"
---

# Recognise structures in the tissue

What each common {term}`structure type` in {term}`RC1` looks like in the electron micrograph, and what an annotator marks
in Viking. The type names are RC1's; another volume may name or split these structures differently
([Structure types belong to the volume](annotation-conventions.md#structure-types-belong-to-the-volume)). Each
example shows the same view twice: **Tissue**, with every overlay off, and **Annotated**, as Viking
draws it. On a phone the two images are stacked; select an image to open it at full size.

All examples are on or next to cell 180, the ON cone bipolar cell of
[Your first Viking session](../tutorials/first-viking-session.md). RC1 is rabbit retina in 70 nm sections at
2.176 nm per pixel ([Example volumes](../reference/example-volumes.md)). Most images are at downsample 1, so one
image pixel is 2.2 nm; the ribbon cluster is at downsample 0.7, and the conventional synapse at 1.25. Each tissue
image has a 250 nm scale bar; Viking draws its own on the annotated one. The type list
and which types are linked to which are in [Structure types and links](../reference/structure-types-and-links.md);
[Webvision](https://www.webvision.pitt.edu/) explains the retinal anatomy. Organelles (multivesicular bodies,
dense-core vesicles, cilia, caveolae, coated pits) are in [Recognise organelles in the tissue](recognise-organelles.md).

The section is a 70 nm slice, about thirty times the pixel size. A membrane cut straight across looks sharp and thin;
one cut at a slant looks grey and blurred. A synapse or junction is easiest to recognise where it is cut straight
across, so annotators check the sections above and below before deciding.

## Ribbon synapse

````{container} structure-pair

```{image} ../_static/figures/structure-gallery/ribbon-synapse-tissue.jpg
:alt: Electron micrograph, RC1 section 250: a bipolar cell axon terminal with a dark bar, the synaptic ribbon, standing at the membrane and ringed by small round vesicles; two smaller processes across the membrane below it, each with a dark thickening on its membrane.
:target: ../_static/figures/structure-gallery/ribbon-synapse-tissue.jpg
```

```{image} ../_static/figures/structure-gallery/ribbon-synapse-annotated.jpg
:alt: The same view with Viking's annotations: ribbon synapse R 6060 on cell 180 at the ribbon, and two postsynaptic densities (PSD) on the two processes below it, linked to the ribbon by thin lines.
:target: ../_static/figures/structure-gallery/ribbon-synapse-annotated.jpg
```
````

Ribbon synapse 6060 on cell 180, section 250 (location 466091). Look for the dark bar standing on the membrane with
small round vesicles tethered around it, and two partner processes across the cleft (a dyad). A
{term}`ribbon synapse` is the output of a bipolar cell or photoreceptor: it releases glutamate in graded amounts,
sustained for as long as the cell is depolarized (Matthews and Fuchs 2010,
[PMID 21045860](https://pubmed.ncbi.nlm.nih.gov/21045860/)), so each ribbon marks where cell 180 drives its partners, here ganglion cell 31024 and cell 90753.

## Postsynapse

````{container} structure-pair

```{image} ../_static/figures/structure-gallery/postsynapse-tissue.jpg
:alt: Electron micrograph, RC1 section 233: a long dark ribbon lies along the membrane of a bipolar cell terminal, ringed by vesicles; across the narrow cleft, the membrane of the process below is darker and thicker for the same length, and that process has no vesicle cloud at the contact.
:target: ../_static/figures/structure-gallery/postsynapse-tissue.jpg
```

```{image} ../_static/figures/structure-gallery/postsynapse-annotated.jpg
:alt: The same view with Viking's annotations: a green line on the ribbon (ribbon synapse R 6056 on cell 180) and a brown line just below it on the thickened membrane (postsynaptic density PSD 94659 on cell 94633).
:target: ../_static/figures/structure-gallery/postsynapse-annotated.jpg
```
````

Postsynapse (PSD) 94659 on cell 94633, section 233 (location 1059141), opposite ribbon synapse 6056 of cell 180.
Look across the cleft from the vesicles: the receiving membrane is darker and thicker, the postsynaptic density, and
the receiving side has no vesicle cloud. The PSD is the target of the {term}`structure link`, so it records which
cell receives the signal; a synapse without its PSD has no partner in the circuit.

## Conventional synapse

````{container} structure-pair

```{image} ../_static/figures/structure-gallery/conventional-synapse-tissue.jpg
:alt: Electron micrograph, RC1 section 232: a long membrane runs diagonally across the view between a bipolar cell terminal (upper left) and an amacrine cell process (lower right), with small round vesicles near it and no ribbon.
:target: ../_static/figures/structure-gallery/conventional-synapse-tissue.jpg
```

```{image} ../_static/figures/structure-gallery/conventional-synapse-annotated.jpg
:alt: The same view with Viking's annotations: conventional synapse CS 96012 on amacrine cell 96011, drawn as a long line along that membrane, and the postsynaptic density PSD 14153 on cell 180.
:target: ../_static/figures/structure-gallery/conventional-synapse-annotated.jpg
```
````

Conventional synapse 96012 on amacrine cell 96011, section 232 (location 1318029), onto PSD 14153 on cell 180.
Look for small round vesicles gathered at a stretch of dark membrane, with no ribbon on any nearby section. A
conventional synapse is harder to see than a ribbon synapse, so annotators confirm it on the sections above and
below; this one runs along about 1 µm of membrane and is marked on twelve sections (228 to 239). Amacrine cells make only
{term}`conventional synapse`s ([Lauritzen et al. 2013](https://doi.org/10.1002/cne.23244)); most are inhibitory, so
this is inhibitory input onto cell 180's axon terminal
([Sigulinsky et al. 2020](https://pubmed.ncbi.nlm.nih.gov/32332119/)).

## BC conventional synapse

````{container} structure-pair

```{image} ../_static/figures/structure-gallery/bc-conventional-synapse-tissue.jpg
:alt: Electron micrograph, RC1 section 292: a bipolar cell terminal full of small round vesicles, with no ribbon, meets a small process at a short stretch of dark, thickened membrane.
:target: ../_static/figures/structure-gallery/bc-conventional-synapse-tissue.jpg
```

```{image} ../_static/figures/structure-gallery/bc-conventional-synapse-annotated.jpg
:alt: The same view with Viking's annotations: a line along that contact for BC conventional synapse BCS 95352 on cell 180 (CBb6), and the postsynaptic density PSD 95353 on cell 95349 beside it.
:target: ../_static/figures/structure-gallery/bc-conventional-synapse-annotated.jpg
```
````

BC conventional synapse 95352 on cell 180, section 292 (location 1063995), onto PSD 95353 on cell 95349. It looks
like a conventional synapse, vesicles at a dark membrane with no ribbon, but the presynaptic cell is a bipolar cell.
RC1 marks it with a type of its own, which keeps a second kind of bipolar cell output apart from the ribbon synapses
([Lauritzen et al. 2013](https://doi.org/10.1002/cne.23244)). Check the sections above and below for a ribbon before
choosing such a type.

## Ribbon cluster

````{container} structure-pair

```{image} ../_static/figures/structure-gallery/ribbon-cluster-tissue.jpg
:alt: Electron micrograph, RC1 section 231 at higher magnification: inside a bipolar cell terminal, a dark, irregular clump of ribbon material lies among the vesicles, away from the membrane.
:target: ../_static/figures/structure-gallery/ribbon-cluster-tissue.jpg
```

```{image} ../_static/figures/structure-gallery/ribbon-cluster-annotated.jpg
:alt: The same view with Viking's annotations: an orange disc labelled RibCl 133046 on the clump, inside the disc of cell 180 (CBb6).
:target: ../_static/figures/structure-gallery/ribbon-cluster-annotated.jpg
```
````

Ribbon cluster 133046 in cell 180, section 231 (location 1318595). Look for dark ribbon material inside the
terminal, not standing on the membrane and with no partner across it. RC1's note for this type reads "Transport",
so it is presumably ribbon material in transport, not at a release site. It is not a synapse and has no link, so marking it keeps it
from being counted as one.

## Gap junction

````{container} structure-pair

```{image} ../_static/figures/structure-gallery/gap-junction-tissue.jpg
:alt: Electron micrograph, RC1 section 255: two neighbouring processes whose membranes merge for a short stretch into one dark band, darker than the membranes around them, with no visible space between the cells.
:target: ../_static/figures/structure-gallery/gap-junction-tissue.jpg
```

```{image} ../_static/figures/structure-gallery/gap-junction-annotated.jpg
:alt: The same view with Viking's annotations: gap junction G 16167 on cell 180 and G 16166 on cell 6169, an AII amacrine cell, drawn as a short bar along the contact.
:target: ../_static/figures/structure-gallery/gap-junction-annotated.jpg
```
````

Gap junction 16167 on cell 180 and 16166 on AII amacrine cell 6169, section 255 (location 299908). Look for a short
stretch where the two membranes merge into one thin, electron-dense band with no visible extracellular space between
the cells, and no vesicles gathered on either side. A {term}`gap junction` couples the two cells electrically, both
ways; AII amacrine cells pass rod signals into ON cone bipolar cells such as cell 180 this way. Cut at a slant, a gap
junction looks like an adherens junction, so it is confirmed only where it is cut straight across
([Sigulinsky et al. 2020](https://pubmed.ncbi.nlm.nih.gov/32332119/)).

## Adherens

````{container} structure-pair

```{image} ../_static/figures/structure-gallery/adherens-tissue.jpg
:alt: Electron micrograph, RC1 section 300: two processes joined by a short patch of feathery dense material on their membranes, with an even, dark extracellular gap between them and no vesicles gathered at it.
:target: ../_static/figures/structure-gallery/adherens-tissue.jpg
```

```{image} ../_static/figures/structure-gallery/adherens-annotated.jpg
:alt: The same view with Viking's annotations: adherens A 95288 on cell 180 and A 95289 on cell 6169, an AII amacrine cell, drawn as a short bar with blue ends along the contact.
:target: ../_static/figures/structure-gallery/adherens-annotated.jpg
```
````

Adherens 95288 on cell 180 and 95289 on cell 6169, section 300 (location 1063611). Look for feathery densities on
the membranes, of variable thickness and symmetry, with no vesicles, and an extracellular gap between them that is
wider, more uniform and darker than the space around the contact
([Sigulinsky et al. 2020](https://pubmed.ncbi.nlm.nih.gov/32332119/)). An adherens junction holds the two cells
together; it carries no signal. Marking it apart from synapses and gap junctions keeps such contacts out of the
signal paths in an exported network.

## How these images were made

[`media/scripts/structure_gallery.py`](https://github.com/jamesra/connectomes-docs/blob/main/media/scripts/structure_gallery.py)
opens each location in Viking's record mode, renders the view with overlays off and on, and adds the labels and,
on the tissue image, a scale bar. To make a figure of your own, see
[Make figures from a volume](../how-to/capture-images-and-frames.md).

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
