"""Check that one RC1 cell class is complete enough for population statistics, in one table and one checklist.

Reads Viking's public, read-only OData service for RC1; no account is needed. Population statistics (density,
regularity, soma size, partner counts per cell) assume the cells you have are all the cells of the class in the
region, each whole in the part you measure. This script runs the checks the other pages describe, for one class:

1. **Spellings.** Labels that contain the class's name but are not it: other case or spacing (``Cba`` for
   ``CBa``), a doubt (``GAC Aii?``) or a longer name (``CBa2`` under ``CBa``). Only the exact label is checked below.
2. **Cells with no soma.** Cells whose widest circle or outline is under ``--min-soma-um`` radius; among them,
   those further than the median nearest-neighbour distance from every soma, inside the volume, may mark a soma
   nobody traced.
3. **Mosaic gaps.** The share of the volume further than the median nearest-neighbour distance from every soma
   (``mosaic_regularity.py``): large when part of the volume was not searched.
4. **Inner tracing stops.** Sections inside the volume where the tracing of many cells of the class ends (in RC1,
   section 305), from ``z_truncation.py``.
5. **Top and bottom.** Cells whose soma the first or last section cuts, and cells whose tracing reaches either end
   (``z_truncation.py``).
6. **Lateral edge.** Cells whose soma lies within its own radius of the volume's lateral edge, and cells whose arbor
   comes within ``TOUCH_UM`` of it (``edge_effects.py``).

Usage::

    python class_completeness.py --label "GAC Aii" --out . --figure

prints the checklist and writes ``rc1_<label>_completeness.csv`` (one row per cell, a column per check),
``rc1_<label>_spellings.csv`` (every label containing the name, with its cell count) and, with ``--figure``,
``rc1_<label>_completeness.png`` (a map of the class seen en face). Needs ``requests``, ``numpy`` and ``pandas``
(``matplotlib`` too for ``--figure``), and ``mosaic_regularity.py``, ``z_truncation.py``, ``ipl_depth.py``,
``edge_effects.py`` and the scripts it reads (``compare_cell_class.py``, ``partner_classes.py``,
``morphometrics.py``, ``cable_distance.py``, ``synapse_density.py``, ``cell_skeleton.py``) in the same folder.
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import chunks, get_all, label_stem
from edge_effects import TOUCH_UM, distance_inside, nm_per_px, volume_edge
from mosaic_regularity import empty_share, nearest
from z_truncation import AREA_TYPECODES, MIN_SOMA_UM, stops, z_table


# [spellings]
def spellings(label: str) -> pd.DataFrame:
    """Every cell label that contains ``label`` (OData ignores case here too), with its cell count and kind."""
    # Grouped here, not by the server: the database's own grouping ignores case too, and would merge 'Cba' into 'CBa'.
    rows = get_all("Structures", {"$filter": f"TypeID eq 1 and contains(Label,'{label}')", "$select": "ID,Label"})
    table = pd.DataFrame(rows, columns=["ID", "Label"]).groupby("Label", as_index=False).agg(Cells=("ID", "size"))

    def kind(text: str) -> str:
        if text.rstrip() == label:  # class_cells keeps a trailing space ('CBb3n ' is CBb3n)
            return "exact"
        if text.strip().casefold() == label.casefold():
            return "other case or spacing"
        if text.strip().rstrip("?").strip().casefold() == label.casefold():
            return "doubtful (?)"
        return "longer label"
    table["Kind"] = table["Label"].map(kind)
    return table.sort_values(["Kind", "Cells"], ascending=[True, False]).set_index("Label")
# [/spellings]


# [checks]
def completeness(label: str, min_soma_um: float = MIN_SOMA_UM) -> tuple[pd.DataFrame, dict]:
    """One row per cell labelled exactly ``label`` with a column per check, and the class-wide numbers."""
    table = z_table(label)
    ids = table.index.tolist()
    um = nm_per_px() / 1000
    rows = []
    for chunk in chunks(ids):
        rows += get_all("Locations", {"$filter": f"ParentID in ({chunk})",
                                      "$select": "ParentID,VolumeX,VolumeY,Radius,TypeCode"})
    rows = pd.DataFrame(rows, columns=["ParentID", "VolumeX", "VolumeY", "Radius", "TypeCode"])
    edge = volume_edge() * um
    rows["Edge_um"] = distance_inside(rows[["VolumeX", "VolumeY"]].to_numpy(float) * um, edge)
    # Place each cell at its soma, the widest circle or outline (as z_table measures it); a cell with none at its
    # widest location of any kind. A line's Radius is half its length, not a cross-section.
    anywhere = rows.sort_values("Radius").drop_duplicates("ParentID", keep="last").set_index("ParentID")
    areas = rows[rows["TypeCode"].isin(AREA_TYPECODES)]
    widest = areas.sort_values("Radius").drop_duplicates("ParentID", keep="last").set_index("ParentID")
    widest = widest.reindex(anywhere.index).combine_first(anywhere)
    table["X_um"] = (widest["VolumeX"] * um).round(1)
    table["Y_um"] = (widest["VolumeY"] * um).round(1)
    table["SomaEdge_um"] = widest["Edge_um"].round(1)
    table["Closest_um"] = rows.groupby("ParentID")["Edge_um"].min().round(1)

    table["HasSoma"] = table["Soma_um"] >= min_soma_um
    soma = table[table["HasSoma"]]
    points = soma[["X_um", "Y_um"]].to_numpy(float)
    nnd = float(np.median(nearest(points)[0])) if len(points) > 1 else float("nan")
    others = table.loc[~table["HasSoma"], ["X_um", "Y_um"]].to_numpy(float)
    if len(points) and len(others):
        far = np.linalg.norm(others[:, None, :] - points[None, :, :], axis=2).min(axis=1)
        table.loc[~table["HasSoma"], "NearestSoma_um"] = far.round(1)
    table["PossibleMissedSoma"] = (~table["HasSoma"] & (table.get("NearestSoma_um", np.nan) > nnd)
                                   & (table["SomaEdge_um"] > 0))
    inner = stops(table)
    table["StopsInside"] = table["MaxZ"].isin(inner) | table["MinZ"].isin(inner)
    table["SomaAtLateralEdge"] = table["HasSoma"] & (table["SomaEdge_um"] < table["Soma_um"])
    table["ArborAtLateralEdge"] = table["Closest_um"] < TOUCH_UM
    table["PassesAll"] = (table["HasSoma"] & ~table["SomaCut"] & ~table["SomaAtLateralEdge"] & ~table["ReachesFirst"]
                      & ~table["ReachesLast"] & ~table["StopsInside"] & ~table["ArborAtLateralEdge"])
    numbers = {"edge": edge, "median_nnd_um": nnd, "stops": inner,
               "empty_share": empty_share(points, edge, nnd) if len(points) > 2 else float("nan")}
    return table, numbers
# [/checks]


# [checklist]
def checklist(label: str, table: pd.DataFrame, numbers: dict, names: pd.DataFrame) -> str:
    """The printed checklist: one line per check, with the counts it rests on."""
    soma = table[table["HasSoma"]]
    variants = names[names["Kind"] != "exact"]
    other = variants[variants["Kind"] != "longer label"]
    lines = [f"{label}: {len(table)} cells labelled exactly {label!r}, {len(soma)} traced to a soma",
             f"1. spellings: {int(other['Cells'].sum())} cells under other case, spacing or '?' "
             f"({', '.join(repr(t) for t in other.index) or 'none'}); {len(variants) - len(other)} longer labels "
             "contain the name (see the spellings CSV)",
             f"2. no soma: {int((~table['HasSoma']).sum())} cells; {int(table['PossibleMissedSoma'].sum())} of them "
             f"inside the volume and further than {numbers['median_nnd_um']:.1f} um (the median nearest-neighbour "
             "distance) from every soma: open them in Viking",
             f"3. mosaic gaps: {numbers['empty_share']:.0f} % of the volume is further than "
             f"{numbers['median_nnd_um']:.1f} um from every soma (a few per cent: found everywhere; tens of per "
             "cent: part of the volume was not searched)",
             f"4. inner stops: tracing of many cells ends on section(s) {numbers['stops'] or 'none'}; "
             f"{int(table['StopsInside'].sum())} cells start or stop there",
             f"5. top and bottom: somata cut by the first or last section: {int(soma['SomaCut'].sum())}; "
             f"{int(table['ReachesFirst'].sum())} cells reach the first section, {int(table['ReachesLast'].sum())} "
             "the last",
             f"6. lateral edge: somata cut by it: {int(table['SomaAtLateralEdge'].sum())}; "
             f"{int(table['ArborAtLateralEdge'].sum())} cells come within {TOUCH_UM:g} um of it",
             f"cells passing every check: {int(table['PassesAll'].sum())} of {len(table)} (most measures need only "
             "some of the checks; see the page)"]
    return "\n".join(lines)
# [/checklist]


def draw(label: str, table: pd.DataFrame, numbers: dict, path: Path) -> None:
    """The class seen en face: somata by status, cells with no soma, and the volume's lateral edge."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7.5, 7.8))
    edge = numbers["edge"]
    ring = np.vstack([edge, edge[:1]])
    ax.plot(ring[:, 0], ring[:, 1], color="0.4", lw=1, ls="--", label="lateral edge (Off Edge marks)")
    soma = table[table["HasSoma"]]
    styles = [("passes every check", soma["PassesAll"], dict(color="#2f6f4f", marker="o", s=40)),
              ("soma cut by the top or bottom", soma["SomaCut"], dict(color="#c45a00", marker="s", s=40)),
              ("soma whole; tracing reaches an end, a stop or the edge",
               ~soma["PassesAll"] & ~soma["SomaCut"], dict(facecolors="none", edgecolors="#2f6f4f", marker="o", s=40))]
    for name, rows, style in styles:
        ax.scatter(soma.loc[rows, "X_um"], soma.loc[rows, "Y_um"], label=f"{name} ({int(rows.sum())})", **style)
    none = table[~table["HasSoma"]]
    missed = none["PossibleMissedSoma"]
    ax.scatter(none.loc[~missed, "X_um"], none.loc[~missed, "Y_um"], marker="x", s=14, color="0.55",
               label=f"no soma, near a soma ({int((~missed).sum())})")
    ax.scatter(none.loc[missed, "X_um"], none.loc[missed, "Y_um"], marker="X", s=60, color="#7a3e9d",
               label=f"no soma, far from every soma ({int(missed.sum())})")
    ax.set_aspect("equal")
    ax.invert_yaxis()
    ax.set_xlabel("VolumeX (µm)")
    ax.set_ylabel("VolumeY (µm)")
    ax.set_title(f"{label}: cells seen en face, by completeness check", fontsize=11)
    ax.legend(fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=2)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", required=True, help='cell class label, exactly as in RC1, e.g. "GAC Aii"')
    parser.add_argument("--min-soma-um", type=float, default=MIN_SOMA_UM,
                        help=f"smallest widest radius (µm) that counts as a soma (default {MIN_SOMA_UM})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the class seen en face")
    args = parser.parse_args()
    try:
        table, numbers = completeness(args.label, args.min_soma_um)
    except ValueError as error:
        parser.error(str(error))
    names = spellings(args.label)
    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.out / f"rc1_{label_stem(args.label)}"
    table.to_csv(f"{stem}_completeness.csv")
    names.to_csv(f"{stem}_spellings.csv")
    print(checklist(args.label, table, numbers, names))
    print(f"wrote {stem.name}_completeness.csv and {stem.name}_spellings.csv in {args.out}")
    if args.figure:
        draw(args.label, table, numbers, Path(f"{stem}_completeness.png"))
        print(f"wrote {stem.name}_completeness.png")


if __name__ == "__main__":
    main()
