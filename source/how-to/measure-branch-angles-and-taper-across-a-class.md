---
page-kind: how-to
sources:
  - "connectomes-docs:media/scripts/synapse_density.py (load_skeleton: the largest linked piece as segments in µm, radius from volume_radius_px)"
  - "connectomes-docs:media/scripts/cable_distance.py (walk_from_soma: root at the widest location, BranchPoint needs two branches of MIN_BRANCH_UM = 2 µm, none inside the root's radius)"
  - "connectomes-docs:media/scripts/cell_skeleton.py (volume_radius_px: circle radius from VolumeShape's rim, outline radius sqrt(area / pi); build_tree rooted at the widest location)"
  - "connectomes-docs:media/scripts/edge_effects.py (volume_edge: convex hull of every OffEdge location; distance_inside)"
  - "connectomes-docs:media/scripts/z_truncation.py (volume_ends: first and last TEM section from the VikingXML; MIN_SOMA_UM = 2.0)"
  - "connectomes-docs:media/scripts/ipl_depth.py (load_ipl, IPL.depth, volume_scale)"
  - "connectomes-docs:media/scripts/compare_cell_class.py (class_cells: exact label match)"
  - "connectomes-docs:source/how-to/measure-process-calibre-by-ipl-depth-across-a-class.md (circles and outlines kept apart; the soma rule)"
  - "Viking:AnnotationInterfaces/LocationType.cs (TypeCode: 0 point, 1 circle, 3 polyline, 4 polygon, 6 curve polygon)"
  - "Viking:Servers/AnnotationDatabase/dbo/Tables/Location.sql (OffEdge; Radius)"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); every OffEdge location; boundary markers; Structures, Locations and LocationLinks of every cell labelled GAC Aii and RodBC; 2026-12-07)"
  - "PubMed:14435979 (Rall 1959, Exp Neurol 1:491-527: the 3/2 power rule for an equivalent cylinder)"
  - "PubMed:4715583 (Rall and Rinzel 1973, Biophys J 13:648-687: branch input resistance under the equivalent-cylinder constraint)"
  - "PubMed:20700495 (Cuntz et al. 2010, PLoS Comput Biol 6:e1000877: branching as a balance of cable cost and conduction time)"
  - "PubMed:1460111 (Strettoi, Raviola and Dacheux 1992, J Comp Neurol 325:152-168: AII lobular appendages in sublamina a)"
  - "PubMed:21311605 (Anderson et al. 2011, Mol Vis 17:355-379: RC1; a circle is the largest that fits inside the cell on a section)"
---

# Measure branch angles and taper across a class

For every fork of every cell in a class, measure the angle between the two daughter branches in 3D and how the
calibre changes from the parent branch to the daughters, and check each number against what 70 nm sections and
hand-drawn circles can resolve. Rall's 3/2 power rule is one use of the taper. The code reads RC1's public OData
service; no account and no Viking.

Branch angles and taper are part of a cell's shape that a model inherits. The angle sets how a tree fills its field
for a given length of cable (Cuntz et al. 2010). The calibres at a fork set how current divides there. If the parent's
diameter to the 3/2 power equals the sum of the daughters' diameters to the 3/2 power, a tree can be reduced to one
equivalent cylinder (Rall 1959; Rall and Rinzel 1973), so the check says whether that simplification is fair for a
class.

## What the code measures

| Column | Means |
|---|---|
| `Angle_deg` | Angle between the two daughters, in 3D: between the straight lines from the fork to the location 2 µm along each daughter, with Z in µm from the section thickness (`Scale()`) |
| `AngleXY_deg` | The same angle with Z left out: what one section, or a projection, shows |
| `FromZ_deg` | The smaller of the two daughters' angles from the Z axis (0° runs straight across the sections, 90° lies in the section plane) |
| `Parent_um`, `D1_um`, `D2_um` | Median circle diameter on each branch between 0.5 and 3 µm from the fork. `D1` is the daughter with more cable beyond the fork |
| `Taper1`, `Taper2` | `D1_um / Parent_um`, `D2_um / Parent_um` |
| `Rall` | (sum over the daughters of d^1.5) / parent^1.5: 1 when the fork follows Rall's rule, above 1 when the daughters are thicker than the rule allows |
| `RallLow`, `RallHigh` | The 90 % interval of `Rall` when each branch's circles are resampled: how far the hand-drawn circles alone move it |

