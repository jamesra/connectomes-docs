---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/compare_cell_class.py (doubtful: a label holding '?' is never a class; compare_class, class_cells: exact label match; main writes rc1_<label>_compare.csv)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (cell_classes: a doubtful label is '(no label)'; matrix_links takes fetch)"
  - "connectomes-docs:media/scripts/class_pair_tests.py (output_shares: shares of outputs onto labelled cells; test_pairs)"
  - "connectomes-docs:media/scripts/matrix_square_ci.py (row_counts, row_table: mean share with a bootstrap interval over cells)"
  - "connectomes-docs:media/scripts/odata_snapshot.py (Snapshot: record once, replay offline; get_all has the signature of compare_cell_class.get_all)"
  - "connectomes-docs:source/how-to/record-a-cells-class-when-the-soma-is-outside-the-volume-or-the-class-is-uncertain.md (how doubt is written; what each analysis does with it; linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures of type 1 with contains(Label,'?'); cells labelled GAC Aii and GAC Aii? with Locations, child structures and NetworkLinks; snapshot of all Structures, StructureLinks and StructureTypes taken 2026-12-07 15:54 UTC)"
---

# Check how a result moves when doubtful cells are counted

Run an analysis twice, once with the doubt-marked cells left unlabelled (what every script on this site does) and
once with each counted in the class its label names, and see whether the result changes: a {term}`sensitivity check`. The example is RC1: one
class's per-cell numbers, one square of the synapse matrix, and the class-pair tests. No account and no Viking.

