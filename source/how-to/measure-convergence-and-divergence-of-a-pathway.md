---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/convergence.py
  - connectomes-docs:media/scripts/connectivity_matrix.py
  - connectomes-docs:media/scripts/compare_cell_class.py
  - connectomes-docs:media/scripts/motifs.py
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/StructureLink.sql"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (OffEdge)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes, StructureSpatialCaches and Locations of the RodBC and GAC Aii cells; 2026-12-06)"
  - "Papers:22498714.pdf (Marc et al. 2012, Curr Opin Neurobiol: rod bipolar contacts and ribbons of four adjacent AII cells in RC1)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Molecular Vision: AII amacrine cell inputs in RC1)"
---

# Measure convergence and divergence of a pathway

Count, for one synaptic pathway in RC1, how many cells of class A feed each cell of class B (convergence) and how
many B cells each A cell reaches (divergence), with the controls that tell you how far unlinked synapses and partly
traced cells pull those counts down. The example is rod bipolar cells onto AII amacrine cells. The script reads RC1's
public OData service; no account and no Viking.

## What the script counts

Only **linked** synapses count: the synapse on the A cell joined by a {term}`structure link` to the postsynaptic
site on the B cell, as in [Build a class-by-class connectivity
matrix](../tutorials/build-a-connectivity-matrix.md).

- **Convergence** of a B cell: the number of different A cells with at least one linked synapse onto it.
- **Divergence** of an A cell: the number of different B cells it makes at least one linked synapse onto.
- **Synapses per pair**: how many linked synapses join one A cell to one B cell.

An unlinked synapse has no known partner, so it cannot add a partner. Every count is therefore a lower bound, and it
is lowest on the cells whose synapses were linked least. Beside each count the script writes the controls that show
this, one row per cell:

| Column | Means | Why it matters |
|---|---|---|
| `Linked %` | Share of the cell's inputs (for B cells: its postsynaptic sites) or outputs (for A cells: its synapses of the pathway's type, e.g. ribbons) that are linked to a partner on any cell | An unlinked half hides a partner. A low share means the count is far below the truth. |
| `Sections` | How many sections the cell spans | A cell spanning few sections is a fragment; its count covers only that piece. |
| `OffEdge` | Locations marked as leaving the volume or the traced area | Partners beyond the edge are missing. |
| `Fragment partners` | Partners that are themselves fragments | Two unmerged fragments of one real cell count as two partners and push convergence **up**. |

## Count rod bipolar convergence onto AII cells

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it with the presynaptic and the postsynaptic class:

   % check: run
   ```console
   python convergence.py --pre RodBC --post "GAC Aii" --out . --figure
   ```

   It reads every structure and link in RC1 and the extent of the cells involved (under a minute), prints the class
   estimates, and writes `rc1_convergence_RodBC_GACAii_post.csv` (one row per AII cell), `..._pre.csv` (one row
   per rod bipolar cell), `..._pairs.csv` (one row per connected pair), `..._rules.csv` and `..._linked.png`.

Labels are RC1's: `RodBC` for rod bipolar cells and `GAC Aii` for AII amacrine cells
([Which labels to trust](../explanation/which-labels-to-trust.md)). A label ending in `*` takes every label that
starts with it (`--pre "CBa*"`).

## Read the class estimates

The script prints one block for convergence and one for divergence, each with three inclusion rules. None of the
rules looks at the count being measured
([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md) explains
why that matters):

