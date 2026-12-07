---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/deposit_snapshot.py (record, rebuild, offline; deposit.json fields; README.txt)"
  - "connectomes-docs:media/scripts/odata_snapshot.py (Snapshot: record, offline replay, KeyError for a missing query; software)"
  - "connectomes-docs:media/scripts/convergence.py (pathway: fetch goes to matrix_links and tracing_extent)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (tracing_extent: fetch argument)"
  - "connectomes-docs:media/scripts/methods_table.py (cell_table, paragraph, git_blob)"
  - "connectomes-docs:media/scripts/convergence_grid.py (grid)"
  - "connectomes-docs:media/scripts/inclusion_grid.py (grid, one_at_a_time)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes, all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureSpatialCaches and Locations of the RodBC and GAC Aii cells; deposit recorded 2026-12-07 20:09 UTC, 9 queries)"
---

# Deposit a snapshot with the methods table for a fully offline rebuild

Put the rows an analysis read, the exact scripts and package versions, and the results into one folder for a data
repository, so a reader rebuilds the methods table and robustness grid with no server and sees that every file comes
out byte-identical. The example is rod bipolar (`RodBC`) {term}`convergence` onto AII amacrine cells (`GAC Aii`) in
RC1. The script reads RC1's public OData service once; no account and no Viking.

[Write the methods paragraph and supplementary table](write-the-methods-paragraph-and-supplementary-table-for-a-viking-derived-count.md)
writes the text and Table S1 from the live service. [Make an analysis reproducible](make-an-analysis-reproducible.md)
explains snapshots. This page joins the two into a deposit that stands on its own.

## What goes in the deposit

| Item | Why a reader needs it | In the folder |
|---|---|---|
| The rows the analysis read | The OData service has no dated view: annotators trace every day, and the same query gives other rows next week | `snapshot/` (gzip JSON, one file per query) and `snapshot/manifest.json` (time of each query, UTC) |
| The scripts, byte for byte | A script's hash changes with any edit, even its line endings | `scripts/` |
| Package versions | A new pandas can change a rounding or a sort | `requirements.txt` |
| The results | What the paper reports | `results/methods.txt`, `results/table_s1_cells.csv`, `results/robustness_grid.csv`, `results/robustness_one_at_a_time.csv` |
| Settings and hashes | Which pathway, which cuts, and the SHA-256 of every file, so the rebuild can be compared | `deposit.json` |
| How to rebuild | Two commands | `README.txt` |

