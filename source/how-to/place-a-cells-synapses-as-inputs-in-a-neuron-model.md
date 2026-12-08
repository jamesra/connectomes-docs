---
page-kind: how-to
sources:
  - connectomes-docs:media/scripts/cell_skeleton.py (cell_skeleton header Scale() line, soma_merged: the soma merged into row 1, rows depth first)
  - connectomes-docs:media/scripts/partner_classes.py (partner_links: child structures, Linked, PartnerCell, PartnerLabel)
  - connectomes-docs:media/scripts/compare_cell_class.py (get_all, chunks)
  - connectomes-docs:media/scripts/synapse_density.py (place_contacts: contact at the mean of its locations, gap to the cable minus the radius; MAX_GAP_UM)
  - connectomes-docs:media/scripts/contacts_on_cell.py (the 1 µm limit for a contact on the cable)
  - "NEURON 9.0.2 (Import3d_SWC_read and Import3d_GUI.instantiate: one section per unbranched run, dend_0[i] in row order, a soma child's section without the soma point; Impedance.input and ratio; ExpSyn; SEClamp rs in MOhm; NetStim, NetCon); PyPI wheels for Linux and macOS only; run on Linux in python:3.13-slim, 2026-12-08"
  - "RC1 OData:https://websvc.codepharm.net/RC1/OData/ (Scale(); Structures(514), its Locations and LocationLinks; child Structures of 514 and the Locations of its Postsynapse and Gap Junction children; NetworkLinks(IDs=[514],Hops=0) and the partners' Structures; 2026-12-08)"
---

# Place a cell's annotated synapses as inputs in a NEURON model

Put every annotated input synapse and gap junction of one RC1 cell on the matching section and position of its {term}`NEURON`
model, with the partner cell's class attached, then run one demonstration: how much of each input's voltage reaches
the soma, and what the cell does when all its rod bipolar inputs fire together. No account and no Viking.

