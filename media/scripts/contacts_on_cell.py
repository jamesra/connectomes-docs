"""Check that each RC1 cell's synapses and gap junctions lie on the cell: distance from every contact to its parent.

Reads Viking's public, read-only OData service for RC1; no account is needed. A contact (a child structure of a type
in ``CONTACTS``: ribbon, conventional and BC conventional synapses, postsynaptic sites, gap junctions) is drawn on
the membrane of its parent cell, so each of its locations should touch one of the cell's locations. For every
location of every contact the script measures, in 3D with the section thickness from ``Scale()``:

* ``ToCell_um``: distance outside the surface of the nearest location of the cell, or of the nearest point of its
  linked cable between two locations, whichever is closer. About 0 on the membrane.
* ``ToCable_um``: the same, but to the linked cable only (the skeleton of ``cell_skeleton.py``), not to pieces of
  the cell that no location link joins to the rest.

A contact takes the values of its worst location. ``Status`` is ``off the cell`` when ``ToCell_um`` is over
``--max-gap`` µm (default 1): the contact was given the wrong parent, or the cell was not traced where the contact
is. It is ``on an unlinked piece`` when only ``ToCable_um`` is over it: the contact is on the cell, but skeleton
analyses (cable distance, density, SWC) leave it out. Otherwise ``on the cable``.

Usage::

    python contacts_on_cell.py --cell 514 --out .
    python contacts_on_cell.py --label "GAC Aii" --out . --figure

writes ``rc1_<cells or label>_contacts_on_cell.csv`` (one row per contact) and with ``--figure``
``rc1_<...>_contacts_on_cell.png``. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too for
``--figure``) and ``compare_cell_class.py``, ``cell_skeleton.py`` and ``synapse_density.py`` in the same folder.
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from cell_skeleton import volume_radius_px
from compare_cell_class import CONTACTS, chunks, class_cells, get_all, label_stem
from synapse_density import MAX_GAP_UM, CellSkeleton, load_skeleton

STATUSES = ["on the cable", "on an unlinked piece", "off the cell"]


def to_segments(points: np.ndarray, skeleton: CellSkeleton) -> np.ndarray:
    """Distance (µm) from each point to the surface of the nearest segment of the linked cable; inf if it has none."""
    if len(skeleton.a) == 0:
        return np.full(len(points), np.inf)
    ab = skeleton.b - skeleton.a
    t = np.clip(((points[:, None, :] - skeleton.a[None]) * ab[None]).sum(axis=2)
                / np.maximum((ab**2).sum(axis=1), 1e-12), 0, 1)
    distance = np.linalg.norm(points[:, None, :] - (skeleton.a[None] + t[..., None] * ab[None]), axis=2)
    radius = (1 - t) * skeleton.radius_a[None] + t * skeleton.radius_b[None]
    return (distance - radius).min(axis=1)


# [check]
def check_cell(cell: int, scale: tuple[float, float], types: dict[int, str], max_gap: float = MAX_GAP_UM) -> pd.DataFrame:
    """One row per contact of the cell, with the distances of its worst location and its status."""
    xy_nm, z_nm = scale
    skeleton = load_skeleton(cell, scale, trim_um=0)
    cell_locations = get_all(f"Structures({cell})/Locations",
                             {"$select": "ID,Z,TypeCode,VolumeX,VolumeY,Radius,Width,VolumeShape"})
    centres = np.array([[loc["VolumeX"] * xy_nm, loc["VolumeY"] * xy_nm, loc["Z"] * z_nm]
                        for loc in cell_locations]).reshape(-1, 3) / 1000
    radii = np.array([volume_radius_px(loc) * xy_nm / 1000 for loc in cell_locations])
    sections = np.array([loc["Z"] for loc in cell_locations])

    wanted = {type_id for type_id, name in types.items() if name in CONTACTS}
    kids = {row["ID"]: types[row["TypeID"]] for row in get_all(
        "Structures", {"$filter": f"ParentID eq {cell}", "$select": "ID,TypeID"}) if row["TypeID"] in wanted}
    rows = []
    for chunk in chunks(kids):
        rows += get_all("Locations", {"$filter": f"ParentID in ({chunk})", "$select": "ID,ParentID,Z,VolumeX,VolumeY"})
    columns = ["Cell", "Label", "Contact", "Linked", "Locations", "ToCell_um", "ToCable_um", "SectionsToCell",
               "Section", "WorstLocation", "Status"]
    if not rows or not len(centres):
        return pd.DataFrame(columns=["Child", *columns]).set_index("Child")
    where = pd.DataFrame(rows)
    points = np.column_stack([where["VolumeX"] * xy_nm, where["VolumeY"] * xy_nm, where["Z"] * z_nm]) / 1000

    to_location = np.linalg.norm(points[:, None, :] - centres[None], axis=2) - radii[None]
    nearest = to_location.argmin(axis=1)
    where["ToCable_um"] = to_segments(points, skeleton)
    where["ToCell_um"] = np.minimum(to_location[np.arange(len(points)), nearest], where["ToCable_um"])
    where["SectionsToCell"] = (where["Z"] - sections[nearest]).abs().astype(int)

    worst = where.loc[where.groupby("ParentID")["ToCell_um"].idxmax()].set_index("ParentID")
    table = pd.DataFrame({"Cell": cell, "Label": skeleton.label, "Contact": pd.Series(kids)},
                         index=pd.Index(list(kids), name="Child")).loc[worst.index]
    linked = set()
    for link in get_all(f"NetworkLinks(IDs=[{cell}],Hops=0)", {"$select": "SourceID,TargetID"}):
        linked |= {link["SourceID"], link["TargetID"]}
    table["Linked"] = table.index.isin(linked)
    table["Locations"] = where.groupby("ParentID").size()
    table["ToCell_um"] = worst["ToCell_um"].round(2)
    table["ToCable_um"] = where.groupby("ParentID")["ToCable_um"].max().round(2)
    table["SectionsToCell"] = worst["SectionsToCell"]
    table["Section"] = worst["Z"].astype(int)
    table["WorstLocation"] = worst["ID"]
    table["Status"] = np.select([table["ToCell_um"] > max_gap, table["ToCable_um"] > max_gap],
                                [STATUSES[2], STATUSES[1]], STATUSES[0])
    return table[columns]
# [/check]


def run(cells: list[int], max_gap: float = MAX_GAP_UM) -> pd.DataFrame:
    """The contact rows of every cell."""
    scale_row = get_all("Scale()")[0]
    scale = (scale_row["X"]["Value"], scale_row["Z"]["Value"])
    types = {row["ID"]: row["Name"].strip() for row in get_all("StructureTypes", {"$select": "ID,Name"})}
    tables = []
    for n, cell in enumerate(cells, start=1):
        tables.append(check_cell(cell, scale, types, max_gap))
        print(f"  {n}/{len(cells)} cell {cell}: {len(tables[-1])} contacts", flush=True)
    return pd.concat(tables)


def summary(table: pd.DataFrame) -> pd.DataFrame:
    """Contacts of each status per cell."""
    counts = table.groupby(["Cell", "Status"]).size().unstack(fill_value=0).reindex(columns=STATUSES, fill_value=0)
    return counts.assign(Total=counts.sum(axis=1))


def draw(table: pd.DataFrame, max_gap: float, title: str, path: Path) -> None:
    """Histogram of each contact's worst distance outside the cell, with the threshold."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 4.5))
    values = table["ToCell_um"].astype(float).clip(lower=-1)
    top = max(float(values.max()), max_gap * 2)
    bins = np.arange(-1, top + 0.1, 0.1)
    for status, colour in zip(STATUSES, ("#1b4f72", "#7d3c98", "#c45a00")):
        mine = values[table["Status"] == status]
        ax.hist(mine, bins=bins, color=colour, label=f"{status} ({len(mine)})")
    ax.axvline(max_gap, color="0.3", lw=1, ls="--")
    ax.text(max_gap, 0.97, f" --max-gap {max_gap:g} µm", transform=ax.get_xaxis_transform(), va="top", fontsize=8,
            color="0.3")
    ax.set_yscale("log")
    ax.set_xlabel("worst distance of the contact outside the cell (µm, 3D; below 0 is inside, shown from -1)")
    ax.set_ylabel("contacts")
    ax.set_title(title, fontsize=10)
    ax.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cell", type=int, action="append", default=[], help="a cell ID (repeat for more)")
    parser.add_argument("--label", help="every cell with this label instead, e.g. 'GAC Aii'")
    parser.add_argument("--max-gap", type=float, default=MAX_GAP_UM,
                        help=f"µm outside the cell before a contact is flagged (default {MAX_GAP_UM:g})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the distances (needs matplotlib)")
    args = parser.parse_args()
    if not args.cell and not args.label:
        parser.error("give --cell or --label")
    cells = class_cells(args.label).index.tolist() if args.label else args.cell
    name = label_stem(args.label) if args.label else "cell" + "_".join(map(str, args.cell))
    table = run(cells, args.max_gap)
    with pd.option_context("display.width", 200, "display.max_rows", 200):
        print("\nContacts per cell by status:")
        print(summary(table).to_string())
        flagged = table[table["Status"] != STATUSES[0]].sort_values("ToCell_um", ascending=False)
        print(f"\nContacts more than {args.max_gap:g} um from the cell or its linked cable, farthest first:")
        print(flagged.drop(columns="Label").to_string())
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / f"rc1_{name}_contacts_on_cell.csv"
    table.to_csv(path)
    print(f"wrote {path}")
    if args.figure:
        figure = args.out / f"rc1_{name}_contacts_on_cell.png"
        draw(table, args.max_gap, f"RC1 {args.label or name}: contacts by distance from their parent cell", figure)
        print(f"wrote {figure}")


if __name__ == "__main__":
    main()
