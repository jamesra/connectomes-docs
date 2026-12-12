---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/partner_profile_test.py
  - connectomes-docs:media/scripts/class_split_test.py (split_profiles)
  - connectomes-docs:media/scripts/partner_outliers.py (partner_profiles, MIN_LINKS)
  - connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links, NO_LABEL, OTHER)
  - connectomes-docs:media/scripts/partner_classes.py (structure_types)
  - connectomes-docs:media/scripts/compare_cell_class.py (get_all)
  - "Anderson MJ (2001). A new method for non-parametric multivariate analysis of variance. Austral Ecology 26: 32-46."
  - "PubMed:16542252 (Anderson 2006, dispersion test)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (all Structures ID/ParentID/TypeID/Label, all StructureLinks, StructureTypes; 2026-12-07)"
---

(compare-partner-distributions)=
# Compare two cell classes' partner distributions

Test whether two RC1 cell classes, such as the ON cone bipolar classes `CBb5` and `CBb6`, divide their contacts
among partner classes differently: one permutation test on each cell's whole partner profile, split into outputs,
inputs and gap junctions, with each cell as one sample. The script reads RC1's public OData service; no account and
no Viking.

Use it when you ask "do these two classes connect differently, and in which direction?". Related pages answer
narrower questions:

- One square of the matrix, with an interval:
  [Put a confidence interval on one connectivity-matrix square](put-a-confidence-interval-on-one-connectivity-matrix-square.md).
- Every square at once: [Test many class pairs at once](test-many-class-pairs-at-once.md).
- Whether two labels that may be one type should be split, and a p-value per partner:
  [Check whether splitting a cell class is supported](check-whether-splitting-a-cell-class-is-supported.md).
- One measure per cell (field size, cable):
  [Compare two cell classes statistically](compare-two-cell-classes-statistically.md).

(partner-distribution-what)=
## What the script tests

1. **A partner profile per cell.** For every cell labelled `--a` or `--b` with at least 10 linked contacts onto
   labelled cells: the share of those contacts in each kind and partner class (`out > GC`, `in < AC`,
   `gj = GAC Aii`), as in
   [Find cells whose partners differ from their class](find-cells-whose-partners-differ-from-their-class.md).
   Partners labelled `--a` or `--b` are merged into one partner class (`gj = CBb5|CBb6`), as in
   [Check whether splitting a cell class is supported](check-whether-splitting-a-cell-class-is-supported.md), so a
   class's contacts with its own kind count the same way for both.
2. **One distance between the classes.** Average the profiles of each class's cells, each cell once, and take the
   total variation distance between the two means: half the sum of the absolute differences of the shares. It is
   the share of contacts that would have to move to another partner class to make the two means equal, from 0 (the
   same) to 1 (no partner in common).
3. **Its parts.** The distance is a sum over partners, so it splits exactly into the part from outputs (`out`), from
   inputs (`in`) and from gap junctions (`gj`), and into one part per partner.
4. **A p-value per part.** Shuffle the class labels over the cells 10,000 times, keeping the class sizes, and count
   how often a shuffle gives a part at least as large. This is a permutational analysis of variance on two groups
   (Anderson 2001) with the total variation distance.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/partner_profile_test.py
:language: python
:start-after: "# [parts]"
:end-before: "# [/parts]"
```

Two checks come with it:

- **Contacts as samples.** The same distance from the pooled contacts of each class, tested by shuffling contacts
  instead of cells. This is what a chi-squared test on the matrix does. It is shown so you can see how much too
  confident it is; do not report it.
- **Spread.** The mean distance of each class's cells from their own class's mean, and a p-value for the
  difference (Anderson 2006). A whole-profile test can come out small partly because one class's cells vary more
  than the other's; a large difference in spread is worth reporting beside the result.

(partner-distribution-run)=
## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`partner_profile_test.py <../../media/scripts/partner_profile_test.py>`,
   {download}`class_split_test.py <../../media/scripts/class_split_test.py>`,
   {download}`partner_outliers.py <../../media/scripts/partner_outliers.py>`,
   {download}`class_pair_tests.py <../../media/scripts/class_pair_tests.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.
