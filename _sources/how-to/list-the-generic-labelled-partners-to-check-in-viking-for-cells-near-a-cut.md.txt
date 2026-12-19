---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/divergence_linked_share.py (divergence_share: Post linked, Could be post, Post linked %)"
  - "connectomes-docs:media/scripts/pathway_linked_share.py (pathway_share: Pre linked, Could be pre, Pre linked %)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links with min_cells=1: every label its own class; doubtful labels become NO_LABEL)"
  - "connectomes-docs:media/scripts/gap_junction_halves.py (first_locations: the lowest location ID of each structure)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (get_all, tracing_extent)"
  - "connectomes-docs:media/scripts/convergence.py (MIN_LINKED 70, MIN_SECTIONS 100)"
  - "connectomes-docs:media/scripts/terminal_completeness.py (MIN_RIBBONS)"
  - "connectomes-docs:media/scripts/case_series.py (memo)"
  - "connectomes-docs:source/how-to/export-cmp-channel-intensities-per-cell.md (yAC cells GABAergic, GAC and GAC Aii glycinergic)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureSpatialCaches and Locations of the RodBC, GAC Aii and listed partner cells; 2026-12-07)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

# List the generic-labelled partners to check in Viking for cells near a cut

For each cell whose place in an analysis depends on a partner labelled only by a broad class (`AC`, `GAC`, `BC`),
list those partners with a structure ID and a location ID, so an annotator can open each one in Viking and give it a
class. The example is the rod bipolar (`RodBC`) to {term}`AII amacrine cell` (`GAC Aii`) pathway in RC1 and its 70 %
linking cut. The script only reads RC1's public OData service; the relabelling is done by an annotator in Viking.

[Check how generic labels (AC, GAC, BC) move a pathway share](check-how-generic-labels-move-a-pathway-share.md) shows
how far such partners move a result. This page turns that into a short work list.

## Which cells and which partners

A pathway share counts a partner's synapse by the partner's label
([Measure divergence with the AII-only share of rod bipolar outputs as the linking rule](measure-divergence-with-the-aii-only-share-of-rod-bipolar-outputs-as-the-linking-rule.md)).
A partner with a broad label could turn out to be the pathway's class or another one, so each cell's share lies
between two bounds:

- **Lowest:** every broad-labelled partner counted as unlabelled (the site could be the pathway's, and is not linked
  to it).
- **Highest:** every broad-labelled partner given the pathway's class (the site is linked).

A cell is **near the cut** when its lowest share is under the cut and its highest share is at or over it: relabelling
its partners decides whether it enters the analysis. Only those cells' partners are listed, and only on sites not
already linked to a cell of the pathway's class.

Which broad labels could hide the pathway's class depends on the class. In RC1:

| Side | Broad labels listed | Why |
|---|---|---|
| Divergence (rod bipolar outputs) | `AC`, `GAC` | An AII cell is a glycinergic amacrine cell: `AC` (any amacrine) and `GAC` (glycinergic amacrine) could be one. |
| Convergence (AII inputs) | `BC` | A bipolar cell of unknown type could be a rod bipolar cell. |

`yAC` is not listed: in RC1 it marks GABAergic amacrine cells, which rank high on GABA and low on glycine
([Export molecular (CMP) channel intensities per cell](export-cmp-channel-intensities-per-cell.md)), so a `yAC` cell
cannot be an AII cell. Labels with a subclass (`yAC Ai`, `AC TH1`) name a class and are not touched. Other volumes use
other labels ([Which labels to trust](../explanation/which-labels-to-trust.md)).

## 1. Install and download

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`divergence_linked_share.py <../../media/scripts/divergence_linked_share.py>`,
   {download}`pathway_linked_share.py <../../media/scripts/pathway_linked_share.py>`,
   {download}`gap_junction_halves.py <../../media/scripts/gap_junction_halves.py>`,
   {download}`pre_post_lengths.py <../../media/scripts/pre_post_lengths.py>`,
   {download}`synapse_length_agreement.py <../../media/scripts/synapse_length_agreement.py>`,
   {download}`case_series.py <../../media/scripts/case_series.py>`,
   {download}`inclusion_grid.py <../../media/scripts/inclusion_grid.py>`,
   {download}`terminal_completeness.py <../../media/scripts/terminal_completeness.py>`,
   {download}`odata_snapshot.py <../../media/scripts/odata_snapshot.py>`,
   {download}`convergence.py <../../media/scripts/convergence.py>`,
   {download}`motifs.py <../../media/scripts/motifs.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.

## 2. Find the cells near the cut and list their partners

Start `python` in the folder and paste:

% check: run
```python
import pandas as pd

