---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/aii_input_coupling_depths.py (group_of: RodBC, CBa*, CBb*, GAC Aii, doubtful labels left out; contacts: depth midway between the halves; PAIRS; draw)"
  - "connectomes-docs:media/scripts/aii_gap_junction_depths.py (per_cell: median depth per AII cell and group; summary; paired: within-cell difference and exact sign test)"
  - "connectomes-docs:media/scripts/class_contacts.py (_positions: mean position of each half)"
  - "connectomes-docs:media/scripts/partner_classes.py (partner_links: Direction, PartnerContact, PartnerLabel, SameCell)"
  - "connectomes-docs:media/scripts/ipl_depth.py (load_ipl, IPL.depth: 0 at the INL-IPL Boundary surface, 1 at the IPL-GCL Boundary surface)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (class_cells, doubtful)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); INL-IPL and IPL-GCL Boundary markers; every cell labelled GAC Aii, its child Structures, NetworkLinks(IDs=[...],Hops=0), partner Structures and Locations; 2026-12-07)"
---

# Compare where AII cells get bipolar input with where they couple

For each RC1 AII amacrine cell (label `GAC Aii`), measure the {term}`IPL depth` of its {term}`ribbon synapse`
input from rod and cone {term}`bipolar cell`s beside the depth of its {term}`gap junction`s, and compare the two
within each cell. No account and no Viking.

