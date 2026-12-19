---
page-kind: explanation
sources:
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Structure.sql"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/LocationLink.sql"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureLink.sql"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureType.sql"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureSpatialCache.sql"
  - "Viking:Servers/AnnotationDatabase/dbo/Functions/ufnStructureArea.sql"
  - "Viking:Servers/AnnotationDatabase/dbo/Functions/ufnStructureVolume.sql"
  - "Viking:Servers/AnnotationDatabase/dbo/Functions/ufnShapeDistance3D.sql"
  - "Viking:AnnotationInterfaces/LocationType.cs"
  - "Viking:.cursor/rules/annotation-volume-geometry.mdc"
  - "Viking:.cursor/rules/circle-mapping-scale.mdc"
  - "Viking:.cursor/skills/mosaic-annotation-remap/SKILL.md"
  - "Viking:Clients/VikingAU/Program.cs (update-positions)"
  - "Viking:Documentation/source/methods/viking-methods-paper.md (draft; pointer only)"
  - "Viking:Documentation/source/methods/spatial-columns-factsheet.md (draft; pointer only)"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Objects/LocationObj.cs"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Objects/StructureLinkObj.cs"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/VolumePositionUpdateJob.cs"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(), Structures(180), Structures(844), Locations, LocationLinks, StructureLinks, StructureSpatialCaches; 2026-12-05)"
  - "Papers:19855814.pdf (Anderson et al. 2009, PLoS Biology)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Molecular Vision: point and radius of the largest circle that fits inside a cell)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/View/LocationLinkView.cs (IsValidLocationLinkTarget: same structure, different section)"
  - "RC1 OData:StructureLinks 95289 -> 95288 (adherens, Bidirectional true; 2026-12-06)"
---

# How annotations are stored

What the records in an exported Viking annotation database mean, so you can measure cells and connections from them
correctly. The field-by-field tables are in [Annotation records](../reference/annotation-records.md). To get the
data out, see [Export annotations](../how-to/export-annotations.md).

Viking stores four kinds of record: {term}`structure`s (a cell, a synapse), {term}`location`s (where a structure is
on one section), {term}`location link`s (the same structure continued on another section) and
{term}`structure link`s (a connection between two structures). The examples are real RC1 records: cell 180 (a CBb6
bipolar cell) and its ribbon synapse 844.

Cell 180 is a structure with a circle location on each section, joined by location links. Ribbon synapse 844 is
its child structure:

```{mermaid}
flowchart TB
    accTitle: A cell, its locations and its child structure
    accDescr: Cell 180 is a structure with a circle location on each of sections 1 to 3, joined by location links. It is the parent of ribbon synapse 844, a child structure.
    C["Cell 180<br/>structure"] --> L1["Circle<br/>section 1"]
    L1 ---|"location link"| L2["Circle<br/>section 2"]
    L2 ---|"location link"| L3["Circle<br/>section 3"]
    C -->|"parent of"| R["Ribbon Synapse 844<br/>child structure"]
```

The synapse has locations of its own, and a structure link from it to the postsynapse on the partner cell:

```{mermaid}
flowchart TB
    accTitle: A synapse's locations and its structure link
    accDescr: Ribbon synapse 844 has line locations on sections 184 and 185, joined by a location link, and a structure link runs from the synapse to postsynapse 95383 on cell 95382.
    R["Ribbon Synapse 844<br/>child of cell 180"] --> R1["Line<br/>section 184"]
    R1 ---|"location link"| R2["Line<br/>section 185"]
    R ==>|"structure link<br/>source to target"| P["Postsynapse 95383<br/>child of cell 95382"]
```

## Structures

