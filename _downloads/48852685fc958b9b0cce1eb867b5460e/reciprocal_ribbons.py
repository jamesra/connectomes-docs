"""Find reciprocal synapses at bipolar cell ribbons: a ribbon's partner that synapses back onto the same terminal.

Reads Viking's public, read-only OData service for RC1; no account is needed. Release sites and their partner cells
come from ``ribbon_partners.py`` (two presynaptic halves of one cell linked to the same postsynaptic half are one
site; a link to glia or from a cell to itself is not a partner). For every partner cell of a linked site the script
looks for a linked conventional synapse from that partner back onto the same bipolar cell (a ``Conventional`` or
``BC Conventional Synapse`` half on the partner, linked to a ``Postsynapse`` half on the bipolar cell) and measures
how far the nearest one lies from the ribbon:

* ``Return_um``: 3D distance in volume space (µm) between the nearest pair of drawn shapes, one from the site's
  ribbon halves and one from the return synapse's postsynaptic half. Shape positions are each location's
  ``VolumeX``, ``VolumeY`` and its section times the section thickness. Empty when the partner makes no linked
  synapse back onto the cell.
* ``ReturnSameSection_um``: the same, but only over pairs of shapes on one section, from mosaic positions (``X``,
  ``Y``, or the mean vertex of ``MosaicShape`` for lines and polygons). Mosaic positions are what Viking draws from,
  so this distance does not depend on the stored volume positions. Empty when the two share no section.
* ``SectionsApart``: sections between the two shapes of the nearest pair (0: same section).
* ``Chance_um``: the control. As many linked conventional inputs as the partner returns, drawn at random from all
  linked conventional inputs onto the same bipolar cell, and the nearest of them to the ribbon; the median over
  ``CHANCE_DRAWS`` draws. It says how close an input lands to this ribbon by chance on this cell.

A partner counts as **reciprocal** at a site when ``Return_um`` is at most ``--near`` µm (default ``NEAR_UM``).

Usage::

    python reciprocal_ribbons.py --label CBb3 --label CBb3n --label CBb5 --label CBb6 --out .

writes ``rc1_<label>_reciprocal_partners.csv`` (one row per linked site and partner cell),
``rc1_<label>_reciprocal_cells.csv`` (one row per bipolar cell) and ``rc1_reciprocal_by_class.csv``; with
``--figure`` also ``rc1_reciprocal_distance.png``. Needs ``requests`` and ``pandas`` (``numpy`` and ``matplotlib``
too for ``--figure``), and ``ribbon_partners.py``, ``connectivity_matrix.py``, ``partner_classes.py`` and
``compare_cell_class.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import chunks, get_all, label_stem
from connectivity_matrix import matrix_links
from ribbon_partners import RIBBON, release_sites

#: A return synapse at most this far (µm) from the ribbon counts as reciprocal. Chosen from RC1's ON cone bipolar
#: cells: most returns lie below it, and the nearest input from other cells is usually farther (see the how-to page).
NEAR_UM = 1.0
#: Random draws per partner for ``Chance_um``, and the seed that makes them repeatable.
CHANCE_DRAWS = 50
SEED = 1
#: Presynaptic types a partner can feed back with (conventional synapses; RC1's type names).
CONVENTIONAL = ["Conventional", "BC Conventional Synapse"]
#: Cells need at least this many linked sites for the per-cell share and the figure's class summary.
MIN_LINKED_SITES = 10
#: The page's stricter rule: at least this share of the cell's ribbon sites and of its input halves linked.
MIN_LINKED_PERCENT = 50
VERTEX = re.compile(r"(-?[0-9.]+(?:[eE][+-]?[0-9]+)?)\s+(-?[0-9.]+(?:[eE][+-]?[0-9]+)?)")


def mosaic_centre(row: dict) -> tuple[float, float]:
    """A location's position in its section's mosaic: ``X``, ``Y`` for points and circles, else the mean vertex."""
    if row["TypeCode"] in (0, 1):
        return row["X"], row["Y"]
    text = ((row.get("MosaicShape") or {}).get("Geometry") or {}).get("WellKnownText") or ""
    points = np.array(VERTEX.findall(text), dtype=float)
    return (points[:, 0].mean(), points[:, 1].mean()) if len(points) else (np.nan, np.nan)


# [shapes]
def shapes(ids: set[int], fetch=get_all) -> pd.DataFrame:
    """Every drawn shape of these structures: volume position (µm, x y z) and mosaic position (µm, mx my)."""
    scale = fetch("Scale()")[0]
    xy, z = scale["X"]["Value"] / 1000, scale["Z"]["Value"] / 1000
    rows = []
    for chunk in chunks(ids):
        rows += fetch("Locations", {"$filter": f"ParentID in ({chunk})",
                                    "$select": "ParentID,X,Y,Z,VolumeX,VolumeY,TypeCode,MosaicShape"})
    mosaic = np.array([mosaic_centre(r) for r in rows]).reshape(-1, 2)
    return pd.DataFrame({"ID": [r["ParentID"] for r in rows],
                         "x": [r["VolumeX"] * xy for r in rows], "y": [r["VolumeY"] * xy for r in rows],
                         "z": [r["Z"] * z for r in rows], "section": [r["Z"] for r in rows],
                         "mx": mosaic[:, 0] * xy, "my": mosaic[:, 1] * xy})
# [/shapes]


def distances(a: pd.DataFrame, b: pd.DataFrame) -> pd.DataFrame:
    """Per (site in ``a``, postsynaptic half in ``b``): the nearest 3D volume distance between their shapes, the
    sections between that nearest pair, and the nearest mosaic distance between shapes on one section."""
    def grid(column: str) -> np.ndarray:
        return a[column].to_numpy()[:, None] - b[column].to_numpy()[None, :]

    d = np.sqrt(grid("x") ** 2 + grid("y") ** 2 + grid("z") ** 2)
    flat = np.where(grid("section") == 0, np.hypot(grid("mx"), grid("my")), np.nan)
    rows = pd.DataFrame({"Site": np.repeat(a["Site"].to_numpy(), len(b)), "Post": np.tile(b["ID"].to_numpy(), len(a)),
                         "Sender": np.tile(b["Sender"].to_numpy(), len(a)), "d": d.ravel(),
                         "apart": np.abs(grid("section")).ravel(), "flat": flat.ravel()})
    nearest = rows.loc[rows.groupby(["Site", "Post"])["d"].idxmin()].drop(columns="flat")
    flat = rows.groupby(["Site", "Post"])["flat"].min()
    return nearest.merge(flat.reset_index(), on=["Site", "Post"])


# [partners]
def reciprocal_partners(label: str, links: pd.DataFrame, children: pd.DataFrame, near: float = NEAR_UM,
                        fetch=get_all) -> pd.DataFrame:
    """One row per linked release site and partner cell of the label's cells, with the nearest return synapse."""
    ribbons = children[(children["Class"] == label) & (children["Type"] == RIBBON)]
    ribbons = ribbons.rename_axis("ID").reset_index()[["ID", "Cell"]].astype(int)
    chemical = links[links["Kind"] == "chemical"]
    mine = chemical[chemical["PreChild"].isin(ribbons["ID"])]
    sites = release_sites(ribbons, mine)
    site_of = {int(r): s for s, ids in zip(sites["Site"], sites["RibbonIDs"]) for r in ids.split()}
    slots = mine.assign(Site=mine["PreChild"].map(site_of)).drop_duplicates(["Site", "PostCell"])
    slots = slots.rename(columns={"PreCell": "Cell", "PostCell": "Partner", "PostClass": "PartnerLabel"})
    slots = slots.merge(sites[["Site", "RibbonIDs"]], on="Site")[["Cell", "Site", "RibbonIDs", "Partner", "PartnerLabel"]]
    slots = slots.astype({"Cell": int, "Partner": int})
    # Linked conventional inputs onto the label's cells: who sends them, and the postsynaptic half on the bipolar cell.
    inputs = chemical[chemical["PostCell"].isin(ribbons["Cell"]) & chemical["Contact"].isin(CONVENTIONAL)]
    inputs = inputs.drop_duplicates(["PreCell", "PostChild"])
    returns = inputs.groupby(["PostCell", "PreCell"]).size()
    slots["Returns"] = [int(returns.get((c, p), 0)) for c, p in zip(slots["Cell"], slots["Partner"])]

    ribbon_ids = {int(r) for ids in slots["RibbonIDs"] for r in ids.split()}
    where = shapes(ribbon_ids | set(inputs["PostChild"].astype(int)), fetch)
    site_shapes = where.merge(pd.DataFrame({"ID": list(site_of), "Site": list(site_of.values())}), on="ID")
    pairs = []
    for cell, posts in inputs.groupby("PostCell"):
        a = site_shapes[site_shapes["Site"].isin(sites.loc[sites["Cell"] == cell, "Site"])]
        b = where.merge(posts[["PostChild", "PreCell"]].rename(columns={"PostChild": "ID", "PreCell": "Sender"}), on="ID")
        if a.empty or b.empty:
            continue
        pairs.append(distances(a, b))
    pairs = pd.concat(pairs, ignore_index=True)
    # Per site and sending cell: the nearest of its return synapses (3D, volume) and the nearest on a shared section.
    nearest3d = pairs.loc[pairs.groupby(["Site", "Sender"])["d"].idxmin(), ["Site", "Sender", "d", "apart", "Post"]]
    flat = pairs.groupby(["Site", "Sender"])["flat"].min().reset_index()
    best = nearest3d.merge(flat, on=["Site", "Sender"])
    best.columns = ["Site", "Partner", "Return_um", "SectionsApart", "ReturnID", "ReturnSameSection_um"]
    slots = slots.merge(best, on=["Site", "Partner"], how="left").astype({"SectionsApart": "Int64", "ReturnID": "Int64"})
    # Control: as many inputs as the partner returns, drawn at random from all linked conventional inputs onto the
    # cell; the median over CHANCE_DRAWS draws of the nearest one to this site.
    rng = np.random.default_rng(SEED)
    by_site = {s: g["d"].to_numpy() for s, g in pairs.groupby("Site")}
    chance = []
    for site, k in zip(slots["Site"], slots["Returns"]):
        d = by_site.get(site)
        if k == 0 or d is None or len(d) < k:
            chance.append(np.nan)
            continue
        draws = [d[rng.choice(len(d), size=k, replace=False)].min() for _ in range(CHANCE_DRAWS)]
        chance.append(float(np.median(draws)))
    slots["Chance_um"] = chance
    for column in ("Return_um", "ReturnSameSection_um", "Chance_um"):
        slots[column] = slots[column].round(2)
    slots["Reciprocal"] = slots["Return_um"] <= near
    return slots.assign(Label=label)
