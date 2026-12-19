---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/class_completeness.py (run time for GAC Aii, 11 to 12 s, 2026-12-08)
  - "PubMed:1955580 (Vaney, Gynther and Young 1991, J Comp Neurol 310:154-169: rabbit AII arboreal and lobular fields)"
  - connectomes-docs:media/scripts/mosaic_regularity.py (nearest, empty_share)
  - connectomes-docs:media/scripts/z_truncation.py (z_table, stops, MIN_SOMA_UM)
  - connectomes-docs:media/scripts/edge_effects.py (volume_edge, distance_inside, TOUCH_UM)
  - connectomes-docs:media/scripts/compare_cell_class.py (class_cells: exact labels, trailing spaces kept)
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures of type Cell whose Label contains GAC Aii, RodBC, CBa, CBa2, CBb3n; their Locations and StructureSpatialCaches; every Location with OffEdge true; 2026-12-06)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (first and last TEM section; 2026-12-06)"
---

# Check that a class is complete before population statistics

Run one checklist on an RC1 cell class before you report a density, a regularity index, a mean soma size or any
other number that pools the class: are all its cells found, labelled the same way, and whole in the part you
measure? One script runs every check and writes one row per cell; the pages linked from each check explain it.
No account and no Viking.

A population statistic assumes the cells you have stand for the class. In RC1 that fails in six known ways:
other spellings of the label, cells traced without a soma, parts of the volume nobody searched, an inner section
where tracing stops, the first and last sections, and the lateral edge. Each can move a result more than the
biology you are measuring.

