---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/field_overlap_test.py
  - connectomes-docs:media/scripts/field_coverage.py (load, inside, intersection, shrink, GRID_UM, MIN_CABLE_UM)
  - connectomes-docs:media/scripts/morphometrics.py (convex_hull, polygon_area, --depth-range)
  - connectomes-docs:media/scripts/class_independence.py (random shifts of 20 to 80 µm, two-sided p)
  - connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); INL-IPL and IPL-GCL Boundary markers; Locations and LocationLinks of every cell labelled CBb3, CBb3n, CBb5 and CBb6; 2026-12-07)"
  - "PubMed:10688875 (Rockhill, Euler and Masland 2000)"
  - "Lotwick HW, Silverman BW (1982) J R Stat Soc B 44: 406-413 (random shift test)"
---

(field-overlap)=
# Test whether two classes' dendritic fields overlap more than chance

Test whether the dendritic fields of two RC1 cell classes, such as the `CBb3` and `CBb3n` ON cone bipolar cells,
overlap each other more, or less, than if each class ignored the other: the **overlap ratio** of the two classes'
coverage maps, against random shifts of one class's fields. The scripts read RC1's public OData service; no account
and no Viking.

Cells of one type spread their fields to cover the retina about once, with little overlap between neighbours
([Measure dendritic field coverage and tiling](measure-dendritic-field-coverage-and-tiling.md)). Cells of two types
place their fields independently of each other (Rockhill, Euler and Masland 2000). So:

| If the two labels are | Their fields | Overlap ratio |
|---|---|---|
| Two types that each tile | Overlap each other as often as chance | About 1 |
| Two halves of one type | Avoid each other, as neighbours of one type do | Well below 1 |
| Two classes whose fields gather together | Overlap more than chance | Above 1 |

The result is evidence for or against splitting a class. It informs a classification; it does not decide one. For
soma spacing instead of fields, see [Test whether a class tiles the retina](test-whether-a-class-tiles-the-retina.md)
and [Test whether two cell classes are placed independently](test-whether-two-cell-classes-are-placed-independently.md);
for all the evidence on one split, [Bring the evidence for a class split together](bring-the-evidence-for-a-class-split-together.md).

(field-overlap-what)=
## What the script measures

| Measure | Means |
|---|---|
| **Field** | The convex hull of the cell's skeleton seen en face, in the IPL depth range you give `morphometrics.py`, as in [Measure dendritic field coverage and tiling](measure-dendritic-field-coverage-and-tiling.md). Cells under `--min-cable` µm of cable (default 100) are fragments and are left out. |
| **Coverage map** | For each class, the number of its fields over each point of a 1 µm grid. |
| **Window** | Where both classes were sampled: each class's inner region (the hull of its roots, shrunk by its median field radius) intersected with the other's. Near the edge of a class's region, fields of cells outside it are missing. |
| **Overlap ratio** | Inside the window, the mean of (fields of `--a` × fields of `--b`) at each point, divided by (mean fields of `--a` × mean fields of `--b`). 1: a point under an `--a` field is as likely to be under a `--b` field as any other point. |
| **Random shifts** | 1000 copies of the `--b` fields shifted as a whole, 20 to 80 µm in a random direction; the window moves with `--b`'s inner region. Each class keeps its own tiling; only the relation between them is broken (Lotwick and Silverman 1982), as in [Test whether two cell classes are placed independently](test-whether-two-cell-classes-are-placed-independently.md). |
| **p** | Two-sided: twice the smaller share of shifts at or beyond the observed ratio on either side. |

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/field_overlap_test.py
:language: python
:start-after: "# [rasters]"
:end-before: "# [/rasters]"
```

(field-overlap-run)=
## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`field_overlap_test.py <../../media/scripts/field_overlap_test.py>`,
   {download}`field_coverage.py <../../media/scripts/field_coverage.py>`,
   {download}`morphometrics.py <../../media/scripts/morphometrics.py>`,
   {download}`cable_distance.py <../../media/scripts/cable_distance.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.
