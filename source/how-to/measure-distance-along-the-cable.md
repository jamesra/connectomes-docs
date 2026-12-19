---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/cable_distance.py
  - connectomes-docs:media/scripts/synapse_density.py
  - connectomes-docs:media/scripts/cell_skeleton.py
  - connectomes-docs:media/scripts/compare_cell_class.py
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/LocationLink.sql"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (cell 410: Scale(), Structures(410)/Locations, Structures(410)/LocationLinks, child Structures and their Locations, NetworkLinks(IDs=[410],Hops=0); 2026-12-06)"
---

# Measure distance along the cable

Measure how far each synapse and gap junction of a cell sits from the soma along its processes ({term}`path distance`), and
at what branch order, from the cell's {term}`skeleton`. The script reads RC1's public OData service; no account and
no Viking.

Path distance is what matters for signal flow: a synapse 60 µm out along a thin dendrite is electrically further from
the soma than one 25 µm away in a straight line. The skeleton gives it directly, because every {term}`location link`
is a stretch of traced process.

## Measure one cell

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`cable_distance.py <../../media/scripts/cable_distance.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it for cell 410, the AII amacrine cell on the [home page](../index.md):

   % check: run
   ```console
   python cable_distance.py --cell 410 --out . --figure
   ```

   It takes under a minute. It prints the root it measured from, the cable length, the number of branch points, a
   table per contact type, the cable and contacts per branch order and per 5 µm of path distance, and writes
   `rc1_cell410_cable_distance.csv`, `rc1_cell410_cable_nodes.csv` and `rc1_cell410_cable_distance.png`.

4. **Check the root.** The first line names the root location, the point every distance is measured from. By
   default it is the widest location of the cell, which on a cell with its soma in the volume is in the soma. Type
   the location ID into Viking ([Find a cell](find-a-cell.md)) and look. If it is not in the soma (a swollen
   terminal, or a cell whose soma lies outside the volume), pick a location in the soma and run again with
   `--root <location ID>`. A cell with no soma in the volume has no soma distance: measure from where the process
   enters the volume and say so.

## What the script does

1. It builds the skeleton as [Get a cell's skeleton](get-a-cell-skeleton.md) does and places every contact (a
   child structure of a synapse, postsynaptic or gap junction type) on the nearest point of it, as
   [Measure synapse density along a cell](measure-synapse-density-along-a-cell.md) does.
2. It walks out from the root along the links, adding up segment lengths in {term}`volume space`, in µm. That sum
   at each point is its **path distance**. The straight line from the root is kept as well, for comparison.
3. It counts **branch points** between the soma and each point. The result is the point's **branch order**: 0 on a
   process that leaves the soma, 1 after the first branch point, and so on.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/cable_distance.py
:language: python
:start-after: "# [walk]"
:end-before: "# [/walk]"
```

Two rules keep annotation detail out of the branch order:

- **Inside the soma there are no branch points.** The soma is traced as a stack of shapes, one per section, and
  processes leave it from different sections. Locations within the root's radius of the root count as soma.
- **A short spur is not a branch.** A location linked sideways, or a stub an annotator started, would add a branch
  point and raise the order of everything beyond it. A branch point counts only where at least two branches carry
  `--min-branch` µm of cable (default 2).

## Read the result

`rc1_cell410_cable_distance.csv` has one row per contact:

| Column | Means |
|---|---|
| `ID`, `Contact` | The contact's structure ID (open it in Viking) and type. |
| `PathFromSoma_um` | µm along the skeleton from the root to the point of the process nearest the contact. |
| `StraightFromSoma_um` | µm in a straight line from the root to the contact. |
| `BranchOrder` | Branch points between the soma and the contact; `-1` for a contact not counted. |
| `Counted` | `False` for a contact on an unlinked piece of the cell or far outside the process; it gets no distance. |
| `Linked`, `Gap_um`, `NearUnmarkedTip`, `OnUnlinkedPiece` | As in [Measure synapse density along a cell](measure-synapse-density-along-a-cell.md). |

`rc1_cell410_cable_nodes.csv` has one row per location of the skeleton with the same distances and order, plus
`SegmentToParent_um`, the cable between it and the next location toward the soma. Summing that column over a range
of distance or order gives the cable in that range.

```{figure} ../_static/figures/cable-distance/rc1_cell410_cable_distance.png
:alt: Two bar charts sharing a horizontal axis of path distance from the soma in 5 micrometre bins. Top, grey bars of traced cable per bin, peaking in the middle of the range. Bottom, three bars per bin counting contacts: postsynaptic sites (solid blue), gap junctions (orange, hatched) and conventional synapses (green, dotted). Postsynaptic sites and gap junctions peak together; conventional synapses are spread more evenly. Numbers in the text version below.
:width: 90%

AII amacrine cell 410: cable and contacts by path distance from the soma, from
`cable_distance.py --cell 410 --figure` (RC1 OData, 2026-12-06).
```

