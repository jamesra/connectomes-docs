---
page-kind: tutorial
sources:
  - connectomes-docs:media/scripts/cmp_intensity.py (cmp_samples: soma percentile per CMP channel, location X and Y in mosaic space)
  - connectomes-docs:media/scripts/stratification.py (run, MIN_IPL_CABLE_UM; Centroid, P10, P90)
  - connectomes-docs:media/scripts/partner_classes.py (partner_links with cells=)
  - connectomes-docs:media/scripts/compare_cell_class.py (class_cells, tracing_extent, CONTACTS)
  - connectomes-docs:media/scripts/ipl_depth.py, synapse_density.py, cell_skeleton.py (used by stratification.py)
  - connectomes-docs:source/how-to/match-an-unlabelled-cell-to-a-class.md
  - connectomes-docs:source/explanation/clustering-cells-into-types-and-circularity.md
  - "RC1 tiles:https://storage2.connectomes.pitt.edu/RC1_Crush/ (GABA and glycine Tilesets of the CMP sections; 2026-12-06)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (every cell labelled RodBC, CBa2, CBb5, GAC Aii, yAC Ai and cell 5838: Locations, LocationLinks, child Structures, NetworkLinks(IDs=[...],Hops=0), StructureSpatialCaches; label counts; 2026-12-06)"
  - "Rehearsal 2026-12-12, RC1 OData and public tiles: steps 3 to 10 run in one session with cmp_intensity.py's end sections (section 0 at section-1 soma positions); 158 cells with a GABA or glycine sample, 113 tested in step 9"
  - "Papers:9852595 (Vaney, Nelson and Pow 1998, J Neurosci 18: 10594-10602: glycine in ON cone bipolar cells through gap junctions with AII amacrine cells)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Molecular Vision: CMP in RC1)"
  - "Papers:25237297 (Marc et al. 2014, AII partners), 32332119 (Sigulinsky et al. 2020, CBb5 coupling with AII and ON cone bipolar cells), 27447117 (Lauritzen et al., AI cells and rod bipolar cells)"
---

# Type an unlabelled cell from CMP, stratification and partners together

In this tutorial you give an RC1 cell a type from three independent kinds of evidence at once: its molecular
signature ({term}`CMP`), where it stratifies, and which cells it connects to. You hide the cell's label first, so you
can see whether the method gets it right, and then test the method the same way on every cell where you can. It
takes about half an hour, eight minutes of it waiting for downloads. The result is a hypothesis about the cell's
type.

[Match an unlabelled cell to a class](../how-to/match-an-unlabelled-cell-to-a-class.md) lines one cell up against
candidate classes on {term}`stratification`, field and partners, and leaves the decision to you. Here you add the molecular
signature, combine the three into one score per class, and measure how often that score picks the right class
before you trust it on a cell whose type nobody knows.

You need Python 3.10 or later and an internet connection. No account and no Viking. You also
need the address of the volume's section-correction service; ask the volume's administrator for it (step 1).

## Choose the candidate classes

The method can only choose among the classes you give it. This tutorial uses five classes that each kind of evidence
separates differently:

| Class | Cells | Signature | Stratification | Partners |
|---|---|---|---|---|
| `RodBC` | Rod bipolar cells | Low GABA and glycine | Deep in the inner plexiform layer (IPL) | Output to AII cells, input from amacrine cells |
| `CBa2` | An OFF cone bipolar class | Low GABA and glycine | Shallow (OFF layer) | Input from AII cells, output to amacrine and ganglion cells |
| `CBb5` | An ON cone bipolar class | Low GABA; glycine from AII cells (step 8) | Middle of the ON layer | Gap junctions with AII and cone bipolar cells |
| `GAC Aii` | AII amacrine cells (glycinergic) | High glycine | Across the IPL | Rod bipolar input, gap junctions with cone bipolar cells |
| `yAC Ai` | AI amacrine cells (GABAergic) | High GABA | Deep | Input from and output to rod bipolar cells |