3. Measure each class's fields, with the same depth range for both. For a bipolar cell the field that tiles is the
   axon terminal, so keep the part of each cell in the {term}`IPL` (about half a minute for `CBb3`, a minute for
   `CBb3n`):

   % check: run
   ```console
   python morphometrics.py --label CBb3 --depth-range 0 1.2 --out .
   ```

   % check: run
   ```console
   python morphometrics.py --label CBb3n --depth-range 0 1.2 --out .
   ```

   For amacrine or ganglion cell classes leave out `--depth-range`, or give the depth of the stratum you mean.

4. Test the two classes (a few seconds; no network):

   % check: run
   ```console
   python field_overlap_test.py --a CBb3 --b CBb3n --out . --figure
   ```

   It prints the window, each class's mean coverage in it, the overlap ratio against the shifts and the touching
   pairs of one `CBb3` and one `CBb3n` field that overlap most. It writes `rc1_CBb3_x_CBb3n_fields.csv` (one row per
   touching pair: `CellA`, `CellB`, `Overlap_um2`, `Share of smaller %`, `RootDistance_um`) and
   `rc1_CBb3_x_CBb3n_fields.png`.

`--min-cable` changes the fragment rule and `--runs` the number of shifts.

(field-overlap-read)=
## Read the result

```{figure} ../_static/figures/field-overlap/rc1_CBb3_x_CBb3n_fields.png
:alt: Two panels, one above the other. Top, a map of CBb3 axon terminal fields as solid blue outlines with circles and CBb3n fields as dashed orange outlines with triangles; each class forms a patchwork of abutting fields, while the two classes overlap freely; a dotted line encloses the sampled window. Bottom, a grey histogram of overlap ratio for random shifts, with a dashed line at 1 and an orange line for the real fields. Numbers in the text version below.
:width: 75%

RC1 `CBb3` and `CBb3n` axon terminal fields (top) and their overlap ratio against random shifts of the `CBb3n`
fields (bottom), from `field_overlap_test.py --a CBb3 --b CBb3n --figure` on the tables
`morphometrics.py --depth-range 0 1.2` wrote (RC1 OData, 2026-12-07).
```

Text version: Two panels, one above the other. Top, a map about 10 to 250 micrometres in x and 10 to 225 in y with 29 CBb3 axon terminal fields drawn as solid blue outlines, each with a blue circle at its root, and 45 CBb3n fields drawn as dashed orange outlines with orange triangles. Each colour on its own forms a patchwork of fields that mostly abut, while blue and orange fields overlap each other freely, many blue fields lying largely over an orange one. A dotted black line encloses the window, the central area where both classes were sampled. Bottom, a grey histogram of the overlap ratio for 1000 random shifts of the CBb3n fields, from about 0.92 to 1.09 with its peak near 1.00, a dashed line at 1 and an orange line at 1.03 for the real fields, inside the histogram.

What RC1 gave (2026-12-07):

| Measure | Value |
|---|---|
| Fields (cells with at least 100 µm of IPL cable) | 29 `CBb3`, 45 `CBb3n` (2 `CBb3n` left out) |
| Window | 19,391 µm² |
| Mean fields over a point in the window | 0.65 `CBb3`, 0.78 `CBb3n` |
| Overlap ratio | 1.03 |
| Random shifts: median (95 %) | 1.00 (0.94 to 1.07) |
| p | 0.43 |
| Touching `CBb3`–`CBb3n` pairs: median share of the smaller field | 24.6 % (93 pairs) |
| Touching pairs within one label, for comparison | 3.8 % `CBb3` (13 pairs), 1.6 % `CBb3n` (38 pairs), from `field_coverage.py` |

- **The fields ignore each other.** A point under a `CBb3` field is as likely to be under a `CBb3n` field as any
  other point; the ratio sits in the middle of the shifts.
