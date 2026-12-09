---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/odata_snapshot.py
  - connectomes-docs:media/scripts/connectivity_matrix.py
  - connectomes-docs:media/scripts/motifs.py
  - connectomes-docs:media/scripts/compare_cell_class.py
  - "Viking:Servers/ConnectomeODataV4 ($metadata: no version, snapshot or as-of query; StructureFreshness reports last change per structure)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(), StructureTypes, all Structures ID/ParentID/TypeID/Label, all StructureLinks; two snapshots 2026-12-06)"
---

# Make an analysis reproducible

Save the exact annotation rows an analysis used, with the time of each query and the versions of Python, the
packages and the scripts, so that you, a reviewer or a reader can rebuild the same numbers later, export them to
NetworkX or R, and see what changed since. The script reads RC1's public OData service; no account and no Viking.

Annotators trace every day, and the OData service has no version number and no way to ask for the data as it was on
a past date. The rows you downloaded are the only exact record of what your analysis saw.
[Cite the data and tools](../reference/cite-the-data-and-tools.md) lists what to write in your methods; this page
saves it for you.

## 1. Save a snapshot

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas networkx
   ```

2. Download {download}`odata_snapshot.py <../../media/scripts/odata_snapshot.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`motifs.py <../../media/scripts/motifs.py>` into the folder.
3. Save the rows the connectivity matrix needs into a new folder. Name it after the date, for example
   `snapshot-2026-12-07`; here it is `snapshot-a`:

   % check: run
   ```console
   python odata_snapshot.py save --out snapshot-a
   ```

   It takes about a minute and prints one line per query: the time (UTC), the number of rows and the file.

The folder holds one gzip-compressed JSON file per query, the rows exactly as the service returned them, and
`manifest.json`:

| Field | Holds |
|---|---|
| `service` | The OData address queried. |
| `created_utc` | When the snapshot was started. |
| `requests` | Per query: the entity set and options, `queried_utc`, the number of `rows`, the `file` and its `sha256`. |
| `software` | The Python version, the versions of `requests`, `pandas`, `numpy` and `matplotlib` (those installed), and the SHA-256 of every script from this folder the run imported. |

A snapshot is never added to: saving into a folder that has a `manifest.json` stops with `FileExistsError`, so one
snapshot is one point in time. Its queries run a few seconds apart, one after another, not as one transaction.

## 2. Rebuild the numbers from the snapshot

% check: run
```console
python odata_snapshot.py matrix --snapshot snapshot-a --out .
```

This reads only the snapshot: a query that is not in it stops with `KeyError: 'query not in snapshot ...'`, so the result
provably comes from the saved rows. It writes the same files as
[Build a class-by-class connectivity matrix](../tutorials/build-a-connectivity-matrix.md)
(`rc1_chemical_matrix.csv`, `rc1_gap_junction_matrix.csv`, `rc1_class_coverage.csv`) and `rc1_class_edges.csv`.

## 3. Export the class network to NetworkX or R

`rc1_class_edges.csv` has one row per class pair and kind of contact:

| Column | Holds |
|---|---|
| `PreClass`, `PostClass` | The presynaptic and postsynaptic class. For gap junctions the two classes in alphabetical order, once per pair. |
| `Kind` | `chemical` or `gap junction`. |
| `Links` | Linked contacts between the two classes. |
| `CellPairs` | Distinct cell pairs behind those links. |

In Python, start `python` in the folder and paste:

% check: run
```python
import networkx as nx
import pandas as pd

edges = pd.read_csv("rc1_class_edges.csv")
chem = edges[edges["Kind"] == "chemical"]
g = nx.from_pandas_edgelist(chem, "PreClass", "PostClass", edge_attr=["Links", "CellPairs"],
                            create_using=nx.DiGraph)
gap = nx.from_pandas_edgelist(edges[edges["Kind"] == "gap junction"], "PreClass", "PostClass",
                              edge_attr=["Links", "CellPairs"])
print(g.number_of_nodes(), "classes,", g.number_of_edges(), "directed class pairs")
print(sorted(g.out_degree(weight="Links"), key=lambda kv: -kv[1])[:5])
```

In R, with the igraph package:

% check: skip R is not installed in the documentation build
```r
library(igraph)
edges <- read.csv("rc1_class_edges.csv", check.names = FALSE)
chem <- subset(edges, Kind == "chemical")
g <- graph_from_data_frame(chem[, c("PreClass", "PostClass", "Links", "CellPairs")], directed = TRUE)
gap <- graph_from_data_frame(subset(edges, Kind == "gap junction")[, c("PreClass", "PostClass", "Links")],
                             directed = FALSE)
```

