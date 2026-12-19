---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/contacts_on_cell.py
  - connectomes-docs:media/scripts/synapse_density.py (load_skeleton, MAX_GAP_UM, CellSkeleton)
  - connectomes-docs:media/scripts/cell_skeleton.py (volume_radius_px, build_tree)
  - connectomes-docs:media/scripts/compare_cell_class.py (CONTACTS, class_cells, chunks, get_all)
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; every cell labelled GAC Aii: Locations with VolumeShape, LocationLinks, child Structures of the five contact types and their Locations, NetworkLinks(Hops=0); Structures(175135, 166221)/Locations; 2026-12-07)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# Check that a cell's synapses and gap junctions lie on its traced cable

Measure, for every synapse, postsynaptic site and gap junction of an RC1 cell or class, how far it lies from its
parent cell in 3D, and list the ones that lie off the cell or on a piece the skeleton leaves out. The script reads
RC1's public OData service; no account and no Viking.

In Viking a contact is a {term}`child structure` of the cell it sits on, drawn on that cell's membrane
([Annotation data model](../explanation/annotation-data-model.md)). So each of its {term}`location`s should touch
a location of the cell. When one does not, two things can be wrong:

- **The contact has the wrong parent, or the cell was not traced there.** If the contact is linked, the
  connectivity matrix counts a connection on the wrong cell, or on a part of the cell nobody traced.
- **The contact is on a piece of the cell that no {term}`location link` joins to the rest.** It is on the cell,
  but every measure built on the {term}`skeleton` (an SWC file, distance along the cable, synapse density) leaves
  it out.

Run this before any analysis that places contacts on cells. To check one cell while you trace it, the annotator's
version is [Check your own cell before you tag it done](check-your-own-cell-before-you-tag-it-done.md).

## What the script measures

For each location of each contact, `contacts_on_cell.py` takes two distances, in µm in {term}`volume space`, with
Z as the section number times the section thickness from the volume's `Scale()`:

