"""Test whether RC1's AII amacrine cells trade one gap-junction partner class for another at equal tracing extent.

Reads Viking's public, read-only OData service for RC1; no account is needed. For every cell labelled ``GAC Aii``
with at least ``--min-locations`` locations it counts the linked gap junctions with each class of a ``--pair``
(``partner_classes.py``; links to the same cell left out) and takes the cell's locations as its tracing extent
(``compare_cell_class.tracing_extent``). A cell traced further has more of both, which alone makes the two counts
rise together, so the script removes extent first:

* **residuals**: for each class, a least-squares line of log(1 + count) on log10(locations); a cell's residual is
  how many more (above 0) or fewer gap junctions with that class it has than AII cells traced as far;
* **partial correlation**: Spearman's rank correlation of the two residuals over cells. A trade-off (more of one
  class, fewer of the other) gives a negative value;
* **permutation test**: the residuals of one class shuffled over cells ``N_PERM`` times; p is the share of shuffles
  with a correlation at least as far from 0 as the observed (two-sided);
* **bootstrap interval**: cells resampled ``N_BOOT`` times, lines refitted each time; the 95 % interval of the
  partial correlation, which says how large a trade-off the data can't rule out;
* **bands**: Spearman's correlation of the raw counts within thirds of the cells by locations, a check that does
  not depend on the fitted lines.

Usage::

    python aii_partner_tradeoff.py --out .
    python aii_partner_tradeoff.py --pair CBb6 CBb3n --pair CBb5 CBb3n --out . --figure

writes ``rc1_aii_partner_counts.csv`` (one row per AII cell: locations, counts and residuals),
``rc1_aii_partner_tradeoff.csv`` (one row per pair) and with ``--figure`` ``rc1_aii_partner_tradeoff.png`` (the
first pair). Takes under a minute. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too for
``--figure``) and ``partner_classes.py`` and ``compare_cell_class.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import class_cells, tracing_extent
from partner_classes import partner_links
from stats_common import CI_HIGH_PCT, CI_LOW_PCT, PERM_TOLERANCE

LABEL = "GAC Aii"
GAP = "Gap Junction"
#: AII cells with fewer locations than this are left out: on a barely traced cell both counts are 0.
MIN_LOCATIONS = 300
#: Shuffles for the permutation test and resamples for the bootstrap interval.
N_PERM = 10_000
N_BOOT = 2_000


# [counts]
def partner_counts(classes: list[str], min_locations: int = MIN_LOCATIONS) -> pd.DataFrame:
    """One row per AII cell with ``min_locations`` or more: Locations and linked gap junctions with each class."""
    links, _ = partner_links(LABEL)
    gj = links[(links["Contact"] == GAP) & ~links["SameCell"] & links["PartnerLabel"].isin(classes)]
    counts = gj.pivot_table(index="Cell", columns="PartnerLabel", values="Child", aggfunc="count")
    cells = class_cells(LABEL).index.tolist()
    table = tracing_extent(cells)[["Locations"]].join(counts.reindex(columns=classes)).fillna(0)
    table = table[table["Locations"] >= min_locations].astype(int)
    table.index.name = "Cell"
    return table
# [/counts]


# [test]
def residuals(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """log(1 + y) minus its least-squares line on log10(x)."""
    lx, ly = np.log10(x), np.log1p(y)
    slope, intercept = np.polyfit(lx, ly, 1)
    return ly - (intercept + slope * lx)


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    """Spearman's rank correlation (average ranks for ties)."""
    ra, rb = pd.Series(a).rank().to_numpy(), pd.Series(b).rank().to_numpy()
    return float(np.corrcoef(ra, rb)[0, 1])


def tradeoff(table: pd.DataFrame, first: str, second: str, seed: int = 1) -> dict:
    """Partial rank correlation of the two classes' counts given locations, its permutation p and bootstrap 95 %
    interval, and the raw-count correlation within thirds of the cells by locations."""
    rng = np.random.default_rng(seed)
    x = table["Locations"].to_numpy(float)
    a, b = table[first].to_numpy(float), table[second].to_numpy(float)
    ra, rb = residuals(x, a), residuals(x, b)
    rho = spearman(ra, rb)
    shuffled = np.array([spearman(ra, rng.permutation(rb)) for _ in range(N_PERM)])
    p = (1 + np.sum(np.abs(shuffled) >= abs(rho) - PERM_TOLERANCE)) / (N_PERM + 1)
    boot = []
    for _ in range(N_BOOT):
        pick = rng.integers(0, len(x), len(x))
        if np.ptp(x[pick]) > 0 and np.ptp(a[pick]) > 0 and np.ptp(b[pick]) > 0:
            boot.append(spearman(residuals(x[pick], a[pick]), residuals(x[pick], b[pick])))
    low, high = np.percentile(boot, [CI_LOW_PCT, CI_HIGH_PCT])
    third = pd.qcut(table["Locations"].rank(method="first"), 3, labels=["low", "middle", "high"])
    bands = {f"rho {name} third": round(spearman(a[(third == name).to_numpy()], b[(third == name).to_numpy()]), 2)
             for name in ("low", "middle", "high")}
    return {"First": first, "Second": second, "Cells": len(x), "Cells with both": int(((a > 0) & (b > 0)).sum()),
            "rho raw": round(spearman(a, b), 2), "rho given extent": round(rho, 2),
            "95% CI": f"{low:.2f} to {high:.2f}", "p (permutation)": round(float(p), 4), **bands}