## Run the checklist for one class

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`class_completeness.py <../../media/scripts/class_completeness.py>`,
   {download}`mosaic_regularity.py <../../media/scripts/mosaic_regularity.py>`,
   {download}`z_truncation.py <../../media/scripts/z_truncation.py>`,
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>`,
   {download}`edge_effects.py <../../media/scripts/edge_effects.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`morphometrics.py <../../media/scripts/morphometrics.py>`,
   {download}`cable_distance.py <../../media/scripts/cable_distance.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>` and
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>` into the folder.
3. Run it for AII amacrine cells:

   % check: run
   ```console
   python class_completeness.py --label "GAC Aii" --out . --figure
   ```

   It takes about 15 seconds, prints one line per check, and writes `rc1_GAC_Aii_completeness.csv` (one row per
   cell, one column per check), `rc1_GAC_Aii_spellings.csv` and `rc1_GAC_Aii_completeness.png`.

## The checklist

Work down the list. Each numbered line of the printout is the check with the same number below; the last column
links the page that explains it.

| # | Check | Columns in the CSV | Fails when | Read more |
|---|---|---|---|---|
| 1 | **Spellings.** Labels that contain the name: other case or spacing (`Cba` for `CBa`), a doubt (`GAC Aii?`), or a longer name (`CBa2` under `CBa`) | `rc1_<label>_spellings.csv` | Cells of the class sit under another spelling. Only the exact label is checked below; a trailing space counts as exact | [Which labels to trust](../explanation/which-labels-to-trust.md) |
| 2 | **Cells with no soma.** The widest circle or outline is under 2 µm radius (lines and points do not count) | `HasSoma`, `NearestSoma_um`, `PossibleMissedSoma` | Cells with no soma lie inside the volume, further than the class's median nearest-neighbour distance from every soma: a soma there may be untraced | [Measure a class's mosaic](measure-a-class-mosaic-regularity-and-density.md), "Check that the class was found everywhere" |
| 3 | **Mosaic gaps.** Share of the volume further than the median nearest-neighbour distance from every soma | printout only | Tens of per cent: part of the volume was not searched | [Measure a class's mosaic](measure-a-class-mosaic-regularity-and-density.md) |
| 4 | **Inner tracing stop.** Sections where the tracing of at least a tenth of the class ends (in RC1, section 305) | `StopsInside`, `TracedToIPLDepth` | The cells that stop there continue in the tissue, and your measure needs that part | [Check truncation at the top and bottom](check-how-truncation-at-the-top-and-bottom-of-the-volume-biases-per-cell-measures.md), "Check the inner stops" |
| 5 | **Top and bottom.** The first or last section cuts the soma, or the tracing reaches either end | `SomaCut`, `SomaOnEnd`, `ReachesFirst`, `ReachesLast`, `IPL in volume %` | Somata cut: size is a lower bound. Processes reach an end: counts are lower bounds | [Check truncation at the top and bottom](check-how-truncation-at-the-top-and-bottom-of-the-volume-biases-per-cell-measures.md) |
| 6 | **Lateral edge.** The soma lies within its own radius of the edge, or the arbor comes within 5 µm of it | `SomaEdge_um`, `SomaAtLateralEdge`, `Closest_um`, `ArborAtLateralEdge` | Part of the cell is outside the imaged column | [Check for edge effects](check-for-edge-effects-by-distance-from-the-volume-edge.md) |

`PassesAll` marks the cells that pass every check. Few cells do, and most measures need only some of the checks.

## Which checks your measure needs

Pick the rows for your measure, decide the rule before you compute anything, and write it down
([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)).

| Measure | Checks that matter | Rule to keep a cell |
|---|---|---|
| Soma density, regularity, density recovery profile | 1, 2, 3; 6 is handled by the edge correction | Every cell with a soma counts; checks 2 and 3 must pass for the class ([Measure a class's mosaic](measure-a-class-mosaic-regularity-and-density.md)) |
| Soma size | 1, 2, 5, 6 | `HasSoma`, `SomaCut` false, `SomaAtLateralEdge` false ([Measure soma size per class](measure-soma-size-per-class.md)) |
| Contacts or partners per cell | 1, 4, 5, 6 | Cells not stopped, not reaching an end in the strata you count, not near the edge; or count only inside the strata the volume holds ([Check for edge effects](check-for-edge-effects-by-distance-from-the-volume-edge.md)) |
| Stratification, synapse depth | 1, 4, 5 | `IPL in volume %` 100 and `TracedToIPLDepth` near 1 for the strata you measure ([Measure a cell's stratification profile](measure-a-cells-stratification-profile.md)) |
| Dendritic field, cable, coverage | 1, 4, 6 | `ArborAtLateralEdge` false, not `StopsInside` ([Measure dendritic field coverage and tiling](measure-dendritic-field-coverage-and-tiling.md)) |

## Read the result

```{figure} ../_static/figures/class-completeness/rc1_GAC_Aii_completeness.png
:alt: A map of the RC1 volume seen en face with its lateral edge as a dashed polygon. AII amacrine cells by status: filled green circles pass every check, hollow green circles have a whole soma but the tracing reaches an end or the edge, orange squares have the soma cut by the top or bottom, small grey and large purple crosses have no soma. Counts are in the text version below.
:width: 90%

