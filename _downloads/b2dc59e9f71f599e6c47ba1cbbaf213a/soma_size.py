"""Measure the soma size of every cell of one RC1 class, leaving out somata the volume's ends or edge cut.

Reads Viking's public, read-only OData service for RC1; no account is needed. RC1's sections run parallel to the
retinal layers, so each section cuts a soma en face, the way a soma is seen in a retinal wholemount. On every
section an annotator drew the soma as a circle or an outline; Viking stores each shape's ``Radius``: a circle's
radius, or for an outline the radius of a circle of the same area. The script measures, per cell:

* ``Radius_um``, ``Diameter_um``: the widest cross-section (the largest circle or outline drawn on the cell) and its
  diameter, the en-face soma diameter;
* ``Area_um2``: the area of that cross-section;
* ``SomaZ``, ``Shape``: the section it is on, and whether it is a circle or an outline;
* ``Height_um``: how far along Z the soma's cross-section stays at least half as wide as the widest, a rough
  height of the soma across the retinal layers; ``HeightOpen``: that run reaches the volume's first or last
  section, so the height is a lower bound;
* ``ToEnd_um``: how far the widest cross-section lies from the nearer end of the volume, along Z; ``ToEdge_um``:
  how far its centre lies inside the volume's lateral edge (from ``edge_effects.py``);
* ``Keep`` and ``Reason``: the rule from "Check how truncation at the top and bottom of the volume biases per-cell
  measures". A cell is left out when it was traced without a soma (widest cross-section under ``--min-soma-um``
  radius), when the nearer end of the volume is closer than the soma's radius (part of the soma is above the first
  section or below the last, and its widest section may be there), or when the lateral edge is closer than the
  radius (part of the soma is outside the imaged column).

Usage::

    python soma_size.py --label "GAC Aii" --out . --figure

prints the summary and writes ``rc1_<label>_soma.csv`` (one row per cell, with ``Keep`` and ``Reason``),
``rc1_<label>_soma_kept.csv`` (the kept cells only, ready for ``class_stats.py``) and, with ``--figure``,
``rc1_<label>_soma.png``. OData compares labels without regard to case, so only cells whose label is spelled exactly
as given are kept. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too for ``--figure``), and
``z_truncation.py``, ``ipl_depth.py``, ``edge_effects.py`` and the scripts it reads (``compare_cell_class.py``,
``partner_classes.py``, ``morphometrics.py``, ``cable_distance.py``, ``synapse_density.py``, ``cell_skeleton.py``)
in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import chunks, class_cells, get_all, label_stem
from edge_effects import distance_inside, nm_per_px, volume_edge
from z_truncation import MIN_SOMA_UM, volume_ends

#: Location shapes that have an area: circle (1), polygon (4) and smoothed outline (6). Points, lines and rings
#: drawn with a width (0, 3, 5, 7) are left out: their Radius is not a cross-section.
AREA_SHAPES = {1: "circle", 4: "outline", 6: "outline"}
#: A section counts towards the soma's height while its widest shape is at least this share of the widest radius.
HEIGHT_SHARE = 0.5
#: Sections without a shape that the height run may step over (unannotated or missing sections).
HEIGHT_GAP = 3


# [profile]
def cross_sections(ids: list[int]) -> pd.DataFrame:
    """Per cell and section, the widest shape with an area: its radius (µm), shape and centre (volume pixels)."""
    rows = []
    for chunk in chunks(ids):
        rows += get_all("Locations", {"$filter": f"ParentID in ({chunk}) and TypeCode in (1,4,6)",
                                      "$select": "ParentID,Z,Radius,TypeCode,VolumeX,VolumeY"})
    rows = pd.DataFrame(rows, columns=["ParentID", "Z", "Radius", "TypeCode", "VolumeX", "VolumeY"])
    rows["Radius_um"] = rows["Radius"] * nm_per_px() / 1000
    return rows.sort_values("Radius").drop_duplicates(["ParentID", "Z"], keep="last")


def height_run(profile: pd.DataFrame, soma_z: int, radius_um: float) -> tuple[int, int]:
    """First and last section of the run around ``soma_z`` where the cell stays at least half as wide."""
    wide = set(profile.loc[profile["Radius_um"] >= HEIGHT_SHARE * radius_um, "Z"].astype(int))
    low = high = soma_z
    for step in (-1, 1):
        z, gap = soma_z, 0
        while gap <= HEIGHT_GAP:
            z += step
            if z in wide:
                gap = 0
                low, high = min(low, z), max(high, z)
            else:
                gap += 1
            if z < 0 or z > 10_000:
                break
    return low, high
# [/profile]


# [soma]
def soma_table(label: str, min_soma_um: float = MIN_SOMA_UM) -> pd.DataFrame:
    """One row per cell labelled exactly ``label``: its widest cross-section, height, and whether to keep it."""
    cells = class_cells(label)
    cells = cells[cells["Label"] == label]  # OData's "eq" ignores case; keep the exact label only
    ids = cells.index.tolist()
    if not ids:
        raise ValueError(f"no cell is labelled {label!r}; labels are case- and space-sensitive")
    first, last, dz = volume_ends()
    um = nm_per_px() / 1000
    sections = cross_sections(ids)
    widest = sections.drop_duplicates("ParentID", keep="last").set_index("ParentID")
    table = cells[["Label"]].copy()
    table["Radius_um"] = widest["Radius_um"].round(2)
    table["Diameter_um"] = (2 * widest["Radius_um"]).round(2)
    table["Area_um2"] = (np.pi * widest["Radius_um"] ** 2).round(1)
    table["SomaZ"] = widest["Z"]
    table["Shape"] = widest["TypeCode"].map(AREA_SHAPES)
    edge = volume_edge()
    centres = widest[["VolumeX", "VolumeY"]].to_numpy(float)
    table["ToEdge_um"] = pd.Series(distance_inside(centres, edge) * um, index=widest.index).round(2)
    table["ToEnd_um"] = (np.minimum(widest["Z"] - first, last - widest["Z"]) * dz).round(2)

    heights, open_ = {}, {}
    for cell, profile in sections.groupby("ParentID"):
        if widest.loc[cell, "Radius_um"] < min_soma_um:
            continue
        low, high = height_run(profile, int(widest.loc[cell, "Z"]), float(widest.loc[cell, "Radius_um"]))
        heights[cell] = (high - low + 1) * dz
        open_[cell] = low <= first or high >= last
    table["Height_um"] = pd.Series(heights, dtype=float).round(2)
    table["HeightOpen"] = pd.Series(open_, dtype=object)

    has_soma = table["Radius_um"] >= min_soma_um
    end_cut = has_soma & (table["ToEnd_um"] < table["Radius_um"])
    edge_cut = has_soma & (table["ToEdge_um"] < table["Radius_um"])
    table["Reason"] = np.select([~has_soma, end_cut, edge_cut],
                                ["no soma traced", "soma cut by the first or last section",
                                 "soma cut by the lateral edge"], default="")
    table["Keep"] = table["Reason"] == ""
    return table.sort_index()
# [/soma]


# [summary]
def summary(table: pd.DataFrame) -> pd.DataFrame:
    """Cells per reason, and the median and quartiles of each measure over the kept cells and the cut ones."""
    groups = {"kept": table[table["Keep"]],
              "cut (left out)": table[table["Reason"].str.startswith("soma cut")]}
    rows = {}
    for name, cells in groups.items():
        for column in ("Diameter_um", "Area_um2", "Height_um"):
            values = cells[column].dropna()
            rows[(name, column)] = {"Cells": len(values), "Median": values.median(),
                                    "Q1": values.quantile(0.25), "Q3": values.quantile(0.75)}
    return pd.DataFrame(rows).T.round(2)
# [/summary]


def draw(tables: list[pd.DataFrame], path: Path) -> None:
    """One dot per cell: soma diameter by class, kept cells filled, cut ones hollow."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7.5, 1.6 + 1.3 * len(tables)))
    rng = np.random.default_rng(1)
    for row, table in enumerate(tables):
        label = table["Label"].iloc[0]
        soma = table[table["Reason"] != "no soma traced"]
        jitter = row + rng.uniform(-0.18, 0.18, len(soma))
        kept = soma["Keep"].to_numpy()
        ax.scatter(soma["Diameter_um"][kept], jitter[kept], s=28, color="#2f6f4f", marker="o",
                   label="kept: whole soma" if row == 0 else None)
        ax.scatter(soma["Diameter_um"][~kept], jitter[~kept], s=30, facecolors="none", edgecolors="#c45a00",
                   marker="s", label="left out: soma cut by an end or the edge" if row == 0 else None)
        if kept.any():
            median = float(soma.loc[kept, "Diameter_um"].median())
            ax.plot([median, median], [row - 0.3, row + 0.3], color="black", lw=2)
            ax.annotate(f"median {median:.1f} µm (n = {int(kept.sum())})", (median, row + 0.32), fontsize=8,
                        ha="center", va="bottom")
    ax.set_yticks(range(len(tables)), [table["Label"].iloc[0] for table in tables])
    ax.set_ylim(-0.6, len(tables) - 0.2)
    ax.set_xlabel("soma diameter: widest cross-section drawn on the cell (µm)")
    ax.set_title("RC1 soma diameter per cell (black bar: median of the kept cells)", fontsize=11)
    ax.legend(fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", action="append", required=True,
                        help='cell class label, exactly as in RC1, e.g. "GAC Aii"; repeat for more classes')
    parser.add_argument("--min-soma-um", type=float, default=MIN_SOMA_UM,
                        help=f"smallest widest radius (µm) that counts as a soma (default {MIN_SOMA_UM})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw one dot per cell, by class")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    tables = []
    for label in args.label:
        try:
            table = soma_table(label, args.min_soma_um)
        except ValueError as error:
            parser.error(str(error))
        tables.append(table)
        stem = f"rc1_{label_stem(label)}_soma"
        table.to_csv(args.out / f"{stem}.csv")
        table[table["Keep"]].to_csv(args.out / f"{stem}_kept.csv")
        print(f"{label}: {len(table)} cells; " + ", ".join(
            f"{n} {reason or 'kept'}" for reason, n in table["Reason"].value_counts().items()))
        with pd.option_context("display.width", 200):
            print(summary(table).to_string())
        print(f"wrote {stem}.csv and {stem}_kept.csv in {args.out}")
    if args.figure:
        name = "_".join(label_stem(label) for label in args.label)
        path = args.out / f"rc1_{name}_soma.png"
        draw(tables, path)
        print(f"wrote {path.name}")


if __name__ == "__main__":
    main()
