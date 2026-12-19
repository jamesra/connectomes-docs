---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/morphometrics.py
  - connectomes-docs:media/scripts/cable_distance.py
  - connectomes-docs:media/scripts/synapse_density.py
  - connectomes-docs:media/scripts/cell_skeleton.py
  - connectomes-docs:media/scripts/compare_cell_class.py
  - connectomes-docs:media/scripts/ipl_depth.py
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Terminal, OffEdge)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/LocationLink.sql"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); every cell labelled GAC Aii and CBb5: Locations, LocationLinks, StructureSpatialCaches; INL-IPL and IPL-GCL boundary markers; 2026-12-06)"
---

# Measure morphometrics across a class

Measure the shape of every cell of one RC1 class, one row per cell: traced cable, branch points, tips, Sholl
crossings and the size of the dendritic field. The script reads RC1's public OData service; no account and no
Viking.

Each measure comes from the cell's {term}`skeleton`: its {term}`location`s joined by {term}`location link`s, in
{term}`volume space`. Nothing is smoothed or resampled, so every number rests on what the annotators drew, and the
steps below check the three places where that matters: the root, short spurs, and unfinished cells.

## Measure one class

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`morphometrics.py <../../media/scripts/morphometrics.py>`,
   {download}`cable_distance.py <../../media/scripts/cable_distance.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.
3. Run it for RC1's AII amacrine cells (`GAC Aii`):

   % check: run
   ```console
   python morphometrics.py --label "GAC Aii" --out . --figure
   ```

   It reads each cell in turn (a few minutes for this class) and prints one line per cell, then a table sorted by
   cable. It writes:

   | File | Holds |
   |---|---|
   | `rc1_GAC_Aii_morphometrics.csv` | One row per cell: the measures below. |
   | `rc1_GAC_Aii_sholl.csv` | One row per cell and Sholl radius: `Crossings`. |
   | `rc1_GAC_Aii_hulls.csv` | Each cell's field outline, for [Measure dendritic field coverage and tiling](measure-dendritic-field-coverage-and-tiling.md). |
   | `rc1_GAC_Aii_morphometrics.png` | The figure below. |

4. **Check the roots** (next section) before you use any number.

For a bipolar cell, measure only its axon terminal in the {term}`IPL` by adding `--depth-range 0 1.2` (IPL depth 0
is the INL/IPL border, 1 the IPL/GCL border; see [Place cells by depth in the retina](place-cells-by-depth-in-the-retina.md)).
Cable, branch points, tips and the field then count only the part of the cell in that range:

% check: skip runs the same code as step 3 for another class; the comparison how-to runs it
```console
python morphometrics.py --label CBb5 --depth-range 0 1.2 --out .
```

(morphometrics-check-the-roots)=

## Check the roots

Every distance, the Sholl spheres and the soma rule for branch points are measured from the cell's root. The root
is the cell's **widest location**, the same rule as in [Get a cell's skeleton](get-a-cell-skeleton.md). On a cell
whose soma was traced inside the volume that is a soma section. It is **not always the soma**: a fragment, or a cell
whose soma lies outside the volume, roots at its thickest process, and a swollen terminal or varicosity can be
wider than a soma that was traced with small circles.

Start `python` in the folder and list the cells whose root is narrower than a soma:

% check: run
```python
import pandas as pd
cells = pd.read_csv("rc1_GAC_Aii_morphometrics.csv", index_col="Cell")
print(cells.loc[cells["RootRadius_um"] < 2.5, ["RootLocation", "RootRadius_um", "RootZ", "Cable_um"]])
```

An AII soma is several µm in radius (`RootRadius_um` of the well-traced cells); a root of 1 µm or less is a
process. Bipolar cells show the other case: several RC1 `CBb5` cells root in their axon terminal (`RootZ` near the
GCL end of the volume, radius about 1 µm), because no location of the soma is wider than the terminal's swellings. Type the `RootLocation` into Viking ([Find a cell](find-a-cell.md)) and look. If the soma is in the volume,
run the cell again from a soma location with `--root CELL:LOCATION` (repeat the option for more cells). If the soma
is outside the volume, the cell has no soma to measure from: leave it out of soma-based measures (path length, Sholl,
branch order) and say so.

## What each column means

| Column | Means |
|---|---|
| `RootLocation`, `RootRadius_um`, `RootX_um`, `RootY_um`, `RootZ` | The location measured from, its radius, its position (µm) and section. |
| `Cable_um` | Traced process, the sum of the link lengths (µm). |
| `BranchPoints` | Locations outside the soma where at least two branches carry `--min-branch` µm of cable or more. |
| `Tips` | Ends of branches, after side branches shorter than `--min-branch` are dropped. |
| `UnmarkedEnds` | Every end of the traced skeleton, spurs included, with no end mark (`Terminal`, `OffEdge` or an end tag). |
| `MaxPath_um` | The longest path from the root along the cable (whole cell). |
| `ShollMax`, `ShollMaxRadius_um` | The most Sholl crossings, and the sphere radius where they occur (whole cell). |
| `FieldArea_um2`, `FieldDiameter_um` | The convex hull of the skeleton seen en face, and the diameter of a circle of the same area. |
| `Locations`, `LeftOutLocations` | Locations of the cell, and those on pieces no link joins to the skeleton (not measured). |
| `MinZ`, `MaxZ`, `OffEdge` | First and last section, and locations marked where the process leaves the volume. |

```{figure} ../_static/figures/morphometrics/rc1_GAC_Aii_morphometrics.png
:alt: Two plots side by side. Left, Sholl crossings against distance from the root, one thin blue line per AII cell and a thick black median line; the lines rise to a peak near the root and fall to zero within about 50 micrometres. Right, field diameter against traced cable, one point per cell: hollow grey circles for short cables, filled orange squares for longer ones, rising together. Numbers in the text version below.
:width: 100%

