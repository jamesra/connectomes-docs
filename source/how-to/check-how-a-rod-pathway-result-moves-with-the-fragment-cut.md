---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/fragment_cut_sweep.py (sweep: Pre kept, Divergence, Post kept, Convergence, Convergence whole partners; spans; MAX_CUT, STEP)"
  - "connectomes-docs:media/scripts/convergence.py (pathway: Sections, OffEdge, Outputs, Convergence, Divergence, pairs; MIN_SECTIONS)"
  - "connectomes-docs:media/scripts/terminal_completeness.py (MIN_RIBBONS: terminal drawn)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (tracing_extent: MinZ, MaxZ, OffEdge)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes, StructureSpatialCaches and Locations of the RodBC and GAC Aii cells; 2026-12-07)"
---

# Check how a rod pathway result moves with the fragment cut

Sweep the fewest sections a cell must span to count as whole rather than a {term}`fragment`, recompute a rod pathway
result at every cut, and plot the result against the cut, so you can report a cut the result does not depend on.
The example is rod bipolar cells (`RodBC`) onto AII amacrine cells (`GAC Aii`) in RC1. The script reads RC1's
public OData service; no account and no Viking.

Every rod pathway page calls a cell whole when it spans 100 sections or more and has nothing marked off the edge
([Measure convergence and divergence of a pathway](measure-convergence-and-divergence-of-a-pathway.md)).
[Check rod bipolar terminal completeness before a rod pathway analysis](check-rod-bipolar-terminal-completeness-before-a-rod-pathway-analysis.md)
sweeps the other cut, ribbons drawn. This page checks the 100.

## What the cut decides

The same number does three jobs at once:

| Job | Too low | Too high |
|---|---|---|
| Which rod bipolar cells count their divergence | Pieces of terminal enter with 0 or 1 AII partner | Whole cells the volume cuts near its top or bottom are dropped |
| Which AII cells count their convergence | AII fragments enter with 0 to 2 partners and pull the median down | Only the AII cells traced furthest remain, and the median rises with their extent, not with the biology |
| Which partners count as cells | Two fragments of one rod bipolar cell count as two partners | Real rod bipolar partners are dropped as fragments |

`fragment_cut_sweep.py` reads the pathway once with no cut, then for every cut from 0 to 300 sections in steps of 5
recomputes:

- **`Pre kept` and `Divergence`**: whole rod bipolar cells with their terminal drawn (20 ribbons or more, the cut of
  the terminal completeness page), and the median and quartiles of the AII cells each reaches;
- **`Post kept` and `Convergence`**: whole AII cells, and the median and quartiles of the rod bipolar cells onto each;
- **`Convergence, whole partners`**: the same, counting only rod bipolar partners that span at least the cut.

It also writes the sections each cell spans, so you can choose the cut from the cells before you look at the result.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/fragment_cut_sweep.py
:language: python
:start-after: "# [sweep]"
:end-before: "# [/sweep]"
```

## 1. Run the sweep

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`fragment_cut_sweep.py <../../media/scripts/fragment_cut_sweep.py>`,
   {download}`terminal_completeness.py <../../media/scripts/terminal_completeness.py>`,
   {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it (under a minute):

   % check: run
   ```console
   python fragment_cut_sweep.py --pre RodBC --post "GAC Aii" --out . --figure
   ```

It prints every fifth cut and writes:

| File | Holds |
|---|---|
| `rc1_fragment_cut_RodBC_GACAii.csv` | One row per cut: cells kept on each side, and the median, first and third quartile of each result. |
| `rc1_fragment_cut_RodBC_GACAii_spans.csv` | One row per cell with a contact of the pathway: side, sections spanned, locations off the edge. |
| `rc1_fragment_cut_RodBC_GACAii_cut.png` | With `--figure`: the figure below. |

`--max-cut` and `--step` set the sweep; `--min-ribbons` the terminal cut; `--pre` and `--post` another pathway.

## 2. Choose the cut from the spans

```{figure} ../_static/figures/fragment-cut/rc1_fragment_cut_RodBC_GACAii_cut.png
:alt: Three panels sharing a horizontal axis, the fragment cut in sections, with a dotted line at the default cut. Top, histograms of sections spanned per cell for rod bipolar and AII cells: a small group of short cells and a large group of long ones. Middle, median partners per cell against the cut, with quartile bands. Bottom, whole cells kept, falling as the cut rises. Numbers in the text version below.
:width: 90%

