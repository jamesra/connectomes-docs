---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/linking_completeness.py (this page's script)
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links: Counted, links to a partner half on another cell; coverage)"
  - "connectomes-docs:media/scripts/class_stats.py (compare: permutation test, Cliff's delta, Holm)"
  - connectomes-docs:media/scripts/ribbon_partners.py (Linked % per release site, for comparison)
  - "Viking-Net4.8:AnnotationVizLib/Graph/Neurons/NeuronGraph.cs (NeuronEdge.Links: one entry per structure link)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes; Structures and StructureLinks of the whole volume; cells labelled CBb3, CBb3n, CBb5 and CBb6; 2026-12-07)"
---

(linking-completeness)=
# Measure linking completeness per class before a partner analysis

Measure, for every cell of a class, the share of its synapse halves that are linked to a partner, and use it to
choose cells or to check a partner result for bias before you trust it. The example is RC1's ON cone bipolar labels
`CBb3`, `CBb3n`, `CBb5` and `CBb6` (in RC1, `CBb` labels are ON and `CBa` labels OFF cone bipolar cells). No account
and no Viking.

Every partner analysis (a connectivity matrix, partner counts, convergence, dyads, motifs) follows
{term}`structure link`s. A synapse is drawn as one half on each cell, and the link between the halves says who the
partner is. A half with no link is a contact whose partner nobody has traced or joined yet, so it adds nothing to a
partner count. If the cells of one class are linked more thoroughly than those of another, their partner counts
differ for that reason alone. {term}`Linking completeness` is the number that tells you how far a partner result describes
the cells and how far it describes the annotation.

[Build a class-by-class connectivity matrix](../tutorials/build-a-connectivity-matrix.md) gives one linked share per
class, pooled over its cells. This page gives the share per cell, because a pooled share hides how unevenly the
links are spread.

(linking-completeness-what)=
## What is counted

For each cell, per kind of half:

| Column | Means |
|---|---|
| `<kind>Halves` | Halves of that kind on the cell, each structure once. Kinds: `Ribbon` (ribbon synapses), `Conventional` (conventional and BC conventional synapses), `Inputs` (postsynaptic halves), `GapJunctions`, and `All` for the four together. |
| `<kind>Linked`, `<kind>Linked %` | Of those, the halves linked to at least one partner half on another cell, as a number and as a share. |
| `LinkedNotPartner` | Halves with a link, but none to a partner half: a link to glia (RC1: Glial Adjacency), to the cell itself, or to a structure type that is not the other half of a synapse. |
| `OutputPartners`, `InputPartners` | Distinct partner cells reached by the cell's linked output halves (ribbon and conventional) and input halves. |

A half counts as linked by the same rule the connectivity matrix uses: a link from a presynaptic half to a
postsynaptic half, or between two gap junction halves, on two different cells. These are halves, one per drawn
structure. A ribbon drawn as two presynaptic halves counts twice here; [Count ribbon synapse partners](count-ribbon-synapse-partners-dyads-and-triads-per-class.md)
merges those into release sites, so its `Linked %` is per site and differs a little from `RibbonLinked %`.

Linking completeness reads no positions, so RC1's stale volume positions
({ref}`RC1 volume positions <rc1-volume-positions-stale>`) do not affect it.

(linking-completeness-steps)=
## 1. Measure it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`linking_completeness.py <../../media/scripts/linking_completeness.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`class_stats.py <../../media/scripts/class_stats.py>` into the folder.
3. Measure the four labels (about half a minute; it reads every link of the volume once):

   % check: run
   ```console
   python linking_completeness.py --label CBb3 --label CBb3n --label CBb5 --label CBb6 --out .
   ```

It writes `rc1_<label>_linking.csv` (one row per cell, the columns above) and `rc1_linking_by_class.csv` (one row per
label and kind), and prints the ribbon and input rows of the second. On 2026-12-07, for ribbon synapse halves:

| Label | Cells | Halves | Pooled linked | Median of cells (10+ halves) | Quartiles | Cells 50 %+ linked | Cells holding half the links |
|---|---|---|---|---|---|---|---|
| `CBb3` | 29 | 2510 | 30 % | 15 % | 12 to 28 % | 3 of 26 | 4 |
| `CBb3n` | 47 | 2560 | 34 % | 17 % | 9 to 37 % | 9 of 46 | 8 |
| `CBb5` | 25 | 3125 | 45 % | 19 % | 12 to 56 % | 6 of 23 | 4 |
| `CBb6` | 17 | 2404 | 31 % | 12 % | 8 to 35 % | 4 of 16 | 3 |