3. Run it with the two classes, spelled as in the matrix:

   % check: run
   ```console
   python partner_profile_test.py --a CBb5 --b CBb6 --out . --figure
   ```

   It takes about half a minute. It prints one row per part, the partners that differ most and the spread, and
   writes `rc1_CBb5_vs_CBb6_profile_test.csv`, `rc1_CBb5_vs_CBb6_profile_partners.csv` and
   `rc1_CBb5_vs_CBb6_profiles.png`.

`--min-links` changes the 10-link rule and `--min-cells` the 15 cells a label needs to be a partner class of its own.

(partner-distribution-read)=
## Read the result

```{figure} ../_static/figures/partner-profile-test/rc1_CBb5_vs_CBb6_profiles.png
:alt: Two panels. Top, horizontal bar pairs for the 10 partners that differ most between CBb5 (22 cells, solid dark blue) and CBb6 (15 cells, hatched orange), as the mean share of a cell's linked contacts. Bottom, one row each for the whole profile, outputs, inputs and gap junctions: a grey bar for 95 percent of random relabellings and an orange diamond for the two classes, right of its bar in every row except outputs.
:width: 85%

`CBb5` against `CBb6`: the partners that differ most (top), and each part of the distance against random
relabellings of the cells (bottom), from `partner_profile_test.py --a CBb5 --b CBb6 --figure` (RC1 OData,
2026-12-07).
```

Text version: top, gap junctions with GAC Aii are about 15 percent for CBb5 and 36 for CBb6; inputs from AC about 28 for CBb5 and 12 for CBb6; gap junctions with CBb5 or CBb6 about 17 for CBb5 and 2 for CBb6; the other seven bars are at most 11 percent. Bottom, each grey bar has a tick at the median of the relabellings. The whole profile diamond is at 0.38, p = 0.0001; outputs at 0.07, inside the grey bar, p = 0.16; inputs at 0.12, p = 0.0003; gap junctions at 0.19, p = 0.0001.

What RC1 gave (2026-12-07): 22 `CBb5` and 15 `CBb6` cells with at least 10 linked contacts onto labelled cells.

| Part | Distance | Relabellings: median | p, cells as samples | p, contacts as samples |
|---|---|---|---|---|
| Whole profile | 0.38 | 0.13 | 0.0001 | 0.0001 |
| Outputs | 0.07 | 0.05 | 0.16 | 0.0001 |
| Inputs | 0.12 | 0.03 | 0.0003 | 0.0001 |
| Gap junctions | 0.19 | 0.05 | 0.0001 | 0.0001 |

- **The classes connect differently.** About two fifths of the contacts in one class's mean profile would have to
  change partner to make the two means equal; random relabellings of the same cells give about an eighth.
- **Through coupling and inputs, not outputs.** Gap junctions carry the largest part: `CBb6` cells give about a
  third of their contacts to gap junctions with AII amacrine cells, `CBb5` cells about a sixth; and `CBb5` cells
  give about a sixth to gap junctions with `CBb5` or `CBb6` cells, `CBb6` cells almost none. `CBb5` cells receive more of their inputs from amacrine cells (`in < AC`).
  The outputs part is within what relabelling gives.
- **Contacts as samples would have said otherwise.** Pooling the 3,247 contacts calls the outputs different at
  p = 0.0001. The cells disagree about their outputs as much as the two classes do; only the cell-level test sees
  that.
- **Spread:** 0.29 for `CBb5` and 0.35 for `CBb6` (p = 0.25), so the result is not an artefact of one class
  varying more.

As a check that the test sees a difference everyone expects, OFF against ON cone bipolar cells (`--a CBa --b CBb5`)
gave a whole-profile distance of 0.54 with every part at p ≤ 0.0002 on 2026-12-07: `CBa` cells receive synapses
from AII amacrine cells, `CBb5` cells couple to them.

The two CSV files:

| File, column | Means |
|---|---|
| `_profile_test.csv`: `Part` | `whole profile`, `outputs`, `inputs` or `gap junctions`. |
| `_profile_test.csv`: `Distance`, `NullMedian`, `Null95`, `p` | The part, the median and 95th percentile of the relabellings, and the share at least as large. |
| `_profile_test.csv`: `PooledDistance`, `Pooled_p` | The same with contacts as samples: for comparison only. |
| `_profile_partners.csv`: `Partner`, `A_pct`, `B_pct` | Each class's mean share of contacts with that partner. |
| `_profile_partners.csv`: `Part`, `ShareOfDistance_pct` | The partner's part of the distance, and that as a share of the whole. |

