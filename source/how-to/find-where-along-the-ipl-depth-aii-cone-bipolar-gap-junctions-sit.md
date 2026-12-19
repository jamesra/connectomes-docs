---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/aii_gap_junction_depths.py (gap_junctions: class_contacts per partner, reused CSVs, depth 0 to 1; per_cell: median depth per AII cell and partner; summary; paired: within-cell difference and exact sign test; draw)"
  - "connectomes-docs:media/scripts/class_contacts.py (class_contacts: linked contacts, depth midway between the halves, Separation_um, SUSPECT_UM; a same-class link kept once)"
  - "connectomes-docs:media/scripts/ipl_depth.py (load_ipl, IPL.depth: 0 at the INL-IPL Boundary surface, 1 at the IPL-GCL Boundary surface)"
  - "connectomes-docs:media/scripts/partner_classes.py (partner_links)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (CONTACTS, class_cells: exact label match)"
  - "Rehearsal 2026-12-12, RC1 OData after the volume-position update: aii_gap_junction_depths.py with --partner CBb3n CBb4w CBb5 CBb6 \"GAC Aii\" --pair CBb3n CBb6 --figure"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); INL-IPL and IPL-GCL Boundary markers; every cell labelled GAC Aii, CBb3n, CBb4w, CBb5 and CBb6, their child Structures and Locations, NetworkLinks(IDs=[...],Hops=0); 2026-12-07)"
---

# Find where along the IPL depth AII–cone bipolar gap junctions sit

Measure the {term}`IPL depth` of every linked {term}`gap junction` between RC1's AII amacrine cells (label
`GAC Aii`) and each ON cone {term}`bipolar cell` class, with each AII cell as one sample, and test whether two
classes couple to the AII cell at different depths. No account and no Viking.

[Find where two classes contact each other in the IPL](find-where-two-classes-contact-each-other-in-the-ipl.md)
measures one pair of classes and explains the depth of a contact, the groups and the columns; read it first. This
page runs it for several partner classes of the AII cell at once and compares them within each AII cell.

## 1. Measure the depths

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`aii_gap_junction_depths.py <../../media/scripts/aii_gap_junction_depths.py>`,
   {download}`class_contacts.py <../../media/scripts/class_contacts.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`stratification.py <../../media/scripts/stratification.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.
3. Try one partner class first, `CBb6` (about a minute and a half):

   % check: run
   ```console
   python aii_gap_junction_depths.py --partner CBb6 --out .
   ```

4. Run the four ON cone bipolar classes the AII cells are most linked to, and other AII cells for comparison. Each
   partner takes about a minute; a partner measured before is read from its file:

   % check: skip takes about five minutes for five partner classes; run by hand on 2026-12-07
   ```console
   python aii_gap_junction_depths.py --partner CBb3n --partner CBb4w --partner CBb5 --partner CBb6 --partner "GAC Aii" --pair CBb3n CBb6 --out . --figure
   ```

It writes, besides one `rc1_GAC_Aii_<partner>_contacts.csv` per partner (the columns are on the
[two-class page](find-where-two-classes-contact-each-other-in-the-ipl.md)):

| File | Holds |
|---|---|
| `rc1_aii_gj_depths.csv` | One row per AII cell and partner class: `GapJunctions` (linked, inside the IPL) and `Depth`, their median IPL depth. |
| `rc1_aii_gj_depths.png` | The figure below. |

Which classes to give: [Map a gap-junction coupling network](map-a-gap-junction-coupling-network.md) lists the
classes AII cells are linked to and how many links each has. On 2026-12-07 the four above held almost all linked
AII gap junctions with a labelled ON cone bipolar subclass; the next, `CBbwf`, had 33 links on 2 cells.

## 2. Read the depths

```{figure} ../_static/figures/aii-gj-depths/rc1_aii_gj_depths.png
:alt: A strip plot of IPL depth, running down from shallow at the top to the GCL border at 1, with a dotted line at 0.5 marking OFF and ON. Five columns, one point per AII cell, a black bar at each median: blue circles for CBb3n, CBb4w, CBb5 and CBb6 gap junctions, orange squares for other AII cells. Medians step deeper from left to right. Numbers in the text version below.
:width: 100%

Median IPL depth of each RC1 AII cell's linked gap junctions with each partner class (one point per AII cell; bar:
median over cells). From
`aii_gap_junction_depths.py --partner CBb3n --partner CBb4w --partner CBb5 --partner CBb6 --partner "GAC Aii" --figure`
(RC1 OData, 2026-12-07).
```

Text version: A strip plot. IPL depth runs down the page from 0.3 at the top to 1.0 (the GCL border, dashed line) at the bottom; a dotted line at 0.5 is marked OFF / ON. There are five columns of points, one point per AII cell, with a black bar at each column's median. Blue circles: CBb3n, median about 0.64, points from about 0.55 to 0.73 with one at 0.43; CBb4w, median about 0.63, points 0.52 to 0.72; CBb5, median about 0.76, points 0.70 to 0.83; CBb6, median about 0.83, points 0.74 to 0.93 with two near 0.6. Orange squares, other AII cells: median about 0.90, points 0.77 to 1.0. The medians step deeper from left to right except that CBb3n and CBb4w are at the same depth.

On 2026-12-12 the script printed:

