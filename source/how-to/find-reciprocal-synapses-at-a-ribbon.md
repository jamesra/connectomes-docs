---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/reciprocal_ribbons.py (this page's script)
  - "connectomes-docs:media/scripts/ribbon_partners.py (release_sites: halves linked to the same postsynaptic half merged)"
  - "connectomes-docs:media/scripts/connectivity_matrix.py (matrix_links: linked contacts oriented pre to post; cell-to-itself links left out; Counted)"
  - "connectomes-docs:media/scripts/preview_refresh.py (CurrentPositions: locations mapped through the current registration)"
  - connectomes-docs:media/scripts/motifs.py (cell-level loops and Return_um, linked)
  - "connectomes-docs:source/reference/example-volumes.md (rc1-volume-positions-stale)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; Structures and StructureLinks of the whole volume; Locations of the ribbon halves of cells labelled CBb3, CBb3n, CBb5 and CBb6 and of their linked conventional inputs; 2026-12-07)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (SliceToVolume1, the current registration; 2026-12-07)"
  - viking-net48:Clients/Viking/WebAnnotation/UI/AnnotationMenu.cs at 1a5191e21
---

(reciprocal-ribbons)=
# Find reciprocal synapses at a ribbon

For each ribbon release site of a bipolar cell class, find the partners that synapse back onto the same terminal
next to the ribbon, set the distance rule from the data, and count reciprocal sites per cell and class. The example
is RC1's ON cone bipolar labels `CBb3`, `CBb3n`, `CBb5` and `CBb6` (in RC1, `CBb` labels are ON and `CBa` labels
OFF cone bipolar cells). No account and no Viking.

A {term}`reciprocal synapse` at a ribbon is an {term}`amacrine cell` process that receives the bipolar cell's
ribbon and releases back onto the same terminal a short way off: local feedback that shapes what the terminal
releases next. In Viking it is two synapses, each with its own halves and {term}`structure link`
([Trace a dyad or triad](trace-a-dyad-or-triad.md)), so it can only be found from the links, and only "a short way
off" separates it from feedback elsewhere on the cell.

[Find reciprocal and serial motifs](find-reciprocal-and-serial-motifs.md) finds loops between two cell classes,
counted per synapse of the first class. This page works per ribbon release site of one bipolar class, takes every
partner whether it carries a label or not (a partner that synapses back is presynaptic, whatever its label), and
compares each return with chance on the same cell.

(reciprocal-ribbons-rule)=
## The distance rule

For each linked release site and each of its partner cells, the script looks for a linked conventional synapse from
that partner onto the same bipolar cell (a return) and measures:

| Column | Means |
|---|---|
| `Returns` | Linked conventional synapses from this partner onto the bipolar cell, anywhere on it. |
| `Return_um` | 3D distance in {term}`volume space` from the site's ribbon shapes to the nearest return's postsynaptic shapes, taking the closest pair of shapes. |
| `SectionsApart` | Sections between that closest pair (0: same section). |
| `ReturnSameSection_um` | The closest pair on one section only, from {term}`mosaic space` positions. It does not read the stored volume positions. |
| `Chance_um` | The control: as many conventional inputs as the partner returns, drawn at random from all linked conventional inputs onto the same cell, and the nearest to the ribbon; median of 50 draws. |
| `Reciprocal` | `Return_um` at most `--near` µm (default 1). |

A site counts as reciprocal when at least one of its partners is. Sites come from `ribbon_partners.py`: two ribbon
halves of one cell linked to the same postsynaptic half are one site ([Count ribbon synapse partners](count-ribbon-synapse-partners-dyads-and-triads-per-class.md)).

The 1 µm default is set from the data in step 1: most returns lie below it and almost no chance draw does. Look at
the figure before you keep it for another class or volume.

(reciprocal-ribbons-steps)=
## 1. Find the returns

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas matplotlib
   ```

2. Download {download}`reciprocal_ribbons.py <../../media/scripts/reciprocal_ribbons.py>`,
   {download}`ribbon_partners.py <../../media/scripts/ribbon_partners.py>`,
   {download}`connectivity_matrix.py <../../media/scripts/connectivity_matrix.py>`,
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>`,
   {download}`preview_refresh.py <../../media/scripts/preview_refresh.py>` and
   {download}`volume_frame_check.py <../../media/scripts/volume_frame_check.py>` into the folder (the last two are
   for step 3).
