---
page-kind: explanation
sources:
  - connectomes-docs:source/explanation/which-labels-to-trust.md (labels are annotator-typed text; label history in notes)
  - connectomes-docs:source/how-to/match-an-unlabelled-cell-to-a-class.md (matching evidence: stratification, field, partners)
  - connectomes-docs:media/scripts/stratification.py, match_cell.py, partner_classes.py, field_coverage.py
  - "Kriegeskorte N et al. (2009) Nat Neurosci 12: 535-540, PMID 19396166"
  - "Gao LL, Bien J, Witten D (2024) J Am Stat Assoc 119: 332-342, PMID 38660582"
  - "Seung HS, Sümbül U (2014) Neuron 83: 1262-1272, PMID 25233310"
  - "Wässle H, Riemann HJ (1978) Proc R Soc Lond B 200: 441-461, PMID 26058"
---

# Clustering cells into types, and why it can be circular

Why a difference between cell types can be an artefact of how the types were drawn, and how to choose the evidence
for a type and the evidence for a finding so that one does not decide the other.

Most analyses on this site start from a class: every cell labelled `CBb6`, or `GAC Aii`. A class is a grouping of
cells someone made from evidence: where the cell stratifies, how large its field is, which cells it connects to,
and its molecular signature. In RC1 that someone is usually an annotator
([Which labels to trust](which-labels-to-trust.md)); it can also be you, matching cells to classes
([Match an unlabelled cell to a class](../how-to/match-an-unlabelled-cell-to-a-class.md)) or clustering them. Either
way, the groups carry the evidence used to make them.

## The circle

If cells are grouped by a feature, the groups differ in that feature, whatever the tissue. Split any set of cells
in two by stratification depth, and the two halves differ in depth with a tiny p-value, even when the depths form
one continuous spread with no types in it. The test assumes the groups were fixed before the data were looked at;
here the data drew the groups. Kriegeskorte et al. (2009, *Nature Neuroscience* 12: 535-540,
[PMID 19396166](https://pubmed.ncbi.nlm.nih.gov/19396166/)) call this double dipping; Gao, Bien and Witten (2024,
*Journal of the American Statistical Association* 119: 332-342,
[PMID 38660582](https://pubmed.ncbi.nlm.nih.gov/38660582/)) show how far an ordinary test after clustering
overstates the evidence, and give a test that corrects for it.

The same happens less visibly:

- **A type defined by stratification, then "found" to stratify differently.** If CBb5 and CBb6 were told apart
  by depth, a test of their depths ([Measure a cell's stratification profile](../how-to/measure-a-cells-stratification-profile.md))
  restates the definition.
- **A type defined by its partners, then "found" to connect differently.** If a cell was labelled from whom it
  synapses with, its class's partner table
  ([Find the partner classes of a cell class](../how-to/find-the-partner-classes-of-a-cell-class.md)) is partly the
  labelling rule. This is the most important case for a connectome, where connectivity is the result.
- **Cells added to a class because they look like it.** Each matched cell pulls the class toward its own centre,
  so the class looks more uniform and further from its neighbours than it is.
- **Cells left out because they don't fit.** Dropping the in-between cells as "uncertain" widens the gap between
  the classes that remain.

None of this makes the types wrong. It means the difference used to draw a boundary is not also evidence that the
boundary is real.

## Breaking the circle

Use one kind of evidence to define the groups and a different, independent kind to test them.

| Define the type by | Then test, independently | Not |
|---|---|---|
| Stratification and field size | Partners and synapse counts | Stratification |
| Molecular signature ([View molecular channels](../how-to/view-molecular-channels.md)) | Morphology or connectivity | The molecular channels used |
| Connectivity | Stratification, molecular signature | Connectivity |

Where you cannot separate them, say which evidence made each label and report the result as consistent with the
types rather than as a test of them.

Three checks don't depend on the feature used to draw the groups:

- **Tiling.** The cells of one retinal type cover the retina once, with dendritic fields that tile with little
  overlap, while cells of different types overlap freely (Wässle and Riemann 1978, *Proceedings of the Royal Society
  B* 200: 441-461, [PMID 26058](https://pubmed.ncbi.nlm.nih.gov/26058/); Seung and Sümbül 2014, *Neuron* 83:
  1262-1272, [PMID 25233310](https://pubmed.ncbi.nlm.nih.gov/25233310/)). A candidate type whose fields tile
  ([Measure dendritic field coverage and tiling](../how-to/measure-dendritic-field-coverage-and-tiling.md)) is
  supported by a criterion that was not used to draw it; two candidate types whose fields tile only when merged are
  probably one.
- **Held-out cells.** Draw the boundary on some cells and test on others. RC1 classes are small, so this costs
  power, but a difference that survives it is not the boundary restated.
- **Stability.** A real type stays together when the features, the cells or the clustering method change a little.
  Report how often each cell changes group.

Worked example: [Cluster cells by stratification and test the clusters with their partners](../tutorials/cluster-cells-by-stratification-and-test-with-partners.md).

## Why matching one cell to a class stays a hypothesis

Matching a single unlabelled cell to a class ([Match an unlabelled cell to a class](../how-to/match-an-unlabelled-cell-to-a-class.md))
meets the same limits on a small scale:

- **The classes are labels too.** Each candidate class is the set of cells annotators gave that label, and RC1's
  narrow bipolar classes were revised as a group ([Which labels to trust](which-labels-to-trust.md)). A cell
  matching a class matches the current labels, not a defined type.
- **Partner labels are hypotheses.** A gap junction with a `CBb3` cell is evidence only as far as that cell's label
  is. Partners whose classes are well established and fully traced are stronger evidence.
- **Size measures depend on tracing.** A field or cable smaller than the class's may be a cell traced only in part
  ([Compare the cells of one class](../tutorials/compare-cells-of-one-class.md)), so a low rank is not yet a
  difference.
- **Classes that share a depth need other evidence.** In RC1, CBb3 and CBb4 overlap heavily in depth; neighbouring
  classes are often told apart by partners, molecular signature
  ([View molecular channels](../how-to/view-molecular-channels.md)) or the criteria in the lab's papers
  ([Cite the data and tools](../reference/cite-the-data-and-tools.md)).
- **A matched cell makes its class look more uniform** (the circle above), so it stays out of tests between classes.

## What this means for RC1 data

- **The label is part of the method.** Record, with any class-level result, which classes you used, what evidence
  defined them as far as you know (the notes may say; [Which labels to trust](which-labels-to-trust.md)), and which
  cells you classified yourself ([Make an analysis reproducible](../how-to/make-an-analysis-reproducible.md)).
- **Keep matched cells apart.** Cells you placed in a class with
  [Match an unlabelled cell to a class](../how-to/match-an-unlabelled-cell-to-a-class.md) stay out of tests between
  classes, or are reported separately.
- **Tracing completeness is a feature too.** Fragments differ from whole cells in cable, field and synapse count;
  a clustering that splits a class by size may be splitting it by how far annotators traced it
  ([Statistics across cells and tracing bias](statistics-across-cells-and-tracing-bias.md)).
- **The cell is the sample.** Types are drawn over cells, and so are tests between them: one value per cell, as in
  [Compare two cell classes statistically](../how-to/compare-two-cell-classes-statistically.md).
