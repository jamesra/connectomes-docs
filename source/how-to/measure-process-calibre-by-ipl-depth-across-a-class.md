---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/cell_skeleton.py (cell_skeleton, volume_radius_px: circle radius from VolumeShape's rim, outline radius sqrt(area / pi); build_tree rooted at the widest location)"
  - "connectomes-docs:media/scripts/ipl_depth.py (load_ipl, IPL.depth, volume_scale)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (class_cells: exact label match)"
  - "connectomes-docs:media/scripts/z_truncation.py (MIN_SOMA_UM = 2.0, the soma rule reused here)"
  - "Viking:AnnotationInterfaces/LocationType.cs (TypeCode: 0 point, 1 circle, 3 polyline, 4 polygon, 6 curve polygon)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Radius: sqrt(area / pi) for a shape with an area, half the length for a line)"
  - "connectomes-docs:source/explanation/annotation-conventions.md (a disc stays inside the plasma membrane; one outline round each whole profile)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); boundary markers; Structures, Locations and LocationLinks of every cell labelled GAC Aii and RodBC; 2026-12-07)"
  - "PubMed:21311605 (Anderson et al. 2011, RC1), 19855814 (Anderson et al. 2009, Viking)"
---

# Measure process calibre by IPL depth across a class

Measure how thick a class's processes are at each depth of the inner plexiform layer (IPL), one value per cell, and
check which drawn sizes you can trust. The code reads RC1's public OData service; no account and no Viking.

Process calibre (diameter) sets a compartment's axial resistance, which goes with one over the diameter squared, and
its membrane area. It also tells processes apart: an AII amacrine cell has thick lobular appendages in the OFF layers
and thin arboreal dendrites in the ON layers. In Viking a process's size is the {term}`location` drawn on each
{term}`section`: a circle or an outline. RC1's sections run parallel to the retinal layers (Anderson et al. 2011), so
a process that runs straight down through the IPL is cut across, and one that runs sideways is cut along its length.

## What the code measures

| Column | Means |
|---|---|
| `Diameter_um` | A circle's diameter, or for an outline the diameter of a circle with the same area (Viking's `Radius` for an outline, `Location.sql`), measured on the volume-space shape |
| `Shape` | `circle` or `outline`. Points and lines have no cross-section and are left out |
| `IPLDepth` | 0 at the INL/IPL border, 1 at the IPL/GCL border, at the location's own X and Y ([Place cells by depth in the retina](place-cells-by-depth-in-the-retina.md)) |
| `Tilt_deg` | The angle between the link to the parent location and the section axis: 0° for a process running straight across the sections, 90° for one running within a section |
| `InSoma` | Within 1.5 soma radii of the cell's widest location, when that is a soma (radius at least 2 µm, the rule of [Measure soma size per class](measure-soma-size-per-class.md)) |

Each cell's value is the median diameter of its circles in each depth band, so a cell traced on many sections counts
once ([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)). A
cell needs at least 10 circles in a band to count there.

## Why circles and outlines are kept apart

The annotation conventions say a circle stays inside the plasma membrane, and an outline goes round the whole
profile ([Annotation conventions](../explanation/annotation-conventions.md)). A round process cut at a slant shows an
oval profile: its short axis is the true diameter, its long axis grows with the slant. A circle inside it measures
about the short axis. An outline round it measures the oval's area, and the diameter of a circle of that area is
larger than the process: 1.4 times at 60° and twice at 75°. An outline round a fork or a swelling is larger again.
So the two shapes measure different things, and a class's value moves with the share of each.

## Measure two classes

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.

