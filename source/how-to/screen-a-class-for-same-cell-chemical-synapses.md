---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/same_cell_contacts.py (same_cell_contacts: ChemHalves, ChemSame, GapSame, OtherSame per cell; per_class; draw)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (PRE, POST, GAP, cell_classes; matrix_links leaves same-cell links out of the matrices)"
  - "connectomes-docs:source/how-to/audit-same-cell-chemical-synapses-autapse-or-merged-cells.md (linked, not repeated)"
  - "connectomes-docs:source/how-to/use-self-gap-junctions-per-class-as-a-tracing-quality-check.md (the same screen for gap junctions)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks; StructureLinks with Source/ParentID eq Target/ParentID for cells 410, 476, 6169, 180 and 64939; checked 2026-12-07)"
  - "Papers:32332119.pdf (Sigulinsky et al. 2020, J Neurosci 40:4483-4511: AII cells 476, 514, 2610 and 3679 form gap junctions between sister branches; none confirmed in CBb6)"
  - "Van der Loos H, Glaser EM (1972). Autapses in neocortex cerebri: synapses between a pyramidal cell's axon and its own dendrites. Brain Res 48:355-360"
---

# Screen a class for same-cell chemical synapses

Count, for every cell class, how many of its chemical synapse halves are linked to a half on the same cell, and list
the cells to audit first. No account and no Viking.

A chemical synapse whose presynaptic and postsynaptic halves have the same parent cell is either an {term}`autapse`
or an annotation error: a half on the wrong cell, two cells traced as one, or a link between two different synapses.
An error moves a connection off the cells it belongs to, so the screen comes before a partner or connectivity
analysis. Deciding one link is the
[audit page](audit-same-cell-chemical-synapses-autapse-or-merged-cells.md)'s job; this page finds where to look. The
same screen for gap junctions is
[Use self gap junctions per class as a tracing-quality check](use-self-gap-junctions-per-class-as-a-tracing-quality-check.md).

## What to expect

Unlike a {term}`self gap junction`, which some classes form often (keyholes, {term}`sister branches`), an autapse is a
finding to confirm in any class (Van der Loos and Glaser 1972 described them in cortex). Expect the rate to be near
zero everywhere. So the screen is not "which class is above its expected rate" but:

1. **Which cells have any:** each one is a link to audit.
2. **Which class has noticeably more than the others:** a systematic tracing habit in that class, worth auditing
   first.
3. **Which "cells" are tiny:** a structure with a handful of halves that holds both halves of one synapse is a
   {term}`fragment` carrying both sides, almost always a placement error.

## 1. Count same-cell chemical halves per class

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests pandas
   ```

2. Download {download}`same_cell_contacts.py <../../media/scripts/same_cell_contacts.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run the script. It reads every structure and link of RC1 once (about half a minute), prints one row per class,
   and writes `rc1_same_cell_contacts.csv` (one row per cell):

   % check: run
   ```console
   python same_cell_contacts.py --out .
   ```

| Column | Means |
| --- | --- |
| `Cells` | Cells of the class with at least one chemical synapse half (presynaptic or postsynaptic). |
| `Halves` | Chemical synapse halves on those cells. |
| `Same-cell halves` | Halves in a chemical link whose other half is on the same cell. One link adds two. |
| `Pooled %` | `Same-cell halves` over `Halves`, all cells together. |
| `Cells with any` | Cells with at least one same-cell chemical link. |
| `Median cell %` | The median of the per-cell rates, over cells with 10 or more halves. |

A label carried by fewer than 15 cells is counted in `(other labels)`; `--min-cells 1` makes every label its own
class. The script reads no positions, so RC1's stale volume positions
({ref}`RC1 volume positions <rc1-volume-positions-stale>`) don't affect it.

## 2. Read the table

On 2026-12-07, a selection of RC1's rows:

| Class | Cells | Halves | Same-cell halves | Pooled % | Cells with any |
| --- | --- | --- | --- | --- | --- |
| `AC` | 5369 | 13133 | 32 | 0.24 | 16 |
| `GC` | 113 | 4039 | 8 | 0.20 | 4 |
| `CBb4` | 18 | 2643 | 4 | 0.15 | 1 |
| `GAC Aii` | 66 | 4696 | 6 | 0.13 | 3 |
| `CBb6` | 17 | 4376 | 2 | 0.05 | 1 |
| `CBb3n` | 47 | 7867 | 0 | 0.00 | 0 |
| `RodBC` | 114 | 3584 | 0 | 0.00 | 0 |

1. **Every class is below half a per cent**, and the median cell is 0 % in every class. A per-class rate is therefore
   not the number to read; `Cells with any` and the cells themselves are.
2. **No class stands out.** In RC1 nothing points to a class-wide habit. A class whose rate is several times the
   others', on more than one or two cells, would be audited first.
3. **The `AC` row is mostly fragments:** of its 16 cells with any, 13 have fewer than 10 halves (step 3), and so do all 8 in
   `(no label)`. Those are pieces holding both halves of one synapse, not amacrine cells synapsing onto themselves.

