---
page-kind: landing
---

# Connectomes: Nornir and Viking

```{raw} html
<img class="landing-hero-image" src="_static/figures/landing/banner.jpg" width="1367" height="812" alt="Top: an electron micrograph of retina in Viking, with traced cells filled in blue, orange and green and labelled with their structure numbers. Bottom: the same kind of traced cells as 3D reconstructions on black, a green neuron with coloured synapse markers and a dense network of cyan processes.">
<p class="landing-lead">Map neural circuits in serial-section electron microscopy volumes of retina and other nervous tissue.</p>
<p class="landing-actions">
  <a class="download-button" href="https://websvc.codepharm.net/Software/Viking/Viking-win-Setup.exe">Download Viking for Windows</a>
  <a class="landing-secondary-button" href="tutorials/first-viking-session.html">Start the tutorial</a>
</p>
```

## What the tools do

::::{container} landing-cards

:::{container} landing-card
```{image} _static/figures/landing/nornir-section.jpg
:alt: One whole section of RC1 seen in Viking at low magnification, a disc of gray tissue about 250 µm across, assembled from many microscope tiles into one seamless image. Its stepped rim shows where the tiles end.
```
[Nornir](explanation/nornir-tem-pipeline.md)

Aligns microscope tiles into a registered volume.
:::

:::{container} landing-card
```{image} _static/figures/viking-clips/find-a-cell-still.png
:alt: Viking showing two traced cells in RC1, cells 180 and 179, filled in purple and blue and labelled with their numbers over the electron micrograph.
```
[Viking](start/annotator.md)

Trace cells, synapses and gap junctions.
:::

:::{container} landing-card
```{image} _static/figures/landing/network.jpg
:alt: A network graph exported from Viking on black, thousands of cyan, yellow and red edges branching from a dense centre.
```
[Results](start/scientist.md)

Export and analyse circuits.
:::

::::

## Start here

::::{container} landing-roles

:::{container} landing-role
[Scientist](start/scientist.md)

Use volumes and traced cells to answer questions.
:::

:::{container} landing-role
[Annotator](start/annotator.md)

Trace cells and their connections.
:::

:::{container} landing-role
[Operator](start/operator.md)

Build volumes and run the servers.
:::

:::{container} landing-role
[Developer](start/developer.md)

Change the tools.
:::

::::

::::{container} landing-more
More: [From tissue to circuit](explanation/tissue-to-circuit.md) ·
[Nornir documentation](https://nornir.github.io/) ·
[Viking documentation](reference/viking/index.md) ·
[What lives where](reference/what-lives-where.md)
::::

## See Viking open a volume

```{raw} html
<video class="landing-video" controls muted playsinline preload="none" width="800" poster="_static/figures/landing/open-rc1-poster.jpg">
  <source src="_static/figures/viking-clips/open-rc1.webm" type="video/webm">
  <source src="_static/figures/viking-clips/open-rc1.mp4" type="video/mp4">
  <track kind="captions" src="_static/figures/viking-clips/open-rc1.vtt" srclang="en" label="English" default>
  Your browser cannot play this movie. It is described below.
</video>
```

Text version: Viking opens the RC1 volume on a field of cell bodies, each traced cell filled with a colour and
labelled with its structure number, then zooms in on cell 180 until the membranes around it are visible (10 s,
captioned, no sound).

Try it yourself: [Your first Viking session](tutorials/first-viking-session.md).

## Data and papers

- **RC1**, rabbit retina, serial-section TEM with computational molecular phenotyping, is open to anyone in Viking.
  [Example volumes](reference/example-volumes.md) lists the volumes the documentation uses.
- Anderson JR et al. (2009) A computational framework for ultrastructural mapping of neural circuitry.
  *PLoS Biology* 7(3): e1000074. [doi:10.1371/journal.pbio.1000074](https://doi.org/10.1371/journal.pbio.1000074)
- Anderson JR et al. (2011) Exploring the retinal connectome. *Molecular Vision* 17: 355-379.
  [PMID 21311605](https://pubmed.ncbi.nlm.nih.gov/21311605/)
- [Marc lab](http://marclab.org/): the retina lab that made RC1.

Topics move onto this site one at a time. Until a topic moves, its page stays on the Nornir or Viking site, and
[What lives where](reference/what-lives-where.md) says which.

```{raw} html
<img class="landing-footer-strip" src="_static/figures/landing/footer.jpg" width="1367" height="400" alt="3D reconstructions of traced retinal neurons on black: a green neuron studded with coloured synapse markers and a dense network of cyan processes.">
```

```{toctree}
:hidden:

tutorials/index
start/index
how-to/index
explanation/index
reference/index
```
