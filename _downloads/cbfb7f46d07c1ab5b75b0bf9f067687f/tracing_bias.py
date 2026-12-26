"""Show how the choice of cells and of averaging changes a class's synapse density, from a synapse_density.py table.

Reads the per-cell table ``synapse_density.py --label <class> --depth-range ...`` writes
(``rc1_<class>_density.csv``) and prints one class-level density per rule: pooled over cells (total contacts over
total cable) or one value per cell (median), for all cells, for cells with enough cable, and for cells where the
annotators also marked the other contact type (an inclusion rule that does not use the number being measured). With
``--figure`` it draws the per-cell densities with those estimates, and each cell's two contact counts against each
other.

Usage::

    python tracing_bias.py --density rc1_RodBC_density.csv --min-cable 40 --figure

Needs ``pandas`` (``matplotlib`` too for ``--figure``). Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

#: Cells with less counted cable than this (µm) are fragments, left out by the "enough cable" rules.
MIN_CABLE_UM = 40.0
#: Cells with fewer marked contacts of the other type than this are left out by the "other type marked" rule.
MIN_OTHER = 10


# [estimates]
def estimates(cells: pd.DataFrame, measure: str, other: str, min_cable: float, min_other: int) -> pd.DataFrame:
    """One row per rule: cells kept, pooled density (total contacts / total cable) and median per-cell density."""
    rules = {
        "all cells": cells,
        f"cable >= {min_cable:g} um": cells[cells["Cable_um"] >= min_cable],
        f"cable >= {min_cable:g} um and >= {min_other} {other} marked":
            cells[(cells["Cable_um"] >= min_cable) & (cells[other] >= min_other)],
    }
    rows = []
    for rule, kept in rules.items():
        per_cell = kept[measure] / kept["Cable_um"]
        rows.append({"Rule": rule, "Cells": len(kept),
                     "Pooled /um": round(kept[measure].sum() / kept["Cable_um"].sum(), 3),
                     "Median per cell /um": round(per_cell.median(), 3),
                     "IQR per cell /um": f"{per_cell.quantile(0.25):.3f}-{per_cell.quantile(0.75):.3f}"})
    return pd.DataFrame(rows).set_index("Rule")
# [/estimates]


def draw(cells: pd.DataFrame, table: pd.DataFrame, measure: str, other: str, min_cable: float, min_other: int,
         title: str, path: Path) -> None:
    """Left: histogram of per-cell density (cells with enough cable) with the estimates. Right: the two counts."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 12
    import matplotlib.pyplot as plt
    import numpy as np

    kept = cells[cells["Cable_um"] >= min_cable]
    density = kept[measure] / kept["Cable_um"]
    fig, (left, right) = plt.subplots(2, 1, figsize=(7.5, 9), gridspec_kw={"height_ratios": [1, 1.1]})
    left.hist(density, bins=np.arange(0, density.max() + 0.02, 0.02), color="#bbbbbb", edgecolor="#555555")
    lines = [(table.iloc[1]["Pooled /um"], "pooled, all cells with enough cable", "-", "#000000"),
             (table.iloc[1]["Median per cell /um"], "median per cell, same cells", "--", "#0072B2"),
             (table.iloc[2]["Median per cell /um"], f"median per cell, {other.lower()}s marked", ":", "#D55E00")]
    for x, name, style, colour in lines:
        left.axvline(x, linestyle=style, color=colour, linewidth=2, label=f"{name}: {x:.2f}")
    left.set_xlabel(f"{measure.lower()}s per µm of cable, one value per cell")
    left.set_ylabel("cells")
    left.set_title(f"{title}: {len(kept)} cells with ≥ {min_cable:g} µm of cable", fontsize=12, loc="left")
    left.legend(frameon=True, framealpha=0.95, edgecolor="none", fontsize=10, loc="upper right")
    marked = kept[other] >= min_other
    right.scatter(kept.loc[~marked, other], kept.loc[~marked, measure], s=30, marker="o", facecolors="none",
                  edgecolors="#555555", label=f"fewer than {min_other} {other.lower()}s marked")
    right.scatter(kept.loc[marked, other], kept.loc[marked, measure], s=30, marker="s", color="#D55E00",
                  label=f"{min_other} or more marked")
    right.set_xlabel(f"{other.lower()}s marked on the same cable")
    right.set_ylabel(f"{measure.lower()}s")
    right.legend(frameon=False, fontsize=10, loc="lower right")
    for ax in (left, right):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--density", type=Path, required=True, help="rc1_<class>_density.csv from synapse_density.py")
    parser.add_argument("--measure", default="Ribbon Synapse", help="contact type to measure (default Ribbon Synapse)")
    parser.add_argument("--other", default="Postsynapse",
                        help="contact type whose marking is the inclusion check (default Postsynapse)")
    parser.add_argument("--min-cable", type=float, default=MIN_CABLE_UM,
                        help=f"µm of counted cable a cell needs (default {MIN_CABLE_UM:g})")
    parser.add_argument("--min-other", type=int, default=MIN_OTHER,
                        help=f"contacts of --other a cell needs in the last rule (default {MIN_OTHER})")
    parser.add_argument("--figure", action="store_true", help="also draw the figure (needs matplotlib)")
    args = parser.parse_args()
    table = pd.read_csv(args.density)
    cells = table[table["Scope"] == "all"].set_index("Cell")
    result = estimates(cells, args.measure, args.other, args.min_cable, args.min_other)
    with pd.option_context("display.width", 200, "display.max_columns", 10):
        print(f"{args.measure} per um of cable, {args.density.name}:")
        print(result.to_string())
    if args.figure:
        path = args.density.with_name(args.density.stem.replace("_density", "") + "_tracing_bias.png")
        label = str(cells["Label"].iloc[0]) if "Label" in cells and len(cells) else "cells"
        draw(cells, result, args.measure, args.other, args.min_cable, args.min_other, f"RC1 {label}", path)
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
