---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21"
  - connectomes-docs:media/scripts/reciprocal_ribbons.py (reciprocal_partners, per_cell, NEAR_UM)
  - "connectomes-docs:media/scripts/reciprocal_linking_scatter.py (the figure: every cell's Reciprocal % against linking)"
  - "connectomes-docs:media/scripts/ribbon_partners.py (release_sites: halves linked to the same postsynaptic half merged)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links: Counted; cell-to-itself links left out)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (tracing_extent: Locations per cell)"
  - "connectomes-docs:media/scripts/class_stats.py (compare: permutation test, bootstrap intervals, Cliff's delta)"
  - connectomes-docs:source/how-to/find-reciprocal-synapses-at-a-ribbon.md (the 1 µm rule)
  - connectomes-docs:source/how-to/measure-linking-completeness-per-class-before-a-partner-analysis.md (inclusion rules)
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; Structures and StructureLinks of the whole volume; Locations of the ribbon halves and linked conventional inputs of every cell labelled CBa… or CBb…; 2026-12-07)"
  - "Rehearsal 2026-12-12, RC1 OData after the volume-position update: the page's three code blocks, in order"
---

(on-off-reciprocal)=
# Compare ON and OFF bipolar classes on the reciprocal share

Compare the share of ribbon release sites with a {term}`reciprocal synapse` between OFF and ON cone
{term}`bipolar cell`s in RC1, with each cell as one sample, and check how far the answer is set by linking. In RC1
`CBa` labels are OFF and `CBb` labels ON cone bipolar cells. No account and no Viking.

The short answer on 2026-12-12: **RC1 has too few linked OFF cells for a firm comparison.** 15 OFF cells have 10 or
more linked release sites, none passes the 50 % linking rule, and the 95 % interval of the difference runs from OFF
25 points higher to 8 points lower. This page gives the method, the numbers that show the limit, and the checks to
repeat when more OFF cells are linked.

It builds on two pages; read them first, they are not repeated here:

