"""Where along the IPL depth RC1's AII amacrine cells make gap junctions with each partner class, cells as samples.

Reads Viking's public, read-only OData service for RC1; no account is needed. For each ``--partner`` label it takes
the linked gap junctions between cells labelled ``GAC Aii`` and cells of that label from ``class_contacts.py`` (each
contact at the IPL depth midway between its two halves), reusing ``rc1_GAC_Aii_<partner>_contacts.csv`` in ``--out``
when ``class_contacts.py`` already wrote it. Then it

* gives each AII cell one depth per partner class: the median depth of its gap junctions with that class, so a cell
  with many links counts once;
* prints per partner class the AII cells, the gap junctions and the median, 10th and 90th percentile of those
  per-cell depths;
* compares two partner classes within each AII cell coupled to both (``--pair``): the difference of the cell's two
  depths, and an exact two-sided sign test over cells.

Usage::

    python aii_gap_junction_depths.py --partner CBb3n --partner CBb6 --out . --figure
    python aii_gap_junction_depths.py --partner CBb3n --partner CBb4w --partner CBb5 --partner CBb6 \\
        --partner "GAC Aii" --pair CBb3n CBb6 --out . --figure

writes ``rc1_aii_gj_depths.csv`` (one row per AII cell and partner class) and with ``--figure``
``rc1_aii_gj_depths.png``. Each partner not yet measured takes about a minute. Needs ``requests``, ``numpy`` and
``pandas`` (``matplotlib`` too for ``--figure``) and ``class_contacts.py`` with the scripts it needs in the same
folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from math import comb
from pathlib import Path

import numpy as np
import pandas as pd

from class_contacts import class_contacts
from compare_cell_class import class_cells, label_stem
from ipl_depth import load_ipl

LABEL = "GAC Aii"
GAP = "Gap Junction"
#: Okabe-Ito colour and marker for bipolar partners and for other AII cells (colour and shape both differ).
STYLE = {"bipolar": ("#0072B2", "o"), "AII": ("#D55E00", "s")}


# [contacts]
def gap_junctions(partners: list[str], out: Path) -> pd.DataFrame:
    """Every linked AII gap junction with each partner class inside the IPL (depth 0 to 1), with ``Partner``."""
    ipl = None
    parts = []
    for partner in partners:
        path = out / f"rc1_{label_stem(LABEL)}_{label_stem(partner)}_contacts.csv"
        if path.exists():
            pair = pd.read_csv(path)
        else:
            ipl = ipl or load_ipl()
            print(f"measuring {LABEL} with {partner} (about a minute)", flush=True)
            pair, _ = class_contacts(LABEL, partner, ipl)
            pair.to_csv(path, index=False)
        parts.append(pair[pair["Contact"] == GAP].assign(Partner=partner))
    gj = pd.concat(parts, ignore_index=True)
    return gj[gj["IPLDepth"].between(0, 1)]
# [/contacts]


# [cells]
def per_cell(gj: pd.DataFrame) -> pd.DataFrame:
    """One row per AII cell and partner class: its gap junctions with that class and their median depth."""
    grouped = gj.groupby(["Partner", "Cell"])["IPLDepth"]
    return pd.DataFrame({"GapJunctions": grouped.size(), "Depth": grouped.median().round(3)}).reset_index()


def summary(cells: pd.DataFrame, partners: list[str]) -> pd.DataFrame:
    """Per partner class: AII cells, gap junctions, and the median, P10 and P90 of the per-cell depths."""
    grouped = cells.groupby("Partner")
    table = pd.DataFrame({"AII cells": grouped.size(), "Gap junctions": grouped["GapJunctions"].sum(),
                          "Median": grouped["Depth"].median(), "P10": grouped["Depth"].quantile(0.1),
                          "P90": grouped["Depth"].quantile(0.9)})
    return table.reindex(partners).round(2)


def paired(cells: pd.DataFrame, first: str, second: str) -> dict:
    """Within each AII cell coupled to both classes: the depth difference (second minus first) and a sign test."""
    wide = cells.pivot(index="Cell", columns="Partner", values="Depth")[[first, second]].dropna()
    difference = wide[second] - wide[first]
    deeper, n = int((difference > 0).sum()), int((difference != 0).sum())
    tail = sum(comb(n, k) for k in range(max(deeper, n - deeper), n + 1)) / 2 ** n
    return {"Cells": len(wide), f"{second} deeper": deeper, "Median difference": round(float(difference.median()), 3),
            "P25": round(float(difference.quantile(0.25)), 3), "P75": round(float(difference.quantile(0.75)), 3),
            "p (sign test)": min(1.0, 2 * tail)}
# [/cells]


def draw(cells: pd.DataFrame, partners: list[str], path: Path) -> None:
    """IPL depth down the page; one column per partner class, a point per AII cell and a bar at the median."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    rng = np.random.default_rng(1)
    fig, ax = plt.subplots(figsize=(1.7 * len(partners) + 2.2, 6.5))
    for i, partner in enumerate(partners):
        colour, marker = STYLE["AII" if partner == LABEL else "bipolar"]
        depth = cells.loc[cells["Partner"] == partner, "Depth"].to_numpy()
        ax.scatter(i + rng.uniform(-0.22, 0.22, len(depth)), depth, s=34, marker=marker, color=colour,
                   edgecolors="black", linewidths=0.4, alpha=0.8)
        ax.plot([i - 0.35, i + 0.35], [np.median(depth)] * 2, color="black", linewidth=2.5)
    for border in (0, 1):
        ax.axhline(border, color="#555555", linewidth=0.8, linestyle="--")
    ax.axhline(0.5, color="#999999", linewidth=0.8, linestyle=":")
    ax.text(len(partners) - 0.5, 0.48, "OFF / ON", ha="right", va="bottom", fontsize=11, color="#555555")
    ax.set_xticks(range(len(partners)), [p if p != LABEL else "other AII" for p in partners])
    ax.set_xlim(-0.6, len(partners) - 0.4)
    ax.set_ylim(1.03, 0.3)
    ax.set_xlabel("partner class of the AII cell's gap junctions")
    ax.set_ylabel("IPL depth (0 = INL border, 1 = GCL border)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--partner", action="append", required=True,
                        help='partner class label, e.g. CBb6 or "GAC Aii"; repeat for more')
    parser.add_argument("--pair", nargs=2, metavar=("FIRST", "SECOND"),
                        help="compare these two partner classes within each AII cell coupled to both")
    parser.add_argument("--figure", action="store_true", help="also draw rc1_aii_gj_depths.png")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    for name in args.partner:
        if class_cells(name).empty:
            parser.error(f"no cell is labelled {name!r}; labels must match exactly, including case and spaces")
    if args.pair and not set(args.pair) <= set(args.partner):
        parser.error("both --pair classes must also be given with --partner")
    args.out.mkdir(parents=True, exist_ok=True)
    cells = per_cell(gap_junctions(args.partner, args.out))
    cells.to_csv(args.out / "rc1_aii_gj_depths.csv", index=False)
    print(f"Depth of each AII cell's gap junctions with a partner class, cells as samples "
          "(0 = INL border, 1 = GCL border):")
    print(summary(cells, args.partner).to_string())
    if args.pair:
        print(f"Within AII cells coupled to both {args.pair[0]} and {args.pair[1]}:")
        print(pd.DataFrame([paired(cells, *args.pair)]).to_string(index=False, float_format=lambda v: f"{v:.3g}"))
    print(f"wrote {args.out / 'rc1_aii_gj_depths.csv'}")
    if args.figure:
        draw(cells, args.partner, args.out / "rc1_aii_gj_depths.png")
        print(f"wrote {args.out / 'rc1_aii_gj_depths.png'}")


if __name__ == "__main__":
    main()
