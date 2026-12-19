---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/synapse_size_depth.py
  - connectomes-docs:media/scripts/ipl_depth.py
  - connectomes-docs:media/scripts/compare_cell_class.py
  - "Rehearsal 2026-12-12, RC1 OData after the volume-position update: synapse_size_depth.py --label \"GAC Aii\" --figure (figure and table redrawn)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureSpatialCache.sql"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (UpdateStructureSpatialCache trigger)"
  - "Viking:Servers/AnnotationDatabase/dbo/Functions/ufnStructureArea.sql"
  - "Viking:AnnotationInterfaces/LocationType.cs (TypeCode: 0 point, 1 circle, 3 polyline, 5 open curve)"
  - "PubMed:1460111 (Strettoi, Raviola and Dacheux 1992, J Comp Neurol: AII amacrine cell synapses, rabbit)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures labelled GAC Aii and their contact children, StructureSpatialCaches Area/MinZ/MaxZ, Locations TypeCode/VolumeX/VolumeY/Z, Scale(); Area checked against line length x 2.176 x 70 for synapses 844-855; 2026-12-06)"
---

# Measure synapse size and position across a class

Give every synapse and gap junction of an RC1 cell class its area and its depth in the inner plexiform layer (IPL),
then compare the contact types: where each sits in the IPL, and how large it is. The script reads the public OData
service; no account and no Viking.

Depth is the one from [Place cells by depth in the retina](place-cells-by-depth-in-the-retina.md) (0 at the border
with the {term}`inner nuclear layer`, 1 at the border with the {term}`ganglion cell layer`). Area is the one the
server keeps for every structure; [Annotation records](../reference/annotation-records.md) defines it.

The depth is computed from each contact's `VolumeX`, `VolumeY` and Z. The area is computed from the mosaic-space
lengths of its lines and does not use them.

## Measure the contacts of a class

1. Install the packages (`matplotlib` only draws the figure):

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`synapse_size_depth.py <../../media/scripts/synapse_size_depth.py>`,
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into one folder, and open a
   terminal there.
3. Run it for the AII amacrine cells (label `GAC Aii`):

   % check: run
   ```console
   python synapse_size_depth.py --label "GAC Aii" --out . --figure
   ```

   It takes about a minute. It prints one row per contact type and writes `rc1_GAC_Aii_contacts.csv` (one row per
   contact) and `rc1_GAC_Aii_contact_depth.png`.

Any label works; the labels and how many cells carry each are under "Find cells" in
[Query annotations with OData](query-annotations-with-odata.md).

```{figure} ../_static/figures/synapse-size/rc1_GAC_Aii_contact_depth.png
:alt: Three bar charts side by side, one per contact type of RC1's AII amacrine cells, each with IPL depth on the vertical axis (0, the INL border, at the top; 1, the GCL border, at the bottom; the IPL shaded grey) and the number of contacts on the horizontal axis. Conventional synapses form one peak in the outer third of the IPL. Postsynaptic sites are spread through the outer half and form a large peak near the GCL border. Gap junctions sit in the inner half, rising toward the GCL border. Each panel's title gives its number of contacts and median area in square micrometres.
:width: 100%

The contacts of RC1's AII amacrine cells by IPL depth, from `synapse_size_depth.py --label "GAC Aii" --figure`
(RC1 OData, 2026-12-12). Contact types with fewer than 10 contacts get no panel; they are still in the table.
```

## Read the table

| Column | Means |
|---|---|
| `Contacts`, `Cells` | Child structures of that type on the class's cells, and how many cells carry at least one. |
| `With area` | Contacts drawn only as lines, so their area means something. A contact drawn with a circle or point has no area (see below). |
| `Area P25`, `Area median`, `Area P75` | The area's quartiles, in µm². |
| `Depth P10`, `Depth median`, `Depth P90` | IPL depth of the contacts: the middle 80 % lies between P10 and P90. |

## What the result means for the circuit, and what it cannot show

