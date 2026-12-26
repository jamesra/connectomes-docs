"""Measure where in the inner plexiform layer (IPL) each RC1 cell puts its cable: its stratification profile.

Reads Viking's public, read-only OData service for RC1; no account is needed. For each cell it builds the skeleton
the way ``cell_skeleton.py`` does (locations joined by location links, in volume space, the largest linked piece),
gives the middle of every link an IPL depth the way ``ipl_depth.py`` does (0 at the INL/IPL border, 1 at the
IPL/GCL border), and adds up the cable in each depth bin ``STRATUM_BIN`` wide. Then:

* **per cell**: the share of its IPL cable in each bin, the cable-weighted centroid depth, the 10th and 90th
  percentile depths and the peak bin;
* **per class** (``--label``): the mean profile over the cells with at least ``MIN_IPL_CABLE_UM`` µm of cable in the IPL,
  with the quartiles across those cells;
* **shared strata**: for every pair of classes, the overlap of their mean profiles (the sum over bins of the smaller
  share; 0 = no common depth, 1 = the same profile) and the bins where both put at least ``SHARED_SHARE`` of their
  cable.

Usage::

    python stratification.py --label CBb5 --label CBb6 --out . --figure

writes ``rc1_<labels or cells>_strata.csv`` (one row per cell and depth bin), ``rc1_<...>_strata_cells.csv`` (one
row per cell), ``rc1_<...>_strata_classes.csv`` (one row per class and bin) and with ``--figure``
``rc1_<...>_strata.png``. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too for ``--figure``) and
``compare_cell_class.py``, ``cell_skeleton.py``, ``synapse_density.py`` and ``ipl_depth.py`` in the same folder.
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import class_cells, get_all, label_stem
from ipl_depth import IPL, load_ipl
from synapse_density import TRIM_UM, CellSkeleton, load_skeleton

#: Width of a depth bin. The boundary surfaces place a border to about 0.04 of the IPL's thickness on RC1
#: (``ipl_depth.py``'s leave-one-out error), so narrower bins would resolve the fit's error, not the cell.
STRATUM_BIN = 0.05
#: Bins reported: from a little inside the INL to a little inside the GCL.
DEPTH_LIMITS = (-0.2, 1.2)
#: A class profile uses only cells with at least this much cable (µm) in the IPL; fragments give noisy profiles.
MIN_IPL_CABLE_UM = 50.0
#: Cable further than this (µm, in X and Y) from every boundary marker sits where the surfaces are extrapolated.
FAR_FROM_MARKERS_UM = 20.0
#: Two classes share a bin when both put at least this share of their IPL cable in it.
SHARED_SHARE = 0.1


def _bins() -> np.ndarray:
    low, high = DEPTH_LIMITS
    return np.round(np.arange(low, high + STRATUM_BIN / 2, STRATUM_BIN), 3)


def _weighted_quantile(values: np.ndarray, weights: np.ndarray, q: float) -> float:
    order = np.argsort(values)
    cumulative = np.cumsum(weights[order])
    return float(values[order][np.searchsorted(cumulative, q * cumulative[-1])])


# [profile]
def cell_profile(skeleton: CellSkeleton, ipl: IPL) -> tuple[pd.DataFrame, dict]:
    """(cable per depth bin, one row of summary values) for one cell.

    Each link counts at the depth of its midpoint. ``Share`` is the bin's cable as a share of the cell's cable
    inside the IPL (depth 0 to 1), so a cell's IPL bins add up to 1 whatever its size.
    """
    depth = ipl.depth(skeleton.mid_volume)
    d, far = depth["IPLDepth"].to_numpy(), depth["NearestMarker_um"].to_numpy() > FAR_FROM_MARKERS_UM
    length = skeleton.length
    edges = _bins()
    cable, _ = np.histogram(d, bins=edges, weights=length)
    inside = (d >= 0) & (d <= 1)
    ipl_cable = float(length[inside].sum())
    profile = pd.DataFrame({"Cell": skeleton.cell, "Bin": edges[:-1], "Cable_um": cable.round(2)})
    in_ipl = (profile["Bin"] >= 0) & (profile["Bin"] < 1)
    profile["Share"] = np.where(in_ipl, cable / ipl_cable if ipl_cable else np.nan, np.nan).round(4)
    row = {"Cell": skeleton.cell, "Label": skeleton.label, "Cable_um": round(float(length.sum()), 1),
           "IPLCable_um": round(ipl_cable, 1),
           "AboveIPL_um": round(float(length[d < 0].sum()), 1), "BelowIPL_um": round(float(length[d > 1].sum()), 1),
           "FarFromMarkers %": round(100 * float(length[inside & far].sum()) / ipl_cable) if ipl_cable else np.nan}
    if ipl_cable:
        row["Centroid"] = round(float(np.average(d[inside], weights=length[inside])), 3)
        row["P10"] = round(_weighted_quantile(d[inside], length[inside], 0.1), 3)
        row["P90"] = round(_weighted_quantile(d[inside], length[inside], 0.9), 3)
        row["Peak"] = round(float(profile.loc[profile["Share"].idxmax(), "Bin"] + STRATUM_BIN / 2), 3)
    return profile, row
# [/profile]


# [classes]
def class_profiles(profiles: pd.DataFrame, cells: pd.DataFrame, min_cable: float) -> pd.DataFrame:
    """Per class and IPL bin: the mean share over the cells with ``min_cable`` µm in the IPL, and the quartiles.

    Every cell counts once, whatever its size: the unit is the cell, not the micrometre of cable.
    """
    kept = cells[cells["IPLCable_um"] >= min_cable]
    rows = profiles[profiles["Cell"].isin(kept.index) & profiles["Share"].notna()]
    rows = rows.assign(Class=rows["Cell"].map(kept["Class"]))
    grouped = rows.groupby(["Class", "Bin"])["Share"]
    return pd.DataFrame({"Cells": grouped.size(), "Mean": grouped.mean().round(4),
                         "Q25": grouped.quantile(0.25).round(4), "Q75": grouped.quantile(0.75).round(4)}).reset_index()


def overlap(a: pd.Series, b: pd.Series) -> float:
    """Overlap of two profiles (shares per bin, same bins): the sum of the smaller share in each bin, 0 to 1."""
    a, b = a.align(b, fill_value=0.0)
    return round(float(np.minimum(a / a.sum(), b / b.sum()).sum()), 3)


def shared_strata(classes: pd.DataFrame) -> pd.DataFrame:
    """For every pair of classes: the overlap of their mean profiles, and the bins both use."""
    mean = classes.pivot(index="Bin", columns="Class", values="Mean").fillna(0.0)
    rows = []
    names = list(mean.columns)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            both = mean.index[(mean[a] >= SHARED_SHARE) & (mean[b] >= SHARED_SHARE)]
            rows.append({"Class A": a, "Class B": b, "Overlap": overlap(mean[a], mean[b]),
                         "Shared bins": " ".join(f"{x:.2f}-{x + STRATUM_BIN:.2f}" for x in both) or "none"})
    return pd.DataFrame(rows)
# [/classes]


def run(groups: dict[str, list[int]], ipl: IPL | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(per-bin rows, per-cell rows) for every cell of every group; the group name is in ``Class``."""
    ipl = ipl or load_ipl()
    scale_row = get_all("Scale()")[0]
    scale = (scale_row["X"]["Value"], scale_row["Z"]["Value"])
    profiles, rows = [], []
    total = sum(map(len, groups.values()))
    n = 0
    for name, cells in groups.items():
        for cell in cells:
            n += 1
            skeleton = load_skeleton(cell, scale, TRIM_UM)
            if not skeleton.edges:
                print(f"  {n}/{total} cell {cell}: no linked locations, left out", flush=True)
                continue
            profile, row = cell_profile(skeleton, ipl)
            profiles.append(profile)
            rows.append({"Class": name, **row})
            print(f"  {n}/{total} cell {cell} ({name}): {row['IPLCable_um']:.0f} um of cable in the IPL, centroid "
                  f"{row.get('Centroid', float('nan')):.2f}", flush=True)
    return pd.concat(profiles, ignore_index=True), pd.DataFrame(rows).set_index("Cell")


