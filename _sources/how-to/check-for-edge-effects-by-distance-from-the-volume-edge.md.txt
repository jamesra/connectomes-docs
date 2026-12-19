---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/edge_effects.py
  - connectomes-docs:media/scripts/partner_classes.py (partner_links)
  - connectomes-docs:media/scripts/compare_cell_class.py (class_cells, tracing_extent, CONTACTS)
  - connectomes-docs:media/scripts/morphometrics.py (convex_hull, polygon_area)
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (OffEdge)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (every Location with OffEdge true; Scale(); Locations, child Structures, NetworkLinks and StructureSpatialCaches of every cell labelled GAC Aii and of their partners; 2026-12-06)"
  - "Rehearsal 2026-12-12, RC1 OData after the volume-position update: edge_effects.py --label \"GAC Aii\" --figure, and with --partner RodBC"
  - "Papers:21311605.pdf (Anderson et al. 2011, Molecular Vision: RC1 is a column about 250 µm across)"
---

# Check for edge effects: partner counts by distance from the volume's lateral edge

Find out whether the cells of one RC1 class have fewer partners near the side of the volume, and whether that is the
edge cutting them or the tracing being thinner there. The script reads RC1's public OData service; no account and no
Viking.

RC1 is a column of retina about 250 µm across (Anderson et al. 2011). A cell near its side can lose part of its arbor
to the edge, and a partner whose soma lies outside appears only as a fragment, if at all. Both lower a per-cell
count. Before you pool counts over a class (as in [Measure convergence and divergence of a
pathway](measure-convergence-and-divergence-of-a-pathway.md) or [Find the partner classes of a cell
class](find-the-partner-classes-of-a-cell-class.md)), check whether they change with distance from the edge.

## What the script measures

The **edge** is the convex hull of every location annotators marked **Off Edge**
([Choose Off Edge or Untraceable](choose-off-edge-or-untraceable.md)), in volume coordinates (`VolumeX`, `VolumeY`).
Marks where a process leaves through the first or last section lie inside the hull and do not move it. On
2026-12-12 the hull was 246 µm across (as a circle of the same area), in line with the paper's figure.

For every cell of the class, one row:

| Column | Means | Why it matters |
|---|---|---|
| `Soma_um` | Distance from the cell's largest location (its soma, for a cell traced to it) to the edge, en face | The distance the bands use. Negative: outside the hull. |
| `Closest_um` | Distance from the cell's location nearest the edge | Under 5 µm: the arbor reaches the edge and may be cut. |
| `Partners` | Different cells its linked synapses and gap junctions reach (only those labelled `--partner`, if given) | The count under test. |
| `Contacts` | Synapses and gap junctions on the cell, linked or not | How much of the cell was annotated. |
| `Linked %` | Share of those contacts linked to a partner | An unlinked contact hides a partner. |
| `Partners per linked contact` | `Partners` divided by the linked contacts | Falls near the edge if partners are lost there while the cell's own contacts are not. |
| `Fragment partners %`, `Unlabelled partners %` | Partners spanning under `--min-sections` sections, or with no label or a doubtful one (`GC?`) | Rise near the edge if partners beyond it appear only as pieces. |
| `Sections`, `OffEdge` | Sections the cell spans; its locations marked Off Edge | A cell spanning few sections is a fragment itself. |

The class summary uses only **whole cells** (spanning `--min-sections` or more, default 100, as in the convergence
how-to) and gives the median of each column in 20 µm bands of `Soma_um`.

## Run it for one class

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`edge_effects.py <../../media/scripts/edge_effects.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>`,
   {download}`morphometrics.py <../../media/scripts/morphometrics.py>`,
   {download}`cable_distance.py <../../media/scripts/cable_distance.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>` and
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>` into the folder.
3. Run it for AII amacrine cells:

   % check: run
   ```console
   python edge_effects.py --label "GAC Aii" --out . --figure
   ```

   It reads the Off Edge marks, the class's locations, contacts and partners (under a minute), prints the summary by
   band and writes `rc1_GAC_Aii_edge.csv` (one row per cell), `rc1_GAC_Aii_edge_bins.csv` (one row per band) and
   `rc1_GAC_Aii_edge.png`.
4. To count one partner class only, add `--partner`, e.g. the rod bipolar cells that drive each AII cell:

   % check: run
   ```console
   python edge_effects.py --label "GAC Aii" --partner RodBC --out rodbc
   ```

OData compares labels without regard to case, so a query for `CBa` also returns cells labelled `Cba`. The script
keeps only the label exactly as you typed it; give each spelling you want as its own run. `--partner` matches
exactly too.

## Read the result

Compare the bands column by column. The pattern tells you the cause:

| Near the edge | Cause | What to do |
|---|---|---|
| `Partners` lower, `Partners per linked contact` the same, `Contacts` lower | The cells near the edge were annotated less, or lost arbor to the edge | Check `Arbor at edge %`. Report per-contact rates, or compare cells in the same band |
| `Partners per linked contact` lower, `Fragment partners %` or `Unlabelled partners %` higher | Partners beyond the edge are missing or appear as unlabelled pieces | Leave out the cells in the affected bands, or count fragments separately |
| `Linked %` lower | Linking, not the edge | Use the linked-share rules of the convergence how-to |
| No column changes with distance | No edge effect at this sample size | Pool the bands, and say you checked |

```{figure} ../_static/figures/edge-effects/rc1_GAC_Aii_edge.png
:alt: Two scatter plots, one above the other, sharing a horizontal axis of soma distance from the volume's lateral edge. One point per whole AII amacrine cell: filled orange squares are well linked, hollow grey circles less so. Top, partners per cell; bottom, contacts per cell, both on log axes. Cells near the edge have fewer partners and contacts than cells further in. Numbers in the text version below.
:width: 90%

