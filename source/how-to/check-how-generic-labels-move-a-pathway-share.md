---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/pathway_linked_share.py (pathway_share: Pre linked, Could be pre, Other classes, Pre linked %)"
  - "connectomes-docs:media/scripts/divergence_linked_share.py (divergence_share: Post linked, Could be post, Other classes, Post linked %)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (cell_classes: empty, NULL and doubtful labels become NO_LABEL; matrix_links)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (get_all: OData Structures rows with Label)"
  - "connectomes-docs:media/scripts/case_series.py (memo)"
  - "connectomes-docs:media/scripts/terminal_completeness.py (MIN_RIBBONS)"
  - "connectomes-docs:source/how-to/export-cmp-channel-intensities-per-cell.md (yAC cells GABAergic, GAC and GAC Aii glycinergic)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (StructureTypes, all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureSpatialCaches and Locations of the RodBC and GAC Aii cells; 2026-12-07)"
---

# Check how generic labels (AC, GAC, BC) move a pathway share

Measure a pathway's linked share twice, once with partners labelled only by a broad class that could hide the
pathway's class (`AC`, `GAC`, `BC`) counted as other classes and once with them counted as unlabelled, and report how
far the result moves. The example is the
{term}`convergence` and {term}`divergence` from rod bipolar cells (`RodBC`) to {term}`AII amacrine cell`s
(`GAC Aii`) in RC1. It reads RC1's public OData service; no account and no Viking.

Read [Use the rod bipolar share of AII inputs as the linking rule for convergence](use-the-rod-bipolar-share-of-aii-inputs-as-the-linking-rule-for-convergence.md)
and [Measure divergence with the AII-only share of rod bipolar outputs as the linking rule](measure-divergence-with-the-aii-only-share-of-rod-bipolar-outputs-as-the-linking-rule.md)
first: this page reruns their shares.

## Why generic labels matter

The two scripts sort each synapse by its partner's label:

- A partner labelled with **another class** is known not to be the pathway's class: the synapse is left out of the
  share (`Other classes`).
- A partner with **no label, or a doubtful one** (`GC?`), could be the pathway's class: the synapse counts as not yet
  linked (`Could be pre` or `Could be post`), which lowers the share.

A cell labelled only by a broad class is a labelled class to the scripts, so its synapses are left out. But such a
cell could be of the pathway's class. Counting it as another class makes the share look more complete than it may
be. Which broad labels could hide the class depends on the pathway and on the volume's labelling conventions; RC1's
are an example ([Which labels to trust](../explanation/which-labels-to-trust.md)).

| Generic label | Could hide | Moves |
|---|---|---|
| `BC` (bipolar cell) | a rod bipolar cell | the convergence share (rod bipolar inputs to an AII cell) |
| `AC` (amacrine cell), `GAC` (glycinergic amacrine cell) | an AII cell, which is glycinergic | the divergence share (AII outputs of a rod bipolar cell) |

`yAC` is not in the set: in RC1 it marks GABAergic amacrine cells, which rank high on GABA and low on glycine
([Export molecular (CMP) channel intensities per cell](export-cmp-channel-intensities-per-cell.md)), so a `yAC` cell
cannot be an AII cell. Its synapses stay under other classes.

