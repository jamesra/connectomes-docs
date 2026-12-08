---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links: SelfLinked, a gap junction linked to a gap junction on its own cell; coverage: Self gap junctions column, left out of Gap junctions Contacts)"
  - "connectomes-docs:media/scripts/gap_junction_network.py (cell_table: SelfGJ per cell)"
  - "connectomes-docs:media/scripts/same_cell_contacts.py (draw: the figure, bottom panel per-cell GapSame %)"
  - "connectomes-docs:source/how-to/audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md (linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks; Structures(171) Label RodBC, Notes mark a keyhole at section 286, self gap junction 94458/94459 at section 293; Structures(172) Label CBa2, Notes doubt its lowest branch, self gap junction 84543/173752 at section 179; checked 2026-12-07)"
  - "Papers:24016532.pdf (Marc et al. 2013, Prog Retin Eye Res 37:141-162, section 3.11.4 and Fig. 18D: keyholes are formed by certain cone bipolar cells, e.g. a CBb4w terminal; AII amacrine cells never form them)"
  - "Papers:32332119.pdf (Sigulinsky et al. 2020, J Neurosci 40:4483-4511: self gap junctions frequent in CBb4 and CBb4w, rare in other ON cone bipolar classes, none confirmed in CBb6; AII cells 476, 514, 2610 and 3679 form gap junctions between sister branches; rod bipolar cells never seen to form gap junctions in the IPL, 104 cells)"
---

# Use self gap junctions per class as a tracing-quality check

Count, for every cell class, how many of its gap junction halves are linked to a gap junction on the same cell, and
use classes that should have few or none to find cells whose tracing needs a look. No account and no Viking.

A {term}`self gap junction` is real in some classes: a {term}`keyhole` on a cone bipolar terminal, or a junction
between {term}`sister branches`. In a class that forms neither, the same record usually means a tracing error: two
cells traced as one, a trace that jumped into a neighbour, or a half on the wrong parent. Those errors also move
synapses and partners onto the wrong cell, so a class's self gap junction rate is a cheap first screen before a
partner or coupling analysis. Deciding one cell is the
[audit page](audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md)'s job; this page finds the cells to
audit.

## What to expect per class

What a class should show comes from the volume's own papers. For RC1 (rabbit retina), as an example:

| Class (RC1 label) | Expected self gap junctions | Source |
| --- | --- | --- |
| ON cone bipolar `CBb4`, `CBb4w` | Frequent: keyholes and sister branches | Marc et al. (2013), Fig. 18D (a `CBb4w` keyhole); Sigulinsky et al. (2020) |
| Other ON cone bipolar (`CBb3`, `CBb3n`, `CBb5`) | Rare | Sigulinsky et al. (2020) |
| `CBb6` | None confirmed; a few candidate sites | Sigulinsky et al. (2020) |
| AII amacrine (`GAC Aii`) | No keyholes; a few between sister branches | Marc et al. (2013): AII cells never form keyholes. Sigulinsky et al. (2020): sister-branch junctions on AII cells 476, 514, 2610 and 3679 |
| Rod bipolar (`RodBC`) | None: no gap junctions in the IPL at all | Sigulinsky et al. (2020), 104 cells |

So a self gap junction on an AII cell can be sister branches but never a keyhole, and one on a rod bipolar cell is
unexpected either way. Other species and volumes differ; use the papers for your volume and treat this table as an
example.

