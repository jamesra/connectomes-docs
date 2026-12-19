---
page-kind: landing
---

# Connectomes: Nornir and Viking

```{raw} html
<img class="landing-hero-image" src="_static/figures/landing/banner.jpg" width="1367" height="812" alt="Top: an electron micrograph of retina in Viking, with traced cells filled in blue, orange and green and labelled with their structure numbers. Bottom: the same kind of traced cells as 3D reconstructions on black, a green neuron with coloured synapse markers and a dense network of cyan processes.">
<p class="landing-lead">Map neural circuits in serial-section electron microscopy volumes of retina and other nervous tissue.</p>
<p class="landing-actions">
  <a class="download-button" href="https://websvc.codepharm.net/Software/Viking/Viking-win-Setup.exe">Download Viking for Windows</a>
  <a class="landing-secondary-button" href="tutorials/first-viking-session.html">Your first Viking session</a>
</p>
```

## Start here

::::{container} landing-roles

:::{container} landing-role
[Scientist](start/scientist.md)

Start here if you want traced cells, their shapes or their connections for an analysis.
:::

:::{container} landing-role
[Annotator](start/annotator.md)

Start here if you trace cells, synapses and gap junctions in Viking.
:::

:::{container} landing-role
[Operator](start/operator.md)

Start here if you build volumes with Nornir or run the servers that publish them.
:::

:::{container} landing-role
[Developer](start/developer.md)

Start here if you change the code of Nornir, Viking or this site.
:::

::::

::::{container} landing-more
New to the field: [From tissue to circuit](explanation/tissue-to-circuit.md) explains how tissue becomes a traced
circuit, and the [Glossary](reference/glossary.md) defines every term.
::::

## What the tools do

::::{container} landing-cards

:::{container} landing-card
```{image} _static/figures/landing/nornir-section.jpg
:alt: One whole section of RC1 seen in Viking at low magnification, a disc of gray tissue about 250 µm across, assembled from many microscope tiles into one seamless image. Its stepped rim shows where the tiles end.
```
[Nornir](explanation/nornir-tem-pipeline.md)

Aligns microscope {term}`tiles <tile>` into a registered {term}`volume`.
:::

:::{container} landing-card
```{image} _static/figures/viking-clips/find-a-cell-still.png
:alt: Viking showing two traced cells in RC1, cells 180 and 179, filled in purple and blue and labelled with their numbers over the electron micrograph.
```
[Viking](explanation/viking.md)

Trace cells, {term}`synapses <synapse>` and {term}`gap junctions <gap junction>`.
:::

:::{container} landing-card
```{image} _static/figures/landing/network.jpg
:alt: A network graph exported from Viking on black, thousands of cyan, yellow and red edges branching from a dense centre.
```
[Results](tutorials/analyze-a-cell-network.md)

Export and analyse circuits.
:::

::::

::::{container} landing-more
Code reference: [Nornir code reference](https://nornir.github.io/) ·
[Viking reference](reference/viking/index.md) ·
[What lives where](reference/what-lives-where.md) (which site has a topic)
::::

## Follow one cell from volume to analysis

```{raw} html
<video class="landing-video" controls muted playsinline preload="none" width="960" height="624" aria-label="Follow one cell movie: RC1 cell 410, an AII amacrine cell, from the assembled section to its traced outline, a segmentation proposal and its partner cells. Text version below." poster="_static/figures/intro/intro-still.jpg">
  <source src="_static/figures/intro/intro.webm" type="video/webm">
  <source src="_static/figures/intro/intro.mp4" type="video/mp4">
  <track kind="captions" src="_static/figures/intro/intro.vtt" srclang="en" label="English">
  Your browser cannot play this movie. It is described below.
</video>
```

RC1 cell 410, an {term}`AII amacrine cell`, in four steps. Trace one yourself in
[Your first Viking session](tutorials/first-viking-session.md).

Text version (40 s, captions in the picture, no sound): a whole RC1 {term}`section` assembled by Nornir, then a zoom onto the
cell body of cell 410. Its traced outline steps through sections, then its dendrite is shown beside a rod bipolar cell
it receives synapses from. The segmentation model ({term}`SAM2`) proposes the outline of the cell body from one brush mark. Last, its
partner cells are grouped by class (rod bipolar, AII amacrine, ON and OFF cone bipolar, other amacrine) with their
{term}`synapse` and {term}`gap junction` counts.

## Data and papers

- **{term}`RC1`**, rabbit retina, {term}`serial-section TEM` with computational molecular phenotyping ({term}`CMP`), is open
  to anyone in Viking.
  [Example volumes](reference/example-volumes.md) lists the volumes the documentation uses.
- Anderson JR et al. (2009) A computational framework for ultrastructural mapping of neural circuitry.
  *PLoS Biology* 7(3): e1000074. [doi:10.1371/journal.pbio.1000074](https://doi.org/10.1371/journal.pbio.1000074)
- Anderson JR et al. (2011) Exploring the retinal connectome. *Molecular Vision* 17: 355&#8209;379.
  [PMID 21311605](https://pubmed.ncbi.nlm.nih.gov/21311605/)
- [Marc lab](http://marclab.org/): the retina lab that made RC1.
- [Jones lab](https://bwjoneslab.com/): Bryan William Jones has carried the Marc lab's work forward since Robert Marc
  retired.

Topics move onto this site one at a time. Until a topic moves, its page stays on the Nornir or Viking site, and
[What lives where](reference/what-lives-where.md) says which.

```{raw} html
<img class="landing-footer-strip" src="_static/figures/landing/footer.jpg" width="1367" height="400" alt="3D reconstructions of traced retinal neurons on black: a green neuron studded with coloured synapse markers and a dense network of cyan processes.">
```

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).

```{toctree}
:hidden:

tutorials/index
start/index
how-to/index
explanation/index
reference/index
```