## 1. Install and download

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`pathway_linked_share.py <../../media/scripts/pathway_linked_share.py>`,
   {download}`divergence_linked_share.py <../../media/scripts/divergence_linked_share.py>`,
   {download}`case_series.py <../../media/scripts/case_series.py>`,
   {download}`inclusion_grid.py <../../media/scripts/inclusion_grid.py>`,
   {download}`terminal_completeness.py <../../media/scripts/terminal_completeness.py>`,
   {download}`odata_snapshot.py <../../media/scripts/odata_snapshot.py>`,
   {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.

## 2. Measure both shares under both readings

Start `python` in the folder and paste. `generic_as_unlabelled` reads the same data but blanks the label of every
cell labelled exactly one of the side's `GENERIC` labels, so the scripts treat those cells as unlabelled. Labels with
a subclass (`GAC Aii`, `AC TH1`) are not touched.

% check: run
```python
from case_series import memo
from compare_cell_class import get_all
from divergence_linked_share import divergence_share
from pathway_linked_share import pathway_share
from terminal_completeness import MIN_RIBBONS

# Per side, the labels that could hide the other end's class: a rod bipolar cell behind BC, an AII cell
# (a glycinergic amacrine cell) behind AC or GAC.
GENERIC = {"convergence": {"BC"}, "divergence": {"AC", "GAC"}}
fetch = memo(get_all)  # one download for all four runs


def generic_as_unlabelled(generic):
    """The same data with every cell labelled exactly one of ``generic`` given no label."""
    def read(path, params=None):
        rows = fetch(path, params)
        if path == "Structures":
            rows = [{**row, "Label": None} if (row.get("Label") or "").strip() in generic else row
                    for row in rows]
        return rows
    return read


sides = [("convergence", pathway_share, "Pre linked %", "Could be pre", "Convergence"),
         ("divergence", divergence_share, "Post linked %", "Could be post", "Divergence")]
for side, share_of, share, could_be, measure in sides:
    rules = {"other classes": share_of("RodBC", "GAC Aii", fetch=fetch),
             "unlabelled": share_of("RodBC", "GAC Aii", fetch=generic_as_unlabelled(GENERIC[side]))}
    a, b = rules.values()
    moved = (b[could_be] - a[could_be]).sum()
    changed = a.index[a[share].fillna(-1) != b[share].fillna(-1)]
    print(f"{side}: {moved:g} sites move to '{could_be}'; share changes on {len(changed)} cells: "
          f"{' '.join(map(str, sorted(changed)))}")
    for name, cells in rules.items():
        whole = cells[(cells["Sections"] >= 100) & (cells["OffEdge"] == 0)]
        if side == "divergence":
            whole = whole[whole["Outputs"] >= MIN_RIBBONS]  # the ribbon cut
        kept = whole[whole[share] >= 70]
        print(f"  generic labels as {name}: {len(kept)} of {len(whole)} cells kept at 70 %, median "
              f"{kept[measure].median():g}, quartiles {kept[measure].quantile(0.25):g} to "
              f"{kept[measure].quantile(0.75):g}")
```

It takes under a minute. The cells kept are whole cells (100 sections or more, nothing off the edge) whose share is
70 % or more, the default cut; on the divergence side they also have at least `MIN_RIBBONS` ribbons drawn
([Check rod bipolar terminal completeness before a rod pathway analysis](check-rod-bipolar-terminal-completeness-before-a-rod-pathway-analysis.md)).
To check another pathway, change the two labels and the `GENERIC` sets: on each side, the broad labels that could
hide the other end's class.

## 3. Read the change

On 2026-12-07:

| | Convergence (35 whole AII cells) | Divergence (36 whole rod bipolar cells with the ribbon cut) |
|---|---|---|
| Sites that move to "could be" | 1 | 10 |
| Cells whose share changes | 1 (cell 410) | 8 |
| Kept at 70 %, generic labels as other classes | 3, median 14 (quartiles 12 to 15.5) | 20, median 3 (quartiles 3 to 5) |
| Kept at 70 %, generic labels as unlabelled | 3, median 14 (quartiles 12 to 15.5) | 19, median 3 (quartiles 3 to 5) |

What the RC1 example shows:

- **Convergence does not move.** One AII input is linked to a cell labelled `BC`; it lowers cell 410's share from
  88 % to 87 %. Cell 410 is off the edge, so no count changes.
- **Divergence moves a little.** RC1 has 43 rod bipolar ribbons linked to cells labelled `AC` and none to `GAC`.
  Most of them are also linked to an AII cell or to an unlabelled cell, so they are already counted; 10 are linked
  only to generic cells and move into `Could be post`. One cell with the ribbon cut drops under 70 % (10959, from
  70 % to 67 %). The median stays at 3 AII cells per rod bipolar cell.
- **Small terminals move most.** Cell 10826 has 14 ribbons drawn; its share falls from 78 % to 58 %. The ribbon cut
  already leaves such cells out.

## 4. Report it

1. **Report the share under both readings** when they differ: the cells each keeps and the median, as in step 3.
2. **Say which you used** in the methods, e.g. "partners labelled only as amacrine or glycinergic amacrine (`AC`,
   `GAC`) were counted as possible AII cells".
3. **Worth a look in Viking** when a few cells decide the result: list the generic partners of the cells near the
   cut and have them classified
   ([List the generic-labelled partners to check in Viking for cells near a cut](list-the-generic-labelled-partners-to-check-in-viking-for-cells-near-a-cut.md),
   [Match an unlabelled cell to a class](match-an-unlabelled-cell-to-a-class.md)).

## Read it with care

- **Exact labels only.** `GENERIC` matches the whole label; a label such as `AC TH1` names a class and is not
  touched. List the labels your volume uses for a broad class before choosing the sets, and leave out a broad label
  that can't be the class (`yAC` for an AII cell).
- **Counted as unlabelled is the worst case.** It assumes every generic partner could be the pathway's class. The
  truth lies between the two readings.
- **Counts are lower bounds.** Only linked synapses count, as on the two pages this one reruns.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'terminal_completeness'` (or another script) | A script is missing from the folder | Download every script in step 1 |
| `ValueError: no linked synapse from a cell labelled 'RodBc' onto one labelled 'GAC Aii'; labels must match exactly, including case and spaces` | A label is misspelled | Labels are case- and space-sensitive |
| Both readings give the same numbers | No partner of the pathway carries a label in `GENERIC` | Check the labels the pathway's partners carry; nothing else to do |
| The cells or numbers differ from this page | Annotators have traced, linked and classified more since 2026-12-07 | Nothing: the code reads the current data |