## 1. Count self gap junctions per class

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests pandas
   ```

2. Download {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Start `python` in the folder and paste. It reads every structure and link of RC1 once (about half a minute) and
   prints one row per class with gap junctions:

   % check: run
   ```python
   import pandas as pd
   from connectivity_matrix import GAP, matrix_links

   links, children = matrix_links(min_cells=15)
   gaps = children[children["Type"] == GAP]
   per_cell = gaps.groupby(["Class", "Cell"])["SelfLinked"].agg(Halves="size", Self="sum").reset_index()
   per_cell["Self %"] = 100 * per_cell["Self"] / per_cell["Halves"]

   rows = []
   for cls, c in per_cell.groupby("Class"):
       enough = c[c["Halves"] >= 10]
       rows.append({"Class": cls, "Cells": len(c), "Halves": c["Halves"].sum(), "Self halves": c["Self"].sum(),
                    "Pooled %": round(100 * c["Self"].sum() / c["Halves"].sum(), 1),
                    "Cells with any": (c["Self"] > 0).sum(), "Cells with 10+ halves": len(enough),
                    "Median cell %": round(enough["Self %"].median(), 1) if len(enough) else None})
   table = pd.DataFrame(rows).set_index("Class").sort_values("Pooled %", ascending=False)
   print(table.to_string())
   ```

| Column | Means |
| --- | --- |
| `Cells` | Cells of the class with at least one gap junction half. |
| `Halves` | Gap junction halves on those cells, self-linked ones included. |
| `Self halves` | Halves linked to a gap junction on the same cell. One self link adds two. This is the `Self gap junctions` column of the connectivity matrix's coverage table and `SelfGJ` in `gap_junction_network.py`. |
| `Pooled %` | `Self halves` over `Halves`, all cells together. |
| `Cells with any` | Cells with at least one self link. |
| `Median cell %` | The median of the per-cell rates, over cells with 10 or more halves. |

The rate counts only linked self gap junctions. A self contact drawn as two unlinked halves looks like two unlinked
gap junctions, so read the rate beside the class's `Gap junctions Linked %` in
[Build a connectivity matrix](../tutorials/build-a-connectivity-matrix.md). The check reads no positions, so RC1's
stale volume positions ({ref}`RC1 volume positions <rc1-volume-positions-stale>`) don't affect it.

## 2. Read the table against the expectation

On 2026-12-07, a selection of RC1's rows:

| Class | Cells | Halves | Self halves | Pooled % | Cells with any | Median cell % (10+ halves) |
| --- | --- | --- | --- | --- | --- | --- |
| `CBb4w` | 20 | 658 | 90 | 13.7 | 15 | 15.4 |
| `CBb4` | 18 | 706 | 66 | 9.3 | 11 | 5.9 |
| `CBb5` | 25 | 610 | 56 | 9.2 | 13 | 6.7 |
| `CBb3n` | 47 | 1739 | 42 | 2.4 | 15 | 0.0 |
| `GAC Aii` | 55 | 2070 | 20 | 1.0 | 8 | 0.0 |
| `CBa2` | 7 | 15 | 2 | 13.3 | 1 | – |
| `RodBC` | 4 | 5 | 2 | 40.0 | 1 | – |

1. **Classes that should have them:** `CBb4w` and `CBb4` are high, as expected; in `CBb4w` most cells have at least
   one. `CBb5` is about as high as `CBb4`, which the papers call rare in other ON classes: worth an audit of a few
   `CBb5` cells, not a conclusion.
2. **Classes that should have few:** `GAC Aii` is low, 1 %, spread over 8 cells with one or two self links each.
   That fits sister branches; each one still needs a look, because a keyhole is ruled out.
3. **Classes that should have none:** any self link is a cell to audit, however low the rate. In RC1 that is
   rod bipolar cell 171 (one self link at section 293).
4. **Small counts:** `RodBC` at 40 % and `CBa2` at 13 % are each one link on one cell. Read `Self halves` and
   `Cells with any` before the rate; a rate on a handful of halves says nothing about the class. Whether to report a
   pooled rate or a median of cells is on
   [Report a pooled share or a median of cells](choose-a-pooled-share-or-a-median-of-cells.md).

A high rate in a class that should have none suggests a systematic tracing problem in that class, such as cells
merged with neighbours where their branches cross, or halves linked to the wrong partner half. Audit two
or three cells first; if they share the error, check the rest before using the class in any partner analysis.

## 3. List the cells to audit

In the same `python` session, list every cell of one class with a self link (change `"RodBC"`):

% check: run
```python
print(per_cell[(per_cell["Class"] == "RodBC") & (per_cell["Self"] > 0)].to_string(index=False))
print(gaps[(gaps["Class"] == "RodBC") & gaps["SelfLinked"]].index.tolist())  # the self-linked halves
```

The second line gives the structure numbers of the halves. Run the audit for each cell:
[Audit a cell's self gap junctions: keyhole or annotation error](audit-a-cells-self-gap-junctions-keyhole-or-annotation-error.md).
Write down what you find in the cell's notes there, so the next check sees it.

## RC1 examples

- **Rod bipolar cell 171** (`RodBC`): one self link, 94458 with 94459, both on section 293. The cell's notes mark a
  keyhole at section 286. Rod bipolar cells were never seen to form gap junctions in the IPL (Sigulinsky et al.
  2020), so either the note and the link are wrong, or this is a rare case worth recording. The audit decides.
  Press **F12** in Viking and enter `1057930`.

  % check: odata Locations(1057930)?$select=ID,ParentID,Z
  ```json
  {"ID": 1057930, "ParentID": 94458, "Z": 293}
  ```

- **Cell 172** (`CBa2`): one self link, 84543 with 173752, on section 179. Its notes say its lowest branch may
  belong to another bipolar cell. A self link where a tracer already doubted the branch points to two cells traced
  as one.

The labels are RC1's ([Which labels to trust](../explanation/which-labels-to-trust.md)). These were the data on
2026-12-07; someone may have changed them since.

```{figure} ../_static/figures/same-cell-contacts/rc1_same_cell_contacts.png
:alt: Two dot plots, one above the other, one marker per RC1 cell, one column per cell class, each class with its own colour and marker shape. A solid bar marks each class's median and a dashed bar its pooled share. Top, chemical synapse halves linked to the same cell: almost every cell sits at zero. Bottom, gap junction halves linked to the same cell: CBb4w is highest, CBb4 and CBb5 intermediate, the other classes near zero. Numbers in the text version below.

