---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/stratification_test.py
  - connectomes-docs:media/scripts/stratification.py (run, cell_profile, MIN_IPL_CABLE_UM, STRATUM_BIN)
  - connectomes-docs:media/scripts/ipl_depth.py, synapse_density.py, cell_skeleton.py (used by stratification.py)
  - connectomes-docs:media/scripts/compare_cell_class.py (class_cells)
  - "Anderson MJ (2001). A new method for non-parametric multivariate analysis of variance. Austral Ecology 26: 32-46."
  - "PubMed:16542252 (Anderson 2006, dispersion test)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); INL-IPL and IPL-GCL Boundary markers; every cell labelled CBb3, CBb3n, CBb5, CBb6 and CBa2: Locations, LocationLinks; 2026-12-07)"
  - "Rehearsal 2026-12-12, RC1 OData after the volume-position update: stratification_test.py --a CBb3 --b CBb3n --figure; --a CBb5 --b CBb6; --a CBa2 --b CBb5; and the arbor-only test on this page"
---

(compare-strata-profiles)=
# Compare two labels' stratification profiles

Test whether the cells of two RC1 labels, such as `CBb3` and `CBb3n`, put their cable at different depths of the
inner plexiform layer (IPL): one permutation test on each cell's whole depth profile, with each cell as one sample,
and the depth bins that carry the difference. The script reads RC1's public OData service; no account and no Viking.

Where a bipolar cell's arbor lies in the IPL decides which cells it can contact, so a difference in stratification
is one kind of evidence that two labels are two types. It informs a split; it does not decide one. Related pages:

