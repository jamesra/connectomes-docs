---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/cell_skeleton.py (cell_skeleton, volume_radius_px, build_tree root rule, rows breadth first)
  - connectomes-docs:media/scripts/cable_distance.py (walk_from_soma: the soma is the locations within the root's radius of the root)
  - connectomes-docs:media/scripts/model_candidates.py (write_um keeps the other soma rows as type 0)
  - "Viking:AnnotationInterfaces/LocationType.cs (Point has no size)"
  - "NeuroM 4.0.6 and MorphIO 3.5.1 (load_morphology, check.morphology_checks, back_tracking_segments, features total_length, total_area, soma_surface_area); wheels for Windows, Linux and macOS"
  - "NEURON 9.0.2 (Import3d_SWC_read, Import3d_GUI.instantiate, lambda_f, IClamp); PyPI wheels for Linux and macOS only; run on Linux, Python 3.13, 2026-12-07"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Structures(514), its Locations and LocationLinks; 2026-12-07)"
---

# Open a cell's skeleton in a neuron simulator

Export one RC1 cell as an SWC file, turn it into a file a simulator reads correctly (micrometres, one soma point,
one section per unbranched run), check it with NeuroM, measure it, and run a passive test in NEURON. No account and
no Viking.

[Get a cell's skeleton](get-a-cell-skeleton.md) explains the exported file: one row per {term}`location`, joined by
{term}`location link`s, in nanometres. Simulators need three changes to it, which this page makes and explains. For
every cell of a class, use [Export a class's skeletons to navis or NEURON](export-a-class-of-skeletons-to-navis-or-neuron.md);
to decide which cells are worth modelling, [Choose cells for a compartmental model](choose-cells-for-a-compartmental-model.md).

## Export the cell

1. Make a folder and open a terminal in it. Install the packages ([NeuroM](https://neurom.readthedocs.io/) runs on
   Windows, Linux and macOS):

   % check: run
   ```console
   python -m pip install requests numpy pandas neurom
   ```

2. Download {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>` into the folder.
3. Export cell 514, an AII amacrine cell of RC1:

   % check: run
   ```console
   python cell_skeleton.py --cell 514 --out .
   ```

   It writes `rc1_cell514.swc` and `rc1_cell514_nodes.csv`, and prints the cable length and what it left out.
4. Check that the root (row 1) is in the soma. On 2026-12-07 cell 514's root was a circle of radius 4.76 µm on
   section 39, a soma; processes are under about 1 µm. If your cell's root is small, or inside the IPL, follow
   "Check the roots" in [Export a class's skeletons](export-a-class-of-skeletons-to-navis-or-neuron.md)
   first: the steps below treat the root as the soma.

## Make the simulator file

The exported file is in nanometres, marks only its root as soma, and lists its rows breadth first. For a simulator
that does three things wrong:

| Exported file | What a simulator does with it | This step |
|---|---|---|
| Units are nm | NEURON and NeuroM read µm: the cell is 1000 times too big | Divides `x`, `y`, `z` and `R` by 1000 |
| The soma is the root row (type 1) plus one row per section it spans (type 0) | Makes a sphere from the root and a column of thin cable sections from the other soma rows: the soma's membrane counts twice, and the column's area is inflated by the scatter of the circles' centres | Merges the soma rows into the root; processes that left them start at the root |
| Rows are breadth first | NEURON starts a new section wherever a row's parent is not the row before it, so nearly every row becomes its own section | Writes the rows depth first, parents still before children |

The soma is every row within the root's radius of the root, the rule [Measure distance along the
cable](measure-distance-along-the-cable.md) uses. Start `python` in the folder and paste:

% check: run
```python
import re
import numpy as np
import pandas as pd

cell = 514
columns = ["n", "T", "x", "y", "z", "R", "P"]
swc = pd.read_csv(f"rc1_cell{cell}.swc", sep=" ", comment="#", names=columns, index_col="n")
section_um = float(re.search(r"Z x ([\d.]+) nm", open(f"rc1_cell{cell}.swc").read()).group(1)) / 1000
swc[["x", "y", "z", "R"]] /= 1000  # nm to µm

# The soma: rows within the root's radius of the root (row 1, the widest location).
xyz = swc[["x", "y", "z"]].to_numpy()
soma = pd.Series(np.linalg.norm(xyz - xyz[0], axis=1) <= swc["R"].iloc[0], index=swc.index)
print(f"soma: {soma.sum()} rows, sections {swc.z[soma].min() / section_um:.0f} to {swc.z[soma].max() / section_um:.0f}")
print(f"  sphere of the widest circle: {4 * np.pi * swc.R.iloc[0] ** 2:.0f} um2; "
      f"traced side (circumference x section thickness): {(2 * np.pi * swc.R[soma] * section_um).sum():.0f} um2")

# Merge the soma into row 1: a process that leaves a soma row starts at row 1.
parent = swc["P"].where(~swc["P"].isin(swc.index[soma]), 1)
keep = ~soma | (swc["P"] == -1)
children = {}
for n, p in parent[keep].items():
    children.setdefault(p, []).append(n)

# Depth first, so each unbranched run of rows is consecutive (NEURON makes one section of it).
order, stack = [], [1]
while stack:
    n = stack.pop()
    order.append(n)
    stack.extend(sorted(children.get(n, []), reverse=True))

number = {n: i for i, n in enumerate(order, start=1)}
out = swc.loc[order].assign(P=[number.get(parent[n], -1) for n in order])
out.index = range(1, len(out) + 1)
out.reset_index().to_csv(f"rc1_cell{cell}_sim_um.swc", sep=" ", header=False, index=False, float_format="%.4f")
print(f"wrote rc1_cell{cell}_sim_um.swc: {len(out)} rows in um, soma = row 1")
```

On 2026-12-07 cell 514's soma had 93 rows, sections 1 to 104. The simulator now sees it as one sphere of the
widest circle's radius, 285 µm² of membrane; the circles' circumferences times the section thickness add up to
161 µm². Neither is the soma's true area: the circles are drawn inside the membrane, and a soma is not a sphere.
Report which one your model uses.

## What each column now means

| Column | In `rc1_cell514_sim_um.swc` |
|---|---|
| `n` | Row number; parents before children, each unbranched run in order. |
| `T` | `1` on row 1, the soma. `0` (undefined) everywhere else: Viking does not record axon or dendrite. NEURON names type-0 sections `dend_0`. To infer types, see [Label axon and dendrite](label-axon-and-dendrite-in-a-skeleton.md). |
| `x`, `y` | Volume-space position in µm: `VolumeX`, `VolumeY` × the pixel size from `Scale()`. |
| `z` | Section number × the section thickness from `Scale()` (70 nm on RC1), in µm. |
| `R` | Radius in µm. A circle: its own radius, the largest circle inside the membrane. An outline: the radius of a circle of the same area. A point: the mean of its neighbours' radii (the nanometre file's header counts them). |
| `P` | Parent row; `-1` on the soma. |

Every row except the soma is still one Viking annotation; nothing is smoothed or resampled.
`rc1_cell514_nodes.csv` maps the rows of the nanometre file back to Viking locations.

## Check it with NeuroM

NeuroM's checks find the faults that break a simulation: zero radii, zero-length segments, jumps between sections.
Paste into the same `python` session:

% check: run
```python
import neurom as nm
from neurom.check import morphology_checks as checks

morph = nm.load_morphology(f"rc1_cell{cell}_sim_um.swc")
for name in ["has_nonzero_soma_radius", "has_all_nonzero_neurite_radii", "has_all_nonzero_segment_lengths",
             "has_all_nonzero_section_lengths", "has_no_jumps", "has_no_fat_ends", "has_no_narrow_start",
             "has_no_back_tracking", "has_no_overlapping_point"]:
    result = getattr(checks, name)(morph)
    print(f"{name:34} {'pass' if result.status else 'FAIL'} {len(result.info or [])}")
```

On 2026-12-07 cell 514 passed every check but two, and neither is a fault:

- **`has_no_back_tracking`** fails at over a thousand segments. A process traced on every 70 nm section has
  segments shorter than its own radius (65 % of cell 514's), so each segment lies inside its neighbour's cylinder,
  which is what NeuroM calls back-tracking. It was written for light-microscope tracings with sparse points.
- **`has_no_narrow_start`** fails at one process whose first row is thinner than its second: a process that
  widens just after it leaves the soma.

Any other failure is worth a look: open the row's location in Viking (row numbers differ from the nanometre file;
match the position in `rc1_cell514_nodes.csv` and the nanometre file).

## Measure it

% check: run
```python
print("neurites leaving the soma:", nm.get("number_of_neurites", morph))
print("cable length (um):        ", round(nm.get("total_length", morph), 1))
print("membrane area (um2):      ", round(nm.get("total_area", morph)), "+ soma", round(nm.get("soma_surface_area", morph)))
print("branch points:            ", nm.get("number_of_bifurcations", morph))
print("tips:                     ", nm.get("number_of_leaves", morph))
print("longest path (um):        ", round(max(nm.get("section_path_distances", morph)), 1))
```

On 2026-12-07 cell 514 had 6 processes leaving the soma, 1266 µm of cable outside the soma, 3273 µm² of process
membrane, 286 branch points and 310 tips. NeuroM counts every fork, however short its spur; for branch counts that
ignore spurs and for Sholl analysis use [Measure morphometrics across a class](measure-morphometrics-across-a-class.md).

## Run a passive test in NEURON

[NEURON](https://www.neuronsimulator.org/)'s pip package is built for Linux and macOS. On Windows, install NEURON
with the installer from its website, or run this in WSL. Install it with `python -m pip install neuron`, start
`python` in the folder and paste:

% check: skip NEURON's pip package has no Windows build; run on Linux (Python 3.13, NEURON 9.0.2) on 2026-12-07
```python
from neuron import h

cell = 514
h.load_file("stdrun.hoc")
h.load_file("import3d.hoc")
reader = h.Import3d_SWC_read()
reader.input(f"rc1_cell{cell}_sim_um.swc")
h.Import3d_GUI(reader, False).instantiate(None)

for sec in h.allsec():
    sec.insert("pas")
    sec.cm, sec.Ra, sec.g_pas, sec.e_pas = 1.0, 100.0, 1 / 20000, -65.0  # placeholders: uF/cm2, ohm cm, S/cm2, mV
    sec.nseg = int((sec.L / (0.1 * h.lambda_f(100, sec=sec)) + 0.9) / 2) * 2 + 1  # d_lambda rule

soma = h.soma[0]
print(sum(1 for _ in h.allsec()), "sections,", round(sum(seg.area() for sec in h.allsec() for seg in sec)), "um2")

clamp = h.IClamp(soma(0.5))
clamp.delay, clamp.dur, clamp.amp = 10, 400, -0.010  # ms, ms, nA
v = h.Vector().record(soma(0.5)._ref_v)
t = h.Vector().record(h._ref_t)
h.finitialize(-65)
h.continuerun(400)
dv = v[-1] - (-65)
tau = next(t[i] for i in range(len(t)) if v[i] <= -65 + 0.632 * dv) - clamp.delay
print(f"input resistance at the soma: {dv / clamp.amp:.0f} MOhm; time constant {tau:.1f} ms")
```

It injects −10 pA into the soma for 400 ms and reads the steady voltage change. On 2026-12-07 cell 514 gave 606
sections, 3558 µm² of membrane (NeuroM's process and soma areas together) and an input resistance of 565 MΩ; the
time constant is 20 ms, `Rm × Cm`, as it must be for a passive cell. Loading the micrometre file without merging the
soma gave 4626 µm² and 434 MΩ: the double-counted soma alone moves the result by a quarter.

The membrane values are placeholders, not measurements: electron microscopy gives the shape and the synapses, not
`Rm`, `Ra` or channel densities. Take them from physiology of the cell class, and say where they came from.

## Limits

- **Radii are approximations.** A circle is the largest circle inside the process on that section, so `2R`
  underestimates an oval process. An outline becomes a circle of the same area, which overestimates a process cut at
  a slant or round a fork ("Why circles and outlines are kept apart" in [Measure process calibre by IPL depth](measure-process-calibre-by-ipl-depth-across-a-class.md)).
  Axial resistance goes with `1/R²`, so a thin process's radius matters most; check the thinnest ones in Viking.
- **Length and area include the scatter of hand-placed centres**, about 65 nm per section in X and Y
  ([Measure branch angles and taper](measure-branch-angles-and-taper-across-a-class.md)).
  A process running across the sections gets more cable and membrane than it has; one running within a section is
  one straight link from section to section.
- **Unlinked pieces are left out.** The nanometre file's header lists every piece of the cell that no link joins to
  the main tree; their membrane and synapses are missing from the model until an annotator links them
  ([Find unlinked location islands inside a cell](find-unlinked-location-islands-inside-a-cell.md)).
- **Section and volume edges.** Depth comes in 70 nm steps. A process marked `OffEdge` in the nodes table continues
  outside the volume, and the model ends it there, sealed: its membrane beyond the edge is missing
  ([Estimate how much of a cell lies outside the volume](estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md)).
- **Positions are registered, not corrected** ([Corrected positions in exports](../explanation/corrected-positions-in-exports.md)).
- **Record the export.** Keep the date, the cell, the soma area you used and the membrane values with the model
  ([Make an analysis reproducible](make-an-analysis-reproducible.md)); the cell changes as annotators trace.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `FileNotFoundError: [Errno 2] No such file or directory: 'rc1_cell514.swc'` | Step 3 did not run in this folder | Run `cell_skeleton.py` in the folder you started `python` in |
| `ERROR: Could not find a version that satisfies the requirement neuron` | pip has no NEURON build for this system (Windows) | Use NEURON's installer for Windows, or WSL |
| NEURON shows a cell 1000 times too big | It read the nanometre file | Load `rc1_cell<ID>_sim_um.swc` |
| NEURON makes thousands of sections, one per row | It read a breadth-first file (the export, or another page's `_um.swc`) | Load the file this page writes |
| Input resistance far below the value above for a similar cell | The soma rows were not merged, or the root is not in the soma | Check the root (step 4) and load the file this page writes |