The partner column follows the RC1 papers: rod bipolar cells to AII cells, and AII cells to OFF cone bipolar cells
(Marc et al. 2014); `CBb5` coupling (Sigulinsky et al. 2020); AI cells (Lauritzen et al. 2016). See References.
[Which labels to trust](../explanation/which-labels-to-trust.md) explains RC1's labels.

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas pillow grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](../how-to/set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`cmp_intensity.py <../../media/scripts/cmp_intensity.py>`,
   {download}`stratification.py <../../media/scripts/stratification.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.

3. Start `python` in the folder and collect the cells of the five classes:

   % check: run
   ```python
   import numpy as np
   import pandas as pd
   from cmp_intensity import cmp_samples
   from compare_cell_class import CONTACTS, class_cells, tracing_extent
   from ipl_depth import load_ipl
   from partner_classes import partner_links
   from stratification import MIN_IPL_CABLE_UM, run

   CANDIDATES = ["RodBC", "CBa2", "CBb5", "GAC Aii", "yAC Ai"]
   cells = pd.concat([class_cells(label) for label in CANDIDATES])
   print(cells["Label"].value_counts())
   labels = cells["Label"]
   ```

   The OData service compares labels without regard to case, so its query for `CBa2` also returns the cell labelled
   `Cba2`. `class_cells` keeps only the exact spelling. Whether `Cba2` is a `CBa2` cell or a typing slip is the
   annotator's call; leave it out rather than guess.

## Measure the three kinds of evidence

Each kind of evidence becomes one table with a row per cell. The three functions below also work for cells outside
the candidate classes; step 9 uses that.

4. **Molecular signature.** For each cell with its {term}`soma` on a {term}`CMP` section, the GABA and glycine percentile of the soma
   core, as in [Export molecular (CMP) channel intensities per cell](../how-to/export-cmp-channel-intensities-per-cell.md):

   % check: run
   ```python
   def signature(ids):
       samples = cmp_samples(ids)
       table = samples.pivot_table(index="Cell", columns="Channel", values="Percentile", aggfunc="median")
       return table.reindex(columns=["GABA", "Glycine"]).dropna(how="all")

   cmp = signature(cells.index.tolist())
   print(len(cmp), "cells with a soma on a GABA or glycine section")
   ```

   The script samples the channel images at each soma location's `X` and `Y`. The CMP tiles are in each section's
   mosaic space, the space of `X` and `Y`; `VolumeX` and `VolumeY` would land a median 15 µm away on some sections.
   The first CMP section (0) has no soma locations of its own: a cell whose soma reaches section 1 is sampled there
   at its section-1 location, and its GABA and glycine on section 0 enter the median with the other sections.

5. **Stratification.** The centroid, 10th and 90th percentile IPL depth of each cell's cable, as in [Measure a cell's
   stratification profile](../how-to/measure-a-cells-stratification-profile.md). Cells with fewer than 100 locations
   are left out before their skeletons are built (about five minutes):

   % check: run
   ```python
   def stratification(ids):
       extent = tracing_extent(ids)
       traced = extent.index[extent["Locations"] >= 100].tolist()
       _, table = run({"cells": traced}, load_ipl())
       return table.loc[table["IPLCable_um"] >= MIN_IPL_CABLE_UM, ["Centroid", "P10", "P90"]]

   strat = stratification(cells.index.tolist())
   print(len(strat), "cells with at least", MIN_IPL_CABLE_UM, "um of cable in the IPL")
   ```

6. **Partners.** The share of each cell's linked synapses and gap junctions that go to each kind of partner, by
   direction, as in [Cluster cells by stratification and test the clusters with their
   partners](cluster-cells-by-stratification-and-test-with-partners.md). Partners are grouped coarsely, and
   unlabelled partners are left out:

   % check: run
   ```python
   def partner_kind(label):
       label = str(label)
       if label == "GAC Aii":
           return "AII"
       if label == "RodBC":
           return "rod bipolar"
       if label.startswith(("CB", "BC")):
           return "cone bipolar"
       if label.startswith("GC"):
           return "ganglion"
       if label.startswith(("AC", "yAC", "GAC")):
           return "amacrine"
       return None

   def partner_shares(ids):
       links, _ = partner_links(cells=ids)
       links = links[links["Contact"].isin(CONTACTS) & ~links["SameCell"]]
       links = links.assign(Kind=links["PartnerLabel"].map(partner_kind)).dropna(subset=["Kind"])
       links["Kind"] = links["Direction"].map({"out": "to ", "in": "from ", "both": "gap "}) + links["Kind"]
       per_cell = links.groupby("Cell").size()
       shares = pd.crosstab(links["Cell"], links["Kind"], normalize="index")
       return shares.loc[per_cell.index[per_cell >= 5]]

   partners = partner_shares(cells.index.tolist())
   print(len(partners), "cells with 5 or more links to labelled partners")
   ```

## Score a cell against each class

7. Define how typical a cell is of a class, on one kind of evidence: take the median of the class's cells, and ask
   what share of the class's cells lie at least as far from it as this cell does. A cell in the middle of the class
   scores near 1; a cell further out than every member scores 1 / (members + 1). The three kinds of evidence are
   then multiplied into one score per class:

   % check: run
   ```python
   EVIDENCE = {"CMP": cmp, "Stratification": strat, "Partners": partners}
   MIN_MEMBERS = 3

   def typicality(values, members):
       values = values.dropna()
       members = members[values.index].dropna()
       if values.empty or len(members) < MIN_MEMBERS:
           return np.nan
       centre = members.median()
       theirs = np.sqrt(((members - centre) ** 2).sum(axis=1))
       mine = np.sqrt(((values - centre) ** 2).sum())
       return (1 + (theirs >= mine).sum()) / (1 + len(members))

   def evidence(cell, known):
       rows = {}
       for name, table in EVIDENCE.items():
           if cell in table.index:
               rows[name] = {label: typicality(table.loc[cell],
                                               table[table.index.isin(known.index[known == label])])
                             for label in CANDIDATES}
       result = pd.DataFrame(rows).T
       result.loc["Combined"] = result.prod(skipna=False)
       return result
   ```

   `known` holds the labels the method may use. The cell being typed is never in it, so it never counts towards a
   class it is compared with. Distances stay within one kind of evidence, where the units agree (percentile, IPL
   depth, share); the product is what puts them together.

8. Hide the label of cell 5562 and type it:

   % check: run
   ```python
   UNKNOWN = 5562
   known = labels.drop(UNKNOWN)
   print(evidence(UNKNOWN, known).round(3))
   ```

   On 2026-12-12 it printed:

   ```text
                   RodBC   CBa2   CBb5  GAC Aii  yAC Ai
   CMP             0.015  0.105  0.850    0.516   0.077
   Stratification  0.078  0.050  0.833    0.070   0.439
   Partners        0.067  0.417  0.920    0.049   0.019
   Combined        0.000  0.002  0.652    0.002   0.001
   ```

   Read it row by row. The soma is rich in glycine (84 on section 0, 78 on section 30), and the molecular signature
   fits `CBb5` and, less well, an AII amacrine cell. Stratification rules out an AII cell (AII cells spread across the
   IPL; this cell's cable sits in the middle of the ON layer), and so do the partners. `CBb5` is the only class that
   no kind of evidence rejects, and its combined score is over a hundred times the next. Only now look at the label:

   % check: run
   ```python
   print(labels[UNKNOWN])
   ```

   It is `CBb5`. The glycine is real: cone bipolar cells coupled to AII cells by gap junctions take up glycine
   from them through those junctions (Vaney, Nelson and Pow 1998, in rabbit and rat retina). It is also why one
   kind of evidence is not enough.

## Test the method on every cell you can

One right answer is an anecdote. Hide each label in turn, type the cell from the others, and count how often the
method picks the annotators' label: a leave-one-out test.

9. Run it over every cell that has all three kinds of evidence, scoring each kind alone and the combination:

   % check: run
   ```python
   tested = sorted(set(cmp.index) & set(strat.index) & set(partners.index))
   rows = []
   for cell in tested:
       result = evidence(cell, labels.drop(cell))
       best = {name: row.idxmax() if row.notna().any() else None for name, row in result.iterrows()}
       rows.append({"Cell": cell, "Label": labels[cell], **best, "Score": result.loc["Combined"].max()})
   test = pd.DataFrame(rows).set_index("Cell")
   for name in [*EVIDENCE, "Combined"]:
       print(f"{name:15s} picks the annotators' label for {(test[name] == test['Label']).mean():.0%} "
             f"of {len(test)} cells")
   print(pd.crosstab(test["Label"], test["Combined"]))
   ```

   On 2026-12-12, over 113 cells, the molecular signature alone picked the annotators' label for 77 % of them,
   stratification alone for 56 %, partners alone for 81 %, and the three together for 92 %. Each kind fails
   differently: CMP reads some AII cells (6 of 36) and rod bipolar cells (6 of 33) as `CBa2`, the classes with
   low signal on both channels; stratification confuses the classes deep in the IPL (13 of 15 AI cells read as AII
   cells); partners send some cells of every class
   to `CBa2`, the class whose partners are the most mixed. The rows of the table are the annotators' labels, the
   columns the method's choice; the few cells off the diagonal are the ones to open in Viking ([Find a
   cell](../how-to/find-a-cell.md)).

   What the test measures is **agreement with the annotators**, not truth. The labels were given partly from the
   same kinds of evidence, including the molecular signature ([Export molecular (CMP) channel intensities per
   cell](../how-to/export-cmp-channel-intensities-per-cell.md), Lauritzen et al. 2016), so agreement is consistency
   ([Clustering cells into types, and why it can be circular](../explanation/clustering-cells-into-types-and-circularity.md)).
   It does tell you the method reproduces the classification on cells it has not seen, which you need before you
   use it on cells nobody has classified.

## Try a cell from outside the list

10. Cell 5838 is labelled `CBb6`, a class not among the candidates. Measure it the same way and score it:

    % check: run
    ```python
    OUTSIDE = 5838
    cmp = pd.concat([cmp, signature([OUTSIDE])])
    strat = pd.concat([strat, stratification([OUTSIDE])])
    partners = pd.concat([partners, partner_shares([OUTSIDE])]).fillna(0)
    EVIDENCE = {"CMP": cmp, "Stratification": strat, "Partners": partners}
    print(evidence(OUTSIDE, labels).round(3))
    ```

    On 2026-12-12 the method named `GAC Aii`, with a combined score of about 0.11: higher than the score of 62 % of
    the cells it typed correctly in step 9. A low score does not warn you reliably that the right class is missing.
    The method always answers with one of the classes you gave it.

So the candidate list decides what the method can find. For a cell with only a broad label, make the list every
narrow class of its family (every `CBb` class for a `CBb` cell, as in [Match an unlabelled cell to a
class](../how-to/match-an-unlabelled-cell-to-a-class.md)), run step 9 on that list first, and type the cell only if
the test shows the classes can be told apart.

## Write it up as a hypothesis

For a cell you typed this way, record:

- **The candidates** and why they are the complete list for the cell's family.
- **The evidence per kind:** the typicality table of step 8, with the date of the run. Say which kind decided, and
  which disagreed.
- **The leave-one-out result** for the same candidates: how often each kind and the combination picked the
  annotators' label, and which classes were confused.
- **What can still mislead:** partner kinds come from partners' labels, which annotators gave; the three kinds are
  multiplied as if independent, and they are not entirely (a cell's partners and its depth go together); classes
  with few measured cells give coarse scores.

Keep your type in a column of its own beside the database label, and report it to the lab with the evidence
([Match an unlabelled cell to a class](../how-to/match-an-unlabelled-cell-to-a-class.md), "Record the hypothesis").
Save the test table with [Make an analysis reproducible](../how-to/make-an-analysis-reproducible.md):

% check: run
```python
test.to_csv("rc1_type_by_three_kinds_of_evidence.csv")
```

## What you learned

- Each kind of evidence separates some classes and confuses others; together they agree with the annotators far
  more often than any one alone.
- Hiding a label and testing on every cell you can tells you how far to trust the method before you use it on an
  unknown cell.
- Agreement with annotators' labels is consistency, not confirmation.
- The method can only find a class you list, and its score does not say when the right one is missing.

Next: try other candidate lists (all `CBb` classes, or all `yAC` classes), and see which kinds of evidence separate
them.

## References

- Vaney DI, Nelson JC, Pow DV (1998) Neurotransmitter coupling through gap junctions in the retina. *Journal of
  Neuroscience* 18(24): 10594-10602. [doi:10.1523/JNEUROSCI.18-24-10594.1998](https://doi.org/10.1523/JNEUROSCI.18-24-10594.1998).
  Glycine in cone bipolar cells comes from glycinergic amacrine cells through gap junctions.
- Anderson JR, Jones BW, Watt CB, et al. (2011) Exploring the retinal connectome. *Molecular Vision* 17: 355-379.
- Lauritzen JS, Sigulinsky CL, Anderson JR, et al. (2016) Rod-cone crossover connectome of mammalian bipolar
  cells. *Journal of Comparative Neurology*. [doi:10.1002/cne.24084](https://doi.org/10.1002/cne.24084).
- Marc RE, Anderson JR, Jones BW, et al. (2014) The AII amacrine cell connectome: a dense network hub. *Frontiers in
  Neural Circuits* 8: 104. [PMID 25237297](https://pubmed.ncbi.nlm.nih.gov/25237297/).
- Sigulinsky CL, Anderson JR, Kerzner E, et al. (2020) Network architecture of gap junctional coupling among parallel
  processing channels in the mammalian retina. *Journal of Neuroscience* 40(23): 4483-4511.
  [PMID 32332119](https://pubmed.ncbi.nlm.nih.gov/32332119/).