3. Run it for the four labels (under a minute; it reads every link of the volume once, then the positions of the
   ribbons and inputs):

   % check: run
   ```console
   python reciprocal_ribbons.py --label CBb3 --label CBb3n --label CBb5 --label CBb6 --out . --figure
   ```

It writes `rc1_<label>_reciprocal_partners.csv` (one row per linked site and partner cell, the columns above),
`rc1_<label>_reciprocal_cells.csv` (one row per bipolar cell) and `rc1_reciprocal_by_class.csv`, and prints one line
per label and the class table. On 2026-12-07:

| Label | Cells | Linked sites | Partners that return | Within 1 µm | Median `Return_um` | Chance within 1 µm | Median `Chance_um` | Reciprocal sites, pooled | Median of cells (10+ linked sites) |
|---|---|---|---|---|---|---|---|---|---|
| `CBb3` | 26 | 722 | 269 | 82 % | 0.38 µm | 3 % | 13.3 µm | 28 % | 22 % (16 cells) |
| `CBb3n` | 47 | 861 | 197 | 73 % | 0.52 µm | 2 % | 11.7 µm | 15 % | 14 % (21 cells) |
| `CBb5` | 25 | 1356 | 530 | 76 % | 0.46 µm | 2 % | 17.2 µm | 28 % | 26 % (19 cells) |
| `CBb6` | 16 | 631 | 117 | 64 % | 0.61 µm | 3 % | 13.4 µm | 12 % | 8 % (11 cells) |

```{figure} ../_static/figures/reciprocal-ribbons/rc1_reciprocal_distance.png
:alt: Four panels, one per label (CBb3, CBb3n, CBb5, CBb6), each a cumulative plot on a logarithmic distance axis with a dotted vertical line at 1 micrometre. A solid blue line with circles, the partner's synapse back onto the cell, rises steeply below the dotted line, then levels off at 100 per cent. A dashed orange line with squares, as many inputs drawn at random from the same cell, stays low until far beyond it.
:width: 90%

For each RC1 ON cone bipolar label, the share of partners' return synapses within each distance of the ribbon
(blue), against as many inputs drawn at random from the same cell (orange), from `reciprocal_ribbons.py --figure`
(RC1 OData, 2026-12-07). Dotted line: the 1 µm rule.
```

Text version: the distance axis runs from 0.05 to 100 micrometres. The blue line rises steeply between 0.1 and 1 micrometre and reaches 64 to 82 per cent at the dotted line, then reaches 100 per cent by about 30 micrometres. The orange line stays below 3 per cent until about 5 micrometres and rises between 5 and 30 micrometres. The number of returns written in the panels is 269, 197, 530 and 117.

How to read it:

- **Returns sit at the ribbon.** Three quarters of the partners that synapse back onto the cell do so within 1 µm of
  the ribbon they receive from, at a median of about half a micrometre. Inputs drawn at random from the same cell
  land there 2 to 3 % of the time. The return is local feedback, not a contact somewhere else on the terminal.
- **The rest return elsewhere.** A quarter of the returns are 1 to about 35 µm away, on another varicosity: a loop in
  the network, as on the motif page, not a reciprocal synapse at this ribbon.
- **The class share is a floor.** 12 to 28 % of linked sites have a reciprocal partner. Both synapses must be linked
  for one to count, and most halves are not (step 2).

(reciprocal-ribbons-check)=
## 2. Check the rule and the linking

Start `python` in the folder and paste. It prints the share of returns that count at 0.5, 1 and 2 µm, how well the
rule agrees when it reads only mosaic positions, how many sections apart ribbon and return are, and the per-cell
share with its rank correlation to the cell's linked inputs:

