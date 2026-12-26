"""Plot each RC1 AII amacrine cell's gap-junction density against its tracing extent, with a fitted trend.

Reads Viking's public, read-only OData service for RC1 through ``gap_junction_density.py``; no account is needed.
For every cell labelled ``GAC Aii`` (or the cells given with ``--cell``) it takes the ``all`` scope row: gap junctions
per µm of the cell's cable (self gap junctions left out) and those linked to another AII cell. Cells with less than
``MIN_CABLE_UM`` of cable are left out: a few gap junctions on a short piece give a density that is mostly noise.

For each density the script fits a straight line against the logarithm of the cell's locations (its tracing extent)
and draws the line with a 95 % band from a bootstrap over cells (``N_BOOT`` resamples; each resample draws cells, not
gap junctions). It prints the slope per tenfold more locations with its 95 % interval and Spearman's rank
correlation, and writes each cell's residual: its density minus the trend's at its own extent. A residual compares a
cell with AII cells traced as far as it was.

Usage::

    python aii_coupling_extent_figure.py --out . --figure
    python aii_coupling_extent_figure.py --table rc1_GAC_Aii_gj_density.csv --out . --figure

The first runs ``gap_junction_density.py`` for the whole class (about four minutes); the second reuses its table
(made with ``--partner "GAC Aii"``). Writes ``rc1_aii_coupling_extent.csv`` (one row per cell, with residuals) and
with ``--figure`` ``rc1_aii_coupling_extent.png``. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too
for ``--figure``) and the scripts ``gap_junction_density.py`` needs, in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import class_cells
from gap_junction_density import run
from stats_common import CI_HIGH_PCT, CI_LOW_PCT

LABEL = "GAC Aii"
#: Cells with less cable than this (µm) are left out of the fit and the figure.
MIN_CABLE_UM = 100.0
#: Bootstrap resamples of cells for the trend's 95 % band and the slope's interval.
N_BOOT = 2000
#: The two densities, with their names in the figure: Okabe-Ito colour and marker (colour and shape both differ).
MEASURES = {"GapJunctions /um": ("every gap junction", "#0072B2", "o"),
            f"To {LABEL} /um": ("linked to another AII cell", "#D55E00", "s")}


# [cells]
def aii_cells(table: pd.DataFrame, min_cable: float = MIN_CABLE_UM) -> pd.DataFrame:
    """One row per cell (scope ``all``) with at least ``min_cable`` µm of cable; densities per 100 µm."""
    cells = table[(table["Scope"] == "all") & (table["Cable_um"] >= min_cable)].set_index("Cell")
    out = cells[["Cable_um", "Locations", "GapJunctions", "Linked %"]].copy()
    for measure in MEASURES:
        out[measure.replace("/um", "/100um")] = 100 * cells[measure]
    return out
# [/cells]


# [trend]
def trend(x: np.ndarray, y: np.ndarray, grid: np.ndarray, rng: np.random.Generator, n_boot: int = N_BOOT):
    """Least-squares line of ``y`` on ``log10(x)``: (slope, slope 95 % interval, line on ``grid``, band low, band
    high), the interval and band from resampling the points (cells) with replacement."""
    lx = np.log10(x)
    slope, intercept = np.polyfit(lx, y, 1)
    lines, slopes = [], []
    for _ in range(n_boot):
        pick = rng.integers(0, len(x), len(x))
        if np.ptp(lx[pick]) == 0:
            continue
        b, a = np.polyfit(lx[pick], y[pick], 1)
        slopes.append(b)
        lines.append(a + b * np.log10(grid))
    low, high = np.percentile(lines, [CI_LOW_PCT, CI_HIGH_PCT], axis=0)
    return slope, tuple(np.percentile(slopes, [CI_LOW_PCT, CI_HIGH_PCT])), intercept + slope * np.log10(grid), low, high


def fit_all(cells: pd.DataFrame, seed: int = 1) -> tuple[pd.DataFrame, dict]:
    """Per density: slope per tenfold locations with its interval, Spearman's rho; adds each cell's residual."""
    rng = np.random.default_rng(seed)
    x = cells["Locations"].to_numpy(float)
    grid = np.geomspace(x.min(), x.max(), 60)
    rows, lines = [], {}
    for measure in MEASURES:
        column = measure.replace("/um", "/100um")
        y = cells[column].to_numpy(float)
        slope, (s_low, s_high), line, low, high = trend(x, y, grid, rng)
        lines[measure] = (grid, line, low, high)
        fitted = np.interp(np.log10(x), np.log10(grid), line)
        cells[f"{column} residual"] = np.round(y - fitted, 2)
        rows.append({"Density": column, "Cells": len(cells), "Slope per 10x locations": round(slope, 2),
                     "Slope 95% CI": f"{s_low:.2f} to {s_high:.2f}",
                     "Spearman rho": round(cells["Locations"].rank().corr(cells[column].rank()), 2)})
    return pd.DataFrame(rows).set_index("Density"), lines
# [/trend]


def draw(cells: pd.DataFrame, lines: dict, path: Path) -> None:
    """One panel: a point per cell for each density against locations (log axis), each with its trend and band."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 6))
    for measure, (name, colour, marker) in MEASURES.items():
        column = measure.replace("/um", "/100um")
        grid, line, low, high = lines[measure]
        ax.fill_between(grid, low, high, color=colour, alpha=0.18, linewidth=0)
        ax.plot(grid, line, color=colour, linewidth=2.2, linestyle="-" if marker == "o" else "--")
        ax.scatter(cells["Locations"], cells[column], s=46, marker=marker, color=colour, edgecolors="black",
                   linewidths=0.5, alpha=0.9, label=f"{name} (line: trend, band: 95 %)")
    ax.set_xscale("log")
    ax.set_xlabel("locations on the cell (tracing extent, log scale)")
    ax.set_ylabel("gap junctions per 100 µm of cable")
    ax.set_ylim(bottom=-0.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--table", type=Path, help="reuse a gap_junction_density.py table made with --partner 'GAC Aii'")
    parser.add_argument("--cell", type=int, action="append", help="only these AII cells; repeat for more")
    parser.add_argument("--min-cable", type=float, default=MIN_CABLE_UM,
                        help=f"leave out cells with less cable than this, in µm (default {MIN_CABLE_UM:g})")
    parser.add_argument("--figure", action="store_true", help="also draw rc1_aii_coupling_extent.png")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    if args.table:
        table = pd.read_csv(args.table)
    else:
        table = run(args.cell or class_cells(LABEL).index.tolist(), partner=LABEL)
    if f"To {LABEL} /um" not in table.columns:
        parser.error(f"the table has no 'To {LABEL} /um' column; make it with --partner \"{LABEL}\"")
    cells = aii_cells(table, args.min_cable)
    if len(cells) < 3:
        parser.error(f"{len(cells)} cells have {args.min_cable:g} µm of cable or more; a trend needs at least 3")
    summary, lines = fit_all(cells)
    args.out.mkdir(parents=True, exist_ok=True)
    cells.to_csv(args.out / "rc1_aii_coupling_extent.csv")
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(summary.to_string())
    print(f"wrote {args.out / 'rc1_aii_coupling_extent.csv'}")
    if args.figure:
        draw(cells, lines, args.out / "rc1_aii_coupling_extent.png")
        print(f"wrote {args.out / 'rc1_aii_coupling_extent.png'}")


if __name__ == "__main__":
    main()