- **Each label tiles on its own.** Within one label, touching neighbours share a few per cent of the smaller field;
  across the labels, a quarter. That is the pattern of two types, not of one type with its cells given two names
  (next section).
- **Large cross overlaps are expected here.** With two independent types, a `CBb3` field often lies almost wholly
  over a `CBb3n` field (cells 479 and 372 share 99 % of the smaller field). Within one label the same overlap would
  be worth a look ([Measure dendritic field coverage and tiling](measure-dendritic-field-coverage-and-tiling.md),
  step 4). A cross pair whose roots lie closer than a soma diameter (about 8 µm) is still worth opening in Viking,
  to check it is two somata and not one cell traced twice.

(field-overlap-control)=
## Check that the test can see one type split in two

Before you read a ratio near 1 as two types, show that the test detects two halves of one mosaic in a class of this
size. Split the `CBb3n` fields at random into two halves and test one half against the other. Start `python` in the
folder and paste:

% check: run
```python
from pathlib import Path
import numpy as np
from field_coverage import load
from field_overlap_test import rasters, shift_test, two_sided

cells, hulls, _ = load("CBb3n", Path("."), 100)
ids = list(hulls)
half = np.random.default_rng(1).permutation(len(ids)) < len(ids) // 2
groups = [[c for c, h in zip(ids, half) if h == side] for side in (True, False)]
a, b = ((cells.loc[g], {c: hulls[c] for c in g}) for g in groups)
(ratio, _, _), null = shift_test(rasters(a, b), runs=500)
print(len(groups[0]), "and", len(groups[1]), "cells; overlap ratio", round(ratio, 2),
      "; shifts median", round(float(np.nanmedian(null)), 2), "; p =", round(two_sided(ratio, null), 4))
```

On 2026-12-07 the halves of 22 and 23 `CBb3n` cells gave an overlap ratio of 0.08 (shifts: median 0.99,
p = 0.004): one type split in two avoids itself, and the test sees it. Five different random halves gave 0.03 to
0.15, all with p ≤ 0.004. The same with `CBb3` (halves of 14 and 15 cells) gave 0.08 to 0.18, but p from 0.002 to
0.15: with fewer than about 15 cells per half, the window is small and the shifts spread widely.

`CBb3` against `CBb3n` gave 1.03, far from the 0.1 of halves of one type.

(field-overlap-trusted)=
## Run a pair you trust

A pair everyone accepts as two types shows what two types give with RC1's tracing. Measure `CBb5` and `CBb6` with
step 3 and run `python field_overlap_test.py --a CBb5 --b CBb6 --out .`. On 2026-12-07 this gave 24 and 15 fields,
a window of 10,028 µm², an overlap ratio of 1.01 (shifts: 95 % from 0.79 to 1.19) and p = 0.83: two types, fields
independent, as for `CBb3` and `CBb3n`.

(field-overlap-positions)=
## RC1's volume positions are stale: how much it matters

The fields are built from `VolumeX` and `VolumeY`, which on RC1 are currently stale against the 2026-12-03
registration, typically by under 1 µm but by several µm on some sections
({ref}`RC1 volume positions <rc1-volume-positions-stale>`). The
fields here are 29 to 33 µm across (median diameters of `CBb3n` and `CBb3`), and areas 650 to 850 µm².

