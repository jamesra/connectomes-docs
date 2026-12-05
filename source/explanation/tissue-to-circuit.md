---
page-kind: explanation
---

# From tissue to circuit

How a block of retina becomes a traced circuit: what each tool does to the data, and why each step matters for
tracing neurons and their synapses.

```{mermaid}
flowchart TB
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

**Sections and tiles.** A synapse or gap junction is tens of nanometres across, so it is only visible at electron
microscope resolution, about 2 nm per pixel (2.18 nm on RC1). At that resolution one section of a 250 µm wide
retinal sample needs many overlapping image tiles, and one cell spans many tiles and many sections.

**Molecular markers.** Some sections are imaged with a light microscope after small-molecule probes
(computational molecular phenotyping, CMP). Cells can then be classified by their molecular signature as well as by
shape.

**Mosaics (Nornir).** Nornir places each section's tiles so that their overlaps agree, and blends them into one
mosaic. A misplaced tile breaks a membrane or duplicates a structure, and a tracer could then follow a cell into
its neighbour.

**Section registration (Nornir).** Cutting and imaging stretch and fold each section differently. Nornir registers
each section to its neighbour (slice-to-slice transforms, `.stos` files), then maps every section into one volume.
A neurite is followed from section to section, so a registration error here becomes a wrong connection in the
circuit. That is why registration accuracy comes before speed.

**Tracing (Viking).** Annotators open the volume in Viking and mark each cell's outline section by section, plus the
synapses and gap junctions between cells. Several annotators work on the same volume at once through shared
annotation servers. SAM2 segmentation proposes outlines to speed this up; a person accepts or corrects each one.

**Export.** Annotations leave Viking in common formats (OData queries, files) for morphology, network and modelling
analyses.

## Scale

RC1, the first retinal connectome, is a cylinder of rabbit retina about 250 µm across and 33 µm deep. Its images
total 16.5 TB at about 2 nm per pixel. See [Example volumes](../reference/example-volumes.md) for the publications.

## Where to go next

| Step | Documentation |
|---|---|
| Build a volume with Nornir | [Build a volume](https://nornir.github.io/guides/build_volume.html) |
| Theory of mosaicking and registration | [Alignment theory](https://nornir.github.io/overview_alignment_theory.html) |
| Trace in Viking | [Viking usage](https://github.com/jamesra/Viking/blob/dev/Documentation/source/Client/useage.rst) |
| Export annotations | [Export through OData](https://github.com/jamesra/Viking/blob/dev/Documentation/source/export/odata.rst) |