def draw(classes: pd.DataFrame, path: Path) -> None:
    """One panel per class, side by side: IPL depth down the page (INL at the top), share of cable across."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    names = list(dict.fromkeys(classes["Class"]))
    colours = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9", "#D55E00"]
    fig, axes = plt.subplots(1, len(names), figsize=(2.6 * len(names) + 1.2, 5.2), sharey=True, squeeze=False)
    top = classes["Q75"].max() * 1.08
    for ax, name, colour in zip(axes[0], names, colours * 3):
        rows = classes[classes["Class"] == name]
        centre = rows["Bin"] + STRATUM_BIN / 2
        ax.fill_betweenx(centre, rows["Q25"], rows["Q75"], color=colour, alpha=0.25, linewidth=0)
        ax.plot(rows["Mean"], centre, color=colour, linewidth=2.5, marker="o", markersize=4)
        ax.set_title(f"{name}\n({int(rows['Cells'].max())} cells)", fontsize=13)
        ax.set_xlim(0, top)
        ax.set_xlabel("share of IPL cable")
        ax.spines[["top", "right"]].set_visible(False)
        for border in (0, 1):
            ax.axhline(border, color="#555555", linewidth=0.8, linestyle="--")
    axes[0][0].set_ylim(1.05, -0.05)
    axes[0][0].set_ylabel("IPL depth (0 = INL border, 1 = GCL border)")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", action="append", default=[], help="cell class label, e.g. CBb5; repeat for more")
    parser.add_argument("--cell", type=int, action="append", default=[], help="cell ID; repeat for more cells")
    parser.add_argument("--figure", action="store_true", help="also draw the class profiles (needs matplotlib)")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    if not args.label and not args.cell:
        parser.error("give at least one --label or --cell")
    groups = {label: class_cells(label).index.tolist() for label in args.label}
    for label, cells in groups.items():
        if not cells:
            parser.error(f"no cell is labelled {label!r}; labels must match exactly, including case and spaces")
    for cell in args.cell:
        groups[f"cell {cell}"] = [cell]
    profiles, cells = run(groups)
    classes = class_profiles(profiles, cells, MIN_IPL_CABLE_UM)
    name = "rc1_" + "_".join([label_stem(label) for label in args.label] + [f"cell{c}" for c in args.cell])
    args.out.mkdir(parents=True, exist_ok=True)
    profiles.to_csv(args.out / f"{name}_strata.csv", index=False)
    cells.to_csv(args.out / f"{name}_strata_cells.csv")
    classes.to_csv(args.out / f"{name}_strata_classes.csv", index=False)
    shown = ["Class", "IPLCable_um", "Centroid", "P10", "P90", "Peak", "FarFromMarkers %"]
    with pd.option_context("display.width", 200, "display.max_columns", 20, "display.max_rows", 400):
        print("\nPer cell (depth 0 = INL/IPL border, 1 = IPL/GCL border):")
        print(cells[shown].to_string())
        print(f"\nPer class: mean share of IPL cable per bin, cells with {MIN_IPL_CABLE_UM:g} um or more in the IPL:")
        print(classes.pivot(index="Bin", columns="Class", values="Mean").fillna(0).to_string())
        if classes["Class"].nunique() > 1:
            print(f"\nShared strata (bins where both classes put {SHARED_SHARE:.0%} or more of their cable):")
            print(shared_strata(classes).to_string(index=False))
    print(f"wrote {name}_strata.csv, {name}_strata_cells.csv and {name}_strata_classes.csv in {args.out}")
    if args.figure:
        draw(classes, args.out / f"{name}_strata.png")
        print(f"wrote {args.out / (name + '_strata.png')}")


if __name__ == "__main__":
    main()
