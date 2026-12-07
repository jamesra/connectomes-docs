---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/match_cell.py
  - connectomes-docs:media/scripts/stratification.py
  - connectomes-docs:media/scripts/morphometrics.py (measure_cell, field in an IPL depth range)
  - connectomes-docs:media/scripts/partner_classes.py (partner_links)
  - connectomes-docs:media/scripts/ipl_depth.py
  - connectomes-docs:media/scripts/label_evidence.py
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Structure.sql (Label, Notes, Tags)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures(7446) Label, Notes, Tags; every cell labelled CBb3, CBb4, CBb5 and CBb6: Locations, LocationLinks, NetworkLinks; 2026-12-06)"
---

# Match an unlabelled cell to a class

Compare one RC1 cell that has no class, or only a broad one, with the cells of the classes it could belong to: where
it stratifies, how wide its field is, and which classes it connects to. The result is evidence for a hypothesis, not
a label. No account and no Viking.

Most RC1 cells have no label or a broad one (`CB`, `CBb`, `AC`, `GC`);
[Which labels to trust](../explanation/which-labels-to-trust.md) shows how many. A cell traced well enough can often
be placed in a narrow class from what is already in the database. The script lines the cell up against each
candidate class, measure by measure, and leaves the decision to you.

## Choose the candidates

The candidates are the narrow classes of the cell's broad family. For a cell labelled `CBb` (ON cone bipolar cell)
they are the `CBb` classes; for `CBa`, the `CBa` classes; for `AC` or `GC` the list is long, so narrow it first by
stratification ([Measure a cell's stratification profile](measure-a-cells-stratification-profile.md)). The labels in
use, with their counts, are under "Find cells" in [Query annotations with OData](query-annotations-with-odata.md).

Read the cell's own record first: annotators often leave their guess in the notes or tags. Cell 7446, the example
below, is labelled `CBb`, carries the tag `CBb3/4`, and its notes say it was once labelled `CBb5i`:
[`Structures(7446)?$select=ID,Label,Notes,Tags`](https://websvc.codepharm.net/RC1/OData/Structures(7446)?$select=ID,Label,Notes,Tags).

## Compare the cell with the candidates

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`match_cell.py <../../media/scripts/match_cell.py>`,
   {download}`stratification.py <../../media/scripts/stratification.py>`,
   {download}`morphometrics.py <../../media/scripts/morphometrics.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`cable_distance.py <../../media/scripts/cable_distance.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.
3. Compare cell 7446 with four ON cone bipolar classes:

   % check: run
   ```console
   python match_cell.py --cell 7446 --candidate CBb3 --candidate CBb4 --candidate CBb5 --candidate CBb6 --out .
   ```

   It measures every cell of every candidate class (a few minutes), then prints two tables and writes them to
   `rc1_cell7446_match.csv` and `rc1_cell7446_match_partners.csv`.

## Read the evidence

The first table has one row per candidate class. Each measure gives the class's median with its 10th to 90th
percentile range, and the cell's rank among the class's cells (0 = below every cell, 0.5 = in the middle, 1 = above
every cell):

| Column | Measures |
|---|---|
| `ProfileOverlap` | How much of the cell's stratification profile coincides with the class's mean profile, 0 to 1 ([Measure a cell's stratification profile](measure-a-cells-stratification-profile.md)). |
| `Centroid`, `P10`, `P90` | The cell's mean IPL depth of cable, and the depths that bound its middle 80 %. |
| `IPLField_um` | Diameter of the cell's field in the IPL, seen en face (for a bipolar cell, its axon terminal), as in [Measure morphometrics across a class](measure-morphometrics-across-a-class.md). |
| `Within` | On how many of those measures the cell lies inside the class's 10th to 90th percentile range. |

Only class cells with at least 50 µm of cable in the IPL are compared; the script prints how many that leaves.

The second table lists the cell's linked partners by contact type, direction and partner label, as a share of its
links to labelled cells, next to the share each class gives the same partners. Partners with no label, the label
`NULL` or a doubtful label (`GC?`) are left out, and so are links from a cell to itself.

On 2026-12-06 cell 7446 stratified between CBb3 and CBb4: its centroid lay above every CBb3 cell's and inside the CBb4
range, its profile overlapped CBb4's mean most, and it fell inside CBb4's range on every measure. Most of its links
to labelled cells were gap junctions with cells labelled `CBb3` and `CBb3n`. That agrees with the annotator's tag
`CBb3/4` and does not settle it.

## Why the result stays a hypothesis

- **The classes are labels too.** Each candidate class is the set of cells annotators gave that label, and RC1's
  narrow bipolar classes were revised as a group ([Which labels to trust](../explanation/which-labels-to-trust.md)).
  A cell matching a class matches the current labels, not a defined type.
- **Partner labels are hypotheses.** A gap junction with a `CBb3` cell is evidence only as far as that cell's label
  is. Prefer partners whose classes are well established and fully traced.
- **Size measures depend on tracing.** A field or cable smaller than the class's may be a cell traced only in part.
  Check `IPLCable_um` and how far the cell was traced
  ([Compare the cells of one class](../tutorials/compare-cells-of-one-class.md)) before reading a low rank as a
  difference.
- **Classes that share a depth need other evidence.** CBb3 and CBb4 overlap heavily in depth; neighbouring classes
  are often told apart by partners, molecular signature ([View molecular channels](view-molecular-channels.md)) or
  the criteria in the lab's papers ([Cite the data and tools](../reference/cite-the-data-and-tools.md)).
- **Don't feed the result back into a class comparison.** A cell placed in a class because it resembles the class
  makes the class look more uniform. Keep matched cells out of tests between classes, or report them separately.

## Record the hypothesis

1. In your own table, keep the database label and add your hypothesis in a separate column, with the date, the
   candidates and the measures that decided it.
2. Report it to the lab with the cell's ID and the evidence. Annotators with edit rights set labels and notes in
   Viking ([Label, tag and note a structure](label-tag-and-note-a-structure.md)); a `?` in a label marks doubt.
3. When you publish, say which cells were classified by you rather than by the annotators, and how
   ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'morphometrics'` (or another helper) | A shared script is not in the folder | Download all nine scripts into one folder (step 2) |
| `match_cell.py: error: no cell is labelled 'CBB4'; labels must match exactly, including case and spaces` | The candidate is not spelled as in RC1 | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md) |
| `match_cell.py: error: cell <ID> has no linked locations; use the cell's ID` | The ID is a synapse or another child structure, or the cell has no links | Use the cell's ID (a child's `ParentID`) |
| `under 50 um of cable in the IPL: too little to compare its stratification` | The cell is traced mostly outside the IPL, or is a fragment | Compare by partners only, or trace more of it first |
| The partner table is empty | None of the cell's contacts links to a labelled cell | Partners can't help for this cell; see the linked share in [Find the partner classes of a cell class](find-the-partner-classes-of-a-cell-class.md) |
| `<label>: 0 of <n> cells with 50 um or more in the IPL`, and no row for that class | No cell of the class has enough cable in the IPL | Compare by partners only, or leave the class out |