A {term}`compartmental model` from [Open a cell's skeleton in a neuron simulator](open-a-cells-skeleton-in-a-neuron-simulator.md)
has the cell's shape but no inputs. In RC1 the inputs are annotated: each chemical synapse onto the cell is a
postsynaptic {term}`child structure` (type "Postsynapse") on the cell's membrane, linked to the presynaptic half on
the partner cell, and each {term}`gap junction` is a "Gap Junction" child linked to its half on the partner. This
page turns those annotations into point processes at the place on the model where they were drawn. Where an input
sits matters to a model: a synapse far out on a thin process is attenuated on its way to the soma, one on the soma is
not.

The example is cell 514, an AII amacrine cell. Choose your own cell with
[Choose cells for a compartmental model](choose-cells-for-a-compartmental-model.md) first: a cell whose processes leave
the volume, or whose synapses were not marked along the whole arbor, gives a model with inputs missing.

## Export the cell and its simulator file

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy pandas
   ```

2. Download {download}`cell_skeleton.py <../../media/scripts/cell_skeleton.py>`,
   {download}`compare_cell_class.py <../../media/scripts/compare_cell_class.py>` and
   {download}`partner_classes.py <../../media/scripts/partner_classes.py>` into the folder.
3. Export cell 514:

   % check: run
   ```console
   python cell_skeleton.py --cell 514 --out .
   ```

4. Start `python` in the folder and make the simulator file, as in "Make the simulator file" on
   [Open a cell's skeleton in a neuron simulator](open-a-cells-skeleton-in-a-neuron-simulator.md) (micrometres, the
   soma merged into row 1, rows depth first):

   % check: run
   ```python
   import re
   import numpy as np
   import pandas as pd
   from cell_skeleton import soma_merged
   from compare_cell_class import chunks, get_all
   from partner_classes import partner_links

   cell = 514
   text = open(f"rc1_cell{cell}.swc").read()
   xy_nm, z_nm = map(float, re.search(r"x ([\d.]+) nm and section number Z x ([\d.]+) nm", text).groups())
   rows = [(int(n), int(t), *(float(v) / 1000 for v in (x, y, z, r)), int(p))  # nm to µm
           for n, t, x, y, z, r, p in (line.split() for line in text.splitlines() if not line.startswith("#"))]
   sim, merged, soma_area = soma_merged(rows)
   with open(f"rc1_cell{cell}_sim_um.swc", "w", newline="\n") as f:
       f.write(f"# Cell {cell}, micrometres; {len(merged)} soma rows merged into row 1; soma area {soma_area:.0f} um2\n")
       f.writelines(f"{n} {t} {x:.4f} {y:.4f} {z:.4f} {r:.4f} {p}\n" for n, t, x, y, z, r, p in sim)

   ```

## Find each input's section and position

NEURON's `Import3d` makes one section of each unbranched run of rows and names them `dend_0[0]`, `dend_0[1]`, ... in
row order; the soma row becomes `soma[0]`. A run starts at a child of the soma or of a {term}`branch point`. Its
section's 3D points are its rows, plus the branch point it starts from (a section on the soma starts at its own first
row: the soma is a sphere). A position on a section is `x`, the distance along those points divided by the section's
length, from 0 at its start to 1 at its end. This block builds the same sections from the file, so the mapping runs on
any system, without NEURON:

% check: run
```python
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

arc, length = {}, []  # distance of each row from its section's start, and each section's length, in µm
for s, run in enumerate(points):
    steps = [0.0] + [float(np.linalg.norm(xyz[b] - xyz[a])) for a, b in zip(run, run[1:])]
    arc.update({(s, n): d for n, d in zip(run, np.cumsum(steps))})
    length.append(sum(steps))

print(f"{len(points)} sections and the soma; median section length {np.median(length):.2f} um")
```

Now place the inputs. A contact's position is the mean of its {term}`location`s, as in
[Compute a synapse density per µm of cable](compute-a-synapse-density-per-um-of-cable-matched-on-tracing-extent.md).
It goes on the nearest point of the cable, or on the soma if the soma's surface is nearer. `Gap_um` is its distance
from that point minus the process radius there: about 0 for a contact on the membrane. A contact more than 1 µm
outside the cable is not placed (the limit of
[Check that a cell's synapses and gap junctions lie on its traced cable](check-that-a-cells-synapses-and-gap-junctions-lie-on-its-cable.md)).
`Span_um` is how far apart the contact's two farthest locations are: the length of membrane it was drawn on. The
partner comes from the contact's link: `PartnerLabel` is the label of the cell on the other side.

% check: run
```python
INPUTS = ["Postsynapse", "Gap Junction"]  # the cell's half of a chemical input, and of an electrical synapse
MAX_GAP_UM = 1.0

links, kids = partner_links(cells=[cell])
kids = kids[kids["Contact"].isin(INPUTS)]
where = []
for chunk in chunks(kids.index):
    where += get_all("Locations", {"$filter": f"ParentID in ({chunk})", "$select": "ParentID,VolumeX,VolumeY,Z"})

where = pd.DataFrame(where)
where[["x", "y", "z"]] = where[["VolumeX", "VolumeY", "Z"]] * [xy_nm, xy_nm, z_nm] / 1000
span = where.groupby("ParentID")[["x", "y", "z"]].apply(
    lambda g: float(np.max(np.linalg.norm(g.values[:, None] - g.values[None], axis=2))))
centre = where.groupby("ParentID")[["x", "y", "z"]].mean().loc[kids.index].to_numpy()

child = np.array([n for n in parent if n != 1])  # one stretch of cable from each row to its parent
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

inputs = pd.DataFrame(placed, index=kids.index.rename("Child"), columns=["Section", "X", "Gap_um", "SectionL_um"]).round(3)
inputs.insert(0, "Contact", kids["Contact"])
partner = links.drop_duplicates("Child").set_index("Child")
inputs["PartnerCell"] = partner["PartnerCell"].reindex(inputs.index).astype("Int64")
inputs["PartnerLabel"] = partner["PartnerLabel"].reindex(inputs.index).fillna("(not linked)")
inputs["Span_um"] = span.reindex(inputs.index).round(2)
inputs["Placed"] = inputs["Gap_um"] <= MAX_GAP_UM
inputs.to_csv(f"rc1_cell{cell}_inputs.csv")

print(inputs.groupby("Contact")["Placed"].agg(["size", "sum"]).set_axis(["Contacts", "Placed"], axis=1))
print("on the soma:", (inputs["Section"] == "soma[0]").sum(), "; not linked:", (inputs["PartnerLabel"] == "(not linked)").sum())
print(inputs[inputs["Placed"]].groupby("Contact")[["Gap_um", "Span_um", "SectionL_um"]].median())
print(inputs.loc[~inputs["Placed"], ["Contact", "Section", "X", "Gap_um", "PartnerCell", "PartnerLabel"]])
```

It writes `rc1_cell514_inputs.csv`, one row per contact. On 2026-12-08 cell 514 gave:

% check: skip output of the blocks above, shown for reading; the live numbers change as annotators work
```text
605 sections and the soma; median section length 1.13 um
              Contacts  Placed
Contact
Gap Junction       151     151
Postsynapse        423     420
on the soma: 4 ; not linked: 2
              Gap_um  Span_um  SectionL_um
Contact
Gap Junction  -0.040    0.330        3.158
Postsynapse   -0.017    0.205        3.720
           Contact      Section      X  Gap_um  PartnerCell PartnerLabel
Child
1102   Postsynapse  dend_0[268]  0.000   1.229        10970       AC TH1
1103   Postsynapse  dend_0[268]  0.000   1.210        11011       AC TH1
3570   Postsynapse  dend_0[107]  0.712   2.198       163754           AC
```

| Column | Meaning |
|---|---|
| `Child` | The contact's structure ID: find it in Viking with [Find a cell](find-a-cell.md). |
| `Section`, `X` | Where it goes in the model: `h.dend_0[17](0.42)` in NEURON. `soma[0]` and 0.5 for a contact on the soma. |
| `Gap_um` | Distance outside the process surface; below 0 is inside the drawn radius. |
| `SectionL_um` | The section's length, to compare the contact's position error with. |
| `PartnerCell`, `PartnerLabel` | The cell on the other side of the link, and its label. |
| `Span_um` | How much membrane the contact was drawn along. |
| `Placed` | `False` when the contact is more than 1 µm outside the cable. |

Look at the unplaced contacts in Viking before you go on. Here, two inputs from dopaminergic amacrine cells (`AC TH1`)
and one from an amacrine cell are 1.2 to 2.2 µm off the cable: on a process traced past them, or given the wrong
parent ([Check that a cell's synapses and gap junctions lie on its traced cable](check-that-a-cells-synapses-and-gap-junctions-lie-on-its-cable.md)).

## Place them in NEURON and run a demonstration

[NEURON](https://www.neuronsimulator.org/)'s pip package is built for Linux and macOS. On Windows, install NEURON with
the installer from its website, or run this in WSL. Copy `rc1_cell514_sim_um.swc` and `rc1_cell514_inputs.csv` there,
install it with `python -m pip install neuron pandas`, start `python` in the folder and paste:

% check: skip NEURON's pip package has no Windows build; run on Linux (Python 3.13, NEURON 9.0.2) on 2026-12-08
```python
import pandas as pd
from neuron import h

cell = 514
REST = -65.0  # mV
SYN_TAU, SYN_E, SYN_WEIGHT = 2.0, 0.0, 0.0001  # PLACEHOLDERS: ms, mV, uS (0.1 nS peak per synapse)
GJ_NS = 0.1  # PLACEHOLDER: nS per annotated gap junction

h.load_file("stdrun.hoc")
h.load_file("import3d.hoc")
reader = h.Import3d_SWC_read()
reader.input(f"rc1_cell{cell}_sim_um.swc")
h.Import3d_GUI(reader, False).instantiate(None)
for sec in h.allsec():
    sec.insert("pas")
    sec.cm, sec.Ra, sec.g_pas, sec.e_pas = 1.0, 100.0, 1 / 20000, REST  # PLACEHOLDERS: uF/cm2, ohm cm, S/cm2, mV
    sec.nseg = int((sec.L / (0.1 * h.lambda_f(100, sec=sec)) + 0.9) / 2) * 2 + 1  # d_lambda rule

soma = h.soma[0]
inputs = pd.read_csv(f"rc1_cell{cell}_inputs.csv", index_col="Child")
inputs = inputs[inputs["Placed"]]
sections = {sec.name(): sec for sec in h.allsec()}
dend = inputs[inputs["Section"] != "soma[0]"]
worst = (dend["Section"].map(lambda s: sections[s].L) - dend["SectionL_um"]).abs().max()
print(f"{len(sections)} sections; section lengths agree with the mapping to {worst:.3f} um")
seg_um = inputs["Section"].map(lambda s: sections[s].L / sections[s].nseg)
print(f"segment length at the inputs: median {seg_um.median():.2f} um; "
      f"contacts wider than their segment: {(inputs['Span_um'] > seg_um).mean():.0%}")

# Where each input sits electrically: the input resistance there, and the share of its voltage that reaches the soma.
imp = h.Impedance()
imp.loc(0.5, sec=soma)
imp.compute(0)
inputs["Rin_MOhm"] = [imp.input(x, sec=sections[s]) for s, x in zip(inputs["Section"], inputs["X"])]
inputs["ToSoma"] = [imp.ratio(x, sec=sections[s]) for s, x in zip(inputs["Section"], inputs["X"])]
print(f"input resistance at the soma: {imp.input(0.5, sec=soma):.0f} MOhm")
by_partner = inputs.groupby(["Contact", "PartnerLabel"])
print(by_partner[["Rin_MOhm", "ToSoma"]].median().round(2).join(by_partner.size().rename("n")).query("n >= 5"))
inputs.to_csv(f"rc1_cell{cell}_inputs_electrical.csv")

# A synapse on every chemical input; each gap junction a conductance to a partner held at rest.
synapses, couplings = {}, []
for child, row in inputs.iterrows():
    seg = sections[row["Section"]](row["X"])
    if row["Contact"] == "Postsynapse":
        synapses[child] = h.ExpSyn(seg)
        synapses[child].tau, synapses[child].e = SYN_TAU, SYN_E
    else:
        stub = h.SEClamp(seg)  # current (REST - v) / rs: a partner clamped at rest
        stub.amp1, stub.dur1, stub.rs = REST, 1e9, 1000 / GJ_NS  # rs in MOhm
        couplings.append(stub)

drive = h.NetStim()
drive.number, drive.start = 1, 10  # one release at 10 ms
rod = inputs.index[(inputs["Contact"] == "Postsynapse") & (inputs["PartnerLabel"] == "RodBC")]
netcons = [h.NetCon(drive, synapses[c], 0, 0, SYN_WEIGHT) for c in rod]
v = h.Vector().record(soma(0.5)._ref_v)


def peak(coupled):
    for stub in couplings:
        stub.rs = 1000 / GJ_NS if coupled else 1e15  # 1e15 MOhm: uncoupled
    h.finitialize(REST)
    h.continuerun(60)
    return v.max() - REST


print(f"{len(rod)} rod bipolar inputs fired together; soma peak {peak(False):.1f} mV uncoupled, "
      f"{peak(True):.1f} mV with {len(couplings)} gap junctions of {GJ_NS} nS to partners at rest")
```

On 2026-12-08 cell 514 gave:

% check: skip output of the block above, run on Linux
```text
606 sections; section lengths agree with the mapping to 0.001 um
segment length at the inputs: median 3.51 um; contacts wider than their segment: 1%
input resistance at the soma: 565 MOhm
                           Rin_MOhm  ToSoma    n
Contact      PartnerLabel
Gap Junction CBb3n           601.18    0.94   22
             CBb5            648.17    0.87    7
             CBb6            609.70    0.92   17
             GAC Aii         672.07    0.83  103
Postsynapse  AC              643.53    0.87  245
             AC TH1          564.67    1.00    6
             CBa             600.23    0.94   17
             RodBC           654.16    0.86  135
135 rod bipolar inputs fired together; soma peak 27.4 mV uncoupled, 14.8 mV with 151 gap junctions of 0.1 nS to partners at rest
```

How to read it:

- **The mapping is right** when the section lengths agree (here to 1 nm, the rounding of the CSV) and the model has
  as many sections as the mapping counted plus the soma.
- **`ToSoma`** is the share of an input's local voltage change that reaches the soma at steady state (`Impedance.ratio`
  at 0 Hz). With these passive placeholder values the AII cell is electrically compact: a median rod bipolar input
  keeps 86 % of its voltage at the soma, and the dopaminergic amacrine inputs (`AC TH1`, three of them on the soma)
  all of it. A different `Rm` or `Ra` changes these numbers. `rc1_cell514_inputs_electrical.csv` has the values for
  every input.
- **The gap junctions halve the response** with the placeholder conductance: each one drains current into a partner
  held at rest. That is the most a junction of that conductance can shunt. In the retina, neighbouring AII cells
  receive the same rod signal and depolarize together, so AII–AII junctions shunt less than this; the junctions to
  ON cone bipolar cells (`CBb...`) carry the signal on to them. A network model needs the partners modelled too
  ([Map a gap junction coupling network](map-a-gap-junction-coupling-network.md)).

Every value marked PLACEHOLDER is not a measurement: electron microscopy gives where the synapses and junctions are,
not their strength, kinetics or conductance, nor the membrane's `Rm`, `Ra` and channels. Take them from physiology of
the cell class and say where they came from. One annotated contact becomes one point process here; a contact's size
(`Span_um`) is not used to scale its strength.

## Limits

- **Position error is small next to a section, and smaller than a segment.** On cell 514 a placed contact sits
  within 0.2 µm of the drawn membrane (median −0.02 µm) and spans 0.2 to 0.3 µm of it; its section is about 3 to
  4 µm long. NEURON puts a point process at the centre of its segment: the {term}`d_lambda rule` gave segments of median
  3.5 µm at the inputs, so the model's own resolution, not the annotation, limits where an input sits. Raise `nseg`
  if you need inputs resolved more finely. Depth comes in 70 nm steps (one section), and
  [positions are registered, not corrected](../explanation/corrected-positions-in-exports.md).
- **Contacts more than 1 µm off the cable are left out.** Unlinked pieces of the cell are not in the SWC file (the
  nanometre file's header lists them), so their contacts land more than 1 µm away and are not placed. Link the pieces
  ([Find unlinked location islands inside a cell](find-unlinked-location-islands-inside-a-cell.md)), or check the
  contact's parent, then run the mapping again. Cell 514 had no unlinked pieces on 2026-12-08.
- **Only annotated inputs are there.** Cable where nobody marked synapses has none in the model; check the `Bare %`
  column of [Choose cells for a compartmental model](choose-cells-for-a-compartmental-model.md). Annular gap junctions
  (internalised plaques, not junctions between cells) are not inputs and are left out.
- **A partner is known only through a link, and only as far as it was traced.** An unlinked contact (`(not linked)`,
  2 on cell 514) is placed but has no partner class to drive it by. A partner labelled only with a broad label
  (`AC`, 245 of cell 514's inputs) is a cell of unknown class
  ([Check generic labels in a connectivity matrix](check-generic-labels-in-a-connectivity-matrix.md)); an unlabelled
  one may be a fragment ([Check whether unlabelled partners are fragments](check-whether-unlabelled-partners-are-fragments.md)).
  A partner whose soma is outside the volume cannot be modelled from RC1 at all; its activity has to come from
  physiology.
- **Processes that leave the volume** end in the model where they leave it, with the inputs they would have had
  beyond the edge missing ([Estimate how much of a cell lies outside the volume](estimate-how-much-of-a-cell-lies-outside-the-volume-before-measuring-it.md)).
- **Record the mapping.** Keep `rc1_cell514_inputs.csv`, the date and every placeholder with the model
  ([Make an analysis reproducible](make-an-analysis-reproducible.md)); the cell's annotations change as annotators work.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'partner_classes'` (or another script) | A script is not in the folder | Download all three scripts into one folder (step 2) |
| `ImportError: cannot import name 'soma_merged' from 'cell_skeleton'` | An older copy of `cell_skeleton.py` | Download it again from this page |
| `FileNotFoundError: [Errno 2] No such file or directory: 'rc1_cell514.swc'` | Step 3 did not run in this folder | Run `cell_skeleton.py` in the folder you started `python` in |
| `KeyError: 'dend_0[...]'` in NEURON | NEURON read a different file than the mapping used | Load the `rc1_cell<ID>_sim_um.swc` written in step 4, from the same run as the CSV |
| Section lengths agree only to a micrometre or more | The file was edited, or the cell re-exported, between the two steps | Run both steps on the same export |
| `ERROR: Could not find a version that satisfies the requirement neuron` | pip has no NEURON build for this system (Windows) | Use NEURON's installer for Windows, or WSL |