The partner table has no p-values. For a test per partner, with the false discovery rate controlled, use
[Check whether splitting a cell class is supported](check-whether-splitting-a-cell-class-is-supported.md) with the
same two labels.

(partner-distribution-python)=
## Use it in Python

To test one kind of contact on its own, for example only the inputs, start `python` in the folder and paste:

% check: run
```python
from connectivity_matrix import matrix_links
from class_split_test import split_profiles
from partner_profile_test import profile_test, p_values

links, _ = matrix_links()
shares, is_b = split_profiles(links, "CBb5", "CBb6")
inputs = shares[[name for name in shares.columns if name.startswith("in ")]]
keep = (inputs.sum(axis=1) > 0).to_numpy()
inputs = inputs[keep].div(inputs[keep].sum(axis=1), axis=0)
observed, null = profile_test(inputs, is_b[keep], permutations=2000)
print(keep.sum(), "cells; input distance", round(observed[0], 3), "; p =", round(p_values(observed, null)[0], 4))
```

This asks a different question from the `inputs` row above. The row is the inputs' part of the whole profile, so
it also grows when one class has more inputs overall; renormalised, the inputs alone are compared, whatever share
of each cell's contacts they are. On 2026-12-07, 35 cells with any linked input gave an input distance of 0.25,
p = 0.02: the input partners differ too, more weakly than the whole profile.

(partner-distribution-traps)=
## Traps

- **The share of each kind is part of the profile.** A class whose cells were traced mostly for gap junctions has
  a larger `gj` share, and the whole profile differs even if the partners within each kind are the same. Compare
  how the two classes were traced ([Compare the cells of one class](../tutorials/compare-cells-of-one-class.md))
  and test each kind on its own (above).
- **Linked contacts onto labelled cells only.** Unlinked contacts and partners with no label, or a label fewer than
  15 cells carry, are left out. Check how much of each class is linked in the coverage table of
  [Build a class-by-class connectivity matrix](../tutorials/build-a-connectivity-matrix.md).
- **Labels on both sides.** A difference in `gj = GAC Aii` is only as good as the AII labels and the links to them
  ([Which labels to trust](../explanation/which-labels-to-trust.md)).
- **Small classes.** With fewer than about 8 cells per class, relabelling has few distinct outcomes and the test
  can miss a real difference. Report the per-partner shares and the cell counts.
- **Choose the pair before you look.** Testing every pair of classes and reporting the striking ones is a multiple
  test; for that, use [Test many class pairs at once](test-many-class-pairs-at-once.md).
- **One volume.** A difference between classes in RC1 is a fact about this piece of one retina.

(partner-distribution-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `0 CBb5 and 15 CBb6 cells have 10 linked contacts onto labelled cells; each class needs at least 3 (check the spelling, or lower --min-links)` | A class is misspelt, or its cells have few links | Copy the label from the matrix; lower `--min-links` and say so when you report |
| `partner_profile_test.py: error: the following arguments are required: --a, --b` | A class is missing | Give both `--a` and `--b` |
| `ModuleNotFoundError: No module named 'class_split_test'` | A helper script is not in the folder | Download all seven scripts into one folder (step 2) |
| `ModuleNotFoundError: No module named 'matplotlib'` | `--figure` needs it | Install the packages (step 1), or run without `--figure` |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |

(partner-distribution-references)=
## References

- Anderson MJ (2001) A new method for non-parametric multivariate analysis of variance. *Austral Ecology* 26:
  32-46. [doi:10.1111/j.1442-9993.2001.01070.pp.x](https://doi.org/10.1111/j.1442-9993.2001.01070.pp.x). The
  permutation test on distances between groups.
- Anderson MJ (2006) Distance-based tests for homogeneity of multivariate dispersions. *Biometrics* 62: 245-253.
  [doi:10.1111/j.1541-0420.2005.00440.x](https://doi.org/10.1111/j.1541-0420.2005.00440.x). The spread check.
