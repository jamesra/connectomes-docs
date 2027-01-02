"""Which partner classes share a ribbon: the composition of each dyad and triad, per bipolar cell and class.

Reads Viking's public, read-only OData service for RC1; no account is needed. Release sites and their partner cells
come from ``ribbon_partners.py`` (two presynaptic halves of one cell linked to the same postsynaptic half are one
site; a link to glia or from a cell to itself is not a partner). For each site with two or more partner cells the
script lists the partner cells' labels, one per partner cell, and puts each label in a broad group (``GROUPS``:
amacrine, ganglion, bipolar, from RC1's label prefixes; edit it for another volume). A site's ``Composition`` is its
partners' groups, sorted, e.g. ``amacrine + ganglion``. A partner without a label, or with a label that has a ``?``,
is ``unlabelled``: such a site says nothing about which classes pair.

Usage::

    python dyad_composition.py --label CBb3 --label CBb3n --label CBb5 --label CBb6 --out .

writes ``rc1_<label>_dyad_sites.csv`` (one row per site with 2 or more partners), ``rc1_<label>_dyad_cells.csv``
(one row per cell: its linked share and its dyads of each composition) and ``rc1_dyad_composition.csv`` (one row per
label, rule and composition); with ``--figure`` also ``rc1_dyad_composition.png``. Needs ``requests`` and
``pandas`` (``numpy`` and ``matplotlib`` too for ``--figure``), and ``ribbon_partners.py``,
``connectivity_matrix.py``, ``partner_classes.py`` and ``compare_cell_class.py`` in the same folder. Python 3.10 or
later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import doubtful, label_stem
from connectivity_matrix import matrix_links
from ribbon_partners import RIBBON, per_cell, release_sites

#: Broad group of a partner label, by label prefix (RC1's labels; the first matching prefix wins).
GROUPS = [("GC", "ganglion"), ("GAC", "amacrine"), ("yAC", "amacrine"), ("AC", "amacrine"),
          ("CB", "bipolar"), ("RodBC", "bipolar")]
UNLABELLED = "unlabelled"
#: The dyad compositions the summary and figure show, in this order; every other labelled pair is "other pair".
PAIRS = ["amacrine + ganglion", "amacrine + amacrine", "ganglion + ganglion"]
#: The stricter rule from "Count ribbon synapse partners": at least half of a cell's ribbon sites linked.
MIN_LINKED_PERCENT = 50


def group(label: str) -> str:
    """Broad group of one partner label; ``unlabelled`` for no label or an uncertain one (with a ``?``)."""
    if label == "(no label)" or doubtful(label):
        return UNLABELLED
    for prefix, name in GROUPS:
        if label.startswith(prefix):
            return name
    return "other"


# [sites]
def compositions(sites: pd.DataFrame, links: pd.DataFrame) -> pd.DataFrame:
    """Sites with 2 or more partner cells: each partner cell with its label, and the site's composition."""
    site_of = {int(r): s for s, ids in zip(sites["Site"], sites["RibbonIDs"]) for r in ids.split()}
    partners = links.assign(Site=links["PreChild"].map(site_of)).drop_duplicates(["Site", "PostCell"])
    partners = partners.assign(Group=partners["PostClass"].map(group)).sort_values(["Site", "Group", "PostClass"])
    partners = partners.assign(Named=[f"{int(c)} ({lab})" for c, lab in zip(partners["PostCell"], partners["PostClass"])])
    per_site = partners.groupby("Site").agg(
        Partners=("PostCell", "size"),
        PartnerCells=("Named", " + ".join),
        Composition=("Group", " + ".join),
        Labelled=("Group", lambda g: UNLABELLED not in set(g)))
    multi = per_site[per_site["Partners"] >= 2]
    return sites[["Site", "Cell", "RibbonIDs"]].merge(multi, left_on="Site", right_index=True)
# [/sites]


def pair_kind(row: pd.Series) -> str:
    """One of ``PAIRS``, ``other pair``, or ``unlabelled partner``, for a dyad."""
    if not row["Labelled"]:
        return "unlabelled partner"
    return row["Composition"] if row["Composition"] in PAIRS else "other pair"


# [cells]
def cell_table(dyads: pd.DataFrame, cells: pd.DataFrame) -> pd.DataFrame:
    """Per cell: its ``Linked %`` and linked sites (from ``ribbon_partners.per_cell``), dyads, and dyads per kind."""
    two = dyads[dyads["Partners"] == 2]
    counts = two.assign(Kind=two.apply(pair_kind, axis=1)).groupby(["Cell", "Kind"]).size().unstack(fill_value=0)
    counts = counts.reindex(columns=PAIRS + ["other pair", "unlabelled partner"], fill_value=0)
    table = cells.set_index("Cell")[["Label", "RibbonSites", "LinkedSites", "Linked %"]].join(counts).fillna(0)
    table["Dyads"] = table[PAIRS + ["other pair", "unlabelled partner"]].sum(axis=1)
    table["LabelledDyads"] = table["Dyads"] - table["unlabelled partner"]
    table = table.astype({c: int for c in table.columns if c not in ("Label", "Linked %")})
    with np.errstate(invalid="ignore", divide="ignore"):
        table["AC+GC %"] = (100 * table["amacrine + ganglion"] / table["LabelledDyads"]).round(1)
    return table.reset_index()