RC1 AII amacrine cells seen en face, by completeness check, from
`class_completeness.py --label "GAC Aii" --figure` (RC1 OData, 2026-12-06).
```

Text version: the map is about 260 micrometres across. There are 15 filled green circles and 12 hollow green circles, spread across the volume; 12 orange squares, mostly in the upper left half; 29 small grey crosses (no soma near a soma); and 6 large purple crosses (no soma further than 24 micrometres from every soma), scattered inside the volume.

What the RC1 AII amacrine cells showed (2026-12-06):

1. **Spellings:** 7 more cells are labelled `GAC Aii?`. Decide whether your question includes doubtful cells, and
   say so.
2. **No soma:** 35 of 74 cells. Six lie further than 24 µm (the median nearest-neighbour distance) from every soma;
   they are fragments of 16 to 138 sections between sections 76 and 305, whose widest locations (0.2 to 1.6 µm
   radius) are processes, not somata. In rabbit retina an AII cell's arboreal dendrites range wider than its lobular
   appendages, and neighbouring cells' arboreal fields overlap and cover the gaps between their somata (Vaney et al.
   1991, [PMID 1955580](https://pubmed.ncbi.nlm.nih.gov/1955580/)), so a fragment about one nearest-neighbour
   distance from the nearest soma can belong to a traced cell; open them in Viking ([Find a cell](find-a-cell.md)) before you rule out a
   missing soma.
3. **Mosaic gaps:** 8 % of the volume, mostly at the margins. The class was searched everywhere.
4. **Inner stop:** 24 cells stop at section 305. Their tracing reaches IPL depth 0.84 to 1.12 under the soma, so the
   AII arbor, which lies in the IPL, is there; for an AII cell the stop removes nothing.
5. **Top and bottom:** 12 somata are cut by section 1, most of them in the left half of the volume, where the {term}`INL` side of the
   {term}`IPL` comes close to the top. 14 cells reach section 1.
6. **Lateral edge:** one soma lies outside the hull of the Off Edge marks; 12 cells come within 5 µm of the edge.

So for AII amacrine cells the mosaic measures can use all 39 somata, a soma size can use 26, and a per-cell count of
IPL contacts can use the cells away from the lateral edge whatever their stop at 305.

Rod bipolar cells (`--label RodBC`) fail checks 2, 3 and 5 at once: 45 % of the volume is further than 14 µm from
every soma, 40 cells with no soma lie far from every soma, and 66 of 69 somata are cut by section 1. No soma
measure and no density can be reported for them from RC1 as traced; per-cell counts in the IPL still can, with
check 6.

## Use it in Python

Start `python` in the folder and paste:

% check: run
```python
from class_completeness import checklist, completeness, spellings

cells, numbers = completeness("GAC Aii")
print(checklist("GAC Aii", cells, numbers, spellings("GAC Aii")))
keep = cells[cells["HasSoma"] & ~cells["SomaCut"] & ~cells["SomaAtLateralEdge"]]
print(len(keep), "cells kept for a soma measure")
```

`completeness(label, min_soma_um=2.0)` returns the per-cell table (indexed by cell ID) and a dictionary with the
volume's edge, the median nearest-neighbour distance, the inner stops and the empty share. `spellings(label)` returns
every label containing the name, with its kind and cell count.

## Report

- The label, the spellings you included, and the date of the query
  ([Make an analysis reproducible](make-an-analysis-reproducible.md)).
- Which checks your measure needs, the rule for each, and how many cells each rule dropped.
- The empty share and what you found among the cells with no soma far from every soma.

## Limits

- **The soma is the widest circle or outline.** A cell traced with a thick process but no soma can pass check 2; a soma
  drawn with a small circle can fail it. Lower `--min-soma-um` only after looking at the cells in Viking.
- **A missed soma looks like nothing.** Checks 2 and 3 find gaps in the mosaic and fragments far from a soma; a
  soma that nobody traced at all, with no fragment nearby, shows only as a gap.
- **The edge is the hull of the Off Edge marks.** Where few ends were marked it lies inside the real tissue edge
  ([Check for edge effects](check-for-edge-effects-by-distance-from-the-volume-edge.md)).
- **"Longer label" lists any label containing the name.** `GC` also finds `GC ON` and `GC diving`; read the list
  rather than adding it all.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `class_completeness.py: error: no cell is labelled '<label>'; labels are case- and space-sensitive` | The label is not spelled as in RC1 | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md); quote labels with spaces |
| `mosaic gaps: nan %` | Fewer than three cells of the class have a soma | Checks 2 and 3 cannot run; the class cannot support a mosaic or soma statistic |
| `ModuleNotFoundError: No module named 'partner_classes'` (or another helper) | A shared script is not in the folder | Download all eleven scripts into one folder (step 2) |
| `requests.exceptions.HTTPError: 5xx` | The OData server or the volume host is busy | Run again |
