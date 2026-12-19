---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/cell_skeleton.py
  - "Viking:AnnotationInterfaces/LocationType.cs"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/LocationLink.sql"
  - "Viking:Servers/DataExport/Controllers/MorphologyController.cs (TLP and JSON only; no mesh or SWC route)"
  - "Viking:Documentation/source/export/odata.rst (links the old Python 2 CreateSWC.py example)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(), Structures(180), Structures(180)/Locations, Structures(180)/LocationLinks; 2026-12-06)"
---

# Get a cell's skeleton in Python

Write one cell's traced skeleton as an [SWC file](https://swc-specification.readthedocs.io/) in nanometres, for
{term}`NEURON`, [navis](https://navis-org.github.io/navis/), Vaa3D or your own analysis. The script reads the volume's public
OData service for the cell's locations and links and the section-correction service for their corrected positions; it needs
no Viking.

A Viking cell is a set of {term}`location`s, one shape per {term}`section`, joined by {term}`location link`s. That
graph is the skeleton. The script writes one SWC row per location, in {term}`volume space`, with the links as parent
pointers. It does not smooth, resample or add points: each row is something an annotator drew. Why volume space and
how the units work is in [How annotations are stored](../explanation/annotation-data-model.md#mosaic-space-and-volume-space).

## Write the SWC

1. Install the one package the script needs:

   % check: run
   ```console
   python -m pip install requests grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>` into a folder and open a terminal
   there.
3. Run it with the cell's ID (cell 180 is a CBb6 ON cone bipolar cell in RC1):

   % check: run
   ```console
   python cell_skeleton.py --cell 180 --out .
   ```

   It makes a handful of requests and finishes in seconds. It prints the number of rows, the cable length, how many tips
   have no end mark, and what it left out, then writes `rc1_cell180.swc` and `rc1_cell180_nodes.csv`.

For another RC1 cell, change `--cell`. For another volume, call `cell_skeleton(cell, out_dir, volume="<name>")` from
Python.

## What is in the file

| Column | Holds |
|---|---|
| `n` | Row number, 1 to N, parents before children, depth first (each unbranched run of rows is consecutive). |
| `T` | `1` on the root, `0` (undefined) on every other row. Viking does not record which processes are axon or dendrite; set the types yourself if your tool needs them. |
| `x`, `y` | The corrected position of the location in volume space, in nanometres (the service's answer). |
| `z` | Section number `Z` × the section thickness from `Scale()` (70 nm on RC1). |
| `R` | Radius in nm, measured on the volume-space shape (below). |
| `P` | Parent row, `-1` for the root. |

Units are nanometres throughout. NEURON and most SWC tools expect micrometres: divide `x`, `y`, `z` and `R` by
1000. The `#` header lines record the source, the date, the scale and everything left out. One of them,
`# scale_nm: xy=2.176 z=70.0` on RC1, is the scale for programs: `swc_scale` in `cell_skeleton.py` reads it. The soma spans many rows
(one per section): only the root has type 1. For a simulator, merge the other soma rows into the root, or NEURON
counts the soma's membrane twice; [Open a cell's skeleton in a neuron
simulator](open-a-cells-skeleton-in-a-neuron-simulator.md) does this.

`rc1_cell180_nodes.csv` maps each row back to Viking: the location ID (type it into Viking to go there), the section,
the shape type, the number of child rows, and any end mark (`Terminal`, `OffEdge`, `Untraceable`,
`Varicosity Cap`).

### Radius

The radius depends on the shape the annotator drew:

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/cell_skeleton.py
:language: python
:start-after: "# [radius]"
:end-before: "# [/radius]"
```

A circle is the largest circle that fits inside the process on that section, so `R` estimates the process's
half-thickness, not its cross-section. The stored `Radius` field is in mosaic pixels; the volume-space radius differs
from it by the registration's local stretch, usually a few per cent.

A point annotation has no size (radius 0). The script gives each one the mean radius of its nearest neighbours that
have a size, and the SWC header says how many radii were filled this way. Leave those rows out of any calibre
measurement.

### Root and tree

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/cell_skeleton.py
:language: python
:pyobject: build_tree
```

The root is the widest location of the largest linked piece, which on a traced cell is in the soma. Check it in
Viking from the nodes table (row 1) before you rely on it, for example when the soma lies outside the volume.

## Check the file

The script refuses to write a file that is not one valid tree: row numbers 1 to N, exactly one root, every parent an
earlier row, every radius a positive number. To load it yourself and convert to micrometres, start `python` in the
folder and paste:

% check: run
```python
import csv
rows = [line.split() for line in open("rc1_cell180.swc") if not line.startswith("#")]
um = [(int(n), int(t), float(x) / 1000, float(y) / 1000, float(z) / 1000, float(r) / 1000, int(p))
      for n, t, x, y, z, r, p in rows]
assert sum(1 for row in um if row[6] == -1) == 1
print(len(um), "rows; root at", um[0][2:5], "um, radius", um[0][5], "um")
```

## What the skeleton can and can't tell you

- **It is as complete as the tracing.** A tip without an end mark may be where tracing stopped, not where the cell
  ends. The script counts those tips; look at them in Viking (nodes table, `Children` 0 and no `EndMark`) before you
  measure branch counts or cable length. Many older RC1 tracings never set end marks, so a high count is common.
- **Unlinked pieces are left out.** Locations of the cell that no link joins to the main piece (a fragment traced
  separately, a gap over a missing section) are listed in the header, not written. They are part of the cell; the
  links to join them are missing.
- **Loops are cut.** A link that would close a loop is listed in the header and dropped, because SWC holds a tree.
- **Cable length includes in-plane jitter.** Each section's circle is placed by hand, so the path zig-zags a little;
  the length is an upper estimate along the traced path.
- **Depth is quantized.** `z` is the section number × 70 nm; a process running in the section plane gets no depth
  between sections.
- **Positions follow the current registration.** They are the volume-space cache; after a re-registration they move
  with the tissue once the cache is refreshed.

## Meshes

No public service exports a cell's surface mesh today; the Morphology export
([Export annotations](export-annotations.md), Other formats) is a skeleton in Tulip format. To get a surface, build
one from the SWC in your tool (for example navis or NEURON draw tubes of radius `R` along it).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `requests.exceptions.HTTPError: 404 Client Error` | No structure with that ID | Check the ID in Viking or with `Structures(<id>)` in [Query annotations with OData](query-annotations-with-odata.md) |
| `ValueError: structure <id> has no locations` | The structure has no annotations | Check the ID; use the cell's ID |
| A short file for a synapse ID | The script writes any structure's skeleton; a synapse has a few line locations | Use the cell's ID (the synapse's `ParentID`) |
| Part of the cell missing from the SWC | The cell is in several unlinked pieces | The header lists each piece with a location ID; open it in Viking and ask an annotator to link it |
| NEURON shows a cell 1000 times too big | The file is in nm | Divide `x`, `y`, `z`, `R` by 1000 |

## Replaces

This replaces the Python 2 `CreateSWC.py` example of the `py-connectome-analysis` package, linked from the old Viking
documentation page `export/odata.rst`.
