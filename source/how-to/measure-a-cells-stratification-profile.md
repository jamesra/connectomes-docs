---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/stratification.py
  - connectomes-docs:media/scripts/ipl_depth.py
  - connectomes-docs:media/scripts/synapse_density.py (load_skeleton, CellSkeleton.mid_volume)
  - connectomes-docs:media/scripts/cell_skeleton.py
  - connectomes-docs:media/scripts/compare_cell_class.py
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Z, VolumeX, VolumeY)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/LocationLink.sql"
  - "Rehearsal 2026-12-12, RC1 OData after the volume-position update: stratification.py --label CBb3 --label CBb4 --label CBb5 --label CBb6 --figure"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); INL-IPL and IPL-GCL Boundary markers; every cell labelled CBb3, CBb4, CBb5 and CBb6: Locations, LocationLinks; 2026-12-06)"
---

# Measure a cell's stratification profile

Measure how a cell's traced cable is spread through the depth of the inner plexiform layer (IPL) of RC1, compare
the profiles of whole classes, and find the depths two classes share. No account and no Viking.

Where a cell's processes run in the IPL decides which other cells it can contact: ON and OFF pathways, and the
bipolar cell types within each, end at different depths ([Webvision](https://www.webvision.pitt.edu/) explains the
layers). [Place cells by depth in the retina](place-cells-by-depth-in-the-retina.md) gives each annotation or synapse
a depth. This page goes one step further: it weights each depth by the length of cable there, so a cell gets a
**profile**, the share of its IPL cable in each depth bin, that can be averaged over a class and compared between
classes.

## Measure two classes

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`stratification.py <../../media/scripts/stratification.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.
3. Measure RC1's CBb5 and CBb6 ON cone bipolar cells:

   % check: run
   ```console
   python stratification.py --label CBb5 --label CBb6 --out . --figure
   ```

   It reads each cell in turn (about a second per cell), then prints one row per cell, the mean profile of each
   class, and the strata the two classes share. It writes:

   | File | Holds |
   |---|---|
   | `rc1_CBb5_CBb6_strata.csv` | One row per cell and depth bin: `Cable_um`, and `Share`, that cable as a share of the cell's IPL cable. |
   | `rc1_CBb5_CBb6_strata_cells.csv` | One row per cell: the summary columns below. |
   | `rc1_CBb5_CBb6_strata_classes.csv` | One row per class and bin: `Cells`, `Mean`, `Q25`, `Q75`. |
   | `rc1_CBb5_CBb6_strata.png` | The class profiles, drawn as in the figure below. |

Repeat `--label` for more classes, and use `--cell <ID>` (repeatable) for single cells, labelled or not; each
`--cell` is reported as its own group.

## What each cell's row means

| Column | Means |
|---|---|
| `Class` | The label the cells were collected by, or `cell <ID>`. |
| `Cable_um`, `IPLCable_um` | The whole linked skeleton, and the part between IPL depths 0 and 1 (µm). |
| `AboveIPL_um`, `BelowIPL_um` | Cable on the INL side (depth below 0) and on the GCL side (above 1). |
| `Centroid` | Mean IPL depth of the cell's IPL cable, weighted by length. |
| `P10`, `P90` | Depths above which 90 % and 10 % of that cable lies: the band the cell spans. |
| `Peak` | Middle of the bin with the most cable. |
| `FarFromMarkers %` | Share of the IPL cable more than 20 µm from every boundary marker, where the depth surfaces are extrapolated. |

Each link of the {term}`skeleton` counts at the depth of its midpoint, with its full length. Depth 0 is the INL/IPL
border and 1 the IPL/GCL border; how the borders are fitted, and how far to trust them, is in
[Place cells by depth in the retina](place-cells-by-depth-in-the-retina.md).

## Compare class profiles

```{figure} ../_static/figures/stratification/rc1_CBb3_CBb4_CBb5_CBb6_strata.png
:alt: Four panels side by side, one per ON cone bipolar class: CBb3, CBb4, CBb5 and CBb6. In each, IPL depth runs down from the INL border at 0 to the GCL border at 1; the horizontal axis is the share of the class's IPL cable. A thick line is the class mean and a pale band the middle half of the cells. Each class has one peak, deeper from CBb3 to CBb6. Numbers in the text version below.
:width: 100%

Mean stratification profiles of RC1's ON cone bipolar classes (line) with the middle half of the cells (band), in
bins of 0.05 of the IPL. From `stratification.py --label CBb3 --label CBb4 --label CBb5 --label CBb6 --figure`
(RC1 OData, 2026-12-12).
```

Text version: Four panels side by side, one per RC1 ON cone bipolar class: CBb3, CBb4, CBb5 and CBb6. In each, IPL depth runs down the page from 0 (INL border, top) to 1 (GCL border, bottom), and the horizontal axis is the share of the class's IPL cable, 0 to about 0.35. A thick line gives the class mean and a pale band the middle half of the cells. All four have a thin tail near zero in the outer IPL and one peak. CBb3 peaks at about 0.6 to 0.65 and is the broadest; CBb4 peaks at about 0.6 to 0.65 and is narrower; CBb5 peaks at about 0.75 to 0.8; CBb6 peaks deepest, at about 0.8 to 0.85, and ends sharply before 0.95.

Where each class makes and receives synapses within these strata: [Compare a class's synapse depths with its arbor](compare-synapse-depths-with-the-arbor.md).

The class profile is the mean of the cells' own profiles over the cells with at least 50 µm of cable in the IPL
(`MIN_IPL_CABLE_UM`). Every cell counts once, whatever its size, so a fully traced cell does not outweigh a
fragment; [Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)
explains why the cell is the unit. To test whether two classes differ, take one value per cell (`Centroid`,
`P10`, `P90` or `Peak` from the cells file) into
[Compare two cell classes statistically](compare-two-cell-classes-statistically.md).

To load the tables in Python, start `python` in the folder and paste:

% check: run
```python
import pandas as pd
cells = pd.read_csv("rc1_CBb5_CBb6_strata_cells.csv", index_col="Cell")
print(cells.groupby("Class")[["Centroid", "P10", "P90"]].median())
classes = pd.read_csv("rc1_CBb5_CBb6_strata_classes.csv")
print(classes.pivot(index="Bin", columns="Class", values="Mean").round(3))
```

## Find shared strata

The last printed table compares every pair of classes:

| Column | Means |
|---|---|
| `Overlap` | The sum, over bins, of the smaller of the two mean shares: 0 when the classes use no common depth, 1 when their profiles are the same. |
| `Shared bins` | The bins where both classes put at least 10 % of their IPL cable (`SHARED_SHARE`). |

Shared strata are where processes of the two classes run side by side, so they are where the two can contact each
other or a common partner. They are not evidence of a connection: whether the cells synapse is in the links, see
[Find the partner classes of a cell class](find-the-partner-classes-of-a-cell-class.md). Two classes with a high
overlap can still be told apart by their partners or their molecular signature
([View molecular channels](view-molecular-channels.md)).

## Read a profile with care

- **The profile counts cable, not synapses.** A bipolar cell's axon descends through the outer IPL to its terminal,
  and each bin it crosses gets the axon's length there: that is the thin tail near the INL in the figure, and why
  `P10` can be low on a cell with a long axon. `Peak` and `Centroid` are less affected. For where the cell makes its
  synapses, measure them directly with `--child-type "Ribbon Synapse"` in
  [Place cells by depth in the retina](place-cells-by-depth-in-the-retina.md).
- **Bins are 0.05 of the IPL wide** (`STRATUM_BIN`). The fitted borders are uncertain by about 0.04 of the IPL's
  thickness on RC1 (the leave-one-out error `ipl_depth.py` prints), so finer bins would show the fit's error, not
  the cell. A section is a much smaller step than a bin.
- **The profile is as complete as the tracing.** A cell traced only near its soma has a profile of its axon. Check
  `IPLCable_um` against the class, and how far each cell was traced
  ([Compare the cells of one class](../tutorials/compare-cells-of-one-class.md)), before reading a profile.
- **Unlinked pieces are left out**, as in every skeleton measure
  ([Get a cell's skeleton](get-a-cell-skeleton.md)).
- **Positions are registered, not corrected.** The script reads `VolumeX`, `VolumeY` and `Z` from OData
  ([Corrected positions in exports](../explanation/corrected-positions-in-exports.md)); a correction moves
  locations in X and Y only, so it changes depths very little.
- **RC1 only.** The IPL borders are marked only in RC1.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'synapse_density'` (or `ipl_depth`, `cell_skeleton`, `compare_cell_class`) | A shared script is not in the folder | Download all five scripts into one folder (step 2) |
| `stratification.py: error: no cell is labelled 'CBB5'; labels must match exactly, including case and spaces` | The label is not spelled as in RC1 | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md) |
| `stratification.py: error: give at least one --label or --cell` | No cells were named | Add `--label` or `--cell` |
| `cell <ID>: no linked locations, left out` | The structure has no location links: a synapse, or a cell drawn on one section | Use the cell's ID; open it in Viking ([Find a cell](find-a-cell.md)) |
| A class profile has fewer cells than the class | Cells with under 50 µm of IPL cable are left out of the class profile | They are still in the per-cell files; check their tracing |
| A large `FarFromMarkers %` | The cell lies where few boundary markers were placed | Report its depths separately, or leave the cell out |
