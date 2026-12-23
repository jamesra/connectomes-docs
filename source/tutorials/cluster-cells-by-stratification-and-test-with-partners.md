---
page-kind: tutorial
sources:
  - connectomes-docs:media/scripts/stratification.py (run, MIN_IPL_CABLE_UM; Centroid and P90 per cell)
  - connectomes-docs:media/scripts/partner_classes.py (partner_links with cells=)
  - connectomes-docs:media/scripts/compare_cell_class.py (class_cells, CONTACTS)
  - connectomes-docs:media/scripts/ipl_depth.py, synapse_density.py, cell_skeleton.py (used by stratification.py)
  - connectomes-docs:source/explanation/clustering-cells-into-types-and-circularity.md
  - "scikit-learn 1.9 (KMeans: n_init, random_state, predict)"
  - "Papers:32332119 (Sigulinsky et al. 2020: CBb3/3n/4/4w co-stratify in stratum 3 to upper 4, CBb5 in 4, CBb6 in 4-5; CBb3 never couples with AII cells, 3 of 6 CBb4 cells do not)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); IPL boundary markers; every cell labelled CBb3, CBb4, CBb5 and CBb6: Locations, LocationLinks, child Structures, NetworkLinks(IDs=[...],Hops=0); label counts of CB and CBb; 2026-12-06; tutorial rerun 2026-12-08)"
---

# Cluster cells by stratification and test the clusters with their partners

In this tutorial you split a group of RC1 {term}`bipolar cells <bipolar cell>` into candidate types by where they
stratify, then test the
split with evidence it never saw: the partners of cells held out of the clustering. It takes about half an hour,
most of it reading. The result is a hypothesis about types, and the last step writes it up as one.

[Clustering cells into types, and why it can be circular](../explanation/clustering-cells-into-types-and-circularity.md)
explains why a difference used to draw groups is not evidence that the groups are real. Here you follow its advice
on real data: one kind of evidence ({term}`stratification`) defines the groups, another (partners) tests them, on cells
that took no part in defining them, and the stability of each cell's group is measured.

You need Python 3.10 or later and an internet connection. No account and no Viking. You also
need the address of the volume's section-correction service; ask the volume's administrator for it (step 1).

## Choose the cells