`Cells holding half the links` is the smallest number of cells whose linked halves add up to half of the class's.
Add `--figure` to draw the per-cell shares:

```{figure} ../_static/figures/linking-completeness/rc1_linking_completeness.png
:alt: Two dot plots side by side, one marker per RC1 cell, one column per class: CBb3 blue circles, CBb3n orange squares, CBb5 green triangles, CBb6 pink diamonds. Vertical axis, share of halves linked to a partner. A solid bar marks the median of cells, a dashed bar the pooled share. Left, ribbon synapse halves; right, postsynaptic halves. Most cells are low, a few high, and pooled shares exceed medians. Numbers in the text version below.
:width: 90%

Per RC1 cell, the share of its ribbon synapse halves (left) and postsynaptic halves (right) linked to a partner,
from `linking_completeness.py --figure` (RC1 OData, 2026-12-07). Solid bar: median of the cells; dashed bar: pooled
share of the class.
```

Text version: Two dot plots side by side, one marker per RC1 cell with at least 10 halves of that kind, one column per label: CBb3 blue circles, CBb3n orange squares, CBb5 green triangles, CBb6 pink diamonds. Vertical axis, halves linked to a partner, 0 to 100 per cent. A solid black bar marks the median of the cells, a dashed black bar the pooled share. Left, ribbon synapse halves: in every label most cells sit between 5 and 35 per cent, with a few cells between 60 and 95 per cent; the medians lie between 12 and 19 per cent and the pooled shares higher, between 30 and 45 per cent. Right, postsynaptic halves: the same pattern, medians between 9 and 17 per cent, pooled shares between 20 and 54 per cent.

How to read it:

