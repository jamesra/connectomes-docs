---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/class_independence.py
  - connectomes-docs:media/scripts/mosaic_regularity.py (somata, BIN_UM, MAX_UM, RING_SAMPLES_PER_UM, MIN_SOMA_UM)
  - connectomes-docs:media/scripts/edge_effects.py (volume_edge, distance_inside, nm_per_px)
  - connectomes-docs:media/scripts/morphometrics.py (polygon_area)
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); every Location with OffEdge true; Structures and Locations of every cell labelled GAC Aii, CBb5, CBb3 and CBb3n; 2026-12-07)"
  - "Rehearsal 2026-12-12, RC1 OData after the volume-position update: class_independence.py --a 'GAC Aii' --b CBb5 --figure; --a CBb3 --b CBb3n; the AII halves control on this page"
  - "PubMed:10688875 (Rockhill, Euler and Masland 2000), 14556292 (Eglen et al. 2003), 2049333 (Rodieck 1991)"
  - "Lotwick HW, Silverman BW (1982) J R Stat Soc B 44: 406-413 (random shift test)"
---

(class-independence)=
# Test whether two cell classes are placed independently

Test whether the somata of two RC1 cell classes, such as AII amacrine cells (`GAC Aii`) and `CBb5` ON cone bipolar
cells, ignore each other's positions, or whether one keeps away from (or close to) the other: the cross
nearest-neighbour distance and the cross density recovery profile, against random shifts of one class's pattern
in the same region. The script reads RC1's public OData service; no account and no Viking.

Cells of one type keep away from each other; cells of different types are usually placed independently, even when
they are synaptic partners (Rockhill, Euler and Masland 2000). So a test of independence answers two questions:

- **Do two classes interact in development?** A class whose somata avoid, or cluster around, another class's
  somata is the exception, worth reporting.
- **Are two labels two types?** Two random halves of one mosaic keep away from each other: each soma's empty zone
  holds no soma of either half. Two types do not. Eglen et al. (2003) used this to show that dopaminergic amacrine
  cells in two layers are one population. Here it is evidence about a split, beside
  [Test whether a class tiles the retina](test-whether-a-class-tiles-the-retina.md), which tests each label's own
  spacing.

