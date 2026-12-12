"""Count the postsynaptic partners of each ribbon synapse (monads, dyads, triads) for one or more cell classes.

Reads Viking's public, read-only OData service for RC1; no account is needed. A ribbon synapse is annotated as one
presynaptic half (``Ribbon Synapse``) on the bipolar cell, linked once to the ``Postsynapse`` half on each partner
("Trace a dyad or triad"). For every ribbon synapse on a cell of each label the script counts the distinct partner
cells its links reach, from the same links ``connectivity_matrix.py`` counts (a link to glia, such as Glial
Adjacency, is not a partner; a link from a cell to itself is not counted).

Two presynaptic halves of one cell that are linked to the same postsynaptic half are one release site drawn twice;
they are merged into one site, whose partners are those of both halves. Halves drawn once per partner, each linked
to a different partner, are not merged (``ribbons_per_terminal.py`` merges those by distance).

Per cell it reports:

* ``RibbonSites``: release sites; ``LinkedSites``: sites with at least one linked partner; ``Linked %``;
* ``Monads``, ``Dyads``, ``Triads``, ``FourPlus``: linked sites with 1, 2, 3 and 4 or more partner cells;
* ``PartnersPerSite``: mean partner cells per linked site; ``Dyad+ %``: share of linked sites with 2 or more.

Partner counts read no positions: a refresh of the volume positions does not change them.

Usage::

    python ribbon_partners.py --label CBb3 --label CBb3n --label CBb5 --label CBb6 --out .

writes ``rc1_<label>_ribbon_partners.csv`` (one row per cell) and ``rc1_<label>_ribbon_sites.csv`` (one row per
release site, with its ribbon IDs, partner cells and partner labels, to look at in Viking); with ``--figure`` also
``rc1_ribbon_partners.png``, one dot per cell with at least ``MIN_LINKED_SITES`` linked sites: its linked share
against its share of dyads and larger. Needs ``requests``
and ``pandas`` (``numpy`` and ``matplotlib`` too for ``--figure``), and ``connectivity_matrix.py``,
``partner_classes.py`` and ``compare_cell_class.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import get_all, label_stem
from connectivity_matrix import matrix_links

RIBBON = "Ribbon Synapse"
#: The figure's inclusion rule: enough sites with a linked partner to estimate a share.
MIN_LINKED_SITES = 10
#: The page's stricter rule: at least this share of a cell's ribbon sites linked (the dashed line in the figure).
MIN_LINKED_PERCENT = 50


# [sites]
def release_sites(ribbons: pd.DataFrame, links: pd.DataFrame) -> pd.DataFrame:
    """One row per release site: ribbons of one cell linked to the same postsynaptic half are merged.

    ``ribbons`` has ``ID`` and ``Cell`` (every ribbon of the cells, linked or not); ``links`` the chemical links
    from ``matrix_links`` whose ``PreChild`` is one of them.
    """
    site = {i: i for i in ribbons["ID"]}

    def find(i: int) -> int:
        while site[i] != i:
            site[i] = site[site[i]]
            i = site[i]
        return i

    for _, shared in links.groupby("PostChild"):
        first, *rest = shared["PreChild"].unique()
        for other in rest:
            site[find(other)] = find(first)
    ribbons = ribbons.assign(Site=[find(i) for i in ribbons["ID"]])
    partners = links.assign(Site=links["PreChild"].map(dict(zip(ribbons["ID"], ribbons["Site"]))))
    per_site = partners.groupby("Site").agg(
        Partners=("PostCell", "nunique"),
        PartnerCells=("PostCell", lambda c: " ".join(str(int(i)) for i in sorted(set(c)))),
        PartnerLabels=("PostClass", lambda c: " | ".join(sorted(set(c)))))
    sites = ribbons.groupby("Site").agg(Cell=("Cell", "first"),
                                        RibbonIDs=("ID", lambda ids: " ".join(map(str, sorted(ids)))))
    sites = sites.join(per_site)
    sites["Partners"] = sites["Partners"].fillna(0).astype(int)
    return sites.reset_index()
# [/sites]


# [cells]
def per_cell(sites: pd.DataFrame, label: str) -> pd.DataFrame:
    """One row per cell: release sites, how many have a linked partner, and how many partners those have."""
    linked = sites[sites["Partners"] > 0]
    count = lambda mask: linked[mask].groupby("Cell").size()  # noqa: E731
    table = pd.DataFrame({
        "RibbonSites": sites.groupby("Cell").size(),
        "LinkedSites": linked.groupby("Cell").size(),
        "Monads": count(linked["Partners"] == 1), "Dyads": count(linked["Partners"] == 2),
        "Triads": count(linked["Partners"] == 3), "FourPlus": count(linked["Partners"] >= 4),
    }).fillna(0).astype(int)
    table["Linked %"] = (100 * table["LinkedSites"] / table["RibbonSites"]).round(1)
    total = linked.groupby("Cell")["Partners"].sum().reindex(table.index)
    with np.errstate(invalid="ignore", divide="ignore"):
        table["PartnersPerSite"] = (total / table["LinkedSites"]).round(3)
        table["Dyad+ %"] = (100 * (table["LinkedSites"] - table["Monads"]) / table["LinkedSites"]).round(1)
    table.loc[table["LinkedSites"] == 0, ["PartnersPerSite", "Dyad+ %"]] = np.nan
    return table.rename_axis("Cell").reset_index().assign(Label=label)
# [/cells]


def run(labels: list[str]) -> dict[str, tuple[pd.DataFrame, pd.DataFrame]]:
    """Per label: (per-cell table, per-site table)."""
    links, children = matrix_links(min_cells=1)  # min_cells=1: every label is its own class
    out = {}
    for label in labels:
        ribbons = children[(children["Class"] == label) & (children["Type"] == RIBBON)]
        ribbons = ribbons.rename_axis("ID").reset_index()[["ID", "Cell"]].astype(int).astype(int)
        mine = links[(links["Kind"] == "chemical") & links["PreChild"].isin(ribbons["ID"])]
        sites = release_sites(ribbons, mine)
        cells = per_cell(sites, label)
        linked = sites[sites["Partners"] > 0]
        print(f"{label}: {len(cells)} cells with ribbons, {len(ribbons)} ribbon synapses in {len(sites)} release "
              f"sites, {len(linked)} with a linked partner; partners per linked site "
              f"{linked['Partners'].value_counts().sort_index().to_dict()}", flush=True)
        out[label] = (cells, sites.assign(Label=label))
    return out


def draw(tables: list[pd.DataFrame], path: Path) -> None:
    """One dot per cell with at least ``MIN_LINKED_SITES`` linked sites: share of its ribbon sites with a linked
    partner (x) against share of those with 2 or more partners (y), one colour and marker per label."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    colours = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9", "#D55E00"]
    markers = ["o", "s", "^", "D", "v", "P"]
    fig, ax = plt.subplots(figsize=(8, 5.6))
    for i, table in enumerate(tables):
        kept = table[table["LinkedSites"] >= MIN_LINKED_SITES]
        ax.scatter(kept["Linked %"], kept["Dyad+ %"], s=40, marker=markers[i % 6], facecolors="none",
                   edgecolors=colours[i % 6], linewidths=1.4, label=table["Label"].iloc[0])
    ax.axvline(MIN_LINKED_PERCENT, color="black", linestyle="--", linewidth=1)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_xlabel("Ribbon sites with a linked partner (%)")
    ax.set_ylabel("Linked sites with 2 or more partners (%)")
    ax.legend(frameon=False, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", action="append", required=True, help="class label, e.g. CBb3; repeat for more")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw rc1_ribbon_partners.png")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    results = run(args.label)
    for label, (cells, sites) in results.items():
        stem = f"rc1_{label_stem(label)}"
        cells.to_csv(args.out / f"{stem}_ribbon_partners.csv", index=False)
        sites.to_csv(args.out / f"{stem}_ribbon_sites.csv", index=False)
        print(f"wrote {stem}_ribbon_partners.csv and {stem}_ribbon_sites.csv", flush=True)
    if args.figure:
        draw([cells for cells, _ in results.values()], args.out / "rc1_ribbon_partners.png")
        print("wrote rc1_ribbon_partners.png")


if __name__ == "__main__":
    main()