# [/partners]


# [cells]
def per_cell(slots: pd.DataFrame, children: pd.DataFrame, label: str) -> pd.DataFrame:
    """Per bipolar cell: linked sites, partners that return anywhere or near the ribbon, and how linked the cell is."""
    mine = children[children["Class"] == label]
    ribbons = mine[mine["Type"] == RIBBON]
    inputs = mine[mine["Type"] == "Postsynapse"]
    by_cell = slots.groupby("Cell")
    table = pd.DataFrame({
        "LinkedSites": by_cell["Site"].nunique(),
        "PartnerSlots": by_cell.size(),
        "ReturningPartners": by_cell["Returns"].apply(lambda r: int((r > 0).sum())),
        "ReciprocalPartners": by_cell["Reciprocal"].sum().astype(int),
        "ReciprocalSites": slots[slots["Reciprocal"]].groupby("Cell")["Site"].nunique(),
    }).fillna(0).astype(int)
    with np.errstate(invalid="ignore", divide="ignore"):
        table["Reciprocal %"] = (100 * table["ReciprocalSites"] / table["LinkedSites"]).round(1)
    table["RibbonHalvesLinked %"] = (100 * ribbons.groupby("Cell")["Counted"].mean()).round(1).reindex(table.index)
    table["InputsLinked %"] = (100 * inputs.groupby("Cell")["Counted"].mean()).round(1).reindex(table.index)
    return table.rename_axis("Cell").reset_index().assign(Label=label)
