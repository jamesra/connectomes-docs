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
  - "Papers:21311605.pdf (Anderson et al. 2011, Molecular Vision)"
---

# How annotations are stored

What the records in an exported Viking annotation database mean, so you can measure cells and connections from them
correctly. To get the data out, see [Export annotations](../how-to/export-annotations.md).

Viking stores four kinds of record: {term}`structure`s (a cell, a synapse), {term}`location`s (where a structure is
on one section), {term}`location link`s (the same structure continued on another section) and
{term}`structure link`s (a connection between two structures). The examples are real RC1 records: cell 180 (a CBb6
bipolar cell) and its ribbon synapse 844.

```{mermaid}
flowchart TB
    C["Cell 180<br/>structure"] --> L1["Circle<br/>section 1"]
    L1 ---|"location link"| L2["Circle<br/>section 2"]
    L2 ---|"location link"| L3["Circle<br/>section 3"]
    C -->|"parent of"| R["Ribbon Synapse 844<br/>child structure"]
    R --> R1["Line<br/>section 184"]
    R1 ---|"location link"| R2["Line<br/>section 185"]
    R ==>|"structure link<br/>source to target"| P["Postsynapse 95383<br/>child of cell 95382"]
```

## Structures

A structure is one biological object: a cell, a synapse, a gap junction, an organelle. Its fields:

