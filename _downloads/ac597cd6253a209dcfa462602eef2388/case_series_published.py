"""Put each cell of a case series beside published values for the same class, cell by cell, with no test.

Reads Viking's public, read-only OData service for RC1 (or a deposit's snapshot, offline) through
``case_series.series``; no account is needed. Each well-linked ``--post`` cell keeps its count (``Partners``) and the
fewest-to-most range tracing allows (``Fewest`` to ``Most``). Each published value is a point or a range quoted from a
paper indexed in PubMed, with its species, the tissue it came from and whether that tissue is RC1 itself.

For every cell and every published value the script says where the cell's range lies:

* ``includes``: the published value (or range) overlaps the cell's ``Fewest`` to ``Most`` range;
* ``above`` or ``below``: the whole range lies above or below it; tracing alone can't bring the cell to the value.

Usage::

    python case_series_published.py --pre RodBC --post "GAC Aii" --out . --figure
    python case_series_published.py --snapshot deposit/snapshot --out .

writes ``rc1_published_<pre>_<post>.csv`` (one row per cell and published value) and, with ``--figure``,
``..._cells.png``. Published values live in ``PUBLISHED`` below; add one with its citation and the sentence it comes
from. Needs ``case_series.py`` and the scripts it imports in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from case_series import MIN_LINKED, series
from compare_cell_class import get_all
from convergence import MIN_SECTIONS
from odata_snapshot import Snapshot


# [published]
@dataclass(frozen=True)
class Published:
    """One published value of a per-cell count: a point (low == high) or a range, with where it came from."""
    pre: str
    post: str
    low: float
    high: float
    label: str        # short label for the table and figure
    species: str
    tissue: str
    same_volume: bool  # True when the paper measured RC1 itself: agreement then is not independent
    citation: str
    doi: str
    pmid: str
    quote: str


PUBLISHED = [
    Published("RodBC", "GAC Aii", 9, 9, "Strettoi 1992", "rabbit",
              "ventral midperipheral retina, serial thin sections", False,
              "Strettoi E, Raviola E, Dacheux RF (1992) J Comp Neurol 325:152-168",
              "10.1002/cne.903250203", "1460111",
              "In ventral, midperipheral retina, about nine rod bipolar cells converge onto a single AII amacrine"),
    Published("RodBC", "GAC Aii", 9, 17, "Marc 2014", "rabbit", "RC1, five AII cells", True,
              "Marc RE, Anderson JR, Jones BW, Sigulinsky CL, Lauritzen JS (2014) Front Neural Circuits 8:104",
              "10.3389/fncir.2014.00104", "25237297",
              "the five AII cells contact between 9 and 17 rod bipolar cells (11.8 ± 3.3 SD, 0.28 coefficient of "
              "variation, CV)"),
]
# [/published]


# [compare]
def where(fewest: float, most: float, low: float, high: float) -> str:
    """Where a cell's fewest-to-most range lies against a published point or range."""
    if fewest > high:
        return "above"
    if most < low:
        return "below"
    return "includes"


def compare(cells: pd.DataFrame, published: list[Published]) -> pd.DataFrame:
    """One row per cell and published value: the cell's count and range, the value, and where the range lies."""
    rows = []
    counts = cells[["Partners", "Fewest", "Most", "OffEdge"]].astype(int)
    for value in published:
        for cell, row in counts.iterrows():
            rows.append({"Cell": cell, "Partners": row["Partners"], "Fewest": row["Fewest"], "Most": row["Most"],
                         "OffEdge": row["OffEdge"], "Source": value.label,
                         "Published": f"{value.low:g}" if value.low == value.high else f"{value.low:g}-{value.high:g}",
                         "Range": where(row["Fewest"], row["Most"], value.low, value.high),
                         "Count": where(row["Partners"], row["Partners"], value.low, value.high),
                         "Species": value.species, "Same volume": value.same_volume, "DOI": value.doi})
    return pd.DataFrame(rows)
# [/compare]