3. Start `python` in the folder and paste this. It downloads every cell's skeleton into `skeletons\` (about 4
   minutes for the 195 AII amacrine and rod bipolar cells) and prints the sized locations per class and shape:

   % check: run
   ```python
   import contextlib, io
   from pathlib import Path
   import numpy as np
   import pandas as pd
   from compare_cell_class import class_cells
   from cell_skeleton import cell_skeleton
   from ipl_depth import load_ipl, volume_scale

   SHAPES = {1: "circle", 4: "outline", 6: "outline"}  # sized shapes (LocationType.cs)
   SOMA_UM = 2.0                                        # a widest location at least this radius is a soma
   ipl, (sx, sy, sz) = load_ipl(), volume_scale()

   def class_rows(label):
       """One row per location of every cell of a class: diameter, shape, IPL depth, tilt of the link to its parent."""
       parts = []
       for cell in class_cells(label).index:
           with contextlib.redirect_stdout(io.StringIO()):
               swc = cell_skeleton(int(cell), Path("skeletons"))
           t = pd.read_csv(swc, comment="#", sep=" ", names=list("nTxyzRP"))
           t = t.merge(pd.read_csv(f"{swc.with_suffix('')}_nodes.csv")[["n", "LocationID", "TypeCode"]], on="n")
           up = t.set_index("n").reindex(t["P"])
           t["Tilt_deg"] = np.degrees(np.arctan2(np.hypot(t.x.values - up.x.values, t.y.values - up.y.values),
                                                 np.abs(t.z.values - up.z.values)))
           root = t.iloc[0]
           t["InSoma"] = (root.R >= SOMA_UM * 1000) & (np.sqrt((t.x - root.x)**2 + (t.y - root.y)**2 + (t.z - root.z)**2) < 1.5 * root.R)
           parts.append(t.assign(Cell=cell, Label=label))
       t = pd.concat(parts, ignore_index=True)
       t["VolumeX"], t["VolumeY"], t["Z"] = t.x / sx, t.y / sy, t.z / sz
       t = ipl.depth(t)
       t["Shape"], t["Diameter_um"] = t.TypeCode.map(SHAPES), 2 * t.R / 1000
       return t[t.Shape.notna() & (t.P != -1)]

   rows = pd.concat([class_rows("GAC Aii"), class_rows("RodBC")])
   ipl_rows = rows[rows.IPLDepth.between(0, 1) & ~rows.InSoma]
   print(ipl_rows.groupby(["Label", "Shape"]).agg(Cells=("Cell", "nunique"), Locations=("Cell", "size"),
                                                   MedianDiameter_um=("Diameter_um", "median")).round(2))
   ```

   The skeleton's radius is the volume-space radius ([Get a cell skeleton](get-a-cell-skeleton.md)). Labels must be
   spelled exactly as in RC1; copy them from [Query annotations with OData](query-annotations-with-odata.md).

4. Paste the depth profile: each cell's median circle diameter per fifth of the IPL, then the class's median and
   quartiles across cells. It writes `rc1_calibre_per_cell.csv`:

   % check: run
   ```python
   bands = [0, 0.2, 0.4, 0.6, 0.8, 1]
   names = ["0-0.2", "0.2-0.4", "0.4-0.6", "0.6-0.8", "0.8-1"]
   circles = ipl_rows[ipl_rows.Shape == "circle"].assign(
       Band=lambda d: pd.cut(d.IPLDepth, bands, labels=names, include_lowest=True))
   per_cell = circles.groupby(["Label", "Band", "Cell"], observed=True).Diameter_um.agg(Median="median", Locations="size")
   per_cell = per_cell[per_cell.Locations >= 10]
   per_cell.to_csv("rc1_calibre_per_cell.csv")
   profile = per_cell.groupby(["Label", "Band"], observed=True).Median.agg(
       Cells="size", Q1=lambda d: d.quantile(0.25), Median="median", Q3=lambda d: d.quantile(0.75))
   print(profile.round(2))
   ```

5. Paste the two checks: outline against circle on linked neighbours, by tilt, and the smallest circles:

   % check: run
   ```python
   parent = rows[["Cell", "n", "Shape", "Diameter_um"]].set_axis(["Cell", "P", "ParentShape", "ParentDiameter_um"], axis=1)
   mixed = ipl_rows.merge(parent, on=["Cell", "P"]).query("Shape != ParentShape").copy()
   mixed["Ratio"] = np.where(mixed.Shape == "outline", mixed.Diameter_um / mixed.ParentDiameter_um,
                             mixed.ParentDiameter_um / mixed.Diameter_um)  # outline / circle
   mixed["Tilt"] = pd.cut(mixed.Tilt_deg, [0, 30, 60, 90], labels=["0-30", "30-60", "60-90"], include_lowest=True)
   print(mixed.groupby(["Label", "Tilt"], observed=True).Ratio.agg(Pairs="size", MedianRatio="median").round(2))
   small = ipl_rows[ipl_rows.Diameter_um < 0.1]
   print(len(small), "locations under 0.1 um across, on", small.Cell.nunique(), "cells; e.g. locations",
         small.LocationID.head(3).tolist())
   ```

## Read the result

What RC1 showed (2026-12-07), soma locations and locations outside the IPL left out:

| Class | Shape | Cells | Locations | Median diameter |
|---|---|---|---|---|
| `GAC Aii` | circle | 73 | 51,761 | 0.73 µm |
| `GAC Aii` | outline | 14 | 1,927 | 1.18 µm |
| `RodBC` | circle | 119 | 37,423 | 0.92 µm |
| `RodBC` | outline | 14 | 46 | 1.27 µm |

Circle diameter per cell, median (quartiles across cells):

| IPL depth | `GAC Aii` cells | `GAC Aii` | `RodBC` cells | `RodBC` |
|---|---|---|---|---|
| 0-0.2 | 40 | 0.99 µm (0.72 to 1.23) | 103 | 0.84 µm (0.79 to 0.91) |
| 0.2-0.4 | 51 | 1.15 µm (0.90 to 1.36) | 105 | 0.82 µm (0.77 to 0.91) |
| 0.4-0.6 | 51 | 0.92 µm (0.66 to 1.19) | 109 | 0.89 µm (0.81 to 1.01) |
| 0.6-0.8 | 42 | 0.72 µm (0.56 to 0.82) | 107 | 0.91 µm (0.79 to 1.08) |
| 0.8-1 | 42 | 0.71 µm (0.63 to 0.81) | 107 | 1.19 µm (1.04 to 1.35) |

