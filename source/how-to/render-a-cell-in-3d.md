---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/render_cell_3d.py
  - connectomes-docs:media/scripts/cell_skeleton.py
  - "Viking:Servers/DataExport/Controllers/MorphologyController.cs (Morphology TLP: locations as nodes in volume nm, links as edges)"
  - "RC1 Export:https://websvc.codepharm.net/RC1/Export/Morphology/tlp?ids=180 (2026-12-06: 1518 locations, 1516 links, depth 0.07 to 21.35 um; registered positions)"
  - "navis 1.12.0 and plotly 7.2.0 on PyPI (read_swc units, convert_units, plot3d backend plotly, write_html; run 2026-12-06)"
---

# Render a cell in 3D

Draw one traced cell in 3D at true scale: a picture for a figure from the Morphology export, or an interactive view
you can turn in a browser from the cell's SWC skeleton. The examples use RC1 cell 180, a CBb6 ON cone bipolar cell.

Both routes draw the cell's {term}`location`s joined by its {term}`location link`s: the skeleton an annotator
traced, one point per section, not a surface. No public service makes a surface mesh today
([Get a cell's skeleton](get-a-cell-skeleton.md), "Meshes").

## Before you start: which positions

Both routes give **registered** positions on RC1 today: where registration put each section. A process that runs
straight through the tissue can step a little sideways from one section to the next, and in 3D that shows as small
jogs along every process. For a figure of the cell's shape that is usually fine; for path lengths and branch angles,
use corrected positions. What the difference is, and how to get corrected ones, is in
[Corrected positions in exports](../explanation/corrected-positions-in-exports.md).

Keep the three axes at the same scale. RC1 is about 33 µm deep and much wider; a plot that stretches depth to fill a
square box makes a flat cell look tall and changes every angle you read from it. Both routes below fix the scale.

## A figure from the Morphology export

1. Install Matplotlib:

   % check: run
   ```console
   python -m pip install matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`render_cell_3d.py <../../media/scripts/render_cell_3d.py>` into a folder and open a terminal
   there.
3. Run it with the cell's ID:

   % check: run
   ```console
   python render_cell_3d.py --cell 180 --out .
   ```

   It prints the number of locations and links and the depth range, and writes `rc1_cell180_3d.png`:

   ```text
   cell 180 (CBb6): 1518 locations, 1516 links, depth 0.07 to 21.35 um
   wrote rc1_cell180_3d.png
   ```

```{figure} ../_static/figures/render-cell-3d/rc1_cell180_3d.png
:alt: RC1 cell 180, a CBb6 bipolar cell, drawn as lines in 3D at true scale. Top, an oblique view: a single process rises from near the bottom of the volume and branches into a wide, flat arbor about 18 to 21 µm deep, spreading about 50 µm in x and 30 µm in y. Bottom, a side view of x against depth showing the same flat arbor near the top and the single process below it. Colour runs from dark purple at the bottom to yellow at the top, in the colour-blind-safe viridis scale, and repeats the depth axis, so no meaning rests on colour alone.
:width: 100%

RC1 cell 180 from the Morphology export, registered positions, all axes in µm at one scale. Colour repeats depth.
Made by `render_cell_3d.py --cell 180` on 2026-12-06.
```

The script reads each location's `viewLayout` (x, y and depth in nm) and each link from the TLP file, as described
in [Morphology export fields](../reference/morphology-export-fields.md), and divides by 1000 for µm. Depth is the
section number × 70 nm on RC1. For another volume add `--volume <name>`.

## An interactive view from the SWC skeleton

[navis](https://navis-org.github.io/navis/) reads SWC files and draws them in a web page you can rotate and zoom.

1. Install navis and Plotly, and the package the skeleton script needs:

   % check: run
   ```console
   python -m pip install navis plotly requests
   ```

2. Download {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>` and write the cell's SWC
   ([Get a cell's skeleton](get-a-cell-skeleton.md) explains the file):

   % check: run
   ```console
   python cell_skeleton.py --cell 180 --out .
   ```

3. Start `python` in the folder and paste:

   % check: run
   ```python
   import navis

   cell = navis.read_swc("rc1_cell180.swc", units="nm").convert_units("um")
   print(cell.n_nodes, "nodes,", round(cell.cable_length, 1), "um of cable")
   fig = navis.plot3d(cell, backend="plotly", radius=False, inline=False)
   fig.update_scenes(aspectmode="data")
   fig.write_html("rc1_cell180_3d.html", include_plotlyjs="cdn")
   ```

4. Open `rc1_cell180_3d.html` in a web browser. Drag to turn the cell, scroll to zoom.

`aspectmode="data"` keeps one µm the same length on every axis. The ball is the skeleton's root, the widest location
(on a traced cell, in the soma), drawn at its radius. The page loads Plotly from the internet; without
`include_plotlyjs="cdn"` it works offline but is about 5 MB.

`radius=True` draws each row as a tube of radius `R`. That radius is the largest circle that fits in the process on
one section, so the tubes show where the annotator drew wide or narrow, not the true cross-section.

To draw several cells in one view, read each SWC and pass a list: `navis.plot3d([cell_a, cell_b], ...)`.

## In Tulip

The Morphology TLP file opens in [Tulip](https://tulip.labri.fr/) with every location already placed in 3D, and you
can jump from a node to the same spot in Viking. See
"Open it in Tulip" in [Morphology export fields](../reference/morphology-export-fields.md).

## Reading the picture

- **Jogs between sections** are usually registration's leftover error, not the cell
  ([Corrected positions in exports](../explanation/corrected-positions-in-exports.md)).
- **Flat steps in depth.** Depth comes in 70 nm steps on RC1; a process running along a section has no depth between
  sections.
- **Where the drawing stops** may be where tracing stopped. Tips with an end mark are real ends; the others may not be
  ([Mark the ends of a cell](mark-the-ends-of-a-cell.md)).
- **Missing pieces.** The SWC leaves out locations no link joins to the rest; the Morphology export draws them as
  separate pieces.
- **Synapses are not drawn.** Both routes draw the cell alone. Get its synapses and their positions from
  [Query annotations with OData](query-annotations-with-odata.md).

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| The cell looks tall and thin, or squashed flat | The plot scaled each axis to fill its box | Keep `set_box_aspect` (the script) or `aspectmode="data"` (navis) |
| The cell is a thousand times too big next to other data | The SWC is in nm | `convert_units("um")`, or divide by 1000 |
| `structure <id> has no locations in the Morphology export` | No structure with that ID, or it has no annotations | Check the ID in Viking ([Find a cell](find-a-cell.md)) |
| A handful of points for a synapse ID | A synapse has a few line locations | Use the cell's ID (the synapse's parent) |
| Processes step sideways from section to section | Registered positions | See [Before you start](#before-you-start-which-positions) |
| `ModuleNotFoundError: No module named 'navis'` | navis is installed in another Python | Run `python -m pip install navis plotly` with the same `python` you start |
| A blank page in the browser | The page loads Plotly from the internet and the computer is offline | Write it without `include_plotlyjs="cdn"` |