def draw(cells: pd.DataFrame, published: list[Published], names: tuple[str, str], path: Path) -> None:
    """One row per cell (dot = count, line = fewest to most) with each published value as a band or a line."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    order = cells.sort_values("Partners")
    n = len(order)
    top = n + len(published) - 0.5 + 0.6  # published rows at n + 0.5, n + 1.5, ...; 0.6 above the last
    fig, ax = plt.subplots(figsize=(7, 1.4 + 0.7 * (n + len(published) + 0.5)), dpi=150)
    y = list(range(n))
    labels = [f"Cell {cell}" + (f"\n{k} off the edge" if k else "") for cell, k in order["OffEdge"].items()]
    for i, value in enumerate(published):
        row = n + 0.5 + i  # published rows sit above the cells, after a small gap
        name = f"{value.label}, {value.species}" + (" (RC1)" if value.same_volume else "")
        labels.append(name)
        y.append(row)
        if value.low == value.high:  # a point: a diamond, and a dashed line down through the cells
            ax.axvline(value.low, ymax=(row + 0.6) / (top + 0.6), color="#000000", linestyle="--",
                       linewidth=1.2)
            ax.plot(value.low, row, "D", color="#000000", markersize=9)
        else:  # a range: a bar, and a hatched band down through the cells
            ax.fill_betweenx([-0.6, row], value.low, value.high, facecolor="none", edgecolor="#b0b0b0",
                             hatch="//", linewidth=0)
            ax.hlines(row, value.low, value.high, color="#000000", linewidth=3)
            ax.plot([value.low, value.high], [row, row], "|", color="#000000", markersize=14, markeredgewidth=2)
    ax.hlines(y[:n], order["Fewest"], order["Most"], color="#555555", linewidth=3, label="Fewest to most it could be")
    ax.plot(order["Partners"], y[:n], "o", color="#1f5fa8", markersize=10, label="Linked partners (the count)")
    ax.set_yticks(y, labels, fontsize=12)
    ax.set_xlabel(f"{names[0]} cells converging on each {names[1]} cell", fontsize=12)
    ax.tick_params(axis="x", labelsize=11)
    ax.set_xlim(0, max(order["Most"].max(), max(v.high for v in published)) * 1.08 + 1)
    ax.set_ylim(-0.6, top)
    ax.grid(axis="x", color="#dddddd")
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False, fontsize=11)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--pre", default="RodBC", help="presynaptic class label (default RodBC)")
    parser.add_argument("--post", default="GAC Aii", help='postsynaptic class label (default "GAC Aii")')
    parser.add_argument("--min-sections", type=int, default=MIN_SECTIONS,
                        help=f"fewest sections a cell spans (default {MIN_SECTIONS})")
    parser.add_argument("--min-linked", type=float, default=MIN_LINKED,
                        help=f"share of postsynaptic sites linked, %% (default {MIN_LINKED})")
    parser.add_argument("--snapshot", type=Path, help="read a saved snapshot folder instead of the service")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the cells beside the published values")
    args = parser.parse_args()
    published = [v for v in PUBLISHED if v.pre == args.pre and v.post == args.post]
    if not published:
        parser.error(f"no published value for {args.pre} -> {args.post} in PUBLISHED; add one with its citation")
    fetch = Snapshot(args.snapshot).get_all if args.snapshot else get_all
    try:
        cells = series(args.pre, args.post, args.min_sections, args.min_linked, fetch=fetch)
    except ValueError as error:
        parser.error(str(error))
    if cells.empty:
        parser.error(f"no {args.post} cell spans {args.min_sections} sections with {args.min_linked:g} % linked")
    table = compare(cells, published)
    stem = "rc1_published_" + "_".join(re.sub(r"[^A-Za-z0-9]+", "", n) for n in (args.pre, args.post))
    args.out.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.out / f"{stem}.csv", index=False)
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(table.drop(columns=["DOI", "Species"]).to_string(index=False))
    print()
    for value in published:
        rows = table[table["Source"] == value.label]
        counts = rows["Range"].value_counts()
        tissue = "same volume, not independent" if value.same_volume else "independent tissue"
        print(f"{value.label} ({value.species}, {tissue}): {counts.get('includes', 0)} of {len(rows)} cells' ranges "
              f"include it, {counts.get('above', 0)} above, {counts.get('below', 0)} below")
    print(f"wrote {stem}.csv in {args.out}")
    if args.figure:
        draw(cells, published, (args.pre, args.post), args.out / f"{stem}_cells.png")
        print(f"wrote {stem}_cells.png")


if __name__ == "__main__":
    main()