RC1 AII amacrine cells (`GAC Aii`): Sholl crossings per cell (left) and field diameter against traced cable (right),
from `morphometrics.py --label "GAC Aii" --figure` (RC1 OData, 2026-12-06).
```

Text version: Two plots side by side. Left, Sholl crossings against distance from the root, 0 to about 125 micrometres, one thin blue line per AII cell with at least 100 micrometres of cable (41 cells), and a thick black median line. Most lines rise to a peak between 10 and 20 micrometres, some as high as 30 to 39 crossings, and fall to zero by about 40 to 55 micrometres; the median peaks at about 12 crossings at 15 micrometres. One line continues at one crossing out to 120 micrometres. Right, field diameter against traced cable, one point per cell: hollow grey circles for the 33 cells with under 100 micrometres of cable, crowded near the origin below 16 micrometres; filled orange squares for the 41 cells with more, rising from about 12 micrometres of field at 120 micrometres of cable to 50 to 68 micrometres of field at 700 to 1300 micrometres of cable.

## Branch points and the spur threshold

Annotators draw short side stubs: a location placed beside the process, the start of a branch nobody followed, a
spine. Each would count as a branch point and add a tip. The script counts a branch point only where **at least two
branches carry 2 µm of cable or more** (`--min-branch`, default 2), and drops shorter side branches before it counts
tips. Inside the soma (within the root's radius of the root) nothing counts as a branch point: the soma is a stack of
shapes and processes leave it from different sections. The rule is the one in
[Measure distance along the cable](measure-distance-along-the-cable.md).

The counts depend on that threshold, and `UnmarkedEnds` shows how many spurs there are: it counts every end before
the threshold is applied, and on the well-traced AII cells it is often two or three times `Tips`. Run the class again with no threshold and
with a larger one, and compare:

% check: skip runs the same code as step 3 twice more, with other thresholds
```console
python morphometrics.py --label "GAC Aii" --min-branch 0 --out nothreshold
python morphometrics.py --label "GAC Aii" --min-branch 5 --out threshold5
```

On the largest AII cells the number of branch points changes several-fold between 0 and 5 µm. Report branch points
and tips with the threshold you used, and compare classes only at the same threshold. Cable, field and Sholl
crossings do not depend on it.

## Sholl crossings

The script centres spheres on the root every 5 µm and counts how many times the cable crosses each. The curve shows
where a cell puts its branches: on the AII cells the crossings peak 10 to 20 µm from the root and few cross beyond
50 µm. To tell which part of the cell a peak is in (lobular appendages or arboreal dendrites), measure the cell by
depth as in [Place cells by depth in the retina](place-cells-by-depth-in-the-retina.md). A line that runs far beyond the others (in the
figure, one cell with a single crossing out to 120 µm) is a single long process; AII cells have no axon, so open it
in Viking and check that the process belongs to the cell. The spheres are 3-D, so for a cell that runs down through the IPL (a
bipolar cell from its soma in the INL to its terminal) the first radii follow the axon, not the field. To compare
fields, use the field columns.

Read the Sholl table per cell and take a per-cell value, such as the radius of the peak, for class statistics:

% check: run
```python
sholl = pd.read_csv("rc1_GAC_Aii_sholl.csv")
big = cells[cells["Cable_um"] >= 100].index
print(sholl[sholl["Cell"].isin(big)].pivot_table(index="Radius_um", columns="Cell", values="Crossings")
      .fillna(0).median(axis=1).head(12))
