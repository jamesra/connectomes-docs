---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/label_neurites.py
  - connectomes-docs:media/scripts/cable_distance.py (run, walk_from_soma: root and soma)
  - connectomes-docs:media/scripts/synapse_density.py (place_contacts, on_skeleton)
  - connectomes-docs:media/scripts/cell_skeleton.py (cell_skeleton, SWC types written)
  - connectomes-docs:media/scripts/ipl_depth.py
  - connectomes-docs:media/scripts/compare_cell_class.py (class_cells)
  - "Viking:AnnotationInterfaces/LocationType.cs; Viking stores no axon or dendrite field on a location or structure"
  - "navis 1.12 (read_swc units; node table column label; split_axon_dendrite)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); IPL boundary markers; cells 180, 4890, 5107, 31024 and every cell labelled CBb6: Locations, LocationLinks, child Structures and their Locations, NetworkLinks; 2026-12-06)"
---

# Label axon and dendrite in an exported skeleton

Give each process of an RC1 cell's skeleton an SWC type (axon or dendrite) inferred from the synapses annotated on
it, and write the result into the cell's SWC file. The labels are an inference, not an annotation. No account and
no Viking.

Viking records where a cell's processes run and where its synapses are; it does not record which processes are
axon and which are dendrite. [Get a cell's skeleton](get-a-cell-skeleton.md) therefore writes every row as SWC type
0 (undefined). Compartmental models (NEURON) and many navis analyses expect type 2 (axon) and 3 (dendrite). This
page infers them from the polarity of each process's synapses and says, process by process, why.

## Label some cells

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas navis grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`label_neurites.py <../../media/scripts/label_neurites.py>`,
   {download}`cable_distance.py <../../media/scripts/cable_distance.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.
3. Label a CBb6 bipolar cell (180), a ganglion cell (5107) and a starburst amacrine cell (4890):

   % check: run
   ```console
   python label_neurites.py --cell 180 --cell 5107 --cell 4890 --out .
   ```

   Use `--label CBb6` instead for every cell of a class. For each cell it writes `rc1_cell<ID>.swc` and
   `rc1_cell<ID>_nodes.csv`, as [Get a cell's skeleton](get-a-cell-skeleton.md) describes, and
   `rc1_cell<ID>_labelled.swc`, the same rows with the inferred types. It prints one row per neurite and saves them
   in `rc1_cell180_5107_4890_neurites.csv`.

On 2026-12-06 it printed (columns shortened):

% check: skip output of the command above, shown for reading; the live numbers change as annotators work
```text
 Cell  Neurite  Cable_um  MedianDepth  Ribbons  Outputs  Inputs  SWCType  Reason
  180     5629     368.5         0.77      167      194     180        2  167 ribbon synapses: bipolar cell axon terminal
 5107    68830     932.1         0.74        0        0     123        3  123 inputs, 0 outputs
 5107    68953     379.6         0.27        0        0      72        3  72 inputs, 0 outputs
 4890    61006     571.9         0.74        0        3      48        0  both directions: 3 outputs, 48 inputs
 4890    73519     155.4         0.78        0        2      17        0  both directions: 2 outputs, 17 inputs
 4890   166077     351.7         0.72        0        6      35        0  both directions: 6 outputs, 35 inputs
```

## How each process is labelled

A **neurite** is one process leaving the soma with everything beyond it; it is named by its first location outside
the soma, so you can open it in Viking ([Find a cell](find-a-cell.md)). The soma is the locations within the root's
radius of the root, as in [Measure distance along the cable](measure-distance-along-the-cable.md). Only synapses
that sit on the skeleton count ([Measure synapse density along a cell](measure-synapse-density-along-a-cell.md)
explains the check). Outputs are Ribbon Synapse, Conventional and BC Conventional Synapse; inputs are Postsynapse;
gap junctions are counted but not used.

| Rule, in order | SWC type | Why |
|---|---|---|
| 3 or more ribbon synapses | 2, axon | In the inner retina only bipolar cell axon terminals make ribbon synapses. A bipolar terminal also receives many amacrine cell synapses, so its inputs don't count against it. |
| 3 or more inputs, and outputs fewer than 3 and at most 10 % of its synapses | 3, dendrite | It receives and does not transmit. |
| 3 or more outputs, and inputs at most 10 % of its synapses | 2, axon | It transmits and does not receive. |
| Anything else | 0, undefined | Too few synapses to tell, or both directions. |

The numbers are constants at the top of `label_neurites.py` (`MIN_CONTACTS`, `STRAY_SHARE`). The 10 % allows for
the odd synapse an annotator placed on the wrong cell or typed wrongly; ganglion cell 31024, for example, has one
ribbon synapse among its postsynapses.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/label_neurites.py
:language: python
:start-after: "# [rule]"
:end-before: "# [/rule]"
```

## Read the result as an inference

- **Amacrine cells have no axon to find.** Most amacrine cell processes both receive and make synapses, so their
  neurites stay type 0 ("both directions"), as for starburst cell 4890 above. That is the biology, not a failure:
  don't force these into axon or dendrite for a model.
- **A label says what was annotated, not what the process is.** A process traced for its shape but whose synapses
  nobody marked has no synapses, and stays type 0. A dendrite with two unmarked outputs would be labelled dendrite.
  Check that the cells were annotated for synapses along their whole arbor
  ([Measure synapse density along a cell](measure-synapse-density-along-a-cell.md)) before relying on a label.
- **RC1 shows little of some cells.** RC1 starts in the middle of the inner nuclear layer and runs through the
  ganglion cell layer (Anderson et al. 2011, *Molecular Vision* 17: 355-379,
  [PMID 21311605](https://pubmed.ncbi.nlm.nih.gov/21311605/)), so a bipolar cell's dendrites in the outer plexiform
  layer are not in it: in the CBb6 class every labelled cell has a single
  neurite, the axon. A ganglion cell's axon makes no synapses; where it is traced it stays type 0, and the rule
  cannot tell it from an untraced dendrite. If you know the cell's class, label such a neurite yourself (next
  section) and say so.
- **No soma, no labels.** A soma never lies inside the IPL. When the cell's root (its widest location) is inside
  the IPL, its soma was not traced, its processes cannot be separated, and the cell is skipped with
  `root location <ID> is inside the IPL (depth <d>), so it is not in a soma`. Ganglion cell 31024 is one; 3 of the
  17 CBb6 cells were on 2026-12-06.
- **One label per neurite.** A neurite that carries dendrites and an axon (a process that branches into both) gets
  one label for all of it. [navis](https://navis-org.github.io/navis/)'s `split_axon_dendrite` splits a skeleton
  inside a neurite by synapse flow, given the synapses as connectors; it is a different inference with its own
  assumptions.

Report the rule with any result that uses the labels: the script, its date and the neurites CSV
([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Load the labels, or set your own

The labelled SWC is in nanometres, like the file it copies; its header says which types were inferred. In navis the
type is the `label` column of the node table:

% check: run
```python
import navis
import pandas as pd

cell = navis.read_swc("rc1_cell5107_labelled.swc", units="nm")
print(cell.nodes.groupby("label", observed=True).size())
```

To label a neurite yourself, change its row in the neurite table and write the file again; every location of the
neurite takes the new type. Starburst amacrine cell processes, for example, are called dendrites in the literature
although they also make synapses, so a model of cell 4890 may want them as type 3. Say in your methods that the
labels were set by hand:

% check: run
```python
from pathlib import Path
from ipl_depth import load_ipl
from label_neurites import neurites, write_labelled

table, owner = neurites(4890, load_ipl())
table[["SWCType", "Reason"]] = [3, "set by hand: starburst dendrite"]
write_labelled(4890, owner, table, Path("."))
table.to_csv("rc1_cell4890_neurites.csv", index=False)
print(table[["Neurite", "SWCType", "Reason"]])
```

For NEURON, convert the file to micrometres and check its root as in
[Export a class's skeletons to navis or NEURON](export-a-class-of-skeletons-to-navis-or-neuron.md); that page's
`write_um` sets its own types, so copy the `T` column across from the labelled file.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'cable_distance'` (or another script) | A shared script is not in the folder | Download all six scripts into one folder (step 2) |
| `cell <ID>: not labelled: root location <ID> is inside the IPL (depth <d>), so it is not in a soma` | The soma is not traced, or lies outside the volume | Leave the cell out, or ask an annotator to trace its soma |
| `structure <ID> has no linked locations; use the cell's ID` | The ID is a synapse or another child structure, or a cell drawn on one section | Use the cell's ID ([Find a cell](find-a-cell.md)) |
| `label_neurites.py: error: no cell is labelled 'CBB6'; labels must match exactly, including case and spaces` | The label is not spelled as in RC1 | Copy it from "Find cells" in [Query annotations with OData](query-annotations-with-odata.md) |
| Every neurite of a cell is type 0 | Too few synapses annotated, or an amacrine cell | Read the `Reason` column |
