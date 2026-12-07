"""Measure gap junctions per µm of traced cable for RC1 cells, with self gap junctions left out.

Reads Viking's public, read-only OData service for RC1; no account is needed. For each cell it builds the skeleton
and places every gap junction on it exactly as ``synapse_density.py`` does, then counts the gap junctions per µm of
cable in three ways: all of them, those linked to a gap junction on another cell (coupling with a known partner),
and, with ``--partner``, those linked to a cell of one class. A gap junction linked to another gap junction on its
own cell (a self gap junction, e.g. a keyhole) is not coupling: it is counted in ``SelfGJ`` and left out of every
other count, as ``gap_junction_network.py`` does. A doubtful label (holding ``?``) is never a partner class.

Usage::

    python gap_junction_density.py --cell 476 --depth-range 0.5 1.2 --partner "GAC Aii" --out .
    python gap_junction_density.py --label CBb6 --depth-range 0.6 1.2 --partner "GAC Aii" --out .

writes ``rc1_<cell or label>_gj_density.csv``: two rows per cell, scope ``all`` (the cell's largest linked piece)
and ``trimmed`` (without the cable next to tips with no end mark), with ``Cable_um``, ``Locations``,
``GapJunctions``, ``Linked``, ``SelfGJ``, the per-µm rates and, with ``--partner``, the links to that class.
``--depth-range`` counts only the cable and gap junctions between two IPL depths. Needs ``requests``, ``numpy`` and
``pandas`` and ``synapse_density.py``, ``cell_skeleton.py``, ``ipl_depth.py``, ``connectivity_matrix.py``,
``partner_classes.py`` and ``compare_cell_class.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import ODATA, class_cells, get_all, label_stem
from connectivity_matrix import GAP, matrix_links
from synapse_density import MAX_GAP_UM, TRIM_UM, load_skeleton, on_skeleton, place_contacts


# [gaps]
def gap_junction_roles(partner: str | None = None) -> pd.DataFrame:
    """Every gap junction on a cell: ``Linked`` (to one on another cell), ``SelfGJ`` (to one on its own cell) and,
    with ``partner``, ``ToPartner`` (linked to a gap junction on a cell labelled exactly ``partner``)."""
    links, children = matrix_links(min_cells=1)  # every label is its own class; a doubtful one is no class
    gaps = children[children["Type"] == GAP][["Cell", "Counted", "SelfLinked"]]
    gaps = gaps.rename(columns={"Counted": "Linked", "SelfLinked": "SelfGJ"})
    gaps["ToPartner"] = False
    if partner:
        coupled = links[links["Kind"] == "gap junction"]
        to_partner = set(coupled.loc[coupled["PostClass"] == partner, "PreChild"]) \
            | set(coupled.loc[coupled["PreClass"] == partner, "PostChild"])
        gaps["ToPartner"] = gaps.index.isin(to_partner)
    return gaps
# [/gaps]


# [rows]
def density_rows(cell: int, roles: pd.DataFrame, scale: tuple[float, float], types: dict[int, str], ipl,
                 depth_range: tuple[float, float] | None, partner: str | None) -> list[dict]:
    """Two rows for one cell (scopes ``all`` and ``trimmed``): cable, and gap junctions on it, per µm."""
    skeleton = load_skeleton(cell, scale, TRIM_UM)
    mine = roles[roles["Cell"] == cell]
    placed = place_contacts(skeleton, scale, types, set(mine.index[mine["Linked"]]))
    placed = placed[placed["Contact"] == GAP].join(mine[["SelfGJ", "ToPartner"]])
    on = placed[on_skeleton(placed, MAX_GAP_UM)] if len(placed) else placed
    region = np.ones(len(skeleton.a), dtype=bool)
    if depth_range:
        depth = ipl.depth(skeleton.mid_volume)["IPLDepth"].to_numpy()
        region = (depth >= depth_range[0]) & (depth < depth_range[1])
    rows = []
    for scope, keep in (("all", region), ("trimmed", region & ~skeleton.near_tip)):
        cable = float(skeleton.length[keep].sum())
        counted = on[keep[on["Segment"].to_numpy()]] if len(on) else on
        own = counted[~counted["SelfGJ"].astype(bool)] if len(counted) else counted
        row = {"Cell": cell, "Label": skeleton.label, "Scope": scope, "Cable_um": round(cable, 1),
               "Locations": skeleton.locations, "UnmarkedTips": skeleton.unmarked_tips,
               "GapJunctions": len(own), "Linked": int(own["Linked"].sum()) if len(own) else 0,
               "SelfGJ": int(counted["SelfGJ"].sum()) if len(counted) else 0,
               "OffSkeleton": int(len(placed) - len(on))}
        if partner:
            row[f"To {partner}"] = int(own["ToPartner"].sum()) if len(own) else 0
        for name in ["GapJunctions", "Linked"] + ([f"To {partner}"] if partner else []):
            row[f"{name} /um"] = round(row[name] / cable, 4) if cable else np.nan
        row["Linked %"] = round(100 * row["Linked"] / row["GapJunctions"]) if row["GapJunctions"] else np.nan
        rows.append(row)
    return rows
# [/rows]


def run(cells: list[int], depth_range: tuple[float, float] | None = None, partner: str | None = None) -> pd.DataFrame:
    """The density table for the cells: two rows per cell."""
    scale_row = get_all("Scale()")[0]
    scale = (scale_row["X"]["Value"], scale_row["Z"]["Value"])
    types = {row["ID"]: row["Name"].strip() for row in get_all("StructureTypes", {"$select": "ID,Name"})}
    ipl = None
    if depth_range:
        from ipl_depth import load_ipl
        ipl = load_ipl()
    print("reading every gap junction and link in RC1 (about half a minute)", flush=True)
    roles = gap_junction_roles(partner)
    rows = []
    for n, cell in enumerate(cells, start=1):
        rows += density_rows(cell, roles, scale, types, ipl, depth_range, partner)
        print(f"  {n}/{len(cells)} cell {cell}: {rows[-2]['Cable_um']:.0f} um of cable, "
              f"{rows[-2]['GapJunctions']} gap junctions", flush=True)
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--cell", type=int, action="append", help="cell ID; repeat for more cells")
    which.add_argument("--label", help='every cell with this class label, e.g. "GAC Aii"')
    parser.add_argument("--depth-range", type=float, nargs=2, metavar=("LOW", "HIGH"),
                        help="count only cable and gap junctions between these IPL depths, e.g. 0.6 1.2")
    parser.add_argument("--partner", help='also count gap junctions linked to cells with this label, e.g. "GAC Aii"')
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    cells = args.cell or class_cells(args.label).index.tolist()
    if not cells:
        parser.error(f"no cell is labelled {args.label!r}; labels must match exactly, including case and spaces")
    name = f"rc1_{label_stem(args.label)}" if args.label else f"rc1_cell{'_'.join(map(str, args.cell))}"
    print(f"{len(cells)} cells from {ODATA}")
    table = run(cells, args.depth_range, args.partner)
    args.out.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.out / f"{name}_gj_density.csv", index=False)
    shown = [c for c in table.columns if c not in ("Label", "UnmarkedTips")]
    with pd.option_context("display.width", 220, "display.max_columns", 30, "display.max_rows", 400):
        print(table[shown].to_string(index=False))
    print(f"wrote {name}_gj_density.csv in {args.out}")


if __name__ == "__main__":
    main()
