---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/ribbons_per_terminal.py
  - connectomes-docs:media/scripts/synapse_density.py (skeleton, contact placement, off-skeleton controls)
  - connectomes-docs:media/scripts/ipl_depth.py (IPL depth of each segment)
  - connectomes-docs:media/scripts/class_stats.py (permutation test, Cliff's delta, Holm)
  - connectomes-docs:media/scripts/compare_cell_class.py (class_cells, CONTACTS)
  - connectomes-docs:source/how-to/find-and-clean-up-duplicate-synapse-halves.md (300 nm rule for two halves at one site)
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes 73, 227, 265, 266; every cell labelled CBb3, CBb3n, CBb5 and CBb6 with Locations, LocationLinks, child structures and NetworkLinks; INL-IPL and IPL-GCL boundary markers; 2026-12-07)"
  - "Rehearsal 2026-12-12, RC1 OData after the volume-position update: ribbons_per_terminal.py --label CBb3 --label CBb3n --label CBb5 --label CBb6 --figure, then the step 3 comparison"
---

(ribbons-per-terminal)=
# Compare ribbon counts per terminal between two classes

Count the ribbon synapses on each bipolar cell's axon terminal, and how many sit together in one varicosity, then
test whether two classes differ, with each cell as one sample. The example is RC1's ON cone bipolar labels `CBb3`
against `CBb3n`, beside `CBb5` against `CBb6`, a pair everyone accepts as two types. No account and no Viking.

Ribbon count says how many release sites a terminal has for its partners. It is one line of evidence in
[Bring the evidence for a class split together](bring-the-evidence-for-a-class-split-together.md), and a number
models of the ON pathway need. The method follows
[Compare two cell classes statistically](compare-two-cell-classes-statistically.md); this page adds the counting.

(ribbons-per-terminal-what)=
## What is counted

| Column | Means |
|---|---|
| `Cable_um` | Traced cable of the cell's linked skeleton inside the {term}`IPL` (depth 0 to 1.2): the axon terminal, with the stretch of axon that crosses the IPL. |
| `Ribbons` | Ribbon synapse structures on that cable. A ribbon on an unlinked piece of the cell, or more than 1 µm outside the process, is left out and counted in `RibbonsLeftOut` ([Measure synapse density along a cell](measure-synapse-density-along-a-cell.md)). |
| `RibbonSites` | `Ribbons`, with two ribbon synapses whose lines lie within 0.3 µm of each other on a shared section counted once. Such a pair is one ribbon drawn twice or two ribbons side by side ([Find and clean up duplicate synapse halves](find-and-clean-up-duplicate-synapse-halves.md)). |
| `Postsynapses` | Postsynaptic sites (inputs, mostly from amacrine cells) on the same cable. Evidence that someone marked the terminal's synapses, independent of the ribbons. |
| `Groups_<d>um` | Groups of ribbons that lie within `d` µm of each other along the cable (1, 2 and 3 µm), one chain at a time. A group stands for one varicosity. |
| `SitesPerGroup_<d>um` | `RibbonSites` divided by the number of groups. |

RC1 has no varicosity annotation: its `StartVaricosity` and `EndVaricosity` types have no structures. A group is
therefore defined by ribbon spacing along the cable, not traced in the image. Two varicosities closer than `d`
become one group, and one long varicosity with sparse ribbons becomes several. The three distances show how much
the answer depends on that choice.