# [/test]


def draw(table: pd.DataFrame, first: str, second: str, result: dict, path: Path) -> None:
    """Top: each class's count against locations. Bottom: the two residuals against each other."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    x = table["Locations"].to_numpy(float)
    fig, (left, right) = plt.subplots(2, 1, figsize=(8, 11))  # top-to-bottom: readable at 768 px
    for name, colour, marker in ((first, "#0072B2", "o"), (second, "#D55E00", "s")):
        left.scatter(x, table[name], s=40, marker=marker, color=colour, edgecolors="black", linewidths=0.4,
                     alpha=0.85, label=f"with {name}")
    left.set_xscale("log")
    ticks = [t for t in (300, 500, 1000, 2000, 5000) if x.min() / 1.2 <= t <= x.max() * 1.2]
    left.set_xticks(ticks, [str(t) for t in ticks])
    left.minorticks_off()
    left.set_xlabel("locations on the AII cell (log scale)")
    left.set_ylabel("linked gap junctions")
    left.legend(frameon=False, loc="upper left")
    right.scatter(residuals(x, table[first].to_numpy(float)), residuals(x, table[second].to_numpy(float)), s=40,
                  color="#555555", edgecolors="black", linewidths=0.4, alpha=0.85)
    right.axhline(0, color="#999999", linewidth=0.8)
    right.axvline(0, color="#999999", linewidth=0.8)
    right.set_xlabel(f"{first} residual, log(1 + count): more (right)\nor fewer than AII cells traced as far")
    right.set_ylabel(f"{second} residual: more (up) or fewer")
    right.set_title(f"rho {result['rho given extent']:+.2f} (95 % CI {result['95% CI']}), "
                    f"p {result['p (permutation)']:.2g}", fontsize=12)
    for ax in (left, right):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--pair", nargs=2, action="append", metavar=("FIRST", "SECOND"),
                        help="two partner class labels (default CBb6 CBb3n); repeat for more pairs")
    parser.add_argument("--min-locations", type=int, default=MIN_LOCATIONS,
                        help=f"leave out AII cells with fewer locations (default {MIN_LOCATIONS})")
    parser.add_argument("--figure", action="store_true", help="also draw rc1_aii_partner_tradeoff.png (first pair)")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    pairs = args.pair or [["CBb6", "CBb3n"]]
    classes = list(dict.fromkeys(name for pair in pairs for name in pair))
    for name in classes:
        if class_cells(name).empty:
            parser.error(f"no cell is labelled {name!r}; labels must match exactly, including case and spaces")
    table = partner_counts(classes, args.min_locations)
    if len(table) < 10:
        parser.error(f"{len(table)} AII cells have {args.min_locations} locations or more; the test needs 10")
    results = [tradeoff(table, *pair) for pair in pairs]
    for name in classes:
        table[f"{name} residual"] = np.round(residuals(table["Locations"].to_numpy(float),
                                                       table[name].to_numpy(float)), 3)
    args.out.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.out / "rc1_aii_partner_counts.csv")
    summary = pd.DataFrame(results)
    summary.to_csv(args.out / "rc1_aii_partner_tradeoff.csv", index=False)
    with pd.option_context("display.width", 220, "display.max_columns", 20):
        print(f"Linked gap junctions per AII cell ({len(table)} cells with {args.min_locations} locations or more); "
              "rho < 0 means more of the first goes with fewer of the second:")
        print(summary.to_string(index=False))
    print(f"wrote rc1_aii_partner_counts.csv and rc1_aii_partner_tradeoff.csv in {args.out}")
    if args.figure:
        draw(table, *pairs[0], results[0], args.out / "rc1_aii_partner_tradeoff.png")
        print(f"wrote {args.out / 'rc1_aii_partner_tradeoff.png'}")


if __name__ == "__main__":
    main()
