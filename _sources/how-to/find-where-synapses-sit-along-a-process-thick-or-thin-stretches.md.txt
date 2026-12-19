---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/synapse_density.py (load_skeleton: the largest linked piece as segments in µm, radius from volume_radius_px, type_code per location; place_contacts: each contact on its nearest segment, Gap_um, OnUnlinkedPiece; MAX_GAP_UM = 1.0)"
  - "connectomes-docs:media/scripts/cell_skeleton.py (volume_radius_px: circle radius from VolumeShape's rim, outline radius sqrt(area / pi); build_tree rooted at the widest location)"
  - "connectomes-docs:media/scripts/ipl_depth.py (load_ipl, IPL.depth, volume_scale)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (class_cells: exact label match; get_all; CONTACTS)"
  - "connectomes-docs:source/how-to/measure-process-calibre-by-ipl-depth-across-a-class.md (circles and outlines kept apart; the soma rule, 2 µm and 1.5 soma radii)"
  - "Viking:AnnotationInterfaces/LocationType.cs (TypeCode: 0 point, 1 circle, 3 polyline, 4 polygon, 6 curve polygon)"
  - "Rehearsal 2026-12-12, RC1 OData after the volume-position update: steps 3 to 5 of this page for GAC Aii and for RodBC"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); StructureTypes; boundary markers; every cell labelled GAC Aii and RodBC: Locations, LocationLinks, child Structures of the contact types and their Locations; 2026-12-07)"
  - "PubMed:1460111 (Strettoi, Raviola and Dacheux 1992, J Comp Neurol 325:152-168: AII lobular appendages in sublamina a make the chemical output onto cone bipolar axon endings; gap junctions with cone bipolar arborizations in S3-S4 and with other AII cells in S5; rod bipolar input in S5)"
  - "PubMed:2351763 (Strettoi, Dacheux and Raviola 1990, J Comp Neurol 295:449-466: rod bipolar output mainly onto AII and indoleamine-accumulating amacrine cells; dominant input from reciprocal amacrine synapses)"
  - "PubMed:21311605 (Anderson et al. 2011, RC1)"
---

# Find where synapses sit along a process: thick or thin stretches

Place every synapse and gap junction of a class on its cell's skeleton, read the process calibre there, and test
whether contacts sit on thicker or thinner stretches than the rest of the same cell at the same IPL depth. The code
reads RC1's public OData service; no account and no Viking.

Where a contact sits on a process matters for models and for anatomy. A synapse on a thick swelling sees a lower
local {term}`input resistance` than one on a thin stalk, and output sites often sit on varicosities or appendages. The AII
amacrine cell is the clear case: its lobular appendages in the OFF layers make its chemical output onto cone bipolar
axon endings, and its gap junctions with cone bipolar cells and other AII cells lie in the ON layers
(Strettoi et al. 1992).

## Why the comparison needs a control

A process's calibre changes with IPL depth ([Measure process calibre by IPL depth across a class](measure-process-calibre-by-ipl-depth-across-a-class.md)),
and each contact type sits at its own depths. So a contact type can look "thick" only because it sits in the layer
where the whole cell is thick. The code ranks each contact's calibre twice, against the same cell's circles:

| Column | Compared with | Answers |
|---|---|---|
| `RankInIPL` | the cell's circles anywhere in the IPL | Is the contact on thick cable? (mixes depth and local calibre) |
| `RankInBand` | the cell's circles in the same tenth of the IPL depth | Is the contact on a thicker stretch than the cable around it at that depth? |

A rank is the share of the pool's cable that is thinner than the process at the contact (ties count half), so 0.5
means calibre plays no part. Each circle stands for the cable it represents: half the link to its parent and half
the links to its children, so a process cut along its length is not under-counted. Each cell gives one median rank
per contact type (cells with at least 5 such contacts, 10 circles in the band), and a sign test asks whether more
cells lie above 0.5 than below ([Statistics across cells and tracing bias](../explanation/statistics-across-cells-and-tracing-bias.md)).

Only circles are ranked. A circle stays inside the membrane; an outline goes round the whole profile and grows with
slant, forks and swellings, so the two measure different things
([Measure process calibre by IPL depth across a class](measure-process-calibre-by-ipl-depth-across-a-class.md)).
How often contacts sit on an outline is reported apart.