from case_series import memo
from compare_cell_class import get_all, tracing_extent
from connectivity_matrix import matrix_links
from convergence import MIN_LINKED, MIN_SECTIONS
from divergence_linked_share import divergence_share
from gap_junction_halves import first_locations
from motifs import matches
from pathway_linked_share import pathway_share
from terminal_completeness import MIN_RIBBONS

PRE, POST, CUT = "RodBC", "GAC Aii", MIN_LINKED
fetch = memo(get_all)  # one download for every run


def relabelled(generic, label):
    """The same data with every cell labelled exactly one of ``generic`` given ``label`` (None: no label)."""
    def read(path, params=None):
        rows = fetch(path, params)
        if path == "Structures":
            rows = [{**row, "Label": label} if (row.get("Label") or "").strip() in generic else row
                    for row in rows]
        return rows
    return read


# side: (share function, share column, broad labels that could hide the pathway's class, that class)
SIDES = {"divergence": (divergence_share, "Post linked %", {"AC", "GAC"}, POST),
         "convergence": (pathway_share, "Pre linked %", {"BC"}, PRE)}
near = {}
for side, (share_of, share, generic, hidden) in SIDES.items():
    cells = share_of(PRE, POST, fetch=fetch)
    lowest = share_of(PRE, POST, fetch=relabelled(generic, None))[share]  # every broad partner unlabelled
    highest = share_of(PRE, POST, fetch=relabelled(generic, hidden))[share]  # every one the hidden class
    whole = cells[(cells["Sections"] >= MIN_SECTIONS) & (cells["OffEdge"] == 0)]
    if side == "divergence":
        whole = whole[whole["Outputs"] >= MIN_RIBBONS]  # the ribbon cut
    low, high = lowest.reindex(whole.index).fillna(0), highest.reindex(whole.index).fillna(0)
    near[side] = sorted(whole.index[(low < CUT) & (high >= CUT)])
    print(f"{side}: {len(near[side])} of {len(whole)} cells could cross the {CUT:g} % cut: "
          + ", ".join(f"{c} ({low[c]:g} to {high[c]:g} %)" for c in near[side]))

links, _ = matrix_links(min_cells=1, fetch=fetch)
chemical = links[links["Kind"] == "chemical"]
kinds = set(chemical.loc[matches(chemical["PreClass"], PRE) & matches(chemical["PostClass"], POST), "Contact"])
chemical = chemical[chemical["Contact"].isin(kinds)]  # the pathway's kind of synapse, e.g. ribbons
rows = []
for side, (_, _, generic, hidden) in SIDES.items():
    own, other = ("Pre", "Post") if side == "divergence" else ("Post", "Pre")
    done = set(chemical.loc[chemical[f"{other}Class"] == hidden, f"{own}Child"])  # sites already linked to it
    found = chemical[chemical[f"{own}Cell"].isin(near[side]) & chemical[f"{other}Class"].isin(generic)
                     & ~chemical[f"{own}Child"].isin(done)]
    rows.append(pd.DataFrame({"Side": side, "Cell": found[f"{own}Cell"], "Site": found[f"{own}Child"],
                              "Partner": found[f"{other}Cell"], "Label": found[f"{other}Class"],
                              "PartnerSite": found[f"{other}Child"]}))
