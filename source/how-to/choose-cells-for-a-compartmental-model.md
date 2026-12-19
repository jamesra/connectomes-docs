---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/model_candidates.py
  - connectomes-docs:media/scripts/cable_distance.py (run: skeleton, root, contacts counted on the skeleton)
  - connectomes-docs:media/scripts/synapse_density.py (load_skeleton: left_out, tips, unmarked_tips; on_skeleton)
  - connectomes-docs:media/scripts/label_neurites.py (neurites, write_labelled, the soma rule)
  - connectomes-docs:media/scripts/cell_skeleton.py (build_tree root rule and depth-first rows, fill_point_radii, soma_merged)
  - connectomes-docs:media/scripts/compare_cell_class.py (class_cells, tracing_extent: OffEdge)
  - connectomes-docs:media/scripts/ipl_depth.py
  - "Viking:AnnotationInterfaces/LocationType.cs (Point has no size)"
  - "navis 1.12 (read_swc units; soma from SWC type 1; node table column label)"
  - "NEURON import3d.hoc (Import3d_SWC_read, Import3d_GUI.instantiate; not run here: no Windows wheel)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); IPL boundary markers; every cell labelled GAC Aii: Locations, LocationLinks, child Structures and their Locations, NetworkLinks; 2026-12-06)"
---

# Choose cells for a compartmental model

Check which RC1 cells of a class are fit to become a compartmental model (soma present, one connected arbor, a
size on every location, synapses annotated), rank them, and write the ones that pass as labelled SWC files in
micrometres for {term}`NEURON`. No account and no Viking.

A model built from a cell inherits every gap in its tracing: a missing branch removes membrane and synapses, a
missing soma removes the place the model is usually driven and recorded from, and a process with no synapses
marked looks silent. [Export a class's skeletons to navis or NEURON](export-a-class-of-skeletons-to-navis-or-neuron.md)
writes every cell; this page picks the few that are worth modelling, and says why the others are not.

## The checklist

Each check is a column of the script's table; the limits are constants at the top of `model_candidates.py`.
They are choices, not standards: change them for your question and report them with the model.

| # | Check | Column (limit) | Why it matters for a model |
|---|---|---|---|
| 1 | The soma is traced, in the volume | `Soma`; `RootDepth`, `RootRadius_um` | The skeleton is rooted at its widest location. A soma never lies inside the IPL, so a root inside it is a process and the soma is missing. Somas carry most of a cell's membrane near the recording site. |
| 2 | The arbor is as complete as the class's | `Cable_um` (at least half the median of the class's cells with a soma) | A cell traced only near its soma models a fragment. |
| 3 | No processes leave the volume | `OffEdge` (0) | A process marked off the edge continues outside RC1; the model misses it. RC1 spans from the middle of the inner nuclear layer through the ganglion cell layer, so no bipolar cell has its dendrites in it. |
| 4 | One connected tree | `LeftOut %` (5 %) | Pieces of the cell not joined by location links are left out of the SWC, membrane and synapses with them. |
| 5 | A size on every location | `Unsized %` (10 %) | Diameters set a compartment's axial resistance and membrane area. A location drawn as a point has no size and takes its neighbours'. |
| 6 | Synapses annotated along the whole arbor | `Bare %` (10 % of cable more than 5 µm from every synapse), `SynapsesPer10um` | A model places its inputs and outputs where the synapses are marked. Bare cable is either where the cell has no synapses or where nobody marked them. |
| 7 | Partners linked, if the model needs them | `Linked %` (reported) | A network model needs to know which cell is on the other side of each synapse. |
| 8 | Tips marked as ends | `UnmarkedTips %` (reported) | A tip without an end mark may be where tracing stopped. In RC1 most tips are unmarked even on finished cells (a median of 100 % for the AII cells on 2026-12-06), so the script reports this and does not use it. |

The cells that pass every check come first, ordered by synapses per 10 µm of cable: within one class, a cell with
far fewer synapses per µm than its neighbours was probably annotated less thoroughly.

## Rank a class

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas navis grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`model_candidates.py <../../media/scripts/model_candidates.py>`,
   {download}`label_neurites.py <../../media/scripts/label_neurites.py>`,
   {download}`cable_distance.py <../../media/scripts/cable_distance.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.
3. Rank RC1's AII amacrine cells (label `GAC Aii`):

   % check: run
   ```console
   python model_candidates.py --label "GAC Aii" --out .
   ```

   It reads each cell in turn (about seven minutes for the 74 AII cells), prints the table sorted with the passing
   cells first, and writes `rc1_GAC_Aii_model_candidates.csv`. For each passing cell it also writes:

   | File | Holds |
   |---|---|
   | `rc1_cell<ID>_model_um.swc` | The model file: micrometres, the soma merged into the root row, rows depth first (parents before children), with inferred SWC types. |
   | `rc1_cell<ID>_labelled.swc` | The same rows in nanometres. |
   | `rc1_cell<ID>.swc`, `rc1_cell<ID>_nodes.csv` | The unlabelled skeleton and the map from each row to its Viking location ([Get a cell's skeleton](get-a-cell-skeleton.md)). |
   | `rc1_cell<ID>_neurites.csv` | One row per process leaving the soma, with its synapses, inferred type and the reason. |

On 2026-12-06 the first rows were (columns shortened):

% check: skip output of the command above, shown for reading; the live numbers change as annotators work
```text
       Soma  RootDepth  RootRadius_um  Cable_um  LeftOut %  Bare %  SynapsesPer10um  Linked %  OffEdge  Fails