A fork is a location where at least two branches carry 2 µm of cable or more, the rule of
[Measure morphometrics across a class](measure-morphometrics-across-a-class.md); shorter side stubs are not forks.
Along a branch the code follows the side with the most cable, so a daughter that forks again soon is measured along
its main continuation.

## Which forks count

| Fork | Why it is left out | Counted for |
|---|---|---|
| On a cell whose widest location is not a soma (radius under 2 µm) | The skeleton is rooted at its widest location. Without a soma that is often a swelling, so which branch is the parent is a guess | Neither |
| Near the soma: the parent's or a daughter's first 3 µm comes within 1.5 soma radii of the soma centre | The "parent" is the soma, whose circles are not a process calibre; processes leave a soma on different sections | Neither |
| Within 2 µm of the volume's lateral edge, on its first or last section (± 1), or with an `OffEdge` location on its branches | A branch cut by the edge looks shorter, thinner or absent | Neither |
| With three or more daughters | No single angle | Taper only |
| With fewer than 2 circles on any branch within 0.5 to 3 µm | Outlines and points are not a calibre (below) | Angles only |

Only circles give a calibre. A circle is the largest that fits inside the cell on that section (Anderson et al.
2011), so on a process cut at a slant it measures the short axis, the true diameter. An outline goes round the whole
profile and grows with slant, forks and swellings
([Measure process calibre by IPL depth across a class](measure-process-calibre-by-ipl-depth-across-a-class.md)). The
fork location itself is left out of the taper (the first 0.5 µm), because a fork's profile is drawn wide. A fork
drawn as an outline keeps its angle: the outline's centre is the fork's position.

## What 70 nm sections and hand-drawn circles can resolve

RC1's sections are 70 nm thick and its pixels 2.18 nm (Anderson et al. 2011), but neither number is the limit here.
Step 6 measures the limits from the data:

- **Where a centre is placed.** Along runs of three circles on consecutive sections, a straight process would put
  the middle centre on the line between the other two. The scatter about that line is about 65 nm per section in X
  and Y. That includes the annotator's placement, registration between sections and any real bend, so it is an upper
  limit. In Z a location sits somewhere within its 70 nm section (± 35 nm).
- **What that does to an angle.** Moving every fork and chord end by that scatter moves a fork's angle by a median
  of 3° when both daughters run near the section plane, 4° when they slant, and 6° when a daughter runs within 30°
  of the Z axis. A daughter near the Z axis is short in X and Y, so tens of nanometres of scatter turn its direction
  further. Read differences between classes of a few degrees as noise.
- **What the section plane hides.** Most branches here run nearly within the sections: at 85 % of the counted forks a
  link within the first 2 µm moves more than 1 µm in X and Y between its two sections. There the process runs
  inside one section, which shows it as one profile. Where along that run the fork lies, and any bend within the
  section, are not recorded; the chord follows the link.
- **The Z scale.** If the true section thickness were 10 % less or more than `Scale()` says (compression in cutting,
  shrinkage), angles would move by a median of 1° and at 90 % of forks by under 3°.
- **A projection is not a 3D angle.** Measured with Z left out, as one section or a flat drawing shows it, the angle
  differs from the 3D angle by a median of 7°, and by more than 20° at a quarter of the forks.
- **Calibre.** Circles on neighbouring sections of one process differ by about 0.02 µm at 0.16 µm across (13 %) and
  0.11 µm at 1.9 µm across (6 %). A thin daughter's diameter is the least certain, and the 3/2 power makes a 13 %
  diameter error about 20 % in `Rall`. Circles under 0.1 µm across are worth a look in Viking first
  ([Measure process calibre by IPL depth across a class](measure-process-calibre-by-ipl-depth-across-a-class.md)).

