---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/synapse_strata.py
  - connectomes-docs:media/scripts/stratification.py (cell_profile, overlap, STRATUM_BIN, MIN_IPL_CABLE_UM)
  - connectomes-docs:media/scripts/synapse_density.py (load_skeleton, place_contacts, on_skeleton, MAX_GAP_UM)
  - connectomes-docs:media/scripts/ipl_depth.py
  - connectomes-docs:media/scripts/cell_skeleton.py
  - connectomes-docs:media/scripts/compare_cell_class.py (class_cells, CONTACTS)
  - "Viking structure types: Ribbon Synapse, Conventional and BC Conventional Synapse are the presynaptic side of a link to a Postsynapse (structure-types-and-links.md)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); INL-IPL and IPL-GCL Boundary markers; every cell labelled CBb6 and GAC Aii: Locations, LocationLinks, child Structures and their Locations; 2026-12-06)"
---

# Compare a class's synapse depths with its arbor

Draw where an RC1 cell class makes its synapses, where it receives them, and where its gap junctions are, beside
where its processes run in the inner plexiform layer (IPL). No account and no Viking.

[Measure a cell's stratification profile](measure-a-cells-stratification-profile.md) gives the depths a cell's
cable occupies. Cable is not connectivity: a process can cross a stratum without a synapse there, and a cell can put
its outputs in one stratum and receive its inputs in another. This page measures the synapses on the same skeleton
and at the same depth scale, so the three profiles (cable, outputs, inputs) can be read side by side.

## Measure two classes

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`synapse_strata.py <../../media/scripts/synapse_strata.py>`,
   {download}`stratification.py <../../media/scripts/stratification.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.
3. Measure RC1's CBb6 ON cone bipolar cells and its AII amacrine cells (label `GAC Aii`):

   % check: run
   ```console
   python synapse_strata.py --label CBb6 --label "GAC Aii" --out . --figure
   ```

   It reads each cell in turn (about four minutes for these two classes), prints a line per cell, then one table
   per class. It writes:

   | File | Holds |
   |---|---|
   | `rc1_CBb6_GAC_Aii_synapse_strata.csv` | One row per cell, group and depth bin: `Contacts`, and `Share`, those contacts as a share of the cell's contacts of the group in the IPL. |
   | `rc1_CBb6_GAC_Aii_synapse_strata_cells.csv` | One row per cell and group: the columns below. |
   | `rc1_CBb6_GAC_Aii_synapse_strata_classes.csv` | One row per class, group and bin: `Cells`, `Mean`, `Q25`, `Q75`. Group `Cable` is the cable profile. |
   | `rc1_CBb6_GAC_Aii_synapse_strata.png` | The figure below. |

Repeat `--label` for more classes. Labels are spelled as in RC1; see "Find cells" in
[Query annotations with OData](query-annotations-with-odata.md).

## What the groups are

| Group | Contact types | The cell is |
|---|---|---|
| Output | Ribbon Synapse, Conventional, BC Conventional Synapse | presynaptic: it releases transmitter here |
| Input | Postsynapse | postsynaptic: another cell's synapse onto it |
| Gap junction | Gap Junction | coupled both ways |

These are the {term}`child structure`s an annotator drew on the cell; which side of a link each type sits on is in
[Structure types and links](../reference/structure-types-and-links.md). A contact counts whether or not it is linked
to a partner, so the profiles include synapses whose partner is not traced.

## Read the figure

```{figure} ../_static/figures/synapse-strata/rc1_CBb6_GAC_Aii_synapse_strata.png
:alt: Two panels side by side, CBb6 left and GAC Aii right. IPL depth runs down the page from 0 (INL border) to 1 (GCL border); the horizontal axis is the share per depth bin. A grey area is the cable profile; an orange solid line with circles is outputs, a blue dashed line with squares inputs, a green dotted line with triangles gap junctions. In CBb6 all peak together deep in the IPL. In GAC Aii outputs peak near the INL border; inputs and gap junctions are deep.
:width: 100%

Mean profiles of RC1's CBb6 and AII amacrine cells, in bins of 0.05 of the IPL: cable (grey), outputs, inputs and
gap junctions. A cell joins a contact profile only with 10 or more contacts of that group in the IPL. From
`synapse_strata.py --label CBb6 --label "GAC Aii" --figure` (RC1 OData, 2026-12-06).
```

Text version: in CBb6 the grey area and all three lines peak together at about 0.8 to 0.85 and are near zero above 0.6. In GAC Aii the grey area spreads through the whole IPL; the output line peaks at about 0.3 and is near zero below 0.5; the input line is low through the middle and peaks at about 0.85 to 0.95; the gap junction line is near zero above 0.5 and high from 0.6 to 0.9. A legend under each panel gives the number of cells behind each profile.

- **CBb6: outputs, inputs and cable coincide.** The axon terminal is where the cell's cable is, and it both makes
  ribbon synapses and receives amacrine cell synapses there. The thin cable above 0.6 is the axon descending to the
  terminal, with almost no synapses on it.
- **AII: the arbor is split by function.** Outputs (conventional synapses) sit in the outer IPL, around 0.3; inputs
  peak deep, near 0.9, and the gap junctions lie in the inner half. The cable profile alone shows one broad arbor
  and hides this. It agrees with the AII cell's lobular appendages in the OFF layer and arboreal dendrites in the ON
  layer, described for RC1 by Marc et al. (2014), *Frontiers in Neural Circuits* 8: 104
  ([PMID 25237297](https://pubmed.ncbi.nlm.nih.gov/25237297/)); [Webvision](https://www.webvision.pitt.edu/)
  explains the layers.

Each panel has its own horizontal scale: a narrow profile reaches higher shares than a broad one.

## What each cell's row means

| Column | Means |
|---|---|
| `Class`, `Cell`, `Group` | The label the cell was collected by, its ID and the contact group. |
| `Contacts`, `InIPL` | Contacts of the group counted on the skeleton, and those between IPL depths 0 and 1. |
| `Centroid`, `P10`, `P90` | Mean IPL depth of the contacts in the IPL, and the depths above which 90 % and 10 % of them lie. |
| `Shift` | `Centroid` minus the cell's cable centroid: below 0 the contacts sit toward the INL from the arbor's middle, above 0 toward the GCL. |
| `OverlapWithCable` | The overlap of the contact profile with the cell's cable profile (the sum over bins of the smaller share): 1 when the contacts are spread exactly like the cable, 0 when they share no depth. |

The printed table gives the class medians of `Centroid`, `Shift` and `OverlapWithCable` per group, and
`OutputInputOverlap`, the overlap of the class's mean output and input profiles. On 2026-12-06 it was about 0.9 for
CBb6 and about 0.3 for the AII cells.

To compare two classes statistically, take one value per cell from the cells file (for example the output
`Shift`) into [Compare two cell classes statistically](compare-two-cell-classes-statistically.md). Start `python` in
the folder and paste:

% check: run
```python
import pandas as pd
cells = pd.read_csv("rc1_CBb6_GAC_Aii_synapse_strata_cells.csv")
enough = cells[cells["InIPL"] >= 10]
print(enough.pivot_table(index="Class", columns="Group", values=["Centroid", "Shift"], aggfunc="median").round(2))
```

## Read the profiles with care

- **Both profiles come from the same skeleton.** A contact counts only when it sits on the cell's linked skeleton,
  within 1 µm of the process (`MAX_GAP_UM`); contacts on unlinked pieces are left out, as their cable is. The
  controls are explained in [Measure synapse density along a cell](measure-synapse-density-along-a-cell.md).
- **A missing peak may be missing annotation.** Where nobody marked synapses, the cable is there and the contacts
  are not. Before reading a gap in the output or input profile as biology, check with
  [Measure synapse density along a cell](measure-synapse-density-along-a-cell.md) (`--depth`) that the cells were
  annotated for synapses at that depth.
- **Contacts are profiled per cell, then averaged.** Every cell counts once, so a cell with hundreds of ribbons does
  not outweigh one with twenty. [Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)
  explains why. The number of cells behind each profile is in the legend and the `Cells` column, and is smaller
  than the class: cells under 50 µm of IPL cable or 10 contacts of a group are left out of that profile.
- **A contact's depth is the mean position of its shapes**, so a synapse drawn over several sections gets one depth.
  The bins are 0.05 of the IPL, for the reasons in
  [Measure a cell's stratification profile](measure-a-cells-stratification-profile.md).
- **Unlinked contacts count.** A profile of linked contacts only, or of contacts with one partner class, starts from
  [Find where two classes contact each other in the IPL](find-where-two-classes-contact-each-other-in-the-ipl.md).
- **RC1 only.** The IPL borders are marked only in RC1.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'stratification'` (or another script) | A shared script is not in the folder | Download all six scripts into one folder (step 2) |
| `synapse_strata.py: error: no cell is labelled 'CBB6'; labels must match exactly, including case and spaces` | The label is not spelled as in RC1 | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md) |
| `synapse_strata.py: error: the following arguments are required: --label` | No class was named | Add `--label` |
| `cell <ID>: no linked locations, left out` | The structure has no location links | Open it in Viking ([Find a cell](find-a-cell.md)); it may be drawn on one section |
| A group has no line in the figure for a class | No cell of the class has 10 contacts of that group in the IPL | The per-cell rows are still in the cells file |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib | Install it (step 1), or leave out `--figure` |
