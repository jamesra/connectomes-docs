---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/cell_skeleton.py (cell_skeleton header Scale() line, soma_merged: the soma merged into row 1, rows depth first)
  - connectomes-docs:media/scripts/partner_classes.py (partner_links: child structures, Contact, PartnerChild, PartnerContact, PartnerCell, PartnerLabel, SameCell; links come back once from each side when both cells are in the query)
  - connectomes-docs:media/scripts/compare_cell_class.py (get_all, chunks)
  - connectomes-docs:source/how-to/place-a-cells-synapses-as-inputs-in-a-neuron-model.md (the section mapping and placement rule, reused here as a function)
  - "NEURON 9.0.2 (Import3d_GUI.instantiate(obj) into a Python object: obj.soma, obj.dend_0, obj.all, names from obj.__str__; LinearMechanism rows for membrane potentials in mA/cm2, so a conductance is divided by its segment's area, checked against G/(G + g_in) on two single-compartment cells of different size; a segment at x 0 or 1 has no area; no compiler in python:3.13-slim, so no NMODL gap mechanism without one); run on Linux in python:3.13-slim, 2026-12-08"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Structures labelled GAC Aii, their child Structures and NetworkLinks(IDs=[...],Hops=0); Structures(514) and (2610), their Locations and LocationLinks; Locations of the 33 linked Gap Junction halves between them; 2026-12-08)"
  - "Veruki ML, Hartveit E (2002). AII (rod) amacrine cells form a network of electrically coupled interneurons in the mammalian retina. Neuron 33:935-946 (PMID 11906699): rat slices, paired recordings, about 700 pS"
  - "Veruki ML, Oltedal L, Hartveit E (2008). Electrical synapses between AII amacrine cells: dynamic range and functional consequences of variation in junctional conductance. J Neurophysiol 100:3305-3322 (PMID 18922943): about 500 pS rising to about 3000 pS"
  - "Zandt BJ, Veruki ML, Hartveit E (2018). Electrotonic signal processing in AII amacrine cells: compartmental models and passive membrane properties for a gap junction-coupled retinal neuron. Brain Struct Funct 223:3383-3410 (PMID 29948192): Cm 0.91 uF/cm2, Ri 198 ohm cm, Rm 30 kohm cm2, rat, about 25 C"
---

# Couple two AII cells through their annotated gap junctions in NEURON

Build NEURON models of two RC1 AII amacrine cells, put every annotated {term}`gap junction` between them at its
place on both cells, couple the two halves of each with a conductance, and read the soma-to-soma coupling
coefficient for a range of junction conductances. No account and no Viking.