(ribbons-per-terminal-steps)=
## 1. Count both pairs

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`ribbons_per_terminal.py <../../media/scripts/ribbons_per_terminal.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>`,
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` and
   {download}`class_stats.py <../../media/scripts/class_stats.py>` into the folder.
3. Count the candidate pair (about a minute):

   % check: run
   ```console
   python ribbons_per_terminal.py --label CBb3 --label CBb3n --out .
   ```

4. Count the trusted pair (under a minute):

   % check: run
   ```console
   python ribbons_per_terminal.py --label CBb5 --label CBb6 --out .
   ```

Each run prints one line per label and writes `rc1_<label>_ribbons.csv` (one row per cell, the columns above) and
`rc1_<label>_ribbon_groups.csv` (one row per 2 µm group, with its ribbon IDs, to look at in Viking).

(ribbons-per-terminal-rule)=
## 2. Decide which cells go in

Write the rule down before you look at the comparison, from evidence about the tracing, not from the ribbons. Here:
at least 100 µm of terminal cable (leaves out fragments) and at least 10 postsynaptic sites on it (leaves out
terminals whose synapses nobody marked). The second rule matters: a terminal traced for its shape and never
annotated has cable and no ribbons, and pulls its class down
([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)).

Check also that the classes are complete and not cut by the volume's edges
([Check that a class is complete](check-that-a-class-is-complete-before-population-statistics.md)). A terminal that
leaves the volume has fewer ribbons in it than in the retina.

(ribbons-per-terminal-test)=
## 3. Test the difference

Start `python` in the folder and paste. For each pair it prints the cells kept, the medians, Cliff's delta with its
95 % interval and the permutation p, plain and Holm-corrected for the measures tested
([Compare two cell classes statistically](compare-two-cell-classes-statistically.md), "Run the comparison", says
how to read each row):

% check: run
```python
import pandas as pd
from class_stats import compare

pd.set_option("display.width", 200)

def load(label):
    cells = pd.read_csv(f"rc1_{label}_ribbons.csv")
    cells = cells[(cells["Cable_um"] >= 100) & (cells["Postsynapses"] >= 10)].copy()  # the rule from step 2
    cells["Sites /um"] = cells["RibbonSites"] / cells["Cable_um"]
    return cells

measures = ["RibbonSites", "Sites /um", "SitesPerGroup_2um", "Cable_um"]
for a, b in (("CBb3", "CBb3n"), ("CBb5", "CBb6")):
    print(compare(load(a), load(b), measures, (a, b)).T.to_string(), "\n")
```

Look at the per-group numbers at the other distances too: replace `SitesPerGroup_2um` with `SitesPerGroup_1um` and
`SitesPerGroup_3um`. A difference that holds at all three does not depend on the choice of distance.

(ribbons-per-terminal-result)=
## 4. Read the result

```{figure} ../_static/figures/ribbons-per-terminal/rc1_ribbons_per_terminal.png
:alt: Two dot plots side by side, one dot per RC1 cell, a black bar at each class's median. Left, ribbon release sites per terminal; right, release sites per 2 micrometre group. Classes CBb3, CBb3n, CBb5 and CBb6 differ in colour and marker shape (circle, square, triangle, diamond). CBb3n is lowest on both; CBb6 is highest per group. Numbers in the text version below.
:width: 90%

