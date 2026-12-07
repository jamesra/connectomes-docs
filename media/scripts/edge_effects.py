"""Check for edge effects in RC1: one cell class's partner counts by distance from the volume's lateral edge.

Reads Viking's public, read-only OData service for RC1; no account is needed. RC1 is a column of retina about
250 µm across. A cell near the side of the column can lose part of its arbor, and partners whose somata lie beyond
the edge appear only as unlabelled fragments, or not at all. This script measures, for every cell of one class:

* ``Soma_um``: the distance from its soma (its largest location) to the edge, in the volume's en-face plane;
* ``Closest_um``: the distance from the location of the cell nearest the edge (where its arbor comes closest);
* ``Partners``: different cells its linked synapses and gap junctions reach (only those labelled ``--partner``
  when given);
* the controls that tell an edge effect from uneven tracing: ``Contacts`` (synapses and gap junctions on the
  cell, linked or not), ``Linked %``, ``Partners per linked contact``, the share of partners that are fragments or
  unlabelled, ``Sections`` and ``OffEdge``.

The **edge** is the convex hull of every location annotators marked Off Edge, in volume coordinates (``VolumeX``,
``VolumeY``). Marks where a process leaves through the first or last section lie inside that hull and do not move
it. Distances are positive inside the hull.

Usage::

    python edge_effects.py --label "GAC Aii" --out . --figure
    python edge_effects.py --label "GAC Aii" --partner RodBC --out .

prints the class summary by distance and writes ``rc1_<label>_edge.csv`` (one row per cell) and
``rc1_<label>_edge_bins.csv`` (one row per distance band) and, with ``--figure``, ``rc1_<label>_edge.png``.
OData compares labels without regard to case, so the script keeps only cells whose label is spelled exactly as
given (``CBa`` drops ``Cba``) and says how many it dropped. Needs ``requests``, ``numpy`` and ``pandas``
(``matplotlib`` too for ``--figure``) and ``compare_cell_class.py``, ``partner_classes.py``, ``morphometrics.py``,
``cable_distance.py``, ``synapse_density.py`` and ``cell_skeleton.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import CONTACTS, chunks, class_cells, get_all, tracing_extent
from morphometrics import convex_hull, polygon_area
from partner_classes import partner_links

#: Edges of the distance bands, µm from the edge; the last band is open.
BANDS_UM = (0, 20, 40, 60, 80)
#: Fewest sections a cell must span not to count as a fragment, as in ``convergence.py``.
MIN_SECTIONS = 100
#: A cell whose arbor comes this close to the edge (µm) may be cut by it.
TOUCH_UM = 5.0
#: Linked share (%) at or above which a cell is drawn as well linked in the figure.
WELL_LINKED = 70
#: Partner labels that name no class (see "Which labels to trust").
NO_CLASS = ("(no label)", "NULL")


def nm_per_px() -> float:
    """Volume pixel size in nm (RC1: 2.176)."""
    return float(get_all("Scale()")[0]["X"]["Value"])


# [edge]
def volume_edge(fetch=get_all) -> np.ndarray:
    """The lateral edge of the volume: the convex hull of every Off Edge location, in volume pixels."""
    marks = pd.DataFrame(fetch("Locations", {"$filter": "OffEdge", "$select": "VolumeX,VolumeY"}))
    return convex_hull(marks[["VolumeX", "VolumeY"]].to_numpy(float))


def distance_inside(points: np.ndarray, polygon: np.ndarray) -> np.ndarray:
    """Distance from each point to the polygon's boundary: positive inside a counter-clockwise convex polygon."""
    start, end = polygon, np.roll(polygon, -1, axis=0)
    distance = np.full(len(points), np.inf)
    inside = np.ones(len(points), dtype=bool)
    for a, b in zip(start, end):
        edge = b - a
        t = np.clip(((points - a) @ edge) / (edge @ edge), 0, 1)
        distance = np.minimum(distance, np.linalg.norm(points - (a + t[:, None] * edge), axis=1))
        inside &= edge[0] * (points[:, 1] - a[1]) - edge[1] * (points[:, 0] - a[0]) >= 0
    return np.where(inside, distance, -distance)
