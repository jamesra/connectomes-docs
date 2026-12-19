---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/z_truncation.py
  - connectomes-docs:media/scripts/compare_cell_class.py (class_cells, tracing_extent, contact_counts, CONTACTS)
  - connectomes-docs:media/scripts/ipl_depth.py (load_ipl, IPL.depth)
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Radius: half the length of a line, sqrt(area / pi) of a shape with an area)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (sections and their tilesets; 2026-12-06)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Locations per section; INL-IPL and IPL-GCL boundary markers; Structures, Locations, StructureSpatialCaches and child Structures of every cell labelled RodBC, GC and GAC Aii; 2026-12-06)"
---

# Check how truncation at the top and bottom of the volume biases per-cell measures

Find out which cells of one RC1 class are cut by the volume's first or last section, what that removes from them,
and whether a per-cell measure (soma size, contacts, sections traced) differs between cut and whole cells. The
script reads RC1's public OData service and volume description; no account and no Viking.

RC1's sections run parallel to the retinal layers, so its depth (Z) runs across them. The electron micrographs are
sections 1 to 371, 70 nm each: 26 µm of retina. Section 1 lies in the {term}`INL`, the {term}`IPL` lies
in the middle (its INL side near section 100, its GCL side near section 320, varying across the volume), and section
371 lies in the {term}`GCL` (positions from the IPL boundary markers; see
[Place cells by depth in the retina](place-cells-by-depth-in-the-retina.md)). Everything outside that slab is
missing: the outer retina with the photoreceptors and the bipolar cells' dendrites, the upper part of the INL, and
the ganglion cells' axons. A cell whose soma or processes reach section 1 or 371 is cut, and every count or size
measured on it is a lower bound.

The lateral edge cuts cells too; that is [Check for edge effects](check-for-edge-effects-by-distance-from-the-volume-edge.md).
Section 0 holds only light-microscopy (CMP) channels ([View molecular channels](view-molecular-channels.md)), so
the script reads the ends from the volume description rather than from the annotations.

## What the script measures

For every cell of the class, one row:

| Column | Means | Why it matters |
|---|---|---|
| `MinZ`, `MaxZ`, `Sections` | First and last section the cell was traced on | A cell spanning few sections is a fragment |
| `ReachesFirst`, `ReachesLast` | Its tracing reaches section 1 or 371 | Part of the cell may lie beyond |
| `Soma_um`, `SomaZ` | Radius and section of its widest circle or outline (its soma, if traced to it). Lines and points do not count: a line's stored radius is half its length | The soma measures under test |
| `SomaToEnd_um` | How far that location lies from the nearer end, along Z | |
| `SomaCut` | The end is nearer than the soma's radius: part of the soma is beyond it | Soma volume and surface are lower bounds |
| `SomaOnEnd` | The widest circle is on the end section itself | The true widest section may be beyond the volume: the radius is a lower bound too |
| `TracedFromIPLDepth`, `TracedToIPLDepth` | IPL depth (0 at the INL, 1 at the GCL) of the cell's first and last section, under its soma | Which strata were traced |
| `FirstIPLDepth`, `LastIPLDepth`, `IPL in volume %` | IPL depth of the volume's two ends under the soma, and the share of the IPL between them | Whether the volume holds the whole IPL there |
| `Locations`, `Contacts` | How much of the cell was annotated (contacts: synapses and gap junctions) | |

The summary gives medians by group, over the cells traced to a soma (widest circle 2 µm or more): soma and span
inside the volume, soma cut, widest circle on an end, reaching each end, and stopping on an inner section where the
tracing of at least a tenth of the class's cells ends.

## Run it for one class

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`z_truncation.py <../../media/scripts/z_truncation.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.
3. Run it for rod bipolar cells:

   % check: run
   ```console
   python z_truncation.py --label RodBC --out . --figure
   ```

   It reads the volume's sections, the class's locations and contacts and the IPL markers (under a minute), prints
   the summary and writes `rc1_RodBC_z.csv` (one row per cell) and `rc1_RodBC_z.png`.

The script keeps only cells whose label is exactly what you typed (OData's `Label eq` ignores case).

## Read the result

```{figure} ../_static/figures/z-truncation/rc1_RodBC_z.png
:alt: Two panels. Top, a scatter of soma radius against the distance of the soma's widest circle from the nearer end of the volume, with a dashed diagonal where distance equals radius; almost every point is an orange square near the end, left of the diagonal. Bottom, one horizontal line per rod bipolar cell from its first to its last section; most are orange and start at the first section, with the soma at or near the start.
:width: 90%