% check: run
```python
import pandas as pd

pd.set_option("display.width", 200)
labels = ("CBb3", "CBb3n", "CBb5", "CBb6")
partners = pd.concat(pd.read_csv(f"rc1_{label}_reciprocal_partners.csv") for label in labels)
cells = pd.concat(pd.read_csv(f"rc1_{label}_reciprocal_cells.csv") for label in labels)

returns = partners[partners["Return_um"].notna()]
print("Distance rule at 0.5, 1 and 2 um: share of returns that count as reciprocal (%)")
print(pd.DataFrame({f"{near} um": returns.groupby("Label")["Return_um"].apply(lambda d: round(100 * (d <= near).mean()))
                    for near in (0.5, 1, 2)}).to_string(), "\n")

shared = returns[returns["ReturnSameSection_um"].notna()]
agree = (shared["ReturnSameSection_um"] <= 1) == (shared["Return_um"] <= 1)
print(f"Returns sharing a section with the ribbon: {len(shared)} of {len(returns)}; "
      f"the 1 um verdict from mosaic positions agrees for {agree.sum()}")
print("Sections between ribbon and return (nearest pair):",
      returns["SectionsApart"].astype(int).clip(upper=5).value_counts().sort_index().to_dict(), "(5 = 5 or more)\n")

enough = cells[cells["LinkedSites"] >= 10]
print("Per cell with 10+ linked sites: Reciprocal % (quartiles), and its rank correlation with InputsLinked %")
for label, c in enough.groupby("Label", sort=False):
    q = c["Reciprocal %"].quantile([0.25, 0.5, 0.75]).round(1).tolist()
    rho = c["Reciprocal %"].rank().corr(c["InputsLinked %"].rank())
    print(f"  {label}: {len(c)} cells, {q[0]} / {q[1]} / {q[2]} %, rho {rho:.2f}")
```

On 2026-12-07:

```text
Distance rule at 0.5, 1 and 2 um: share of returns that count as reciprocal (%)
       0.5 um  1 um  2 um
Label
CBb3       65    82    88
CBb3n      48    73    82
CBb5       54    75    85
CBb6       43    64    68

Returns sharing a section with the ribbon: 475 of 1113; the 1 um verdict from mosaic positions agrees for 443
Sections between ribbon and return (nearest pair): {0: 137, 1: 275, 2: 205, 3: 145, 4: 105, 5: 246} (5 = 5 or more)

Per cell with 10+ linked sites: Reciprocal % (quartiles), and its rank correlation with InputsLinked %
  CBb3: 16 cells, 12.8 / 21.8 / 31.2 %, rho 0.79
  CBb3n: 21 cells, 10.6 / 14.3 / 17.5 %, rho 0.34
  CBb5: 19 cells, 19.8 / 25.8 / 32.8 %, rho -0.09
  CBb6: 11 cells, 1.5 / 8.0 / 13.6 %, rho 0.65
```

- **The rule is not knife-edge.** Moving it from 1 to 2 µm adds 4 to 10 points; halving it removes a fifth to a third of
  the returns, because a ribbon and its feedback synapse are both drawn as lines a few hundred nanometres long, and
  the distance is between those lines. Say which rule you used; compare classes only at the same rule.
- **Mosaic positions agree.** Where ribbon and return share a section, the same rule on the mosaic positions (what
  Viking draws) gives the same verdict for 443 of 475. In all 32 that differ, the nearest pair of shapes lies 1 to 5
  sections apart, within 1 µm, while the pair on the shared section is farther: a difference of geometry, not of
  stored positions.
- **Linking sets the per-cell share.** A reciprocal site needs the ribbon's link and the return's link. On `CBb3`
  and `CBb6` the share rises with the cell's linked inputs (rank correlation 0.79 and 0.65), so a class difference
  in `Reciprocal %` is a difference in linking until shown otherwise. `Returns within 1 um %` in
  `rc1_reciprocal_by_class.csv` (of the partners that return, the share that return at the ribbon) needs both links
  in its numerator and denominator, so it depends much less on linking; compare classes on it, and use the rules in
  [Measure linking completeness per class](measure-linking-completeness-per-class-before-a-partner-analysis.md) for
  `Reciprocal %`. The `50 %+ linked` rows of `rc1_reciprocal_by_class.csv` apply one such rule (half the cell's
  ribbon halves and half its input halves linked); here it keeps 1 to 9 cells per label.

(reciprocal-ribbons-stale)=
## 3. Check what stale volume positions do to the rule

`Return_um` reads the stored volume positions. RC1's are stale at the moment
({ref}`RC1 volume positions <rc1-volume-positions-stale>`): mapped through the current registration, half the
locations move by 0.6 µm or less, one in ten by more than 3 µm, and section 222 is a registration fault. A
1 µm rule could change with them. It barely does, because a ribbon and its return are a few sections apart (step 2)
and neighbouring sections' stored positions are off by nearly the same amount. Check it on one label by running the
script again on the positions the current registration gives (about a minute and a half; it reads each section's
transform once). In the same `python` session, paste:

