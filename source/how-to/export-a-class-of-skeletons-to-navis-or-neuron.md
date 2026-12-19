---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/cell_skeleton.py (cell_skeleton, build_tree root rule and depth-first rows, fill_point_radii, check_swc, soma_merged)
  - connectomes-docs:media/scripts/compare_cell_class.py (class_cells)
  - connectomes-docs:media/scripts/ipl_depth.py (load_ipl, IPL.depth, IPL.scale)
  - "Viking:AnnotationInterfaces/LocationType.cs (Point has no size)"
  - "navis 1.12 (read_swc units and fmt, convert_units; ids are strings)"
  - "NEURON import3d.hoc (Import3d_SWC_read, Import3d_GUI.instantiate; not run here: no Windows wheel)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); every cell labelled CBb6: Locations, LocationLinks; IPL boundary markers; 2026-12-06)"
---

# Export a class's skeletons to navis or NEURON

Write the skeleton of every cell of one RC1 class as SWC files in micrometres, check where each one is rooted, and
load them in [navis](https://navis-org.github.io/navis/) or [NEURON](https://www.neuronsimulator.org/). No
account and no Viking.

[Get a cell's skeleton](get-a-cell-skeleton.md) explains one cell's SWC file: one row per {term}`location`, joined by
{term}`location link`s, in nanometres, rooted at the cell's widest location. A bulk export adds three things that
matter once many cells go into a model or a statistic: the unit change to micrometres, a check of every root, and a
record of which cells were written and which were not.

## Write the class

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas navis grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.
3. Start `python` in the folder and write one nanometre SWC per cell of the class (RC1's CBb6 ON cone bipolar cells
   here; about a second per cell):

   % check: run
   ```python
   from pathlib import Path
   import pandas as pd
   from cell_skeleton import cell_skeleton
   from compare_cell_class import class_cells

   label = "CBb6"
   folder = Path(f"rc1_{label}_swc")
   written, failed = [], {}
   for cell in class_cells(label).index:
       try:
           cell_skeleton(cell, folder)
           written.append(cell)
       except ValueError as error:  # no locations, or not one valid tree
           failed[cell] = str(error)
   print(len(written), "cells written; not written:", failed)
   ```

   Each cell prints its rows, cable and what was left out (unlinked pieces, loop links). Keep `failed`: a cell left
   out of a model is a choice to report.

## Check the roots

A skeleton's root is the cell's widest location ([Get a cell's skeleton](get-a-cell-skeleton.md)). That is in the
soma only when the soma was traced in the volume and is wider than everything else. A soma never lies inside the
inner plexiform layer (IPL), so a root there is a process: often a bipolar cell's axon terminal, or a varicosity.
List each root's IPL depth (0 at the INL border, 1 at the GCL border; see
[Place cells by depth in the retina](place-cells-by-depth-in-the-retina.md)) and radius:

% check: run
```python
from ipl_depth import load_ipl

ipl = load_ipl()
columns = ["n", "T", "x", "y", "z", "R", "P"]
first = pd.DataFrame([pd.read_csv(folder / f"rc1_cell{cell}.swc", sep=" ", comment="#", names=columns).iloc[0]
                      for cell in written], index=pd.Index(written, name="Cell"))
roots = ipl.depth(pd.DataFrame({"VolumeX": first["x"] / ipl.scale[0], "VolumeY": first["y"] / ipl.scale[1],
                                "Z": first["z"] / ipl.scale[2], "Radius_um": first["R"] / 1000}))
roots["Location"] = [pd.read_csv(folder / f"rc1_cell{cell}_nodes.csv")["LocationID"][0] for cell in written]
print(roots[["Location", "Z", "Radius_um", "IPLDepth"]].sort_values("IPLDepth"))
```

On 2026-12-06 most CBb6 cells rooted in the INL (depth below 0) with a radius of several µm, a soma. A few rooted
deep in the IPL with a radius near 1 µm: their axon terminals, because no traced location of their soma is wider.
Somas cut by the first section of the volume root there with a smaller radius than a whole soma; that is still the
soma.

For every root inside the IPL, type its `Location` into Viking ([Find a cell](find-a-cell.md)) and follow the cell
up to the INL:

- **The soma is in the volume:** note a location ID in it, and put it in `soma_location` below.
- **The soma is outside the volume, or not traced:** put the cell in `no_soma`. Its file then has no soma row, and
  soma-based measures (path length from the soma, Sholl, branch order) don't apply to it.

## Write micrometre files

This writes each cell again in micrometres for a simulator, rooted at the soma location you gave (or the original
root). When the cell has a soma, the root row has type 1 and the other soma rows (those within the root's radius of
it) are merged into it, so processes that left them start at the root: {term}`NEURON` would otherwise add them as cable and
count the soma's membrane twice. The rows are written depth first, every parent before its children, so NEURON makes
one section of each unbranched run. `soma_merged` in `cell_skeleton.py` does both:

% check: run
```python
from cell_skeleton import soma_merged

soma_location = {}  # cell: a location ID in its soma, for a cell whose root is not in the soma
no_soma = []        # cells whose soma is not in the volume

def write_um(cell, out):
    """Write one cell's SWC in µm, rooted at its soma location, soma rows merged, rows depth first."""
    swc = pd.read_csv(folder / f"rc1_cell{cell}.swc", sep=" ", comment="#", names=columns)
    nodes = pd.read_csv(folder / f"rc1_cell{cell}_nodes.csv", index_col="LocationID")
    root = int(nodes.loc[soma_location[cell], "n"]) if cell in soma_location else 1
    rows = [(int(n), int(t), x / 1000, y / 1000, z / 1000, r / 1000, int(p))
            for n, t, x, y, z, r, p in swc.itertuples(index=False)]
    rows, merged, area, _ = soma_merged(rows, root, soma=cell not in no_soma)
    header = [line for line in open(folder / f"rc1_cell{cell}.swc") if line.startswith("#")][:2]
    with open(out / f"rc1_cell{cell}_um.swc", "w", newline="\n") as f:
        f.writelines(header)
        f.write(f"# Micrometres. Root: SWC row {root} of the nm file; soma: {cell not in no_soma}"
                + (f", {len(merged)} soma rows merged into it, soma area used {area:.0f} um2.\n" if cell not in no_soma
                   else ".\n"))
        f.writelines(f"{n} {t} {x:.4f} {y:.4f} {z:.4f} {r:.4f} {p}\n" for n, t, x, y, z, r, p in rows)

out = Path(f"rc1_{label}_um")
out.mkdir(exist_ok=True)
for cell in written:
    write_um(cell, out)
print(len(list(out.glob("*.swc"))), "files in", out)
```

The values are only divided by 1000: nothing is smoothed or resampled, and the root row keeps its own radius. Apart
from the merged soma rows, every row is still one Viking location, but the row numbers differ from the nanometre
file. Keep the nanometre folder; its `_nodes.csv` files map every nanometre row back to a Viking location.

## Load them in navis

% check: run
```python
import navis

neurons = navis.read_swc(out, units="um", fmt="rc1_cell{id}_um.swc")
print(neurons.summary()[["id", "n_nodes", "cable_length", "soma"]])
```

navis reads the cell ID from the file name as text: get one cell with `neurons.idx["180"]`. From here the
[navis tutorials](https://navis-org.github.io/navis/generated/gallery/) cover plotting, Strahler order, NBLAST and
the rest.

## Load one in NEURON

NEURON reads SWC through its `Import3d` tool, which builds a soma sphere from the one row of type 1 (the header
records its area). Every other row has type 0
(undefined), because Viking does not record which processes are axon or dendrite: set the types yourself (2 axon,
3 dendrite) if your model needs them.

% check: skip NEURON's pip package has no Windows build; run this on Linux or macOS
```python
from neuron import h

h.load_file("import3d.hoc")
reader = h.Import3d_SWC_read()
reader.input(str(out / "rc1_cell180_um.swc"))
h.Import3d_GUI(reader, False).instantiate(None)
print(sum(1 for _ in h.allsec()), "sections")
```

## What the files are, and are not

- **Positions are registered, not corrected.** They are `VolumeX`, `VolumeY` and the section number from OData, the
  position of each annotation in the current registration. A section-correction map can shift locations by a small
  amount in X and Y; [Corrected positions in exports](../explanation/corrected-positions-in-exports.md) says which
  exports apply it and when the difference matters.
- **Depth comes in steps of one section** (70 nm on RC1, from `Scale()`).
- **Radii are as drawn.** A circle's radius is the largest circle that fits in the process on that section, so a
  NEURON diameter of `2R` is a lower estimate where the process is oval. A point annotation has no size; the script
  gives it the mean radius of its nearest sized neighbours and counts those in the header.
- **Every file is as complete as its tracing.** Unlinked pieces and loop links are listed in each nanometre file's
  header, and unmarked tips may be where tracing stopped
  ([Get a cell's skeleton](get-a-cell-skeleton.md)). Before a model or a class statistic, check the cells as in
  [Compare the cells of one class](../tutorials/compare-cells-of-one-class.md).
- **Record the export.** Keep the date, the class, the `written` and `failed` lists, `soma_location` and `no_soma`
  with the files ([Make an analysis reproducible](make-an-analysis-reproducible.md)); the class grows as annotators
  trace.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'cell_skeleton'` (or `compare_cell_class`, `ipl_depth`) | A script is not in the folder | Download the three scripts into the folder you started `python` in (step 2) |
| A cell in `failed` with `structure <ID> has no locations` | The cell has a label and no annotations | Leave it out and report it |
| A cell in `failed` with `row <n>: position or radius is not a positive finite number` | No location of the cell's skeleton has a size | Open the cell in Viking; ask an annotator to draw its outlines |
| `KeyError` in `write_um` | The location in `soma_location` is not on the cell's linked skeleton | Check the ID in the cell's `_nodes.csv`; a soma on an unlinked piece must be linked in Viking first |
| NEURON shows a cell 1000 times too big | It read a nanometre file | Load the files from the `_um` folder |
| navis `neurons.idx[180]` fails | navis IDs are text | Use `neurons.idx["180"]` |