# [/edge]


# [cells]
def edge_table(label: str, partner: str | None = None, edge: np.ndarray | None = None) -> pd.DataFrame:
    """One row per cell labelled exactly ``label``: distances from the edge, partner count and its controls."""
    cells = class_cells(label)
    cells = cells[cells["Label"] == label]
    ids = cells.index.tolist()
    if not ids:
        raise ValueError(f"no cell is labelled {label!r}; labels are space-sensitive")
    scale = nm_per_px() / 1000
    edge = volume_edge() if edge is None else edge
    locations = []
    for chunk in chunks(ids):
        locations += get_all("Locations", {"$filter": f"ParentID in ({chunk})",
                                           "$select": "ParentID,VolumeX,VolumeY,Radius"})
    locations = pd.DataFrame(locations, columns=["ParentID", "VolumeX", "VolumeY", "Radius"])
    locations["Edge_um"] = distance_inside(locations[["VolumeX", "VolumeY"]].to_numpy(float), edge) * scale
    soma = locations.sort_values("Radius").drop_duplicates("ParentID", keep="last").set_index("ParentID")
    table = cells[["Label"]].copy()
    table["Soma_um"] = soma["Edge_um"].round(1)
    table["Closest_um"] = locations.groupby("ParentID")["Edge_um"].min().round(1)
    extent = tracing_extent(ids)
    table["Sections"] = extent["MaxZ"] - extent["MinZ"] + 1
    table["OffEdge"] = extent["OffEdge"]

    links, children = partner_links(cells=ids)
    contacts = children[children["Contact"].isin(CONTACTS)]
    table["Contacts"] = contacts.groupby("ParentID").size()
    table["Linked %"] = (contacts.groupby("ParentID")["Linked"].mean() * 100).round()
    links = links[links["Contact"].isin(CONTACTS) & ~links["SameCell"]].dropna(subset=["PartnerCell"])
    if partner is not None:
        links = links[links["PartnerLabel"] == partner]
    pairs = links.drop_duplicates(["Cell", "PartnerCell"]).copy()
    spans = []
    for chunk in chunks(pairs["PartnerCell"].astype(int)):
        spans += get_all("StructureSpatialCaches", {"$filter": f"ID in ({chunk})", "$select": "ID,MinZ,MaxZ"})
    spans = pd.DataFrame(spans, columns=["ID", "MinZ", "MaxZ"]).set_index("ID")
    pairs["Fragment"] = pairs["PartnerCell"].map(spans["MaxZ"] - spans["MinZ"] + 1).fillna(1) < MIN_SECTIONS
    pairs["Unlabelled"] = pairs["PartnerLabel"].isin(NO_CLASS)
    by_cell = pairs.groupby("Cell")
    table["Partners"] = by_cell.size()
    table["Fragment partners %"] = (by_cell["Fragment"].mean() * 100).round()
    table["Unlabelled partners %"] = (by_cell["Unlabelled"].mean() * 100).round()
    table[["Contacts", "Partners"]] = table[["Contacts", "Partners"]].fillna(0).astype(int)
    linked = table["Contacts"] * table["Linked %"] / 100
    table["Partners per linked contact"] = (table["Partners"] / linked.where(linked > 0)).round(2)
    return table.sort_values("Soma_um")
# [/cells]


# [bands]
def bands(table: pd.DataFrame, min_sections: int = MIN_SECTIONS, edges=BANDS_UM) -> pd.DataFrame:
    """Medians per distance band (by ``Soma_um``) over the whole cells: those spanning ``min_sections`` or more."""
    whole = table[table["Sections"] >= min_sections]
    # The first band takes everything under its upper edge: a soma drawn just outside the hull counts as at the edge.
    cut = pd.cut(whole["Soma_um"], [-np.inf, *edges[1:], np.inf], right=False,
                 labels=[f"under {edges[1]}"] + [f"{a}-{b}" for a, b in zip(edges[1:], edges[2:])]
                 + [f"{edges[-1]}+"])
    grouped = whole.groupby(cut, observed=False)
    out = grouped[["Partners", "Contacts", "Linked %", "Partners per linked contact", "Fragment partners %",
                   "Unlabelled partners %", "Closest_um"]].median()
    out.insert(0, "Cells", grouped.size())
    out["Arbor at edge %"] = (grouped["Closest_um"].apply(lambda d: (d < TOUCH_UM).mean()) * 100).round()
    out.index.name = "Soma_um band"
    return out.round(2)
