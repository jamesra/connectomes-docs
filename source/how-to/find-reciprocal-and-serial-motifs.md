---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/motifs.py
  - connectomes-docs:media/scripts/connectivity_matrix.py
  - connectomes-docs:media/scripts/partner_classes.py
  - connectomes-docs:media/scripts/compare_cell_class.py
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureLink.sql"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes, Locations of the contacts in each motif; Structures(518), Structures(4943); 2026-12-06)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Molecular Vision: AI amacrine cells form feedback networks with rod bipolar terminals)"
  - "Papers:23042441.pdf (Lauritzen et al. 2013, J Comp Neurol: abbreviation table, AI amacrine cell = A17)"
  - "Papers:27447117.pdf (Lauritzen et al. 2016, J Comp Neurol: AI GABAergic amacrine cells receive rod bipolar input and feed back)"
---

# Find reciprocal and serial motifs

Find chains of three cell classes joined by synapses in RC1, such as rod bipolar cell → AI amacrine cell → the same
rod bipolar cell (a reciprocal loop), or rod bipolar cell → AII amacrine cell → OFF cone bipolar cell (a serial
chain), and measure whether the two synapses of each chain sit side by side. The script reads RC1's public OData
service; no account and no Viking.

## What the script counts

A motif `A → B → C` is a cell of class A that synapses onto a cell of class B, where that same B cell synapses onto
a cell of class C. Only **linked** synapses count: the synapse on one cell joined by a {term}`structure link` to the
postsynaptic site on the partner, as in [Build a class-by-class connectivity
matrix](../tutorials/build-a-connectivity-matrix.md). An unlinked synapse has no known partner and cannot be part of
a chain.

- **Loop:** the C cell is the A cell. B feeds back onto the cell that drives it.
- **Serial:** the C cell is another cell. B passes the signal on.

For each A → B synapse the script also measures the distance, in {term}`volume space`, from where B receives it to
the nearest B → C synapse: back onto the same A cell (`Return_um`) and onto another C cell (`Onward_um`). A
reciprocal synapse in the anatomical sense sits next to the synapse that drives it; a loop whose two synapses are
tens of µm apart is a loop in the network, not a local feedback synapse.

RC1 labels the AI amacrine cell, the rabbit counterpart of the A17 (Lauritzen et al. 2013), `yAC Ai`: a GABAergic
amacrine cell that receives rod bipolar ribbons and feeds back onto rod bipolar terminals (Anderson et al. 2011;
Lauritzen et al. 2016). [Which labels to trust](../explanation/which-labels-to-trust.md) explains the labels.

## Find the RodBC → AI → RodBC loop

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it with the three classes in order:

   % check: run
   ```console
   python motifs.py --motif RodBC "yAC Ai" RodBC --out . --figure
   ```

   It reads every structure and link in RC1 and the positions of the synapses in the chains (under a minute),
   prints a summary, and writes `rc1_motif_RodBC_yACAi_RodBC_chains.csv`, `..._synapses.csv` and
   `..._distance.png`.

## Read the summary

| Row | Means |
|---|---|
| `B cells (...) in a chain` | B cells that both receive from an A cell and synapse onto a C cell. |
| `Cell chains, loop (C is A)` | Distinct (A cell, B cell) pairs with synapses both ways. |
| `Cell chains, serial (C is another cell)` | Distinct (A cell, B cell, C cell) chains where C is not A. |
| `Synapses A->B with any B->C synapse` | A → B synapses onto B cells that make at least one B → C synapse. |
| `with a return synapse onto A within 2.0 um` | Of those, how many have a synapse back onto the same A cell within `--near` µm. |
| `with a synapse onto another C cell within 2.0 um` | The same for a synapse onto another C cell. |
| `median distance ...` | Median of `Return_um` and `Onward_um`. |

```{figure} ../_static/figures/motifs/rc1_motif_RodBC_yACAi_RodBC_distance.png
:alt: Two histograms stacked, sharing a logarithmic horizontal axis of distance in micrometres, with a dashed vertical line at 2 micrometres; each counts RodBC to yAC Ai synapses. Top, distance to the nearest yAC Ai synapse back onto the same rod bipolar cell: one peak, almost all of it left of the dashed line. Bottom, distance to the nearest yAC Ai synapse onto another rod bipolar cell: almost entirely right of the line.
:width: 90%

Distance from each RodBC → AI synapse to the AI cell's nearest synapse back onto the same rod bipolar cell (top)
and onto another rod bipolar cell (bottom), from `motifs.py --motif RodBC "yAC Ai" RodBC --figure` (RC1 OData,
2026-12-06).
```

