"""Compare a median count between two classes with tracing extent as a covariate, by quantile regression.

Reads Viking's public, read-only OData service for RC1; no account is needed. The cells and counts are those of
``band_median_perm.class_cells``: for every whole cell of two classes (``--a``, ``--b``), the partner-class cells
(``--partner``) with a linked synapse onto it (``--side post``, extent = locations drawn on the cell) or that it
reaches (``--side pre``, extent = output synapses drawn). Instead of cutting the cells into bands of extent, it fits
one median regression (quantile regression at ``--quantile``, 0.5 by default) over all of them:

    count ~ class + log10(extent)

The ``class`` coefficient is the difference between the two classes' medians at equal extent, with the extent
effect assumed to be the same straight line on a log scale for both classes. The script also fits:

* ``unadjusted``: ``count ~ class``, the plain difference of the medians, for comparison;
* ``interaction``: ``count ~ class * log10(extent)``, whose ``class:extent`` coefficient tests that assumption (a
  different slope per class); its ``class`` coefficient is the difference at the median extent of the pooled cells,
  its slope is class B's, and class A's slope is that plus ``class:extent``.

Confidence intervals come from a bootstrap of cells, resampled within each class (``BOOTSTRAP`` times, fixed seed),
because counts tie and the usual standard errors of quantile regression assume a continuous outcome. With ties
the fitted median is not always unique; the solver returns one of the equally good fits. The p-value is
twice the smaller share of bootstrap differences on either side of 0.

Usage::

    python quantile_regression_compare.py --a "GAC Aii" --b "yAC Ai" --partner RodBC --out . --figure

writes ``rc1_quantile_regression_<a>_<b>_<partner>_<side>.csv`` (one row per model) and ``..._cells.csv`` (one row
per whole cell) and, with ``--figure``, ``....png``. Takes about a minute. Needs ``requests``, ``numpy``, ``pandas``
and ``scipy`` (``matplotlib`` too for ``--figure``) and ``band_median_perm.py``, ``convergence.py``,
``compare_cell_class.py``, ``partner_classes.py``, ``connectivity_matrix.py`` and ``motifs.py`` in the same folder.
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

from band_median_perm import SIDES, class_cells
from convergence import MIN_SECTIONS

BOOTSTRAP = 2_000
SEED = 1
#: Fewest cells per class for a fit; below this the bootstrap resamples too few distinct cells to mean much.
MIN_CELLS = 8


# [fit]
def design(cells: pd.DataFrame, extent: str, a_name: str, model: str, centre: float) -> np.ndarray:
    """Columns: intercept, class (1 for class A), and for the adjusted models log10(extent) minus ``centre``."""
    is_a = (cells["Class"] == a_name).to_numpy(float)
    columns = [np.ones(len(cells)), is_a]
    if model != "unadjusted":
        x = np.log10(cells[extent].to_numpy(float)) - centre  # centred: the class term is the difference there
        columns.append(x)
        if model == "interaction":
            columns.append(is_a * x)
    return np.column_stack(columns)


def fit(cells: pd.DataFrame, measure: str, extent: str, a_name: str, model: str, q: float, centre: float) -> np.ndarray:
    """Quantile-regression coefficients: intercept, class, then extent and class:extent where the model has them.

    Solved exactly as a linear programme: minimise q x (residuals above the line) + (1 - q) x (residuals below)."""
    from scipy.optimize import linprog

    y = cells[measure].to_numpy(float)
    x = design(cells, extent, a_name, model, centre)
    n, p = x.shape
    cost = np.concatenate([np.zeros(p), np.full(n, q), np.full(n, 1 - q)])
    bounds = [(None, None)] * p + [(0, None)] * (2 * n)
    solved = linprog(cost, A_eq=np.hstack([x, np.eye(n), -np.eye(n)]), b_eq=y, bounds=bounds, method="highs")
    return solved.x[:p]


def bootstrap(cells: pd.DataFrame, measure: str, extent: str, a_name: str, model: str, q: float, centre: float,
              n: int = BOOTSTRAP, seed: int = SEED) -> np.ndarray:
    """Coefficients refitted on ``n`` resamples of the cells, each class resampled within itself."""
    rng = np.random.default_rng(seed)
    groups = [np.flatnonzero((cells["Class"] == name).to_numpy()) for name in cells["Class"].unique()]
    draws = []
    for _ in range(n):
        rows = np.concatenate([rng.choice(g, len(g)) for g in groups])
        draws.append(fit(cells.iloc[rows], measure, extent, a_name, model, q, centre))
    return np.array(draws)


def compare(cells: pd.DataFrame, measure: str, extent: str, a_name: str, q: float = 0.5,
            n: int = BOOTSTRAP) -> pd.DataFrame:
    """One row per model: the class difference at equal extent, its 95 % bootstrap interval and p-value, and the
    extent slope (and class:extent slope) with their intervals."""
    centre = float(np.log10(cells[extent]).median())
    rows = []
    for model in ("unadjusted", "adjusted", "interaction"):
        est = fit(cells, measure, extent, a_name, model, q, centre)
        boot = bootstrap(cells, measure, extent, a_name, model, q, centre, n)
        row = {"Model": model, "Difference": est[1],
               "Difference low": np.percentile(boot[:, 1], 2.5), "Difference high": np.percentile(boot[:, 1], 97.5),
               "p": min(1.0, 2 * min((boot[:, 1] <= 0).mean(), (boot[:, 1] >= 0).mean()))}
        if model != "unadjusted":
            row.update({"Slope per 10x extent": est[2], "Slope low": np.percentile(boot[:, 2], 2.5),
                        "Slope high": np.percentile(boot[:, 2], 97.5)})
        if model == "interaction":
            row.update({"Class:extent": est[3], "Class:extent low": np.percentile(boot[:, 3], 2.5),
                        "Class:extent high": np.percentile(boot[:, 3], 97.5)})
        rows.append(row)
    table = pd.DataFrame(rows)
    numbers = table.columns.drop("Model")
    table[numbers] = table[numbers].round(3) + 0.0  # + 0.0 turns -0.0 into 0.0
    return table
# [/fit]


def draw(cells: pd.DataFrame, measure: str, extent: str, names: tuple[str, str], partner: str, side: str, q: float,
         path: Path) -> None:
    """One point per cell against its extent, class by colour and marker, in two panels one above the other: the
    adjusted model's lines (one slope for both classes) and the interaction model's (a slope per class). A line is
    solid over the extent range its class's cells cover and dotted where it is extrapolated."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter, MaxNLocator

    centre = float(np.log10(cells[extent]).median())
    span = np.log10([cells[extent].min(), cells[extent].max()])
    fitted = "median" if q == 0.5 else f"quantile {q:g}"
    fig, axes = plt.subplots(2, 1, figsize=(8, 11.5), sharex=True)  # top-to-bottom: readable at 768 px
    for ax, model, title in ((axes[0], "adjusted", "one extent slope for both classes (adjusted)"),
                             (axes[1], "interaction", "a slope per class (interaction)")):
        est = fit(cells, measure, extent, names[0], model, q, centre)
        rng = np.random.default_rng(SEED)  # same jitter in both panels
        for name, colour, marker, style in ((names[0], "#0072B2", "o", "-"), (names[1], "#D55E00", "s", "--")):
            kept = cells[cells["Class"] == name]
            jitter = rng.uniform(-0.15, 0.15, len(kept))  # counts are whole numbers; spread ties apart
            ax.scatter(kept[extent], kept[measure] + jitter, s=42, alpha=0.8, marker=marker, color=colour,
                       edgecolors="black", linewidths=0.4, label=f"{name} cells")
            is_a = name == names[0]
            level = est[0] + est[1] * is_a
            slope = est[2] + (est[3] * is_a if model == "interaction" else 0)
            own = np.log10([kept[extent].min(), kept[extent].max()])
            for lo, hi, ls in ((span[0], own[0], ":"), (own[0], own[1], style), (own[1], span[1], ":")):
                if hi > lo:
                    x = np.linspace(lo, hi, 50)
                    ax.plot(10 ** x, level + slope * (x - centre), color=colour, ls=ls, lw=2.5 if ls != ":" else 1.5)
        ax.axhline(0, color="#999999", lw=0.8)
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_ylabel(f"{partner} cells onto one cell" if side == "post" else f"{partner} cells reached by one cell")
        ax.set_title(title, fontsize=13, loc="left")
        ax.spines[["top", "right"]].set_visible(False)
    axes[1].set_xscale("log")
    axes[1].xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
    axes[1].xaxis.set_minor_formatter(FuncFormatter(lambda value, _: f"{value:g}" if str(int(value))[0] in "25" else ""))
    what = "locations drawn on the cell" if side == "post" else "output synapses drawn on the cell"
    axes[1].set_xlabel(f"{what} (log scale)")
    axes[0].legend(frameon=False, loc="upper left", fontsize=11,
                   title=f"lines: fitted {fitted}\ndotted: beyond the class's cells", title_fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--a", default="GAC Aii", help='first class label (default "GAC Aii")')
    parser.add_argument("--b", default="yAC Ai", help='second class label (default "yAC Ai")')
    parser.add_argument("--partner", default="RodBC", help="partner class label (default RodBC)")
    parser.add_argument("--side", choices=sorted(SIDES), default="post",
                        help="post: count partners onto each cell (default); pre: partners each cell reaches")
    parser.add_argument("--quantile", type=float, default=0.5, help="quantile fitted (default 0.5, the median)")
    parser.add_argument("--min-sections", type=int, default=MIN_SECTIONS,
                        help=f"fewest sections a whole cell spans (default {MIN_SECTIONS})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the cells and fitted lines")
    args = parser.parse_args()
    if not 0 < args.quantile < 1:
        parser.error("--quantile must be between 0 and 1, e.g. 0.5 for the median")
    names, (measure, extent) = (args.a, args.b), SIDES[args.side]
    try:
        cells = class_cells(args.a, args.b, args.partner, args.side, args.min_sections)
    except ValueError as error:
        parser.error(str(error))
    cells = cells[cells[extent] > 0]  # log10 needs some extent; a whole cell always has locations
    counts = cells["Class"].value_counts()
    if min(counts.get(args.a, 0), counts.get(args.b, 0)) < MIN_CELLS:
        parser.error(f"whole cells per class: {counts.to_dict()}; each class needs {MIN_CELLS} or more")
    table = compare(cells, measure, extent, args.a, args.quantile)
    args.out.mkdir(parents=True, exist_ok=True)
    stem = "rc1_quantile_regression_" + "_".join(re.sub(r"[^A-Za-z0-9]+", "", n)
                                                 for n in (args.a, args.b, args.partner, args.side))
    table.to_csv(args.out / f"{stem}.csv", index=False)
    cells.to_csv(args.out / f"{stem}_cells.csv")
    ranges = cells.groupby("Class")[extent].agg(["count", "min", "median", "max"])
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(ranges.to_string())
        print(table.to_string(index=False))
    print(f"wrote {stem}.csv and {stem}_cells.csv in {args.out}")
    if args.figure:
        draw(cells, measure, extent, names, args.partner, args.side, args.quantile, args.out / f"{stem}.png")
        print(f"wrote {stem}.png")


if __name__ == "__main__":
    main()
