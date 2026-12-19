---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/class_contacts.py
  - connectomes-docs:media/scripts/partner_classes.py (partner_links)
  - connectomes-docs:media/scripts/ipl_depth.py (load_ipl, IPL.depth)
  - connectomes-docs:media/scripts/stratification.py (STRATUM_BIN, overlap)
  - connectomes-docs:media/scripts/compare_cell_class.py (CONTACTS, class_cells)
  - "Viking structure types: Ribbon Synapse, Conventional and BC Conventional Synapse are the presynaptic side of a link to a Postsynapse; Gap Junction links have no direction (structure-types-and-links.md)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); INL-IPL and IPL-GCL Boundary markers; every cell labelled GAC Aii, their child Structures and Locations, NetworkLinks(IDs=[...],Hops=0); cells labelled CBa2 and CBb6; 2026-12-06)"
---

# Find where two classes contact each other in the IPL

Measure the inner plexiform layer (IPL) depth of every linked synapse and gap junction between two RC1 cell
classes, by direction, and compare it with where the first class makes or receives all its contacts of that type.
No account and no Viking.

[Compare a class's synapse depths with its arbor](compare-synapse-depths-with-the-arbor.md) gives the depths of all
of a class's synapses, whoever the partner. [Find the partner classes of a cell class](find-the-partner-classes-of-a-cell-class.md)
says which classes it is linked to, but not where. This page joins the two: only the contacts linked to cells of
one partner class, each at its own depth. It answers questions such as "does the AII amacrine cell receive its OFF
bipolar input in the same stratum where it inhibits OFF bipolar cells?"

## Measure one pair of classes

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`class_contacts.py <../../media/scripts/class_contacts.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`stratification.py <../../media/scripts/stratification.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.
3. Measure the contacts between RC1's AII amacrine cells (label `GAC Aii`) and its CBa2 OFF cone bipolar cells:

   % check: run
   ```console
   python class_contacts.py --label "GAC Aii" --partner CBa2 --out . --figure
   ```

   It takes about two minutes: most of it reads the positions of every contact on the first class, for the
   background. It prints one row per group, then any suspect links, and writes:

   | File | Holds |
   |---|---|
   | `rc1_GAC_Aii_CBa2_contacts.csv` | One row per linked contact: both cells, both child structures, the group, the position, `IPLDepth`, `Separation_um` and `Suspect`. |
   | `rc1_GAC_Aii_CBa2_contact_depths.csv` | One row per group and depth bin: `Contacts`, `Share`, `ClassCells`, `PartnerCells`, `Background`, `BackgroundShare`. |
   | `rc1_GAC_Aii_CBa2_contact_depths.png` | The figure below. |

The order matters only for the background: it is drawn from the first class (`--label`). Run it again with the
labels swapped to see the partner's own background. Labels are spelled as in RC1; see "Find cells" in
[Query annotations with OData](query-annotations-with-odata.md).

## What the groups are

Each linked contact falls into one group, named by direction and by the presynaptic half's type:

| Group | Means |
|---|---|
| `GAC Aii -> CBa2 (Conventional)` | The first class is presynaptic: an AII synapse onto a CBa2 cell. |
| `CBa2 -> GAC Aii (Ribbon Synapse)` | The partner is presynaptic: a CBa2 ribbon synapse onto an AII cell. |
| `GAC Aii <-> CBa2 (Gap Junction)` | A link with no direction. |

Only synapses and gap junctions count (`CONTACTS` in `compare_cell_class.py`); adherens junctions and touches are
left out. Only **linked** contacts count: a synapse whose other half was never linked to a partner has no known
partner class. How much of each class is linked is the first table of
[Find the partner classes of a cell class](find-the-partner-classes-of-a-cell-class.md).

## Read the figure

```{figure} ../_static/figures/class-contacts/rc1_GAC_Aii_CBa2_contact_depths.png
:alt: Two panels side by side. In each, IPL depth runs down from the INL border at 0 to the GCL border at 1, and the horizontal axis is the share of contacts per depth bin. A grey area shows every synapse of that kind on the AII cell; a blue line with circles shows the contacts with CBa2. Left, ribbon synapse; right, conventional. Both blue lines sit in the outer half of the IPL. Numbers in the text version below.
:width: 100%

Depth of the linked contacts between RC1's AII amacrine cells and CBa2 OFF cone bipolar cells (blue), against
every AII contact of the same type (grey), in bins of 0.05 of the IPL. From
`class_contacts.py --label "GAC Aii" --partner CBa2 --figure` (RC1 OData, 2026-12-06).
```

Text version: Two panels side by side. In each, IPL depth runs down the page from 0 (INL border, top) to 1 (GCL border, bottom); the horizontal axis is the share of contacts per depth bin. Left panel, CBa2 to GAC Aii, ribbon synapse: a grey area, every AII postsynapse linked or not, is low through the outer and middle IPL and peaks at about 0.85 to 0.95; a blue line with circles, the 18 contacts with CBa2, lies between about 0.15 and 0.55 and is zero below 0.6. Right panel, GAC Aii to CBa2, conventional: the grey area, every AII conventional synapse, peaks at about 0.3 and is near zero below 0.5; the blue line, 37 contacts with CBa2, follows it with a peak at about 0.3. Legends under each panel name the two profiles.

- **CBa2 input is a small part of the AII cell's input stratum.** Most AII postsynapses lie deep in the IPL, where
  rod bipolar cells end. The ribbon synapses from CBa2 sit in the outer, OFF half (median depth about 0.3): the
  `OverlapWithBackground` of this group was about 0.2 on 2026-12-06.
- **AII output to CBa2 is spread like all AII output.** AII conventional synapses are almost all in the OFF half,
  and those onto CBa2 follow the same profile (overlap about 0.7).
- **Both directions share a stratum.** The two groups have nearly the same median depth: the AII cell receives
  from and inhibits OFF cone bipolar cells in the same outer layer, at its lobular appendages (Marc et al. 2014,
  *Frontiers in Neural Circuits* 8: 104, [PMID 25237297](https://pubmed.ncbi.nlm.nih.gov/25237297/);
  [Webvision](https://www.webvision.pitt.edu/) explains the layers).

## What each group's row means

| Column | Means |
|---|---|
| `Contact` | The first class's own half of the contact (`Postsynapse` when the partner is presynaptic). The background is every child of this type on the first class. |
| `Contacts`, `InIPL` | Linked contacts in the group, and those between depths 0 and 1. |
| `ClassCells`, `PartnerCells` | Cells of each class with at least one contact in the group. A profile from one or two cells is those cells, not the class. |
| `Median`, `P10`, `P90` | Median depth of the contacts in the IPL, and the depths above which 90 % and 10 % of them lie. |
| `CellMedian` | The median over the first class's cells of each cell's median contact depth: every cell counts once. When it differs much from `Median`, a few cells with many contacts dominate the pooled profile. |
| `OverlapWithBackground` | Overlap of the group's profile with the background (the sum over bins of the smaller share): near 1 when the partner takes contacts from the whole stratum, low when it takes them from one part. |
| `Suspect` | Links whose two halves lie more than 2 µm apart (`SUSPECT_UM`). |

To group the contacts your own way, for example per pair of cells, start `python` in the folder and paste:

% check: run
```python
import pandas as pd
contacts = pd.read_csv("rc1_GAC_Aii_CBa2_contacts.csv")
per_pair = contacts.groupby(["Group", "Cell", "PartnerCell"])["IPLDepth"].agg(["size", "median"])
print(per_pair.round(2).head(12))
```

## Read the depths with care

- **A contact's depth is the midpoint of its two halves**, each half at the mean position of its shapes. The halves
  of one synapse lie a fraction of a micrometre apart (median under 0.1 µm for AII and CBa2 on 2026-12-06), so the
  choice does not matter; a `Suspect` link does, and is printed with both child IDs to open in Viking
  ([Find a cell](find-a-cell.md)).
- **Pooled, not per cell.** The profile counts contacts, so a well-traced cell with many links weighs more than one
  with few. Compare `CellMedian` with `Median`, and for a test between groups take one value per cell
  ([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)).
- **Linking is not random.** A contact is linked only when someone traced the partner. If annotators followed one
  stratum's partners more than another's, the profile shows where they worked as well as where the cells meet.
  Compare the group's counts with the class's unlinked contacts of the same type (the background includes them).
- **Labels define the classes.** `CBa2` here means the cells an annotator labelled `CBa2`; cells still labelled
  `CBa` or `(no label)` are left out. Run the broader label too, and read
  [Which labels to trust](../explanation/which-labels-to-trust.md). If the label was given because of where the
  cell makes contacts, the depths partly restate the label
  ([Clustering cells into types, and why it can be circular](../explanation/clustering-cells-into-types-and-circularity.md)).
- **Bins are 0.05 of the IPL**, for the reasons in
  [Measure a cell's stratification profile](measure-a-cells-stratification-profile.md). With a few dozen contacts a
  single bin holds one or two, so read the median and the overall shape, not single bins.
- **Positions are registered, not corrected** ([Corrected positions in exports](../explanation/corrected-positions-in-exports.md)),
  and **RC1 only**: the IPL borders are marked only in RC1.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'partner_classes'` (or another script) | A shared script is not in the folder | Download all seven scripts into one folder (step 2) |
| `class_contacts.py: error: no cell is labelled 'CBA2'; labels must match exactly, including case and spaces` | A label is not spelled as in RC1 | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md) |
| `class_contacts.py: error: no linked contact between '<label>' and '<partner>' cells` | No synapse or gap junction of one class is linked to a cell of the other | Check the partner table in [Find the partner classes of a cell class](find-the-partner-classes-of-a-cell-class.md); the contacts may be unlinked, or the partners carry a broader label |
| `class_contacts.py: error: the following arguments are required: --partner` | Only one class was named | Add `--partner` |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs matplotlib | Install it (step 1), or leave out `--figure` |
