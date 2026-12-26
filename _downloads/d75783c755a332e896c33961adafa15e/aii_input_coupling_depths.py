"""Where RC1's AII amacrine cells get ribbon input from bipolar cells, beside where they make gap junctions, per cell.

Reads Viking's public, read-only OData service for RC1; no account is needed. It takes every link between a child
structure of a cell labelled ``GAC Aii`` and a child of another cell (``partner_classes.py``) and keeps two kinds:

* **input**: a postsynapse on the AII cell linked to a ribbon synapse on a bipolar cell, grouped by the bipolar
  cell's label: ``RodBC`` (rod bipolar), labels starting ``CBa`` (OFF cone bipolar), labels starting ``CBb`` (ON
  cone bipolar);
* **coupling**: a gap junction linked to a cell whose label starts ``CBb`` (ON cone bipolar) or to another
  ``GAC Aii`` cell.

Partners with any other label (``CB``, ``BC``, no label) or a doubtful one (``CBa?``) have no group and are counted,
not used. Each
contact gets the IPL depth of the point midway between its two halves (as ``class_contacts.py`` does). Then each AII
cell gets one depth per group, the median of its contacts in that group (``aii_gap_junction_depths.per_cell``), and
pairs of groups are compared within each AII cell that has both, with an exact sign test
(``aii_gap_junction_depths.paired``).

Usage::

    python aii_input_coupling_depths.py --out .
    python aii_input_coupling_depths.py --out . --figure --pair "rod bipolar input" "ON cone bipolar gap junction"

writes ``rc1_aii_input_coupling_contacts.csv`` (one row per contact), ``rc1_aii_input_coupling_depths.csv`` (one row
per AII cell and group) and with ``--figure`` ``rc1_aii_input_coupling_depths.png``. Takes about a minute. Needs
``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too for ``--figure``) and ``aii_gap_junction_depths.py``
with the scripts it needs in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from aii_gap_junction_depths import GAP, LABEL, paired, per_cell, summary
from class_contacts import _positions
from compare_cell_class import doubtful
from ipl_depth import load_ipl
from partner_classes import partner_links

RIBBON = "Ribbon Synapse"
#: The groups, in the order they are printed and drawn.
GROUPS = ["OFF cone bipolar input", "ON cone bipolar input", "rod bipolar input",
          "ON cone bipolar gap junction", "AII gap junction"]
#: The within-cell comparisons printed when no --pair is given.
PAIRS = [("ON cone bipolar gap junction", "rod bipolar input"),
         ("OFF cone bipolar input", "ON cone bipolar gap junction"),
         ("rod bipolar input", "AII gap junction")]
#: Okabe-Ito colour and marker per kind of contact (colour and shape both differ).
STYLE = {"input": ("#009E73", "^"), "gap junction": ("#0072B2", "o"), "AII": ("#D55E00", "s")}


# [groups]
def group_of(contact: str, partner_contact: str, direction: str, partner_label: str) -> str | None:
    """The group of one link from an AII cell's child, or None when it is in no group (a doubtful label never is)."""
    if doubtful(partner_label):
        return None
    if contact == "Postsynapse" and partner_contact == RIBBON and direction == "in":
        if partner_label == "RodBC":
            return "rod bipolar input"
        if partner_label.startswith("CBa"):
            return "OFF cone bipolar input"
        if partner_label.startswith("CBb"):
            return "ON cone bipolar input"
        return None
    if contact == GAP:
        if partner_label == LABEL:
            return "AII gap junction"
        if partner_label.startswith("CBb"):
            return "ON cone bipolar gap junction"
    return None


def contacts() -> tuple[pd.DataFrame, pd.Series]:
    """(one row per grouped contact with its IPL depth, links left out by group: input or gap junction)."""
    links, _ = partner_links(LABEL)
    links = links[~links["SameCell"]].copy()
    links["Group"] = [group_of(*row) for row in
                      links[["Contact", "PartnerContact", "Direction", "PartnerLabel"]].itertuples(index=False)]
    ribbon_in = (links["Contact"] == "Postsynapse") & (links["PartnerContact"] == RIBBON)
    gap = links["Contact"] == GAP
    ungrouped = links[links["Group"].isna() & (ribbon_in | gap)]
    left_out = ungrouped.assign(Kind=np.where(ungrouped["Contact"] == GAP, "gap junction", "ribbon input")) \
        .groupby(["Kind", "PartnerLabel"]).size()
    links = links.dropna(subset=["Group"])
    where = _positions(set(links["Child"]) | set(links["PartnerChild"]))
    ipl = load_ipl()
    ours = where.reindex(links["Child"]).to_numpy()
    theirs = where.reindex(links["PartnerChild"]).to_numpy()
    mid = pd.DataFrame((ours + theirs) / 2, columns=["VolumeX", "VolumeY", "Z"], index=links.index).dropna()
    links = links.join(ipl.depth(mid)[["VolumeX", "VolumeY", "Z", "IPLDepth"]], how="inner")
    columns = ["Cell", "Child", "Group", "PartnerLabel", "PartnerCell", "PartnerChild", "VolumeX", "VolumeY", "Z",
               "IPLDepth"]
    return links[columns].reset_index(drop=True), left_out