# [/cells]


def by_class(cells: pd.DataFrame, slots: pd.DataFrame, near: float) -> pd.DataFrame:
    """Per label and rule: cells, linked sites, reciprocal sites, pooled and median-of-cells share."""
    rows = []
    for label, c in cells.groupby("Label", sort=False):
        strict = c[(c["RibbonHalvesLinked %"] >= MIN_LINKED_PERCENT) & (c["InputsLinked %"] >= MIN_LINKED_PERCENT)]
        for rule, kept in (("all cells", c), (f"{MIN_LINKED_PERCENT} %+ linked", strict)):
            enough = kept[kept["LinkedSites"] >= MIN_LINKED_SITES]
            s = slots[(slots["Label"] == label) & slots["Cell"].isin(kept["Cell"])]
            returned = s["Return_um"].dropna()
            rows.append({"Label": label, "Rule": rule, "Cells": len(kept), "LinkedSites": int(kept["LinkedSites"].sum()),
                         "ReciprocalSites": int(kept["ReciprocalSites"].sum()),
                         "Pooled %": round(100 * kept["ReciprocalSites"].sum() / max(kept["LinkedSites"].sum(), 1), 1),
                         f"Cells ({MIN_LINKED_SITES}+ linked sites)": len(enough),
                         "Median of cells %": round(enough["Reciprocal %"].median(), 1) if len(enough) else np.nan,
                         "Returns": len(returned),
                         f"Returns within {near:g} um %": round(100 * (returned <= near).mean(), 1) if len(returned) else np.nan,
                         "Median Return_um": round(returned.median(), 2) if len(returned) else np.nan,
                         f"Chance within {near:g} um %": round(100 * (s["Chance_um"].dropna() <= near).mean(), 1) if len(returned) else np.nan,
                         "Median Chance_um": round(s["Chance_um"].median(), 2) if len(returned) else np.nan})
    return pd.DataFrame(rows)


