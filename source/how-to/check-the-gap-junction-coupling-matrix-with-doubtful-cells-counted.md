---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/gap_junction_pair_tests.py (coupling_shares: each gap-junction link counted from both cells, partners with no label or a rare one left out; both_directions)"
  - "connectomes-docs:media/scripts/class_pair_tests.py (test_pairs: permutation test per square, Benjamini-Hochberg q; MIN_LINKS 5, MIN_ROW_CELLS 5, SEED 1)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links takes fetch; cell_classes: a doubtful label is '(no label)'; self gap junctions never in links)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (doubtful: a label holding '?' is never a class)"
  - "connectomes-docs:media/scripts/odata_snapshot.py (save; Snapshot.get_all has the signature of compare_cell_class.get_all)"
  - "connectomes-docs:source/how-to/check-how-a-result-moves-when-doubtful-cells-are-counted.md (the sensitivity check and the robustness table; linked, not repeated)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (snapshot of all Structures, StructureLinks and StructureTypes taken 2026-12-07 16:32 UTC; 43 cells with a '?' label, 17 of 3790 gap-junction links touching one)"
---

# Check the gap-junction coupling matrix with doubtful cells counted

Run the [gap-junction coupling matrix tests](test-the-gap-junction-coupling-matrix.md) twice from one saved
snapshot, once with doubt-marked cells left unlabelled and once with each counted in the class its {term}`label`
names, and see whether any discovery changes. The example is RC1. No account and no Viking; it takes about two
minutes, most of it saving the snapshot.

This is the {term}`sensitivity check` of
[Check how a result moves when doubtful cells are counted](check-how-a-result-moves-when-doubtful-cells-are-counted.md)
applied to gap junctions. Read that page first: why doubtful cells are left out by default, and the table that
decides whether a result is robust, are there and not repeated here. This page covers what is different for the
coupling matrix.

## What is different for gap junctions

- **A doubtful cell matters only through its links.** The coupling test counts a gap junction only when it is
  linked to one on another cell, and only partners with a class count. A doubtful cell with no linked gap junction
  changes nothing in either run.
- **It can move a share in two ways.** As a partner, its links join the shares of the cells it is coupled to. As a
  sample, it joins its stated class's row, but only if it has at least 5 linked gap junctions onto labelled cells
  (`--min-links`). Doubtful cells are often small pieces, so most never become samples.
- **Each link counts for both cells**, so one doubtful AII cell (`GAC Aii?`) coupled to a `CBb6` cell moves a
  share in the `CBb6` row and, as a sample, in the `GAC Aii` row.

## 1. Set up and save one snapshot

Both runs must read the same rows, or edits made between them mix with the effect you measure.

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`gap_junction_pair_tests.py <../../media/scripts/gap_junction_pair_tests.py>`,
   {download}`class_pair_tests.py <../../media/scripts/class_pair_tests.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`odata_snapshot.py <../../media/scripts/odata_snapshot.py>` into the folder.
3. Save the snapshot (about a minute; it reads every structure and link in RC1):

   % check: run
   ```console
   python odata_snapshot.py save --out rc1-snapshot
   ```

## 2. Test the matrix both ways

Start `python` in the folder and paste. `as_stated` hands `matrix_links` the snapshot's rows with each doubtful label
replaced by its stated class (`GAC Aii?` becomes `GAC Aii`; a bare `?` stays unlabelled); everything else is the
script's own code, so each run is what `gap_junction_pair_tests.py` would give on those rows:

% check: run
```python
import pandas as pd
from class_pair_tests import test_pairs
from compare_cell_class import doubtful
from connectivity_matrix import matrix_links
from gap_junction_pair_tests import coupling_shares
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


def coupling_tests(fetch, min_links=5):
    """The coupling matrix tests on one run's rows, as gap_junction_pair_tests.py names the columns."""
    shares, cell_class = coupling_shares(matrix_links(15, fetch)[0], min_links)
    return test_pairs(shares, cell_class).rename(
        columns={"PreClass": "Class", "PostClass": "PartnerClass", "PreCells": "Cells"})


runs = {"unlabelled": snapshot.get_all, "as stated": as_stated}
tables = {name: coupling_tests(fetch) for name, fetch in runs.items()}
both = tables["unlabelled"].merge(tables["as stated"], on=["Class", "PartnerClass"], how="outer",
                                  suffixes=(" unlabelled", " as stated"))