Text version: Two bar charts sharing a horizontal axis of path distance from the soma, 0 to 100 micrometres, in 5 micrometre bins. Top, grey bars of traced cable per bin: under 35 micrometres of cable per bin up to 35 micrometres from the soma, rising to about 160 micrometres per bin between 55 and 75 micrometres, then falling to the last bin at 95. Bottom, three bars per bin counting contacts: postsynaptic sites (solid blue), gap junctions (orange, hatched) and conventional synapses (green, dotted). Postsynaptic sites peak between 55 and 75 micrometres. Gap junctions start at about 40 micrometres and follow the same peak. Conventional synapses are spread more evenly from about 10 micrometres outward, with a group between 35 and 40.

Read the two panels together. A peak of contacts where the cable also peaks is a peak of cable, not of synapses.
Divide by the cable to compare distances; start `python` in the folder and paste:

% check: run
```python
import numpy as np
import pandas as pd
nodes = pd.read_csv("rc1_cell410_cable_nodes.csv")
contacts = pd.read_csv("rc1_cell410_cable_distance.csv")
contacts = contacts[contacts["Counted"]]
bins = np.arange(0, nodes["PathFromSoma_um"].max() + 10, 10)
cable = nodes.groupby(pd.cut(nodes["PathFromSoma_um"], bins), observed=False)["SegmentToParent_um"].sum()
count = contacts.pivot_table(index=pd.cut(contacts["PathFromSoma_um"], bins), columns="Contact",
                             values="ID", aggfunc="count", observed=False).fillna(0)
print(count.div(cable, axis=0).round(2).assign(Cable_um=cable.round(0)))
```

Each row is contacts per µm of cable in a 10 µm band of path distance. Bands with little cable give noisy ratios;
read the `Cable_um` column before the ratio.

On cell 410 the gap junctions all sit beyond about 40 µm of path, on the arboreal dendrites in the inner IPL,
while conventional synapses start within 10 µm of the soma. In a straight line the same gap junctions are only
about 25 µm away (`StraightFromSoma_um`): the dendrites run down through the IPL and then spread sideways. That is
the AII cell's lobular and arboreal division
([Webvision](https://www.webvision.pitt.edu/)), seen as distance along the cell rather than depth.

## Check how much the branch order depends on the threshold

Path distance does not depend on `--min-branch`; branch order does. Run the cell with no threshold and with a
larger one, and compare the first line of each:

% check: skip runs the same code as step 3 twice more, with other thresholds
```console
python cable_distance.py --cell 410 --min-branch 0 --out nothreshold
python cable_distance.py --cell 410 --min-branch 5 --out threshold5
```

On cell 410 the number of branch points changes several-fold between 0 and 5 µm. Report branch order only
with the threshold you used, compare orders between cells only at the same threshold, and prefer path distance when
either would answer the question.

## Limits

- **Distances are as complete as the tracing.** A contact on a piece the annotators never linked to the rest gets no
  distance (`Counted` is `False`); [Get a cell's skeleton](get-a-cell-skeleton.md) lists those pieces.
- **Path length is an upper estimate.** Each section's shape is placed by hand, so the path zig-zags a little
  between sections, and the measured path is a little longer than the process. The error adds up along the path,
  so compare distances measured the same way.
- **The root is a point, not the soma surface.** Distances include the way from the centre of the soma to its edge
  (the root's radius, printed on the first line). Subtract it if you need distance from the soma surface.
- **Branch order counts traced branches.** A branch that was never traced, or leaves the volume, is missing from
  every count beyond it.

To compare many cells, run the script per cell and keep one value per cell (for example the median path distance
of its ribbon synapses), not the pooled contacts:
[Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md) explains why.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'synapse_density'` (or `cell_skeleton`, `compare_cell_class`) | A shared script is not in the folder | Download all four scripts into one folder (step 2) |
| `ValueError: structure <id> has no linked locations; use the cell's ID` | The ID is a synapse or a one-location structure | Use the cell's ID (a synapse's `ParentID`) |
| `ValueError: location <id> is not on the cell's linked skeleton` | The `--root` location belongs to another cell or to an unlinked piece | Pick a soma location of the main piece; `rc1_cell<ID>_cable_nodes.csv` lists them |
| `requests.exceptions.HTTPError: 404 Client Error` | No structure with that ID | Check the ID in Viking or with [Query annotations with OData](query-annotations-with-odata.md) |
| Synapses at a path distance under 1 µm | The root is not in the soma (step 4) | Run again with `--root` |
