"""Check how the top and bottom of RC1 (its first and last sections) cut the cells of one class.

Reads Viking's public, read-only OData service for RC1; no account is needed. RC1's sections run parallel to the
retinal layers, so its first and last sections cut the retina across its depth: the first through the inner nuclear
layer (INL), the last through the ganglion cell layer (GCL). A cell that reaches either end may have lost its soma's
far half, its dendrites in the outer retina, or its axon, and every per-cell measure of it is then a lower bound.

For every cell of the class, one row:

* ``MinZ``, ``MaxZ``, ``Sections``: the first and last section it was traced on, and how many it spans;
* ``ToFirst_um``, ``ToLast_um``: how far (along Z, µm) its first and last locations lie from the volume's ends;
  ``ReachesFirst``, ``ReachesLast``: under one section;
* ``SomaZ``, ``Soma_um``: the section and radius of its widest circle or outline (its soma, for a cell traced to
  it; lines and points are not counted, as their ``Radius`` is not a cross-section), and
  ``SomaToEnd_um``, how far that location lies from the nearer end. ``SomaCut``: the end is nearer than the soma's
  radius, so part of the soma lies beyond it. ``SomaOnEnd``: the widest circle is on an end section itself, so the
  soma's true widest section may lie beyond the volume and the radius is a lower bound;
* ``FirstIPLDepth``, ``LastIPLDepth``: the IPL depth (0 at the INL, 1 at the GCL) of the volume's first and last
  sections under the soma, from ``ipl_depth.py``. ``IPL in volume %``: the share of the IPL's depth inside the
  volume there. ``TracedFromIPLDepth``, ``TracedToIPLDepth``: the IPL depth of the cell's first and last section
  under its soma, the strata its tracing spans;
* ``Locations`` and ``Contacts`` (synapses and gap junctions): how much of it was annotated.

Usage::

    python z_truncation.py --label RodBC --out . --figure

prints the medians by group of the cells traced to a soma (inside the volume, soma cut by an end, reaching the first
or the last section, and stopping on an inner section where the tracing of many cells of the class stops) and writes
``rc1_<label>_z.csv`` (one row per cell) and, with ``--figure``, ``rc1_<label>_z.png``. OData compares labels
without regard to case, so only cells whose label is spelled exactly as given are kept. Needs ``requests``,
``numpy`` and ``pandas`` (``matplotlib`` too for ``--figure``) and ``compare_cell_class.py`` and ``ipl_depth.py`` in
the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from xml.etree import ElementTree

import numpy as np
import pandas as pd
import requests

from compare_cell_class import CONTACTS, chunks, class_cells, contact_counts, get_all, label_stem, tracing_extent
from ipl_depth import load_ipl

#: RC1's volume description: its sections and what was imaged on each.
VIKINGXML = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
#: A cell's first or last location this close to the volume's end (in sections) reaches it.
REACH_SECTIONS = 1
#: Share of a class's cells whose tracing must end on one inner section for it to be reported as a stop.
STOP_SHARE = 0.1
#: Smallest radius (µm) of a cell's widest circle or outline for it to count as a soma.
MIN_SOMA_UM = 2.0
#: Location shapes that have an area: circle (1), polygon (4) and smoothed outline (6). Only these can be a soma's
#: cross-section; for a line or ring (3, 5, 7) the stored Radius is half the line's length.
AREA_TYPECODES = (1, 4, 6)


# [ends]
def volume_ends() -> tuple[int, int, float]:
    """The first and last electron-microscopy section, and the section thickness in µm.

    Read from the volume's VikingXML: a section with a ``TEM`` tileset was imaged by electron microscopy. RC1's
    section 0 holds only light-microscopy (CMP) channels, so the electron micrographs start at section 1.
    """
    reply = requests.get(VIKINGXML, timeout=120)
    reply.raise_for_status()
    numbers = [int(section.get("Number")) for section in ElementTree.fromstring(reply.content).iter("Section")
               if any((tileset.get("name") or "").startswith("TEM") for tileset in section.iter("Tileset"))]
    thickness = float(get_all("Scale()")[0]["Z"]["Value"]) / 1000
    return min(numbers), max(numbers), thickness
# [/ends]


# [cells]
def z_table(label: str) -> pd.DataFrame:
    """One row per cell labelled exactly ``label``: how near each end of the volume it reaches, and its soma."""
    cells = class_cells(label)
    cells = cells[cells["Label"] == label]  # OData's "eq" ignores case; keep the exact label only
    ids = cells.index.tolist()
    if not ids:
        raise ValueError(f"no cell is labelled {label!r}; labels are case- and space-sensitive")
    first, last, dz = volume_ends()
    scale = get_all("Scale()")[0]
    um = float(scale["X"]["Value"]) / 1000
    table = cells[["Label"]].join(tracing_extent(ids)[["MinZ", "MaxZ", "Locations"]])
    table["Sections"] = table["MaxZ"] - table["MinZ"] + 1
    table["ToFirst_um"] = ((table["MinZ"] - first) * dz).round(2)
    table["ToLast_um"] = ((last - table["MaxZ"]) * dz).round(2)
    table["ReachesFirst"] = table["MinZ"] - first < REACH_SECTIONS
    table["ReachesLast"] = last - table["MaxZ"] < REACH_SECTIONS

    rows = []
    for chunk in chunks(ids):
        rows += get_all("Locations", {"$filter": f"ParentID in ({chunk})",
                                      "$select": "ParentID,VolumeX,VolumeY,Z,Radius,TypeCode"})
    rows = pd.DataFrame(rows, columns=["ParentID", "VolumeX", "VolumeY", "Z", "Radius", "TypeCode"])
    # The soma is the widest shape with an area (circle or outline). A line's or ring's Radius is half its length
    # (Location.sql), not a cross-section. A cell with no such shape is placed at its widest location of any kind.
    widest = rows.sort_values("Radius").drop_duplicates("ParentID", keep="last").set_index("ParentID")
    areas = rows[rows["TypeCode"].isin(AREA_TYPECODES)]
    soma = areas.sort_values("Radius").drop_duplicates("ParentID", keep="last").set_index("ParentID")
    soma = soma.reindex(widest.index).fillna({"Radius": 0}).combine_first(widest)
    table["SomaZ"] = soma["Z"]
    table["Soma_um"] = (soma["Radius"] * um).round(2)
    table["SomaToEnd_um"] = (np.minimum(soma["Z"] - first, last - soma["Z"]) * dz).round(2)
    table["SomaCut"] = (table["Soma_um"] >= MIN_SOMA_UM) & (table["SomaToEnd_um"] < table["Soma_um"])
    table["SomaOnEnd"] = (table["Soma_um"] >= MIN_SOMA_UM) & (table["SomaToEnd_um"] < dz)

    # IPL depth of the volume's first and last sections under each cell's soma (or widest location, with no soma).
    ipl = load_ipl()
    under = pd.DataFrame({"VolumeX": soma["VolumeX"], "VolumeY": soma["VolumeY"]})
    table["FirstIPLDepth"] = ipl.depth(under.assign(Z=first))["IPLDepth"].round(2)
    table["LastIPLDepth"] = ipl.depth(under.assign(Z=last))["IPLDepth"].round(2)
    inside = table["LastIPLDepth"].clip(0, 1) - table["FirstIPLDepth"].clip(0, 1)
    table["IPL in volume %"] = (inside * 100).round()
    table["TracedFromIPLDepth"] = ipl.depth(under.assign(Z=table["MinZ"]))["IPLDepth"].round(2)
    table["TracedToIPLDepth"] = ipl.depth(under.assign(Z=table["MaxZ"]))["IPLDepth"].round(2)

    counts = contact_counts(ids)
    table["Contacts"] = counts[CONTACTS].sum(axis=1)
    return table.sort_index()
# [/cells]


# [groups]
def stops(table: pd.DataFrame, share: float = STOP_SHARE) -> list[int]:
    """Sections inside the volume where the tracing of at least ``share`` of the cells ends or starts."""
    first, last = table["MinZ"].min(), table["MaxZ"].max()
    ends = pd.concat([table.loc[~table["ReachesLast"], "MaxZ"], table.loc[~table["ReachesFirst"], "MinZ"]])
    counts = ends.value_counts()
    return sorted(int(z) for z, n in counts.items() if n >= share * len(table) and first < z < last)


def groups(table: pd.DataFrame) -> pd.DataFrame:
    """Medians per group, over the cells traced to a soma: inside the volume's Z range, or cut by an end."""
    cells = table[table["Soma_um"] >= MIN_SOMA_UM]
    names = {"soma and span inside": ~cells["SomaCut"] & ~cells["ReachesFirst"] & ~cells["ReachesLast"],
             "soma cut by an end": cells["SomaCut"],
             "widest circle on an end section": cells["SomaOnEnd"],
             "reaches the first section": cells["ReachesFirst"],
             "reaches the last section": cells["ReachesLast"]}
    for z in stops(table):
        names[f"tracing stops on section {z}"] = (cells["MaxZ"] == z) | (cells["MinZ"] == z)
    columns = ["Sections", "Locations", "Contacts", "Soma_um", "TracedToIPLDepth", "IPL in volume %"]
    out = pd.DataFrame({name: cells.loc[rows, columns].median() for name, rows in names.items()}).T
    out.insert(0, "Cells", [int(rows.sum()) for rows in names.values()])
    out.index.name = "Cells with a soma"
    return out.round(2)
