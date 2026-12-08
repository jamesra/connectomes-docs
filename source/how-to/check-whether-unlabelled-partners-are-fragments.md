---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/partner_fragments.py (this page's script)
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links: linked contacts oriented pre to post; children by type)"
  - "connectomes-docs:media/scripts/dyad_composition.py (group: amacrine, ganglion, bipolar, other, unlabelled from RC1's label prefixes)"
  - "connectomes-docs:media/scripts/preview_refresh.py (CurrentPositions, used once to measure what stale positions do to cable)"
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; Structures and StructureLinks of the whole volume; Locations with LocationLinksA of every partner cell of the ribbons of cells labelled CBb3, CBb3n, CBb5 and CBb6; 2026-12-07)"
---

(partner-fragments)=
# Check whether unlabelled partners are fragments

Measure how much of each ribbon partner is traced (shapes, sections spanned, cable), compare the unlabelled partners
with the labelled ones, and decide what that means for a partner analysis. The example is the partners of RC1's ON
cone bipolar labels `CBb3`, `CBb3n`, `CBb5` and `CBb6`. No account and no Viking.

A partner analysis counts partner cells. In Viking a "cell" is any structure of type Cell, and an annotator who
links a ribbon to the process across from it often creates a new cell for that process and traces it only a few
sections. Such a {term}`fragment` is a piece of some real cell, not yet followed to the rest of it. It carries no
label because nobody knows yet whose it is. Every partner analysis that counts cells, or reads their labels,
counts these pieces as if they were cells.

[Which partner classes share a ribbon](which-partner-classes-share-a-ribbon-dyad-composition-per-bipolar-class.md)
found that most dyads have an unlabelled partner. This page checks what those partners are.

(partner-fragments-what)=
## What is measured

One row per partner cell, that is per cell with a postsynaptic half linked to a ribbon of one of the labels:

| Column | Means | Reads positions |
|---|---|---|
| `Label`, `Group` | The partner's label, and its broad group (amacrine, ganglion, bipolar, other, or unlabelled for no label or a label with `?`), as on the dyad page | No |
| `Locations` | Shapes drawn for the cell itself, not for its synapses | No |
| `Sections` | Sections from its first shape to its last; times 70 nm, the depth it spans in RC1 | No |
| `Cable_um` | Total length of the links between its shapes, in {term}`volume space` | Yes |
| `ConventionalOut` | Conventional synapses it makes. One or more marks it as presynaptic, as amacrine processes are | No |
| `RibbonLinks`, `Links <label>` | Ribbon halves of the labels linked to it, in all and per label | No |
| `BipolarCells` | Cells of the labels it receives ribbons from | No |
| `FromLabels` | The labels it receives from | No |

A partner is a **fragment** when it spans fewer than `--min-sections` sections (default 20, 1.4 µm of depth). The
rule reads no positions. On RC1, nine in ten unlabelled partners fall below it and 95 % of the partners labelled as
ganglion cells above it (figure below). Its job is to separate pieces from cells, not to measure a cell: for whole
cells, [Measure convergence and divergence of a pathway](measure-convergence-and-divergence-of-a-pathway.md) uses
100 sections.

(partner-fragments-steps)=
## 1. Measure the partners

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`partner_fragments.py <../../media/scripts/partner_fragments.py>`,
   {download}`dyad_composition.py <../../media/scripts/dyad_composition.py>`,
   {download}`ribbon_partners.py <../../media/scripts/ribbon_partners.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it for the four labels (about a minute; it reads every link of the volume, then every shape of every
   partner):

   % check: run
   ```console
   python partner_fragments.py --label CBb3 --label CBb3n --label CBb5 --label CBb6 --out . --figure
   ```

It writes `rc1_ribbon_partner_sizes.csv` (one row per partner, the columns above) and
`rc1_ribbon_partner_fragments.csv` (one row per bipolar label and partner group), and prints the unlabelled,
amacrine, ganglion and all-partner rows of the second. On 2026-12-07:

| Label | Partners | Unlabelled: fragments | Unlabelled: median sections, cable | Amacrine: fragments | Ganglion: fragments | All: fragments | Ribbon links onto fragments |
|---|---|---|---|---|---|---|---|
| `CBb3` | 693 | 365 of 408 (89 %) | 8, 1.1 µm | 47 % | 0 of 28 | 70 % | 55 % |
| `CBb3n` | 890 | 536 of 616 (87 %) | 9, 1.2 µm | 39 % | 2 of 25 | 71 % | 56 % |
| `CBb5` | 1585 | 1077 of 1154 (93 %) | 4, 0.5 µm | 41 % | 1 of 31 | 78 % | 62 % |
| `CBb6` | 428 | 178 of 246 (72 %) | 12, 1.8 µm | 17 % | 0 of 25 | 48 % | 28 % |

```{figure} ../_static/figures/partner-fragments/rc1_ribbon_partner_sizes.png
:alt: Two cumulative plots, one above the other, of ribbon partner cells by group: unlabelled (solid black, circles), amacrine (dashed orange, squares) and ganglion (dash-dot blue, triangles). Top, sections spanned on a log axis with a dotted line at 20 sections; bottom, cable length on a log axis. Unlabelled partners are the smallest, ganglion partners the largest. Numbers in the text version below.
:width: 90%