| Distance | Means |
|---|---|
| `ToCell_um` | Outside the surface of the nearest location of the cell, or of the nearest point of the linked cable between two locations, whichever is closer. About 0 on the membrane; below 0 inside a thick process. |
| `ToCable_um` | The same, but to the linked cable only: the skeleton of [Get a cell's skeleton](get-a-cell-skeleton.md), without the unlinked pieces. |

A contact takes the values of its worst location, so one stray location on a long gap junction is enough to flag
it. A location's surface is its circle, or the circle of the same area for an outline. The flag uses one threshold,
`--max-gap` (default 1 µm, as in [Measure synapse density along a cell](measure-synapse-density-along-a-cell.md)):

| `Status` | When | What it means |
|---|---|---|
| `on the cable` | Both distances within 1 µm | The contact is where it should be. |
| `on an unlinked piece` | Only `ToCable_um` over 1 µm | On the cell, but not on its skeleton. |
| `off the cell` | `ToCell_um` over 1 µm | Not on any traced part of the cell. |

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/contacts_on_cell.py
:language: python
:start-after: "# [check]"
:end-before: "# [/check]"
```

## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`contacts_on_cell.py <../../media/scripts/contacts_on_cell.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Check two AII amacrine cells:

   % check: run
   ```console
   python contacts_on_cell.py --cell 514 --cell 410 --out .
   ```

   It takes about 15 seconds. It prints the contacts of each status per cell, then every flagged contact, farthest
   first, and writes `rc1_cell514_410_contacts_on_cell.csv`.

4. Check a whole class:

   % check: skip runs for about 3 minutes over every GAC Aii cell; the two-cell command above runs the same code
   ```console
   python contacts_on_cell.py --label "GAC Aii" --out . --figure
   ```

   It writes `rc1_GAC_Aii_contacts_on_cell.csv` and `rc1_GAC_Aii_contacts_on_cell.png`.

## Read the result

```{figure} ../_static/figures/contacts-on-cell/rc1_GAC_Aii_contacts_on_cell.png
:alt: A histogram of contacts against the worst distance of each contact outside its parent cell, in micrometres from minus 1 to about 11, on a log count axis from 1 to about 2000. A dashed line marks 1 micrometre. Dark blue bars for contacts on the cable form a narrow peak centred on 0 that falls off by 1 micrometre. Purple bars for contacts on an unlinked piece lie under the same peak. Orange bars for contacts off the cell start at 1 micrometre, with a few contacts each up to about 4 micrometres and two near 10 and 10.5.
:width: 90%

Every contact of every RC1 cell labelled `GAC Aii` by its worst distance outside the cell, coloured by status, from
`contacts_on_cell.py --label "GAC Aii" --figure` (RC1 OData, 2026-12-07).
```

What RC1 gave for `GAC Aii` (2026-12-07): 6,765 contacts on 73 cells. Half lie within 0.01 µm of the cell surface
and 99 % within 0.85 µm.

| `Status` | Contacts | Linked | Cells with any |
|---|---|---|---|
| `on the cable` | 6,192 | 4,477 | |
| `on an unlinked piece` | 523 | 308 | 26 |
| `off the cell` | 50 | 32 | 26 |

The CSV has one row per contact. `Child` is the contact's structure ID and `WorstLocation` the location to open in
Viking (**Annotation → Go to Location ID**, **F12**). `Section` is the section of that location, and `SectionsToCell`
how many sections lie between it and the cell's nearest location.

Three patterns cover most flagged rows:

- **A stray location.** Contact 175135 on cell 410 has two locations on sections 57 and 58, on the cell, and a
  third on section 1, 116 sections and 10.6 µm away. The contact is real; one location of it is not.
  `SectionsToCell` far above the contact's own span of sections points to this.
- **A section the cell was not traced on.** Seven of the 50 flagged contacts, on cells 514 and 2610, have their
  worst location on section 106. Cell 514 has 3 locations on section 106 and 11 or more on each of sections 103,
  104, 105 and 107, so the contacts there have no cell to touch. The contact may be right and the cell incomplete: add the
  missing locations ([Recognise damaged and missing sections while tracing](recognise-damaged-and-missing-sections-while-tracing.md)).
  When several flagged contacts share one section, look at that section first.
- **Off by a few µm on the same section** (`SectionsToCell` 0 to 2). Either the contact sits on a neighbouring
  cell's membrane (a wrong parent) or the cell's location there is too small. Look in Viking.

`on an unlinked piece` rows are not errors in the contact. They say the cell's tracing is in pieces: the contact
will be missing from skeleton measures until the pieces are linked ([Get a cell's skeleton](get-a-cell-skeleton.md)
lists each piece).

## Use it in an analysis

1. **Run it on every class you analyse.** Keep the CSV with your results.
2. **Leave out `off the cell` contacts** from per-cell counts and from the connectivity matrix, or fix them first.
   Say how many you left out ([Make an analysis reproducible](make-an-analysis-reproducible.md)). Start `python` in
   the folder and paste:

   % check: run
   ```python
   import pandas as pd
   table = pd.read_csv("rc1_cell514_410_contacts_on_cell.csv", index_col="Child")
   off = table[table["Status"] == "off the cell"]
   print(off.groupby(["Cell", "Linked"]).size())
   keep = table.drop(off.index)
   print(keep.groupby(["Cell", "Contact"]).size().unstack(fill_value=0))
   ```

3. **Use `on an unlinked piece` to decide which measure to trust.** A count of contacts per cell includes them; a
   density or a distance along the cable does not. If a cell has many, link its pieces before measuring it.
4. **Report the flagged rows to the annotators** who own the cells, with the location IDs
   ([Find and fix common tracing mistakes](find-and-fix-common-tracing-mistakes.md) and
   [Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md)
   show the fixes).

## Limits

- **1 µm is a choice.** On RC1 almost every contact lies within it; on a volume with thicker processes or coarser
  sections, plot the distances (`--figure`) and set `--max-gap` above the main peak.
- **Circles for outlines.** An outline is measured as the circle of the same area, so a contact on the far end of
  a long, thin outline can read as outside it.
- **A contact on the right cell can still be wrong.** The check finds contacts away from their cell, not contacts
  of the wrong type or with a wrong partner ([Check that both halves of a gap junction agree](check-that-both-halves-of-a-gap-junction-agree.md)).
- **Positions are the stored volume positions.** After registration work they can be stale
  ([Update volume positions](update-volume-positions.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `error: give --cell or --label` | Neither was given | Add `--cell <ID>` or `--label "<label>"` |
| `ModuleNotFoundError: No module named 'synapse_density'` (or `cell_skeleton`, `compare_cell_class`) | A helper script is not in the folder | Download all four scripts into one folder (step 2) |
| `requests.exceptions.HTTPError: 404 Client Error` | No structure with that ID | Check the ID with [Find a cell](find-a-cell.md) |
| `0 contacts` for a cell | The ID is a contact or another child, or the cell has no contacts | Use the cell's ID (a contact's `ParentID`) |
| Every contact `on an unlinked piece` | The cell's locations are not linked at all | Link them, or read `ToCell_um` only |
