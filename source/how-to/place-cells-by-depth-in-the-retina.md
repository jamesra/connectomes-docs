---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/ipl_depth.py
  - connectomes-docs:media/scripts/compare_cell_class.py
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Z, VolumeX, VolumeY)"
  - "wired-em:src/sbfsem/analysis/boundary.py (the same INL and GCL marker types, 224 and 235; column and normal depth)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes, Scale(), Locations of the INL-IPL Boundary and IPL-GCL Boundary structures, Structures labelled CBb6 and CBa2 and their Ribbon Synapse children; 2026-12-06)"
---

# Place cells by depth in the retina

Give every annotation of a cell, or every synapse it makes, a depth in the inner plexiform layer (IPL) of RC1: 0 at
the border with the inner nuclear layer (INL), 1 at the border with the ganglion cell layer (GCL). Depth in the IPL
is how ON and OFF pathways are told apart, and how cell classes are compared across studies
([Webvision](https://www.webvision.pitt.edu/) explains the layers).

RC1's sections run roughly parallel to the retinal layers, so the section number `Z` is close to depth, but not equal
to it: the layers are tilted and curved through the volume, and a boundary crosses many sections. Annotators marked
the two IPL borders with structure types `INL-IPL Boundary` and `IPL-GCL Boundary` (see
[Structure types and links](../reference/structure-types-and-links.md)): each marker is a circle on one section where
the border runs. The script fits a smooth surface through each set of markers and measures each annotation against
the two surfaces. You need Python 3.10 or later; no account and no Viking.

## Measure depths

1. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` (it holds the shared query code)
   into one folder, and open a terminal there.
3. Measure the ribbon synapses of cell 180 (a CBb6 ON cone bipolar cell) and cell 172 (a CBa2 OFF cone bipolar
   cell):

   % check: run
   ```console
   python ipl_depth.py --cell 180 --cell 172 --child-type "Ribbon Synapse" --out .
   ```

   It prints how well the surfaces fit, the markers it left out, and each cell's median depth with the 10th and
   90th percentiles, then writes `rc1_ipl_depth.csv`: one row per location, with its depth. Cell 180's ribbons
   should sit in the inner part of the IPL (depth above 0.5) and cell 172's in the outer part (below 0.5), as ON and
   OFF bipolar cells do.

Leave out `--child-type` to measure every location of the cells (soma, dendrites and axon): somas in the INL get
negative depths and anything in the GCL depths above 1.

## Read the fit before you use the depths

The first table says how far to trust a depth:

| Column | Means |
|---|---|
| `Markers used`, `Left out` | Markers in the fit, and markers dropped because they lie far from the surface the others make (listed below the table with their structure and location IDs, so you can open them in Viking). |
| `Leave-one-out error (um)` | How far, along Z, each marker lies from the surface fitted without it: the uncertainty of a boundary's position between markers. |
| `Error / IPL thickness` | The same error as a share of the IPL: the uncertainty of a depth near that border. |

Each row of the CSV also has `NearestMarker_um`, how far the annotation is from the nearest marker of either border,
in X and Y. Where it is large the surfaces are extrapolated; leave those rows out or report them separately.

The other columns: `Depth_um` is the distance from the INL border along Z, `IPLThickness_um` the IPL's thickness
along Z at that point, and `IPLDepth` the first divided by the second.

## Compare whole classes

Start `python` in the same folder and paste:

% check: run
```python
from ipl_depth import load_ipl, cell_depths, per_cell
from compare_cell_class import class_cells

ipl = load_ipl()
on = per_cell(cell_depths(ipl, class_cells("CBb6").index.tolist(), child_type="Ribbon Synapse"))
off = per_cell(cell_depths(ipl, class_cells("CBa2").index.tolist(), child_type="Ribbon Synapse"))
print("CBb6:", len(on), "cells; median ribbon depth per cell:", on["Median"].median())
print("CBa2:", len(off), "cells; median ribbon depth per cell:", off["Median"].median())
```

`per_cell` gives one row per cell. Use it, not the pooled rows, for statistics across cells: a cell traced in full
has hundreds of ribbons and would outweigh a fragment. How far each cell was traced is in
[Compare the cells of one class](../tutorials/compare-cells-of-one-class.md).

## How the depth is computed

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/ipl_depth.py
:language: python
:start-after: "# [depth]"
:end-before: "# [/depth]"
:dedent: 4
```

- **Positions** are `VolumeX`, `VolumeY` and `Z`, scaled to µm with the volume's `Scale()`. `X` and `Y` are in
  each section's own mosaic and can't be compared across sections
  ([How annotations are stored](../explanation/annotation-data-model.md#mosaic-space-and-volume-space)).
  A depth is a fraction between two borders measured with the same positions, so an error of a few µm moves it by
  about that share of the IPL thickness (15.8 µm in the example above). Read it as a position in the layer.
- **Each surface** is a quadratic trend in X and Y, bent toward nearby markers (a Gaussian weighting `SMOOTH_UM` wide; the script's comment says how it was chosen),
  so it follows the local shape of the border without passing through every marker's hand-placement scatter.
- **Depth is measured along Z** at the annotation's own X and Y. Where the layers are tilted against the sections,
  a thickness along Z is longer than the true thickness, but the fraction between the borders changes little.
  [Wired](https://sbfsem-tools.com) can also measure along each surface's normal.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'compare_cell_class'` | The shared script is not in the folder | Download `compare_cell_class.py` next to `ipl_depth.py` (step 2) |
| `KeyError: 'Ribbon Synapse'` | The `--child-type` name is not a structure type in RC1 | Use a name from [Structure types and links](../reference/structure-types-and-links.md), exactly as written |
| A cell prints no row | It has no children of that type, or no locations | Check the cell in Viking, or run without `--child-type` |
| Depths below 0 or above 1 for synapses | The synapse lies outside the IPL, or far from markers (`NearestMarker_um` large) | Check the location in Viking before you use it |
| A marker in the "left out" list | It lies far from the surface the others make: on the wrong section, outside the volume, or of the wrong type | Open its location ID in Viking; tell the lab if it is wrong (see [Find a cell](find-a-cell.md)) |
