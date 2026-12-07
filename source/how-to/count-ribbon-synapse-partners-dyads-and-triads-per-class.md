---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/ribbon_partners.py (this page's script)
  - connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links: linked contacts, oriented pre to post, cell-to-itself links left out)
  - connectomes-docs:media/scripts/class_stats.py (permutation test, Cliff's delta, Holm)
  - connectomes-docs:source/how-to/trace-a-dyad-or-triad.md (one presynaptic half linked once to each partner; a second half over one ribbon)
  - "Viking-Net4.8:AnnotationVizLib/Graph/Neurons/NeuronGraph.cs (NeuronEdge.Links: one entry per structure link)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes 35, 73, 267; Structures and StructureLinks of every cell labelled CBb3, CBb3n, CBb5 and CBb6; 2026-12-07)"
---

(ribbon-partners)=
# Count ribbon synapse partners (dyads and triads) per class

Count how many postsynaptic cells each ribbon synapse feeds (one, a dyad, a triad or more), per cell, and test
whether two classes differ, with each cell as one sample. The example is RC1's ON cone bipolar labels `CBb3`
against `CBb3n`, beside `CBb5` against `CBb6`, a pair everyone accepts as two types. No account and no Viking.

At a bipolar cell's {term}`ribbon synapse` the ribbon usually faces two processes across the cleft, sometimes three
([Trace a dyad or triad](trace-a-dyad-or-triad.md)). How many partners each release site has says how far one
release spreads, and it is a number models of the bipolar output need. Annotators record it as one presynaptic half
on the bipolar cell with one {term}`structure link` to the postsynaptic half on each partner; the script counts those
links. The method follows [Compare two cell classes statistically](compare-two-cell-classes-statistically.md).

The main thing to know before you start: **a partner nobody linked is not counted.** A dyad with one of its two
partners linked looks like a single partner. Step 2 shows how strongly that drives the numbers on RC1.

(ribbon-partners-what)=
## What is counted

| Column | Means |
|---|---|
| `RibbonSites` | Ribbon synapse structures on the cell, with two that are linked to the same postsynaptic half counted once: one ribbon drawn as two presynaptic halves. |
| `LinkedSites`, `Linked %` | Sites with at least one partner linked, as a number and as a share of `RibbonSites`. |
| `Monads`, `Dyads`, `Triads`, `FourPlus` | Linked sites with 1, 2, 3, and 4 or more partner cells. Two postsynaptic halves on one partner cell are one partner. |
| `PartnersPerSite` | Mean partner cells per linked site. |
| `Dyad+ %` | Share of linked sites with 2 partners or more. |

Only links to a postsynaptic half on another cell count. A link to glia (RC1: Glial Adjacency) is not a partner
([Mark contacts that carry no signal](mark-contacts-that-carry-no-signal.md)), and neither is a link from a cell to
itself. Partner counts read no positions, so RC1's stale volume positions
({ref}`RC1 volume positions <rc1-volume-positions-stale>`) do not affect them.

(ribbon-partners-steps)=
## 1. Count the partners

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`ribbon_partners.py <../../media/scripts/ribbon_partners.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`class_stats.py <../../media/scripts/class_stats.py>` into the folder.
3. Count both pairs (about half a minute; it reads every link of the volume once):

   % check: run
   ```console
   python ribbon_partners.py --label CBb3 --label CBb3n --label CBb5 --label CBb6 --out .
   ```

It prints one line per label and writes `rc1_<label>_ribbon_partners.csv` (one row per cell, the columns above) and
`rc1_<label>_ribbon_sites.csv` (one row per release site, with its ribbon IDs, partner cells and their labels, to
look at in Viking). On 2026-12-07:

```text
CBb3: 29 cells with ribbons, 2510 ribbon synapses in 2469 release sites, 722 with a linked partner; partners per linked site {1: 517, 2: 183, 3: 22}
CBb3n: 47 cells with ribbons, 2560 ribbon synapses in 2554 release sites, 861 with a linked partner; partners per linked site {1: 603, 2: 227, 3: 26, 4: 5}
CBb5: 25 cells with ribbons, 3125 ribbon synapses in 3070 release sites, 1356 with a linked partner; partners per linked site {1: 796, 2: 453, 3: 91, 4: 14, 5: 2}
CBb6: 17 cells with ribbons, 2404 ribbon synapses in 2299 release sites, 631 with a linked partner; partners per linked site {1: 477, 2: 135, 3: 15, 4: 3, 5: 1}
```

Most of RC1's ribbon synapses of these labels have no partner linked yet, and most linked ones have one partner.
Pooled like this, the counts say more about linking than about the cells.

(ribbon-partners-rule)=
## 2. Decide which cells go in

Write the rule down before you look at the comparison. A share needs enough linked sites to estimate it: here at
least 10 per cell. Then look at the figure: how many partners a cell's ribbons show rises with how many of its
ribbons are linked at all.

```{figure} ../_static/figures/ribbon-partners/rc1_ribbon_partners.png
:alt: Scatter plot, one marker per RC1 cell with at least 10 linked ribbon sites. Horizontal axis, ribbon sites with a linked partner, 0 to 100 per cent; vertical axis, linked sites with 2 or more partners, 0 to 100 per cent. CBb3 blue circles, CBb3n orange squares, CBb5 green triangles, CBb6 pink diamonds. A dashed vertical line at 50 per cent. Left of it most cells sit between 0 and 25 per cent dyads or more; right of it most sit between 25 and 60 per cent. Only 3 CBb3 cells, 9 CBb3n, 6 CBb5 and 4 CBb6 lie right of the line.
:width: 80%

Per RC1 cell, the share of its ribbon sites with a linked partner against the share of those with two or more
partners, from `ribbon_partners.py --figure` (RC1 OData, 2026-12-07). The dashed line is the stricter rule of step 3.
```

The rank correlation between `Linked %` and `Dyad+ %` is 0.71 to 0.88 within each of the four labels. A cell whose
annotator linked only one partner per ribbon, or linked few ribbons, shows mostly single partners. So the stricter
rule asks for cells that were linked thoroughly: at least half of their ribbon sites linked. That rule reads the
tracing, not the partner counts, so it can be set before the comparison. It leaves few cells.

Check also that the classes are complete ([Check that a class is complete](check-that-a-class-is-complete-before-population-statistics.md))
and how much of each class is linked ([Build a class-by-class connectivity matrix](../tutorials/build-a-connectivity-matrix.md),
the coverage table).

(ribbon-partners-test)=
## 3. Test the difference

Start `python` in the folder and paste. It prints the correlation per label, then for each pair the cells kept,
the medians, Cliff's delta with its 95 % interval and the permutation p, plain and Holm-corrected
([Compare two cell classes statistically](compare-two-cell-classes-statistically.md), "Run the comparison", says
how to read each row), under both rules:

% check: run
```python
import pandas as pd
from class_stats import compare

pd.set_option("display.width", 200)

def load(label, min_linked_percent=0):
    cells = pd.read_csv(f"rc1_{label}_ribbon_partners.csv")
    return cells[(cells["LinkedSites"] >= 10) & (cells["Linked %"] >= min_linked_percent)]

for label in ("CBb3", "CBb3n", "CBb5", "CBb6"):
    cells = load(label)
    rho = cells["Linked %"].rank().corr(cells["Dyad+ %"].rank())
    print(f"{label}: {len(cells)} cells; rank correlation of Linked % with Dyad+ %: {rho:.2f}")

measures = ["PartnersPerSite", "Dyad+ %"]
for a, b in (("CBb3", "CBb3n"), ("CBb5", "CBb6")):
    print("\nevery cell with 10 linked sites or more")
    print(compare(load(a), load(b), measures + ["Linked %"], (a, b)).T.to_string())
    print("\nand at least half of its sites linked")
    print(compare(load(a, 50), load(b, 50), measures, (a, b)).T.to_string())
```

(ribbon-partners-result)=
## 4. Read the result

On 2026-12-07:

| Rule | Measure | `CBb3` against `CBb3n` | `CBb5` against `CBb6` (trusted) |
|---|---|---|---|
| 10 linked sites | Cells | 16 and 21 | 19 and 11 |
| 10 linked sites | Partners per linked site | 1.12 and 1.26; Cliff's delta -0.27 (-0.63 to 0.10), Holm p = 0.31 | 1.17 and 1.18; delta 0.17 (-0.24 to 0.56), Holm p = 1.0 |
| 10 linked sites | Linked sites with 2+ partners | 11 % and 19 %; delta -0.29 (-0.64 to 0.08), Holm p = 0.31 | 13 % and 15 %; delta 0.17 (-0.26 to 0.56), Holm p = 1.0 |
| 10 linked sites | Ribbon sites linked | 23 % and 40 %; delta -0.43 (-0.74 to -0.08), Holm p = 0.31 | 19 % and 22 %; delta 0.08, Holm p = 1.0 |
| Half linked | Cells | 3 and 9 | 6 and 4 |
| Half linked | Partners per linked site | 1.43 and 1.50; delta -0.04 (-1.00 to 1.00), Holm p = 1.0 | 1.61 and 1.36; delta 0.92 (0.50 to 1.00), Holm p = 0.06 |
| Half linked | Linked sites with 2+ partners | 40 % and 44 %; delta -0.04 (-1.00 to 1.00), Holm p = 1.0 | 50 % and 29 %; delta 0.92 (0.50 to 1.00), Holm p = 0.03 |

How to read it:

- **Under the loose rule, the classes differ in linking, not in partners.** `CBb3n` cells have more of their ribbons
  linked than `CBb3` cells, and slightly more partners per ribbon. With the correlation above, the second follows
  from the first. A difference in partner counts between two classes traced by different people, or to different
  depths, is a difference in annotation until shown otherwise.
- **Thoroughly linked cells show a median 1.36 to 1.61 partners per ribbon**, and 29 to 50 % of their ribbons with two
  or more: closer to the dyads seen in the image than the pooled counts of step 1.
- **`CBb3` against `CBb3n` can't be decided from partner counts yet.** Three `CBb3` cells pass the stricter rule; the
  interval of delta spans the whole range. Linking the partners of more `CBb3` ribbons would decide it.
- **The trusted pair differs under the stricter rule,** on 6 and 4 cells: `CBb5` ribbons have more partners than
  `CBb6` ribbons. Few cells, so a hint, not a finding. Before using it, open a few `CBb6` sites with one partner from
  `rc1_CBb6_ribbon_sites.csv` in Viking: `CBb6` has the most ribbons drawn twice
  ({ref}`Compare ribbon counts per terminal <ribbons-per-terminal-result>`), and a ribbon drawn as two halves, each
  linked to a different partner, counts as two sites with one partner each.

Write the result up with the date, both rules and the cells ([Make an analysis reproducible](make-an-analysis-reproducible.md)).
For a class split, it is one row of the evidence table
([Bring the evidence for a class split together](bring-the-evidence-for-a-class-split-together.md)), beside
[Compare ribbon counts per terminal between two classes](compare-ribbon-counts-per-terminal-between-two-classes.md).

(ribbon-partners-limits)=
## Limits

- **Linked partners only.** Every count is a lower bound for its ribbon. The stricter rule picks thoroughly linked
  cells; it can't find the partner missing from one ribbon.
- **Two halves for one ribbon.** Two presynaptic halves linked to the same postsynaptic half are merged. Two halves
  each linked to a different partner are not: they look like two sites with one partner each. Only the image tells
  them apart ([Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md)).
- **Partners are cells, not processes.** Two postsynaptic halves of one cell at one ribbon count as one partner.
- **Who the partners are.** The site table lists each partner's label; partners still unlabelled show as
  `(no label)`. Which classes pair at a dyad is a separate question
  ([Find the partner classes of a cell class](find-the-partner-classes-of-a-cell-class.md)).
- **One volume, two labels.** As for every class comparison: the result is about RC1's cells and their labels.

(ribbon-partners-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `<label>: 0 cells with ribbons, 0 ribbon synapses ...` | The label is not spelled as in RC1, or the class has no ribbon synapses | Copy the label from the label list in [Query annotations with OData](query-annotations-with-odata.md) |
| `ModuleNotFoundError: No module named 'connectivity_matrix'` | A script is not in the folder | Download all five scripts into one folder (step 1) |
| `ValueError: <measure>: 1 and 4 cells; need at least 2 per class` | The rule left too few cells in a class | Loosen the rule, or report that the class can't be tested yet |
| `FileNotFoundError: ... rc1_CBb3_ribbon_partners.csv` | Step 3 ran in another folder than step 1 | Start `python` in the folder that holds the CSV files |
| `requests.exceptions.ReadTimeout` | The OData service was slow | Run the command again |