| Partner class | AII cells | Gap junctions | Median depth | 10th to 90th percentile |
|---|---|---|---|---|
| `CBb3n` | 41 | 436 | 0.64 | 0.57 to 0.71 |
| `CBb4w` | 30 | 111 | 0.63 | 0.56 to 0.70 |
| `CBb5` | 30 | 191 | 0.76 | 0.70 to 0.80 |
| `CBb6` | 28 | 210 | 0.83 | 0.74 to 0.89 |
| other AII cells | 34 | 421 | 0.90 | 0.82 to 0.94 |

The depths are of AII cells, not of gap junctions: each AII cell gives one median per partner class.

1. **All of them sit in the ON half.** All but one AII cell's medians, for every class, lie between 0.5 and the
   ganglion cell border, where the AII cell's arboreal dendrites branch.
2. **Each bipolar class couples at its own depth.** The order follows where each class's axon terminals end:
   `CBb3n` and `CBb4w` highest, `CBb5` deeper, `CBb6` deepest
   ([Measure a cell's stratification profile](measure-a-cells-stratification-profile.md) shows the CBb3 to CBb6
   terminal profiles). An AII cell couples to each bipolar class where that class's terminals cross its dendrites.
3. **AII-to-AII gap junctions lie deepest**, near the ganglion cell border, below the bipolar ones.

## 3. Compare two classes within each AII cell

Two classes' depths could differ only because different AII cells (traced in different parts of the IPL) couple to
them. Comparing within each AII cell coupled to both removes that. The run in step 1 prints it for `--pair CBb3n
CBb6`; on 2026-12-12:

| AII cells coupled to both | `CBb6` deeper | Median difference (`CBb6` minus `CBb3n`) | 25th to 75th percentile | p (sign test) |
|---|---|---|---|---|
| 27 | 27 | 0.19 | 0.16 to 0.23 | 1.5e-08 |

In every one of the 27 AII cells, the gap junctions with `CBb6` cells lay deeper than those with `CBb3n` cells, by
about a fifth of the IPL. For other pairs, start `python` in the folder and paste (with the step 1 try, only
`CBb6` is in the table and the loop prints nothing):

% check: run
```python
import pandas as pd
cells = pd.read_csv("rc1_aii_gj_depths.csv")
wide = cells.pivot(index="Cell", columns="Partner", values="Depth")
for first, second in (("CBb3n", "CBb4w"), ("CBb5", "CBb6"), ("CBb6", "GAC Aii")):
    if {first, second} <= set(wide.columns):
        both = wide[[first, second]].dropna()
        difference = both[second] - both[first]
        print(f"{second} - {first}: {len(both)} AII cells, {(difference > 0).sum()} deeper, "
              f"median {difference.median():.3f}")
```

On 2026-12-12: `CBb4w` against `CBb3n`, 16 of 29 deeper, median 0.01 (no difference); `CBb6` against `CBb5`, 21
of 23 deeper, median 0.08; other AII cells against `CBb6`, 19 of 23 deeper, median 0.06. With `--pair` the script
gives the sign test for any one pair; if you test several pairs, correct for it
([Test many class pairs at once](test-many-class-pairs-at-once.md)).

## 4. Read it with care

- **Only linked gap junctions have a partner class.** A gap junction whose other half was never traced and linked
  is not in any column. If annotators linked one stratum's partners more than another's, the profile shows that too;
  compare with all of the AII cells' gap junctions, linked or not, as the `--figure` of
  [Find where two classes contact each other in the IPL](find-where-two-classes-contact-each-other-in-the-ipl.md)
  does.
- **The labels define the classes.** `CBb3n` means the cells labelled `CBb3n`; cells labelled `CBb3`, `CBb` or with
  a doubtful label (`?`) are not in it ([Which labels to trust](../explanation/which-labels-to-trust.md)). If a
  bipolar class was named partly from where its terminals stratify, the depths partly restate the label
  ([Clustering cells into types, and why it can be circular](../explanation/clustering-cells-into-types-and-circularity.md)).
- **A median per AII cell hides the spread on that cell.** For the depth of every gap junction, read the
  `IPLDepth` column of the `rc1_GAC_Aii_<partner>_contacts.csv` files.
- **Depth comes from volume positions.** A shift in one region moves all classes there alike, so the within-cell
  comparison is less affected than the class medians; re-run after a volume-position update
  ([Re-run an analysis after the volume positions are refreshed](re-run-an-analysis-after-the-volume-positions-are-refreshed.md)).
- **RC1 only:** the IPL borders are marked with {term}`boundary marker`s only in RC1.

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| `aii_gap_junction_depths.py: error: no cell is labelled 'CBB6'; labels must match exactly, including case and spaces` | A label is not spelled as in RC1. | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md). |
| `aii_gap_junction_depths.py: error: both --pair classes must also be given with --partner` | A `--pair` class has no `--partner`. | Add it with `--partner`. |
| `KeyError: "['CBb3n'] not in index"` | A `--pair` class has no linked gap junction with any AII cell. | Choose a partner class from [Map a gap-junction coupling network](map-a-gap-junction-coupling-network.md). |
| `ModuleNotFoundError: No module named 'class_contacts'` (or another script) | A helper script is not in the folder. | Download all eight scripts in step 1. |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib. | Install it (step 1), or leave out `--figure`. |
| The numbers differ from this page | Annotators have traced and linked more since 2026-12-07, or a stale `rc1_GAC_Aii_<partner>_contacts.csv` was reused. | Delete the `_contacts.csv` files to measure afresh. |