```{figure} ../_static/figures/same-cell-contacts/rc1_same_cell_contacts.png
:alt: Two dot plots, one above the other, one marker per RC1 cell, one column per cell class, each class with its own colour and marker shape. A solid bar marks each class's median and a dashed bar its pooled share. Top, chemical synapse halves linked to the same cell: almost every cell sits at zero. Bottom, gap junction halves linked to the same cell: CBb4w is highest, CBb4 and CBb5 intermediate, the other classes near zero. Numbers in the text version below.

Per-cell rate of same-cell links by class in RC1 (2026-12-07; cells with 10 or more halves). Top: chemical
synapses, near zero everywhere. Bottom: gap junctions, for comparison, where keyhole-forming classes are high. Made
by `same_cell_contacts.py --figure`.
```

Text version: Two dot plots, one above the other, one marker per RC1 cell with at least 10 halves of that kind, one column per label, each label with its own colour and marker: CBb4w blue circles, CBb4 orange squares, CBb5 green triangles, CBb3n pink diamonds, CBb3 sky-blue downward triangles, GAC Aii vermilion plus signs, CBb6 black crosses. The number of cells is under each label. A solid black bar marks the median of the cells, a dashed bar the pooled share. Top, chemical synapse halves linked to the same cell, 0 to 6 per cent: every cell sits at 0 except one CBb4 cell at 5.5 per cent, three GAC Aii cells between 0.5 and 1 per cent and one CBb6 cell at 0.5 per cent; every median is 0. Bottom, gap junction halves linked to the same cell, 0 to 35 per cent: CBb4w cells mostly between 3 and 27 per cent, with 3 of 15 at 0 with median 15; CBb4 and CBb5 medians near 6 and 7 with cells up to 34 per cent; CBb3n, CBb3, GAC Aii and CBb6 medians 0, with a minority of cells between 1 and 13 per cent.

## 3. List the cells to audit

Start `python` in the folder and paste. It prints, per class, how many cells have a same-cell chemical link and how
many of those are small (fewer than 10 halves), then the cells of one class (change `"GAC Aii"`):

% check: run
```python
import pandas as pd

cells = pd.read_csv("rc1_same_cell_contacts.csv")
hits = cells[cells["ChemSame"] > 0]
print(hits.groupby("Class").agg(Cells=("Cell", "size"), Small=("ChemHalves", lambda h: int((h < 10).sum())))
      .sort_values("Cells", ascending=False).to_string())
print(hits[hits["Class"] == "GAC Aii"][["Cell", "ChemHalves", "ChemSame", "GapSame", "OtherSame"]]
      .to_string(index=False))
```

- **`ChemSame`**: same-cell chemical halves (2 per link).
- **`GapSame`**: self gap junction halves on the same cell. A cell with both, near the same sections, is the "several
  same-cell links near one place" row of the audit page's {ref}`table <same-cell-synapse-patterns>`:
  check it for two cells traced as one.
- **`OtherSame`**: same-cell links between two halves that are not a presynaptic and a postsynaptic one (for
  example two postsynaptic halves); one half has the wrong type.

Then list each cell's links and sections with the script in step 1 of the
[audit page](audit-same-cell-chemical-synapses-autapse-or-merged-cells.md) (put the cell numbers in `cells`), and
decide each one there.

## RC1 examples

- **AII cells 410, 476 and 6169** (`GAC Aii`): each has one **Conventional** half linked to a **Postsynapse** on
  itself (410 on sections 195 to 197, 476 on 267 and 268, 6169 on 156 and 157). Cell 476 also has self gap
  junctions on sections 265 to 267 and 287 to 289; sister-branch gap junctions on 476 are reported by Sigulinsky et
  al. (2020), so the gap junctions may be real, but a chemical link at the same place is worth a look for a branch
  of a neighbour. Press **F12** in Viking and enter `1432499`.

  % check: odata Locations(1432499)?$select=ID,ParentID,Z
  ```json
  {"ID": 1432499, "ParentID": 169284, "Z": 267}
  ```

- **Cell 64939** (`CBb4`): two same-cell links close together; it is worked through on the
  [audit page](audit-same-cell-chemical-synapses-autapse-or-merged-cells.md).
- **Cell 180** (`CBb6`): a **BC Conventional Synapse** half on sections 240 to 242 linked to a **Postsynapse** on
  sections 242 to 244, and a self gap junction on sections 280 and 281, in a class the papers report no confirmed
  self gap junctions for.

The labels are RC1's ([Which labels to trust](../explanation/which-labels-to-trust.md)); they are examples, not a
rule for your volume. These were the data on 2026-12-07; someone may have changed them since.

## Reporting the rate

A same-cell rate is a {term}`zero-inflated share`: most cells have none. Give the number of cells with any beside any
rate, never a median alone; see [Summarise a share when most cells have none](summarise-a-share-when-most-cells-have-none.md).
Before an analysis counts a same-cell link as an autapse, it needs the audit.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'connectivity_matrix'` (or `'partner_classes'`, `'compare_cell_class'`) | A helper script is not in the folder | Download all four scripts in step 1 into the folder you run in. |
| `FileNotFoundError: [Errno 2] No such file or directory: 'rc1_same_cell_contacts.csv'` | Step 1 ran in another folder | Start `python` in the folder where step 1 wrote the file. |
| No row for a class you expected | Fewer than 15 cells carry the label | Run `python same_cell_contacts.py --min-cells 1 --out .` |
| A connectivity matrix shows no self connection although this page lists one | The matrix leaves same-cell links out | Expected: `connectivity_matrix.py` drops them; this page counts them. |
| `requests.exceptions.ConnectionError` | No network, or the RC1 service is down | Try the [OData address](https://websvc.codepharm.net/RC1/OData/Scale()) in a browser. |