RC1 rod bipolar cells: soma radius against the soma's distance from the nearer end of the volume (top), and each
cell's span of sections with its soma (bottom), from `z_truncation.py --label RodBC --figure` (RC1 OData,
2026-12-06).
```

Text version: top, soma radius runs from about 2 to 4 micrometres; almost every orange square is between 0 and 1.6 micrometres from the end, and three green circles lie beyond 4 micrometres. Bottom, the depth axis runs from 0 to 26 micrometres; most lines run to about 20 to 26 micrometres and a group stops at the dotted purple line for section 305; a few short green lines near the right are fragments.

What the RC1 example showed (2026-12-06):

- **Every rod bipolar soma is cut at the top.** Of 69 cells traced to a soma, 66 have part of the soma above
  section 1, and 21 have their widest circle on section 1 itself. Their median radius (2.9 µm) is a lower bound:
  the soma's widest section may be above the volume. Only one rod bipolar cell has its soma and span inside. A
  comparison of soma size between rod bipolar cells and a class whose somata lie deeper in the INL would compare
  cut with whole somata.
- **Their dendrites are not in the volume at all.** The rod bipolar dendrites lie in the outer plexiform layer, above
  section 1. Rod inputs, dendritic field and dendritic cable cannot be measured in RC1; the axon terminals in the IPL
  can, and `TracedToIPLDepth` (median 1.0) shows the cells were traced to the GCL side of the IPL.
- **Ganglion cells are cut at the bottom** (`--label GC`): 18 of the 22 cells labelled `GC` and traced to a soma
  reach section 371, and 19 have part of the soma below it. Their axons, which leave through the GCL, are outside.
  103 of the 124 cells labelled `GC` have no soma (one of them, cell 163212, has no locations at all).
- **AII amacrine cells mostly sit inside** (`--label "GAC Aii"`): their somata lie at the INL side of the IPL. 25
  of 39 have soma and span inside; 12 have part of the soma above section 1, where the INL side of the IPL comes
  close to the top of the volume. Their widest circles are not smaller (median radius 5.1 µm against 4.5 µm), so
  for AII cells the cut touches the soma's far side, not its widest part.

## Check the inner stops

The script also reports inner sections where the tracing of many cells of the class ends. In RC1 that is
**section 305**: annotation drops to about a quarter of its density after it, and sections 309 to 311 are missing.
Tracers' notes record it ("lost over 305/306 here", cell 180). For a cell whose tracing stops there, the volume is
not the limit; the tracing is. Read `TracedToIPLDepth` for those cells: in RC1 it is about 1.0 under the AII and rod
bipolar somata that stop at 305, so their IPL arbors are traced to the GCL side, and what is missing is below the
IPL. For a class that reaches deeper (ganglion cells), a stop at 305 removes part of the cell. See
[Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md).

## What to do with cut cells

| Measure | Cut cells | What to do |
|---|---|---|
| Soma size (radius, area, volume) | Lower bound when `SomaOnEnd`; volume and surface low when `SomaCut` | Compare only cells with `SomaCut` false, or report the cut ones apart |
| Counts on the soma (somatic synapses) | Low when `SomaCut` | Same: compare only cells with `SomaCut` false |
| Contacts, cable or partners of a process that leaves through an end | Low; the rest is not in the data | Count only within the strata the volume holds for every cell (e.g. IPL depth 0 to 1), and say so |
| Measures inside the IPL | Not cut while `IPL in volume %` is 100 | Pool; check that column first |
| Soma position seen en face (X, Y) | Usually right, from the circles inside | Use; the circles inside the volume still sit over the soma |
| Cell type | Features beyond the ends (outer dendrites, axon) are missing | Type from what is inside: stratification, IPL partners, CMP ([Match an unlabelled cell to a class](match-an-unlabelled-cell-to-a-class.md)) |

Decide which cells to keep before you compute the measure, write the rule down, and report how many it dropped
([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)).

## Use it in Python

Start `python` in the folder and paste:

% check: run
```python
from z_truncation import groups, z_table

cells = z_table("RodBC")
print(groups(cells))
whole = cells[(cells["Soma_um"] >= 2) & ~cells["SomaCut"]]
print(len(whole), "rod bipolar cells with the whole soma inside the volume")
```

`z_table(label)` returns the per-cell table, indexed by cell ID; `groups(table)` the summary.

## Limits

- **The soma is the widest circle or outline.** For a cell traced without its soma, that shape is a process, and its
  `SomaCut` means nothing. The summary leaves out cells whose widest circle is under 2 µm, but a thick process can
  pass that.
- **Z is the section number times 70 nm.** Sections compress and vary in thickness, so distances along Z are good to
  a few tenths of a micrometre.
- **IPL depths are fitted surfaces.** Where boundary markers are far away, the depth is a guess (`ipl_depth.py`
  reports `NearestMarker_um`).
- **"Reaches" means within one section.** A process that stopped one section before the end for another reason
  counts as reaching it. Open the cell in Viking when it matters.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `z_truncation.py: error: no cell is labelled '<label>'; labels are case- and space-sensitive` | The label is not spelled as in RC1 | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md); quote labels with spaces |
| A group row is all `NaN` | No cell with a soma is in that group | Expected (e.g. no AII cell reaches the last section) |
| `ModuleNotFoundError: No module named 'ipl_depth'` | A shared script is not in the folder | Download all three scripts into one folder (step 2) |
| `requests.exceptions.HTTPError: 5xx` | The OData server or the volume host is busy | Run again |
