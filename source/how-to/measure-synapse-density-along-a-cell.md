---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/synapse_density.py
  - connectomes-docs:media/scripts/cell_skeleton.py
  - connectomes-docs:media/scripts/ipl_depth.py
  - connectomes-docs:media/scripts/compare_cell_class.py
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (Terminal, OffEdge)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/LocationLink.sql"
  - "Rehearsal 2026-12-12, RC1 OData after the volume-position update: synapse_density.py --cell 518 --cell 10632 --depth, and --label RodBC --depth-range 0.6 1.2 --figure (figure redrawn)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures labelled RodBC, cells 518 and 10632: Locations, LocationLinks, child Structures and their Locations, NetworkLinks(IDs=[...],Hops=0); INL-IPL and IPL-GCL boundary markers; 2026-12-06)"
  - "Papers:21311605.pdf (Anderson et al. 2011, Molecular Vision: rod bipolar cell 518)"
---

# Measure synapse density along a cell

Count a cell's synapses per µm of traced process, from its {term}`skeleton`, and check how far the tracing supports
the number. The script reads RC1's public OData service; no account and no Viking.

A count of synapses per cell depends on how much of the cell was traced. A density (contacts per µm of cable) does
not, as long as the annotator marked the synapses on every stretch of process they traced. The script gives the
density and three controls for that "as long as".

## Measure two cells

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it for two rod bipolar cells. Cell 518 is the rod bipolar cell whose input the RC1 paper followed to trace
   AI amacrine cell 4943 (Anderson et al. 2011, in [Example volumes](../reference/example-volumes.md)); cell 10632
   is another one:

   % check: run
   ```console
   python synapse_density.py --cell 518 --cell 10632 --depth --out .
   ```

   It finishes in seconds. It prints one table per cell and scope, then the density per {term}`inner plexiform layer`
   depth bin, and writes three CSV files named after the cells.

## What the script does