# [/cells]


def summary(cells: pd.DataFrame, label: str) -> pd.DataFrame:
    """Per rule and dyad kind: dyads, their share of the labelled dyads, and cells contributing."""
    rows = []
    kinds = PAIRS + ["other pair", "unlabelled partner"]
    for rule, kept in (("all cells", cells), (f"{MIN_LINKED_PERCENT} %+ linked", cells[cells["Linked %"] >= MIN_LINKED_PERCENT])):
        labelled = kept["LabelledDyads"].sum()
        from_cells = int((kept["LabelledDyads"] > 0).sum())
        for kind in kinds:
            n = int(kept[kind].sum())
            rows.append({"Label": label, "Rule": rule, "Cells": len(kept), "Kind": kind, "Dyads": n,
                         "% of labelled dyads": round(100 * n / labelled, 1) if kind != "unlabelled partner" and labelled else np.nan,
                         "Cells with one": int((kept[kind] > 0).sum()),
                         "Cells with labelled dyads": from_cells})
    return pd.DataFrame(rows)


def run(labels: list[str]) -> tuple[dict[str, pd.DataFrame], dict[str, pd.DataFrame], pd.DataFrame]:
    """Per label: the sites with 2+ partners and the per-cell table; and the summary of all labels."""
    links, children = matrix_links(min_cells=1)  # min_cells=1: every label is its own class
    all_sites, all_cells, rows = {}, {}, []
    for label in labels:
        ribbons = children[(children["Class"] == label) & (children["Type"] == RIBBON)]
        ribbons = ribbons.rename_axis("ID").reset_index()[["ID", "Cell"]].astype(int)
        mine = links[(links["Kind"] == "chemical") & links["PreChild"].isin(ribbons["ID"])]
        sites = release_sites(ribbons, mine)
        dyads = compositions(sites, mine)
        cells = cell_table(dyads, per_cell(sites, label))
        table = summary(cells, label)
        everyone = table[table["Rule"] == "all cells"].set_index("Kind")["Dyads"]
        print(f"{label}: {everyone.sum()} dyads, {everyone.sum() - everyone['unlabelled partner']} with both "
              f"partners labelled: {everyone.drop('unlabelled partner').to_dict()}; "
              f"{(dyads['Partners'] >= 3).sum()} sites with 3 or more partners", flush=True)
        all_sites[label], all_cells[label] = dyads.assign(Label=label), cells
        rows.append(table)
    return all_sites, all_cells, pd.concat(rows, ignore_index=True)


def draw(table: pd.DataFrame, path: Path) -> None:
    """One horizontal bar per label and rule: the labelled dyads split by composition, each with colour and hatch."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    kinds = PAIRS + ["other pair"]
    colours = ["#0072B2", "#E69F00", "#009E73", "#CC79A7"]
    hatches = ["", "//", "..", "xx"]
    bars = table[table["Kind"].isin(kinds)]
    groups = list(dict.fromkeys(zip(bars["Label"], bars["Rule"])))
    fig, ax = plt.subplots(figsize=(10, 0.62 * len(groups) + 2.0))
    for y, (label, rule) in enumerate(groups):
        rows = bars[(bars["Label"] == label) & (bars["Rule"] == rule)].set_index("Kind")
        left = 0.0
        for kind, colour, hatch in zip(kinds, colours, hatches):
            share = rows.at[kind, "% of labelled dyads"]
            share = 0.0 if np.isnan(share) else share
            ax.barh(y, share, left=left, color=colour, hatch=hatch, edgecolor="white", linewidth=0.5,
                    label=kind if y == 0 else None)
            left += share
        n = int(rows["Dyads"].sum())
        ax.text(101, y, f"{n} dyads from {int(rows['Cells with labelled dyads'].iloc[0])} cells", va="center",
                fontsize=11)
    ax.set_yticks(range(len(groups)), [f"{label}, {rule}" for label, rule in groups])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Dyads with both partners labelled (%)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.13), ncol=2)
    fig.tight_layout()
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", action="append", required=True, help="class label, e.g. CBb3; repeat for more")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw rc1_dyad_composition.png")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    sites, cells, table = run(args.label)
    for label in args.label:
        sites[label].to_csv(args.out / f"rc1_{label_stem(label)}_dyad_sites.csv", index=False)
        cells[label].to_csv(args.out / f"rc1_{label_stem(label)}_dyad_cells.csv", index=False)
    table.to_csv(args.out / "rc1_dyad_composition.csv", index=False)
    print("wrote rc1_<label>_dyad_sites.csv, rc1_<label>_dyad_cells.csv and rc1_dyad_composition.csv", flush=True)
    if args.figure:
        draw(table, args.out / "rc1_dyad_composition.png")
        print("wrote rc1_dyad_composition.png")


if __name__ == "__main__":
    main()