moved = (both["Share_pct as stated"] - both["Share_pct unlabelled"]).abs()
print({name: (len(t), int(t["Discovery"].sum())) for name, t in tables.items()}, "(squares, discoveries)")
print("squares tested in one run only:", int(both["q unlabelled"].isna().sum() + both["q as stated"].isna().sum()))
print("discoveries that changed:", int((both["Discovery unlabelled"] != both["Discovery as stated"]).sum()))
print("largest move in a share:", round(moved.max(), 1), "percentage points")
```

From the 2026-12-07 snapshot both runs tested the same 120 squares on the same 203 cells and found the same 28
discoveries (q < 0.05). Six shares moved, by at most 0.1 percentage points; the largest change in q was
`GAC Aii` with `GAC Aii` (0.57 to 0.55, not a discovery either way). The pairs that pass from both sides
(`CBb6` and `GAC Aii`, `CBb4` and `CBb4w`, `CBb3` and `CBb3n`, ...) are the same.

The matrix doesn't move because the doubtful cells barely touch it. Of RC1's 43 doubt-marked cells, eight carry
linked gap junctions (six `GAC Aii?`, one `CBa?` and one `GC?` cell): 17 of 3790 gap-junction links, at most 3 on
one cell. None has 5, so none becomes a sample.

## 3. Repeat with the cell rule lowered

The default rule keeps small pieces out of the samples, doubtful or not. If your study lowers it (`--min-links`),
repeat the check at your threshold, because that is when doubtful cells start to count. In the same session:

% check: run
```python
low = {name: coupling_tests(fetch, min_links=1) for name, fetch in runs.items()}
low_both = low["unlabelled"].merge(low["as stated"], on=["Class", "PartnerClass"], suffixes=(" unlabelled", " as stated"))
print({name: (len(t), int(t["Discovery"].sum())) for name, t in low.items()}, "(squares, discoveries)")
crossed = low_both[low_both["Discovery unlabelled"] != low_both["Discovery as stated"]]
print(crossed[["Class", "PartnerClass", "Cells unlabelled", "Cells as stated", "Share_pct unlabelled",
               "Share_pct as stated", "q unlabelled", "q as stated"]].to_string(index=False))
```

With one linked gap junction enough (2026-12-07 snapshot), 474 cells became samples unlabelled and 483 as stated.
The second run tested 19 more squares (a `BC` row, five cells once the single `BC?` cell joins) and found 42
discoveries against 40. Of the 285 squares tested both ways, 4 crossed the line:

| Square | Cells, unlabelled | Cells, as stated | Share, unlabelled | Share, as stated | q, unlabelled | q, as stated |
| --- | --- | --- | --- | --- | --- | --- |
| `AC` → `GC` | 81 | 81 | 7.4 % | 7.4 % | 0.059 | 0.050 |
| `CBa` → `BC` | 53 | 55 | 3.1 % | 3.9 % | 0.077 | 0.011 |
| `CBb3n` → `CBb5` | 47 | 47 | 0.1 % | 0.1 % | 0.062 | 0.050 |
| `GAC Aii` → `CBb3n` | 54 | 60 | 29.8 % | 26.8 % | 0.018 | 0.051 |

`GAC Aii` → `CBb3n` lost its discovery because six `GAC Aii?` pieces joined the row: each has one to three linked
gap junctions, so its shares are coarse (0 %, a third, a half or all), and six such cells widen the row's spread. Two of the four squares
crossed with no change in their own cells' shares: the cells they are compared with changed, and q depends on
every p in the family.

## 4. Decide

Use the robustness table in step 5 of
[Check how a result moves when doubtful cells are counted](check-how-a-result-moves-when-doubtful-cells-are-counted.md).
For the coupling matrix:

1. **Robust** when no discovery changes and the shares move by a fraction of a point, as at the default rule on
   2026-12-07. Write one line in your methods: the number of doubt-marked cells, how many gap-junction links touch
   them, and that the discoveries were unchanged, with the snapshot date.
2. **Not robust** when a discovery crosses the line, as four did with one linked gap junction enough. Report both
   runs for those squares. A square that turns on a few small doubtful pieces is better served by a stricter cell
   rule, or by settling those cells ([Settle a doubtful cell and relabel it](settle-a-doubtful-cell-and-relabel-it.md)),
   than by choosing the run you prefer.
3. **Check the sign too.** On 2026-12-07 no discovery changed direction in either comparison; one that does is not
   robust whatever its q.

RC1's labels and links change as annotators work; these were the data on 2026-12-07. Neither run reads positions,
so RC1's stale volume positions ({ref}`RC1 volume positions <rc1-volume-positions-stale>`) don't affect it.

## Troubleshooting

| What you see | Cause | What to do |
| --- | --- | --- |
| `FileExistsError: rc1-snapshot\manifest.json exists; record each snapshot into a new folder` | A snapshot is already in that folder. | Use it as it is, or save into a new folder name. |
| `KeyError: query not in snapshot rc1-snapshot: ...` | The code asked for rows the snapshot didn't save. | Use only `matrix_links` with this snapshot; other analyses need their own snapshot ([Make an analysis reproducible](make-an-analysis-reproducible.md)). |
| `ModuleNotFoundError: No module named 'odata_snapshot'` (or another script) | A helper script is not in the folder. | Download all six scripts in step 1. |
| `KeyError: 'Share_pct as stated'` | `tables` was built with other run names. | Keep the names `unlabelled` and `as stated` in `runs`. |