# [/groups]


def draw(table: pd.DataFrame, label: str, ends: tuple[int, int, float], path: Path) -> None:
    """Soma radius against the soma's distance from the nearer end, and each cell's span of sections."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    first, last, thickness_um = ends
    fig, axes = plt.subplots(2, 1, figsize=(7.5, 8.5))
    ax = axes[0]
    soma = table[table["Soma_um"] >= MIN_SOMA_UM]
    cut = soma["SomaCut"]
    ax.scatter(soma.loc[~cut, "SomaToEnd_um"], soma.loc[~cut, "Soma_um"], s=26, color="#2f6f4f", marker="o",
               label="whole soma inside the volume")
    ax.scatter(soma.loc[cut, "SomaToEnd_um"], soma.loc[cut, "Soma_um"], s=30, color="#c45a00", marker="s",
               label="soma reaches past an end")
    top = float(max(soma["Soma_um"].max(), soma["SomaToEnd_um"].max(), 1)) * 1.05
    ax.plot([0, top], [0, top], color="0.5", lw=1, ls="--", label="distance = radius")
    ax.set_xlim(left=-0.3)
    ax.set_ylim(bottom=0)
    ax.set_xlabel("distance of the soma's widest circle from the nearer end of the volume (µm)")
    ax.set_ylabel("soma radius (µm)")
    ax.set_title(f"{label}: soma radius against distance from the volume's ends", fontsize=11)
    ax.legend(fontsize=8, frameon=False, loc="lower right")

    ax = axes[1]
    order = table.sort_values(["MinZ", "MaxZ"])
    y = np.arange(len(order))
    colours = np.where(order["ReachesFirst"] | order["ReachesLast"], "#c45a00", "#2f6f4f")
    ax.hlines(y, order["MinZ"] * thickness_um, order["MaxZ"] * thickness_um, colors=colours, lw=1.2)
    has_soma = order["Soma_um"] >= MIN_SOMA_UM
    ax.scatter(order.loc[has_soma, "SomaZ"] * thickness_um, y[has_soma.to_numpy()], s=10, color="black",
               zorder=3, label="soma (widest circle)")
    for z in (first, last):
        ax.axvline(z * thickness_um, color="0.5", lw=1, ls="--")
    for z in stops(table):
        ax.axvline(z * thickness_um, color="#7a3e9d", lw=1, ls=":", label=f"tracing stops: section {z}")
    ax.set_xlabel("depth along Z (µm: section number x section thickness; INL at the left, GCL at the right)")
    ax.set_ylabel("cells, sorted by first section")
    ax.set_yticks([])
    ax.set_title("each cell's span of sections (orange: reaches the first or last section)", fontsize=11)
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", required=True, help='cell class label, exactly as in RC1, e.g. "RodBC"')
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw soma radius and spans against the ends")
    args = parser.parse_args()
    first, last, dz = volume_ends()
    print(f"volume: sections {first} to {last}, {dz * 1000:.0f} nm thick, {(last - first + 1) * dz:.1f} um in Z")
    try:
        table = z_table(args.label)
    except ValueError as error:
        parser.error(str(error))
    summary = groups(table)
    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.out / f"rc1_{label_stem(args.label)}_z"
    table.to_csv(f"{stem}.csv")
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        fragments = int((~(table["Soma_um"] >= MIN_SOMA_UM)).sum())
        print(f"{args.label}: {len(table)} cells, {fragments} of them traced without a soma (left out below); "
              "medians by group:")
        print(summary.to_string())
    print(f"wrote {stem.name}.csv in {args.out}")
    if args.figure:
        draw(table, args.label, (first, last, dz), Path(f"{stem}.png"))
        print(f"wrote {stem.name}.png")


if __name__ == "__main__":
    main()