RC1's broad bipolar {term}`labels <label>` (`CB`, `CBb`) are mostly short {term}`fragments <fragment>`: on
2026-12-06 the median `CBb` cell had about 30 µm of {term}`cable <cable length>` in the
{term}`inner plexiform layer` (IPL), too little for a {term}`stratification profile`. So this tutorial makes
its own broad group: every cell labelled `CBb3`, `CBb4`, `CBb5` or `CBb6`, the
{term}`ON cone bipolar <ON cone bipolar cell>` classes of
[Measure a cell's stratification profile](../how-to/measure-a-cells-stratification-profile.md), with the labels put
aside until the end. Because the cells have labels, you can see at the end how the clusters compare with them, and
why that comparison is not a test.

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas scikit-learn grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](../how-to/set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`stratification.py <../../media/scripts/stratification.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.

3. Start `python` in the folder. Measure every cell's stratification (about four minutes), and keep the labels in a
   separate table you will not look at until step 9:

   % check: run
   ```python
   import numpy as np
   import pandas as pd
   from compare_cell_class import CONTACTS, class_cells
   from ipl_depth import load_ipl
   from partner_classes import partner_links
   from stratification import MIN_IPL_CABLE_UM, run

   group = pd.concat([class_cells(label) for label in ["CBb3", "CBb4", "CBb5", "CBb6"]])
   labels = group["Label"]  # put aside until step 9
   profiles, cells = run({"ON cone bipolar": group.index.tolist()}, load_ipl())
   cells = cells[cells["IPLCable_um"] >= MIN_IPL_CABLE_UM]
   print(len(cells), "cells with at least", MIN_IPL_CABLE_UM, "um of cable in the IPL")
   ```

   Each cell's `Centroid` is the mean IPL depth of its cable, and `P90` the depth above which 90 % of it lies: the
   bottom of its {term}`axon terminal`. Depth 0 is the {term}`inner nuclear layer` border and 1 the
   {term}`ganglion cell layer` border.

## Define the clusters on half of the cells

4. Split the cells at random into a **define** half and a **test** half. The seed makes the split repeatable; write
   it down:

   % check: run
   ```python
   rng = np.random.default_rng(1)
   define = rng.random(len(cells)) < 0.5
   cells["Half"] = np.where(define, "define", "test")
   print(cells["Half"].value_counts())
   ```

5. Cluster the define half by stratification only. The two features are scaled to the same spread first, so
   neither outweighs the other because of its units. `K` is a choice: two clusters, ON cone bipolar cells
   stratifying higher and lower in the ON layer.

   % check: run
   ```python
   from sklearn.cluster import KMeans

   FEATURES, K = ["Centroid", "P90"], 2
   x = cells[FEATURES].to_numpy()
   z = (x - x[define].mean(axis=0)) / x[define].std(axis=0)
   model = KMeans(K, n_init=10, random_state=1).fit(z[define])
   # Number the clusters by depth, 0 = shallowest, so the numbers mean the same in every run.
   rank = {old: new for new, old in enumerate(np.argsort(model.cluster_centers_[:, 0]))}
   cells["Cluster"] = [rank[c] for c in model.predict(z)]
   print(cells.groupby(["Half", "Cluster"])[FEATURES].median().round(2))
   ```

   `predict` puts every cell, the test half too, in the cluster with the nearest centre. The test cells did not move
   the centres.

   The two clusters differ in depth: that is how they were made. A test of depth between them, on either half,
   restates the clustering. The test half's depths were used to assign it, so even there a depth difference is no
   evidence.

## Test the clusters with partners

6. Collect each cell's linked {term}`synapses <synapse>` and {term}`gap junctions <gap junction>`, and sum them by
   the kind of partner. Coarse groups keep
   the test from depending on fine partner labels that may themselves have been given from these cells' contacts:

   % check: run
   ```python
   links, _ = partner_links(cells=cells.index.tolist())
   links = links[links["Contact"].isin(CONTACTS) & ~links["SameCell"]]

   def partner_kind(label):
       label = str(label)
       if label == "GAC Aii":
           return "AII amacrine"
       if label.startswith("yAC SAC"):
           return "starburst"
       if label.startswith("GC"):
           return "ganglion"
       if label.startswith(("AC", "yAC", "GAC")):
           return "other amacrine"
       if label.startswith(("CB", "BC", "RodBC")):
           return "bipolar"
       return "unlabelled"

   links["Kind"] = links["PartnerLabel"].map(partner_kind)
   partners = pd.crosstab(links["Cell"], links["Kind"], normalize="index")
   print(partners.round(2).head())
   ```

   Each row is one cell: the share of its linked contacts that go to each kind of partner. A share per cell, not a
   count, so a fully traced cell does not count for more than a partly traced one.

7. Choose the test statistic before you look at the result: the summed difference between the two clusters' mean
   partner shares, on the **test half only**. Its p-value (a {term}`permutation test`) is the share of random
   relabellings of the test cells that give a difference at least as large:

   % check: run
   ```python
   test = cells[cells["Half"] == "test"].join(partners, how="inner")
   kinds = list(partners.columns)

   def difference(cluster):
       means = test[kinds].groupby(cluster).mean()
       return float((means.loc[0] - means.loc[1]).abs().sum())

   observed = difference(test["Cluster"].to_numpy())
   shuffled = [difference(rng.permutation(test["Cluster"].to_numpy())) for _ in range(5000)]
   p = (1 + sum(s >= observed for s in shuffled)) / (1 + len(shuffled))
   print(len(test), "test cells; difference", round(observed, 2), "; p =", round(p, 4))
   print(test.groupby("Cluster")[kinds].mean().round(2))
   ```

   On 2026-12-08, with 50 test cells, the difference was about 0.67 and no relabelling of 5000 reached it. The
   shallower cluster's links went mostly to other bipolar cells and {term}`amacrine cells <amacrine cell>` and almost
   never to {term}`AII amacrine cells <AII amacrine cell>`; the deeper cluster's went to AII cells for about 15 % of its links. The partners differ, and nothing about
   partners was used to make the clusters.

## Check that the clusters are stable

8. Repeat the split and the clustering 200 times with different seeds, and count how often each cell lands in the
   same cluster:

   % check: run
   ```python
   votes = np.zeros((len(cells), K))
   for seed in range(200):
       half = np.random.default_rng(100 + seed).random(len(cells)) < 0.5
       zz = (x - x[half].mean(axis=0)) / x[half].std(axis=0)
       fit = KMeans(K, n_init=10, random_state=seed).fit(zz[half])
       order = {old: new for new, old in enumerate(np.argsort(fit.cluster_centers_[:, 0]))}
       votes[np.arange(len(cells)), [order[c] for c in fit.predict(zz)]] += 1
   cells["Stability"] = votes.max(axis=1) / votes.sum(axis=1)
   print(cells["Stability"].describe().round(2))
   print(cells[cells["Stability"] < 0.9][FEATURES + ["Stability"]])
   ```

   A cell with a stability near 0.5 sits between the clusters: its group depends on which cells happened to define
   them. On 2026-12-08 two cells of 88 were below 0.9, one of them near 0.5. Report such cells as unassigned rather
   than forcing them into a group.

## Only now, compare with the labels

9. Bring the labels back:

   % check: run
   ```python
   cells["Label"] = labels
   print(pd.crosstab([cells["Half"], cells["Cluster"]], cells["Label"]))
   ```

   On 2026-12-08 the shallower cluster held almost all CBb3 and CBb4 cells and the deeper one almost all CBb5 and
   CBb6 cells. This is **not** a test of the clusters, or of the labels: annotators may have told these classes
   apart partly by where they stratify, so agreement can be the same evidence seen twice. It says only that the
   clusters and the labels are consistent.

   Both results agree with the published classes: CBb3 and CBb4 cells co-stratify high in the ON layer and CBb5 and
   CBb6 cells deeper, and CBb3 cells never couple with AII cells while only some CBb4 cells do (Sigulinsky et al. 2020,
   [PMID 32332119](https://pubmed.ncbi.nlm.nih.gov/32332119/)). That paper used the same volume and largely the same
   labels, so the agreement is expected, not independent evidence.

## Write it up as a hypothesis

The result supports a hypothesis, not a finding of two types. A fair write-up says:

- **What defined the groups:** k-means with two clusters on `Centroid` and `P90`, fitted to a random half of the
  88 cells with 50 µm or more of IPL cable (seed 1), on the date of the run.
- **What tested them:** the partner shares of the held-out half, a statistic chosen before looking, and its
  permutation p-value. Name the partner grouping.
- **How stable they were,** and which cells you left unassigned.
- **What could still make it circular:** the cells entered the group because annotators labelled them CBb3 to CBb6;
  partner labels are annotator judgements too ([Which labels to trust](../explanation/which-labels-to-trust.md));
  and partners are as complete as the linking
  ([Find the partner classes of a cell class](../how-to/find-the-partner-classes-of-a-cell-class.md) gives the
  linked share). A test of tiling, which uses neither depth nor partners, would add independent support
  ([Measure dendritic field coverage and tiling](../how-to/measure-dendritic-field-coverage-and-tiling.md)).
- **What you did not try:** other values of `K`, other features. Try `K = 3` in step 5 and see whether the third
  cluster is stable and differs in partners; if you choose `K` after seeing partner results, the partner test is no
  longer independent.

Save the cell table with its clusters and the run's date with
[Make an analysis reproducible](../how-to/make-an-analysis-reproducible.md):

% check: run
```python
cells.to_csv("rc1_on_cone_bipolar_clusters.csv")
```

## What you learned

- Clusters drawn from one kind of evidence must be tested with another: here stratification drew them and partners
  tested them.
- Test cells must take no part in drawing the groups, and the statistic is fixed before you look.
- Stability shows which cells' groups are a matter of chance.
- Agreement with annotators' labels is consistency, not confirmation.

Next: compare the two clusters on other measures, one value per cell, with
[Compare two cell classes statistically](../how-to/compare-two-cell-classes-statistically.md), reporting that the
groups were drawn from stratification.