Every script on this site treats a {term}`label` holding a `?` (`GC?`, `GAC Aii?`) as no class: such a cell counts as
unlabelled ([Record a cell's class when the class is uncertain](record-a-cells-class-when-the-soma-is-outside-the-volume-or-the-class-is-uncertain.md),
step 4). That is the safe default, but it is a choice too. If the doubtful cells really belong to their class and
differ from the firm cells (more fragments, more cells cut by the volume edge), leaving them out shifts the class's
numbers. A result that holds both ways doesn't depend on that choice; one that doesn't hold both ways must be
reported with both numbers.

## 1. Set up

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`class_pair_tests.py <../../media/scripts/class_pair_tests.py>`,
   {download}`matrix_square_ci.py <../../media/scripts/matrix_square_ci.py>` and
   {download}`odata_snapshot.py <../../media/scripts/odata_snapshot.py>` into the folder.

## 2. List the doubtful cells and the class each names

Start `python` in the folder and paste. The stated class is the label without its `?`; a bare `?` names no class and
stays unlabelled in both runs:

% check: run
```python
import pandas as pd
from compare_cell_class import compare_class, doubtful, get_all

doubtful_cells = pd.DataFrame(get_all("Structures", {"$filter": "TypeID eq 1 and contains(Label,'?')",
                                                     "$select": "ID,Label"}))
doubtful_cells["Stated class"] = doubtful_cells["Label"].str.replace("?", "", regex=False).str.strip()
print(doubtful_cells.groupby(["Label", "Stated class"]).size().rename("Cells").sort_values(ascending=False))
```

On 2026-12-07 RC1 had 43: `GC?` 18, `GAC Aii?` 7, `AC?` 5, `CBa?` 4, `uG?` 3, `?` 2, `GC DS?` 2, `BC?` 1 and
`yAC SAC?` 1. A stated class can be one with too few cells for a matrix row of its own (`GC DS`); in the second run
those cells then join `(other labels)`, not `(no label)`.

## 3. A class's per-cell numbers

For a script that takes `--label`, run the firm class and the doubtful label and put the cells together. The
Python functions keep both in one session (the command line works too: `--label "GAC Aii?"` writes
`rc1_GAC_Aii-_compare.csv`). In the same session, paste:

% check: run
```python
firm, doubt = compare_class("GAC Aii"), compare_class("GAC Aii?")
measures = ["Locations", "Gap Junction", "Postsynapse", "Linked %"]
print(pd.DataFrame({"Firm cells": firm[measures].median(), "Doubtful cells": doubt[measures].median(),
                    "Both": pd.concat([firm, doubt])[measures].median()}).round(1))
```

Medians per cell on 2026-12-07 (74 firm and 7 doubtful AII amacrine cells):

| Measure | Firm cells | Doubtful cells | Both |
| --- | --- | --- | --- |
| Locations | 354 | 21 | 222 |
| Gap junctions | 5.5 | 2 | 3 |
| Postsynaptic sites | 10 | 1 | 6 |
| Linked % | 54 | 80 | 55.5 |

The doubtful AII cells are small pieces: a median of 21 locations against 354. Counted in, they pull every count per
cell down by a third or more, while a share per site (`Linked %`) barely moves. So a count per cell is not robust to
this choice; a rate is. If you need the counts, keep both groups apart, or compare only cells traced to a similar
extent ([Match cells on tracing extent](match-cells-on-tracing-extent-before-comparing-rates-between-classes.md)).
Whether small doubtful cells are fragments of other cells is on
[Check whether unlabelled partners are fragments](check-whether-unlabelled-partners-are-fragments.md).

## 4. The matrix and the class-pair tests

Both runs must read the same rows, or edits made between them mix with the effect you measure. Save one
[snapshot](make-an-analysis-reproducible.md) and build both runs from it.

1. In the terminal (about 3 minutes; it reads every structure and link in RC1):

   % check: skip takes about 3 minutes to read all of RC1; run by hand on 2026-12-07
   ```console
   python odata_snapshot.py save --out rc1-snapshot
   ```

2. In a new `python` session in the folder, paste. `as_stated` hands `matrix_links` the snapshot's rows with each
   doubtful label replaced by its stated class, so `GAC Aii?` becomes `GAC Aii`; nothing else changes:

   % check: skip needs the snapshot from step 1
   ```python
   import pandas as pd
   from class_pair_tests import output_shares, test_pairs
   from compare_cell_class import doubtful
   from connectivity_matrix import matrix_links
   from matrix_square_ci import row_counts, row_table
   from odata_snapshot import Snapshot

   snapshot = Snapshot("rc1-snapshot")

   def as_stated(path, params=None):
       """The snapshot's rows, with each doubtful label read as the class it names."""
       rows = snapshot.get_all(path, params)
       if path == "Structures":
           for row in rows:
               if doubtful(row["Label"]):  # a bare '?' becomes no label
                   row["Label"] = row["Label"].replace("?", "").strip()
       return rows

   runs = {"Unlabelled": snapshot.get_all, "As stated": as_stated}
   links = {name: matrix_links(15, fetch)[0] for name, fetch in runs.items()}
   ```

### One square

Take one square and its 95 % interval over cells ([Put a confidence interval on one connectivity-matrix
square](put-a-confidence-interval-on-one-connectivity-matrix-square.md)) both ways:

% check: skip needs the snapshot from step 1
```python
columns = ["CellsWithAny", "Links", "Mean_pct", "MeanLow_pct", "MeanHigh_pct"]
for pre, post in (("RodBC", "GAC Aii"), ("CBb6", "GC")):
    for name, l in links.items():
        print(pre, "->", post, name, row_table(row_counts(l, pre)).loc[post, columns].to_dict())
```

From the 2026-12-07 snapshot (mean share of each presynaptic cell's labelled outputs, with its 95 % interval):

| Square | Doubtful cells unlabelled | Doubtful cells as stated |
| --- | --- | --- |
| `RodBC` → `GAC Aii` | 75.9 % (71.1 to 80.4), 915 synapses | 76.1 % (71.3 to 80.6), 920 synapses |
| `CBb6` → `GC` | 24.6 % (14.7 to 35.6), 96 synapses | 29.8 % (19.0 to 40.6), 154 synapses |

The rod bipolar square is robust: 5 synapses move, and the share moves 0.2 points inside an interval 9 points wide.
The `CBb6` → `GC` square gains 58 synapses, because 18 `GC?` cells become ganglion cells. Its share rises 5 points.
That is still inside both intervals, so the estimate holds, but it shows that much of `CBb6`'s output onto ganglion
cells goes to cells whose class is not settled.

### Every square

In the same session:

% check: skip needs the snapshot from step 1
```python
tables = {name: test_pairs(*output_shares(l)) for name, l in links.items()}
both = tables["Unlabelled"].merge(tables["As stated"], on=["PreClass", "PostClass"],
                                  suffixes=(" unlabelled", " as stated"))
print({name: int(t["Discovery"].sum()) for name, t in tables.items()})
changed = both[both["Discovery unlabelled"] != both["Discovery as stated"]]
print(changed[["PreClass", "PostClass", "Share_pct unlabelled", "Share_pct as stated",
               "q unlabelled", "q as stated"]].to_string(index=False))
```

From the 2026-12-07 snapshot, 280 squares were tested both ways and each run found 53 discoveries (q < 0.05,
[Test many class pairs at once](test-many-class-pairs-at-once.md)). 51 were discoveries both ways, none changed
direction, and 4 crossed the line:

| Square | Share, unlabelled | Share, as stated | q, unlabelled | q, as stated |
| --- | --- | --- | --- | --- |
| `AC` → `GAC` | 0.7 % | 1.2 % | 0.019 | 0.064 |
| `CBb5` → `yAC` | 16.7 % | 18.4 % | 0.055 | 0.023 |
| `CBb6` → `GC` | 24.6 % | 29.8 % | 0.098 | 0.025 |
| `CBb6` → `yAC` | 19.2 % | 17.9 % | 0.047 | 0.079 |

`CBb6` → `yAC` changed though no `CBb6` or `yAC` cell was doubtful. A share counts only outputs onto labelled cells,
so when 58 of `CBb6`'s synapses onto `GC?` cells became synapses onto `GC`, every other share in the row got a larger
denominator. Assigning doubtful cells moves a whole row, not only the doubtful cells' own squares.

## 5. Decide whether the result is robust

| Check | Robust | Not robust: report both |
| --- | --- | --- |
| Direction | Same sign both ways | The difference changes sign |
| Size | Each run's estimate lies inside the other's 95 % interval | It moves outside |
| Decision | Same side of your threshold (p, q) both ways | It crosses the threshold, as the 4 squares above |
| Which cells | The doubtful cells look like the class (similar extent) | They are mostly fragments or edge cells (step 3) |

Doubtful cells left unlabelled stays the main result; write the second run as a sensitivity check in your methods,
with the number of doubtful cells per class and the snapshot date: "assigning the 43 doubt-marked cells to their
stated classes left 51 of 53 discoveries unchanged; 2 were lost and 2 gained, all with q between 0.019 and 0.098".
A result that depends on a few doubtful cells is a reason to settle those cells
([Settle a doubtful cell and relabel it](settle-a-doubtful-cell-and-relabel-it.md)), not to choose the run you
prefer.

RC1's labels and links change as annotators work; these were the data on 2026-12-07. Neither run reads positions,
so RC1's stale volume positions ({ref}`RC1 volume positions <rc1-volume-positions-stale>`) don't affect it.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| `FileExistsError: rc1-snapshot\manifest.json exists; record each snapshot into a new folder` | A snapshot is already in that folder. | Use it as it is, or save into a new folder name. |
| `KeyError: query not in snapshot rc1-snapshot: ...` | The code asked for rows the snapshot didn't save. | Use only the matrix functions in step 4 with this snapshot; other analyses need their own snapshot ([Make an analysis reproducible](make-an-analysis-reproducible.md)). |
| `ModuleNotFoundError: No module named 'odata_snapshot'` | A helper script is not in the folder. | Download all six scripts in step 1. |