For one class's spacing, density and the check that every soma was found, see
[Measure a class's mosaic](measure-a-class-mosaic-regularity-and-density.md).

(independence-what)=
## What the script measures

| Measure | Means |
|---|---|
| **Soma position** | The centre of the widest circle or outline drawn on the cell, in volume X and Y (µm), as in [Measure a class's mosaic](measure-a-class-mosaic-regularity-and-density.md). Cells with no soma (radius under 2 µm) are left out. |
| **Region** | The volume's lateral edge: the convex hull of every location marked Off Edge. |
| **Cross nearest-neighbour distance** | From each soma of one class to the nearest soma of the other, averaged over the somata further from the edge than from that neighbour (no nearer one can hide beyond the edge). Both directions: `--a` to `--b` and `--b` to `--a`. Larger than chance: the classes keep apart; smaller: they lie together. |
| **Cross density recovery profile** | The density of `--b` somata in 5 µm rings around each `--a` soma, divided by `--b`'s mean density (Rodieck 1991, for two classes). Each ring's area counts only inside the region. 1 means `--b` somata are as common there as anywhere; below 1 near 0 µm, they keep away. |
| **Random shifts** | 1000 copies of the `--b` pattern shifted as a whole, 20 to 80 µm in a random direction. Each class keeps its own spacing; only the relation between them is broken (Lotwick and Silverman 1982). Each shift uses only the part of the region both the data and the shifted data cover. |
| **p** | Two-sided: twice the smaller share of shifts at or beyond the observed value on either side. |

Random points are the wrong baseline here: each class is itself a regular mosaic, so random points would make any
two mosaics look related. The shift keeps both mosaics as they are.

% check: skip shown for reading; the same code runs from the downloaded script
```{literalinclude} ../../media/scripts/class_independence.py
:language: python
:start-after: "# [cross]"
:end-before: "# [/cross]"
```

(independence-run)=
## Run it

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`class_independence.py <../../media/scripts/class_independence.py>`,
   {download}`mosaic_regularity.py <../../media/scripts/mosaic_regularity.py>`,
   {download}`edge_effects.py <../../media/scripts/edge_effects.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`morphometrics.py <../../media/scripts/morphometrics.py>`,
   {download}`cable_distance.py <../../media/scripts/cable_distance.py>`,
   {download}`synapse_density.py <../../media/scripts/synapse_density.py>` and
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>` into the folder.
3. Run it with the two labels, spelled exactly as in RC1:

   % check: run
   ```console
   python class_independence.py --a "GAC Aii" --b CBb5 --out . --figure
   ```

   It takes two to three minutes, most of it measuring the shifted patterns. It prints both cross nearest-neighbour distances against the shifts and the rings
   that fall outside the shifts' 95 % band, and writes `rc1_GAC_Aii_x_CBb5_cross.csv` (one row per ring: `Ratio`,
   `Shift2.5`, `Shift97.5`, `p`) and `rc1_GAC_Aii_x_CBb5_cross.png`.

`--runs` changes the number of shifts and `--min-soma-um` the smallest soma radius.

(independence-read)=
## Read the result

```{figure} ../_static/figures/class-independence/rc1_GAC_Aii_x_CBb5_cross.png
:alt: Three panels, one above the other. Top, a map of the RC1 volume with a dashed edge, dark blue circles for AII somata and orange triangles for CBb5 somata, mixed with no visible pattern. Middle, density of CBb5 somata around AII somata in rings, an orange step line inside a grey band for random shifts, with a dashed line at 1. Bottom, two nearest-neighbour distances as orange diamonds inside grey bars. Numbers in the text version below.
:width: 85%

RC1 AII amacrine and `CBb5` somata (top), the density of `CBb5` somata around AII somata (middle) and the cross
nearest-neighbour distances (bottom), each against random shifts of the `CBb5` pattern, from
`class_independence.py --a "GAC Aii" --b CBb5 --figure` (RC1 OData, 2026-12-12).
```

Text version: Three panels, one above the other. Top, a map of the RC1 volume about 250 micrometres across with its edge as a dashed polygon, 39 dark blue circles for AII amacrine somata and 20 orange triangles for CBb5 somata, both spread evenly and mixed with no visible pattern between them. Middle, the density of CBb5 somata around AII somata in 5 micrometre rings from 0 to 60 micrometres, as a ratio of the mean density: an orange step line between about 0.8 and 1.6, inside a grey band for 95 percent of random shifts that is widest near 0 (0 to 3.6) and narrows to about 0.6 to 1.5 at 60 micrometres; a dashed line marks 1. Bottom, two rows: AII to nearest CBb5 at 17.8 micrometres and CBb5 to nearest AII at 14.6, each an orange diamond inside a grey bar for 95 percent of random shifts, near the bar's median tick.

What RC1 gave (2026-12-12):

| | AII to `CBb5` | `CBb5` to AII |
|---|---|---|
| Somata (cells left out with no soma) | 39 (35) | 20 (5) |
| Mean cross nearest-neighbour distance | 17.8 µm | 14.6 µm |
| Random shifts: median (95 %) | 16.8 µm (13.7 to 19.8) | 13.4 µm (10.0 to 16.6) |
| p | 0.57 | 0.47 |

- **Placed independently.** Neither distance differs from the shifts, and every ring of the cross profile lies
  inside the shifts' band. AII cells and `CBb5` cells are coupled by gap junctions
  ([Map a gap-junction coupling network](map-a-gap-junction-coupling-network.md)), yet their somata ignore each
  other, as Rockhill et al. (2000) found for connected types in rabbit retina.
- **The band is wide near 0 µm.** Few somata of a sparse class lie within 10 µm of another soma, so the first rings
  can say little; the nearest-neighbour distances carry most of the test.

(independence-control)=
## Check that the test can see a dependence

Before you read "independent" as a finding, show that the test detects two halves of one mosaic. Split the AII
somata at random into two halves and test one half against the other. Start `python` in the folder and paste:

% check: run
```python
import numpy as np
from edge_effects import nm_per_px, volume_edge
from mosaic_regularity import somata
from class_independence import shift_test, two_sided

region = volume_edge() * nm_per_px() / 1000
points = somata("GAC Aii")[0][["X_um", "Y_um"]].to_numpy(float)
half = np.random.default_rng(1).permutation(len(points)) < len(points) // 2
observed, null = shift_test(points[half], points[~half], region, runs=500)
p = two_sided(observed, null)
print("cross NND", observed[:2].round(1), "p", p[:2].round(3))
print("rings 0-25 um:", observed[2:7].round(2), "p", p[2:7].round(3))
```

On 2026-12-12 the halves of 19 and 20 somata had no soma of the other half within 15 µm, mean cross
nearest-neighbour distances of 33.9 and 32.3 µm, and p = 0.05 and 0.02: the test sees the shared mosaic, but only
just: one mosaic split in two, the strongest dependence there is between two sets of somata, gives a p near 0.03
with RC1's few dozen somata, and single rings say less still (p 0.1 to 1). "Independent" in RC1 means "no
dependence this small sample can see".

(independence-split)=
## Use it as split evidence

`--a CBb3 --b CBb3n` gave, on 2026-12-12, 20 and 37 somata, mean cross nearest-neighbour distances of 13.7 µm
(shifts: median 12.9, p = 0.59) and 17.3 µm (median 17.0, p = 0.84), and no ring outside the shifts' band. Halves
of one mosaic keep apart (above); these two labels do not. With
[Test whether a class tiles the retina](test-whether-a-class-tiles-the-retina.md), where each label is a regular
mosaic of its own, the spacing supports two types.

1. **Check the labels were not given by position.** If an annotator chose a label to fill a gap in one label's
   mosaic, spacing restates the labelling rule ([Which labels to trust](../explanation/which-labels-to-trust.md)).
2. **Check both classes were found everywhere** (the empty-area share and the profile's plateau in
   [Measure a class's mosaic](measure-a-class-mosaic-regularity-and-density.md)). A class traced only in one part
   of the volume looks clustered around whatever lies there.
3. **Run the control above** and report it beside the result.
4. **Combine it** with partners, stratification and molecular signature
   ([Check whether splitting a cell class is supported](check-whether-splitting-a-cell-class-is-supported.md),
   [Compare two labels' stratification profiles](compare-two-labels-stratification-profiles.md)). The decision to
   relabel belongs to the people who own the classification.

(independence-limits)=
## Limits

- **Somata seen en face.** Positions are `VolumeX` and `VolumeY`; depth is ignored. Somata in different tiers of
  the inner nuclear layer can lie above each other en face, so two classes can be closer en face than their somata
  could be in one layer. Two classes in one tier cannot overlap at all, and that alone gives a small empty zone of
  about one soma diameter that is not an interaction.
- **Shifts of 20 to 80 µm.** Shorter shifts keep part of the relation they should break; longer ones leave too
  little of the region in common. A dependence that reaches further than 20 µm is partly kept by the shortest
  shifts, which makes the test conservative.
- **The region is the hull of the Off Edge marks**, and each shift uses less of it. Somata outside the hull are not
  used.
- **One volume.** A result in RC1 is a fact about this field of one retina.

(independence-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `class_independence.py: error: no cell is labelled '<label>'; labels are case- and space-sensitive` | The label is not spelled as in RC1 | Copy it from the label list in [Query annotations with OData](query-annotations-with-odata.md); quote labels with spaces |
| `class_independence.py: error: 2 somata of '<label>' with a radius of 2.0 um or more; need 3` | Too few cells of the class were traced to a soma | Check the cells in Viking; lower `--min-soma-um` only if their somata are drawn with small circles |
| `class_independence.py: error: give two different labels` | `--a` and `--b` are the same | Use the control above to test one class against itself |
| `ModuleNotFoundError: No module named 'mosaic_regularity'` (or another helper) | A shared script is not in the folder | Download all nine scripts into one folder (step 2) |
| `requests.exceptions.HTTPError: 5xx` | The OData server is busy | Run again |

(independence-references)=
## References

- Rockhill RL, Euler T, Masland RH (2000) Spatial order within but not between types of retinal neurons. *Proc
  Natl Acad Sci USA* 97: 2303-2307. [doi:10.1073/pnas.030413497](https://doi.org/10.1073/pnas.030413497).
- Eglen SJ, Raven MA, Tamrazian E, Reese BE (2003) Dopaminergic amacrine cells in the inner nuclear layer and
  ganglion cell layer comprise a single functional retinal mosaic. *J Comp Neurol* 466: 343-355.
  [doi:10.1002/cne.10891](https://doi.org/10.1002/cne.10891). Cross-correlation as evidence for one population.
- Lotwick HW, Silverman BW (1982) Methods for analysing spatial processes of several types of points. *J R Stat
  Soc B* 44: 406-413. [doi:10.1111/j.2517-6161.1982.tb01221.x](https://doi.org/10.1111/j.2517-6161.1982.tb01221.x).
  The random shift test.
- Rodieck RW (1991) The density recovery profile: a method for the analysis of points in the plane applicable to
  retinal studies. *Vis Neurosci* 6: 95-111.
  [doi:10.1017/s095252380001049x](https://doi.org/10.1017/s095252380001049x).