The {term}`AII cell <AII amacrine cell>` takes the rod signal from {term}`rod bipolar cells <rod bipolar cell>` and
passes it on to {term}`ON cone bipolar cells <ON cone bipolar cell>` through gap
junctions. This page asks whether the signal enters and leaves the cell at the same depth.
[Find where along the IPL depth AII–cone bipolar gap junctions sit](find-where-along-the-ipl-depth-aii-cone-bipolar-gap-junctions-sit.md)
splits the gap junctions by bipolar class; read it for the depth of a contact and the per-cell medians, which this
page reuses. [Compare a class's synapse depths with its arbor](compare-synapse-depths-with-the-arbor.md) shows all
AII inputs pooled over the class, linked or not.

## 1. Measure the depths

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`aii_input_coupling_depths.py <../../media/scripts/aii_input_coupling_depths.py>`,
   {download}`aii_gap_junction_depths.py <../../media/scripts/aii_gap_junction_depths.py>`,
   {download}`class_contacts.py <../../media/scripts/class_contacts.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`stratification.py <../../media/scripts/stratification.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.
3. Run it for every AII cell (under a minute):

   % check: run
   ```console
   python aii_input_coupling_depths.py --out . --figure
   ```

It sorts every linked contact of an AII cell into one of five groups by the partner cell's label:

| Group | Contact on the AII cell | Partner label |
|---|---|---|
| OFF cone bipolar input | postsynapse, linked to a ribbon synapse | starts with `CBa` |
| ON cone bipolar input | postsynapse, linked to a ribbon synapse | starts with `CBb` |
| rod bipolar input | postsynapse, linked to a ribbon synapse | `RodBC` |
| ON cone bipolar gap junction | gap junction | starts with `CBb` |
| AII gap junction | gap junction | `GAC Aii` (another cell) |

Partners labelled `CB`, `BC`, with a doubtful label (`CBa?`, `GAC Aii?`) or none fit no group; the script prints
how many links that leaves out. It writes:

| File | Holds |
|---|---|
| `rc1_aii_input_coupling_contacts.csv` | One row per grouped contact: `Cell`, `Group`, `PartnerLabel`, `PartnerCell`, the midpoint's `VolumeX`, `VolumeY`, `Z` and `IPLDepth`. |
| `rc1_aii_input_coupling_depths.csv` | One row per AII cell and group: `Contacts` (inside the IPL) and `Depth`, their median IPL depth. |
| `rc1_aii_input_coupling_depths.png` | The figure below. |

## 2. Read the depths

```{figure} ../_static/figures/aii-input-coupling-depths/rc1_aii_input_coupling_depths.png
:alt: A strip plot of IPL depth, running down from the INL border at 0 to the GCL border at 1, with a dotted line at 0.5 marking OFF above and ON below. Five columns, one point per AII cell, a black bar at each median: ribbon input as green triangles, ON cone bipolar gap junctions as blue circles, AII-to-AII gap junctions as orange squares. OFF input lies shallowest, the rest deeper. Numbers in the text version below.
:width: 100%

Median IPL depth of each RC1 AII cell's linked ribbon inputs (triangles) and gap junctions (circles, squares) per
group; one point per AII cell, bar: median over cells. From `aii_input_coupling_depths.py --figure` (RC1 OData,
2026-12-07).
```

Text version: A strip plot. IPL depth runs down the page from 0 (INL border, dashed line) at the top to 1 (GCL border, dashed line) at the bottom; a dotted line at 0.5 is marked OFF / ON. Five columns, one point per AII cell and a black bar at each column's median. Green triangles for ribbon input: OFF cone bipolar input, median about 0.32, points 0.17 to 0.47; ON cone bipolar input, few points, median about 0.83, points 0.5 to 0.94; rod bipolar input, median about 0.85, most points 0.8 to 0.93 with a few between 0.4 and 0.7. Blue circles: ON cone bipolar gap junctions, median about 0.69, points 0.58 to 0.82 with one at 0.43 and one at 0.9. Orange squares: gap junctions with other AII cells, median about 0.88, points 0.7 to 0.98 with one at 0.29.

On 2026-12-07 the script printed:

| Group | AII cells | Contacts | Median depth | 10th to 90th percentile |
|---|---|---|---|---|
| OFF cone bipolar input | 30 | 148 | 0.32 | 0.19 to 0.39 |
| ON cone bipolar input | 16 | 34 | 0.83 | 0.66 to 0.94 |
| rod bipolar input | 39 | 955 | 0.85 | 0.66 to 0.90 |
| ON cone bipolar gap junction | 45 | 1016 | 0.69 | 0.61 to 0.76 |
| AII gap junction | 39 | 842 | 0.88 | 0.78 to 0.93 |

The depths are of AII cells: each cell gives one median per group. A gap junction between two AII cells is counted
on both cells.

And, within each AII cell that has both groups (difference: second minus first):

| First | Second | AII cells | Second deeper | Median difference | 25th to 75th percentile | p (sign test) |
|---|---|---|---|---|---|---|
| ON cone bipolar gap junction | rod bipolar input | 34 | 28 | 0.14 | 0.08 to 0.19 | 0.0002 |
| OFF cone bipolar input | ON cone bipolar gap junction | 26 | 26 | 0.36 | 0.31 to 0.41 | 3e-08 |
| rod bipolar input | AII gap junction | 33 | 25 | 0.02 | 0.00 to 0.05 | 0.005 |

1. **OFF cone bipolar input and ON cone bipolar coupling are in different halves.** In all 26 cells with both, the
   OFF cone bipolar ribbons sit about a third of the IPL above the ON cone bipolar gap junctions: on the
   {term}`lobular appendages <lobular appendage>` in the OFF half and the
   {term}`arboreal dendrites <arboreal dendrite>` in the ON half, as Marc et al. (2014) describe for RC1
   (*Frontiers in Neural Circuits* 8: 104, [PMID 25237297](https://pubmed.ncbi.nlm.nih.gov/25237297/);
   [Webvision](https://www.webvision.pitt.edu/) explains the layers).
2. **Rod bipolar input lies deeper than ON cone bipolar coupling.** In 28 of 34 cells the rod bipolar ribbons sit
   below the cell's gap junctions with ON cone bipolar cells, by a median 0.14 of the IPL. Within the ON half, the
   rod signal enters the AII cell near the ganglion cell border and leaves to ON cone bipolar cells higher up.
3. **Rod bipolar input and AII-to-AII coupling share a depth.** The median difference is 0.02 of the IPL, smaller
   than the spread of either group on one cell. The sign test is below 0.05, but read it as "the same stratum":
   a difference this small is within the error of the boundary surfaces and the stale positions (step 4).
4. **ON cone bipolar ribbon input onto AII cells is rare.** 34 linked contacts on 16 cells, most from `CBb6`. Open
   some in Viking ([Find a cell](find-a-cell.md)) before you report them: a rare contact type is where a wrong
   type or a wrong link shows up first.

## 3. Find the cells that break the pattern

A cell whose rod bipolar input sits above its ON cone bipolar gap junctions is a reason to look at it, not an
exception to report. Start `python` in the folder and paste:

% check: run
```python
import pandas as pd
cells = pd.read_csv("rc1_aii_input_coupling_depths.csv")
wide = cells.pivot(index="Cell", columns="Partner", values="Depth")
both = wide[["rod bipolar input", "ON cone bipolar gap junction"]].dropna()
both["difference"] = both["rod bipolar input"] - both["ON cone bipolar gap junction"]
print(both.sort_values("difference").head(6).round(2))
```

On 2026-12-07 one cell, 7279, had its rod bipolar input at a median depth of 0.39, in the OFF half, 0.28 above its
gap junctions; the next five were within 0.05. In Viking, check that cell's inputs from `RodBC` cells: are they
ribbon synapses on the AII cell, is the partner a rod bipolar cell, and are the Z positions right? The
`rc1_aii_input_coupling_contacts.csv` file lists every contact with its `PartnerCell` and position.

For other pairs of groups give `--pair` (repeat it for more); with several pairs, correct for the number of tests
([Test many class pairs at once](test-many-class-pairs-at-once.md)):

% check: skip same run as step 1 with other pairs; under a minute, run by hand on 2026-12-07
```console
python aii_input_coupling_depths.py --pair "rod bipolar input" "ON cone bipolar input" --out .
```

## 4. Read it with care

- **Only linked contacts have a partner label.** An AII postsynapse whose bipolar half was never linked is in no
  group. If annotators linked inputs in one stratum more than in another, the groups show that too; measure
  [linking completeness](measure-linking-completeness-per-class-before-a-partner-analysis.md) first.
- **Contacts outside the IPL are left out of the medians.** On 2026-12-07, 26 rod bipolar inputs and 28 AII gap
  junctions had a depth just past the GCL border (above 1). They are in the contacts file with their `IPLDepth`;
  a shift of the boundary surface or a stale position puts them there.
- **The labels define the groups.** `RodBC`, `CBa…` and `CBb…` are RC1's labels; cells labelled `CB` (ON or OFF
  unknown) or with a `?` are left out ([Which labels to trust](../explanation/which-labels-to-trust.md)). If a
  bipolar class was named partly from where its terminals end, its depth partly restates the label
  ([Clustering cells into types, and why it can be circular](../explanation/clustering-cells-into-types-and-circularity.md)).
- **A median per cell hides the spread on that cell.** For the depth of every contact, read `IPLDepth` in the
  contacts file.
- **A contact is a count, not a strength.** The depth says where the contacts are, not how much current flows
  there; ribbon size and gap-junction area are not in this measure.
- **Depth comes from volume positions**, which are stale for RC1 at the moment
  ({ref}`RC1 volume positions <rc1-volume-positions-stale>`). A shift in one region moves both groups of a cell
  alike, so the within-cell differences are less affected than the medians; re-run after the refresh
  ([Re-run an analysis after the volume positions are refreshed](re-run-an-analysis-after-the-volume-positions-are-refreshed.md)).
- **RC1 only:** the IPL borders are marked with {term}`boundary marker`s only in RC1.

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| `aii_input_coupling_depths.py: error: no group 'rod input'; choose from 'OFF cone bipolar input', ...` | A `--pair` name is not one of the five groups. | Copy the group name from the table in step 1, in quotes. |
| `ModuleNotFoundError: No module named 'aii_gap_junction_depths'` (or another script) | A helper script is not in the folder. | Download all nine scripts in step 1. |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib. | Install it (step 1), or leave out `--figure`. |
| `FileNotFoundError: [Errno 2] No such file or directory: 'rc1_aii_input_coupling_depths.csv'` | Step 1 ran in another folder, or not yet. | Run it in the folder you started `python` in. |
| The numbers differ from this page | Annotators have traced and linked more since 2026-12-07. | Nothing: the script reads the current data. Record the date ([Make an analysis reproducible](make-an-analysis-reproducible.md)). |