- **The profiles follow the anatomy.** AII processes are thickest in the OFF half (the lobular appendages) and thin
  in the ON half (the arboreal dendrites). A rod bipolar axon keeps about 0.85 µm down the IPL and widens near the
  GCL border, where its terminal swellings lie. Read a profile that does not fit the class's known shape as a
  tracing or labelling question before a biological one.
- **Circles do not move with tilt; outlines do.** Across all AII circles the median is 0.74, 0.74 and 0.72 µm for
  links at 0-30°, 30-60° and 60-90°. Where a circle and an outline sit on linked neighbours of the same process, the
  outline was wider by a median factor of 1.40 (23 pairs), 1.55 (85) and 2.56 (299) in those tilt bands on AII
  cells, and 1.25 to 1.37 on rod bipolar cells (43 pairs in all). Even the 0-30° factor is above what a slant alone
  gives, so outlines also go round forks and swellings. Use circles for calibre; report outlines apart, never pooled
  with circles.
- **Most cable runs at a slant.** Over half of the AII links (55 %) and about half of the rod bipolar links (49 %)
  run more than 60° from the section axis. An outline's equal-area diameter is not a calibre on such processes.
- **Very thin circles are worth a look.** 397 circles were under 0.1 µm across, on 60 cells. Some are runs on
  consecutive sections of one process (AII cell 223, sections 208 to 211, about 0.09 µm), which fits a real fine process;
  a lone one between larger neighbours is more likely a slip of the mouse. Open a few with
  [Find a cell](find-a-cell.md) before you trust axial resistances built on them.
- **Circles drawn too large** inflate a whole cell's values. Run
  [Find circles larger than their membrane](find-circles-larger-than-their-membrane.md) on cells whose band medians
  sit far above the class's.

## Use it

- **{term}`Compartmental models <compartmental model>`:** take the per-cell table into the choice of cells
  ([Choose cells for a compartmental model](choose-cells-for-a-compartmental-model.md)). A diameter 1.5 times too
  large gives a process less than half its true axial resistance.
- **Compare two classes:** use the per-cell medians in one band as the samples, as in
  [Compare two cell classes statistically](compare-two-cell-classes-statistically.md).
- **Report** the classes, the band edges, the minimum of 10 circles per band, that only circles were used, the soma
  rule, and the query date ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Limits

- **Annotation, not segmentation.** A circle is fitted by eye inside the membrane, so it is a lower estimate where a
  profile is oval; how far annotators agree on sizes is measured in
  [Measure how consistently annotators draw soma circles](measure-how-consistently-annotators-draw-soma-circles.md).
- **Tilt comes from the link to the parent location.** At a fork or a long tangential outline the centre moves, so
  a tilt can be large for that reason alone.
- **Depth uses registered positions**, not corrected ones
  ([Corrected positions in exports](../explanation/corrected-positions-in-exports.md)); RC1's stored volume positions
  are currently stale ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).
- **Tissue processing** shrinks and compresses tissue. Compare calibres within RC1; compare with live-cell or
  light-microscopy values with care.
- **Fragments count.** Cells with no soma in the volume still add their processes; leave them out with
  [Check that a class is complete before population statistics](check-that-a-class-is-complete-before-population-statistics.md)
  if your question is about whole cells.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'cell_skeleton'` (or `ipl_depth`, `compare_cell_class`) | A script is not in the folder | Download the three scripts (step 2) into the folder you started `python` in |
| `ValueError: No objects to concatenate` | No cell carries the label exactly | Copy the label from [Query annotations with OData](query-annotations-with-odata.md); labels are case- and space-sensitive |
| `ValueError: structure <ID> has no locations` | A cell with the label has no locations | Open it in Viking ([Find a cell](find-a-cell.md)); to skip it, add `if cell == <ID>: continue` as the first line of the loop in `class_rows` |
| `requests.exceptions.HTTPError: 5xx` | The OData server or the volume host is busy | Run step 3 again |

## References

- Anderson JR, Jones BW, Watt CB, et al. (2011) Exploring the retinal connectome. *Mol Vis* 17: 355-379.
  [PMC3036568](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/). The RC1 volume.
- Anderson JR, Jones BW, Yang JH, et al. (2009) A computational framework for ultrastructural mapping of neural
  circuitry. *PLoS Biol* 7(3): e1000074. [doi:10.1371/journal.pbio.1000074](https://doi.org/10.1371/journal.pbio.1000074).
  Viking and the annotation framework.