The nodes include `(no label)` and `(other labels)`, the catch-alls for unclassified cells and rare labels. Drop them
for measures that assume every node is one cell type (`g.remove_nodes_from(["(no label)", "(other labels)"])`), and
read the coverage table before you trust a node's degree
([Build a class-by-class connectivity matrix](../tutorials/build-a-connectivity-matrix.md), step 3).

## 4. Record your own analysis

Any script whose functions take a `fetch` argument can record into a snapshot. `motifs.py` does: paste in the same
`python` session:

% check: run
```python
from odata_snapshot import Snapshot
from motifs import find_motif

snap = Snapshot("snapshot-motif", record=True)
chains, synapses = find_motif("RodBC", "yAC Ai", "RodBC", fetch=snap.get_all)
snap.save_manifest()
print(len(snap.manifest["requests"]), "queries saved in snapshot-motif")

again, _ = find_motif("RodBC", "yAC Ai", "RodBC", fetch=Snapshot("snapshot-motif").get_all)
print("same chains offline:", again.equals(chains))
```

The second call reads only the snapshot and gives the same chains. For your own code, read rows with
`snap.get_all(path, params)` instead of `requests`, in the form `get_all` in `compare_cell_class.py` takes.

## 5. Compare two dates

Save a second snapshot later (a week, a month, after a round of tracing), then compare. Here the second one is taken
straight away, so expect no changes:

% check: run
```console
python odata_snapshot.py save --out snapshot-b
```

% check: run
```console
python odata_snapshot.py compare snapshot-a snapshot-b --out .
```

It prints when each snapshot was taken and its size, then:

| Row | Counts |
|---|---|
| `Cells added`, `Cells removed` | Cell IDs in one snapshot and not the other. |
| `Cells relabelled` | Cells whose label changed; listed in `rc1_relabelled_cells.csv` with old and new label. |
| `Links added`, `Links removed` | Structure links (source, target) in one snapshot and not the other. |
| `Matrix squares changed` | Class pairs whose link count changed; `rc1_matrix_change.csv` lists each with `Old`, `New` and `Change`, largest first. |

A change in a square can come from new tracing (more links) or from relabelling (cells moving between classes);
`rc1_relabelled_cells.csv` tells the two apart. Run both snapshots with the same `--min-cells`, or classes near the
threshold move between their own row and `(other labels)`.

## What to keep and publish

- The snapshot folder (with `manifest.json`), the scripts and a note of the command lines you ran. Together they
  rebuild every number offline. Deposit them with the paper's supplementary data.
- The volume's paper and the tools to cite: [Cite the data and tools](../reference/cite-the-data-and-tools.md).
- If you traced or captured figures in Viking, the Viking version from the window title: the snapshot cannot record
  it.

## What a snapshot means for the tissue, and what it cannot show

A snapshot freezes the annotators' tracing at one moment: which structures exist, what type and label each has, and
which are linked. Rebuilding a connectivity matrix from it gives the same circuit description every time, so a
difference between two dates is a change in tracing or labelling, not in the analysis. It cannot show that the
tracing is right: a snapshot of a wrong link reproduces the wrong link, and the matrix counts annotated contacts
only, so a class traced less completely than another looks less connected. Check completeness with the coverage table
before you read a difference as biology.

If your own analysis records positions (`VolumeX`, `VolumeY`, `VolumeShape`) into a snapshot, it freezes RC1's stale
volume positions too ({ref}`RC1 volume positions <rc1-volume-positions-stale>`); note the date and which sections the
numbers depend on, and rerun after the positions are refreshed. The matrix snapshot holds no positions.

## Limits

- **A snapshot holds what was queried.** The matrix snapshot has IDs, types, labels and links, not shapes or
  positions; record the analysis that needs those (step 4).
- **Script hashes depend on the file's bytes.** A script saved with different line endings has a different SHA-256;
  keep the copies you ran.
- **Not one transaction.** An annotator's edit between two queries of one snapshot can leave a link to a structure
  the earlier query did not see. The matrix ignores links whose ends it cannot place.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `FileExistsError: ... manifest.json exists; record each snapshot into a new folder` | The output folder already holds a snapshot | Choose a new folder name |
| `KeyError: 'query not in snapshot ...'` | The analysis asked for rows the snapshot never saved | Record the analysis itself into a new snapshot (step 4) |
| `FileNotFoundError: ... manifest.json` | The `--snapshot` folder is not a snapshot | Point at the folder `save` wrote |
| `ModuleNotFoundError: No module named 'networkx'` | NetworkX is not installed | `python -m pip install networkx` |
