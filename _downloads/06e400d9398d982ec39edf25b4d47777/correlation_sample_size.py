"""Estimate how many cells a correlation between two per-cell counts needs, by simulation from RC1's AII cells.

Reads Viking's public, read-only OData service for RC1; no account is needed. The example is the question of
``aii_partner_tradeoff.py``: do AII amacrine cells (``GAC Aii``) with more linked gap junctions with one ON cone
bipolar class have fewer with another, at equal tracing extent? The script takes RC1's AII cells as they are (their
locations and their linked gap-junction counts with the two classes, ``aii_partner_tradeoff.partner_counts``) and
simulates studies of ``n`` cells in which the two counts have a known true correlation given extent:

* each simulated cell takes the locations of a real AII cell, drawn with replacement;
* its two **residuals** (log(1 + count) above or below the line on log10(locations) that RC1's cells fit,
  ``aii_partner_tradeoff.residuals``) are drawn from RC1's own residuals of each class, joined with a Gaussian
  copula of the chosen rank correlation;
* its two counts are the line plus the residual, back on the count scale and rounded to whole gap junctions;
* the study is then tested as on the trade-off page: lines refitted, Spearman's correlation of the residuals,
  p < 0.05 (two-sided, from the t approximation for speed; the trade-off page uses a permutation test).

The share of studies with p < 0.05 is the power. With a true correlation of 0 it is the false-positive rate; the
script gives it for the raw counts too, to show what leaving extent in does.

* ``templates()``: RC1's cells, fitted lines and residuals for two classes;
* ``simulate()``: power per true correlation and number of cells;
* ``cells_needed()``: the fewest simulated cells reaching ``TARGET`` power, beside the textbook formula.

Usage::

    python correlation_sample_size.py --pair CBb6 CBb3n --out . --figure

prints the power at RC1's current number of cells and the cells needed, and writes
``rc1_aii_correlation_<first>_<second>_power.csv`` (one row per correlation and number of cells),
``..._cells_needed.csv`` and, with ``--figure``, ``..._power.png``. Takes about a minute, most of it reading RC1.
Needs ``requests``, ``numpy``, ``pandas`` and ``scipy`` (``matplotlib`` too for ``--figure``), with
``aii_partner_tradeoff.py``, ``partner_classes.py`` and ``compare_cell_class.py`` in the same folder. Python 3.10 or
later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from aii_partner_tradeoff import MIN_LOCATIONS, partner_counts, residuals
from compare_cell_class import class_cells

#: True rank correlations of the two residuals to simulate (negative: a trade-off). 0 gives false positives.
CORRELATIONS = (0.0, -0.2, -0.3, -0.4, -0.5)
#: Cells per simulated study.
CELLS = (10, 15, 20, 25, 30, 35, 40, 50, 60, 70, 80, 90, 100, 120, 150, 200)
#: Simulated studies per correlation and number of cells.
STUDIES = 2000
#: Significance level of each test, and the power a study should reach.
ALPHA, TARGET = 0.05, 0.8
SEED = 1


# [templates]
def templates(table: pd.DataFrame, first: str, second: str) -> dict:
    """RC1's cells as the simulation's templates: locations, and per class the fitted line and the residuals."""
    x = table["Locations"].to_numpy(float)
    out = {"locations": x}
    for name in (first, second):
        y = table[name].to_numpy(float)
        slope, intercept = np.polyfit(np.log10(x), np.log1p(y), 1)
        out[name] = {"slope": slope, "intercept": intercept, "residuals": np.sort(residuals(x, y))}
    return out
# [/templates]


def _row_spearman(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Spearman's correlation of each row of ``a`` with the same row of ``b`` (average ranks for ties)."""
    ra, rb = stats.rankdata(a, axis=1), stats.rankdata(b, axis=1)
    ra -= ra.mean(axis=1, keepdims=True)
    rb -= rb.mean(axis=1, keepdims=True)
    denominator = np.sqrt((ra ** 2).sum(axis=1) * (rb ** 2).sum(axis=1))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(denominator > 0, (ra * rb).sum(axis=1) / denominator, 0.0)


def _row_residuals(lx: np.ndarray, ly: np.ndarray) -> np.ndarray:
    """``ly`` minus its least-squares line on ``lx``, refitted in every row (one row per study)."""
    dx = lx - lx.mean(axis=1, keepdims=True)
    dy = ly - ly.mean(axis=1, keepdims=True)
    slope = (dx * dy).sum(axis=1, keepdims=True) / np.maximum((dx ** 2).sum(axis=1, keepdims=True), 1e-12)
    return dy - slope * dx