Not in it: the Viking version (the rows don't record it; add it if you traced cells yourself), and anything private.
RC1's rows are public; a deposit holds no account or token.

## 1. Install and download

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`deposit_snapshot.py <../../media/scripts/deposit_snapshot.py>`,
   {download}`methods_table.py <../../media/scripts/methods_table.py>`,
   {download}`convergence_grid.py <../../media/scripts/convergence_grid.py>`,
   {download}`inclusion_grid.py <../../media/scripts/inclusion_grid.py>`,
   {download}`odata_snapshot.py <../../media/scripts/odata_snapshot.py>`,
   {download}`terminal_completeness.py <../../media/scripts/terminal_completeness.py>`,
   {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.

## 2. Record the deposit

% check: run
```console
python deposit_snapshot.py record --measure convergence --pre RodBC --post "GAC Aii" --out deposit
```

It takes about a minute. It reads every query through a new snapshot, computes the results from what it saved, and
prints the methods paragraph. `--measure divergence` records the rod bipolar side instead; `--min-sections`,
`--min-ribbons` and `--min-linked` set the cuts (defaults 100, 20 and 70, as in
[the methods table](write-the-methods-paragraph-and-supplementary-table-for-a-viking-derived-count.md)).

On 2026-12-07 the deposit held 9 queries (about 0.8 MB of rows) and 11 scripts. It included 3 AII
cells, median convergence 11 (range 10 to 17).

The paragraph says the git blob IDs are in "the supplementary provenance file": in a deposit that is `deposit.json`
(`software.scripts`). Name `deposit_snapshot.py` beside the other scripts when you edit the paragraph.

A folder that is not empty is refused (`FileExistsError`): one deposit is one reading of the service.

## 3. Pack it

% check: run
```console
python -m zipfile -c deposit.zip deposit
```

Upload `deposit.zip` to the data repository your journal accepts (Zenodo, Dryad, Figshare or an institutional one),
and cite its DOI in the methods beside the RC1 papers ([Cite the data and tools](../reference/cite-the-data-and-tools.md)).
Give the snapshot's date from `deposit.json` (`snapshot_created_utc`) as the date the annotations were read.

## 4. Rebuild it as a reader would

A reader downloads the zip, unpacks it, installs the recorded versions and runs the deposited copy of the script.
Here the zip is unpacked into `received`:

% check: run
```console
python -m zipfile -e deposit.zip received
```

% check: run
```console
python -m pip install -r received/deposit/requirements.txt
```

% check: run
```console
python received/deposit/scripts/deposit_snapshot.py rebuild received/deposit --out rebuilt
```

It takes a few seconds and prints one line per result:

```text
rebuilt from the snapshot taken 2026-12-07T20:09:34+00:00 (https://websvc.codepharm.net/RC1/OData), offline
methods.txt                      identical
table_s1_cells.csv               identical
robustness_grid.csv              identical
robustness_one_at_a_time.csv     identical
```

The rebuild blocks the network while it runs: any request stops it with `RuntimeError: the offline rebuild tried to
use the network; the deposit is incomplete`. "identical" therefore means the result came from the deposited rows
alone. It also checks each snapshot file against its SHA-256 in `deposit.json` before it starts.

## 5. Compute something else from the same deposit

A reviewer may ask for the other side of the pathway. Divergence of the same rod bipolar cells reads the same
queries, so it comes from the deposit offline. Start `python` in the folder and paste:

% check: run
```python
import sys
sys.path.insert(0, "received/deposit/scripts")

from convergence import pathway
from deposit_snapshot import offline
from odata_snapshot import Snapshot

snap = Snapshot("received/deposit/snapshot")
with offline():
    result = pathway("RodBC", "GAC Aii", fetch=snap.get_all)
pre = result["pre"]
whole = pre[(pre["Sections"] >= 100) & (pre["OffEdge"] == 0)
            & (pre["Outputs"] >= 20) & (pre["Linked %"] >= 70)]
print(len(whole), "rod bipolar cells; median divergence", whole["Divergence"].median())
```

On the 2026-12-07 deposit it printed 22 rod bipolar cells with median divergence 3, the numbers the live
[methods table](write-the-methods-paragraph-and-supplementary-table-for-a-viking-derived-count.md) gave that day.
`offline()` makes any request to the service fail inside the block, so a query the deposit lacks shows up at once
instead of quietly reading today's rows. Use it whenever you compute from a deposit: a function that reads OData
without a `fetch` argument goes to the live service.

## Read it with care

- **Identical bytes need the same package versions.** A rebuild with other versions can print `DIFFERENT` for a file
  whose numbers agree (a float printed differently). Compare the CSVs' values before you call it a different result,
  and install from `requirements.txt` first.
- **A deposit is one reading.** Its queries run seconds apart, not as one transaction; an edit in between can leave a
  link the earlier query did not see. The analysis ignores links whose ends it cannot place.
- **The rows are the annotators' work on that date.** A later deposit gives other numbers as tracing goes on; compare
  two with `odata_snapshot.py compare` ([Make an analysis reproducible](make-an-analysis-reproducible.md), step 5).
- **The deposit holds what the analysis read.** No shapes or volume positions are in this one, so RC1's stale
  positions ({ref}`RC1 volume positions <rc1-volume-positions-stale>`) don't touch it. An analysis that reads
  positions records them the same way and states when they were last refreshed.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `FileExistsError: deposit is not empty; record each deposit into a new folder` | The folder holds files, such as an earlier deposit or one a failed run left | Use a new folder name |
| `deposit_snapshot.py: error: no linked synapse from a cell labelled 'RodBc' onto one labelled 'GAC Aii'; labels must match exactly, including case and spaces` | A label is misspelled | Labels are case- and space-sensitive; quote labels with spaces |
| `RuntimeError: the offline rebuild tried to use the network; the deposit is incomplete` | Code read OData without the snapshot's `fetch` (a function called without `fetch=snap.get_all`, or one that has no `fetch` argument) | Pass `fetch=snap.get_all` to every function that takes it (step 5), or record a new deposit that includes the query |
| `KeyError: 'query not in snapshot ...'` | The rebuild asked for a query the deposit never saved (other classes or cuts that select other cells) | Rebuild with the deposit's own settings, or record a new deposit for the new question |
| `deposit_snapshot.py: error: snapshot/001_Structures.json.gz differs from the SHA-256 in deposit.json` | A snapshot file was changed or damaged after recording | Download the deposit again |
| `DIFFERENT` beside a result | Other package or script versions, or edited files | Install `requirements.txt`; run `scripts/deposit_snapshot.py` from the deposit, which also notes any script that is not the deposited version |
| `ModuleNotFoundError: No module named 'methods_table'` (or another script) | A script is missing from the folder | Download every script in step 1 |
