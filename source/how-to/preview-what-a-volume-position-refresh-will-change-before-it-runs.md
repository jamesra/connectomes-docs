---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/preview_refresh.py (this page's module)
  - connectomes-docs:media/scripts/volume_frame_check.py (Group, Grid: the .stos reading and grid mapping the module reuses)
  - connectomes-docs:media/scripts/motifs.py (find_motif with fetch; positions from VolumeX, VolumeY, Z)
  - connectomes-docs:media/scripts/morphometrics.py (run; skeleton through synapse_density.load_skeleton)
  - connectomes-docs:media/scripts/synapse_density.py (load_skeleton reads Structures(<id>)/Locations)
  - "Viking:SqlGeometryAnnotationExtensions/VolumeCache.cs (VolumeShape written through the default transform; a section with no transform mapped by identity)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (VolumeX, VolumeY computed from VolumeShape)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/VolumePositionUpdateJob.cs (the refresh: VolumeShape rewritten under the default transform, saved when it moved more than half a pixel)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (RodBC, yAC Ai chains and their synapses' Locations; cells 6909, 344, 446 with their Locations and LocationLinks; 2026-12-07)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (SliceToVolume1 .stos files, 2026-12-07)"
---

(preview-refresh)=
# Preview what a volume-position refresh will change before it runs

Run an analysis twice, once on a volume's stored volume positions and once on the positions a refresh would write,
and see which of its numbers will move and by how much, before anyone runs **Update Volume Positions**. The examples
are RC1's rod bipolar → AI amacrine → rod bipolar loops and three cells' cable lengths. No account and no Viking.

Why: Viking keeps each location in its section's {term}`mosaic space` and a copy in {term}`volume space`, written
through the volume's {term}`registration` when the location was saved. When the volume is registered again, the copies stay
where the old registration put them until a reviewer refreshes them ([Update volume positions](update-volume-positions.md)).
OData, the exports and every analysis script read the copies. The preview tells you, before the refresh, whether
your result depends on it: whether to wait for the refresh, or to publish now with the size of the change stated.
After the refresh, [Re-run an analysis after the volume positions are refreshed](re-run-an-analysis-after-the-volume-positions-are-refreshed.md)
measures the real change.

RC1's positions are stale now ({ref}`RC1 volume positions <rc1-volume-positions-stale>`), so on RC1 the preview
shows a real difference.

(preview-refresh-what)=
## What the preview does

`preview_refresh.py` wraps the function that reads OData. Every location row the analysis reads gets the volume
position the volume's current default registration gives it, in memory; nothing is written to the volume.

| Location | Mapped how |
|---|---|
| Point or circle | Its mosaic `X`, `Y` mapped through its section's `.stos` file in the default {term}`StosGroup`, as the refresh maps it. |
| Line, curve or polygon | The first vertex of `MosaicShape` mapped; the stored `VolumeShape`, `VolumeX` and `VolumeY` moved by the same amount. Exact at that vertex; across a synapse's few µm the registration hardly bends, so the rest moves with it. |
| On a section with no transform in the group (the reference section, a damaged section), or outside the `.stos` grid | Kept at its stored position, and counted as `kept at their stored position`. |

The mapping is the one [Check that an annotated volume's positions are all in one frame](check-that-an-annotated-volumes-positions-are-in-one-frame.md)
uses. It reads the same `.stos` files Viking reads, from the address Viking opens.

(preview-refresh-steps)=
## 1. Install and download

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`preview_refresh.py <../../media/scripts/preview_refresh.py>`,
   {download}`volume_frame_check.py <../../media/scripts/volume_frame_check.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>` and
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` into the folder. For step 4 also
   {download}`morphometrics.py <../../media/scripts/morphometrics.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>` and
   {download}`cable_distance.py <../../media/scripts/cable_distance.py>`.

(preview-refresh-run)=
## 2. Run the analysis on both sets of positions

1. Start `python` in the folder and paste. It runs the analysis as it is, on the stored positions (about half a
   minute):

   % check: run
   ```python
   from motifs import find_motif

   chains, synapses = find_motif("RodBC", "yAC Ai", "RodBC")
   print(f"stored positions: {len(chains)} chains, {chains['Loop'].sum()} loops, {len(synapses)} synapses")
   ```

2. Paste again. It runs the same analysis with every location mapped through the current registration (under a
   minute: it reads each section's `.stos` file once), and says how far the stored positions lie from the mapped
   ones:

   % check: run
   ```python
   from preview_refresh import CurrentPositions

   current = CurrentPositions()
   chains_new, synapses_new = find_motif("RodBC", "yAC Ai", "RodBC", fetch=current.get_all)
   print(f"mapped positions: {len(chains_new)} chains, {chains_new['Loop'].sum()} loops, {len(synapses_new)} synapses")
   print(current.summary())
   ```

For another volume, give `CurrentPositions(vikingxml=...)` the address Viking opens, and point the analysis at that
volume's OData. For your own analysis, pass `fetch=current.get_all` to any function that takes a `fetch` argument, or
use `patch` (step 4).

(preview-refresh-compare)=
## 3. Compare the two runs

Paste:

% check: run
```python
same = synapses.merge(synapses_new, on=["SynapseA", "PostsynapseB"], suffixes=(" stored", " mapped"))
for column in ("Return_um", "Onward_um"):
    old, new = same[f"{column} stored"], same[f"{column} mapped"]
    change = (new - old).abs()
    print(f"{column}: median {old.median():.2f} -> {new.median():.2f} um; "
          f"under 2 um {(old < 2).sum()} -> {(new < 2).sum()}; "
          f"{(change > 0.1).sum()} of {len(same)} synapses moved more than 0.1 um, largest {change.max():.2f} um")
print("sections whose locations move most (median um):",
      {z: round(um, 1) for z, um in current.by_section().items() if um > 1.5})
```

On RC1 on 2026-12-07 the two runs printed:

```text
stored positions: 872 chains, 174 loops, 255 synapses
mapped positions: 872 chains, 174 loops, 255 synapses
2247 locations mapped through SliceToVolume1: stored positions a median 0.48 um from the mapped ones, 1.98 um at the 90th percentile, largest 6.63 um; 5% more than 3 um; 15 kept at their stored position
Return_um: median 0.79 -> 0.79 um; under 2 um 226 -> 228; 65 of 255 synapses moved more than 0.1 um, largest 1.04 um
Onward_um: median 26.38 -> 27.33 um; under 2 um 1 -> 1; 141 of 255 synapses moved more than 0.1 um, largest 3.73 um
sections whose locations move most (median um): {170: 2.1, 171: 3.8, 172: 1.9, 174: 1.9, 175: 2.7, 184: 2.8, 185: 2.0, 200: 2.2, 201: 2.1, 209: 2.2, 222: 2.5}
```

So for the loops: the chains and loop counts cannot move (they read links, not positions). The local return synapses
stay local: their median distance is the same, and two more fall under 2 µm. The onward distances, measured across
many sections, grow by about 1 µm at the median. The conclusion of
[Find reciprocal and serial motifs](find-reciprocal-and-serial-motifs.md) holds; quote the onward distances after
the refresh.

(preview-refresh-patch)=
## 4. Preview a script that takes no `fetch` argument

Most scripts read OData through `get_all` from `compare_cell_class.py`. `current.patch(...)` makes the modules you
name read mapped positions until `current.unpatch()`. Name every module that reads locations; each one imported its
own `get_all`. This example measures three cells' cable with
[Measure morphometrics across a class](measure-morphometrics-across-a-class.md); they are the `CBb3n` cells whose
cable changed most in the ribbon preview
({ref}`Compare ribbon counts per terminal <ribbons-per-terminal-positions>`). It takes about half a minute:

% check: run
```python
import pandas as pd
import compare_cell_class, morphometrics, synapse_density

cells = [6909, 344, 446]
stored, _, _ = morphometrics.run(cells)

current = CurrentPositions()
current.patch(morphometrics, synapse_density, compare_cell_class)
try:
    mapped, _, _ = morphometrics.run(cells)
finally:
    current.unpatch()

columns = ["Cable_um", "BranchPoints", "FieldDiameter_um"]
print(pd.concat({"stored": stored[columns], "mapped": mapped[columns]}, axis=1).round(1).to_string())
print(current.summary())
```

On RC1 on 2026-12-07, after the progress lines:

```text
       stored                                 mapped
     Cable_um BranchPoints FieldDiameter_um Cable_um BranchPoints FieldDiameter_um
Cell
6909   1625.4           70             32.1    271.2           17             28.5
344    1037.1           29             30.6    280.0           10             25.8
446     533.2           16             18.6    149.5            6             15.7
2565 locations mapped through SliceToVolume1: stored positions a median 2.88 um from the mapped ones, 6.03 um at the 90th percentile, largest 13.36 um; 46% more than 3 um; 6 kept at their stored position
```

These cells are the worst case: their stored positions are far off on many sections, and differently on neighbouring
sections, so the stored skeleton zigzags. Each zigzag adds cable, and turns short side branches into branches long
enough to count. Cable, branch points and Sholl counts of such cells are wrong until the refresh.

(preview-refresh-read)=
## 5. Read the preview

| You see | Means | Do |
|---|---|---|
| Counts, chains, partner lists the same; distances changed a little | The refresh changes the numbers, not the conclusion | Publish with both dates and the size of the change, or wait for the refresh |
| A measured number moves by more than the precision you report it at | The result depends on the refresh | Wait for the refresh, then [re-run](re-run-an-analysis-after-the-volume-positions-are-refreshed.md) |
| A few cells change far more than the rest (cable several times as long) | Their stored positions jog between sections | Leave them out until the refresh, or measure them on mapped positions and say so |
| Sections with a large median in `by_section()` | The registration of those sections changed most | Check one in Viking; a section whose own registration is poor (RC1 section 222) stays suspect after the refresh |
| `kept at their stored position` is large | Many locations sit on sections with no transform, or outside the `.stos` grid | Check those sections with [Check that an annotated volume's positions are all in one frame](check-that-an-annotated-volumes-positions-are-in-one-frame.md) |
| `stored positions a median 0.00 um` | The positions are current | Nothing to preview; the refresh would change nothing |

Write down the date of the preview and the registration date (the `.stos` files' date in
[Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md))
with the result ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

(preview-refresh-limits)=
## Limits

- **A preview, not the refresh.** The refresh runs in Viking through the registration Viking loads. If the `.stos`
  files change again before it runs, the preview is out of date.
- **Shapes move as a whole.** Lines, curves and polygons are moved by their first vertex's shift. A long outline
  across a region where the registration bends is placed less exactly than a circle.
- **Only queries for locations.** Rows of `Locations`, `Locations(<id>)` and `Structures(<id>)/Locations` are mapped.
  Locations expanded inside another query (`$expand=Locations`) and positions in a file exported earlier are not.
- **Only modules you patch.** A function that read `get_all` as a default argument at import (`fetch=get_all`) keeps
  the original; pass `fetch=current.get_all` to it instead.
- **The current registration can be wrong too.** The preview shows what the refresh will write, not that it is right
  ({ref}`RC1 volume positions <rc1-volume-positions-stale>`, section 222).

(preview-refresh-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'volume_frame_check'` | A script is not in the folder | Download all the scripts in step 1 into one folder |
| `ValueError: no StosGroup in ...` | `vikingxml` is not the volume's VikingXML address | Copy the address Viking opens for the volume |
| `ParseError` from `CurrentPositions()` | The address returned a web page, not XML | Open the address in a browser and check it is the VikingXML |
| `no locations mapped; ... kept at their stored position` | The analysis read no locations through the wrapped function | Pass `fetch=current.get_all`, or `patch` the module that reads the locations |
| Both runs print exactly the same numbers | The patched module is not the one that reads locations, or the positions are current | Check `current.summary()`; patch every module in the chain (step 4) |
| `requests.exceptions.ReadTimeout` | The OData service or the volume server was slow | Run the step again |