To bound the effect, every field outline's corners were moved by a random distance of up to 1.1 µm in a random
direction, the fields redrawn and the test run again, 20 times (2026-12-07). That overstates the typical error (a
section's locations move together, not each on its own) but not the worst sections, which are off by more.

| Measure | As measured | With corners moved up to 1.1 µm |
|---|---|---|
| Field area, change per cell | | median 2.7 %, 95th percentile 7.1 % |
| `CBb3` × `CBb3n` overlap ratio | 1.03 | 1.02 to 1.03 |

An error of about 1 µm changes field areas by a few per cent and leaves the overlap ratio where it was. It matters
more for small fields (the share of area a 1 µm error moves grows as the field shrinks: about three times as large for a 10 µm field
as for a 30 µm one) and for pairs
whose fields only just touch. To check one cell's sections, use
[Check a cell's volume positions are current before an analysis](check-a-cells-volume-positions-are-current-before-an-analysis.md).

(field-overlap-evidence)=
## Use it as split evidence

1. **Check the labels were not given by position.** If an annotator chose a label to fill a gap in one label's
   coverage, the fields restate the labelling rule. Read the cells' notes and label history
   ([Which labels to trust](../explanation/which-labels-to-trust.md)).
2. **Check both classes were traced across the window.** A ratio above 1 can come from tracing, not biology: if
   annotators traced both classes fully in one part of the volume and only partly elsewhere, the coverage of both
   rises and falls together. Compare `Cable_um` across the volume in each `rc1_<label>_morphometrics.csv`, and look
   at the coverage maps of [Measure dendritic field coverage and tiling](measure-dendritic-field-coverage-and-tiling.md).
3. **Run the control and a trusted pair** (above) and report them beside the result.
4. **Combine it** with partners, stratification, soma spacing and molecular signature:
   [Bring the evidence for a class split together](bring-the-evidence-for-a-class-split-together.md). The decision
   to relabel belongs to the people who own the classification.

(field-overlap-limits)=
## Limits

- **Convex hulls.** A hull includes the gaps between branches, so two fields whose branches interleave without
  touching still count as overlapping. The ratio describes where fields lie, not whether the branches meet; for
  contacts, see [Find where two classes contact each other in the IPL](find-where-two-classes-contact-each-other-in-the-ipl.md).
- **En face only.** Two classes that stratify at different depths can overlap en face without ever meeting. Give
  both the same `--depth-range`, and read the result as being about where in the retina the fields lie.
- **Fields are as complete as the tracing.** An untraced branch shrinks a hull, and an untraced cell leaves a hole in
  its class's coverage; both pull the classes' coverage apart at random, which moves the ratio towards 1.
- **Shifts of 20 to 80 µm** on a window a little over 100 µm across. A sparse class leaves a small window and wide
  shifts, as in the `CBb3` halves above.
- **One volume.** A result in RC1 is a fact about this field of one retina.

(field-overlap-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `FileNotFoundError: ... rc1_CBb3n_morphometrics.csv` | `morphometrics.py` has not been run for that label in this folder | Run step 3 with the same `--label` and `--out` |
| `field_overlap_test.py: error: 2 CBb6 cells with at least 100 um of cable; need 3 or more` | Too few well-traced cells of one class | Lower `--min-cable` only if the cells are complete; otherwise the class cannot be tested yet |
| `field_overlap_test.py: error: give two different labels` | `--a` and `--b` are the same | Use the control above to test one class against itself |
| `field_overlap_test.py: error: 3 cells are in both tables: ...` | The two tables share cells, for example from `morphometrics.py --cell` runs saved under a label's name | Run step 3 again with `--label` for each class |
| `field_overlap_test.py: error: the two classes' inner regions do not overlap; there is no window to compare them in` | The classes were traced in different parts of the volume | The test cannot be done on these cells; trace more of one class where the other lies |
| `ModuleNotFoundError: No module named 'field_coverage'` (or another helper) | A script is not in the folder | Download all eight scripts into one folder (step 2) |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run step 3 again |

(field-overlap-references)=
## References

- Rockhill RL, Euler T, Masland RH (2000) Spatial order within but not between types of retinal neurons. *Proc
  Natl Acad Sci USA* 97: 2303-2307. [doi:10.1073/pnas.030413497](https://doi.org/10.1073/pnas.030413497). Types
  are placed independently of each other.
- Lotwick HW, Silverman BW (1982) Methods for analysing spatial processes of several types of points. *J R Stat
  Soc B* 44: 406-413. [doi:10.1111/j.2517-6161.1982.tb01221.x](https://doi.org/10.1111/j.2517-6161.1982.tb01221.x).
  The random shift test.