## Place the contacts and rank them

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas grpcio protobuf
   ```

   The scripts read corrected positions from the correction service: do its [one-time setup](set-up-the-correction-service-for-the-measurement-scripts.md) (three more files and one environment variable) before you run them.

2. Download {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>` and
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` into the folder.

3. Start `python` in the folder and paste this. For each AII cell it builds the skeleton (the largest linked piece,
   in volume space), places each contact on its nearest skeleton segment (`place_contacts`, as in
   [Measure synapse density along a cell](measure-synapse-density-along-a-cell.md)), keeps those within 1 µm of the
   process surface and not on an unlinked piece, and takes the nearer of the segment's two locations as the
   contact's location. It takes about 3 minutes for the AII cells:

   % check: run
   ```python
   import numpy as np
   import pandas as pd
   from compare_cell_class import class_cells, get_all
   from ipl_depth import load_ipl, volume_scale
   from synapse_density import MAX_GAP_UM, load_skeleton, place_contacts

   SHAPES = {1: "circle", 4: "outline", 6: "outline"}  # sized shapes (LocationType.cs)
   SOMA_UM = 2.0                                        # a widest location at least this radius is a soma
   ipl, (sx, sy, sz) = load_ipl(), volume_scale()
   types = {row["ID"]: row["Name"].strip() for row in get_all("StructureTypes", {"$select": "ID,Name"})}

   def cell_tables(cell):
       """The cell's skeleton locations (shape, diameter, cable each stands for) and its contacts, each on a location."""
       skel = load_skeleton(cell, (sx, sz), trim_um=2.0)
       if not skel.edges:
           return pd.DataFrame(), pd.DataFrame()
       child, up = np.array(skel.edges).T
       nodes = pd.DataFrame({"LocationID": child, "Parent": up, "x": skel.a[:, 0], "y": skel.a[:, 1],
                             "z": skel.a[:, 2], "Diameter_um": 2 * skel.radius_a, "Link_um": skel.length})
       below = nodes.groupby("Parent").Link_um.agg(["sum", "size"])
       nodes["Cable_um"] = nodes.Link_um / 2 + nodes.LocationID.map(below["sum"] / 2).fillna(0)
       nodes["Fork"] = nodes.LocationID.map(below["size"]).fillna(0) >= 2
       nodes["Shape"] = nodes.LocationID.map(skel.type_code).map(SHAPES)
       root = (set(up) - set(child)).pop()  # the widest location
       i = int(np.flatnonzero(up == root)[0])
       nodes["InSoma"] = (skel.radius_b[i] >= SOMA_UM) & (np.linalg.norm(skel.a - skel.b[i], axis=1) < 1.5 * skel.radius_b[i])
       contacts = place_contacts(skel, (sx, sz), types, set())
       contacts = contacts[(contacts.Gap_um <= MAX_GAP_UM) & ~contacts.OnUnlinkedPiece.astype(bool)].copy()
       p = contacts[["VolumeX", "VolumeY", "Z"]].to_numpy() * [sx / 1000, sy / 1000, sz / 1000]
       seg = contacts.Segment.to_numpy()
       nearer_child = np.linalg.norm(p - skel.a[seg], axis=1) <= np.linalg.norm(p - skel.b[seg], axis=1)
       contacts["LocationID"] = np.where(nearer_child, child[seg], up[seg])
       return nodes.assign(Cell=cell), contacts.reset_index()

   def class_tables(label):
       """cell_tables for every cell of a class, with each location's IPL depth."""
       parts = [cell_tables(int(cell)) for cell in class_cells(label).index]
       nodes = pd.concat([n for n, _ in parts if len(n)], ignore_index=True)
       contacts = pd.concat([c for _, c in parts if len(c)], ignore_index=True)
       nodes["VolumeX"], nodes["VolumeY"], nodes["Z"] = nodes.x * 1000 / sx, nodes.y * 1000 / sy, nodes.z * 1000 / sz
       return ipl.depth(nodes), contacts

   nodes, contacts = class_tables("GAC Aii")
   print(nodes.Cell.nunique(), "cells,", len(nodes), "skeleton locations; contacts on the skeleton:")
   print(contacts.Contact.value_counts())
   ```

   Labels must be spelled exactly as in RC1; copy them from
   [Query annotations with OData](query-annotations-with-odata.md).

4. Paste the ranking. It prints one row per contact type and writes `rc1_GAC_Aii_contact_calibre.csv`, one row per
   ranked contact with its cell, location, diameter, IPL band and both ranks:

   % check: run
   ```python
   from math import comb

   def rank(pool, diameter):
       """Share of the pool's cable thinner than this diameter (ties count half): about 0.5 if calibre plays no part."""
       if pool is None:
           return np.nan
       d, w = pool
       return (w[d < diameter].sum() + 0.5 * w[d == diameter].sum()) / w.sum()

   def sign_test(values):
       """Cells above and below 0.5, and the two-sided sign-test p."""
       above, below = int((values > 0.5).sum()), int((values < 0.5).sum())
       n = above + below
       return above, below, min(1.0, 2 * sum(comb(n, k) for k in range(min(above, below) + 1)) / 2**n) if n else np.nan

   def placement(nodes, contacts, min_circles=10, min_contacts=5):
       """Per contact type: where its contacts sit in their cell's calibre, over the whole IPL and within the band."""
       sized = nodes[nodes.Shape.notna() & ~nodes.InSoma & nodes.IPLDepth.between(0, 1)].copy()
       sized["Band"] = (np.floor(sized.IPLDepth * 10) / 10).clip(upper=0.9).round(1)  # tenths of the IPL
       circles = sized[sized.Shape == "circle"]
       band = {key: (g.Diameter_um.to_numpy(), g.Cable_um.to_numpy())
               for key, g in circles.groupby(["Cell", "Band"]) if len(g) >= min_circles}
       whole = {cell: (g.Diameter_um.to_numpy(), g.Cable_um.to_numpy()) for cell, g in circles.groupby("Cell")}
       at = contacts.merge(sized[["Cell", "LocationID", "Shape", "Diameter_um", "Band"]], on=["Cell", "LocationID"])
       at = at[at.Shape == "circle"].copy()
       at["RankInIPL"] = [rank(whole.get(c), d) for c, d in zip(at.Cell, at.Diameter_um)]
       at["RankInBand"] = [rank(band.get((c, b)), d) for c, b, d in zip(at.Cell, at.Band, at.Diameter_um)]
       at = at.dropna(subset=["RankInBand"])
       rows = []
       for contact, g in at.groupby("Contact"):
           per_cell = g.groupby("Cell")[["RankInIPL", "RankInBand"]].median()[g.groupby("Cell").size() >= min_contacts]
           if per_cell.empty:
               continue
           above, below, p = sign_test(per_cell.RankInBand)
           rows.append({"Contact": contact, "Cells": len(per_cell), "Contacts": int(g.Cell.isin(per_cell.index).sum()),
                        "MedianDiameter_um": g.Diameter_um.median(), "RankInIPL": per_cell.RankInIPL.median(),
                        "RankInBand": per_cell.RankInBand.median(), "CellsAbove": above, "CellsBelow": below, "p": p})
       return pd.DataFrame(rows).set_index("Contact").round(3), at

   table, ranked = placement(nodes, contacts)
   ranked.to_csv("rc1_GAC_Aii_contact_calibre.csv", index=False)
   print(table.to_string())
   ```

5. Paste the two checks: the ranking again with every fork left out (forks are drawn wide), and how often contacts
   sit on an outline compared with the outline share of the cable:

   % check: run
   ```python
   no_forks, _ = placement(nodes[~nodes.Fork], contacts)
   print(no_forks[["Cells", "Contacts", "RankInBand", "CellsAbove", "CellsBelow", "p"]].to_string())
   ipl_nodes = nodes[nodes.Shape.notna() & ~nodes.InSoma & nodes.IPLDepth.between(0, 1)]
   on = contacts.merge(ipl_nodes[["Cell", "LocationID", "Shape"]], on=["Cell", "LocationID"])
   print("Outline share of cable:", round(ipl_nodes.Cable_um[ipl_nodes.Shape == "outline"].sum() / ipl_nodes.Cable_um.sum(), 3))
   print(on.groupby("Contact").Shape.agg(Contacts="size", OnOutline=lambda s: round((s == "outline").mean(), 3)))
   ```

## Read the result

What RC1 showed for `GAC Aii` (2026-12-12): 74 cells, 6,131 contacts within 1 µm of the skeleton.

| Contact | Cells | Contacts | Median diameter | `RankInIPL` | `RankInBand` | Cells above / below 0.5 | p |
|---|---|---|---|---|---|---|---|
| `Conventional` (output) | 37 | 860 | 1.24 µm | 0.74 | 0.61 | 28 / 9 | 0.003 |
| `Gap Junction` | 37 | 1,721 | 0.62 µm | 0.41 | 0.45 | 8 / 29 | 0.001 |
| `Postsynapse` (input) | 38 | 2,777 | 0.68 µm | 0.46 | 0.49 | 17 / 21 | 0.63 |

- **The depth control removes most of the output effect.** Over the whole IPL, an AII's conventional synapses sit on cable
  thicker than 74 % of the cell's cable: they are in the OFF layers, where the lobular appendages are. Within the
  same tenth of the IPL the rank falls to 0.61. The output still sits on the thicker stretches there, on 28 of 37
  cells, so the lobules carry it, but most of the raw difference was depth.
- **Gap junctions sit on thinner stretches** than the cable around them, on 29 of 37 cells. That fits the thin
  arboreal dendrites of the ON layers carrying the coupling.
- **Input shows no preference** at its depth (0.49; 17 above, 21 below).
- **Forks do not explain the output effect.** With every fork left out the ranks are 0.60 (p 0.001), 0.45 (p 0.099)
  and 0.50 (p 0.87). Three contact types were tested, so multiply p by 3 to keep 0.05 across them; the output effect
  stays below it. The gap junction effect does not: with forks left out it is 24 of 37 cells below 0.5, short of
  significance, so forks carry part of it.
- **Outlines.** 4.8 % of the IPL cable is drawn as outlines; 5.2 % of conventional synapses, 4.3 % of gap junctions
  and 7.4 % of postsynapses sit on an outline. Those contacts are left out of the ranks, not ranked against circles.
- **A contact type that should not be there** points to a labelling slip. One `Ribbon Synapse` (structure 36084) is a
  child of AII cell 7860; AII cells make no ribbon synapses (Strettoi et al. 1992). Fix it with
  [Fix a synapse half on the wrong cell or of the wrong type](fix-a-synapse-half-on-the-wrong-cell-or-type.md).

To run another class, change the label in step 3 and the file name in step 4. `RodBC` (2026-12-12, 121 cells):
ribbon synapses (output) rank 0.69 over the IPL and 0.61 within the band (53 of 65 cells above 0.5), and
postsynapses (input) 0.62 and 0.57 (56 of 77). Both lie on the axon's thicker stretches at their depth, which fits reciprocal amacrine input sitting beside the
ribbon output (Strettoi et al. 1990).

## Use it

- **{term}`Compartmental models <compartmental model>`:** put synapses on the locations the CSV names, not spread evenly along a branch; the
  calibre there sets the local input resistance
  ([Choose cells for a compartmental model](choose-cells-for-a-compartmental-model.md)).
- **Compare two classes:** use each cell's median `RankInBand` as the sample
  ([Compare two cell classes statistically](compare-two-cell-classes-statistically.md)).
- **Report** the class, the contact types, the 1 µm placement limit, the band width (a tenth of the IPL), the
  minimums (5 contacts per cell, 10 circles per band), that only circles were ranked, and the query date
  ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Limits

- **Annotation, not segmentation.** A circle is fitted by eye on each section; a contact's own section may be drawn
  with more care than its neighbours. If annotators drew larger circles where they marked a synapse, the ranks would
  rise for that reason alone. Check a few cells in Viking ([Find a cell](find-a-cell.md)) before you report a small
  effect.
- **One location per contact.** A contact that spans several sections is placed at the mean of its locations and
  takes the calibre of one skeleton location.
- **Run [Check that a cell's synapses and gap junctions lie on its traced cable](check-that-a-cells-synapses-and-gap-junctions-lie-on-its-cable.md)
  first.** Contacts off the cell or on unlinked pieces are left out here without a list.
- **Depth uses registered positions**, not corrected ones
  ([Corrected positions in exports](../explanation/corrected-positions-in-exports.md)).
- **Tissue processing** shrinks tissue; compare calibres within RC1.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'synapse_density'` (or `cell_skeleton`, `ipl_depth`, `compare_cell_class`) | A script is not in the folder | Download the four scripts (step 2) into the folder you started `python` in |
| `ValueError: No objects to concatenate` | No cell carries the label exactly | Copy the label from [Query annotations with OData](query-annotations-with-odata.md); labels are case- and space-sensitive |
| `requests.exceptions.HTTPError: 5xx` | The OData server or the volume host is busy | Run step 3 again |

## References

- Strettoi E, Raviola E, Dacheux RF (1992) Synaptic connections of the narrow-field, bistratified rod amacrine cell
  (AII) in the rabbit retina. *J Comp Neurol* 325: 152-168.
  [doi:10.1002/cne.903250203](https://doi.org/10.1002/cne.903250203).
- Strettoi E, Dacheux RF, Raviola E (1990) Synaptic connections of rod bipolar cells in the inner plexiform layer of
  the rabbit retina. *J Comp Neurol* 295: 449-466. [doi:10.1002/cne.902950309](https://doi.org/10.1002/cne.902950309).
- Anderson JR, Jones BW, Watt CB, et al. (2011) Exploring the retinal connectome. *Mol Vis* 17: 355-379.
  [PMC3036568](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/). The RC1 volume.