Partner cells of RC1's ON cone bipolar ribbons by sections spanned (top) and cable (bottom), unlabelled against
labelled amacrine and ganglion partners, from `partner_fragments.py --figure` (RC1 OData, 2026-12-07). Dotted line:
the 20-section fragment rule.
```

Text version: Two cumulative plots, one above the other, of the partner cells of RC1's CBb3, CBb3n, CBb5 and CBb6 ribbons, by group; unlabelled is a solid black line with circles (2380 partners), amacrine a dashed orange line with squares (940), ganglion a dash-dot blue line with triangles (66). Top, sections spanned on a log axis from 1 to about 400, with a dotted line at 20 sections: about 90 per cent of unlabelled partners lie left of the line, about 45 per cent of amacrine partners and 5 per cent of ganglion partners. Bottom, cable in micrometres on a log axis from 0.1 to about 4000: half the unlabelled partners have under 1 micrometre, half the amacrine partners under about 7, and most ganglion partners between 100 and 1000.

How to read it:

- **Unlabelled partners are fragments.** Nine in ten span fewer than 20 sections; the median one is a few shapes
  over 4 to 12 sections with about a micrometre of cable: the process across from the ribbon, traced just far
  enough to draw its postsynaptic half.
- **A label does not make a partner whole.** Two in five partners labelled as amacrine cells (404 of 940) are fragments too;
  partners labelled as ganglion cells almost never are (3 of 66 across the labels, counted once each).
- **A third to three fifths of the ribbon links end on a fragment** (28 to 62 %), so a fragment is not a rare case
  in a partner count: it is most of the partner cells.

(partner-fragments-meaning)=
## 2. See what it does to a partner analysis

Start `python` in the folder and paste. It prints the commonest partner labels with their fragments, the partner
count of each bipolar label with and without fragments, how often a partner receives from more than one bipolar
cell, and which unlabelled partners are worth labelling first:

% check: run
```python
import pandas as pd

pd.set_option("display.width", 200)
partners = pd.read_csv("rc1_ribbon_partner_sizes.csv")
partners["Fragment"] = partners["Sections"] < 20

print("Commonest partner labels, with how many are fragments:")
by_label = partners.groupby("Label").agg(Partners=("Cell", "size"), Fragments=("Fragment", "sum"),
                                         MedianSections=("Sections", "median"))
print(by_label.sort_values("Partners", ascending=False).head(6).to_string(), "\n")

print("Partner cells per bipolar label, with and without fragments:")
for label in ("CBb3", "CBb3n", "CBb5", "CBb6"):
    mine = partners[partners[f"Links {label}"] > 0]
    print(f"  {label}: {len(mine)} partner cells, {(~mine['Fragment']).sum()} not fragments")

print("\nShare of partners that receive from more than one bipolar cell:")
print(partners.groupby("Fragment")["BipolarCells"].agg(lambda b: f"{(b > 1).mean():.0%} of {len(b)}").to_string(), "\n")

unlabelled = partners[partners["Group"] == "unlabelled"]
print(f"Unlabelled fragments that make a conventional synapse: "
      f"{(unlabelled['Fragment'] & (unlabelled['ConventionalOut'] > 0)).sum()} of {unlabelled['Fragment'].sum()}")
print(f"Unlabelled partners that are not fragments: {(~unlabelled['Fragment']).sum()}; the five with most ribbon links:")
print(unlabelled[~unlabelled["Fragment"]].sort_values("RibbonLinks", ascending=False)
      [["Cell", "RibbonLinks", "BipolarCells", "Locations", "Sections", "Cable_um", "ConventionalOut"]].head().to_string(index=False))
```

On 2026-12-07:

```text
Commonest partner labels, with how many are fragments:
            Partners  Fragments  MedianSections
Label
(no label)      2365       2137             7.0
AC               809        400            20.0
yAC               63          3           127.0
GC                59          3            90.0
GAC               31          1           222.0
GAC Aii           15          0           305.0

Partner cells per bipolar label, with and without fragments:
  CBb3: 693 partner cells, 209 not fragments
  CBb3n: 890 partner cells, 255 not fragments
  CBb5: 1585 partner cells, 344 not fragments
  CBb6: 428 partner cells, 224 not fragments

Share of partners that receive from more than one bipolar cell:
Fragment
False    27% of 845
True     1% of 2546

Unlabelled fragments that make a conventional synapse: 177 of 2139
Unlabelled partners that are not fragments: 241; the five with most ribbon links:
  Cell  RibbonLinks  BipolarCells  Locations  Sections  Cable_um  ConventionalOut
169914           17             2        230        91     83.36                0
 71351           11             4        417        55    198.60                1
 46823           11             2        310        51     95.45                0
 88082           10             2        216        56     86.09                0
 90217            7             3       1127       318    558.84                0