def _p_value(rho: np.ndarray, n: int) -> np.ndarray:
    """Two-sided p of Spearman's correlation from the t approximation with ``n - 2`` degrees of freedom."""
    rho = np.clip(rho, -0.999999, 0.999999)
    t = rho * np.sqrt((n - 2) / (1 - rho ** 2))
    return 2 * stats.t.sf(np.abs(t), n - 2)


# [simulate]
def simulated_counts(template: dict, first: str, second: str, rank_correlation: float, studies: int, n: int,
                     rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """``studies`` x ``n`` simulated cells: locations and the two counts, with the given true rank correlation of
    the residuals (Gaussian copula on RC1's residuals of each class)."""
    latent = 2 * np.sin(np.pi * rank_correlation / 6)  # normal correlation whose rank correlation is the target
    x = rng.choice(template["locations"], size=(studies, n))
    z1 = rng.standard_normal((studies, n))
    z2 = latent * z1 + np.sqrt(1 - latent ** 2) * rng.standard_normal((studies, n))
    counts = []
    for name, z in ((first, z1), (second, z2)):
        fit = template[name]
        residual = np.quantile(fit["residuals"], stats.norm.cdf(z))  # RC1's spread of this class, any shape
        log_count = fit["intercept"] + fit["slope"] * np.log10(x) + residual
        counts.append(np.clip(np.rint(np.expm1(log_count)), 0, None))
    return x, counts[0], counts[1]


def simulate(template: dict, first: str, second: str, correlations=CORRELATIONS, cells=CELLS,
             studies: int = STUDIES, seed: int = SEED) -> pd.DataFrame:
    """Power (share of studies with p < ALPHA) per true correlation and cells, for the test given extent and for
    the raw counts."""
    rng = np.random.default_rng(seed)
    rows = []
    for correlation in correlations:
        for n in cells:
            x, a, b = simulated_counts(template, first, second, correlation, studies, n, rng)
            lx = np.log10(x)
            given_extent = _row_spearman(_row_residuals(lx, np.log1p(a)), _row_residuals(lx, np.log1p(b)))
            raw = _row_spearman(a, b)
            rows.append({"Correlation": correlation, "Cells": n,
                         "Power": float(np.mean(_p_value(given_extent, n) < ALPHA)),
                         "Median rho": float(np.median(given_extent)),
                         "Raw counts p < 0.05": float(np.mean(_p_value(raw, n) < ALPHA))})
    return pd.DataFrame(rows)
# [/simulate]


def realised(template: dict, first: str, second: str, correlation: float, seed: int = SEED) -> float:
    """The rank correlation of the residuals in one very large simulated study: the target after rounding."""
    x, a, b = simulated_counts(template, first, second, correlation, 1, 50_000, np.random.default_rng(seed))
    lx = np.log10(x)
    return float(_row_spearman(_row_residuals(lx, np.log1p(a)), _row_residuals(lx, np.log1p(b)))[0])


def cells_needed(power: pd.DataFrame, target: float = TARGET) -> pd.DataFrame:
    """Per true correlation: the fewest simulated cells with ``target`` power, and the textbook formula's number
    (Bonett and Wright 2000, for Spearman's correlation: (1 + r^2 / 2) ((z_a + z_b) / atanh(r))^2 + 3)."""
    z = stats.norm.ppf(1 - ALPHA / 2) + stats.norm.ppf(target)
    rows = []
    for correlation, mine in power[power["Correlation"] != 0].groupby("Correlation", sort=False):
        reached = mine[mine["Power"] >= target]["Cells"]
        r = abs(correlation)
        rows.append({"Correlation": correlation,
                     "Cells needed (simulation)": int(reached.min()) if len(reached) else pd.NA,
                     "Cells needed (formula)": int(np.ceil((1 + r ** 2 / 2) * (z / np.arctanh(r)) ** 2 + 3))})
    return pd.DataFrame(rows).set_index("Correlation").astype("Int64")


def draw(power: pd.DataFrame, first: str, second: str, now: int, path: Path) -> None:
    """Top: power against cells for each true correlation. Bottom: false positives, given extent and raw."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    cells = [n for n in sorted(set(power["Cells"])) if n in (10, 15, 20, 30, 40, 50, 70, 100, 150, 200)]
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8, 11), gridspec_kw={"height_ratios": [3, 2]})
    styles = (("#0072B2", "o", "-"), ("#D55E00", "s", "--"), ("#009E73", "^", "-."), ("#CC79A7", "D", ":"))
    for correlation, (colour, marker, line) in zip([c for c in power["Correlation"].unique() if c != 0], styles):
        mine = power[power["Correlation"] == correlation]
        top.plot(mine["Cells"], mine["Power"], line, color=colour, marker=marker, ms=6, lw=2,
                 label=f"true rho {correlation:+.1f}")
    top.axhline(TARGET, color="0.5", lw=1, ls="--")
    top.axvline(now, color="0.3", lw=1, ls=":")
    top.annotate(f"RC1 now: {now} cells", (now, 0.03), xytext=(4, 0), textcoords="offset points", fontsize=11)
    top.set_ylabel("power (share of studies\nwith p < 0.05)")
    top.set_ylim(0, 1.02)
    top.set_title(f"AII cells: {first} against {second} gap junctions,\ngiven tracing extent", fontsize=13)
    top.legend(frameon=False, loc="upper left")

    zero = power[power["Correlation"] == 0]
    bottom.plot(zero["Cells"], zero["Power"], "-", color="#0072B2", marker="o", ms=6, lw=2, label="given extent")
    bottom.plot(zero["Cells"], zero["Raw counts p < 0.05"], "--", color="#D55E00", marker="s", ms=6, lw=2,
                label="raw counts")
    bottom.axhline(ALPHA, color="0.5", lw=1, ls="--")
    bottom.set_ylabel("false positives\n(true rho 0)")
    bottom.set_ylim(0, 1.02)
    bottom.legend(frameon=False, loc="center right")
    for ax in (top, bottom):
        ax.set_xscale("log")
        ax.set_xticks(cells, [str(n) for n in cells])
        ax.minorticks_off()
        ax.set_xlabel("AII cells in the study (log scale)")
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--pair", nargs=2, default=["CBb6", "CBb3n"], metavar=("FIRST", "SECOND"),
                        help="two partner class labels (default CBb6 CBb3n)")
    parser.add_argument("--min-locations", type=int, default=MIN_LOCATIONS,
                        help=f"leave out AII cells with fewer locations (default {MIN_LOCATIONS})")
    parser.add_argument("--figure", action="store_true", help="also draw the power curves")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    first, second = args.pair
    for name in (first, second):
        if class_cells(name).empty:
            parser.error(f"no cell is labelled {name!r}; labels must match exactly, including case and spaces")
    table = partner_counts([first, second], args.min_locations)
    if len(table) < 10:
        parser.error(f"{len(table)} AII cells have {args.min_locations} locations or more; the simulation needs 10")
    template = templates(table, first, second)
    cells = tuple(sorted(set(CELLS) | {len(table)}))
    power = simulate(template, first, second, cells=cells)
    needed = cells_needed(power[power["Cells"].isin(CELLS)])
    needed.insert(0, "Realised rho", [round(realised(template, first, second, c), 2) for c in needed.index])

    args.out.mkdir(parents=True, exist_ok=True)
    stem = f"rc1_aii_correlation_{first}_{second}"
    power.round(4).to_csv(args.out / f"{stem}_power.csv", index=False)
    needed.to_csv(args.out / f"{stem}_cells_needed.csv")
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(f"{len(table)} AII cells with {args.min_locations} locations or more; {STUDIES} studies per point.")
        now = power[power["Cells"] == len(table)].set_index("Correlation")
        print(f"Power with RC1's {len(table)} cells, by true correlation:")
        print(now[["Power", "Median rho"]].round(2).to_string())
        print(f"Cells needed for {TARGET:.0%} power:")
        print(needed.to_string())
        zero = power[power["Correlation"] == 0].set_index("Cells")
        print("False positives with no true correlation (given extent, raw counts):")
        print(zero[["Power", "Raw counts p < 0.05"]].round(3).to_string())
    print(f"wrote {stem}_power.csv and {stem}_cells_needed.csv in {args.out}")
    if args.figure:
        draw(power[power["Cells"].isin(CELLS)], first, second, len(table), args.out / f"{stem}_power.png")
        print(f"wrote {stem}_power.png")


if __name__ == "__main__":
    main()