1. **Skeleton.** It joins the cell's {term}`location`s by their {term}`location link`s, as
   [Get a cell's skeleton](get-a-cell-skeleton.md) does, and keeps the largest linked piece. Each link is one
   segment of cable; the cable length is the sum of the segment lengths in {term}`volume space`, in µm.
2. **Contacts.** Every child structure of a contact type (ribbon, conventional and BC conventional synapses,
   postsynaptic sites, gap junctions) is placed at the mean position of its shapes, and assigned to the nearest
   point of the nearest segment.
3. **Density.** Contacts of each type on the counted cable, divided by the cable length.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/synapse_density.py
:language: python
:start-after: "# [density]"
:end-before: "# [/density]"
```

## Read the result

`rc1_<cells>_density.csv` has two rows per cell:

| Column | Means |
|---|---|
| `Scope` | `all`: the whole linked skeleton. `trimmed`: the same, without the cable within `--trim` µm (default 2) of an unmarked tip, and the contacts on it. |
| `Cable_um` | Cable length counted, µm. |
| `Locations`, `LeftOutLocations` | Locations of the cell, and those on unlinked pieces (not in the skeleton). |
| `Tips`, `UnmarkedTips` | Ends of the skeleton, and those with no {term}`end mark`. |
| `OnUnlinkedPiece` | Contacts nearer to an unlinked piece than to the skeleton. Not counted. |
| `OffSkeleton` | Contacts more than `--max-gap` µm (default 1) outside the process they are nearest to. Not counted. |
| `<type>`, `<type> /um` | Contacts of that type on the counted cable, and per µm. |
| `Linked %` | Share of the counted contacts linked to a partner. |

`rc1_<cells>_contacts.csv` has one row per contact, with its structure `ID` (open it in Viking with
[Find a cell](find-a-cell.md)), `Gap_um` (distance outside the process surface: about 0 on the membrane),
`NearUnmarkedTip` and `OnUnlinkedPiece`. `rc1_<cells>_density_by_depth.csv` has the cable and contacts per IPL depth
bin of 0.1 (0 at the INL border, 1 at the GCL border; [Place cells by depth in the
retina](place-cells-by-depth-in-the-retina.md) explains the depth).

## Use the controls

**Restrict to the part of the cell that makes the contacts.** A rod bipolar cell's ribbons are on its axon terminal
near the ganglion cell layer; its dendrites and axon add cable with no ribbons. Use the depth table to see where the
contacts are, then count only that range. Start `python` in the folder and paste:

% check: run
```python
import pandas as pd
depth = pd.read_csv("rc1_cell518_10632_density_by_depth.csv")
terminal = depth[depth["Bin"] >= 0.6].groupby("Cell")[["Cable_um", "Ribbon Synapse", "Postsynapse"]].sum()
terminal["Ribbons /um"] = (terminal["Ribbon Synapse"] / terminal["Cable_um"]).round(3)
print(terminal)
```

From the command line, `--depth-range 0.6 1.2` does the same for the density table.

**Check that the contacts were annotated.** Both cells have a terminal's worth of cable, but cell 10632 has almost no
ribbons on it. That is not biology: its terminal was traced for shape and its synapses were never marked. The
density of such a cell is not a low density, it is a missing measurement. Run the whole class and look for the
cells that fall away from the rest:

% check: skip runs for about 4 minutes over every RodBC cell; the two-cell command above runs the same code
```console
python synapse_density.py --label RodBC --depth-range 0.6 1.2 --out . --figure
```

```{figure} ../_static/figures/synapse-density/rc1_RodBC_density.png
:alt: A scatter plot with one hollow circle per RC1 rod bipolar cell. The horizontal axis is the traced cable between IPL depths 0.6 and 1.2 in micrometres, from 0 to about 210; the vertical axis is the number of ribbon synapses on that cable, from 0 to about 40. The circles form two groups over the same range of cable, about 50 to 125 micrometres: an upper group with roughly 15 to 40 ribbons, and a lower group along the bottom with fewer than 10, many with none. A few cells with longer cable and few ribbons sit to the right.
:width: 90%

Ribbon synapses against traced terminal cable for every RC1 cell labelled `RodBC`, from
`synapse_density.py --label RodBC --depth-range 0.6 1.2 --figure` (RC1 OData, 2026-12-12).
```

Cells in the lower group have the cable of a rod bipolar terminal and few or no ribbons. Open two or three in
Viking before you decide: if the ribbons are visible in the image but not annotated, leave those cells out of the
density, and say in your methods which cells you left out and why. Where annotators set a `DONE`
{term}`status tag` it helps, but many RC1 cells have none: check by eye
([Which labels to trust](../explanation/which-labels-to-trust.md)).

**Compare `all` with `trimmed`.** The trimmed scope leaves out the cable next to tips with no end mark, where
tracing may have stopped part-way. If the density barely changes, unfinished tips are not biasing it. If it rises
when the tips are left out, as for cell 518, the cable near the tips has fewer contacts: either the annotator
stopped marking synapses before stopping tracing, or the fine terminal branches really carry fewer. Look at a few
tips in Viking (`NearUnmarkedTip` in the contacts table) to tell which. Older RC1 tracings rarely set end marks, so
`UnmarkedTips` is usually most of `Tips`; set `--trim 0` to switch the control off.

**Look at what was left out.** `OnUnlinkedPiece` counts contacts on parts of the cell that no location link joins
to the rest. On cell 518 those pieces carry part of the axon terminal; until an annotator links them, the density
describes the linked part only. [Get a cell's skeleton](get-a-cell-skeleton.md) lists each piece with a location ID
to open in Viking.

## What the result means for the circuit, and what it cannot show

A rod bipolar cell passes the rod signal to AII and other amacrine cells through ribbon synapses on its axon terminal
near the ganglion cell layer, each ribbon facing the paired postsynaptic processes (the `Postsynapse` columns).
Cell 518 is the cell followed in that way in Anderson et al. 2011
([PMID 21311605](https://pubmed.ncbi.nlm.nih.gov/21311605/)). A ribbon density per µm of terminal cable is the
cell's output sites per unit of process: it lets you compare how densely different rod bipolar cells are wired to
their targets, and say whether a cell was traced and annotated well enough to be in that comparison. The depth table
shows that the sites of cell 518 lie in the inner IPL, where the paper places the rod bipolar terminals.

It does not show:

- **How much signal a cell sends.** A ribbon count is not a release rate; the sites differ in size, and the density
  says nothing about which partners they reach (use the links for that).
- **Anything about a cell whose contacts were not annotated.** Cell 10632 has the cable of a terminal and almost no
  ribbons: that measures the annotation, not the cell.

## Limits

- **Cable length is an upper estimate.** Each section's shape is placed by hand, so the path zig-zags a little
  between sections ([Get a cell's skeleton](get-a-cell-skeleton.md), "What the skeleton can and can't tell you").
- **A contact's position is the centre of its shapes**, so a contact is counted on the segment nearest that centre.
  On a thick process `Gap_um` can be a little below 0 or above it; `--max-gap` only removes contacts far off.
- **Only annotated contacts count.** The density is a lower bound wherever annotators did not mark every synapse,
  which the controls above help you find but cannot fix.
- **Densities of different contact types are not comparable** without checking that each type was annotated with
  the same care: a cell can have every ribbon marked and few of its postsynaptic sites.

Record the date you ran it, the cells you kept and the options you used
([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'cell_skeleton'` (or `ipl_depth`, `compare_cell_class`) | A shared script is not in the folder | Download all four scripts into one folder (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs it | `python -m pip install matplotlib`, or run without `--figure` |
| `requests.exceptions.HTTPError: 404 Client Error` | No structure with that ID | Check the ID in Viking or with [Query annotations with OData](query-annotations-with-odata.md) |
| `Cable_um` 0 and empty densities | The ID is a synapse or a one-location structure, or its locations are not linked | Use the cell's ID (a synapse's `ParentID`); check the cell with [Get a cell's skeleton](get-a-cell-skeleton.md) |
| `error: no cell is labelled '<label>'` | No cell carries that label exactly | Labels are case- and space-sensitive; see [Which labels to trust](../explanation/which-labels-to-trust.md) |