- [Find reciprocal synapses at a ribbon](find-reciprocal-synapses-at-a-ribbon.md): what counts as reciprocal (a
  partner's linked conventional synapse back onto the same cell within 1 µm of the ribbon), the chance control, and
  why a small volume-position error barely moves a 1 µm rule.
- [Measure linking completeness per class](measure-linking-completeness-per-class-before-a-partner-analysis.md): why
  a partner result follows linking, and the inclusion rules.

(on-off-reciprocal-measure)=
## What is compared

Per cell, from `reciprocal_ribbons.py`:

| Column | Means |
|---|---|
| `Reciprocal %` | Of the cell's linked release sites, the share with at least one reciprocal partner. The result. |
| `AtRibbon %` | Of the partners that synapse back onto the cell anywhere, the share that do so within 1 µm of the ribbon. Needs both links in numerator and denominator, so it depends less on linking. |
| `ChanceAtRibbon %` | The same for as many inputs drawn at random from the cell: the control for the 1 µm rule. |
| `RibbonHalvesLinked %`, `InputsLinked %` | The cell's linking, for the bias checks. |
| `Locations` | Drawn shapes on the cell: how far it was traced. |

The groups pool every label that starts with `CBa` (OFF) or `CBb` (ON), including the broad labels `CBa` and `CBb`
with no subtype; labels with `?` are left out. A group mixes types, and ON types differ among themselves (8 to 26 %
median `Reciprocal %` on the reciprocal page), so a group's value depends on which types its cells are. Compare
single types when each has enough cells.

(on-off-reciprocal-steps)=
## 1. Find the returns for every ON and OFF cell

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`reciprocal_ribbons.py <../../media/scripts/reciprocal_ribbons.py>`,
   {download}`ribbon_partners.py <../../media/scripts/ribbon_partners.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`class_stats.py <../../media/scripts/class_stats.py>` into the folder.
3. Start `python` in the folder and paste. It reads every link of the volume once, then the ribbons and inputs of
   each label (about a minute), and writes one row per cell to `rc1_on_off_reciprocal_cells.csv`:

% check: run
```python
import pandas as pd
from connectivity_matrix import matrix_links
from reciprocal_ribbons import reciprocal_partners, per_cell
from compare_cell_class import tracing_extent

links, children = matrix_links(min_cells=1)  # every label is its own class
ribbons = children[children["Type"] == "Ribbon Synapse"]
labels = sorted(label for label in ribbons.loc[ribbons["Counted"], "Class"].unique()
                if label.startswith(("CBa", "CBb")) and "?" not in label)
tables = []
for label in labels:
    try:
        slots = reciprocal_partners(label, links, children)
    except ValueError:  # no linked ribbon with a linked input on the same cell
        print(f"{label}: nothing to measure; skipped")
        continue
    returned = slots[slots["Return_um"].notna()]
    one = per_cell(slots, children, label).set_index("Cell")
    one["Returns"] = returned.groupby("Cell").size()
    one["Within1um"] = (returned["Return_um"] <= 1).groupby(returned["Cell"]).sum()
    one["ChanceWithin1um"] = (returned["Chance_um"] <= 1).groupby(returned["Cell"]).sum()
    counts = ["Returns", "Within1um", "ChanceWithin1um"]
    tables.append(one.fillna({c: 0 for c in counts}).astype({c: int for c in counts}).reset_index())

cells = pd.concat(tables, ignore_index=True)
cells["Group"] = cells["Label"].str[:3].map({"CBa": "OFF (CBa)", "CBb": "ON (CBb)"})
cells = cells.merge(tracing_extent(cells["Cell"].tolist())[["Locations"]], left_on="Cell", right_index=True)
cells.to_csv("rc1_on_off_reciprocal_cells.csv", index=False)
print(cells.groupby("Group").agg(Labels=("Label", "nunique"), Cells=("Cell", "size"),
                                 LinkedSites=("LinkedSites", "sum"), Returns=("Returns", "sum")))
```

On 2026-12-12, 10 OFF labels and 8 ON labels: 197 OFF cells with 673 linked sites, 174 ON cells with 4863.

(on-off-reciprocal-count)=
## 2. Count the cells you can use

Decide the inclusion rule before you look at the result
([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)). In the
same session, paste:

% check: run
```python
kept = cells[cells["LinkedSites"] >= 10]
rules = {"a linked site": cells["LinkedSites"] >= 1,
         "10+ linked sites": cells["LinkedSites"] >= 10,
         "and 5+ returns": (cells["LinkedSites"] >= 10) & (cells["Returns"] >= 5),
         "and 50 %+ linked": (cells["LinkedSites"] >= 10) & (cells["RibbonHalvesLinked %"] >= 50)
                             & (cells["InputsLinked %"] >= 50)}
print(pd.DataFrame({rule: cells[keep].groupby("Group").size() for rule, keep in rules.items()})
      .fillna(0).astype(int).to_string(), "\n")
off = kept[kept["Group"] == "OFF (CBa)"].sort_values("LinkedSites", ascending=False)
print(off[["Cell", "Label", "Locations", "LinkedSites", "Returns", "Reciprocal %", "InputsLinked %"]]
      .to_string(index=False))
```

On 2026-12-12:

```text
           a linked site  10+ linked sites  and 5+ returns  and 50 %+ linked
Group
OFF (CBa)            197                15               8                 0
ON (CBb)             174                96              57                26
```

- **Most OFF cells are fragments.** 182 of the 197 OFF cells have fewer than 10 linked sites. On those, a random
  input lands within 1 µm of the ribbon often (39 % for the broad `CBa` label on the reciprocal script's
  class table), so the 1 µm rule can't tell feedback from any input on a short piece of terminal.
- **The strict rule keeps no OFF cell.** The 50 % rule from the linking page keeps 26 ON cells and 0 OFF cells.
  Any OFF number on this page is from cells with low linking.
- **The 15 OFF cells are not one type.** 6 carry the broad label `CBa`; the other 9 spread over 6 subtype labels,
  with one or two cells each. Open them in Viking (**Go to Structure ID**, F11) before you report anything.

(on-off-reciprocal-compare)=
## 3. Compare, with cells as samples

The test is the one in [Compare two cell classes statistically](compare-two-cell-classes-statistically.md): a
{term}`permutation test` on the difference in medians, {term}`bootstrap intervals <bootstrap interval>` and
Cliff's delta. Paste:

% check: run
```python
from class_stats import compare

cells["AtRibbon %"] = 100 * cells["Within1um"] / cells["Returns"]
cells["ChanceAtRibbon %"] = 100 * cells["ChanceWithin1um"] / cells["Returns"]
kept = cells[cells["LinkedSites"] >= 10]
five = kept[kept["Returns"] >= 5]
show = ["ON cells", "OFF cells", "ON median", "OFF median", "Difference 95% CI", "Cliff's delta", "Delta 95% CI",
        "p (permutation)"]
for name, table, measures in (("Result", kept, ["Reciprocal %"]),
                              ("Returns at the ribbon (5+ returns)", five, ["AtRibbon %", "ChanceAtRibbon %"]),
                              ("Controls", kept, ["RibbonHalvesLinked %", "InputsLinked %", "Locations"])):
    on, off = table[table["Group"] == "ON (CBb)"], table[table["Group"] == "OFF (CBa)"]
    print(f"{name}:\n{compare(on, off, measures, ('ON', 'OFF'))[show].to_string()}\n")

for group, c in kept.groupby("Group"):
    rho = c["Reciprocal %"].rank().corr(c["InputsLinked %"].rank())
    print(f"{group}: rank correlation of Reciprocal % with InputsLinked % {rho:.2f}")

on, off = kept[kept["Group"] == "ON (CBb)"], kept[kept["Group"] == "OFF (CBa)"]
matched = on[on["RibbonHalvesLinked %"] <= off["RibbonHalvesLinked %"].max()]
print(f"\nON cells linked no more than the most linked OFF cell ({off['RibbonHalvesLinked %'].max():.0f} % of ribbons):")
print(compare(matched, off, ["Reciprocal %"], ("ON", "OFF"))[show].to_string())
```

On 2026-12-12 (the `Measure` header line is left out):

```text
Result:
              ON cells  OFF cells  ON median  OFF median Difference 95% CI  Cliff's delta   Delta 95% CI  p (permutation)
Reciprocal %        96         15       16.7        28.6      -24.6 to 7.55         -0.29  -0.66 to 0.10           0.0076

Returns at the ribbon (5+ returns):
                  ON cells  OFF cells  ON median  OFF median Difference 95% CI  Cliff's delta   Delta 95% CI  p (permutation)
AtRibbon %              57          8       76.087      70.833     -4.17 to 24.2           0.27  -0.12 to 0.62           0.3519
ChanceAtRibbon %        57          8        0.0       0.000        -12.5 to 0          -0.15  -0.48 to 0.11           1.0000

Controls:
                      ON cells  OFF cells  ON median  OFF median Difference 95% CI  Cliff's delta   Delta 95% CI  p (permutation)
RibbonHalvesLinked %        96         15      30.85        17.9         1.2 to 21           0.38   0.17 to 0.59           0.1000
InputsLinked %              96         15      18.35        17.0     -9.05 to 9.25           0.07  -0.17 to 0.32           0.9194
Locations                   96         15    1420.00       854.0        390 to 795           0.81   0.64 to 0.94           0.0001

OFF (CBa): rank correlation of Reciprocal % with InputsLinked % 0.76
ON (CBb): rank correlation of Reciprocal % with InputsLinked % 0.38

ON cells linked no more than the most linked OFF cell (38 % of ribbons):
              ON cells  OFF cells  ON median  OFF median Difference 95% CI  Cliff's delta   Delta 95% CI  p (permutation)
Reciprocal %        57         15       15.0        28.6      -26.9 to 6.7          -0.33  -0.68 to 0.04           0.0274
```

```{figure} ../_static/figures/reciprocal-ribbons/rc1_reciprocal_linking.png
:alt: Two scatter plots side by side with a shared vertical axis, the reciprocal share of each RC1 cone bipolar cell's linked release sites. Horizontal axes: share of inputs linked (left) and share of ribbon halves linked (right). OFF cells are orange squares, ON cells blue circles; cells with enough linked sites are large, filled and outlined, the rest small and hollow. Details in the text version below.
:width: 100%

Every cell's `Reciprocal %` against its inputs linked (left) and ribbon halves linked (right); filled points are
the cells with 10 or more linked sites compared here. To draw it, see
[Plot reciprocal share against linking for every bipolar cell](plot-reciprocal-share-against-linking-for-every-bipolar-cell.md).
```

Text version: Two scatter plots side by side with a shared vertical axis, the reciprocal share of each RC1 cone bipolar cell's linked release sites from 0 to 100 per cent. The left plot's horizontal axis is the share of the cell's inputs that are linked, the right plot's the share of its ribbon halves that are linked, both 0 to 100 per cent. OFF cells (CBa labels) are orange squares and ON cells (CBb labels) blue circles; cells with 10 or more linked sites are filled and outlined in black, cells with fewer are small and hollow. The hollow points lie mostly on the rows at 0, 33, 50 and 100 per cent. The 15 filled orange squares sit between 7 and 42 per cent of inputs linked and rise from about 0 to 60 per cent reciprocal as more inputs are linked. The filled blue circles form two groups on the left plot, one between 0 and 35 per cent of inputs linked with reciprocal shares from 0 to 50 per cent, and one between 55 and 100 per cent with shares mostly from 10 to 40 per cent.

How to read it:

- **The 1 µm rule holds for OFF cells too.** Of the partners that synapse back onto an OFF cell, a median 71 %
  do so within 1 µm of the ribbon, against 0 % for random inputs on the same cell; for ON cells 76 % against 0 %.
  Where a return is found, it is local feedback in both groups, and the groups don't differ clearly.
- **The OFF share is higher, but not settled.** OFF cells have a median `Reciprocal %` of 29 against 17 for ON.
  The permutation test gives p = 0.008, but the 95 % intervals of the difference (-25 to +8 points) and of Cliff's
  delta (-0.66 to 0.10) include no difference. With 15 OFF cells, several with 0 to 2 returns, the median moves a
  lot with which cells are in the sample. Report the intervals, not only the p-value.
- **The OFF share follows linking.** On OFF cells `Reciprocal %` rises with the share of inputs linked (rank
  correlation 0.76; 0.38 on ON cells). Matching ON cells to the OFF cells' linking range leaves the difference as it
  was, so ribbon linking alone does not explain it; but return linking does drive it within the OFF group.
- **OFF cells are less traced.** A median 854 drawn shapes against 1420. The OFF cells are terminals and pieces of
  terminal, not whole cells.

(on-off-reciprocal-bias)=
## How low linking biases the reciprocal share

A site counts as reciprocal only when two links exist: the ribbon's link to the partner, and the partner's
conventional synapse linked back onto the cell. `Reciprocal %` is divided by linked sites, so the ribbon link is in
both the numerator and the denominator; the return link is only in the numerator. Low linking therefore moves the
share in two ways:

- **Downward, from unlinked returns.** A return whose postsynaptic half on the bipolar cell is not linked is not
  found, so the site is counted as not reciprocal. The share is a floor that rises with `InputsLinked %`.
- **Upward or downward, from which sites were linked.** When only a few sites of a cell are linked, they are the
  ones someone worked on, and that choice is not random. An annotator who traced an amacrine process from the
  ribbon, through the return, links both; one who linked ribbons while checking ribbons links only the first.
  On a cell with 10 to 30 linked sites out of a hundred or more, this choice can set the share. It is the most
  likely reason the OFF share is higher here, and the data on this page can't rule it out.

`AtRibbon %` needs both links in its numerator and its denominator, so it carries much less of this bias; compare
classes on it first. For `Reciprocal %`, use one of the rules in
{ref}`Measure linking completeness per class <linking-completeness-rules>`, and say which.

(on-off-reciprocal-next)=
## What would make the comparison possible

- **More linked OFF cells.** The 50 % rule keeps 26 ON cells; a comparable OFF sample needs OFF terminals linked to
  that level. To link a class, see
  [Find your cells' unlinked synapse halves](find-your-cells-unlinked-synapse-halves-across-the-volume.md).
- **Enough cells per type.** [Estimate how many cells you need to compare two classes](estimate-how-many-cells-you-need-to-compare-two-classes.md)
  gives the number by simulation; with intervals this wide, a dozen OFF cells is not enough.
- **Whole terminals.** Check that the OFF cells kept are traced across their terminal
  ([Compare the cells of one class](../tutorials/compare-cells-of-one-class.md)), so that a share is a property of a
  terminal and not of the piece someone drew.

Write the rule, the date and the cells kept into the methods
([Make an analysis reproducible](make-an-analysis-reproducible.md)).

(on-off-reciprocal-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'ribbon_partners'` (or another script) | A script is not in the folder | Download all six scripts into one folder (step 1) |
| `ValueError: Reciprocal %: 1 and 15 cells; need at least 2 per class` | A rule left fewer than two cells in a group | Loosen the rule, and report that the group was too small |
| `<label>: nothing to measure; skipped` | No ribbon of that label is linked with a linked input on the same cell | Expected for rarely linked labels |
| `requests.exceptions.ReadTimeout` | The OData service was slow | Run the block again |