# [/groups]


def draw(cells: pd.DataFrame, path: Path) -> None:
    """IPL depth down the page; one column per group, a point per AII cell and a bar at the median."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    groups = [g for g in GROUPS if g in set(cells["Partner"])]
    rng = np.random.default_rng(1)
    fig, ax = plt.subplots(figsize=(10, 7))
    for i, group in enumerate(groups):
        kind = "AII" if group.startswith("AII") else ("input" if group.endswith("input") else "gap junction")
        colour, marker = STYLE[kind]
        depth = cells.loc[cells["Partner"] == group, "Depth"].to_numpy()
        ax.scatter(i + rng.uniform(-0.22, 0.22, len(depth)), depth, s=40, marker=marker, color=colour,
                   edgecolors="black", linewidths=0.4, alpha=0.85)
        ax.plot([i - 0.35, i + 0.35], [np.median(depth)] * 2, color="black", linewidth=2.5)
    for border in (0, 1):
        ax.axhline(border, color="#555555", linewidth=0.8, linestyle="--")
    ax.axhline(0.5, color="#999999", linewidth=0.8, linestyle=":")
    ax.text(len(groups) - 0.45, 0.48, "OFF / ON", ha="right", va="bottom", fontsize=11, color="#555555")
    names = [g.replace(" bipolar ", " bipolar\n").replace("AII gap", "other AII\ngap") for g in groups]
    ax.set_xticks(range(len(groups)), names, fontsize=12)
    ax.set_xlim(-0.6, len(groups) - 0.4)
    ax.set_ylim(1.03, -0.03)
    ax.set_ylabel("IPL depth (0 = INL border, 1 = GCL border)")
    ax.set_title("triangles: ribbon input onto the AII cell; circles, squares: its gap junctions", fontsize=12)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--pair", nargs=2, action="append", metavar=("FIRST", "SECOND"),
                        help=f"compare two groups within each AII cell that has both; repeat for more. Groups: "
                             f"{', '.join(repr(g) for g in GROUPS)}")
    parser.add_argument("--figure", action="store_true", help="also draw rc1_aii_input_coupling_depths.png")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    for pair in args.pair or []:
        for name in pair:
            if name not in GROUPS:
                parser.error(f"no group {name!r}; choose from {', '.join(repr(g) for g in GROUPS)}")
    args.out.mkdir(parents=True, exist_ok=True)
    found, left_out = contacts()
    found.to_csv(args.out / "rc1_aii_input_coupling_contacts.csv", index=False)
    inside = found[found["IPLDepth"].between(0, 1)]
    cells = per_cell(inside.rename(columns={"Group": "Partner"}))
    cells = cells.rename(columns={"GapJunctions": "Contacts"})
    cells.to_csv(args.out / "rc1_aii_input_coupling_depths.csv", index=False)
    groups = [g for g in GROUPS if g in set(cells["Partner"])]
    table = summary(cells.rename(columns={"Contacts": "GapJunctions"}), groups)
    table = table.rename(columns={"Gap junctions": "Contacts"}).rename_axis("Group")
    with pd.option_context("display.width", 200):
        print("Depth of each AII cell's contacts per group, cells as samples (0 = INL border, 1 = GCL border):")
        print(table.to_string())
        print(f"\nLeft out (partner label in no group), links:\n{left_out.to_string()}")
        rows = []
        for first, second in args.pair or PAIRS:
            if {first, second} <= set(groups):
                rows.append({"First": first, "Second": second, **paired(cells, first, second)})
                rows[-1]["Second deeper"] = rows[-1].pop(f"{second} deeper")
        print("\nWithin AII cells that have both groups (difference = second minus first):")
        print(pd.DataFrame(rows).to_string(index=False, float_format=lambda v: f"{v:.3g}"))
    print(f"wrote rc1_aii_input_coupling_contacts.csv and rc1_aii_input_coupling_depths.csv in {args.out}")
    if args.figure:
        draw(cells, args.out / "rc1_aii_input_coupling_depths.png")
        print(f"wrote {args.out / 'rc1_aii_input_coupling_depths.png'}")


if __name__ == "__main__":
    main()