| Rule | Keeps |
|---|---|
| `every cell with a contact of this kind` | Every B cell with a postsynaptic site (or A cell with an output of the pathway's type). |
| `spans >= 100 sections, nothing off the edge` | Cells that are not fragments and have no location marked off the edge. |
| `... and >= 70% of these contacts linked` | Of those, cells whose inputs (or outputs) are mostly linked. |

Columns: `Cells` kept, `Connected` (cells with a count above zero), `Median`, `IQR` and `Max` of the per-cell count,
and `Median of connected`. Change the thresholds with `--min-sections` and `--min-linked`.

```{figure} ../_static/figures/convergence/rc1_convergence_RodBC_GACAii_linked.png
:alt: Two scatter plots, one above the other, one point per cell, each against the share of that cell's contacts linked to a partner, from 0 to 100 percent, with a dotted vertical line at 70 percent. Hollow grey circles are fragments or cells with a process off the edge; filled orange squares span at least 100 sections with nothing off the edge. Top, convergence: rod bipolar cells onto one AII cell. Cells with no inputs linked sit at zero; between 20 and 60 percent linked, most orange squares lie between 1 and 10 partners; the three orange squares at 100 percent linked have 10, 14 and 17 partners. Bottom, divergence: AII cells reached by one rod bipolar cell. Points spread from 0 to 6 at every linked share above about 30 percent, most between 1 and 3.
:width: 90%

Convergence of rod bipolar cells onto each AII cell (top) and divergence of each rod bipolar cell onto AII cells
(bottom), against the linked share of the cell's contacts, from
`convergence.py --pre RodBC --post "GAC Aii" --figure` (RC1 OData, 2026-12-06).
```

What the RC1 example shows (2026-12-06):

- **Convergence rises with linking.** AII cells whose inputs are barely linked show few or no rod bipolar partners;
  the AII cells whose inputs are almost all linked (514, 3679, 2610) have 10 to 17. The median over all AII cells is
  1, over whole cells about 4, and over well-linked whole cells about 14. The well-linked number agrees with the
  11.5 ± 3.7 rod bipolar cells per AII cell reported for four adjacent, carefully linked AII cells in RC1 (Marc et
  al. 2012). The lower medians measure linking, not biology.
- **Divergence moves less.** A rod bipolar cell reaches a median of 2 AII cells under every rule. Most rod bipolar
  outputs are linked, so the rules drop few cells; the cells with few outputs linked still reach fewer AII cells
  (the bottom plot), so the median of the poorly linked ones alone is lower.
- **Fragments are few here.** The script prints how many connected pairs have a fragment on either side (11 of
  196 on this date). Look at those pairs in Viking before trusting a convergence count that includes them.

So for convergence onto a class whose inputs are partly linked, report the well-linked cells and say how many they
are; for divergence from a well-linked class, the plain median is close.

`Linked %` is measured over **all** of a cell's inputs, because an unlinked postsynaptic site does not say which
class drove it. An AII cell also receives extensive input from amacrine cells and cone bipolar cells (Anderson et al. 2011), so AII 476 has
10 rod bipolar partners at 41 %, but 182 of its 309 postsynaptic sites are unlinked or linked to unlabelled cells,
so its rod bipolar share is 33 %. The rod bipolar share can never exceed the all-input share, so the all-input rule
is the lenient one: it can keep a cell whose rod bipolar inputs are not all found. For the stricter rule see
[Use the rod bipolar share of AII inputs as the linking rule for convergence](use-the-rod-bipolar-share-of-aii-inputs-as-the-linking-rule-for-convergence.md).

## Work with the tables in Python

Start `python` in the folder and paste:

% check: run
```python
from convergence import estimates, pathway

result = pathway("RodBC", "GAC Aii")
post, pre, pairs = result["post"], result["pre"], result["pairs"]
print(estimates(post, "Convergence", min_linked=70, min_sections=100))
print(post.sort_values("Convergence", ascending=False).head())
print(pairs["Synapses"].describe())
```

`post` and `pre` have one row per cell, indexed by cell ID, with the columns above plus `Inputs` or `Outputs` and
`Synapses` (linked synapses of the pathway on that cell). `pairs` has `PreCell`, `PostCell`, `Synapses`, and
`PreFragment` and `PostFragment`. Every ID opens in Viking ([Find a cell](find-a-cell.md)).

## Limits

- **Only linked synapses.** Counts are lower bounds; the rules above narrow the gap, they do not close it.
- **The volume edge.** RC1 is a column of tissue about 250 µm across (Anderson et al. 2011). A B cell near the side
  of the column loses the A cells beyond it, and annotators did not always mark `OffEdge` there. Compare
  convergence of cells near the centre and near the edge before you pool them.
- **Fragments in the A class.** A rod bipolar terminal traced as its own cell and never merged with its soma counts
  as a separate partner. `Fragment partners` and the pairs table show where; [Split or merge a
  cell](split-or-merge-a-cell.md) is how an annotator fixes it.
- **Labels are annotators' labels.** A partner with the wrong label is counted in the wrong pathway.

Record the date and the classes you queried ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ValueError: no linked synapse from a cell labelled '<pre>' onto one labelled '<post>'` | No class of that name, or no linked synapse between them | Labels are case- and space-sensitive (`GAC Aii`); quote labels with spaces; check the pair in [Find the partner classes of a cell class](find-the-partner-classes-of-a-cell-class.md) |
| `error: the following arguments are required: --pre, --post` | One class missing | Give both |
| `ModuleNotFoundError: No module named 'motifs'` | A shared script is not in the folder | Download all five scripts into one folder (step 2) |
| The third rule keeps 0 cells | No cell of the class is that well linked | Lower `--min-linked` and say so when you report the number |

## References

- Marc RE, Jones BW, Lauritzen JS, Watt CB, Anderson JR (2012) Building retinal connectomes. *Current Opinion in
  Neurobiology* 22(4): 568-574. [doi:10.1016/j.conb.2012.03.011](https://doi.org/10.1016/j.conb.2012.03.011).
  AII cell 476 with every rod bipolar cell that drives it; rod bipolar contacts per AII cell.
- Anderson JR, Jones BW, Watt CB, et al. (2011) Exploring the retinal connectome. *Molecular Vision* 17: 355-379.
  The AII amacrine cell's inputs in RC1.
- [Webvision](https://www.webvision.pitt.edu/): the rod pathway through rod bipolar and AII amacrine cells.
