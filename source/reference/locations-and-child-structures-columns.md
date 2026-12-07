---
page-kind: reference
sources:
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureLocationsPage.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/StructureChildStructuresPage.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureLocationRow.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureLocationsODataQuery.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureRow.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/StructureListODataQuery.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/ODataPages.cs (ReadUtc, ParseTags)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/StructureLocations/ODataListLoad.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Controls/ListLocations.cs (OnObjectDoubleClick)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/ObjectListView.cs (SetDisplayType, AddObject, OnColumnClick)
  - Viking-Net4.8:Clients/Viking/NGVV/Util/ListViewColumnSorter.cs
  - Viking-Net4.8:AnnotationInterfaces/LocationType.cs
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Locations and child Structures of cell 180, the tabs' own queries; 2026-12-06)"
---

# Locations and Child Structures tab columns

What each column of a structure's **Locations** and **Child Structures** tabs holds, and how it sorts.

Open the tabs from a structure's **Properties** (right or middle double-click one of its locations, **Properties**). Both tables load
from the volume's OData service a page at a time; the line above the table counts the rows loaded. Click a header to
sort, click it again to reverse; double-click a row to go there. The stored records behind the columns are in
[Annotation records](annotation-records.md); what to do with the tables is in
[Mark the ends of a cell](../how-to/mark-the-ends-of-a-cell.md),
[List the structures of a type](../how-to/list-structures-by-type.md) and
[Review a finished cell](../how-to/review-a-finished-cell.md).

## Locations tab

One row per {term}`location` of the structure, first loaded in order of section, then ID.

| Column | Holds | Units and notes |
| --- | --- | --- |
| **Name** | The location's ID again. | From Viking 1.2.157 ([not yet released](../how-to/install-viking.md#viking-versions)) numbers inside names sort as numbers; before that, as text (`10` before `9`). |
| **ID** | The location's number. | Paste it into **Annotation → Goto Location** (**F12**). |
| **X**, **Y** | Centre of the shape in {term}`mosaic space` of its section. | Mosaic pixels. `0` for lines (polylines, open curves, rings). Not a position you can paste into **Go To Location**. |
| **Z** | The section number. | Same as **Section**. |
| **Last Editor** | The user who last changed the location's shape, position, tags or end mark. | See [Work alongside other annotators](../how-to/work-alongside-other-annotators.md). |
| **Modified** | When that change was saved. | Shown in UTC, not your local time (from Viking 1.2.157 the column is titled **Modified (UTC)**). From 1.2.157 it sorts by date; before that, as text. |
| **VolumeX**, **VolumeY** | Centre of the shape in {term}`volume space`. | Volume pixels. With **Section**, this is the position for **Go To Location**. A stored cache: after a registration change it can be stale until **Update Volume Positions…** runs. |
| **Width** | Line width for polylines, open curves and rings. | Mosaic pixels. `0` for every other shape. |
| **Radius** | A circle's radius; for an outline, the radius of a circle of the same area; for a line, half its length. | Mosaic pixels. Multiply by the volume's pixel size for nm (2.176 nm on RC1). |
| **TypeCode** | The shape, by name. | `POINT`, `CIRCLE`, `POLYLINE`, `POLYGON`, `OPENCURVE`, `CURVEPOLYGON` (closed curve), `CLOSEDCURVE` (ring). Sorts alphabetically. [Location types](annotation-records.md#records-location-types). |
| **IsUnverifiedTerminal** | `True` for a location with one link or none and no end mark (**Terminal**, **Off Edge**, **Untraceable**, **Varicosity Cap**). | An unfinished end, the same rule as the orange number in the viewer. [Find unfinished branches](../how-to/mark-the-ends-of-a-cell.md). |
| **Section** | The section number. | Sorts as a number. |

The table holds no shapes, so a cell with thousands of locations lists quickly. Viking loads the whole location only
when you act on a row: double-click (go there), right-click (the location's own menu), **Delete** or **Properties**.

Example, location 6735 of cell 180 in RC1 (a circle on section 2): **X** 68005.49, **Y** 53819.40, **VolumeX**
64026.74, **VolumeY** 50930.43, **Radius** 1197.16 (about 2.6 µm), **Width** 0, **TypeCode** `CIRCLE`.

## Child Structures tab

One row per {term}`structure` whose parent is this one: the cell's synapses, gap junctions, organelles and other
children, first loaded in order of ID.

| Column | Holds | Units and notes |
| --- | --- | --- |
| **Name** | The child's ID. | From Viking 1.2.157 sorts as a number; before that, as text. |
| **Label** | The child's label, if any. | Usually empty for children. |
| **ParentID** | The parent structure (this cell). | The same on every row. |
| **Last Editor** | The user who last saved a change to the child structure (label, tags, notes, type, confidence, verified). | |
| **Num Links** | How many {term}`structure link`s the child has, in either direction. | `0` on a synapse or gap junction half means no partner is linked: it is missing from network exports. |
| **Verified** | The **Verified** check box of the child. | `True` or `False`. |
| **Confidence** | The child's confidence, 0 to 1. | A new structure starts at 0.5. |
| **Attributes** | The child's tags, as `Name: Value` (or `Name`), separated by commas. | |
| **Notes** | The child's notes. | |
| **Type** | The child's {term}`structure type`, by name. | Sort by it to group synapses, gap junctions and the rest. |

Double-click a row to go to that child: Viking goes to its location nearest the middle of the structure.

## Troubleshooting

| Message or symptom | Cause | What to do |
| --- | --- | --- |
| `Loading locations... {n} so far` stays for a long time | A large cell on a slow connection; rows already listed can be used. | Wait, or work with the rows shown. |
| `Could not load the locations: {reason}.` or `Loaded {n} locations, then the rest failed: {reason}.` with **Retry** (the same with `child structures`) | The connection to the server failed or timed out. | Click **Retry**. |
| `This annotation server has no OData service to list locations from.` | The volume's annotation server has no OData endpoint. | Tell the volume's administrator. |
| Sorting by **Modified** gives a jumbled order | Before Viking 1.2.157, **Modified** sorts as text. | Read the dates; **Annotation → Open Last Modified Location** goes to your location with the newest **Modified**, which a position refresh can change. |
| **X**, **Y** pasted into **Go To Location** lands in the wrong place | **X**, **Y** are mosaic coordinates. | Use **VolumeX**, **VolumeY** and **Section**, or the location **ID** with **F12**. |
| Double-click on a row does nothing | The location was deleted after the list loaded, or the server did not answer. | Close and reopen the tab to reload the list. |