A structure is one biological object: a cell, a synapse, a gap junction, an organelle. Its `ParentID` says what it
belongs to: a synapse's parent is the cell it sits on, and a cell has none. A structure has no position of its own.
Its shape is the set of its locations. Fields: [Structures](../reference/annotation-records.md#records-structures).

## Locations

A location is one shape on one {term}`section` that marks where a structure is: a point, a circle, a line with a
width, or an outline. For a cell process the usual mark is a circle, the largest circle that fits inside the process
on that section (Anderson et al. 2011, *Mol Vis*). The shape is stored in the section's own coordinates, and a copy
in volume coordinates is kept beside it (see [Mosaic space and volume space](#mosaic-space-and-volume-space)). Fields
and shape codes: [Locations](../reference/annotation-records.md#records-locations).

## Location links

A location link joins two locations of the same structure on different sections and says the process continues
across the cut. It has no direction. Viking links only two locations of the same structure on different sections;
the database itself checks only that the two locations differ, so data written by other tools may break the rule.

Location 6735 (section 2) is linked to 6747 (section 1) and 5520 (section 3). A location with three or more links is
a branch point. A location with fewer than two links and none of the end marks (`Terminal`, `OffEdge`,
`Untraceable`, `Varicosity Cap`) is an end nobody has confirmed: the tracing may be unfinished there.

Links usually join adjacent sections, but not always: where a section is missing or was not traced, the link skips
it. Cell 180 has links from section 4 to 7 and from 7 to 9.

The locations of a structure and its location links form its skeleton, a graph with locations as nodes.

## Structure links

A structure link joins two different structures, the two halves of a contact. Each record has a source and a target
and a `Bidirectional` flag. Which kinds of link are directed and which are not is in
[Annotation conventions](annotation-conventions.md#links); how the records look:

- **One-way (`Bidirectional` false):** source is the presynaptic structure, target the postsynaptic one. Synapse 844
  (Ribbon Synapse, parent cell 180) links to 95383 (Postsynapse, parent cell 95382): cell 180 is presynaptic to
  cell 95382.
- **Two-way (`Bidirectional` true):** source and target carry no meaning. Adherens 95289 (cell 6169) links to 95288
  (cell 180) this way.

Structure links join the child structures, not the cells. To get the cell-to-cell circuit, follow each end's
`ParentID` to its cell ([child structures](annotation-conventions.md#child-structures)). Fields:
[Structure links](../reference/annotation-records.md#records-structure-links). Which types annotators link, and in
which direction, is listed in [Structure types and links](../reference/structure-types-and-links.md).

(types-and-tags)=
## Types and tags

Each structure has a `TypeID`. The list of {term}`structure type`s is stored per volume, and its meaning comes from
the volume ([Structure types belong to the volume](annotation-conventions.md#structure-types-belong-to-the-volume)).
A type's `ParentID` names the type its structures normally belong to. Fields:
[Structure types](../reference/annotation-records.md#records-structure-types); the RC1 list is in
[Structure types and links](../reference/structure-types-and-links.md).

Tags on structures, locations and structure links are XML attribute lists (`<Attrib Name="..." Value="..." />`).
They hold whatever the project annotating the volume chose to record, such as cell 180's `Soma = 1.0` (its soma is traced) or a reviewer's initials with
the value `DONE`.

(mosaic-space-and-volume-space)=
## Mosaic space and volume space

Each section has its own coordinate system, its mosaic space: full-resolution pixels of that section's assembled
{term}`mosaic`. Volume space is one coordinate system for all sections, in which they line up. The
{term}`slice-to-volume transform` of each section maps one to the other (see
[Alignment theory](alignment-theory.md)).

Annotations are stored in mosaic space. `MosaicShape` and its `X`, `Y`, `Radius` and `Width` are the record. The
volume fields (`VolumeShape`, `VolumeX`, `VolumeY`) are a cache: the mosaic shape mapped through the volume's
default slice-to-volume transform. Viking maps every edit back to mosaic space before saving and writes the cache
with each save. When a section's registration improves, the annotations move with the tissue: an operator refreshes the cache (Viking's **Update Volume Positions**, or VikingAU
`update-positions`), and the mosaic shapes stay as drawn. Anderson et al. (2009) gave this reason for storing in
section space: the transforms can be updated without losing annotations.

A circle's radius changes across the transform, because the registration stretches each section a little. Viking
maps the centre and four rim points (east, north, west, south) and scales the radius by the mean stretch of the
four. Location 6735 has radius 1197.16 px in mosaic space and 1210.10 px in volume space, about 1 % larger.

## What this means for measurement

**Units.** X and Y are pixels; Z is a section number. The volume's scale is at
`https://websvc.codepharm.net/<volume>/OData/Scale()`. On RC1 it gives 2.176 nm per pixel in X and Y and 70 nm per
section in Z (the papers round the pixel size to 2.18 nm).

**Positions across sections: use volume space.** Mosaic coordinates of two sections are not comparable. The two
locations of synapse 844 are 3,237 px (7 µm) apart in mosaic X but 80 px (0.17 µm) apart in volume X. Cell 180's
locations 6747 (section 1) and 6735 (section 2) are 4,798 px apart in mosaic space and 124 px apart in volume space.

**Length along location links.** For each link, take the two volume centres and the section difference:

```text
d = sqrt( ((VolumeX_A - VolumeX_B)^2 + (VolumeY_A - VolumeY_B)^2) * xy^2  +  ((Z_A - Z_B) * z)^2 )
```

with `xy` = 2.176 nm and `z` = 70 nm on RC1. From 6747 to 6735: 124.0 px is 269.8 nm in the plane, plus 70 nm in
depth, so 278.8 nm. Sum `d` over a path for a process length. Use the real section difference: it is more than 1
where a link skips sections. For lines `X`, `Y` are 0, but `VolumeX`, `VolumeY` hold the centre of the line's
bounding box, so the formula still works.

**Circles are not cross-sections.** A circle is the largest circle that fits in the process (Anderson et al. 2011,
*Mol Vis*).
Its radius estimates the process's thickness; πr² underestimates its cross-sectional area. Radii are in mosaic
pixels; for volume-space work take the radius from `VolumeShape`.

**Synapse and cell sizes.** `StructureSpatialCaches` holds one precomputed row per structure: its section range,
`Area` and `Volume`, computed from the mosaic shapes. For a synapse drawn as a line on each section, `Area` is the
synapse's area; for a cell drawn with circles it is the summed circle circumferences, not the membrane area. On a
database without DBVersion 105, `Volume` needs a unit correction; see
[Structure sizes](../reference/annotation-records.md#structure-cache).

**After a re-registration.** The volume fields follow the registration only after the cache is refreshed. The mosaic
shapes do not change.