- Measuring the profiles and the depths two classes share:
  [Measure a cell's stratification profile](measure-a-cells-stratification-profile.md).
- One number per cell (centroid, `P10`, `P90`) with effect sizes:
  [Compare two cell classes statistically](compare-two-cell-classes-statistically.md).
- The same kind of test on partners:
  [Compare two cell classes' partner distributions](compare-two-cell-classes-partner-distributions.md); on soma
  spacing: [Test whether a class tiles the retina](test-whether-a-class-tiles-the-retina.md).
- All the evidence for one split:
  [Check whether splitting a cell class is supported](check-whether-splitting-a-cell-class-is-supported.md).

(strata-test-what)=
## What the script tests

1. **A profile per cell.** For every cell with the label spelled exactly as given and at least 50 µm of cable in
   the IPL: the share of its IPL cable in each depth bin 0.05 of the IPL wide, from
   [Measure a cell's stratification profile](measure-a-cells-stratification-profile.md). Depth 0 is the INL/IPL
   border, 1 the IPL/GCL border.
2. **One distance between the labels.** Average each label's profiles, each cell once, and take the total variation
   distance between the two means: half the sum over bins of the absolute differences. It is the share of cable
   that would have to move to another depth to make the two means equal, from 0 (the same) to 1 (no depth in
   common). It splits exactly into one part per bin.
3. **A p-value.** Shuffle the labels over the cells 10,000 times, keeping the label sizes, and count how often a
   shuffle gives a distance at least as large (a permutational analysis of variance on two groups, Anderson 2001).
4. **Two checks beside it.** The difference of the median centroid depths, tested the same way (two-sided); and
   the spread, each label's mean distance of its cells from their own mean profile (Anderson 2006). A whole-profile
   difference can come partly from one label's cells varying more than the other's.

Each cell is one sample because the cable of one cell is not independent: 300 µm of one terminal at one depth is
one observation of where that cell stratifies, not 300
([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)).

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/stratification_test.py
:language: python
:start-after: "# [test]"
:end-before: "# [/test]"
```

(strata-test-run)=
## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`stratification_test.py <../../media/scripts/stratification_test.py>`,
   {download}`stratification.py <../../media/scripts/stratification.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` into the folder.
3. Run it with the two labels, spelled exactly as in RC1:

   % check: run
   ```console
   python stratification_test.py --a CBb3 --b CBb3n --out . --figure
   ```

   It reads each cell (about a second per cell, so one to two minutes here), prints the three tests and the depth
   bins that differ most, and writes:

   | File | Holds |
   |---|---|
   | `rc1_CBb3_vs_CBb3n_strata_test.csv` | One row per test: `Value`, `NullMedian` and `Null95` (median and 95th percentile of the relabellings, by size), `p`. |
   | `rc1_CBb3_vs_CBb3n_strata_bins.csv` | One row per depth bin: `A_mean`, `B_mean` (each label's mean share), `Part` and `ShareOfDistance_pct`. |
   | `rc1_CBb3_vs_CBb3n_strata_test_cells.csv` | One row per cell: `Class`, `IPLCable_um`, `Centroid`, `P10`, `P90`, `Peak`, `FarFromMarkers %`, and `Tested` (false for cells under 50 µm of IPL cable). |
   | `rc1_CBb3_vs_CBb3n_strata_test.png` | The figure below. |

(strata-test-read)=
## Read the result

```{figure} ../_static/figures/stratification-test/rc1_CBb3_vs_CBb3n_strata_test.png
:alt: Two panels. Top, IPL depth down the page and the share of a cell's IPL cable across: a solid blue line for the mean CBb3 cell and a dashed orange line for CBb3n, each with a pale band for the middle half of the cells. Both peak deep in the IPL; blue rises earlier, orange is higher deeper. Bottom, a grey histogram of the distance between mean profiles for random relabellings, with an orange line in its right tail.
:width: 85%

`CBb3` and `CBb3n`: mean profiles with the middle half of the cells (top), and the distance between them against
random relabellings of the same cells (bottom), from `stratification_test.py --a CBb3 --b CBb3n --figure` (RC1
OData, 2026-12-12).
```

Text version: depth runs from 0 to 1 and the cable share from 0 to 0.3; the means are of 28 CBb3 cells and 47 CBb3n cells. Both lines are near zero above 0.35 and below 0.8 and peak at 0.60 to 0.65; CBb3 has more cable at 0.40 to 0.55 and CBb3n is higher at 0.60 to 0.75. The histogram is of 10,000 relabellings, from about 0.02 to 0.2 with its peak near 0.06; the orange line for CBb3 against CBb3n is at 0.14.

What RC1 gave (2026-12-12): 28 `CBb3` and 47 `CBb3n` cells with at least 50 µm of IPL cable.

| Test | `CBb3` against `CBb3n` | Relabellings: median | p |
|---|---|---|---|
| Whole-profile distance | 0.14 | 0.07 | 0.01 |
| Median centroid, `CBb3n` minus `CBb3` | +0.009 of the IPL | 0.00 | 0.51 |
| Spread, `CBb3` minus `CBb3n` | −0.04 | 0.00 | 0.13 |

- **A small difference in shape, not in depth.** The mean profiles differ by about a seventh of their cable,
  twice what relabelling gives. The centroids do not differ: `CBb3` puts more cable at 0.40 to 0.55 (the INL
  side of the band both use), `CBb3n` more at 0.60 to 0.75. The bins 0.45, 0.50, 0.60, 0.65 and 0.70 carry about
  73 % of the distance.
- **Not from one label varying more.** The spreads are 0.23 and 0.28 (p = 0.13).
- **Compare it with a pair you trust.** `--a CBb5 --b CBb6`, two accepted types, gave a distance of 0.32 against a
  relabelling median of 0.09 (p = 0.0001), mostly from `CBb6` cable at 0.85 to 0.90 and `CBb5` cable at 0.70 to
  0.80; their median centroids differ by 0.04 (p = 0.03), so those two types differ a little in depth as well
  as in shape. OFF against ON (`--a CBa2 --b CBb5`) gave 0.88, every test at p ≤ 0.009. Against those, `CBb3` and
  `CBb3n` overlap far more than two accepted ON types do.

The relabelling median is not 0: with a few dozen cells, two random halves of one class differ by chance. Read the
distance against the relabellings, never against 0.

(strata-test-python)=
## Leave the axon out

A bipolar cell's axon crosses the outer IPL, and each bin it crosses gets its length. To check that a difference
lies in the arbor and not in how much axon was traced, test only the cable deeper than 0.35, renormalised. Start
`python` in the folder and paste:

% check: run
```python
from compare_cell_class import class_cells
from stratification import MIN_IPL_CABLE_UM, run
from stratification_test import p_values, profile_matrix, relabel_test

groups = {}
for label in ("CBb3", "CBb3n"):
    cells = class_cells(label)
    groups[label] = cells.index[cells["Label"] == label].tolist()
profiles, cells = run(groups)
shares = profile_matrix(profiles, cells, MIN_IPL_CABLE_UM)
arbor = shares.loc[:, shares.columns >= 0.35]
arbor = arbor.div(arbor.sum(axis=1), axis=0)
is_b = (cells.loc[arbor.index, "Class"] == "CBb3n").to_numpy()
centroid = cells.loc[arbor.index, "Centroid"].to_numpy(float)
observed, null = relabel_test(arbor, centroid, is_b, permutations=2000)
print(len(arbor), "cells; arbor-only distance", round(observed[0], 3), "; p =", round(p_values(observed, null)[0], 4))
```

On 2026-12-12 this gave 75 cells, an arbor-only distance of 0.141 and p = 0.01: the difference is in the arbor.

(strata-test-evidence)=
## Use it as split evidence

1. **Ask how the labels were given.** If annotators chose `CBb3n` for cells that stratify deeper, the test restates
   the labelling rule. Read the cells' notes and label history
   ([Which labels to trust](../explanation/which-labels-to-trust.md)).
2. **Rule out tracing.** A label whose cells were traced less far has more axon and less arbor in its profiles.
   Compare `IPLCable_um` in the cells file: on 2026-12-12 the median was 311 µm (`CBb3`) and 244 µm (`CBb3n`).
   Run the arbor-only test above.
3. **Run a pair you trust**, as above, and report both.
4. **Combine it** with partners
   ([Compare two cell classes' partner distributions](compare-two-cell-classes-partner-distributions.md)), soma
   spacing ([Test whether a class tiles the retina](test-whether-a-class-tiles-the-retina.md),
   [Test whether two cell classes are placed independently](test-whether-two-cell-classes-are-placed-independently.md))
   and molecular signature
   ([Export molecular (CMP) channel intensities per cell](export-cmp-channel-intensities-per-cell.md)), as listed in
   [Check whether splitting a cell class is supported](check-whether-splitting-a-cell-class-is-supported.md). Two
   types can share a stratum and differ in partners; one type can vary in depth across the retina. The decision to
   relabel belongs to the people who own the classification.

(strata-test-limits)=
## Limits

- **Cable, not synapses.** The profile weights depth by cable length. Where the cells make their synapses is in
  [Compare a class's synapse depths with its arbor](compare-synapse-depths-with-the-arbor.md).
- **Depth bins of 0.05.** The fitted IPL borders are uncertain by about 0.04 of the IPL on RC1, so differences of
  one bin are at the limit of what the borders resolve
  ([Place cells by depth in the retina](place-cells-by-depth-in-the-retina.md)). A border error is local, so it
  can shift one label's profiles if that label's cells lie in one part of the volume; check where the cells lie
  and `FarFromMarkers %` in the cells file.
- **"Not different" is weak evidence of one type.** With few cells, relabelling has few outcomes and a real
  difference can come out near chance.
- **Choose the pair before you look.** Testing every pair and reporting the striking one is a multiple test; for
  many pairs, control the false discovery rate as in
  [Test many class pairs at once](test-many-class-pairs-at-once.md).
- **RC1 only, one volume.** The IPL borders are marked only in RC1, and a result is a fact about this field of one
  retina.

(strata-test-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `stratification_test.py: error: no cell is labelled 'CBB3'; labels must match exactly, including case and spaces` | The label is not spelled as in RC1 | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md) |
| `<n> <a> and <n> <b> cells have 50 um of cable in the IPL; each class needs at least 3` | Too few cells of a label were traced into the IPL | Trace more of them first, or compare by another kind of evidence |
| `cell <ID>: no linked locations, left out` | The structure has no location links | Open it in Viking ([Find a cell](find-a-cell.md)) |
| `ModuleNotFoundError: No module named 'stratification'` (or another helper) | A shared script is not in the folder | Download all six scripts into one folder (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs it | Install the packages (step 1), or run without `--figure` |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |

(strata-test-references)=
## References

- Anderson MJ (2001) A new method for non-parametric multivariate analysis of variance. *Austral Ecology* 26:
  32-46. [doi:10.1111/j.1442-9993.2001.01070.pp.x](https://doi.org/10.1111/j.1442-9993.2001.01070.pp.x). The
  permutation test on distances between groups.
- Anderson MJ (2006) Distance-based tests for homogeneity of multivariate dispersions. *Biometrics* 62: 245-253.
  [doi:10.1111/j.1541-0420.2005.00440.x](https://doi.org/10.1111/j.1541-0420.2005.00440.x). The spread check.