check = pd.concat(rows).astype({"Cell": int, "Site": int, "Partner": int, "PartnerSite": int})
check["Location"] = check["PartnerSite"].map(first_locations(check["PartnerSite"].tolist()))
span = tracing_extent(sorted(set(check["Partner"])), fetch=fetch)
check["PartnerSections"] = check["Partner"].map(span["MaxZ"] - span["MinZ"] + 1)
check = check.sort_values(["Partner", "Cell", "Site"]).reset_index(drop=True)
check.to_csv("generic_partners_to_check.csv", index=False)
print(check.to_string(index=False))
```

It takes about a minute, prints the cells near the cut with their two bounds, and writes
`generic_partners_to_check.csv`, one row per site to check:

| Column | Means |
|---|---|
| `Side` | `divergence` or `convergence`. |
| `Cell` | The pathway cell near the cut (a `RodBC` cell for divergence, a `GAC Aii` cell for convergence). |
| `Site` | The synapse structure on that cell (its ribbon, or its postsynaptic site). |
| `Partner` | The broad-labelled partner cell: the structure to classify. |
| `Label` | The partner's label. |
| `PartnerSite` | The partner's half of the synapse. |
| `Location` | A location of `PartnerSite`, to open with **F12**. |
| `PartnerSections` | How many sections the partner spans; a short one may be a {term}`fragment`. |

The rows are sorted by partner: one partner can sit on several sites, and one label decides them all.

To use another pathway or cut, change `PRE`, `POST`, `CUT` and the broad labels in `SIDES`. The whole-cell rules
(`MIN_SECTIONS` sections, nothing off the edge, `MIN_RIBBONS` ribbons) are those of the pages this one builds on.

## 3. Read the RC1 example

On 2026-12-07:

| Side | Cells near the 70 % cut | Their share, lowest to highest |
|---|---|---|
| Divergence (36 whole rod bipolar cells with the ribbon cut) | 380, 10959 | 380: 67 to 70 %; 10959: 67 to 75 % |
| Convergence (35 whole AII cells) | none | |

| Cell | Site | Partner | Label | PartnerSite | Location | PartnerSections |
|---|---|---|---|---|---|---|
| 10959 | 16380 | 86775 | `AC` | 86778 | 986174 | 19 |
| 10959 | 18934 | 86871 | `AC` | 86873 | 986643 | 11 |
| 380 | 18538 | 168974 | `AC` | 168978 | 1431265 | 49 |

Three partners decide whether two rod bipolar cells enter the divergence analysis. No `GAC` or `BC` partner sits on a
cell near the cut.

## 4. Check each partner in Viking

1. Open RC1 in Viking ([Connect to a volume](connect-to-a-volume.md)).
2. Press **F12** (**Go to Location ID**), type the `Location` number and press **Enter**. Viking centres on the
   partner's half of the synapse.
3. Follow the partner cell from there. Decide its class from the tissue: its shape, stratification and partners, and
   its molecular channels where the soma is in the volume
   ([Match an unlabelled cell to a class](match-an-unlabelled-cell-to-a-class.md),
   [Recognise and trace an amacrine cell](recognise-and-trace-an-amacrine-cell.md)).
4. If you can decide it, change the label and write the evidence in the notes
   ([Label, tag and note a structure](label-tag-and-note-a-structure.md)). If you can't, leave the broad label, or
   write the doubt the volume's way
   ([Record a cell's class when the class is uncertain](record-a-cells-class-when-the-soma-is-outside-the-volume-or-the-class-is-uncertain.md)).
5. A partner that is a short fragment of the cell it belongs to is better merged with that cell than labelled on its
   own ([Check whether unlabelled partners are fragments](check-whether-unlabelled-partners-are-fragments.md)).

When the partners are done, rerun step 2. A partner relabelled to the pathway's class raises the cell's share; one
given another class leaves it where "other classes" puts it. Report the share you used and how many partners were
still broad when you ran it.

## Read it with care

- **Only the cut you name.** A cell far from the cut does not appear, even with many broad partners: relabelling
  can't change whether it is kept. Its divergence or convergence can still change.
- **Only linked sites.** A site linked to nothing has no partner to check; tracing it is a different job.
- **Relabel from the tissue, not from the analysis.** The list says where to look. Giving a partner the pathway's
  class because the cell then passes the cut would make the analysis circular
  ([Clustering cells into types, and why it can be circular](../explanation/clustering-cells-into-types-and-circularity.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'gap_junction_halves'` (or another script) | A script is missing from the folder | Download every script in step 1 |
| `ValueError: no linked synapse from a cell labelled 'RodBc' onto one labelled 'GAC Aii'; labels must match exactly, including case and spaces` | A label is misspelled | Labels are case- and space-sensitive |
| `0 of ... cells could cross` on both sides and an empty table | No cell's share depends on a broad-labelled partner at this cut | Nothing to check; report it |
| **F12**: `Location ID {number} was not found in volume {volume}.` | Another volume is open, or the location was deleted since the run | Open RC1; rerun step 2 |
| The cells or numbers differ from this page | Annotators have traced, linked and classified more since 2026-12-07 | Nothing: the code reads the current data |
