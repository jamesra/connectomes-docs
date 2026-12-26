"""Rank the cells of one RC1 class as candidates for a compartmental model, and write the ones that pass as SWC in µm.

Reads Viking's public, read-only OData service for RC1; no account is needed. A compartmental model (NEURON) needs
more than a skeleton: the soma, the whole arbor joined into one tree, a size on every location, and synapses where
the model will put its inputs and outputs. For each cell of the class the script measures, from the same skeleton
and contacts as ``cable_distance.py``:

* **Soma**: the skeleton's root (its widest location) lies outside the IPL, so it is in the soma (``label_neurites.py``
  explains the rule); the root's radius is reported;
* **LeftOut %**: locations on pieces not linked to the skeleton, which the SWC leaves out;
* **Unsized %**: locations drawn as points, with no size; the SWC gives them their neighbours' radius;
* **Short**: cable shorter than ``MIN_CABLE_SHARE`` of the median cable of the class's cells with a soma;
* **UnmarkedTips %**: tips with no end mark, where tracing may have stopped (reported, not a check: in some RC1
  classes almost no tips are marked, finished or not);
* **OffEdge**: locations marked as leaving the volume: the arbor continues outside RC1;
* **Bare %**: cable further than ``REACH_UM`` from every synapse counted on the cell: where nobody marked synapses,
  or where the cell has none;
* the synapses counted on the skeleton (outputs, inputs, gap junctions), synapses per 10 µm of cable, and the share
  linked to a partner.

A cell **passes** when it has a soma, is not short, and every share is within its limit below; passing cells come
first, ordered by synapses per 10 µm (the best-annotated first). For each passing cell the script labels axon and dendrite with
``label_neurites.py`` (an inference from the synapses, written into the file) and writes
``rc1_cell<ID>_model_um.swc``: the labelled SWC in micrometres, rooted in the soma, the other soma rows merged into the
root (the header records the soma area that gives), rows depth first with parents before children.

Usage::

    python model_candidates.py --label "GAC Aii" --out .

writes ``rc1_<label>_model_candidates.csv`` (one row per cell), and per passing cell ``rc1_cell<ID>_model_um.swc``
plus the nanometre files ``label_neurites.py`` writes. Needs ``requests``, ``numpy`` and ``pandas`` and
``label_neurites.py``, ``cable_distance.py``, ``synapse_density.py``, ``cell_skeleton.py``, ``compare_cell_class.py``
and ``ipl_depth.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from cable_distance import run as walk_cell
from cell_skeleton import soma_merged
from compare_cell_class import class_cells, label_stem, tracing_extent
from ipl_depth import IPL, load_ipl
from label_neurites import INPUTS, OUTPUTS, neurites, write_labelled

#: Limits a passing cell stays within. They are choices, not standards: change them for your model and report them.
MAX_LEFT_OUT = 5.0  # % of locations on unlinked pieces
MAX_UNSIZED = 10.0  # % of skeleton locations drawn as points
MAX_OFF_EDGE = 0  # locations marked as leaving the volume
MAX_BARE = 10.0  # % of cable further than REACH_UM from every synapse on the cell
#: A cell is short when its cable is under this share of the median cable of the class's cells with a soma.
MIN_CABLE_SHARE = 0.5
#: Cable further than this (µm, straight line) from every counted synapse is "bare".
REACH_UM = 5.0
#: Skeleton segments measured against all synapses per step; bounds the distance matrix to chunk x synapses floats.
#: Throughput only, never changes a result.
DISTANCE_CHUNK = 2000
#: Order of the checks in the ``Fails`` column.
CHECKS = {"NoSoma": lambda r: not r["Soma"], "Short": lambda r: r["Short"],
          "LeftOut": lambda r: r["LeftOut %"] > MAX_LEFT_OUT, "Unsized": lambda r: r["Unsized %"] > MAX_UNSIZED,
          "OffEdge": lambda r: r["OffEdge"] > MAX_OFF_EDGE, "Bare": lambda r: r["Bare %"] > MAX_BARE}


# [measure]
def measure(cell: int, ipl: IPL) -> dict:
    """One row of model-readiness measures for one cell."""
    skeleton, nodes, contacts = walk_cell(cell)
    root = int(nodes.index[0])
    radius: dict[int, float] = {}
    for i, (a, b) in enumerate(skeleton.edges):
        radius[a], radius[b] = skeleton.radius_a[i], skeleton.radius_b[i]
    root_segments = [i for i, edge in enumerate(skeleton.edges) if root in edge]
    root_depth = float(np.median(ipl.depth(skeleton.mid_volume.iloc[root_segments])["IPLDepth"]))

    counted = contacts[contacts["Counted"]]
    sx, sy, sz = ipl.scale
    where = np.column_stack([counted["VolumeX"] * sx, counted["VolumeY"] * sy, counted["Z"] * sz]) / 1000
    middle = (skeleton.a + skeleton.b) / 2
    reach = np.full(len(middle), np.inf)
    for start in range(0, len(middle), DISTANCE_CHUNK):  # keeps the distance matrix small
        part = middle[start:start + DISTANCE_CHUNK]
        if len(where):
            reach[start:start + DISTANCE_CHUNK] = np.linalg.norm(part[:, None, :] - where[None], axis=2).min(axis=1)
    cable = float(skeleton.length.sum())
    synapses = counted[counted["Contact"].isin(OUTPUTS + INPUTS)]
    return {"Cell": cell, "Soma": not 0 <= root_depth <= 1, "RootDepth": round(root_depth, 2),
            "RootRadius_um": round(float(nodes["Radius_um"].iloc[0]), 2), "Cable_um": round(cable, 1),
            "LeftOut %": round(100 * skeleton.left_out / skeleton.locations, 1),
            "Unsized %": round(100 * sum(r <= 0 for r in radius.values()) / len(radius), 1),
            "UnmarkedTips %": round(100 * skeleton.unmarked_tips / max(skeleton.tips, 1), 1),
            "Bare %": round(100 * float(skeleton.length[reach > REACH_UM].sum()) / cable, 1),
            "Outputs": int(counted["Contact"].isin(OUTPUTS).sum()), "Inputs": int(counted["Contact"].isin(INPUTS).sum()),
            "GapJunctions": int((counted["Contact"] == "Gap Junction").sum()),
            "SynapsesPer10um": round(10 * len(synapses) / cable, 2),
            "Linked %": round(100 * float(synapses["Linked"].mean()), 1) if len(synapses) else np.nan}
# [/measure]


# [rank]
def rank(rows: pd.DataFrame) -> pd.DataFrame:
    """Name the checks each cell fails; passing cells first, by synapses per 10 µm (best-annotated first)."""
    rows = rows.copy()
    rows["Short"] = rows["Cable_um"] < MIN_CABLE_SHARE * rows.loc[rows["Soma"], "Cable_um"].median()
    rows["Fails"] = [" ".join(name for name, fails in CHECKS.items() if fails(row)) for _, row in rows.iterrows()]
    rows["Passes"] = rows["Fails"] == ""
    return rows.drop(columns="Short").sort_values(["Passes", "SynapsesPer10um"], ascending=[False, False])
# [/rank]


def write_um(cell: int, labelled: Path, out: Path) -> Path:
    """Copy a labelled nanometre SWC to micrometres for a simulator: x, y, z and R divided by 1000, the soma rows
    merged into the root and the rows renumbered depth first (``cell_skeleton.soma_merged``); types kept."""
    lines = labelled.read_text().splitlines()
    header = [line for line in lines if line.startswith("#")]
    rows = [(int(n), int(t), *(float(v) / 1000 for v in (x, y, z, r)), int(p))
            for n, t, x, y, z, r, p in (line.split(" ") for line in lines if line and not line.startswith("#"))]
    rows, merged, area, _ = soma_merged(rows)
    path = out / f"rc1_cell{cell}_model_um.swc"
    with path.open("w", newline="\n") as f:
        f.writelines(line + "\n" for line in header[:-1] if not line.startswith("# Units:"))
        f.write("# Units: MICROMETRES, converted from the nanometre file by model_candidates.py.\n")
        f.write(f"# Soma: the root (row 1) and {len(merged)} rows within its radius of it, merged into row 1; rows "
                f"renumbered depth first. Soma area used: {area:.0f} um2, a sphere of the root's radius {rows[0][5]:.4f} um.\n")
        f.write(header[-1] + "\n")
        for n, t, x, y, z, r, p in rows:
            f.write(" ".join([str(n), str(t), *(f"{v:.4f}" for v in (x, y, z, r)), str(p)]) + "\n")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", required=True, help="cell class label, e.g. 'GAC Aii'")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    cells = class_cells(args.label)
    if cells.empty:
        parser.error(f"no cell is labelled {args.label!r}; labels must match exactly, including case and spaces")
    ipl = load_ipl()
    rows = []
    for n, cell in enumerate(cells.index, start=1):
        try:
            rows.append(measure(cell, ipl))
        except ValueError as error:
            print(f"  {n}/{len(cells)} cell {cell}: left out: {error}", flush=True)
            continue
        print(f"  {n}/{len(cells)} cell {cell}: {rows[-1]['Cable_um']:.0f} um of cable", flush=True)
    table = pd.DataFrame(rows).set_index("Cell")
    table = table.join(tracing_extent(table.index.tolist())[["OffEdge"]]).join(cells[["Done"]])
    table = rank(table)
    args.out.mkdir(parents=True, exist_ok=True)
    name = f"rc1_{label_stem(args.label)}_model_candidates.csv"
    table.to_csv(args.out / name)
    with pd.option_context("display.width", 240, "display.max_columns", 30, "display.max_rows", 400):
        print(f"\nCandidates (limits: cable {MIN_CABLE_SHARE:g} x the class median, LeftOut {MAX_LEFT_OUT:g} %, "
              f"Unsized {MAX_UNSIZED:g} %, OffEdge {MAX_OFF_EDGE}, Bare {MAX_BARE:g} % beyond {REACH_UM:g} um):")
        print(table.drop(columns=["Passes"]).to_string())
    for cell in table.index[table["Passes"]]:
        neurite_table, owner = neurites(cell, ipl)
        labelled = write_labelled(cell, owner, neurite_table, args.out)
        neurite_table.to_csv(args.out / f"rc1_cell{cell}_neurites.csv", index=False)
        print(f"wrote {write_um(cell, labelled, args.out)}")
    print(f"{int(table['Passes'].sum())} of {len(table)} cells pass; wrote {name} in {args.out}")


if __name__ == "__main__":
    main()