Cell
3679   True      -0.03           4.10    1310.9        0.0     0.8             4.00     100.0        0
514    True      -0.13           4.76    1314.1        0.0     0.3             3.87      99.4        0
476    True      -0.08           4.62    1108.5        2.4     1.5             3.28      39.0        0
2610   True      -0.01           4.72    1248.8        0.0     0.6             3.24      99.8        0
3257   True      -0.03           4.85     865.7        4.8     4.3             1.52      38.6        0
5345   True      -0.07           5.83     730.5        2.4     4.0             1.40      31.4        0
410    True      -0.11           4.20    1267.9        0.0     2.3             2.89      95.9        2  OffEdge
6169   True      -0.00           3.63     667.7       17.0     2.3             2.46      60.4        0  LeftOut
12897 False       0.11           4.17     712.1        4.5     1.7             2.13      32.9        0  NoSoma
```

Six of the 74 cells passed. Cells 3679, 514 and 2610 also have nearly every synapse linked to a partner, so they
suit a network model too. Most of the cells that fail are fragments: `NoSoma Short`.

## Read the failures before you drop a cell

A failure names a check, not a verdict. Look at the cell in Viking ([Find a cell](find-a-cell.md)) before you
leave it out of a model, and say in your methods which cells you left out and why:

- **`NoSoma` with a large `RootRadius_um`** (several µm) and a `RootDepth` just above 0: the root is probably a soma
  that sits at the inner nuclear layer border, where the fitted border is uncertain by about 0.04 of the IPL
  ([Place cells by depth in the retina](place-cells-by-depth-in-the-retina.md)). Cell 12897 above is one to check.
  To keep such a cell, write it with `label_neurites.py`'s functions after checking, or relax the rule yourself.
- **`OffEdge`**: the arbor continues outside the volume. A model of the cell lacks that part, which matters if it
  carries inputs you need.
- **`LeftOut`**: an annotator can join the pieces with location links in Viking; the cell may then pass.
- **`Bare`**: compare the bare cable's depth with where the class makes synapses
  ([Compare a class's synapse depths with its arbor](compare-synapse-depths-with-the-arbor.md)): bare cable where
  the class normally has synapses is unannotated.

## Load the chosen cell

In navis, check the file: one tree, a soma, and about the length the table reported (a little less: the cable
inside the soma is merged into the soma row, about 11 µm for cell 3679 on 2026-12-08):

% check: run
```python
import navis
import pandas as pd

table = pd.read_csv("rc1_GAC_Aii_model_candidates.csv", index_col="Cell")
best = table.index[table["Passes"]][0]
cell = navis.read_swc(f"rc1_cell{best}_model_um.swc", units="um")
print(best, cell.n_trees, "tree;", "soma row", cell.soma, ";", round(cell.cable_length), "um of cable")
print(cell.nodes.groupby("label", observed=True).size())
```

In NEURON, `Import3d` builds the soma from the row of type 1 and a section per unbranched run of rows:

% check: skip NEURON's pip package has no Windows build; run this on Linux or macOS
```python
from neuron import h

h.load_file("import3d.hoc")
reader = h.Import3d_SWC_read()
reader.input(f"rc1_cell{best}_model_um.swc")
h.Import3d_GUI(reader, False).instantiate(None)
print(sum(1 for _ in h.allsec()), "sections")
```

## What the file gives a model, and what it does not

- **SWC types are inferred.** Types 2 (axon) and 3 (dendrite) come from the synapses on each process
  ([Label axon and dendrite in an exported skeleton](label-axon-and-dendrite-in-a-skeleton.md)). An AII cell's main
  process both receives and makes synapses, so it stays type 0: that is the biology of an amacrine cell, not a gap.
  Set types by hand where your model needs them, and say so.
- **The soma is one row.** The root (the widest location) has type 1. The other soma locations, those within the
  root's radius of it, are merged into it, so processes that left them start at the root; otherwise NEURON would add
  them as cable and count the soma's membrane twice. NEURON's `Import3d` makes a soma sphere from the root's position
  and radius; the file's header records its area. On 2026-12-08 AII cell 514 had 92 soma rows merged and a soma of
  285 µm². The rows are depth first, so NEURON makes one section of each unbranched run (606 sections for cell 514).
- **Radii are as drawn**: the largest circle that fits on each section, or a circle of the same area as an
  outline, so a diameter of `2R` is a lower estimate where a process is oval. Fine processes below the drawing's
  precision come out too thick or too thin; check the thinnest radii against the image before you trust axial
  resistances.
- **Depth comes in steps of one section** (70 nm on RC1, from `Scale()`), and **positions are registered, not
  corrected** ([Corrected positions in exports](../explanation/corrected-positions-in-exports.md)).
- **Electron microscopy gives the shape and the synapses, not the membrane.** Channel densities, membrane
  capacitance and synaptic strengths come from physiology, not from these files.
- **Record the choice.** Keep the candidates table, the date and the limits with the model
  ([Make an analysis reproducible](make-an-analysis-reproducible.md)); the class changes as annotators trace.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'label_neurites'` (or another script) | A shared script is not in the folder | Download all seven scripts into one folder (step 2) |
| `model_candidates.py: error: no cell is labelled 'GAC AII'; labels must match exactly, including case and spaces` | The label is not spelled as in RC1 | Copy it from "Find cells" in [Query annotations with OData](query-annotations-with-odata.md) |
| `cell <ID>: left out: structure <ID> has no linked locations; use the cell's ID` | The cell has no location links: drawn on one section, or not traced | Nothing to model; it stays out of the table |
| `0 of <N> cells pass` | No cell of the class meets every limit | Read the `Fails` column; the class may not be traced far enough yet, or a limit does not suit the class |
| `IndexError` in the navis block | No cell passed, so there is no file to load | As above |
| NEURON shows a cell 1000 times too big | It read a nanometre file | Load `rc1_cell<ID>_model_um.swc` |