AII cells are coupled to each other by gap junctions on their dendrites in the inner plexiform layer. In RC1 each
side of a junction is its own "Gap Junction" {term}`child structure` on its own cell, and a {term}`structure link`
joins the two halves. [Place a cell's annotated synapses as inputs in a NEURON model](place-a-cells-synapses-as-inputs-in-a-neuron-model.md)
modelled one cell and held every partner at rest. Here both cells are modelled, so each junction joins two real
points of membrane, and the link tells which point on one cell belongs to which point on the other. Where the
junctions sit matters: a junction far out on a thin dendrite passes less of the soma's voltage than one near it.

Read [Choose cells for a compartmental model](choose-cells-for-a-compartmental-model.md) first: both cells must pass
its checks, or the model misses membrane and junctions.

## Find a well-coupled pair

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` into the folder.
3. Start `python` in the folder and count the linked gap junctions between every two AII cells (label `GAC Aii`). A
   link between two AII cells comes back once from each side, so each junction is counted by its pair of halves:

   % check: run
   ```python
   import re
   import numpy as np
   import pandas as pd
   from cell_skeleton import soma_merged
   from compare_cell_class import chunks, get_all
   from partner_classes import partner_links

   links, _ = partner_links(label="GAC Aii")
   aii = links[(links["Contact"] == "Gap Junction") & (links["PartnerContact"] == "Gap Junction")
               & (links["PartnerLabel"] == "GAC Aii") & ~links["SameCell"]].copy()
   aii["Cells"] = [tuple(sorted(map(int, p))) for p in zip(aii["Cell"], aii["PartnerCell"])]
   aii["Halves"] = [tuple(sorted(p)) for p in zip(aii["Child"], aii["PartnerChild"])]
   print(aii.drop_duplicates("Halves").groupby("Cells").size().sort_values(ascending=False).head(5))
   ```

   On 2026-12-08 it gave:

   % check: skip output of the block above, shown for reading; the live numbers change as annotators work
   ```text
   Cells
   (514, 2610)     33
   (3679, 6169)    30
   (304, 410)      25
   (3679, 12897)   24
   (476, 514)      20
   ```

   Cells 514 and 2610 share the most junctions, and both pass every check of
   [Choose cells for a compartmental model](choose-cells-for-a-compartmental-model.md). The next pairs each have one
   cell that fails a check there (6169: pieces left out; 410: processes off the edge; 12897: no soma), so their
   models would miss membrane and junctions.

4. Export both cells:

   % check: run
   ```console
   python cell_skeleton.py --cell 514 --out .
   python cell_skeleton.py --cell 2610 --out .
   ```

## Place each junction on both cells

This block makes each cell's simulator file (micrometres, the soma merged into row 1, rows depth first), as in "Make
the simulator file" on [Open a cell's skeleton in a neuron simulator](open-a-cells-skeleton-in-a-neuron-simulator.md),
and defines `place`: the section mapping and placement rule of
[Place a cell's annotated synapses as inputs](place-a-cells-synapses-as-inputs-in-a-neuron-model.md), as a function
of one cell's rows. Paste it into the same `python` session:

% check: run
```python
pair = (514, 2610)
models = {}
for cell in pair:
    text = open(f"rc1_cell{cell}.swc").read()
    xy_nm, z_nm = map(float, re.search(r"x ([\d.]+) nm and section number Z x ([\d.]+) nm", text).groups())
    rows = [(int(n), int(t), *(float(v) / 1000 for v in (x, y, z, r)), int(p))  # nm to µm
            for n, t, x, y, z, r, p in (line.split() for line in text.splitlines() if not line.startswith("#"))]
    sim, merged, soma_area = soma_merged(rows)
    with open(f"rc1_cell{cell}_sim_um.swc", "w", newline="\n") as f:
        f.write(f"# Cell {cell}, micrometres; {len(merged)} soma rows merged into row 1; soma area {soma_area:.0f} um2\n")
        f.writelines(f"{n} {t} {x:.4f} {y:.4f} {z:.4f} {r:.4f} {p}\n" for n, t, x, y, z, r, p in sim)
    models[cell] = sim


def place(sim, centre):
    """NEURON section, x, distance outside the cable (µm) and section length for each contact centre (µm)."""
    xyz = {n: np.array([x, y, z]) for n, _, x, y, z, _, _ in sim}
    radius = {n: r for n, *_, r, _ in sim}
    parent = {n: p for n, *_, p in sim}
    children = pd.Series(list(parent.values())).value_counts()
    section, points = {}, []  # the section of each row; each section's rows
    for n, *_, p in sim[1:]:
        if p == 1 or children[p] > 1:
            points.append([n] if p == 1 else [p, n])
        else:
            points[section[p]].append(n)
        section[n] = len(points) - 1
    arc, length = {}, []
    for s, run in enumerate(points):
        steps = [0.0] + [float(np.linalg.norm(xyz[b] - xyz[a])) for a, b in zip(run, run[1:])]
        arc.update({(s, n): d for n, d in zip(run, np.cumsum(steps))})
        length.append(sum(steps))
    child = np.array([n for n in parent if n != 1])
    a = np.array([xyz[parent[n]] for n in child])
    b = np.array([xyz[n] for n in child])
    t = np.clip(((centre[:, None] - a[None]) * (b - a)[None]).sum(axis=2) / ((b - a) ** 2).sum(axis=1), 0, 1)
    r = (1 - t) * np.array([radius[parent[n]] for n in child]) + t * np.array([radius[n] for n in child])
    gap = np.linalg.norm(centre[:, None] - (a[None] + t[..., None] * (b - a)[None]), axis=2) - r
    nearest = gap.argmin(axis=1)
    soma_gap = np.linalg.norm(centre - xyz[1], axis=1) - radius[1]
    placed = []
    for i, j in enumerate(nearest):
        n, p = child[j], parent[child[j]]
        s = section[n]
        if soma_gap[i] <= gap[i, j]:
            placed.append(("soma[0]", 0.5, soma_gap[i], np.nan))
        else:
            start = arc.get((s, p), 0.0)  # a stretch from the soma starts at its section's first point
            placed.append((f"dend_0[{s}]", (start + t[i, j] * (arc[(s, n)] - start)) / length[s], gap[i, j], length[s]))
    return pd.DataFrame(placed, columns=["Section", "X", "Gap_um", "SectionL_um"])
```

Now take the links between the two cells. Each link names one half on cell 514 and its partner half on cell 2610; each
half is placed on its own cell, at the mean of its {term}`location`s. A junction goes into the model only if both
halves lie within 1 µm of their cell's cable. `Apart_um` is how far apart the two halves' centres are: two halves of
one junction drawn on the same membrane are a fraction of a micrometre apart.

% check: run
```python
MAX_GAP_UM = 1.0
first, second = pair
links, kids = partner_links(cells=list(pair))
between = links[(links["Cell"] == first) & (links["PartnerCell"] == second)
                & (links["Contact"] == "Gap Junction") & (links["PartnerContact"] == "Gap Junction")]
junctions = (between[["Child", "PartnerChild"]].drop_duplicates()
             .set_axis([f"Half{first}", f"Half{second}"], axis=1).sort_values(f"Half{first}").reset_index(drop=True))
halves = junctions.to_numpy().ravel()

where = []
for chunk in chunks(halves):
    where += get_all("Locations", {"$filter": f"ParentID in ({chunk})", "$select": "ParentID,VolumeX,VolumeY,Z"})
where = pd.DataFrame(where)
where[["x", "y", "z"]] = where[["VolumeX", "VolumeY", "Z"]] * [xy_nm, xy_nm, z_nm] / 1000
centres = where.groupby("ParentID")[["x", "y", "z"]].mean()

for cell in pair:
    spot = place(models[cell], centres.loc[junctions[f"Half{cell}"]].to_numpy())
    for column in spot:
        junctions[f"{column}{cell}"] = spot[column].round(3).to_numpy()
junctions["Apart_um"] = np.linalg.norm(centres.loc[junctions[f"Half{first}"]].to_numpy()
                                       - centres.loc[junctions[f"Half{second}"]].to_numpy(), axis=1).round(2)
junctions["Placed"] = (junctions[f"Gap_um{first}"] <= MAX_GAP_UM) & (junctions[f"Gap_um{second}"] <= MAX_GAP_UM)
junctions.to_csv(f"rc1_gap_junctions_{first}_{second}.csv", index=False)

print(f"{len(junctions)} linked gap junctions; placed at both ends: {junctions['Placed'].sum()}; "
      f"each half in one junction: {junctions[f'Half{first}'].is_unique and junctions[f'Half{second}'].is_unique}")
print(junctions[["Apart_um", f"Gap_um{first}", f"Gap_um{second}"]].describe().loc[["50%", "max"]])
print("on a soma:", {cell: int((junctions[f"Section{cell}"] == "soma[0]").sum()) for cell in pair})
print(junctions.loc[~junctions["Placed"]])

# Every other gap junction of the two cells: not coupled in this model.
gj = kids[kids["Contact"] == "Gap Junction"].copy()
partner = links[links["Contact"] == "Gap Junction"].drop_duplicates("Child").set_index("Child")["PartnerLabel"]
gj["Partner"] = partner.reindex(gj.index).fillna("(not linked)")
gj.loc[gj.index.isin(halves), "Partner"] = "this pair"
print(gj.groupby(["Partner", "ParentID"]).size().unstack(fill_value=0).sort_values(first, ascending=False))
```

It writes `rc1_gap_junctions_514_2610.csv`, one row per junction. On 2026-12-08 it gave:

% check: skip output of the block above, shown for reading; the live numbers change as annotators work
```text
33 linked gap junctions; placed at both ends: 33; each half in one junction: True
     Apart_um  Gap_um514  Gap_um2610
50%      0.01     -0.040      -0.045
max      0.04      0.077       0.165
on a soma: {514: 0, 2610: 0}
Empty DataFrame
Columns: [Half514, Half2610, Section514, X514, Gap_um514, SectionL_um514, Section2610, X2610, Gap_um2610, SectionL_um2610, Apart_um, Placed]
Index: []
ParentID      514  2610
Partner
GAC Aii        70    68
this pair      33    33
CBb3n          22    27
CBb6           17    18
CBb5            7    16
CBb4w           1     6
CBbwf           1     6
(no label)      0     2
```

| Column | Meaning |
|---|---|
| `Half514`, `Half2610` | The two halves' structure IDs: find them in Viking with [Find a cell](find-a-cell.md). |
| `Section514`, `X514` (and for 2610) | Where the half goes on that cell's model: `dend_0[17](0.42)`; `soma[0]` and 0.5 on the soma. |
| `Gap_um514` (and for 2610) | Distance outside the process surface; below 0 is inside the drawn radius. |
| `SectionL_um514` (and for 2610) | The section's length, to check the mapping against NEURON. |
| `Apart_um` | Distance between the two halves' centres. |
| `Placed` | `False` when either half is more than 1 µm outside its cell's cable. |

All 33 junctions were placed at both ends, every one on a dendrite, and the two halves of each lie within 0.04 µm of
each other: the links join halves drawn on the same membrane. The last table is what the two-cell model leaves out:
each cell's 70 or so junctions with other AII cells and its junctions with ON cone bipolar cells (`CBb…`).

## Couple them in NEURON and read the coupling coefficient

NEURON ships no gap-junction mechanism. A `.mod` file with a `POINTER` needs `nrnivmodl` and a C compiler; this page
uses `LinearMechanism`, which is built in and needs no compiling. One `LinearMechanism` per junction adds a current
`G × (v1 − v2)` out of one segment and into the other. Its rows for membrane potentials are current densities
(mA/cm²), so the conductance in each row is divided by the area of that row's segment; the code does this. A junction
at `X` 0 or 1 sits on a section's end, which has no area: the code moves it just inside the section.

[NEURON](https://www.neuronsimulator.org/)'s pip package is built for Linux and macOS. On Windows, run it in a
throwaway Linux container started in PowerShell from the folder (Docker Desktop; `--rm` removes the container when
it exits):

% check: skip NEURON's pip package has no Windows build; run on Linux, as on the sibling pages
```console
docker run --rm -it -v "${PWD}:/w" -w /w python:3.13-slim bash
python -m pip install neuron pandas
python
```

Paste:

% check: skip NEURON's pip package has no Windows build; run on Linux (python:3.13-slim, NEURON 9.0.2) on 2026-12-08
```python
import pandas as pd
from neuron import h

pair = (514, 2610)
REST = -65.0  # mV
TOTAL_NS = [0.25, 0.5, 1, 2, 4, 8]  # PLACEHOLDERS: total junctional conductance between the two cells, nS

h.load_file("stdrun.hoc")
h.load_file("import3d.hoc")


class Cell:
    """One cell from its micrometre SWC file; sections in .soma and .dend_0, named cell<ID>.dend_0[i]."""

    def __init__(self, cell):
        self.id = cell
        reader = h.Import3d_SWC_read()
        reader.input(f"rc1_cell{cell}_sim_um.swc")
        h.Import3d_GUI(reader, False).instantiate(self)
        for sec in self.all:
            sec.insert("pas")
            sec.cm, sec.Ra, sec.g_pas, sec.e_pas = 1.0, 100.0, 1 / 20000, REST  # PLACEHOLDERS: uF/cm2, ohm cm, S/cm2, mV
            sec.nseg = int((sec.L / (0.1 * h.lambda_f(100, sec=sec)) + 0.9) / 2) * 2 + 1  # d_lambda rule

    def __str__(self):
        return f"cell{self.id}"

    def seg(self, section, x):
        name, i = section.rstrip("]").split("[")
        return getattr(self, name)[int(i)](min(max(x, 1e-6), 1 - 1e-6))  # x 0 or 1 is a section end, of no area


cells = {c: Cell(c) for c in pair}
junctions = pd.read_csv(f"rc1_gap_junctions_{pair[0]}_{pair[1]}.csv")
junctions = junctions[junctions["Placed"]]
for c in pair:
    dend = junctions[junctions[f"Section{c}"] != "soma[0]"]
    worst = (dend.apply(lambda j: cells[c].seg(j[f"Section{c}"], 0.5).sec.L, axis=1) - dend[f"SectionL_um{c}"]).abs().max()
    print(f"cell {c}: {len(list(cells[c].all))} sections; section lengths agree with the mapping to {worst:.3f} um")
ends = [(cells[pair[0]].seg(j[f"Section{pair[0]}"], j[f"X{pair[0]}"]),
         cells[pair[1]].seg(j[f"Section{pair[1]}"], j[f"X{pair[1]}"])) for _, j in junctions.iterrows()]
somas = [(cells[pair[0]].soma[0](0.5), cells[pair[1]].soma[0](0.5))]


def couple(seg_pairs, g_ns):
    """A conductance of g_ns nS between the two segments of each pair, one LinearMechanism per pair.

    Rows for membrane potentials are current densities (mA/cm2): each row's conductance is divided by its own
    segment's area, g_ns * 1e-9 S / (area um2 * 1e-8 cm2/um2).
    """
    kept = []
    for one, two in seg_pairs:
        g, c = h.Matrix(2, 2, 2), h.Matrix(2, 2, 2)  # sparse; c stays 0
        for row, seg in enumerate((one, two)):
            g.setval(row, row, 0.1 * g_ns / seg.area())
            g.setval(row, 1 - row, -0.1 * g_ns / seg.area())
        nodes = h.SectionList()
        nodes.append(sec=one.sec)
        nodes.append(sec=two.sec)
        y, b, x = h.Vector(2), h.Vector(2), h.Vector([one.x, two.x])
        kept.append((h.LinearMechanism(c, g, y, b, nodes, x), g, c, y, b, nodes, x))
    return kept  # the mechanism exists only while this list is kept


def coupling_coefficient(source, target):
    """Steady voltage change at target's soma over that at source's soma, for -10 pA into source's soma."""
    clamp = h.IClamp(cells[source].soma[0](0.5))
    clamp.delay, clamp.dur, clamp.amp = 0, 1e9, -0.010  # ms, ms, nA
    h.finitialize(REST)
    h.continuerun(300)  # 15 membrane time constants
    return (cells[target].soma[0](0.5).v - REST) / (cells[source].soma[0](0.5).v - REST)


rows = []
for total in TOTAL_NS:
    for where, seg_pairs in (("annotated", ends), ("both somas", somas)):
        kept = couple(seg_pairs, total / len(seg_pairs))  # the total shared equally among the junctions
        rows.append({"Total_nS": total, "Junctions at": where,
                     f"CC {pair[0]}->{pair[1]}": coupling_coefficient(*pair),
                     f"CC {pair[1]}->{pair[0]}": coupling_coefficient(*pair[::-1])})
        del kept
print(f"{len(ends)} junctions; coupling coefficient soma to soma")
print(pd.DataFrame(rows).pivot(index="Total_nS", columns="Junctions at").round(3))
```

On 2026-12-08 it gave (about 25 seconds):

% check: skip output of the block above, run on Linux
```text
cell 514: 606 sections; section lengths agree with the mapping to 0.000 um
cell 2610: 479 sections; section lengths agree with the mapping to 0.000 um
33 junctions; coupling coefficient soma to soma
             CC 514->2610            CC 2610->514
Junctions at    annotated both somas    annotated both somas
Total_nS
0.25                0.127      0.131        0.120      0.124
0.50                0.224      0.232        0.212      0.220
1.00                0.361      0.376        0.345      0.361
2.00                0.521      0.547        0.502      0.530
4.00                0.668      0.707        0.649      0.693
8.00                0.779      0.828        0.761      0.819
```

<!-- media wanted: line plot of the table above, coupling coefficient (y) against total junction conductance (x, log
scale), four lines (two directions, annotated vs both somas), "PLACEHOLDER passive values" in the caption. -->

How to read it:

- **The mapping is right** when both cells' section lengths agree with the CSV (here to the CSV's rounding) and each
  model has the section count the mapping implies plus the soma.
- **The coupling coefficient** (`CC 514->2610`) is the steady voltage change at cell 2610's soma divided by that at
  cell 514's soma, when current is injected into 514's soma. It rises with the junctions' total conductance and
  depends on it relative to the receiving cell's own input conductance, so the two directions differ: cell 2610 is
  the smaller cell.
- **`annotated` against `both somas`** is the effect of where the junctions are. `both somas` puts the same total
  conductance between the two somas. With these passive placeholders the annotated junctions give a coefficient up to
  about 6 % lower: the cells are electrically compact at `Rm` 20 kΩ cm², and the junctions are on dendrites 28 to
  81 µm along the cable from the somas (median about 50 µm on both cells). A higher `Ra`, a lower `Rm` or a signal that changes faster makes the
  difference larger.
- **The conductances are placeholders.** Paired recordings from rat AII cells measured about 0.7 nS between two cells
  ([Veruki and Hartveit 2002](https://doi.org/10.1016/s0896-6273(02)00609-8), PMID 11906699), rising from about
  0.5 to 3 nS during a recording ([Veruki et al. 2008](https://doi.org/10.1152/jn.90957.2008), PMID 18922943); the
  table's range spans that. RC1 is rabbit retina, so these are a scale, not a value for this pair. Electron
  microscopy gives where the junctions are and how many, not their conductance, and this page shares the total
  equally among them; a junction's drawn size is not used to weight it.
- **The membrane values are placeholders too**, as on the sibling pages. Fits to rat AII cells with coupling blocked
  gave `Cm` 0.91 µF/cm², `Ra` 198 Ω cm and `Rm` 30 kΩ cm² at about 25 °C
  ([Zandt et al. 2018](https://doi.org/10.1007/s00429-018-1696-z), PMID 29948192). Choose yours, say where they came
  from, and rerun the table: the coupling coefficients move with them.

## Limits

- **Only linked, annotated junctions are coupled.** A junction whose partner half was never annotated, or whose two
  halves were never linked, has no partner and is not in the table; cells 514 and 2610 had no unlinked gap junctions
  on 2026-12-08. [Find your cell's unlinked synapse halves](find-your-cells-unlinked-synapse-halves-across-the-volume.md)
  lists them; [Check that both halves of a gap junction agree](check-that-both-halves-of-a-gap-junction-agree.md)
  checks the links that exist.
- **A half on an unlinked piece of its cell is not placed.** The SWC files leave out pieces no location link joins to
  the main tree (each nanometre file's header lists them), so such a half lands more than 1 µm from the cable and its
  junction gets `Placed` `False`. Link the piece
  ([Find unlinked location islands inside a cell](find-unlinked-location-islands-inside-a-cell.md)) and run the
  mapping again. Neither cell had unlinked pieces on 2026-12-08.
- **Two cells, not the network.** Each AII cell is coupled to many other AII cells and to ON cone bipolar cells (the
  last table above). In this model those junctions are absent, as if the other cells were not there; in the retina
  they draw current away, so a measured pair's coupling coefficient is lower than this model's for the same
  conductance. Adding the neighbours is the same code with more cells; a neighbour whose soma or arbor lies outside
  RC1 cannot be modelled from the volume ([Estimate how much of a cell lies outside the volume](estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md)),
  and a cell whose processes leave it loses the junctions beyond the edge.
- **Position error is smaller than a segment.** Both halves are within 0.2 µm of their drawn membrane, and NEURON
  puts each junction at the centre of its segment (a few micrometres long with the d_lambda rule), as on
  [Place a cell's annotated synapses as inputs](place-a-cells-synapses-as-inputs-in-a-neuron-model.md).
- **Passive cells.** Active conductances, junction rectification and modulation of the junctions are not modelled.
- **Record the mapping.** Keep `rc1_gap_junctions_514_2610.csv`, both SWC files, the date and every placeholder with
  the model ([Make an analysis reproducible](make-an-analysis-reproducible.md)); the cells change as annotators work.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'partner_classes'` (or another script) | A script is not in the folder | Download all three scripts into one folder (step 2) |
| `ImportError: cannot import name 'soma_merged' from 'cell_skeleton'` | An older copy of `cell_skeleton.py` | Download it again from this page |
| `FileNotFoundError: [Errno 2] No such file or directory: 'rc1_cell2610.swc'` | Step 4 did not run in this folder | Run `cell_skeleton.py` for both cells in the folder you started `python` in |
| `KeyError` naming `VolumeX` in the placement block | The two cells share no linked gap junction, so no locations came back | Take a pair from step 3's output |
| `ZeroDivisionError: float division by zero` in `couple` | A segment of no area: a junction at `X` 0 or 1 passed to `sec(x)` directly | Use `Cell.seg`, which moves it just inside the section |
| Coupling coefficients far above `G / (G + g_in)` for the conductance you set | The conductance went into `LinearMechanism` without dividing by the segment area: NEURON read it as S/cm² | Use `couple` as written |
| `ERROR: Could not find a version that satisfies the requirement neuron` | pip has no NEURON build for this system (Windows) | Run the block in the Linux container above, or use NEURON's installer for Windows |
