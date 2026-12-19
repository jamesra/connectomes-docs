---
page-kind: explanation
sources:
  - "Papers:21311605 (Anderson et al. 2011, Mol Vis: RC1 is a 0.25 mm column, 16.5 TB, 2.18 nm per pixel; 'our first retinal connectome')"
---

# From tissue to circuit

How a block of retina becomes a traced circuit: what each tool does to the data, and why each step matters for
tracing neurons and their synapses.

```{mermaid}
flowchart TB
    accTitle: From tissue to circuit
    accDescr: A tissue block is cut into serial sections about 70 nm thick. Each section is imaged by TEM (SerialEM) as overlapping tiles at about 2 nm per pixel, or by light microscopy as CMP molecular marker images. Nornir builds one mosaic per section and registers the sections into a volume, annotators trace cells, synapses and gap junctions in Viking with SAM2 proposing outlines, and the circuit data are exported for analysis.
    T["Tissue block"] -->|"cut, ~70 nm"| S["Serial sections"]
    S -->|"TEM, SerialEM"| Tiles["Overlapping tiles<br/>~2 nm/pixel"]
    S -->|"light, CMP"| CMP["Molecular<br/>marker images"]
    Tiles --> M["Nornir: one mosaic<br/>per section"]
    CMP --> M
    M --> V["Nornir: register sections<br/>into a volume"]
    V --> A["Viking: trace cells,<br/>synapses, gap junctions<br/>(SAM2 proposes outlines)"]
    A --> C["Export: circuit data<br/>for analysis"]
```

## Why the steps exist

**Sections and tiles.** A {term}`synapse` or {term}`gap junction` is tens of nanometres across, so it is only visible
at electron microscope ({term}`TEM`) resolution, about 2 nm per pixel (2.18 nm on RC1). At that resolution one
{term}`section` of a 250 µm wide retinal sample needs many overlapping image {term}`tile`s, and one cell spans many
tiles and many sections.

**Molecular markers.** Some sections are labelled with antibodies against small molecules such as GABA and glycine,
and imaged with a light microscope ({term}`computational molecular phenotyping`, CMP). Cells can then be
classified by their molecular signature as well as by shape.

**Mosaics (Nornir).** Nornir places each section's tiles so that their overlaps agree, and blends them into one
{term}`mosaic`. A misplaced tile breaks a membrane or duplicates a structure, and a tracer could then follow a cell
into its neighbour.

**Section registration (Nornir).** Cutting and imaging stretch and fold each section differently. Nornir registers
({term}`registration`) each section to its neighbour ({term}`slice-to-slice transform`s, {term}`.stos` files), then maps every section into one
{term}`volume`.
A neurite is followed from section to section, so a registration error here becomes a wrong connection in the
circuit. That is why registration accuracy comes before speed.

**Tracing (Viking).** Annotators open the volume in Viking and mark each cell's outline section by section, plus the
synapses and gap junctions between cells. Several annotators work on the same volume at once through shared
{term}`annotation servers <annotation server>`. {term}`SAM2` segmentation proposes outlines to speed this up; a person accepts or corrects each
one.

**Export.** Annotations leave Viking in common formats ({term}`OData` queries, files) for morphology, network and
modelling analyses. An exported count is only as complete as the tracing behind it, so a count of synapses or
partners is a lower bound; see
[Statistics across cells and tracing bias](statistics-across-cells-and-tracing-bias.md).

## Scale

RC1, the lab's first retinal connectome, is a cylinder of rabbit retina about 250 µm across and 33 µm deep. Its images
total 16.5 TB at about 2 nm per pixel (Anderson et al. 2011,
[PMID 21311605](https://pubmed.ncbi.nlm.nih.gov/21311605/)). See [Example volumes](../reference/example-volumes.md) for the publications.

## Where to go next

If you came from [Start here: scientist](../start/scientist.md), go on to
[Your first Viking session: cell 180 in RC1](../tutorials/first-viking-session.md).

| Step | Documentation |
|---|---|
| Build a volume with Nornir | [Build a volume](../how-to/build-a-volume.md) |
| Theory of mosaicking and registration | [Alignment theory](alignment-theory.md) |
| Trace in Viking | [Your first Viking session](../tutorials/first-viking-session.md), [Draw outlines](../how-to/draw-outlines-pen-and-segmentation.md) |
| Export annotations | [Export annotations](../how-to/export-annotations.md) |