Partners (top) and contacts (bottom) of each whole AII amacrine cell against its soma's distance from the volume's
lateral edge, from `edge_effects.py --label "GAC Aii" --figure` (RC1 OData, 2026-12-12).
```

Text version: Two scatter plots, one above the other, sharing a horizontal axis of soma distance from the volume's lateral edge, from 0 to about 110 micrometres, with light vertical lines every 20 micrometres. One point per whole AII amacrine cell; filled orange squares have 70 percent or more of their contacts linked, hollow grey circles less. Top, partners per cell on a log axis: cells within 40 micrometres of the edge mostly have 1 to 30 partners, cells further in mostly 15 to 60, and four well-linked cells between 50 and 90 micrometres have about 250 to 350. Bottom, contacts per cell on a log axis, with the same shape: under 100 for most cells near the edge, 50 to 700 further in.

What the RC1 example showed (2026-12-12), for the 40 whole AII cells:

- **Partners fall near the edge.** The median was 11 to 11.5 partners within 40 µm of the edge, and 27 to 63 further
  in.
- **So do contacts, by as much.** The median AII cell within 40 µm of the edge had 40 to 41.5 contacts annotated;
  further in, 122 to 332. `Partners per linked contact` stayed between 0.38 and 0.54 in every band, and the share of
  partners that were fragments did not rise near the edge.
- **Read it as tracing, mostly.** An edge can cut off part of an arbor, and 3 of the 10 cells in the first band
  reach within 5 µm of it, but losing part of an arbor cannot explain an eightfold drop in contacts. The cells that
  were annotated most completely lie in the middle of the volume. The partner counts of AII cells near the edge are
  low because those cells were annotated less, so a class median mixes the two groups.
- **Rod bipolar partners** (`--partner RodBC`) show the same pattern: a median of 1 to 2.5 within 40 µm, 5 to 7
  further in, at a similar rate per linked contact (0.03 to 0.07).

For AII cells, then, compare cells at similar distances, or use rates per contact, and report the band of every
cell you keep. The same pattern may not hold for another class: run the check for the class you report.

## Use it in Python

Start `python` in the folder and paste:

% check: run
```python
from edge_effects import bands, edge_table

cells = edge_table("GAC Aii")
print(bands(cells))
inner = cells[(cells["Sections"] >= 100) & (cells["Closest_um"] >= 5)]
print(len(inner), "whole cells whose arbor stays at least 5 um from the edge")
print(inner["Partners"].describe())
```

`edge_table(label, partner=None)` returns the per-cell table; `bands(table, min_sections=100, edges=(0, 20, 40, 60,
80))` the summary. Every row's index is a cell ID you can open in Viking ([Find a cell](find-a-cell.md)).

## Limits

- **The hull is an outline of the marks.** Where annotators marked few Off Edge ends, the hull can lie inside the
  real tissue edge, and a concave stretch of the edge is bridged. Distances are good to a few micrometres, not
  better. Open the cells of the first band in Viking before you drop them.
- **`Soma_um` uses the largest location.** For a cell traced without its soma (cell 17527: "no soma - off west
  edge"), the largest location is a process, and its distance is not a soma's.
- **The volume is also cut at the top and bottom.** RC1's first and last sections cut cells across the retina's
  layers; that shows in `Sections` and `OffEdge`, not here. See [Check truncation at the top and bottom of the
  volume](check-how-truncation-at-the-top-and-bottom-of-the-volume-biases-per-cell-measures.md).
- **Bands hold few cells.** With five to twelve cells per band, a median moves with one cell. Look at the figure as
  well as the table.

Record the date and the class you checked ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `edge_effects.py: error: no cell is labelled '<label>'; labels must match exactly, including case and spaces` | The label is not spelled as in RC1 | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md); quote labels with spaces |
| `ModuleNotFoundError: No module named 'morphometrics'` (or another helper) | A shared script is not in the folder | Download all seven scripts into one folder (step 2) |
| A band shows `NaN` | No whole cell has its soma in that band | Lower `--min-sections`, and say so when you report it |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |

## References

- Anderson JR, Jones BW, Watt CB, et al. (2011) Exploring the retinal connectome. *Molecular Vision* 17: 355-379.
  RC1's size and shape.