- **A few cells carry the links.** In each label at least half the cells have a fifth or less of their ribbons
  linked, and three to eight cells hold half of all the linked ribbon halves. The pooled share (the connectivity
  matrix's coverage table) is two to three times the median cell's, because those few cells have many halves. A pooled partner result
  describes mostly those cells.
- **A cell is linked thoroughly or not at all, across kinds.** Within each label the rank correlation of a cell's
  `RibbonLinked %` with its `InputsLinked %` is 0.75 to 0.90: linking follows the cell (someone worked through it),
  not the kind of synapse.
- **Kinds differ.** Gap junction halves of the same cells are 74 to 91 % linked (`GapJunctions` rows of
  `rc1_linking_by_class.csv`), ribbon halves 30 to 45 %. Measure the kind your analysis reads; `All` mixes them.

(linking-completeness-use)=
## 2. Check a partner result for linking bias

Any count of partners per cell rises with the share of the cell's halves that are linked. Check how strongly before
you compare classes. Start `python` in the folder and paste. For each label it prints the rank correlation of
`RibbonLinked %` with `OutputPartners` and with `InputsLinked %`, and the median number of output partners over all
cells and over the cells with half their ribbons linked:

% check: run
```python
import pandas as pd

pd.set_option("display.width", 200)
cells = pd.concat(pd.read_csv(f"rc1_{label}_linking.csv") for label in ("CBb3", "CBb3n", "CBb5", "CBb6"))
cells = cells[cells["RibbonHalves"] >= 10]

for label, c in cells.groupby("Label", sort=False):
    rho_out = c["RibbonLinked %"].rank().corr(c["OutputPartners"].rank())
    rho_kinds = c["RibbonLinked %"].rank().corr(c["InputsLinked %"].rank())
    well = c[c["RibbonLinked %"] >= 50]
    print(f"{label}: {len(c)} cells; rank correlation of RibbonLinked % with OutputPartners {rho_out:.2f}, "
          f"with InputsLinked % {rho_kinds:.2f}; median OutputPartners {c['OutputPartners'].median():.0f} "
          f"(all) and {well['OutputPartners'].median():.0f} ({len(well)} cells with half their ribbons linked)")
```

On 2026-12-07:

```text
CBb3: 26 cells; rank correlation of RibbonLinked % with OutputPartners 0.85, with InputsLinked % 0.77; median OutputPartners 11 (all) and 165 (3 cells with half their ribbons linked)
CBb3n: 46 cells; rank correlation of RibbonLinked % with OutputPartners 0.84, with InputsLinked % 0.75; median OutputPartners 6 (all) and 93 (9 cells with half their ribbons linked)
CBb5: 23 cells; rank correlation of RibbonLinked % with OutputPartners 0.71, with InputsLinked % 0.77; median OutputPartners 13 (all) and 311 (6 cells with half their ribbons linked)
CBb6: 16 cells; rank correlation of RibbonLinked % with OutputPartners 0.86, with InputsLinked % 0.90; median OutputPartners 8 (all) and 124 (4 cells with half their ribbons linked)
```

The number of partner cells is mostly a measure of linking: a correlation of 0.7 to 0.9, and a median ten or more
times higher on the thoroughly linked cells. Over all cells, a class difference in partner counts is a difference
in linking until shown otherwise.

Then test whether the classes you want to compare differ in linking, with the same test you will use for the result
([Compare two cell classes statistically](compare-two-cell-classes-statistically.md)):

% check: run
```python
from class_stats import compare

for a, b in (("CBb3", "CBb3n"), ("CBb5", "CBb6")):
    pair = compare(cells[cells["Label"] == a], cells[cells["Label"] == b], ["RibbonLinked %", "InputsLinked %"], (a, b))
    print(pair.T.to_string(), "\n")
```

On 2026-12-07 neither pair differs clearly: `CBb3` against `CBb3n` has ribbon halves linked at medians of 15 and 17 %
(Cliff's delta -0.08, Holm p = 0.65) and inputs at 11 and 16 % (delta -0.27, Holm p = 0.16); `CBb5` against `CBb6`
has ribbons at 19 and 12 % (delta 0.26, Holm p = 0.33) and inputs at 16 and 9 % (delta 0.42, interval 0.07 to 0.73,
Holm p = 0.25). No clear difference is not the same as equal: with intervals this wide, also use one of the rules
below.

(linking-completeness-rules)=
## 3. Use it as an inclusion rule or a control

Write the rule down before you look at the result
([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)). Three
ways, from strictest to loosest:

| Use | How | What it costs |
|---|---|---|
| Inclusion rule | Keep cells with at least 50 % of the halves the analysis reads linked (and at least 10 such halves). | Few cells: 3, 9, 6 and 4 for ribbons here. Report how many cells the rule kept. |
| Control | Keep every cell; report the rank correlation of the result with `Linked %`, and test `Linked %` between the classes as in step 2. | No cells lost; the result is about linking wherever the correlation is high. |
| Per linked half | Divide by linked halves, not all halves (partners per linked site, share of linked sites that are dyads). | Less sensitive than totals, not immune: [Count ribbon synapse partners](count-ribbon-synapse-partners-dyads-and-triads-per-class.md) finds a rank correlation of 0.71 to 0.88 even there. |

Choose the kind of half that matches the analysis: ribbon halves for ribbon outputs, input halves for convergence
onto a cell, gap junction halves for coupling. The rule reads only whether halves are linked, not who the partners
are, so it can be set before the partner result is known. To raise a class's linking, see
[Find your cells' unlinked synapse halves](find-your-cells-unlinked-synapse-halves-across-the-volume.md) and
[Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md).

Write the rule, the date and the cells kept into the methods
([Make an analysis reproducible](make-an-analysis-reproducible.md)).

(linking-completeness-limits)=
## Limits

- **Only drawn halves.** A synapse nobody marked on the cell is in neither the numerator nor the denominator. A cell
  traced only in part can show a high `Linked %` on the few halves it has; pair the rule with how far the cell was
  traced ([Compare the cells of one class](../tutorials/compare-cells-of-one-class.md)).
- **A link is not a correct link.** A half linked to the wrong partner, or the wrong way round, counts as linked
  ([Find synapse halves whose link points the wrong way](find-synapse-halves-whose-link-points-the-wrong-way.md),
  [Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md)).
- **Linked to a cell, not to a class.** A half linked to an unlabelled partner counts as linked. For questions
  about which classes the partners are, the partner's label is a second completeness to check
  ([Which partner classes share a ribbon](which-partner-classes-share-a-ribbon-dyad-composition-per-bipolar-class.md)).
- **One cell's share hides where on the cell.** Linking can be thorough in one part of an arbor and absent in
  another; the per-cell share does not say which.

(linking-completeness-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `<label>: 0 cells with synapse halves; ...` | The label is not spelled as in RC1, or its cells have no synapse halves | Copy the label from the label list in [Query annotations with OData](query-annotations-with-odata.md) |
| `ModuleNotFoundError: No module named 'connectivity_matrix'` | A script is not in the folder | Download all five scripts into one folder (step 1) |
| `FileNotFoundError: ... rc1_CBb3_linking.csv` | Step 2 ran in another folder than step 1 | Start `python` in the folder that holds the CSV files |
| `ValueError: RibbonLinked %: 1 and 4 cells; need at least 2 per class` | Too few cells with 10 halves or more in a class | Report that the class can't be tested yet |
| `requests.exceptions.ReadTimeout` | The OData service was slow | Run the command again |