In the AII example, conventional synapses (the AII cell's output onto cone bipolar cell axon terminals) sit in the
outer IPL. Postsynaptic sites (its inputs) and gap junctions (with cone bipolar cell axon terminals and other AII
cells) sit in the inner IPL, where rod bipolar cells end. This is the arrangement that serial-section reconstructions
of rabbit AII cells describe (Strettoi, Raviola and Dacheux 1992, *J Comp Neurol* 325: 152-168,
[PMID 1460111](https://pubmed.ncbi.nlm.nih.gov/1460111/),
[doi:10.1002/cne.903250203](https://doi.org/10.1002/cne.903250203)): the measurement recovers the layered wiring
of the rod pathway from RC1's annotations. A contact type at a depth where the class has no dendrites, or a handful
of contacts of a type the class should not make (a ribbon synapse on an amacrine cell, as the one in the example),
is worth opening in Viking before you count it.

The numbers do not show:

- **Strength.** Area is the size of the drawn contact, not its conductance or release; a larger gap junction or
  postsynaptic density is only a plausible sign of a stronger connection.
- **Partners.** The table counts contacts on the class's cells. Which cells sit on the other side is in the links
  ([Find the partner classes of a cell class](find-the-partner-classes-of-a-cell-class.md)).
- **Completeness.** Only annotated contacts count; a class traced to different extents gives different totals
  (see the per-cell advice below).

## Read the CSV

One row per contact, by structure ID (open it in Viking with [Find a cell](find-a-cell.md)):

| Column | Means |
|---|---|
| `Cell`, `Contact` | The cell it belongs to and its structure type. |
| `Locations`, `Sections` | Shapes drawn for it, and the section range it spans. |
| `Lines` | True when every shape is a line (a polyline or an open curve). |
| `Area_um2` | The server's `Area` in µm², or empty when `Lines` is false. |
| `IPLDepth` | Median depth of its shapes. |
| `NearestMarker_um` | Distance to the nearest boundary marker: large values mean the depth is extrapolated ("Read the fit" in [Place cells by depth in the retina](place-cells-by-depth-in-the-retina.md)). |

Statistics across cells should start from one value per cell (for example the median area per cell, with
`groupby("Cell")`), not the pooled rows: a fully traced cell has hundreds of contacts and would outweigh a fragment.
[Compare the cells of one class](../tutorials/compare-cells-of-one-class.md) shows how far each cell was traced.

## How the area is measured, and its limits

Annotators draw a synapse or gap junction as a line along the contact on each section it crosses. The server sums
the lengths of those lines (in the section's mosaic space, scaled to nm) and multiplies by the section thickness, so the area is the contact's surface, sampled
one section at a time. Three things follow:

- **Circles and points have no length.** For a contact drawn as a circle the server's sum is the circumference, and
  for a point 0. The script leaves both out (`Lines` false); check `With area` against `Contacts`.
- **Contacts lying flat in a section are undersized.** A contact that crosses the sections at a steep angle is
  sampled well; one that lies in the plane of a section shows as a short line on one or two sections, and its area is
  underestimated. Compare areas between classes whose contacts face the same way, or report sizes as a distribution
  rather than a mean.
- **Curves are measured on their control points**, not the smoothed curve Viking draws
  ([Annotation records](../reference/annotation-records.md)). For the short lines of a synapse the difference is
  small.

The area is kept up to date by the server each time a shape of the structure changes.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/synapse_size_depth.py
:language: python
:start-after: "# [contacts]"
:end-before: "# [/contacts]"
```

## Use the table in Python

Start `python` in the same folder and paste:

% check: run
```python
from ipl_depth import load_ipl
from synapse_size_depth import contact_table, summary

contacts = contact_table("CBb6", load_ipl(), ["Ribbon Synapse", "Gap Junction"])
print(summary(contacts))
ribbons = contacts[contacts["Contact"] == "Ribbon Synapse"]
print(ribbons.groupby("Cell")["Area_um2"].median().describe())
```

The last line gives one median ribbon area per CBb6 cell and describes their spread. The third argument picks the
contact types; leave it out for all of them.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'ipl_depth'` (or `compare_cell_class`) | A shared script is not in the folder | Download all three scripts into one folder (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs it | `python -m pip install matplotlib`, or run without `--figure` |
| `KeyError` with a structure type name | The name in the third argument is not an RC1 structure type | Use a name from [Structure types and links](../reference/structure-types-and-links.md), exactly as written |
| `With area` much smaller than `Contacts` | Many contacts of that type were drawn as circles | Report the share left out; the areas describe only the line-drawn contacts |
| Depths below 0 or above 1 | The contact lies outside the IPL, or far from the boundary markers | Check `NearestMarker_um` and open the contact in Viking |