# [/bands]


def draw(table: pd.DataFrame, title: str, path: Path, min_sections: int = MIN_SECTIONS) -> None:
    """Partners and contacts per whole cell against soma distance from the edge, well linked cells filled."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    whole = table[table["Sections"] >= min_sections]
    well = whole["Linked %"] >= WELL_LINKED
    fig, axes = plt.subplots(2, 1, figsize=(7.5, 7.5), sharex=True)
    for ax, column in zip(axes, ["Partners", "Contacts"]):
        y = whole[column].clip(lower=0.8)
        ax.scatter(whole.loc[~well, "Soma_um"], y[~well], s=30, facecolors="none", edgecolors="#6b6b6b",
                   marker="o", label=f"under {WELL_LINKED} % of contacts linked")
        ax.scatter(whole.loc[well, "Soma_um"], y[well], s=34, color="#c45a00", marker="s",
                   label=f"{WELL_LINKED} % or more linked")
        ax.set_yscale("log")
        ax.set_ylabel(f"{column} per cell (log)")
        for x in BANDS_UM[1:]:
            ax.axvline(x, color="0.85", lw=0.8, zorder=0)
    axes[0].set_title(title, fontsize=11)
    axes[0].legend(loc="upper left", fontsize=9, frameon=False)
    axes[1].set_xlabel("soma distance from the volume's lateral edge (µm)")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", required=True, help='cell class label, exactly as in RC1, e.g. "GAC Aii"')
    parser.add_argument("--partner", help="count only partners with this label, e.g. RodBC")
    parser.add_argument("--min-sections", type=int, default=MIN_SECTIONS,
                        help=f"fewest sections a whole cell spans (default {MIN_SECTIONS})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw partners and contacts by distance")
    args = parser.parse_args()
    edge = volume_edge()
    scale = nm_per_px() / 1000
    print(f"edge: {len(edge)} corners; the area inside is {2 * np.sqrt(polygon_area(edge * scale) / np.pi):.0f} um "
          "across (as a circle of the same area)")
    all_cases = class_cells(args.label)
    try:
        table = edge_table(args.label, args.partner, edge)
    except ValueError as error:
        parser.error(str(error))
    other = sorted(set(all_cases["Label"]) - {args.label})
    if other:
        print(f"left out {len(all_cases) - len(table)} cells labelled {', '.join(map(repr, other))} "
              "(OData matched them without regard to case)")
    summary = bands(table, args.min_sections)
    args.out.mkdir(parents=True, exist_ok=True)
    stem = args.out / f"rc1_{args.label.replace(' ', '_')}_edge"
    table.to_csv(f"{stem}.csv")
    summary.to_csv(f"{stem}_bins.csv")
    counted = f"{args.partner} partners" if args.partner else "partners"
    whole = int((table["Sections"] >= args.min_sections).sum())
    with pd.option_context("display.width", 250, "display.max_columns", 20):
        print(f"{args.label}: {len(table)} cells, {whole} spanning {args.min_sections} sections or more; "
              f"medians of {counted} and controls by soma distance from the edge (um):")
        print(summary.to_string())
    print(f"wrote {stem.name}.csv and {stem.name}_bins.csv in {args.out}")
    if args.figure:
        draw(table, f"{args.label}: {counted} and contacts per cell by distance from the edge", Path(f"{stem}.png"),
             args.min_sections)
        print(f"wrote {stem.name}.png")


if __name__ == "__main__":
    main()
