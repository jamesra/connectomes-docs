"""Compare one RC1 cell with candidate classes: where it stratifies, how big its field is, and who it connects to.

Reads Viking's public, read-only OData service for RC1; no account is needed. For the cell and for every cell of
each candidate class (``--candidate``) it builds the skeleton (as ``cell_skeleton.py`` does), measures

* its **stratification profile** in the inner plexiform layer (IPL), as ``stratification.py`` does: centroid depth,
  10th and 90th percentile depth, and the overlap of the cell's profile with the class's mean profile;
* its **field in the IPL**: the en-face convex hull of the cable between IPL depths 0 and 1, as
  ``morphometrics.py --depth-range 0 1`` does (for a bipolar cell, its axon terminal);

and lists its **partners**: the labels of the cells its linked synapses and gap junctions connect to, as
``partner_classes.py`` does, compared with the partners of each class.

It prints the evidence per class and does not pick a class. A label chosen from this evidence is a hypothesis: see
the how-to page for what to check before using it.

Usage::

    python match_cell.py --cell 7446 --candidate CBb3 --candidate CBb4 --candidate CBb5 --candidate CBb6 --out .

writes ``rc1_cell<ID>_match.csv`` (one row per candidate class) and ``rc1_cell<ID>_match_partners.csv`` (the cell's
partner labels against each class's). Needs ``requests``, ``numpy`` and ``pandas`` and ``compare_cell_class.py``,
``cell_skeleton.py``, ``synapse_density.py``, ``cable_distance.py``, ``ipl_depth.py``, ``morphometrics.py``,
``partner_classes.py`` and ``stratification.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from cable_distance import MIN_BRANCH_UM
from compare_cell_class import class_cells, doubtful, get_all
from ipl_depth import IPL, load_ipl
from morphometrics import measure_cell
from partner_classes import partner_links
from stratification import MIN_IPL_CABLE_UM, cell_profile, overlap
from synapse_density import TRIM_UM, load_skeleton

#: The per-cell measures compared with each class, from ``cell_profile`` and ``measure_cell``.
MEASURES = ["Centroid", "P10", "P90", "IPLField_um"]
#: Partner labels that name no class: no label, or the text NULL (see "Which labels to trust").
NO_CLASS = ("(no label)", "NULL")
#: Partner labels shown: the cell's most-linked ones.
TOP_PARTNERS = 8


# [measure]
def measure(cell: int, ipl: IPL, scale: tuple[float, float]) -> tuple[pd.DataFrame, dict] | None:
    """(stratification profile, one row of measures) for one cell, or None when it has no linked locations."""
    skeleton = load_skeleton(cell, scale, TRIM_UM)
    if not skeleton.edges:
        return None
    profile, row = cell_profile(skeleton, ipl)
    depth = ipl.depth(skeleton.mid_volume)["IPLDepth"].to_numpy()
    in_ipl = (depth >= 0) & (depth <= 1)
    if in_ipl.any():
        shape, _, _ = measure_cell(skeleton, MIN_BRANCH_UM, None, in_ipl)
        row["IPLField_um"] = shape["FieldDiameter_um"]
    return profile, row
# [/measure]


# [compare]
def compare(cell_row: dict, cell_profile_: pd.DataFrame, cells: pd.DataFrame, profiles: pd.DataFrame) -> dict:
    """Where the cell falls among one class's cells, measure by measure, and how much its profile overlaps theirs.

    ``Within`` counts the measures where the cell lies between the class's 10th and 90th percentiles. ``Rank`` is
    the share of the class's cells below the cell (0.5 = the middle of the class).
    """
    out = {"Cells": len(cells)}
    mean_profile = profiles[profiles["Cell"].isin(cells.index)].groupby("Bin")["Share"].mean().dropna()
    mine = cell_profile_.set_index("Bin")["Share"].dropna()
    out["ProfileOverlap"] = overlap(mine, mean_profile) if mine.sum() > 0 else np.nan
    within = 0
    for name in MEASURES:
        values = cells[name].dropna()
        x = cell_row.get(name, np.nan)
        low, mid, high = values.quantile([0.1, 0.5, 0.9])
        out[f"{name} class"] = f"{mid:.2f} ({low:.2f}-{high:.2f})"
        out[f"{name} rank"] = round(float((values < x).mean()), 2) if np.isfinite(x) else np.nan
        within += int(low <= x <= high)
    out["Within"] = f"{within}/{len(MEASURES)}"
    return out
# [/compare]


# [partners]
def partner_table(cell: int, candidates: list[str]) -> pd.DataFrame:
    """The cell's linked partner labels (per contact type and direction) and the share each class gives them.

    Shares are of all links to a partner with a firm label (not ``NO_CLASS``, not doubtful) on another cell, so a
    cell and a class with many more links compare fairly.
    """
    def shares(links: pd.DataFrame) -> pd.Series:
        unlabelled = links["PartnerLabel"].isin(NO_CLASS) | links["PartnerLabel"].map(doubtful)
        labelled = links[~unlabelled & ~links["SameCell"]]
        return labelled.groupby(["Contact", "Direction", "PartnerLabel"]).size() / max(len(labelled), 1)

    own, _ = partner_links(cells=[cell])
    table = pd.DataFrame({f"cell {cell}": shares(own)}) if len(own) else pd.DataFrame({f"cell {cell}": []})
    for label in candidates:
        links, _ = partner_links(label)
        table[label] = shares(links).reindex(table.index)
    return table.fillna(0).sort_values(f"cell {cell}", ascending=False).round(3)
# [/partners]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cell", type=int, required=True, help="the cell to compare, e.g. 7446")
    parser.add_argument("--candidate", action="append", required=True,
                        help="a candidate class label, e.g. CBb5; repeat for more")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    ipl = load_ipl()
    scale_row = get_all("Scale()")[0]
    scale = (scale_row["X"]["Value"], scale_row["Z"]["Value"])
    measured = measure(args.cell, ipl, scale)
    if measured is None:
        parser.error(f"cell {args.cell} has no linked locations; use the cell's ID")
    own_profile, own = measured
    print(f"cell {args.cell} ({own['Label'] or 'no label'}): {own['IPLCable_um']:.0f} um of cable in the IPL, "
          f"centroid {own.get('Centroid', np.nan):.2f}, field in the IPL {own.get('IPLField_um', np.nan):.0f} um")
    if own["IPLCable_um"] < MIN_IPL_CABLE_UM:
        print(f"  under {MIN_IPL_CABLE_UM:g} um of cable in the IPL: too little to compare its stratification")

    rows = {}
    for label in args.candidate:
        ids = class_cells(label).index.tolist()
        if not ids:
            parser.error(f"no cell is labelled {label!r}; labels must match exactly, including case and spaces")
        cells, profiles = [], []
        for cell in ids:
            result = measure(cell, ipl, scale) if cell != args.cell else None
            if result is not None and result[1]["IPLCable_um"] >= MIN_IPL_CABLE_UM:
                profiles.append(result[0])
                cells.append(result[1])
        print(f"  {label}: {len(cells)} of {len(ids)} cells with {MIN_IPL_CABLE_UM:g} um or more in the IPL",
              flush=True)
        if not cells:
            continue
        rows[label] = compare(own, own_profile, pd.DataFrame(cells).set_index("Cell"), pd.concat(profiles))
    table = pd.DataFrame(rows).T
    table.index.name = "Class"
    partners = partner_table(args.cell, args.candidate)

    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.out / f"rc1_cell{args.cell}"
    table.to_csv(f"{stem}_match.csv")
    partners.to_csv(f"{stem}_match_partners.csv")
    with pd.option_context("display.width", 220, "display.max_columns", 30, "display.max_colwidth", 30):
        print(f"\nCell {args.cell}: " + ", ".join(f"{m} {own.get(m, np.nan):.2f}" for m in MEASURES))
        print("Each class: median (10th-90th percentile) of its cells, and the cell's rank among them:")
        print(table.to_string())
        print("\nThe cell's most-linked partner labels, as a share of its labelled links, against each class:")
        print(partners.head(TOP_PARTNERS).to_string())
    print(f"wrote {stem.name}_match.csv and {stem.name}_match_partners.csv in {args.out}")


if __name__ == "__main__":
    main()