| Field | Meaning |
|---|---|
| `ID` | The structure's number, the one you type into Viking to find it. |
| `TypeID` | Its {term}`structure type` (Cell, Ribbon Synapse, Postsynapse, Gap Junction, ...); see [Types and tags](#types-and-tags). |
| `ParentID` | The structure it belongs to, or empty. A synapse's parent is the cell it sits on. A cell has none. |
| `Label` | The cell class, when one is assigned (cell 180: `CBb6`). |
| `Notes` | Free text from annotators. |
| `Tags` | Named attributes as XML, for example cell 180's `<Attrib Name="CLS" Value="DONE" />`. |
| `Confidence`, `Verified` | Annotator's certainty and review flag; the defaults are 0.5 and false. |
| `Created`, `LastModified`, `Username` | When and by whom it was made and last changed. |

A structure has no position of its own. Its shape is the set of its locations.

## Locations

A location is one shape on one section that marks where a structure is. `ParentID` is the structure it belongs to
and `Z` is the {term}`section` number. `TypeCode` says what kind of shape it is:

| `TypeCode` | Shape |
|---|---|
| 0 | Point |
| 1 | Circle; for a cell process, the largest circle that fits inside it on that section (Anderson et al. 2011) |
| 3 | Polyline with a width |
| 4 | Polygon (outline) |
| 5 | Open curve: a smoothed line with a width (synapse 844) |
| 6 | Closed curve: a smoothed outline |
| 7 | Closed curve ring: a smoothed ring with a width (RC1 has none) |

Type 2 (ellipse) is defined but not used.

The shape is stored twice, as [well-known text (WKT)](https://en.wikipedia.org/wiki/Well-known_text_representation_of_geometry):

| Field | Meaning |
|---|---|
| `MosaicShape` | The shape in {term}`mosaic space` of section `Z`. This is the stored annotation. |
| `VolumeShape` | The same shape in {term}`volume space`, computed from `MosaicShape` (see [Mosaic space and volume space](#mosaic-space-and-volume-space)). |
| `X`, `Y` | Centre of `MosaicShape`. **0 for lines** (types 3, 5, 7): use the shape itself. |
| `VolumeX`, `VolumeY` | Centre of `VolumeShape`; for lines, the centre of its bounding box. |
| `Radius` | In mosaic pixels. A circle's radius; for a polygon, the radius of a circle of the same area; for a line, half its length; 0 for a point. |
| `Width` | Line width in mosaic pixels for types 3, 5 and 7; empty for the others. |
| `Terminal` | An annotator marked this as the end of the process. |
| `OffEdge` | The process leaves the imaged volume here. |
| `Tags` | Attributes as XML, for example `Untraceable` or `Varicosity Cap`, which also end a process. |

A circle's centre is `X`, `Y`, not the first point of the `CURVEPOLYGON` ring, which lies on the rim. For the curve
types (5, 6, 7) `MosaicShape` holds the control points the annotator placed, and `VolumeShape` the smoothed curve
through them: location 5783 of cell 180 has 28 points in mosaic space and 260 in volume space.

One RC1 record, location 6735 of cell 180 (shapes shortened):

```json
{"ID": 6735, "ParentID": 180, "Z": 2, "TypeCode": 1,
 "X": 68005.49, "Y": 53819.40, "VolumeX": 64026.74, "VolumeY": 50930.43,
 "Radius": 1197.16, "Width": null, "Terminal": false, "OffEdge": false,
 "MosaicShape": "CURVEPOLYGON (CIRCULARSTRING (69202.64 53819.40, ...))",
 "VolumeShape": "CURVEPOLYGON (CIRCULARSTRING (65236.84 50930.43, ...))"}
```

## Location links

A location link joins two locations of the same structure on different sections and says the process continues
across the cut. It has two fields, `A` and `B` (location IDs, by convention `A` < `B`), and no direction. Viking
refuses a link between two locations on the same section.

Location 6735 (section 2) is linked to 6747 (section 1) and 5520 (section 3). A location with three or more links is
a branch point. A location with fewer than two links and none of the end marks (`Terminal`, `OffEdge`,
`Untraceable`, `Varicosity Cap`) is an end nobody has confirmed: the tracing may be unfinished there.

Links usually join adjacent sections, but not always: where a section is missing or was not traced, the link skips
it. Cell 180 has links from section 4 to 7 and from 7 to 9.

The locations of a structure and its location links form its skeleton, a graph with locations as nodes.

## Structure links

A structure link joins two different structures; it makes the circuit. Its fields are `SourceID`, `TargetID` and
`Bidirectional`.

- **Chemical synapse:** one-way, from the presynaptic structure (source) to the postsynaptic one (target). Synapse
  844 (Ribbon Synapse, parent cell 180) links to 95383 (Postsynapse, parent cell 95382) with `Bidirectional` false:
  cell 180 is presynaptic to cell 95382.
- **Gap junction:** `Bidirectional` true; source and target carry no meaning.

Structure links join the child structures, not the cells. To get the cell-to-cell circuit, follow each end's
`ParentID` to its cell. The database refuses a second link in the opposite direction between the same two
structures. Which types annotators link, and in which direction, is listed in
[Structure types and links](../reference/structure-types-and-links.md).

(types-and-tags)=
## Types and tags

Each volume has its own list of {term}`structure type`s (`StructureTypes`: `ID`, `Name`, `Code`, `ParentID`,
`MarkupType`, `Notes`). A type's `ParentID` says which type its structures normally belong to; in RC1 most types sit
under Cell. Type names are stored as fixed-width text, so strip trailing spaces. The RC1 list is in
[Structure types and links](../reference/structure-types-and-links.md).

Tags on structures, locations and structure links are XML attribute lists (`<Attrib Name="..." Value="..." />`).
They hold whatever the lab chose to record, such as cell 180's tracing status `CLS = DONE`.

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
where a link skips sections. For lines, take the centre from `VolumeShape`, since `X`, `Y` are 0.

**Circles are not cross-sections.** A circle is the largest circle that fits in the process (Anderson et al. 2011).
Its radius estimates the process's thickness; πr² underestimates its cross-sectional area. Radii are in mosaic
pixels; for volume-space work take the radius from `VolumeShape`.

(structure-cache)=
**Synapse and cell sizes** (`StructureSpatialCaches`, one row per structure, computed from the mosaic shapes):

| Field | Meaning |
|---|---|
| `MinZ`, `MaxZ` | First and last section with a location. |
| `Area` | Summed length of all location outlines and lines × xy × z, in nm². For a synapse drawn as a line on each section this is the synapse's area (synapse 844: 6,088 nm²). For a cell drawn with circles it is the summed circle circumferences, not the membrane area. |
| `Volume` | Summed shape areas in pixels² × xy × z. **Not nm³**: multiply by xy once more (2.176 on RC1). The Viking source fixes this (DBVersion 105 makes `Volume` nm³); until it is deployed to a volume's database, keep this correction. |

For the curve types, `Area` and `Radius` come from the control points, not the smoothed curve.

**After a re-registration.** The volume fields follow the registration only after the cache is refreshed. The mosaic
shapes do not change.