Text version: the distance axis runs from 0.05 to about 300 micrometres. Top, the peak lies below 1 micrometre; median 0.79 micrometres. Bottom, the distances spread from about 4 to 100 micrometres; median about 26 micrometres.

In RC1 the AI cell's return synapse onto the same rod bipolar cell is usually within a micrometre or two of the
ribbon that drives it: the reciprocal synapse at the rod bipolar terminal. Its synapses onto other rod bipolar cells
are tens of µm away, on other terminals. The 2 µm default for `--near` sits in the gap between the two peaks; for
another motif, draw the figure first and choose `--near` from it.

## Find a serial chain

The same command finds serial chains. A `*` at the end of a class matches every label that starts with it, so
`CBa*` takes all OFF cone bipolar classes:

% check: run
```console
python motifs.py --motif RodBC "GAC Aii" "CBa*" --out .
```

Rod bipolar cells drive AII cells in the inner IPL, and AII cells make their conventional synapses onto OFF cone
bipolar cells in the outer IPL, so `Onward_um` here is the distance across the AII cell, not a local synapse.

## Work with the chains in Python

Start `python` in the folder and paste:

% check: run
```python
from motifs import find_motif

chains, synapses = find_motif("RodBC", "yAC Ai", "RodBC")
loops = chains[chains["Loop"]]
print(loops.sort_values("Links A->B", ascending=False).head())
local = synapses[synapses["Return_um"] < 2]
print(local.groupby("CellA").size().describe())
```

`chains` has one row per cell chain (`CellA`, `CellB`, `CellC`, the links in each step, `Loop`); `synapses` one row
per A → B synapse (`SynapseA`, the structure on the A cell; `PostsynapseB`, on the B cell; `Return_um`,
`Onward_um`). The last line describes how many local reciprocal synapses each rod bipolar cell has. Every ID opens
in Viking ([Find a cell](find-a-cell.md)).

## Limits

- **Only linked synapses.** A loop is missed when either synapse is unlinked. Check the linked share of the classes
  in the coverage table of [Build a class-by-class connectivity
  matrix](../tutorials/build-a-connectivity-matrix.md) before you compare motif counts between classes.
- **Counts follow tracing.** A class traced around a few cells has its chains on those cells. Compare a motif count
  with the number of A → B and B → C links behind it, not with another class's count.
- **Distances are between centres.** Each synapse's position is the mean of its shapes in volume space; the shapes
  span several 70 nm sections, so distances below a few hundred nanometres are not resolved.
- **Labels are annotators' labels.** A chain through a cell with the wrong label is in the wrong motif. Open a few
  chains in Viking before you rely on them.

Record the date and the classes you queried ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ValueError: no cell labelled '<label>' has a linked synapse` | No class of that name, or none of its synapses are linked | Labels are case- and space-sensitive (`yAC Ai`, not `yac ai`); quote labels with spaces |
| `ValueError: no linked chain A -> B -> C` | The classes exist but no B cell links both ways | Check each step on its own with [Find the partner classes of a cell class](find-the-partner-classes-of-a-cell-class.md) |
| `error: argument --motif: expected 3 arguments` | A label with a space was not quoted | Write `"yAC Ai"` in quotes |
| `ModuleNotFoundError: No module named 'connectivity_matrix'` | A shared script is not in the folder | Download all four scripts into one folder (step 2) |
| `Return_um` empty for every synapse | The motif has no loops (C is never A) | Expected for serial chains; read `Onward_um` |

## References

- Anderson JR, Jones BW, Watt CB, et al. (2011) Exploring the retinal connectome. *Molecular Vision* 17: 355-379.
  The AI amacrine cell trace from rod bipolar cell 518, and AI feedback onto rod bipolar terminals.
- Lauritzen JS, Anderson JR, Jones BW, Watt CB, Mohammed S, Hoang JV, Marc RE (2013) ON cone bipolar cell axonal
  synapses in the OFF inner plexiform layer of the rabbit retina. *Journal of Comparative Neurology* 521(5):
  977-1000. [doi:10.1002/cne.23244](https://doi.org/10.1002/cne.23244). AI amacrine cell = A17.
- Lauritzen JS, Sigulinsky CL, Anderson JR, et al. (2016) Rod-cone crossover connectome of mammalian bipolar
  cells. *Journal of Comparative Neurology*. [doi:10.1002/cne.24084](https://doi.org/10.1002/cne.24084). The
  amacrine cell motifs between rod and cone bipolar cells in RC1.