Ribbon release sites per axon terminal (left) and per 2 µm group of ribbons (right) for RC1 `CBb3`, `CBb3n`,
`CBb5` and `CBb6` cells with at least 100 µm of terminal cable and 10 postsynaptic sites on it, from
`ribbons_per_terminal.py --figure` (RC1 OData, 2026-12-12).
```

Text version: Two dot plots side by side, one dot per RC1 cell with a black bar at each label's median. Left, ribbon release sites per terminal, on a vertical axis from 0 to about 220: CBb3 (blue circles) spread from about 30 to 205 with a median near 78; CBb3n (orange squares) from about 10 to 110 with a median near 53; CBb5 (green triangles) from about 30 to 220 with a median near 106; CBb6 (pink diamonds) from about 45 to 190 with a median near 112. Right, release sites per 2 micrometre group, from 0 to 5.5: CBb3 from about 1.5 to 3.0, median 2.0; CBb3n tightly between 1.1 and 2.0, median 1.6; CBb5 from about 1.5 to 3.2, median 2.5; CBb6 from 1.6 to 5.7, median 3.4.

On 2026-12-12 (23 `CBb3` and 42 `CBb3n` cells; 23 `CBb5` and 15 `CBb6`):

| Measure | `CBb3` against `CBb3n` | `CBb5` against `CBb6` (trusted) |
|---|---|---|
| Release sites per terminal | 78 and 53; Cliff's delta 0.48 (0.21 to 0.73), Holm p = 0.02 | 106 and 112; delta -0.04 (-0.41 to 0.32), p = 0.80 |
| Release sites per µm of terminal cable | 0.26 and 0.21; delta 0.39 (0.09 to 0.64), Holm p = 0.07 | 0.34 and 0.50; delta -0.56 (-0.86 to -0.20), Holm p = 0.003 |
| Release sites per 2 µm group | 2.00 and 1.61; delta 0.71 (0.50 to 0.88), Holm p = 0.0004 | 2.50 and 3.38; delta -0.75 (-0.97 to -0.46), Holm p = 0.0004 |
| Terminal cable (µm) | 321 and 249; delta 0.52 (0.25 to 0.76), Holm p = 0.002 | 312 and 252; delta 0.34 (-0.01 to 0.66), Holm p = 0.21 |

How to read it:

- **`CBb3` terminals have more release sites than `CBb3n` terminals, but not more per µm.** The difference goes
  with cable: `CBb3` terminals carry more of it. Larger terminals, or terminals traced further, give the same
  numbers; [Compare the cells of one class](../tutorials/compare-cells-of-one-class.md) shows how to tell them apart.
- **Per group, both pairs differ.** `CBb3` ribbons sit closer together along the cable than `CBb3n` ribbons, and so
  do `CBb6` ribbons against `CBb5`. The difference holds at 1, 2 and 3 µm. Since a group is defined by spacing, this
  measure and density are not independent: more ribbons per µm means more per group.
- **The trusted pair differs in a different way.** `CBb5` and `CBb6` have the same number of sites per terminal and
  differ in density. A difference in ribbon counts is therefore neither necessary nor sufficient for two types; it
  is one row of the evidence table, not a decision.
- **Two halves at one site differ between classes.** 14 % of `CBb6` ribbon synapses have a second one within 0.3 µm
  on a shared section, against 2 to 4 % in the other three labels. `RibbonSites` counts each such pair once; whether
  they are one ribbon drawn twice or two ribbons, only the image says. Open a few from
  `rc1_CBb6_ribbon_groups.csv` in Viking before you trust `Ribbons` over `RibbonSites`.

Write the result up with the date, the rule and the cells
([Make an analysis reproducible](make-an-analysis-reproducible.md)), and, for a class split, add it as a row of the
evidence table ([Bring the evidence for a class split together](bring-the-evidence-for-a-class-split-together.md)).

(ribbons-per-terminal-limits)=
## Limits

- **Only ribbons someone marked.** The postsynaptic rule leaves out terminals with no synapses marked, not terminals
  with a few missing. Unmarked ribbons lower both the count and the density.
- **A group is not a traced varicosity.** It is a chain of ribbons a few µm apart along the cable. A varicosity with
  one ribbon is a group of one; a varicosity with none is not counted at all.
- **The terminal includes the axon in the IPL.** Depth 0 to 1.2 takes the axon's path through the OFF layers with
  the terminal. It has no ribbons, so it lowers the density. `--depth-range 0.5 1.2` keeps only the ON half.
- **One volume, two labels.** As for every class comparison: the result is about RC1's cells and their labels.

(ribbons-per-terminal-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `<label>: 0 cells, 0 ribbon synapses ...` | The label is not spelled as in RC1 | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md) |
| `ModuleNotFoundError: No module named 'synapse_density'` | A shared script is not in the folder | Download all six scripts into one folder (step 1) |
| `ValueError: <measure>: 1 and 15 cells; need at least 2 per class` | The rule left too few cells in a class | Check the rule; a class this small cannot be tested |
| `requests.exceptions.ReadTimeout` | The OData service was slow | Run the command again |
| A cell with much more cable than the others of its class | Volume positions that are out of date, or a mislabelled cell | Check its positions ([Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md)) and look at it in Viking |
