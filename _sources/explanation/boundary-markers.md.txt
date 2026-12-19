---
page-kind: explanation
sources:
  - "James Anderson, review answer 2026-12-07 (boundary markers define layer transitions; the points are triangulated into a 3D mesh and depth comes from the distance between the two meshes; a special kind of annotation, for now known only by its StructureTypeID)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureType.sql (no column marks a type as a boundary marker)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UserSettings.xml (Ctrl+I Annotate IPL-INL Boundary, TypeID 224, Circle; Ctrl+Shift+I Annotate IPL-GCL Boundary, TypeID 235, Circle)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/PlaceStructureCommand.cs (a type without a parent type is saved at once)"
  - "connectomes-docs:media/scripts/ipl_depth.py (reads every Location of the two boundary types, whatever structure holds it; fits one smooth surface per border; leaves out and lists markers far from the others)"
  - "wired-em:src/sbfsem/analysis/boundary.py (TYPE_IDS INL 224, GCL 235: the boundary types are named by ID)"
  - "connectomes-docs:media/scripts/membrane_pits_and_ipl_borders_figures.py (the boundary-marker figure)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes 224, 233, 235: Notes, ParentID; Structures and Locations of those types; 2026-12-06)"
  - "Papers:31845339.pdf (Patterson et al. 2020, J Comp Neurol: INL-IPL boundary 0 %, IPL-GCL boundary 100 %; boundary surfaces fitted to the X, Y, Z of each marker type)"
  - "Papers:23042441.pdf (Lauritzen et al. 2013, J Comp Neurol, RC1: OFF cells stratify in the distal 40 % of the IPL, ON cells in the proximal 60 %)"
---

# Boundary markers

A boundary marker is a special kind of annotation: a point on the border between two tissue layers, placed so that
analyses can give every other annotation a depth between those layers.

Why it matters: in layered tissue, where a process or synapse lies between two layers tells cell classes and pathways
apart. In the retina's inner plexiform layer (IPL), for example, OFF cells stratify in the outer 40 % and ON cells in
the inner 60 % ([Lauritzen et al. 2013](https://doi.org/10.1002/cne.23244)). Sections are rarely cut exactly parallel
to the layers, and layers curve, so the section number is not a depth. The markers record where each layer border
really runs through the volume.

## How depth comes from the markers

1. Annotators mark points along one border, on many sections, and along the other border.
2. The points of each border are joined into a surface in 3D: Viking's approach triangulates them into a mesh.
3. An annotation's depth is read from where it lies between the two surfaces: 0 on the first, 1 on the second,
   below 0 or above 1 outside the layer.

Analyses differ in how they build the surface. This site's depth script fits a smooth surface through each set of
markers and measures along the section axis ([Place cells by depth in the retina](../how-to/place-cells-by-depth-in-the-retina.md));
[Patterson et al. 2020](https://doi.org/10.1002/cne.24840) did the same for RC1. Either way the surfaces are only as
good as the markers: where markers are missing the surface is extrapolated, and one misplaced marker bends it.

## How boundary markers differ from other annotations

| | Cell, synapse, organelle | Boundary marker |
| --- | --- | --- |
| Parent | A child structure has a parent, usually a cell ([Child structures](annotation-conventions.md#child-structures)) | None: Viking saves it as soon as it is placed |
| Links | Location links along a cell; structure links between partners ([Links](annotation-conventions.md#links)) | None |
| What the analysis reads | Each structure's shape and links | Every location of the type, whichever structure holds it, as one cloud of points |

Because the analysis reads every location of the type, it doesn't matter whether each marker is its own structure or
many markers are circles of one structure.

## Known only by the structure type ID

The annotation database has no field that says "this type is a boundary marker". For now, analyses know the boundary
types by their {term}`structure type` IDs, which each volume sets in its own type list. A script written for one
volume names that volume's IDs; check the type list before you run it on another volume
([Annotation conventions](annotation-conventions.md#structure-types-belong-to-the-volume)). Marking the kind in the
database's structure type table is planned.

## Example: RC1's IPL borders

RC1 has two boundary types: **INL-IPL Boundary** (224, note "Boundary between the Inner Nuclear Layer and the Inner
Plexiform Layer") and **IPL-GCL Boundary** (235, note "Marks transition from Inner Plexiform Layer to Ganglion Cell
Layer"). Both are circles with no parent type. In Viking's default keys they are **Ctrl+I** and **Ctrl+Shift+I**;
on RC1 the second key doesn't work ({ref}`RC1's keys <rc1-keys>`), so annotators pick the type in the **Structure
Types** tab ([Place a structure type that has no key](../how-to/place-a-structure-type-that-has-no-key.md)).

```{image} ../_static/figures/pits-and-borders/ipl-border-markers.jpg
:alt: Two low-magnification electron micrographs of whole RC1 sections with small yellow rings marking layer borders. Left, the inner plexiform layer as a band of fine-textured neuropil between rows of cell bodies, with rings along both edges of the band. Right, the ganglion cell layer with patches of neuropil, rings along the patch edges. Details in the text version below.
:target: ../_static/figures/pits-and-borders/ipl-border-markers.jpg
```

Text version: each section is about 200 micrometres across. Left, section 110: the band of neuropil runs across the middle, with rows of large round cell bodies of the inner nuclear layer above and below; the rings, INL-IPL Boundary markers, sit near where the cell bodies begin. Right, section 339: mostly smooth tissue with scattered large cell bodies, with patches of neuropil at the top right and bottom; the rings, IPL-GCL Boundary markers, sit along the edges of those patches.

Left: RC1 section 110 with its INL-IPL Boundary markers, where the inner nuclear layer's cell bodies meet the IPL's
neuropil. Right: section 339 with its IPL-GCL Boundary markers, where the neuropil ends and the ganglion cell layer
begins. The scale bar is 50 µm. RC1's markers sit a few to tens of micrometres apart along the border, on sections
about five to ten apart.

RC1 also has an older **Depth** type (233), placed in 2010 as columns of large circles. No current analysis reads it;
it is not a boundary marker in the sense of this page.

## Where to go next

- [Place cells by depth in the retina](../how-to/place-cells-by-depth-in-the-retina.md): measure depths from the
  markers, and read the fit, which lists markers that lie far from the surface the others make.
- [Measure a cell's stratification profile](../how-to/measure-a-cells-stratification-profile.md): a cell's depth
  profile, and how much of it lies far from any marker.
- [Hide and show structure types](../how-to/hide-and-show-structure-types.md): when the markers don't show.

## How the image was made

[`media/scripts/membrane_pits_and_ipl_borders_figures.py`](https://github.com/jamesra/connectomes-docs/blob/main/media/scripts/membrane_pits_and_ipl_borders_figures.py)
draws each whole section from RC1's public tiles in the registered volume's orientation, with Viking's **Auto**
contrast, and draws every marker of that section from its volume position. One map is fitted for the whole section,
so the picture may sit a few pixels off the rings.

Tissue images on this page: RC1 ([Anderson et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/)).