def run(labels: list[str], near: float = NEAR_UM, fetch=get_all) -> tuple[dict, dict, pd.DataFrame]:
    """Per label: the partner table and the cell table; and the class summary of all labels."""
    links, children = matrix_links(min_cells=1, fetch=fetch)  # min_cells=1: every label is its own class
    all_slots, all_cells = {}, {}
    for label in labels:
        slots = reciprocal_partners(label, links, children, near, fetch)
        cells = per_cell(slots, children, label)
        returned = slots["Return_um"].dropna()
        print(f"{label}: {len(cells)} cells, {slots['Site'].nunique()} linked sites, {len(slots)} site partners; "
              f"{(slots['Returns'] > 0).sum()} partners synapse back onto the cell, {int(slots['Reciprocal'].sum())} "
              f"within {near:g} um of the ribbon (median {returned.median():.2f} um; as many inputs drawn at random from the "
              f"cell, median {slots['Chance_um'].median():.2f} um)", flush=True)
        all_slots[label], all_cells[label] = slots, cells
    table = by_class(pd.concat(all_cells.values()), pd.concat(all_slots.values()), near)
    return all_slots, all_cells, table


def draw(slots: pd.DataFrame, near: float, path: Path) -> None:
    """One panel per label: cumulative share of return synapses (and of the nearest input from other cells) within
    each distance of the ribbon; log distance axis, the ``near`` line dashed."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    labels = list(dict.fromkeys(slots["Label"]))
    columns = 2 if len(labels) > 1 else 1
    rows = -(-len(labels) // columns)
    fig, axes = plt.subplots(rows, columns, figsize=(10, 3.6 * rows + 1.0), sharex=True, sharey=True, squeeze=False)
    lines = [("Return_um", "partner's synapse back onto the cell", "#0072B2", "-", "o"),
             ("Chance_um", "as many inputs drawn at random", "#D55E00", "--", "s")]
    for ax, label in zip(axes.flat, labels):
        s = slots[slots["Label"] == label]
        for column, name, colour, style, marker in lines:
            v = np.sort(s[column].dropna().clip(lower=0.05).to_numpy())
            if not len(v):
                continue
            share = 100 * np.arange(1, len(v) + 1) / len(v)
            ax.plot(v, share, color=colour, linestyle=style, linewidth=1.8, marker=marker, markersize=6,
                    markevery=max(len(v) // 8, 1), label=name)
        ax.text(0.97, 0.05, f"{s['Return_um'].notna().sum()} returns", transform=ax.transAxes, ha="right",
                fontsize=11)
        ax.axvline(near, color="black", linestyle=":", linewidth=1.2)
        ax.set_xscale("log")
        ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
        ax.set_xlim(0.05, 100)
        ax.set_ylim(0, 100)
        ax.set_title(label, loc="left", fontsize=13)
        ax.spines[["top", "right"]].set_visible(False)
    for ax in axes.flat[len(labels):]:
        ax.set_visible(False)
    for ax in axes[:, 0]:
        ax.set_ylabel("within distance (%)")
    for ax in axes[-1, :]:
        ax.set_xlabel(f"distance from the ribbon (µm, log; dotted {near:g} µm)")
    handles, names = axes.flat[0].get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.legend(handles, names, frameon=False, loc="lower center", ncol=2)
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", action="append", required=True, help="bipolar class label, e.g. CBb5; repeat for more")
    parser.add_argument("--near", type=float, default=NEAR_UM,
                        help=f"µm within which a return synapse counts as reciprocal (default {NEAR_UM})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw rc1_reciprocal_distance.png")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    slots, cells, table = run(args.label, args.near)
    for label in args.label:
        slots[label].to_csv(args.out / f"rc1_{label_stem(label)}_reciprocal_partners.csv", index=False)
        cells[label].to_csv(args.out / f"rc1_{label_stem(label)}_reciprocal_cells.csv", index=False)
    table.to_csv(args.out / "rc1_reciprocal_by_class.csv", index=False)
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(table.to_string(index=False))
    print("wrote rc1_<label>_reciprocal_partners.csv, rc1_<label>_reciprocal_cells.csv and rc1_reciprocal_by_class.csv",
          flush=True)
    if args.figure:
        draw(pd.concat(slots.values()), args.near, args.out / "rc1_reciprocal_distance.png")
        print("wrote rc1_reciprocal_distance.png")


if __name__ == "__main__":
    main()