```

(morphometrics-dendritic-field)=

## The dendritic field

The field is the convex hull of every location of the skeleton, projected onto the section plane. RC1's sections
are cut parallel to the retinal layers, so that projection is the en-face view of the retina, the one used for
dendritic field size and tiling. With `--depth-range` only the part in the range is used, which is what you want for
a bipolar cell's axon terminal or one stratum of an amacrine cell.

A convex hull is an upper bound on the area the cell samples: it includes the gaps between branches, and one long
branch stretches it. `FieldDiameter_um` is the diameter of a circle with the hull's area, a common way to quote
field size. A cell cut by the edge of the volume has a truncated field; its `OffEdge` count is above 0, or its
field touches the edge of the traced region.

## Keep the cells the measure can support

A fragment has a small field, few branch points and little cable because it was barely traced, not because the cell
is small. In the figure the cells split into fragments of a few µm and cells with hundreds of µm of cable; a class
median taken over both describes the tracing. Among the well-traced cells, too, the field grows with the traced
cable: part of the spread in field size is how far each cell was followed, so a class's field size from a partly
traced sample is a lower bound. Decide the inclusion rule before you look at the measure, from evidence about the
tracing, and report it:

% check: run
```python
keep = cells[(cells["Cable_um"] >= 100) & (cells["RootRadius_um"] >= 2.5)]
print(len(keep), "of", len(cells), "cells kept")
print(keep[["Cable_um", "BranchPoints", "Tips", "FieldDiameter_um", "ShollMax"]].describe().round(1))
```

[Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md) explains why
each cell is one sample and how to choose the cells.
[Compare two cell classes statistically](compare-two-cell-classes-statistically.md) tests a difference between two
classes on these tables.

## Limits

- **As complete as the tracing.** An untraced branch is missing from cable, branch points, tips, Sholl crossings and
  field. A cell with many `UnmarkedEnds` was possibly not finished; check a few ends in Viking.
- **Unlinked pieces are left out.** Their locations are counted in `LeftOutLocations`, not measured.
- **Cable is an upper estimate.** Each section's shape is placed by hand, so the path zig-zags a little between
  sections ([Get a cell's skeleton](get-a-cell-skeleton.md)).
- **Depth is quantized** to the section thickness (70 nm in RC1); a process running in the section plane has no
  locations between sections, so its cable is the straight line between them.
- **No dendrite or axon types.** Viking does not record which process is which; use `--depth-range` to pick the part
  of the cell you mean.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'cable_distance'` (or another script) | A shared script is not in the folder | Download all six scripts into one folder (step 2) |
| `error: no cell is labelled 'Aii'; labels must match exactly, including case and spaces` | The label is not an RC1 label | Use the exact label, e.g. `"GAC Aii"`; the list is under "Find cells" in [Query annotations with OData](query-annotations-with-odata.md) |
| `cell <id>: no linked locations, left out` | The cell has one location, or none linked | Nothing to measure; it is a placeholder or an unlinked fragment |
| `ValueError: location <id> is not on the cell's linked skeleton` | The `--root` location is on another cell or an unlinked piece | Pick a soma location of the main piece |
| A cell with a field of a few µm and a large `Cable_um` | Most of the cable runs along Z (an axon or a soma stack) | Expected for a cell seen end-on; use `--depth-range` for the part you mean |
