---
page-kind: how-to
sources:
  - Viking:Servers/ConnectomeODataV4/App_Start/WebApiConfig.cs
  - Viking:Servers/ConnectomeODataV4/Controllers/StructuresController.cs
  - Viking:Servers/ConnectomeODataV4/Controllers/StructureLinksController.cs
  - Viking:Servers/ConnectomeODataV4/Controllers/StructureSpatialCachesController.cs
  - Viking:Servers/ConnectomeODataV4/Controllers/LocationsController.cs
  - Viking:Servers/ConnectomeODataV4/Controllers/NetworkHops.cs
  - "Viking:Servers/AnnotationDatabase/dbo/Stored Procedures/SelectNetworkStructureLinks.sql"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (every query on this page, 2026-12-06)"
---

# Query annotations with OData

Ready-made queries for the questions scientists ask most: find cells by class, list a cell's synapses, follow a
synapse to its partner cell, get positions and sizes. Each one is a web address you can open in a browser, Excel,
Python, R or MATLAB.

Every volume has a public, read-only OData service at `https://websvc.codepharm.net/<volume>/OData/`. It needs no
account. The examples use RC1; for another volume, change `RC1` in the address. What each field means is in
[Annotation records](../reference/annotation-records.md); to get a whole cell as CSV in one step, use
[Export annotations](export-annotations.md).

## How a query is built

A query is an entity set or one record, then options after `?`:

| Part | Example | Does |
|---|---|---|
| Entity set | `Structures`, `Locations`, `StructureLinks`, `StructureTypes`, `StructureSpatialCaches`, `LocationLinks` | The table to read |
| One record | `Structures(180)` | The record with that ID |
| Related records | `Structures(180)/Children` | Records that belong to it (also `/Locations`, `/LocationLinks`, `/SourceOfLinks`, `/TargetOfLinks`, `/Parent`) |
| `$filter` | `Label eq 'CBb6'`, `Z ge 100 and Z le 110`, `ID in (180,410)`, `startswith(Label,'CBb')` | Keeps matching rows |
| `$select` | `ID,Label` | Keeps these columns |
| `$expand` | `Parent($select=ID,Label)` | Adds related records inside each row |
| `$orderby` | `Z` | Sorts |
| `$top` | `10` | First rows only |
| `$count` | `true` | Adds the total number of matching rows (`@odata.count`) |
| `$apply` | `groupby((TypeID),aggregate($count as N))` | Groups and counts on the server |

Separate options with `&`. Text values go in single quotes. A browser accepts spaces as typed; the links below have
them encoded as `%20` and quotes as `%27`, which is the same query.

## Find cells

