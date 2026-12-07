"""Label the axon and dendrites of RC1 cells from their synapses, and write the labels into SWC files.

Viking does not record which processes are axon or dendrite; ``cell_skeleton.py`` writes every row as SWC type 0.
This script infers a label for each **neurite** (a process leaving the soma, with everything beyond it) from the
synapses an annotator placed on it, and writes the inference into a copy of the cell's SWC:

* a neurite with at least ``MIN_CONTACTS`` ribbon synapses is **axon** (SWC type 2): in the inner retina only
  bipolar cell axon terminals make ribbon synapses;
* else a neurite with at least ``MIN_CONTACTS`` inputs (Postsynapse) and outputs (Conventional, BC Conventional
  Synapse) fewer than ``MIN_CONTACTS`` and at most ``STRAY_SHARE`` of its synapses is **dendrite** (type 3);
* else a neurite with at least ``MIN_CONTACTS`` outputs and inputs at most ``STRAY_SHARE`` of its synapses is
  **axon** (type 2);
* every other neurite stays **undefined** (type 0): too few synapses, or both inputs and outputs (as on amacrine
  cell processes, which are both).

The soma is the locations within the root's radius of the root, as in ``cable_distance.py``; the root keeps type 1.
A cell whose root lies inside the IPL is not labelled: a soma never lies there, so its soma was not traced and its
neurites cannot be told apart. Contacts count only when they sit on the skeleton (``synapse_density.py``).

Usage::

    python label_neurites.py --label CBb6 --out .
    python label_neurites.py --cell 4890 --out .

writes, per cell labelled, ``rc1_cell<ID>.swc`` and ``rc1_cell<ID>_nodes.csv`` (as ``cell_skeleton.py`` does) and
``rc1_cell<ID>_labelled.swc`` (the same rows, nanometres, with the inferred types), and for the run
``rc1_<label or cells>_neurites.csv`` (one row per neurite: its synapses, depth, label and the reason). Needs
``requests``, ``numpy`` and ``pandas`` and ``cable_distance.py``, ``synapse_density.py``, ``cell_skeleton.py``,
``compare_cell_class.py`` and ``ipl_depth.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd

from cable_distance import run as walk_cell
from cell_skeleton import SWC_SOMA, SWC_UNDEFINED, cell_skeleton
from compare_cell_class import class_cells, label_stem
from ipl_depth import IPL, load_ipl

#: SWC types written (the SWC specification's numbers).
SWC_AXON, SWC_DENDRITE = 2, 3
#: Synapses a neurite needs before it gets a label.
MIN_CONTACTS = 3
#: Share of a neurite's synapses that may be of the other direction and still allow a label (annotation slips).
STRAY_SHARE = 0.1
#: Contact types by direction; gap junctions conduct both ways and do not count.
RIBBON = ["Ribbon Synapse"]
OUTPUTS = ["Ribbon Synapse", "Conventional", "BC Conventional Synapse"]
INPUTS = ["Postsynapse"]


# [rule]
def label(ribbons: int, outputs: int, inputs: int) -> tuple[int, str]:
    """(SWC type, reason) for one neurite from its synapse counts."""
    total = outputs + inputs
    if ribbons >= MIN_CONTACTS:
        return SWC_AXON, f"{ribbons} ribbon synapses: bipolar cell axon terminal"
    if inputs >= MIN_CONTACTS and outputs < MIN_CONTACTS and outputs <= STRAY_SHARE * total:
        return SWC_DENDRITE, f"{inputs} inputs, {outputs} outputs"
    if outputs >= MIN_CONTACTS and inputs <= STRAY_SHARE * total:
        return SWC_AXON, f"{outputs} outputs, {inputs} inputs"
    if total < MIN_CONTACTS:
        return SWC_UNDEFINED, f"too few synapses ({total})"
    return SWC_UNDEFINED, f"both directions: {outputs} outputs, {inputs} inputs"
# [/rule]


# [neurites]
def neurites(cell: int, ipl: IPL) -> tuple[pd.DataFrame, dict[int, int]]:
    """(one row per neurite, the neurite of every location) for one cell; raises ValueError when there is no soma.

    A neurite is named by its first location outside the soma. Soma locations map to 0.
    """
    skeleton, nodes, contacts = walk_cell(cell)
    root = int(nodes.index[0])
    segment_depth = ipl.depth(skeleton.mid_volume)["IPLDepth"].to_numpy()
    root_segments = [i for i, edge in enumerate(skeleton.edges) if root in edge]
    root_depth = float(np.median(segment_depth[root_segments]))
    if 0 <= root_depth <= 1:
        raise ValueError(f"root location {root} is inside the IPL (depth {root_depth:.2f}), so it is not in a soma")

    neighbours: dict[int, list[int]] = {}
    for a, b in skeleton.edges:
        neighbours.setdefault(a, []).append(b)
        neighbours.setdefault(b, []).append(a)
    soma = nodes["Soma"]
    owner, queue = {root: 0}, deque([root])
    while queue:
        up = queue.popleft()
        for loc in sorted(neighbours[up]):
            if loc not in owner:
                owner[loc] = 0 if soma[loc] and owner[up] == 0 else (owner[up] or loc)
                queue.append(loc)
    segment_owner = np.array([owner[a] or owner[b] for a, b in skeleton.edges])

    counted = contacts[contacts["Counted"]]
    contact_owner = segment_owner[counted["Segment"].to_numpy()]
    rows = []
    for neurite in sorted(set(segment_owner) - {0}):
        mine = segment_owner == neurite
        kinds = counted["Contact"][contact_owner == neurite]
        ribbons, outputs, inputs = (int(kinds.isin(t).sum()) for t in (RIBBON, OUTPUTS, INPUTS))
        swc_type, reason = label(ribbons, outputs, inputs)
        rows.append({"Cell": cell, "Label": skeleton.label, "Neurite": neurite,
                     "Cable_um": round(float(skeleton.length[mine].sum()), 1),
                     "MedianDepth": round(float(np.median(segment_depth[mine])), 2),
                     "Ribbons": ribbons, "Outputs": outputs, "Inputs": inputs,
                     "GapJunctions": int((kinds == "Gap Junction").sum()), "SWCType": swc_type, "Reason": reason})
    table = pd.DataFrame(rows)
    table.attrs["root"], table.attrs["root_depth"] = root, root_depth
    return table, owner
# [/neurites]


def write_labelled(cell: int, owner: dict[int, int], table: pd.DataFrame, out: Path) -> Path:
    """Write ``rc1_cell<ID>.swc`` with ``cell_skeleton.py``, then a copy with every row's inferred type."""
    swc = cell_skeleton(cell, out)
    nodes = pd.read_csv(out / f"rc1_cell{cell}_nodes.csv")
    swc_type = dict(zip(table["Neurite"], table["SWCType"]))
    types = [SWC_SOMA if parent == -1 else swc_type.get(owner.get(loc, 0), SWC_UNDEFINED)
             for loc, parent in zip(nodes["LocationID"], pd.read_csv(swc, sep=" ", comment="#", header=None)[6])]
    header = [line for line in swc.read_text().splitlines(keepends=True)
              if line.startswith("#") and not line.startswith(f"# Type {SWC_SOMA} marks the root")]
    body = [line.split(" ") for line in swc.read_text().splitlines() if line and not line.startswith("#")]
    path = out / f"rc1_cell{cell}_labelled.swc"
    with path.open("w", newline="\n") as f:
        f.writelines(header[:-1])
        f.write(f"# Type {SWC_SOMA} marks the root, the widest location (in the soma). Types {SWC_AXON} (axon) and "
                f"{SWC_DENDRITE} (dendrite) are INFERRED from the synapses on each neurite by label_neurites.py; "
                f"Viking does not record them. Type {SWC_UNDEFINED}: the rest of the soma, and neurites with no "
                "label inferred. The reasons are in the run's _neurites.csv.\n")
        f.write(header[-1])
        f.writelines(" ".join([n, str(t), *rest]) + "\n" for (n, _, *rest), t in zip(body, types))
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--cell", type=int, action="append", help="cell ID; repeat for more cells")
    which.add_argument("--label", help="every cell with this class label, e.g. CBb6")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    cells = args.cell or class_cells(args.label).index.tolist()
    if not cells:
        parser.error(f"no cell is labelled {args.label!r}; labels must match exactly, including case and spaces")
    args.out.mkdir(parents=True, exist_ok=True)
    ipl = load_ipl()
    tables, skipped = [], {}
    for n, cell in enumerate(cells, start=1):
        try:
            table, owner = neurites(cell, ipl)
        except ValueError as error:
            skipped[cell] = str(error)
            print(f"  {n}/{len(cells)} cell {cell}: not labelled: {error}", flush=True)
            continue
        write_labelled(cell, owner, table, args.out)
        tables.append(table)
    name = f"rc1_{label_stem(args.label)}" if args.label else f"rc1_cell{'_'.join(map(str, args.cell))}"
    result = pd.concat(tables, ignore_index=True) if tables else pd.DataFrame()
    result.to_csv(args.out / f"{name}_neurites.csv", index=False)
    with pd.option_context("display.width", 220, "display.max_columns", 20, "display.max_rows", 400,
                           "display.max_colwidth", 60):
        if len(result):
            print("\nNeurites (SWCType 2 = axon, 3 = dendrite, 0 = no label; an inference from the synapses):")
            print(result.drop(columns="Label").to_string(index=False))
    print(f"\n{len(tables)} cells labelled, {len(skipped)} not; wrote {name}_neurites.csv in {args.out}")


if __name__ == "__main__":
    main()
