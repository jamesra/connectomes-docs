---
page-kind: how-to
sources:
  - Viking:Servers/ConnectomeODataV4/App_Start/WebApiConfig.cs
  - Viking:Servers/ConnectomeODataV4/Controllers/StructuresController.cs
  - Viking:Servers/DataExport/Controllers/*.cs
  - Viking:Servers/DataExport/Utils/RequestVariables.cs
  - Viking:Servers/AnnotationDatabase/dbo/Functions/ufnStructureArea.sql
  - Viking:Documentation/source/export/odata.rst
  - Viking:Documentation/source/export/files.rst
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Export.cs
  - connectomes-docs:media/scripts/export_rc1_example.py
---

# Export a cell's synapses and gap junctions

Get one cell's child structures (synapses, gap junctions and other annotated parts) and the cells they connect to out
of Viking as CSV, for analysis in Python, R or Excel.

Every volume has a public, read-only OData service at `https://websvc.codepharm.net/<volume>/OData/`. It needs no
account. The examples use RC1 and its cell 180 (a CBb6 bipolar cell).

## What you get

A traced cell is a {term}`structure` of type Cell. Each synapse, postsynaptic density or gap junction on it is a child
structure whose parent is the cell. A {term}`structure link` joins a child on one cell to its partner on another cell,
for example a ribbon synapse on the bipolar cell to the postsynaptic density on an amacrine cell.

## Export to CSV with Python

1. Install Python 3.10 or later, then the two packages the script needs:

   % check: run
   ```console
   python -m pip install requests pandas
   ```

2. Save the script below as `export_rc1_example.py`.

3. Run it with the cell ID:

   % check: run
   ```console
   python export_rc1_example.py --cell 180 --out .
   ```

   It prints a count per child type and writes two files:

   ```text
   Cell 180 (CBb6): 586 child structures, 537 links
   ...
   Wrote rc1_cell180_children.csv
   Wrote rc1_cell180_links.csv
   ```

   (Counts from 2026-12-05; they grow as annotators trace.)

4. Open the CSV files in any spreadsheet or load them with `pandas.read_csv`.

`rc1_cell180_children.csv` has one row per child structure:

| Column | Meaning |
|---|---|
| `ChildID` | Structure ID of the child; paste it into Viking to find it |
| `ChildType` | Structure type, for example Ribbon Synapse, Postsynapse, Gap Junction |
| `AreaNm2` | Area in nm²: summed annotation length times section thickness (70 nm on RC1) |
| `MinZ`, `MaxZ` | First and last section the child is annotated on |
| `LinkCount` | Number of structure links on the child |

`rc1_cell180_links.csv` has one row per structure link:

| Column | Meaning |
|---|---|
| `ChildID`, `ChildType` | The child on this cell |
| `Direction` | `out` (this cell is presynaptic), `in` (postsynaptic) or `bidirectional` (undirected contacts: gap junction, adherens) |
| `PartnerChildID`, `PartnerChildType` | The structure at the other end of the link |
| `PartnerCellID`, `PartnerCellLabel` | The cell the partner belongs to; the label is empty for unclassified cells |

A partner on the same cell (`PartnerCellID` equals `CellID`) is a link between two parts of one cell.

```{literalinclude} ../../media/scripts/export_rc1_example.py
:language: python
:caption: export_rc1_example.py
```

## Open OData in Excel

Excel reads OData directly. This was not checked for this page; the queries themselves were.

1. In Excel, choose **Data > Get Data > From Other Sources > From OData Feed**.
2. Paste a query URL, for example cell 180's child structures:

   ```text
   https://websvc.codepharm.net/RC1/OData/Structures(180)/Children?$select=ID,TypeID,Label
   ```

3. Choose **Load**. The `TypeID` column is a number; load
   `https://websvc.codepharm.net/RC1/OData/StructureTypes?$select=ID,Name` too and merge the two tables on it.

Other useful entity sets: `Structures`, `StructureLinks` (columns `SourceID`, `TargetID`, `Bidirectional`),
`StructureSpatialCaches` (`Area`, `MinZ`, `MaxZ` per structure), `Locations` (one row per annotation shape). The list
is at `https://websvc.codepharm.net/RC1/OData/`.

## Other formats

| Format | How | Status |
|---|---|---|
| CSV | The Python script above | Works |
| GraphML (network graph) | `https://websvc.codepharm.net/RC1/Export/Network/gml?ids=180&hops=1` | Works; reads in NetworkX (`networkx.read_graphml`) |
| DOT (Graphviz), TLP (Tulip), JSON | Same URL with `dot`, `tlp` or `json` in place of `gml` | Downloads; not opened in Graphviz or Tulip for this page |
| Morphology (3D skeleton) | `https://websvc.codepharm.net/RC1/Export/Morphology/tlp?ids=180`, opens in [Tulip](https://tulip.labri.fr/) | TLP works; JSON returns empty objects today (fixed in the source; it reaches RC1 with the next server deploy) |
| SWC (NEURON, neuron viewers) | [Get a cell's skeleton in Python](get-a-cell-skeleton.md) | Works (Python 3 script, nm) |
| Neuroglancer | None | Not available |

The [export portal](https://websvc.codepharm.net/Export/) builds Network, Morphology and Motif URLs from a list of
IDs or labels. In the URLs, separate several IDs with semicolons (`ids=180;476`) and quote the URL in a shell. `hops`
adds cells up to that many links away; the file grows fast (RC1 cell 180: about 0.2 MB at one hop).

Do not request `Motif` exports or exports without `ids` on RC1: they cover the whole volume, run for many minutes, and
other export requests to the volume can stop answering while they run.

In Viking, **Export > Motifs > To Tulip Format** now works (from Viking 1.2.157, [not yet released](install-viking.md#viking-versions)). Before, it opened the instruction page
instead of the motif file. It runs the whole-volume Motif export, so the warning above applies.

In GraphML the node IDs are 0, 1, 2, ...; the structure ID is the last line of each node's `Label` and the end of its
`StructureURL`.

### Areas, volumes and section ranges in Network exports

Checked on RC1 on 2026-12-05 (`Network/json?ids=180&hops=0` and `Network/gml?ids=180&hops=0`).

- **Today on RC1:** JSON edges print `TotalSourceArea` and `TotalTargetArea` as `0.0` and `MinZ`/`MaxZ` as
  `±1.7976931348623157E+308` (placeholders, not data); JSON nodes and GraphML nodes carry no `Area`, `Volume`,
  `MaxDimension`, `MinZ` or `MaxZ`. Do not use these numbers. Take areas and section ranges from
  `StructureSpatialCaches`, as the script does.
- **After the next server deploy** (fixed in the Viking source, not yet live): Network JSON, GraphML and TLP read the
  volume's spatial cache. Nodes get `Area` (nm²), `Volume`, `MaxDimension`, `MinZ` and `MaxZ`; edges get
  `TotalSourceArea`, `TotalTargetArea`, `MinZ` and `MaxZ`. A structure or edge side with no cache row prints `null` in
  JSON, no `data` element in GraphML, and 0 in Tulip (TLP cannot hold a missing number). DOT prints none of them.
- **Edge sides** (after the same deploy): `TotalSourceArea` sums the linked children on the `SourceStructureID` cell
  and `TotalTargetArea` those on the `TargetStructureID` cell, also for a non-directional edge (gap junction, adherens)
  whose links were drawn both ways. The edge's linked structures still list each link as it was drawn, so sum their
  children by parent cell to reproduce the totals.
- **Volume:** on databases that have not run DBVersion 105, `Volume` is too small by one factor of the xy scale
  (2.176 on RC1) and is not in nm³. See
  [Structure sizes in Annotation records](../reference/annotation-records.md#structure-cache). After
  DBVersion 105 it is in nm³ and the note goes away.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| An export URL returns a web page titled "Instructions for file export" (HTTP 200 on RC1 today; HTTP 404 after the next server deploy) | The report or format in the path is misspelled, for example `Network/csv` or `motifs/tlp` | Use `Network`, `Morphology` or `Motif` and one of `tlp`, `json`, `dot`, `gml`. After the deploy the status code tells you a URL was wrong; only the `/Export/` root answers 200 with the page |
| Every `/RC1/Export/...` request times out with no reply, while `/RC1/OData/` still answers | A whole-volume export (for example `Motif/dot`) is running and holds the volume's export service | Use the OData path (the Python script) meanwhile; try the export again later |
| `{"Morphology":[{}]}` | Morphology JSON returns one empty object per cell (a server bug, fixed in the source and live after the next server deploy) | Use `Morphology/tlp` until then |
| An ID list exports the whole volume | The IDs were a range (`1-10`) or labels; the service reads numeric IDs only, and no IDs means everything | List numeric IDs, or use the export portal |
| `400 Bad Request - Invalid URL` or `404` on a long `$filter` | IIS limits a URL path segment to 260 characters and a query string to about 2048 | Send IDs in chunks of about 100, as the script does |
| Only 2048 rows from `Structures` or `StructureSpatialCaches` | The service pages results | Follow `@odata.nextLink` until it is absent (`get_all` in the script) |
| Type names end in many spaces (`"Gap Junction      ..."`) | The database stores them as fixed-width text | Strip them (`.strip()` in Python, **Trim** in Excel) |
| `MinZ` and `MaxZ` in Network JSON edges are `±1.7976931348623157E+308` and areas are `0.0` | Placeholders, not data: see [Areas, volumes and section ranges in Network exports](#areas-volumes-and-section-ranges-in-network-exports) | Take areas and section ranges from `StructureSpatialCaches`, as the script does |