Sections spanned per cell (top), the rod pathway's median divergence and convergence at every fragment cut (middle,
quartiles shaded), and the whole cells kept (bottom). The dotted line marks the default cut of 100. From
`fragment_cut_sweep.py --pre RodBC --post "GAC Aii" --figure` (RC1 OData, 2026-12-07).
```

Text version: Three panels, one above the other, sharing an x axis, the fragment cut from 0 to 300 sections, with a dotted vertical line at 100. Top, histograms of sections spanned per cell: rod bipolar cells (blue outline) and AII cells (orange hatched) form a small group under 100 sections and a large group from about 230 to 380, with only three AII cells and one rod bipolar cell between 100 and 230. Middle, median per cell against the cut: AII cells reached by one rod bipolar cell (blue circles) stays at 3 at every cut, quartiles 3 to 4; rod bipolar cells onto one AII cell (orange squares) rises from 1 at no cut to 2 at 20 and 4 from 60 to 230, then 5 from 245 and 7 at 300, with a wide shaded quartile band of about 1 to 8; the grey dotted line for whole partners only follows it except at 55 sections, where it is 2, and from 290, where it stays at 5 and then 4. Bottom, whole cells kept: rod bipolar cells with their terminal drawn stay at 36 until 270 and fall to 26 at 300; AII cells fall from 56 at no cut to 39 at 60, 35 at 100, 33 at 200 and 17 at 300.

1. **Look at the top panel first.** On 2026-12-07, 6 of the 103 rod bipolar cells with a ribbon span under 100
   sections and 1 spans 100 to 225; the rest span 225 or more. Of the 62 AII cells with an input, 22 span under 100,
   3 span 100 to 225 and 37 span 225 or more. Fragments and traced cells are two groups with a gap between them.
2. **Any cut inside the gap is a defensible cut.** The rule is fixed from the spans alone, so the result cannot
   steer it. 100 lies in the gap for both classes.

## 3. Read the result against the cut

On 2026-12-07:

| Cut (sections) | Rod bipolar cells kept | Median divergence | AII cells kept | Median convergence | ... whole partners only |
|---|---|---|---|---|---|
| 0 | 36 | 3 | 56 | 1 | 1 |
| 50 | 36 | 3 | 44 | 2 | 2 |
| 100 | 36 | 3 | 35 | 4 | 4 |
| 200 | 36 | 3 | 33 | 4 | 4 |
| 250 | 36 | 3 | 29 | 5 | 5 |
| 300 | 26 | 3 | 17 | 7 | 4 |

1. **Divergence does not move.** The terminal cut (20 ribbons) already leaves out every rod bipolar fragment: a
   piece of terminal has too few ribbons. The median stays at 3 at every cut.
2. **Convergence moves below the gap and above it, and is flat inside it.** From 60 to 230 sections the median is
   4. Below 60, AII fragments with 0 to 2 partners enter and the median falls to 1. Above 230 the cut starts dropping
   whole AII cells that the volume's top or bottom cuts short; the ones left are the most traced, and their median
   rises to 7. That rise is {term}`tracing extent`, not a better answer.
3. **Fragments as partners matter little here.** Counting only whole rod bipolar partners gives the same median at
   every cut from 60 to 285 sections. The six rod bipolar fragments (7 to 42 sections) change it only at a cut of 55
   (2 instead of 3). From 290 the cut starts calling whole rod bipolar cells fragments, and the two lines part.

**Report** the cut you fixed from the spans (here 100), and the range of cuts over which the result does not change
(here 60 to 230 sections for convergence, every cut for divergence): "median convergence 4 (IQR 1 to 7.5) for the 35
AII cells spanning 100 sections or more; the same for any cut from 60 to 230". If the result has no flat range, say
that it depends on the cut and show the sweep.

## Check what the terminal cut hides

The divergence line is flat because another rule removed the fragments first. To see the fragment cut on its own,
start `python` in the folder and paste (about a minute, most of it reading RC1). It sweeps again with no ribbon cut:

% check: run
```python
from convergence import pathway
from fragment_cut_sweep import sweep

result = pathway("RodBC", "GAC Aii", min_sections=0)
swept = sweep(result, [0, 25, 50, 100, 150, 200, 250, 300], min_ribbons=0)
print(swept[["Min sections", "Pre kept", "Divergence", "Divergence Q1", "Divergence Q3"]].to_string(index=False))
```

On 2026-12-07 the median divergence was 2 (quartiles 1 to 3) at every cut, for 98 rod bipolar cells at no cut, 92 at
100 and 79 at 300. Without the ribbon cut the median is lower, because the cells whose terminal was never drawn are
in ([the terminal completeness page](check-rod-bipolar-terminal-completeness-before-a-rod-pathway-analysis.md)),
but it still does not depend on the fragment cut.

## Read it with care

- **Span is first to last section, not cable.** A cell with one stray location far from the rest spans many sections.
  Open the cells near the cut in Viking ([Find a cell](find-a-cell.md)) to check.
- **The gap is this volume's.** RC1 has a few hundred sections; a cell crossing it spans most of them. In another
  volume, or for a class that lies flat in one layer, read the gap again from the top panel.
- **A cut does not merge fragments.** It only leaves them out. To join them to their cells, see
  [Find fragments to merge across a volume](find-fragments-to-merge-across-a-volume.md).
- **Only linked synapses count**; every count is a lower bound.
- **Span doesn't use volume positions**, so RC1's stale positions
  ({ref}`RC1 volume positions <rc1-volume-positions-stale>`) don't affect this page.

Record the date, the cut, the flat range and the terminal cut
([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `fragment_cut_sweep.py: error: no linked synapse from a cell labelled 'RodBc' onto one labelled 'GAC Aii'; labels must match exactly, including case and spaces` | A label is misspelled, or the pathway has no linked synapse | Labels are case- and space-sensitive; quote labels with spaces |
| `ModuleNotFoundError: No module named 'terminal_completeness'` (or another script) | A shared script is not in the folder | Download all seven scripts (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib | Install it (step 1), or leave out `--figure` |
| `Pre kept` is 0 at every cut | No cell of the presynaptic class has `--min-ribbons` outputs drawn | Lower `--min-ribbons`, or use `--min-ribbons 0` for a class without ribbons |
| The numbers differ from this page | Annotators have traced and linked more since 2026-12-07 | Nothing: the script reads the current data |