% check: run
```python
from preview_refresh import CurrentPositions
import reciprocal_ribbons

current = CurrentPositions()
now, _, _ = reciprocal_ribbons.run(["CBb6"], fetch=current.get_all)
stored = pd.read_csv("rc1_CBb6_reciprocal_partners.csv")
both = stored.merge(now["CBb6"][["Site", "Partner", "Return_um"]], on=["Site", "Partner"], suffixes=("", "_now"))
both = both[both["Return_um"].notna()]
change = (both["Return_um"] - both["Return_um_now"]).abs()
flips = ((both["Return_um"] <= 1) != (both["Return_um_now"] <= 1)).sum()
print(current.summary())
print(f"{len(both)} returns: distance changed by a median {change.median():.2f} um, 90th percentile "
      f"{change.quantile(0.9):.2f} um; {flips} change their 1 um verdict")
```

On 2026-12-07 for `CBb6`: the stored positions were a median 0.45 µm from the current ones, but each ribbon-to-return
distance changed by a median 0.05 µm (0.23 µm at the 90th percentile), and 1 of 117 returns changed its verdict.
Over all four labels, 21 of 1113 did.

What this means for distance rules on RC1 until the positions are refreshed:

- **Short distances over a few sections are safe.** The shift that staleness adds is shared by neighbouring
  sections; a rule of about a micrometre between shapes a few sections apart is not moved by it.
- **Long distances, or many sections apart, are not.** A distance across tens of sections (a loop onto another
  varicosity, a return 20 µm away) mixes sections with different offsets, up to several µm. Don't set a rule there
  from stored positions; run it on current positions as above, or wait for the refresh
  ([Preview what a volume-position refresh will change](preview-what-a-volume-position-refresh-will-change-before-it-runs.md)).
- **Section 222.** Its offset is a registration fault that a refresh will not fix. Check returns whose ribbon or
  return lies on sections 221 to 223 by eye, or by `ReturnSameSection_um` when they share a section.

(reciprocal-ribbons-use)=
## 4. Look at the sites in Viking

Every ID opens in Viking with **Go to Structure ID** (F11), like a cell number ([Find a cell](find-a-cell.md)): `Site`
and `RibbonIDs` are the ribbon halves, `ReturnID` the return's postsynaptic half on the bipolar cell, `Partner` the
partner cell. Open a few reciprocal sites and a few returns over 1 µm before you report a number: the near ones
should show the amacrine process with vesicles beside the ribbon, the far ones a return on another varicosity.

Write the rule, the date and the cells kept into the methods
([Make an analysis reproducible](make-an-analysis-reproducible.md)).

(reciprocal-ribbons-limits)=
## Limits

- **Both synapses must be linked.** A reciprocal synapse whose ribbon or return half is unlinked is not found; the
  counts are floors that rise with linking.
- **The partner must be one structure.** If the process that receives the ribbon and the process that synapses back
  were traced as two separate pieces, never joined, the return belongs to another "cell" and is missed. Most
  unlabelled ribbon partners are such pieces ([Check whether unlabelled partners are fragments](check-whether-unlabelled-partners-are-fragments.md)).
- **Distances are between drawn shapes.** Lines are a few hundred nanometres long and sections 70 nm thick; a
  distance below about 0.2 µm says the two were drawn next to each other, not how far apart the active zones are.
- **Labels are not used, and not checked.** A partner that synapses back is counted whatever its label. On
  2026-12-07 one partner labelled `GC` (cell 61836) has a conventional synapse onto a `CBb6` cell; a ganglion cell
  making a conventional synapse is a label or annotation to check, not a finding.
- **Ribbon sites only.** Conventional outputs of the bipolar cell are not counted here.

(reciprocal-ribbons-troubleshooting)=
## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `<label>: 0 cells, 0 linked sites, ...` | The label is not spelled as in RC1, or none of its ribbons is linked | Copy the label from the label list in [Query annotations with OData](query-annotations-with-odata.md) |
| `ModuleNotFoundError: No module named 'ribbon_partners'` | A script is not in the folder | Download all seven scripts into one folder (step 1) |
| `FileNotFoundError: ... rc1_CBb3_reciprocal_partners.csv` | Step 2 ran in another folder than step 1 | Start `python` in the folder that holds the CSV files |
| `ModuleNotFoundError: No module named 'volume_frame_check'` | Step 3 needs both mapping scripts | Download `preview_refresh.py` and `volume_frame_check.py` (step 1) |
| `requests.exceptions.ReadTimeout` | The OData service or the transform server was slow | Run the command again |

## Reference

Dowling JE, Boycott BB (1966). Organization of the primate retina: electron microscopy. *Proceedings of the Royal
Society of London B* 166: 80-111. Reciprocal synapses at bipolar cell dyads.
