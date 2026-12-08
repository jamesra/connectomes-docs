---
page-kind: reference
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

# Annotation records

The fields of each record in a Viking annotation database, as the OData service and exports return them. What the
records mean and how to measure from them is in [How annotations are stored](../explanation/annotation-data-model.md).
Examples are RC1 records: cell 180 (a CBb6 bipolar cell) and its ribbon synapse 844.

(records-structures)=
## Structures

`Structures`: one row per {term}`structure` (a cell, a synapse, a gap junction, an organelle).

| Field | Meaning |
|---|---|
| `ID` | The structure's number, the one you type into Viking to find it. |
| `TypeID` | Its {term}`structure type`; see [Structure types](#records-structure-types). |
| `ParentID` | The structure it belongs to, or empty. A synapse's parent is the cell it sits on. A cell has none. |
| `Label` | The cell class, when one is assigned (cell 180: `CBb6`). |
| `Notes` | Free text from annotators. |
| `Tags` | Named attributes as XML, for example cell 180's `<Attrib Name="Soma" Value="1.0" />`. |
| `Confidence`, `Verified` | Annotator's certainty and review flag; the defaults are 0.5 and false. |
| `Created`, `LastModified`, `Username` | When it was made and last changed, and who changed it last. `Username` is the last editor only, not the creator. `LastModified` is the last change of any kind, including a server-side refresh of the volume position (on RC1, most locations show 2026-11-17 or 18 from one), so it is not the last annotator edit. |

(records-locations)=
## Locations

`Locations`: one row per {term}`location`, one shape on one {term}`section`.

| Field | Meaning |
|---|---|
| `ID` | The location's number. |
| `ParentID` | The structure it belongs to. |
| `Z` | The section number. |
| `TypeCode` | The kind of shape; see [Location types](#records-location-types). |
| `MosaicShape` | The shape in {term}`mosaic space` of section `Z`, as [well-known text (WKT)](https://en.wikipedia.org/wiki/Well-known_text_representation_of_geometry). This is the stored annotation. |
| `VolumeShape` | The same shape in {term}`volume space`, computed from `MosaicShape` (a cache; see [Mosaic space and volume space](../explanation/annotation-data-model.md#mosaic-space-and-volume-space)). |
| `X`, `Y` | Centre of `MosaicShape`. **0 for lines** (types 3, 5, 7): use the shape itself. |
| `VolumeX`, `VolumeY` | Centre of `VolumeShape`; for lines, the centre of its bounding box. A cache of the mosaic position mapped to the volume; on RC1 currently {ref}`stale <rc1-volume-positions-stale>`. |
| `Radius` | In mosaic pixels. A circle's radius; for a polygon, the radius of a circle of the same area; for a line, half its length; 0 for a point. |
| `Width` | Line width in mosaic pixels for types 3, 5 and 7; empty for the others. |
| `Terminal` | An annotator marked this as the end of the process. |
| `OffEdge` | The process leaves the imaged volume here. |
| `Tags` | Attributes as XML, for example `Untraceable` or `Varicosity Cap`, which also end a process. |

A circle's centre is `X`, `Y`, not the first point of the `CURVEPOLYGON` ring, which lies on the rim. For the curve
types (5, 6, 7) `MosaicShape` holds the control points the annotator placed, and `VolumeShape` the smoothed curve
through them: location 5783 of cell 180 has 28 points in mosaic space and 260 in volume space.

One RC1 record, location 6735 of cell 180 (shapes shortened):

% check: odata Locations(6735)
```json
{"ID": 6735, "ParentID": 180, "Z": 2, "TypeCode": 1,
 "X": 68005.49, "Y": 53819.40, "VolumeX": 64026.74, "VolumeY": 50930.43,
 "Radius": 1197.16, "Width": null, "Terminal": false, "OffEdge": false,
 "MosaicShape": "CURVEPOLYGON (CIRCULARSTRING (69202.64 53819.40, ...))",
 "VolumeShape": "CURVEPOLYGON (CIRCULARSTRING (65236.84 50930.43, ...))"}
```

(records-location-types)=
### Location types

| `TypeCode` | Shape |
|---|---|
| 0 | Point |
| 1 | Circle; for a cell process, the largest circle that fits inside it on that section (Anderson et al. 2011, *Mol Vis*) |
| 3 | Polyline with a width |
| 4 | Polygon (outline) |
| 5 | Open curve: a smoothed line with a width (synapse 844) |
| 6 | Closed curve (`CURVEPOLYGON` in `LocationType`): a smoothed outline |
| 7 | Closed curve ring (`CLOSEDCURVE` in `LocationType`): a smoothed ring with a width (RC1 has none) |

Type 2 (ellipse) is defined but not used.

(records-location-links)=
## Location links

`LocationLinks`: one row per {term}`location link`.

| Field | Meaning |
|---|---|
| `A`, `B` | The two location IDs, by convention `A` < `B`. The link has no direction. Viking links only two locations of the same structure on different sections; the database itself checks only that `A` ≠ `B`. |

(records-structure-links)=
## Structure links

`StructureLinks`: one row per {term}`structure link`.

| Field | Meaning |
|---|---|
| `SourceID` | For a chemical synapse, the presynaptic structure (synapse 844). |
| `TargetID` | For a chemical synapse, the postsynaptic structure (postsynapse 95383). |
| `Bidirectional` | True for an undirected contact such as a gap junction or an adherens junction (source and target then carry no meaning); false for a chemical synapse. |
| `Tags` | Attributes as XML. |

The database refuses a second link in the opposite direction between the same two structures. Which types are linked,
and in which direction, is in [Structure types and links](structure-types-and-links.md).

(records-structure-types)=
## Structure types

`StructureTypes`: each volume's own list of {term}`structure type`s. The RC1 list is in
[Structure types and links](structure-types-and-links.md).

| Field | Meaning |
|---|---|
| `ID` | The type's number, as used in `Structures.TypeID`. |
| `Name` | The type's name (Cell, Ribbon Synapse, Postsynapse, Gap Junction, ...). Stored as fixed-width text: strip trailing spaces. |
| `Code` | A short code for the type (fixed-width text, like `Name`). |
| `ParentID` | The type its structures normally belong to; in RC1 most types sit under Cell. |
| `MarkupType` | The kind of mark the type is drawn with: `Point`, `Line` or `Poly` (fixed-width text). |
| `Notes` | Free text. |

(structure-cache)=
## Structure sizes

`StructureSpatialCaches`: one row per structure, computed from the mosaic shapes.

| Field | Meaning |
|---|---|
| `MinZ`, `MaxZ` | First and last section with a location. |
| `Area` | Summed length of all location outlines and lines × xy × z, in nm². For a synapse drawn as a line on each section this is the synapse's area (synapse 844: 6,088 nm²). For a cell drawn with circles it is the summed circle circumferences, not the membrane area. |
| `Volume` | Summed shape areas in pixels² × xy × z. **Not nm³**: multiply by xy once more (2.176 on RC1). |

`xy` and `z` are the volume's scale (nm per pixel, nm per section) from `https://websvc.codepharm.net/<volume>/OData/Scale()`.
For the curve types, `Area` and `Radius` come from the control points, not the smoothed curve.

A volume database at DBVersion 105 or later stores `Volume` in nm³; there, skip the correction above.