## Measure two classes

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`synapse_density.py <../../media/scripts/synapse_density.py>`,
   {download}`cable_distance.py <../../media/scripts/cable_distance.py>`,
   {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>`,
   {download}`ipl_depth.py <../../media/scripts/ipl_depth.py>`,
   {download}`z_truncation.py <../../media/scripts/z_truncation.py>`,
   {download}`edge_effects.py <../../media/scripts/edge_effects.py>`,
   {download}`morphometrics.py <../../media/scripts/morphometrics.py>` and
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` into the folder. This page uses
   functions from the first seven; the last two are needed by `edge_effects.py`.

3. Start `python` in the folder and paste this. For each cell it builds the skeleton (the largest linked piece, in
   volume space, as in [Measure synapse density along a cell](measure-synapse-density-along-a-cell.md)), finds the
   forks the way [Measure distance along the cable](measure-distance-along-the-cable.md) does, and keeps the
   locations along the parent and each daughter. It prints the forks per class and how many fall under each rule
   above. It takes about 3 minutes for the AII amacrine and rod bipolar cells:

   % check: run
   ```python
   import numpy as np
   import pandas as pd
   from cable_distance import walk_from_soma
   from compare_cell_class import class_cells, get_all
   from edge_effects import distance_inside, volume_edge
   from ipl_depth import load_ipl, volume_scale
   from synapse_density import load_skeleton
   from z_truncation import volume_ends

   SHAPES = {1: "circle", 4: "outline", 6: "outline"}  # sized shapes (LocationType.cs)
   MIN_BRANCH_UM = 2.0       # a daughter needs this much cable to make a fork (the morphometrics rule)
   REACH_UM = 2.0            # a branch's direction: from the fork to the location this far along it
   WINDOW_UM = (0.5, 3.0)    # a branch's calibre: its circles this far from the fork
   SOMA_UM = 2.0             # a widest location at least this radius is a soma
   ipl, (sx, sy, sz) = load_ipl(), volume_scale()
   first, last, _ = volume_ends()
   edge = volume_edge()


   def cell_forks(cell):
       """One row per fork of a cell, and the locations along its parent and daughter branches."""
       skel = load_skeleton(cell, (sx, sz), trim_um=MIN_BRANCH_UM)
       if not skel.edges:
           return pd.DataFrame(), {}
       nodes = walk_from_soma(skel, MIN_BRANCH_UM)
       locs = {r["ID"]: r for r in get_all(f"Structures({cell})/Locations", {"$select": "ID,Z,TypeCode,OffEdge"})}
       pos, rad, near = {}, {}, {}
       for (c, p), a, b, ra, rb in zip(skel.edges, skel.a, skel.b, skel.radius_a, skel.radius_b):
           pos[c], pos[p], rad[c], rad[p] = a, b, ra, rb
           near.setdefault(c, []).append(p)
           near.setdefault(p, []).append(c)
       root = nodes.index[0]
       up, kids, order = {root: None}, {i: [] for i in pos}, [root]
       for i in order:  # parents before children, walking out from the root
           for j in near[i]:
               if j not in up:
                   up[j] = i
                   kids[i].append(j)
                   order.append(j)
       below = {i: 0.0 for i in pos}  # cable beyond each location
       for i in reversed(order[1:]):
           below[up[i]] += below[i] + float(np.linalg.norm(pos[i] - pos[up[i]]))
       soma = rad[root] >= SOMA_UM
       def walk(fork, start, step):
           """(location, µm from the fork) along a branch, keeping to the side with the most cable."""
           out, at, prev, cur = [], 0.0, fork, start
           while cur is not None and at <= max(WINDOW_UM[1], REACH_UM):
               at += float(np.linalg.norm(pos[cur] - pos[prev]))
               out.append((cur, at))
               prev, cur = cur, step(cur)
           return out
       rows, paths = [], {}
       for fork in nodes.index[nodes.BranchPoint]:
           daughters = [k for k in kids[fork] if below[k] + np.linalg.norm(pos[k] - pos[fork]) >= MIN_BRANCH_UM]
           branches = {"parent": walk(fork, up[fork], lambda i: up[i])}
           for n, k in enumerate(sorted(daughters, key=lambda k: -below[k])):
               branches[f"d{n + 1}"] = walk(fork, k, lambda i: max(kids[i], key=lambda j: below[j], default=None))
           used = {fork} | {i for b in branches.values() for i, _ in b}
           xy_px = np.array([pos[i][:2] for i in used]) * 1000 / sx
           rows.append({"Cell": cell, "Fork": fork, "Daughters": len(daughters), "SomaRoot": soma,
                        "x": pos[fork][0], "y": pos[fork][1], "z": pos[fork][2],
                        "ForkShape": SHAPES.get(locs[fork]["TypeCode"], "other"),
                        "NearSoma": soma and any(np.linalg.norm(pos[i] - pos[root]) < 1.5 * rad[root] for i in used),
                        "AtEdge": any(locs[i]["OffEdge"] or min(locs[i]["Z"] - first, last - locs[i]["Z"]) <= 1 for i in used)
                                  or distance_inside(xy_px, edge).min() * sx / 1000 < REACH_UM})
           paths[(cell, fork)] = {name: [(i, at, pos[i], 2 * rad[i], SHAPES.get(locs[i]["TypeCode"], "other"))
                                         for i, at in b] for name, b in branches.items()}
       return pd.DataFrame(rows), paths


   def class_forks(label):
       """cell_forks for every cell of a class, with each fork's IPL depth."""
       parts = [cell_forks(int(cell)) for cell in class_cells(label).index]
       forks = pd.concat([f for f, _ in parts if len(f)], ignore_index=True)
       forks["VolumeX"], forks["VolumeY"], forks["Z"] = forks.x * 1000 / sx, forks.y * 1000 / sy, forks.z * 1000 / sz
       return ipl.depth(forks).assign(Label=label), {k: v for _, p in parts for k, v in p.items()}


   forks, paths = [], {}
   for label in ["GAC Aii", "RodBC"]:
       table, more = class_forks(label)
       forks.append(table)
       paths.update(more)

   forks = pd.concat(forks, ignore_index=True)
   print(forks.groupby("Label").agg(Cells=("Cell", "nunique"), Forks=("Fork", "size"),
                                    FromSoma=("SomaRoot", "sum"), NearSoma=("NearSoma", "sum"), AtEdge=("AtEdge", "sum"),
                                    MoreThanTwo=("Daughters", lambda d: int((d > 2).sum())),
                                    OnOutline=("ForkShape", lambda s: int((s == "outline").sum()))))
   ```

   Labels must be spelled exactly as in RC1; copy them from
   [Query annotations with OData](query-annotations-with-odata.md).

4. Paste the angles. It writes `rc1_fork_angles.csv` (one row per counted fork), prints each class's median and
   quartiles across cells (cells with at least 5 forks), and how far the angles move with the section thickness and
   without Z:

   % check: run
   ```python
   def reach(branch):
       """The first location REACH_UM along a branch from the fork (its last one if the branch is shorter)."""
       return next((k for k, row in enumerate(branch) if row[1] >= REACH_UM), len(branch) - 1)


   def angle(u, v):
       """Angle between two vectors, in degrees."""
       return float(np.degrees(np.arccos(np.clip(u @ v / (np.linalg.norm(u) * np.linalg.norm(v)), -1, 1))))


   def fork_angles(forks, paths, z_factor=1.0):
       """Angle between the two daughters of each counted fork: in 3D, and as one section shows it (X and Y only)."""
       rows, z = [], np.array([1, 1, z_factor])
       for f in forks[forks.SomaRoot & ~forks.AtEdge & ~forks.NearSoma & (forks.Daughters == 2)].itertuples():
           b, at = paths[(f.Cell, f.Fork)], np.array([f.x, f.y, f.z])
           ends = [b[d][reach(b[d])][2] for d in ("d1", "d2")]
           u, v = (ends[0] - at) * z, (ends[1] - at) * z
           steps = [np.hypot(*(p[2] - q[2])[:2]) for d in ("d1", "d2")
                    for q, p in zip([(0, 0, at)] + b[d], b[d][:reach(b[d]) + 1])]
           rows.append({"Cell": f.Cell, "Fork": f.Fork, "Angle_deg": angle(u, v),
                        "AngleXY_deg": angle(u * [1, 1, 0], v * [1, 1, 0]),
                        "FromZ_deg": min(angle(np.abs(u), [0, 0, 1]), angle(np.abs(v), [0, 0, 1])),
                        "LongestStepXY_um": max(steps), "EndGap_um": float(np.linalg.norm(ends[0] - ends[1]))})
       return forks.merge(pd.DataFrame(rows), on=["Cell", "Fork"])


   angles = fork_angles(forks, paths)
   angles.to_csv("rc1_fork_angles.csv", index=False)
   per_cell = angles.groupby(["Label", "Cell"]).Angle_deg.agg(Median="median", Forks="size")
   per_cell = per_cell[per_cell.Forks >= 5]
   print(per_cell.groupby("Label").Median.agg(Cells="size", Q1=lambda d: d.quantile(0.25), Median="median",
                                              Q3=lambda d: d.quantile(0.75)).round(1))

   for z_factor in (0.9, 1.1):  # sections 10 % thinner or thicker than Scale() says
       moved = (fork_angles(forks, paths, z_factor).Angle_deg - angles.Angle_deg).abs()
       print(f"Z x{z_factor}: angles move by a median {moved.median():.1f} deg, 90th percentile {moved.quantile(0.9):.1f}")

   flat = (angles.AngleXY_deg - angles.Angle_deg).abs()
   print(f"One section's view (X, Y only) differs from 3D by a median {flat.median():.1f} deg; "
         f"by more than 20 deg at {(flat > 20).mean():.0%} of forks")
   ```

5. Paste the taper. It writes `rc1_fork_taper.csv`, prints the median calibres, taper and `Rall` per class, the
   per-cell medians, and how often each fork's 90 % interval lies above, below or around 1:

   % check: run
   ```python
   def window_circles(branch):
       """Diameters (µm) of a branch's circles between WINDOW_UM[0] and WINDOW_UM[1] from the fork."""
       return np.array([d for _, at, _, d, shape in branch if WINDOW_UM[0] <= at <= WINDOW_UM[1] and shape == "circle"])


   def fork_taper(forks, paths, min_circles=2, draws=200):
       """Parent and daughter calibre at each counted fork, the taper ratios, Rall's ratio and its 90 % interval."""
       rng = np.random.default_rng(1)
       rows = []
       for f in forks[forks.SomaRoot & ~forks.AtEdge & ~forks.NearSoma].itertuples():
           circles = {name: window_circles(b) for name, b in paths[(f.Cell, f.Fork)].items()}
           row = {"Cell": f.Cell, "Fork": f.Fork, "Counted": min(len(c) for c in circles.values()) >= min_circles}
           if row["Counted"]:
               parent, daughters = circles.pop("parent"), list(circles.values())
               d0, ds = np.median(parent), [np.median(c) for c in daughters]
               resampled = [sum(np.median(rng.choice(c, len(c)))**1.5 for c in daughters)
                            / np.median(rng.choice(parent, len(parent)))**1.5 for _ in range(draws)]
               row.update({"Parent_um": d0, "D1_um": ds[0], "D2_um": ds[1], "Taper1": ds[0] / d0, "Taper2": ds[1] / d0,
                           "Rall": sum(d**1.5 for d in ds) / d0**1.5,
                           "RallLow": np.quantile(resampled, 0.05), "RallHigh": np.quantile(resampled, 0.95)})
           rows.append(row)
       return forks.merge(pd.DataFrame(rows), on=["Cell", "Fork"])


   taper = fork_taper(forks, paths)
   counted = taper[taper.Counted].copy()
   counted.to_csv("rc1_fork_taper.csv", index=False)
   print(taper.groupby("Label").agg(Forks=("Fork", "size"), Counted=("Counted", "sum")))
   print(counted.groupby("Label")[["Parent_um", "D1_um", "D2_um", "Taper1", "Taper2", "Rall"]].median().round(2))
   per_cell = counted.groupby(["Label", "Cell"]).Rall.agg(Median="median", Forks="size")
   per_cell = per_cell[per_cell.Forks >= 5]
   print(per_cell.groupby("Label").Median.agg(Cells="size", Q1=lambda d: d.quantile(0.25), Median="median",
                                              Q3=lambda d: d.quantile(0.75)).round(2))

   counted["Interval"] = np.select([counted.RallLow > 1, counted.RallHigh < 1], ["above 1", "below 1"], "includes 1")
   print(counted.groupby("Label").Interval.value_counts(normalize=True).round(2).unstack())
   ```

6. Paste the checks of what the data can resolve: centre scatter, diameter scatter by size, each fork's angle
   spread, and two lists of forks to open in Viking:

   % check: run
   ```python
   section_um = sz / 1000
   bends, pairs = [], []
   for branches in paths.values():
       for b in branches.values():
           for (_, _, p0, d0, s0), (_, _, p1, d1, s1), (_, _, p2, _, s2) in zip(b, b[1:], b[2:]):
               if s0 == s1 == s2 == "circle" and np.isclose(p1[2] - p0[2], p2[2] - p1[2]) and np.isclose(abs(p1[2] - p0[2]), section_um):
                   bends.append((p0 - 2 * p1 + p2)[:2])  # zero for a straight process; spread = placement + registration
                   pairs.append((d0, d1))

   bends, pairs = np.unique(np.array(bends), axis=0), np.unique(np.array(pairs), axis=0)
   spread = lambda v: 1.4826 * np.median(np.abs(v - np.median(v)))
   sigma_xy = spread(bends.ravel()) / np.sqrt(6)
   print(f"{len(bends)} runs of three circles; centre scatter per section: {sigma_xy * 1000:.0f} nm in X and Y")
   d = pd.DataFrame({"Diameter_um": pairs.mean(axis=1), "Change": pairs[:, 1] - pairs[:, 0]})
   d["Size"] = pd.cut(d.Diameter_um, [0, 0.2, 0.4, 0.7, 1.0, 1.5, 5])
   noise = d.groupby("Size", observed=True).agg(Pairs=("Change", "size"), Diameter_um=("Diameter_um", "median"),
                                                 Scatter_um=("Change", lambda c: spread(c) / np.sqrt(2)))

   noise["Scatter_pct"] = 100 * noise.Scatter_um / noise.Diameter_um
   print(noise.round(3))

   rng = np.random.default_rng(1)
   jitter = np.array([sigma_xy, sigma_xy, section_um / np.sqrt(12)])  # Z: anywhere within the section's thickness
   def angle_spread(f, n=300):
       """Spread (SD, degrees) of a fork's angle when its three points move by the placement scatter."""
       b, at = paths[(f.Cell, f.Fork)], np.array([f.x, f.y, f.z])
       ends = [at] + [b[d][reach(b[d])][2] for d in ("d1", "d2")]
       a, p, q = (e + rng.normal(size=(n, 3)) * jitter for e in ends)
       u, v = p - a, q - a
       c = (u * v).sum(axis=1) / np.linalg.norm(u, axis=1) / np.linalg.norm(v, axis=1)
       return np.degrees(np.arccos(np.clip(c, -1, 1))).std()

   angles["AngleSD_deg"] = [angle_spread(f) for f in angles.itertuples()]
   angles["Axis"] = pd.cut(angles.FromZ_deg, [0, 30, 60, 90], labels=["a daughter within 30 deg of Z", "30-60 deg", "both over 60 deg from Z"], include_lowest=True)
   print(angles.groupby("Axis", observed=True).agg(Forks=("Fork", "size"), Angle_deg=("Angle_deg", "median"),
                                                   AngleSD_deg=("AngleSD_deg", "median")).round(1))

   print(f"Forks with a link that moves over 1 um in X and Y: {(angles.LongestStepXY_um > 1).mean():.0%}")
   jumps = angles[angles.LongestStepXY_um > 10]  # a link this long between neighbouring sections is rarely real
   print(len(jumps), "forks with a link over 10 um; e.g.", jumps[["Cell", "Fork", "Z"]].astype(int).head(4).to_dict("records"))
   rejoin = angles[angles.EndGap_um < 0.5]  # the two daughters end up side by side: one process traced twice?
   print(len(rejoin), "forks whose daughters end within 0.5 um of each other; e.g.",
         rejoin[["Cell", "Fork", "Z"]].astype(int).head(4).to_dict("records"))
   ```

## Read the result

What RC1 showed (2026-12-07):

| | `GAC Aii` | `RodBC` |
|---|---|---|
| Cells with forks | 45 | 107 |
| Forks | 1,193 | 604 |
| On cells rooted at a soma | 1,164 | 287 |
| Near the soma | 137 | 2 |
| At the volume's edge | 11 | 0 |
| Three or more daughters | 44 | 17 |
| Angles counted (cells) | 982 (37) | 278 (55) |
| Taper counted | 541 of 1,020 | 112 of 285 |

Most rod bipolar cells in RC1 are traced without their soma, so fewer than half their forks count.

**Angles.** Median of each cell's median angle (cells with at least 5 forks), with quartiles across cells:

| Class | Cells | Median angle |
|---|---|---|
| `GAC Aii` | 33 | 98° (91 to 103) |
| `RodBC` | 29 | 101° (80 to 118) |

- **Wide, near right angles.** Both classes branch at about 100°. With the taper below (the larger daughter keeps
  the parent's calibre), that fits a side branch leaving a process that carries on more often than one process
  splitting in two.
- **Cells differ more than the measurement does.** The rod bipolar quartiles span almost 40°, ten times the angle
  spread from placement.

**Taper.** Medians across counted forks:

| Class | Forks | Parent | `D1` | `D2` | `Taper1` | `Taper2` | `Rall` |
|---|---|---|---|---|---|---|---|
| `GAC Aii` | 541 | 0.91 µm | 0.78 µm | 0.47 µm | 0.88 | 0.53 | 1.27 |
| `RodBC` | 112 | 1.00 µm | 1.00 µm | 0.67 µm | 0.99 | 0.68 | 1.53 |

| Class | 90 % interval above 1 | below 1 | includes 1 |
|---|---|---|---|
| `GAC Aii` | 46 % | 21 % | 33 % |
| `RodBC` | 69 % | 13 % | 18 % |

- **The forks do not follow Rall's rule.** The larger daughter keeps most of the parent's calibre (0.88 and 0.99 of
  it), and at 40 % of AII forks and 47 % of rod bipolar forks it is as thick as the parent or thicker. Any side
  branch then puts `Rall` above 1. Per cell, the AII median is 1.20 (quartiles 1.01 to 1.34, 25 cells with at least
  5 counted forks); only 4 rod bipolar cells have that many.
- **Not only the circles.** Resampling the circles leaves the interval above 1 at about half the AII forks and two
  thirds of the rod bipolar forks, so the equivalent-cylinder reduction does not hold for these cells.
- **It changes with depth.** AII forks in the OFF half of the IPL (175) have a median `Rall` of 1.61; in the ON half
  (366), 1.23. The OFF forks carry the thick lobular appendages (Strettoi et al. 1992), and a swelling within 3 µm of
  a fork raises a daughter's median. Rod bipolar forks lie almost all in the ON half, at the axon terminal's swellings.

**What to open in Viking.** Step 6 lists two kinds of fork that are more likely tracing than anatomy:

- **Daughters that end side by side** (28 forks, within 0.5 µm of each other 2 µm out; all but one at angles under 12°). In the
  examples one process running along the section was linked to a location on the section above and another on the
  section below, so the skeleton shows a fork where the process is one. Check them with
  [Trace across a branch point and a tangential process](trace-across-a-branch-point-and-a-tangential-process.md).
- **A link over 10 µm** between two sections (3 forks). Such a link usually joins the wrong location; open it with
  [Find a cell](find-a-cell.md).

## Use it

- **Compartmental models:** take the per-fork table into the choice of cells
  ([Choose cells for a compartmental model](choose-cells-for-a-compartmental-model.md)); if `Rall` sits well above
  1, model the tree as drawn, not as an equivalent cylinder.
- **Compare two classes:** use each cell's median angle or `Rall` as the sample, as in
  [Compare two cell classes statistically](compare-two-cell-classes-statistically.md); an angle difference under
  about 5° is within the placement spread.
- **Report** the classes, the 2 µm fork rule and chord, the 0.5 to 3 µm calibre window, that only circles were
  used, the soma and edge rules, the section thickness used for Z, and the query date
  ([Make an analysis reproducible](make-an-analysis-reproducible.md)).

## Limits

- **Annotation, not segmentation.** A circle is fitted by eye; how far annotators agree on sizes is measured in
  [Measure how consistently annotators draw soma circles](measure-how-consistently-annotators-draw-soma-circles.md).
  If annotators drew thin processes relatively too wide, `Rall` would rise for that reason alone.
- **A chord, not a tangent.** The angle uses the straight line to 2 µm along each daughter. A daughter that curves
  within those 2 µm gives a different angle from one measured at the fork; a shorter chord follows the start of the branch more
  closely but is noisier.
- **Swellings are in the window.** The calibre is a median over 0.5 to 3 µm; a varicosity or appendage there raises
  it. Shorten `WINDOW_UM` in step 3 to look closer to the fork, at the cost of fewer circles.
- **Depth uses registered positions**, not corrected ones
  ([Corrected positions in exports](../explanation/corrected-positions-in-exports.md)); RC1's stored volume positions
  are currently stale ({ref}`RC1 volume positions <rc1-volume-positions-stale>`).
- **Tissue processing** shrinks and compresses tissue, and not by the same amount in X, Y and Z. Compare angles and
  calibres within RC1; step 4 shows how far a wrong Z scale moves the angles.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'cable_distance'` (or another script) | A script is not in the folder | Download all nine scripts (step 2) into the folder you started `python` in |
| `ValueError: No objects to concatenate` | No cell carries the label exactly | Copy the label from [Query annotations with OData](query-annotations-with-odata.md); labels are case- and space-sensitive |
| `ValueError: structure <ID> has no locations` | A cell with the label has no locations | Open it in Viking ([Find a cell](find-a-cell.md)); to skip it, add `if cell == <ID>: continue` in `class_forks` |
| `requests.exceptions.HTTPError: 5xx` | The OData server or the volume host is busy | Run step 3 again |

## References

- Rall W (1959) Branching dendritic trees and motoneuron membrane resistivity. *Exp Neurol* 1: 491-527.
  [doi:10.1016/0014-4886(59)90046-9](https://doi.org/10.1016/0014-4886(59)90046-9).
- Rall W, Rinzel J (1973) Branch input resistance and steady attenuation for input to one branch of a dendritic
  neuron model. *Biophys J* 13: 648-687. [doi:10.1016/S0006-3495(73)86014-X](https://doi.org/10.1016/S0006-3495(73)86014-X).
- Cuntz H, Forstner F, Borst A, Häusser M (2010) One rule to grow them all: a general theory of neuronal branching
  and its practical application. *PLoS Comput Biol* 6(8): e1000877.
  [doi:10.1371/journal.pcbi.1000877](https://doi.org/10.1371/journal.pcbi.1000877).
- Strettoi E, Raviola E, Dacheux RF (1992) Synaptic connections of the narrow-field, bistratified rod amacrine cell
  (AII) in the rabbit retina. *J Comp Neurol* 325: 152-168.
  [doi:10.1002/cne.903250203](https://doi.org/10.1002/cne.903250203).
- Anderson JR, Jones BW, Watt CB, et al. (2011) Exploring the retinal connectome. *Mol Vis* 17: 355-379.
  [PMC3036568](https://pmc.ncbi.nlm.nih.gov/articles/PMC3036568/). The RC1 volume.