Per-cell self gap junction rate by class in RC1: the bottom panel (2026-12-07; cells with 10 or more gap junction
halves). The keyhole-forming classes `CBb4w` and `CBb4` are high, `CBb5` about as high as `CBb4`, and `GAC Aii`
and `CBb6` mostly at 0 with a few cells above. The top panel is the same screen for chemical synapses
([Screen a class for same-cell chemical synapses](screen-a-class-for-same-cell-chemical-synapses.md)). Made by
`same_cell_contacts.py --figure`.
```

Text version: Two dot plots, one above the other, one marker per RC1 cell with at least 10 halves of that kind, one column per label, each label with its own colour and marker: CBb4w blue circles, CBb4 orange squares, CBb5 green triangles, CBb3n pink diamonds, CBb3 sky-blue downward triangles, GAC Aii vermilion plus signs, CBb6 black crosses. The number of cells is under each label. A solid black bar marks the median of the cells, a dashed bar the pooled share. Top, chemical synapse halves linked to the same cell, 0 to 6 per cent: every cell sits at 0 except one CBb4 cell at 5.5 per cent, three GAC Aii cells between 0.5 and 1 per cent and one CBb6 cell at 0.5 per cent; every median is 0. Bottom, gap junction halves linked to the same cell, 0 to 35 per cent: CBb4w cells mostly between 3 and 27 per cent, with 3 of 15 at 0 with median 15; CBb4 and CBb5 medians near 6 and 7 with cells up to 34 per cent; CBb3n, CBb3, GAC Aii and CBb6 medians 0, with a minority of cells between 1 and 13 per cent.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'compare_cell_class'` (or `'partner_classes'`) | A helper script is not in the folder | Download all three scripts in step 2 into the folder you start `python` in. |
| No row for a class you expected | Fewer than 15 cells carry the label, so it is in `(other labels)` | Use `matrix_links(min_cells=1)`: every label is then its own class. |
| A class has many gap junctions but `Self halves` is 0 | Self contacts drawn but not linked, or none in the class | Compare with the class's `Gap junctions Linked %`; a low linked share hides self links too. |
| `requests.exceptions.ConnectionError` | No network, or the RC1 service is down | Try the [OData address](https://websvc.codepharm.net/RC1/OData/Scale()) in a browser. |
