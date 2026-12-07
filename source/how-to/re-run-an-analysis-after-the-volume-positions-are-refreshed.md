---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/odata_snapshot.py (Snapshot, record and offline replay, compare)
  - connectomes-docs:media/scripts/motifs.py (find_motif with fetch; positions from VolumeX, VolumeY, Z)
  - connectomes-docs:media/scripts/compare_cell_class.py (chunks)
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/VolumePositionUpdateJob.cs (writes VolumeShape under the default transform; saves a location only when its volume shape moved more than half a pixel, changed geometry type or had its type repaired; mosaic shapes unchanged except in that repair)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Service/Types/LocationExtensions.cs (Username kept when only the volume shape changes)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (LastModified set on every update)"
  - connectomes-docs:source/how-to/check-a-cells-volume-positions-are-current-before-an-analysis.md (refresh windows and the per-section check)
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (RodBC, yAC Ai chains and their synapses' Locations, two snapshots 2026-12-07)"
---

(rerun-after-refresh)=
# Re-run an analysis after the volume positions are refreshed

Save what an analysis read before a volume's positions are refreshed, run it again afterwards, and see which of
its numbers moved because of the refresh and which could not. The example is RC1's rod bipolar → AI amacrine → rod
bipolar loops; the steps are the same for any analysis that reads OData. No account and no Viking.

Why: Viking keeps each location in its section's {term}`mosaic space` and a copy in {term}`volume space`. When a
volume is registered again, the copies stay where the old registration put them until a reviewer runs
[Update volume positions](update-volume-positions.md). OData, the exports and every analysis script read the copies,
so a refresh moves the answer of anything that measures in the volume: lengths, distances, depths, areas. It moves
nothing else.

(rerun-after-refresh-what)=
## What a refresh changes

| Changes | Can't change |
|---|---|
| `VolumeX`, `VolumeY`, `VolumeShape` of each location it moved more than half a pixel | `Z`, and the mosaic `X`, `Y`, `MosaicShape`, `Radius` (with one exception, below) |
| `LastModified` of those locations (set to the time of the refresh) | `Username` (**Last Editor** in Viking) |
| Everything computed from volume positions: cable length, path and straight-line distances, IPL depth, field areas and overlaps, soma spacing, synapse groupings by distance, SWC and other skeleton exports | IDs, labels, tags, child structures, links: so cell counts, synapse counts per cell, partner lists, connectivity matrices and motif counts |
| Which cells pass a rule that reads a position-based number (for example "at least 100 µm of cable") | What you see in Viking, which draws from the mosaic positions |

The exception: a location whose shape does not match its type (a circle stored as a line, for example) has its type,
and sometimes its mosaic shape, repaired when the refresh reaches it. Such locations are rare and show up below as
edited.

Two side effects to know:

- **"Changed since" lists fill up.** Every location the refresh moved carries its time in `LastModified`. A query for
  recent edits by date sees the refresh, not the annotators
  ([Resume your own cell after weeks away](resume-your-own-cell-after-weeks-away.md), "When a position refresh hides
  your last edit").
- **Counts can still move a little** when a count depends on a position: a contact assigned to the nearest stretch
  of cable, or kept only inside an IPL depth range. [Compare ribbon counts per terminal between two
  classes](compare-ribbon-counts-per-terminal-between-two-classes.md) shows how much, on RC1.

(rerun-after-refresh-before)=
## 1. Before the refresh: save the analysis

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`odata_snapshot.py <../../media/scripts/odata_snapshot.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Start `python` in the folder and paste. `record` runs the analysis into a new snapshot folder
   ([Make an analysis reproducible](make-an-analysis-reproducible.md), "Record your own analysis"), and saves its
   results and the mosaic and volume positions of the locations it measured. It takes about half a minute:

   % check: run
   ```python
   import pandas as pd
   from compare_cell_class import chunks
   from motifs import find_motif
   from odata_snapshot import Snapshot

   def record(folder):
       """Run the analysis into a new snapshot folder, and save its results and the positions it read."""
       snap = Snapshot(folder, record=True)
       chains, synapses = find_motif("RodBC", "yAC Ai", "RodBC", fetch=snap.get_all)
       rows = []
       for chunk in chunks(set(synapses["SynapseA"]) | set(synapses["PostsynapseB"])):
           rows += snap.get_all("Locations", {"$filter": f"ParentID in ({chunk})",
                                              "$select": "ID,ParentID,Z,X,Y,MosaicShape,VolumeX,VolumeY,LastModified"})
       snap.save_manifest()
       where = pd.DataFrame(rows)
       where["MosaicShape"] = [str((s or {}).get("Geometry", {}).get("WellKnownText")) for s in where["MosaicShape"]]
       chains.to_csv(f"{folder}/chains.csv", index=False)
       synapses.to_csv(f"{folder}/synapses.csv", index=False)
       where.to_csv(f"{folder}/positions.csv", index=False)
       print(f"{folder}: {len(chains)} chains, {len(synapses)} synapses, {len(where)} locations")

   record("before")
   ```

For your own analysis, replace the `find_motif` line with your own code reading through `snap.get_all`, and the
`chunks(...)` line with the structures whose positions it measures. Keep the `before` folder and the scripts
together until the analysis has been run again.

(rerun-after-refresh-wait)=
## 2. Wait for the refresh and check it reached your cells

A reviewer or operator runs the refresh; it needs Review rights. When you hear it is done, or before you rerun
anyway, check the dates:

1. Find the volume's refresh windows
   ({ref}`Find a volume's refresh windows <find-refresh-windows>`). A refresh shows as a day with tens of thousands
   of changed locations or more.
2. Run steps 2 and 3 of
   [Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md)
   on one or two cells of your analysis. Every section should read `refreshed after the .stos` or
   `saved after the .stos`.

On RC1 the refresh is still to come: on 2026-12-07 the last refresh windows were 2026-11-17 and 2026-11-18, and
the registration files are dated 2026-12-03 ({ref}`RC1 volume positions <rc1-volume-positions-stale>`). Until a
newer refresh window appears, the positions are stale, and the comparison in step 3 shows no refresh.

(rerun-after-refresh-after)=
## 3. After the refresh: run it again and compare

Paste in the same `python` session (or paste step 1's code again first). It runs the analysis into a second
folder, sorts the locations into moved by the refresh (same mosaic position, new volume position) and edited by
someone, and compares the numbers that cannot move with the ones that can:

% check: run
```python
import numpy as np

record("after")
nm = Snapshot("before").get_all("Scale()")[0]["X"]["Value"]

def load(folder):
    return (pd.read_csv(f"{folder}/chains.csv"), pd.read_csv(f"{folder}/synapses.csv"),
            pd.read_csv(f"{folder}/positions.csv").set_index("ID"))

chains0, syn0, pos0 = load("before")
chains1, syn1, pos1 = load("after")

# Locations: moved by a refresh (mosaic position the same, volume position not) or edited by someone
both = pos0.index.intersection(pos1.index)
a, b = pos0.loc[both], pos1.loc[both]
edited = (a["Z"] != b["Z"]) | (a["X"] != b["X"]) | (a["Y"] != b["Y"]) | (a["MosaicShape"] != b["MosaicShape"])
moved_um = np.hypot(b["VolumeX"] - a["VolumeX"], b["VolumeY"] - a["VolumeY"]) * nm / 1000
refreshed = ~edited & (moved_um > 0.001)
print(f"locations in both: {len(both)}; edited: {edited.sum()}; added: {len(pos1.index.difference(both))}; "
      f"removed: {len(pos0.index.difference(both))}")
print(f"moved by a refresh: {refreshed.sum()}; median {moved_um[refreshed].median() if refreshed.any() else 0:.2f} um, "
      f"largest {moved_um[refreshed].max() if refreshed.any() else 0:.2f} um")

# Numbers that do not read positions: the chains
print(f"chains: {len(chains0)} before, {len(chains1)} after; loops: {chains0['Loop'].sum()} before, "
      f"{chains1['Loop'].sum()} after")

# Numbers that do: the distances, per synapse in both runs
same = syn0.merge(syn1, on=["SynapseA", "PostsynapseB"], suffixes=(" before", " after"))
for column in ("Return_um", "Onward_um"):
    change = (same[f"{column} after"] - same[f"{column} before"]).abs()
    print(f"{column}: median {same[column + ' before'].median():.2f} -> {same[column + ' after'].median():.2f} um; "
          f"{(change > 0.01).sum()} of {len(same)} synapses changed, largest by {change.max():.2f} um")
```

On RC1 on 2026-12-07, with both runs minutes apart and no refresh between them, it printed:

```text
after: 872 chains, 255 synapses, 1276 locations
locations in both: 1276; edited: 0; added: 0; removed: 0
moved by a refresh: 0; median 0.00 um, largest 0.00 um
chains: 872 before, 872 after; loops: 174 before, 174 after
Return_um: median 0.79 -> 0.79 um; 0 of 255 synapses changed, largest by 0.00 um
Onward_um: median 26.38 -> 26.38 um; 0 of 255 synapses changed, largest by 0.00 um
```

Then list what tracing changed between the two runs, which the refresh can't explain:

% check: run
```console
python odata_snapshot.py compare before after --out .
```

([Make an analysis reproducible](make-an-analysis-reproducible.md), "Compare two dates", says how to read it.)

(rerun-after-refresh-read)=
## 4. Read the comparison

| You see | Means | Do |
|---|---|---|
| Locations moved by a refresh; chains, links and labels the same; distances changed | The refresh, and nothing else | Report the new distances, with the refresh date |
| Distances changed by less than the scale you report them at | The refresh made no difference that matters | Say so in the methods, with both dates |
| Chains or links changed, or locations edited | Annotators worked between the runs | Read `odata_snapshot.py compare`; to separate the two effects, run the old analysis's rows against the new positions, or rerun soon after the refresh |
| Moved by a refresh: 0, although a refresh window appeared | The refresh did not reach these sections, or the run before it already read current positions | Step 2's check on a cell of the analysis |
| A cell changed far more than the others (a distance or length several times as large) | Its old positions jogged where a stale section met a current one, or a section's new registration is off | Look at the cell in Viking across the sections where it changed |

Rerun every figure and table that reads volume positions, from your new snapshot, and record both snapshot dates
and the refresh window with the result ([Make an analysis reproducible](make-an-analysis-reproducible.md),
"What to keep and publish"). Export skeletons and SWC files again: an export made before the refresh keeps the old
positions.

(rerun-after-refresh-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `FileExistsError: ... manifest.json exists; record each snapshot into a new folder` | `after` already holds a snapshot | Use a new folder name, such as `after-2` |
| `FileNotFoundError: ... before/chains.csv` | Step 1 was not run in this folder | Run step 3 in the folder that holds `before` |
| `KeyError: 'query not in snapshot ...'` | `Snapshot("before")` was asked for a query it never recorded | Ask only for queries the analysis made; `Scale()` is one of them for `find_motif` |
| `NameError: name 'record' is not defined` | A new `python` session | Paste step 1's code first, without the `record("before")` line |
| `ModuleNotFoundError: No module named 'connectivity_matrix'` | A script is not in the folder | Download all five scripts (step 1) |