```

The `AC` row is a broad-class label ("an amacrine cell", type not named; see [Which labels to trust](../explanation/which-labels-to-trust.md)), an example of a generic label that sits on
fragments as often as on cells. Another volume's labels differ; the size columns tell you which of yours do the same.

What this means, by kind of analysis:

| Analysis | What fragments do | What to do |
|---|---|---|
| Partner cells per cell or class (divergence, `OutputPartners`) | Each fragment counts as a cell. Several fragments may be pieces of one cell, so the count is too high, by up to almost five times here (`CBb5`: 1585 partner "cells", 344 that are not fragments). | Count partners that are not fragments, and report the fragments beside them; or count links, not cells. |
| Convergence onto a partner | A fragment receives from one bipolar cell (99 % here), because it was traced only at that one synapse. Convergence read from fragments is 1 by construction. | Measure convergence only onto partners that are not fragments ([Measure convergence and divergence](measure-convergence-and-divergence-of-a-pathway.md) filters by sections). |
| Partner classes, dyad composition | A fragment has no label, and labelling it means tracing it to a soma or axon. The labelled part of a result is the part someone traced far. | Read the unlabelled share as untraced, not as a class; see [Which partner classes share a ribbon](which-partner-classes-share-a-ribbon-dyad-composition-per-bipolar-class.md). |
| Partners per ribbon (dyads, triads) | Reads links per site, not cells, so a fragment counts like any partner. Two fragments of one process on one ribbon would count twice; this is rare. | Little change; open sites with two unlabelled partners in Viking. |
| Reciprocal synapses | A return is found only if the same structure receives the ribbon and synapses back. A fragment traced only to its postsynaptic half has no return. | Expect fewer returns from fragments; see [Find reciprocal synapses at a ribbon](find-reciprocal-synapses-at-a-ribbon.md). |

Two kinds of unlabelled partner deserve attention before the rest:

- **Fragments with a conventional synapse** (177 here) are presynaptic, so amacrine processes by their output. That
  is evidence for the group, not a label; say so if you use it.
- **Unlabelled partners that are not fragments** (241 here) are cells someone traced far but did not label. The
  ones with the most ribbon links change a result most per hour of work. Type them with
  [Match an unlabelled cell to a class](match-an-unlabelled-cell-to-a-class.md).

To turn a fragment into part of its cell, trace it onward from its synapse
([Start a partner cell from an unlinked synapse half](start-a-partner-cell-from-an-unlinked-synapse-half.md)) and
merge it into the cell it joins ([Split or merge a cell](split-or-merge-a-cell.md),
[Link the pieces a merge left apart](link-the-pieces-a-merge-left-apart.md)). Write the fragment rule and the date
into the methods ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

(partner-fragments-stale)=
## Stale volume positions

`Locations`, `Sections`, `ConventionalOut` and the fragment rule read no positions, so RC1's stale volume positions
({ref}`RC1 volume positions <rc1-volume-positions-stale>`) do not change them. `Cable_um` adds the 3D steps between
shapes from the stored volume positions, so a section whose positions are off adds a jog where the cell crosses it.
Mapped through the current registration on 2026-12-07, the partners' cable changed by a median of 4 to 6 % per
group (unlabelled: median 0.89 µm stored, 0.76 µm current). That does not move a partner across the line between a
micrometre-long piece and a cell with hundreds of micrometres of cable, but don't report cable lengths of single
partners from stale positions; see
[Re-run an analysis after the volume positions are refreshed](re-run-an-analysis-after-the-volume-positions-are-refreshed.md).

(partner-fragments-limits)=
## Limits

- **Sections spanned is a proxy.** A process running sideways in one stratum can span few sections and still be
  long; check `Cable_um` and `Locations` beside `Sections` for partners near the rule.
- **Not a fragment is not complete.** A partner over the rule may still be a large piece of a cell never joined to
  its soma.
- **Linked partners only.** A ribbon whose partner is not linked has no partner row here; see
  [Measure linking completeness per class](measure-linking-completeness-per-class-before-a-partner-analysis.md).
- **Labels are someone's call.** Six partners labelled `GC` make a conventional synapse (cells 5107, 8580, 8720,
  22974, 33161 and 61836 on 2026-12-07). A ganglion cell does not; each is a label or an annotation to check
  ([Which labels to trust](../explanation/which-labels-to-trust.md)).

(partner-fragments-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `KeyError: 'Links CBb3'` | That label has no linked ribbon partner, or step 1 ran without it | Run step 1 with every label step 2 reads |
| `ModuleNotFoundError: No module named 'dyad_composition'` | A script is not in the folder | Download all six scripts into one folder (step 1) |
| `FileNotFoundError: ... rc1_ribbon_partner_sizes.csv` | Step 2 ran in another folder than step 1 | Start `python` in the folder that holds the CSV files |
| Every partner shows as `other` | Another volume's labels don't match RC1's prefixes | Edit `GROUPS` in `dyad_composition.py` |
| `requests.exceptions.ReadTimeout` | The OData service was slow | Run the command again |