- **Cells with one class label.** [`Structures?$filter=Label eq 'CBb6'&$select=ID,Label&$count=true`](https://websvc.codepharm.net/RC1/OData/Structures?$filter=Label%20eq%20%27CBb6%27&$select=ID,Label&$count=true)
- **A family of labels** (every label starting with `CBb`). [`Structures?$filter=TypeID eq 1 and startswith(Label,'CBb')&$select=ID,Label&$orderby=Label&$count=true`](https://websvc.codepharm.net/RC1/OData/Structures?$filter=TypeID%20eq%201%20and%20startswith(Label,%27CBb%27)&$select=ID,Label&$orderby=Label&$count=true)
- **Every cell label and how many cells carry it.** [`Structures?$apply=filter(TypeID eq 1)/groupby((Label),aggregate($count as Cells))`](https://websvc.codepharm.net/RC1/OData/Structures?$apply=filter(TypeID%20eq%201)/groupby((Label),aggregate($count%20as%20Cells)))
  A `null` or empty label is a cell nobody has classified.
- **Several cells by ID.** [`Structures?$filter=ID in (180,410)&$select=ID,Label`](https://websvc.codepharm.net/RC1/OData/Structures?$filter=ID%20in%20(180,410)&$select=ID,Label)
- **Cells whose notes mention a word.** [`Structures?$filter=contains(Notes,'Aii')&$select=ID,Label`](https://websvc.codepharm.net/RC1/OData/Structures?$filter=contains(Notes,%27Aii%27)&$select=ID,Label)

The server compares text without regard to case or trailing spaces. `Label eq 'CBa2'` also returns the cell labelled
`Cba2`, `startswith(Label,'cba')` returns the `CBa` cells, and the label list above hides the other spellings: each
group shows one of them and counts them all (on 2026-12-06, 23 for `CBa2`: 22 `CBa2` and 1 `Cba2`; 47 for `CBb3n`,
one of them `CBb3n` with trailing spaces). To see every spelling, fetch the labels with
`Structures?$filter=TypeID eq 1&$select=Label` and count them yourself (in pandas, `value_counts()`). To keep one
spelling, compare the `Label` column after the query, as the Python, R and MATLAB examples below do.

`TypeID eq 1` keeps cells: type 1 is Cell. Labels are the classes annotators assigned; check a surprising one in
Viking before you rely on it.

## Look up structure types

Children carry a `TypeID`, not a name. Look the number up:

- **All types.** [`StructureTypes?$select=ID,Name,ParentID`](https://websvc.codepharm.net/RC1/OData/StructureTypes?$select=ID,Name,ParentID)
- **Types whose name starts with a word.** [`StructureTypes?$filter=startswith(Name,'Gap')&$select=ID,Name`](https://websvc.codepharm.net/RC1/OData/StructureTypes?$filter=startswith(Name,%27Gap%27)&$select=ID,Name)

Names come padded with spaces; strip them. On RC1, Ribbon Synapse is 73, Gap Junction 28 and Postsynapse 35. The
types and which may link to which are in [Structure types and links](../reference/structure-types-and-links.md).

## A cell's synapses and other parts

- **Every child structure.** [`Structures(180)/Children?$select=ID,TypeID,Label`](https://websvc.codepharm.net/RC1/OData/Structures(180)/Children?$select=ID,TypeID,Label)
- **Children of one type** (ribbon synapses). [`Structures(180)/Children?$filter=TypeID eq 73&$select=ID&$count=true`](https://websvc.codepharm.net/RC1/OData/Structures(180)/Children?$filter=TypeID%20eq%2073&$select=ID&$count=true)
- **How many children of each type.** [`Structures(180)/Children?$apply=groupby((TypeID),aggregate($count as N))`](https://websvc.codepharm.net/RC1/OData/Structures(180)/Children?$apply=groupby((TypeID),aggregate($count%20as%20N)))
- **The cell with its children in one reply.** [`Structures(180)?$select=ID,Label&$expand=Children($select=ID,TypeID)`](https://websvc.codepharm.net/RC1/OData/Structures(180)?$select=ID,Label&$expand=Children($select=ID,TypeID))

## Follow a synapse to the partner cell

A {term}`structure link` joins a child on one cell to a child on another. `SourceOfLinks` are links the structure
starts (for a chemical synapse, the presynaptic side); `TargetOfLinks` are links that end on it.

1. Links of ribbon synapse 844: [`Structures(844)/SourceOfLinks`](https://websvc.codepharm.net/RC1/OData/Structures(844)/SourceOfLinks)
   and [`Structures(844)/TargetOfLinks`](https://websvc.codepharm.net/RC1/OData/Structures(844)/TargetOfLinks).
   The first gives `TargetID` 95383, the postsynaptic density on the partner.
2. The partner's cell: [`Structures(95383)?$select=ID,TypeID,ParentID&$expand=Parent($select=ID,Label)`](https://websvc.codepharm.net/RC1/OData/Structures(95383)?$select=ID,TypeID,ParentID&$expand=Parent($select=ID,Label))
   `ParentID` is the partner cell; `Parent` shows its label.

For all of a cell's links at once:

- **Each child with its links.** [`Structures(180)/Children?$select=ID,TypeID&$expand=SourceOfLinks($select=SourceID,TargetID),TargetOfLinks($select=SourceID,TargetID)`](https://websvc.codepharm.net/RC1/OData/Structures(180)/Children?$select=ID,TypeID&$expand=SourceOfLinks($select=SourceID,TargetID),TargetOfLinks($select=SourceID,TargetID))
- **Every link that touches the cell's children.** [`NetworkLinks(IDs=[180],Hops=0)`](https://websvc.codepharm.net/RC1/OData/NetworkLinks(IDs=%5B180%5D,Hops=0))
- **The cell and every cell linked to it.** [`Network(IDs=[180],Hops=1)?$select=ID,Label`](https://websvc.codepharm.net/RC1/OData/Network(IDs=%5B180%5D,Hops=1)?$select=ID,Label)
  `Hops` is how many links away to go; the reply grows fast with each hop. Several seeds: `IDs=[180,410]`.

`Bidirectional` is true for contacts without a direction, such as gap junctions.

## Positions, shapes and sizes

- **Volume scale** (nm per pixel in X and Y, nm per section in Z). [`Scale()`](https://websvc.codepharm.net/RC1/OData/Scale())
- **A cell's annotations on a range of sections**, in section order. [`Structures(180)/Locations?$filter=Z ge 100 and Z le 110&$select=ID,Z,VolumeX,VolumeY,Radius,TypeCode&$orderby=Z`](https://websvc.codepharm.net/RC1/OData/Structures(180)/Locations?$filter=Z%20ge%20100%20and%20Z%20le%20110&$select=ID,Z,VolumeX,VolumeY,Radius,TypeCode&$orderby=Z)
- **The links between a cell's annotations** (the edges of its skeleton). [`Structures(180)/LocationLinks`](https://websvc.codepharm.net/RC1/OData/Structures(180)/LocationLinks)
- **Size and section range of a structure.** [`StructureSpatialCaches(180)?$select=ID,Area,Volume,MinZ,MaxZ`](https://websvc.codepharm.net/RC1/OData/StructureSpatialCaches(180)?$select=ID,Area,Volume,MinZ,MaxZ)
- **The same for several synapses.** [`StructureSpatialCaches?$filter=ID in (844,847)&$select=ID,Area,MinZ,MaxZ`](https://websvc.codepharm.net/RC1/OData/StructureSpatialCaches?$filter=ID%20in%20(844,847)&$select=ID,Area,MinZ,MaxZ)

Use `VolumeX`, `VolumeY` to compare positions across sections; `X`, `Y` are in each section's own mosaic space. On RC1 the volume positions are {ref}`stale against the 2026-12-03 registration <rc1-volume-positions-stale>` until they are refreshed.
`Radius` is in mosaic pixels. Why, and how to turn positions into distances in nm, is in
[How annotations are stored](../explanation/annotation-data-model.md#mosaic-space-and-volume-space). Before you use
`Volume`, read the unit note in [Structure sizes](../reference/annotation-records.md#structure-cache).

## Count without downloading

Add `$count=true&$top=0` to get only the number of rows:
[`Locations?$filter=Z eq 250&$count=true&$top=0`](https://websvc.codepharm.net/RC1/OData/Locations?$filter=Z%20eq%20250&$count=true&$top=0)
(annotations on section 250).

## Read the results in Python

Long results come in pages. A reply that has more rows ends with `@odata.nextLink`, the address of the next page;
follow it until it is absent. `Structures` and `StructureSpatialCaches` send up to 2048 rows a page, the other sets
more.

1. Install the packages:

   % check: run
   ```console
   python -m pip install requests pandas
   ```

2. Start `python` and paste:

   % check: run
   ```python
   import requests
   import pandas as pd

   ODATA = "https://websvc.codepharm.net/RC1/OData/"

   def odata_rows(path, **options):
       """Every row of an OData query, following @odata.nextLink across pages."""
       params = {"$" + k: v for k, v in options.items()}
       url, rows = ODATA + path, []
       while url:
           reply = requests.get(url, params=params, timeout=120)
           reply.raise_for_status()
           body = reply.json()
           rows += body.get("value", [body])
           url, params = body.get("@odata.nextLink"), None
       return pd.DataFrame(rows)

   cells = odata_rows("Structures", filter="Label eq 'CBb6'", select="ID,Label")
   cells = cells[cells["Label"].str.rstrip() == "CBb6"]  # the server ignores case; keep the exact label
   types = odata_rows("StructureTypes", select="ID,Name")
   types["Name"] = types["Name"].str.strip()
   children = odata_rows("Structures(180)/Children", select="ID,TypeID")
   per_type = children.merge(types, left_on="TypeID", right_on="ID", suffixes=("", "_type"))
   print(len(cells), "CBb6 cells")
   print(per_type["Name"].value_counts().head())
   ```

   You should see the number of CBb6 cells and cell 180's five most common child types, for example
   `Postsynapse` and `Ribbon Synapse`.

`requests` encodes the spaces and quotes for you, so write options as you would type them.

## Read the results in R or MATLAB

Both read the JSON reply directly. These were not run for this page; the queries were.

R, with the `jsonlite` package:

% check: skip R is not installed on the build host; the URL is fetched by the RC1 check
```r
library(jsonlite)
reply <- fromJSON("https://websvc.codepharm.net/RC1/OData/Structures?$filter=Label%20eq%20%27CBb6%27&$select=ID,Label")
cells <- reply$value   # a data frame with columns ID and Label
cells <- cells[trimws(cells$Label, "right") == "CBb6", ]   # the server ignores case; keep the exact label
```

MATLAB:

% check: skip MATLAB is not installed on the build host; the URL is fetched by the RC1 check
```matlab
reply = webread("https://websvc.codepharm.net/RC1/OData/Structures?$filter=Label%20eq%20%27CBb6%27&$select=ID,Label");
cells = struct2table(reply.value);   % columns ID and Label
cells = cells(strcmp(deblank(cells.Label), 'CBb6'), :);   % the server ignores case; keep the exact label
```

For results longer than one page, read `reply$"@odata.nextLink"` (R) or the `x_odata_nextLink` field MATLAB makes
of it, and request that address in a loop as the Python function does.

Excel: **Data > Get Data > From Other Sources > From OData Feed**, then paste any address from this page
(see [Export annotations](export-annotations.md), Open OData in Excel).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `400` with `The query specified in the URI is not valid. Could not find a property named 'CBb6' on type 'ConnectomeODataV4.Structure'.` | Text without single quotes is read as a field name: `Label eq CBb6` | Quote text: `Label eq 'CBb6'` |
| The same message naming a field you meant | A misspelled field | Check the field names in [Annotation records](../reference/annotation-records.md) |
| `400` naming `Edm.Double` and `Edm.Decimal` (`Found operand types ...`) | A number with about 20 or more digits is read as a decimal, and coordinates are doubles | Round it (17 digits work as written), or mark it as a double: `12345.678901234567890d`, an exponent (`...e0`), or `cast(...,Edm.Double)` |
| `400` when `$apply` is combined with `$select` | The two can't be used together (older servers answer `500`) | Drop `$select`; `groupby` already chooses the fields |
| A long `$filter=ID in (...)` returns `400 Bad Request - Invalid URL` or `404` | IIS limits a query string to about 2048 characters | Send IDs in chunks of about 100 |
| `VolumeX`, `VolumeY` put annotations in the wrong place on some sections | Those sections were re-registered and the stored volume positions were not refreshed | A reviewer runs [Update Volume Positions](update-volume-positions.md); to look at one annotation, open it by location ID instead |
| Fewer rows than `@odata.count` | The reply is paged | Follow `@odata.nextLink` (the Python function above) |
| `Label ne null` still returns cells with no class | Some unclassified cells have an empty label, or the text `NULL`, instead of none | Use `Label ne null and Label ne '' and Label ne 'NULL'` |
| Type names end in many spaces | The database stores them as fixed-width text | Strip them |
| `Structures/DistinctLabels()` returns `415` and `The request contains an entity body but no Content-Type header` | A server bug in that function | Use the `$apply=...groupby((Label),...)` query under Find cells above |
| `Locations?$filter=contains(Tags,'Untraceable')` returns `500` with `Argument data type xml is invalid for argument 1 of like function` | Location tags are stored as XML, and the server cannot filter on them | Not supported. Fetch the locations of one structure and check `Tags` in your own code |
