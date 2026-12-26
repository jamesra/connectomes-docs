"""Test whether two RC1 cell classes stratify differently in the inner plexiform layer, with each cell as one sample.

Reads Viking's public, read-only OData service for RC1; no account is needed. Each cell's stratification profile
(the share of its IPL cable in each depth bin 0.05 of the IPL wide) comes from ``stratification.py``; only cells with
at least ``MIN_IPL_CABLE_UM`` µm of cable in the IPL are tested, as for its class profiles.

* **Whole profile.** The total variation distance between the two classes' mean profiles, each cell counted once:
  half the sum over bins of the absolute difference, the share of cable that would have to move to another depth
  to make the two means the same (0 = the same, 1 = no depth in common). It splits exactly into one part per bin.
* **Centroid.** The difference between the two classes' median centroid depths (cable-weighted mean depth per cell).
* **Spread.** The mean distance of each class's cells from their own class's mean profile; a whole-profile
  difference can come partly from one class's cells varying more than the other's.

Each p-value is the share of random relabellings of the same cells, keeping the class sizes, that give a value at
least as large (for the centroid and spread, as large in either direction).

Usage::

    python stratification_test.py --a CBb3 --b CBb3n --out . --figure

reads each cell (about a second per cell), prints the tests and writes ``rc1_<a>_vs_<b>_strata_test.csv`` (one row
per test), ``rc1_<a>_vs_<b>_strata_bins.csv`` (one row per depth bin), ``rc1_<a>_vs_<b>_strata_test_cells.csv`` (one
row per cell) and with ``--figure`` ``rc1_<a>_vs_<b>_strata_test.png``. Needs ``requests``, ``numpy`` and ``pandas``
(``matplotlib`` too for ``--figure``) and ``stratification.py`` with the scripts it reads (``compare_cell_class.py``,
``cell_skeleton.py``, ``synapse_density.py``, ``ipl_depth.py``) in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import class_cells, label_stem
from stratification import MIN_IPL_CABLE_UM, STRATUM_BIN, run

#: Random relabellings; the smallest possible p-value is 1 / (PERMUTATIONS + 1).
PERMUTATIONS = 10_000
SEED = 1


def profile_matrix(profiles: pd.DataFrame, cells: pd.DataFrame, min_cable: float) -> pd.DataFrame:
    """One row per cell with ``min_cable`` µm or more in the IPL, one column per IPL bin: the share of its cable."""
    kept = cells.index[cells["IPLCable_um"] >= min_cable]
    rows = profiles[profiles["Cell"].isin(kept) & profiles["Share"].notna()]
    return rows.pivot(index="Cell", columns="Bin", values="Share").fillna(0.0).loc[kept]


# [test]
def distance(values: np.ndarray, is_b: np.ndarray) -> np.ndarray:
    """Per bin, half the absolute difference between the two classes' mean shares; the sum is the whole distance."""
    return 0.5 * np.abs(values[is_b].mean(axis=0) - values[~is_b].mean(axis=0))


def spreads(values: np.ndarray, is_b: np.ndarray) -> tuple[float, float]:
    """Mean distance of each class's cells from their own class's mean profile."""
    a, b = values[~is_b], values[is_b]
    return (float(0.5 * np.abs(a - a.mean(axis=0)).sum(axis=1).mean()),
            float(0.5 * np.abs(b - b.mean(axis=0)).sum(axis=1).mean()))


def relabel_test(shares: pd.DataFrame, centroid: np.ndarray, is_b: np.ndarray, permutations: int = PERMUTATIONS,
                 seed: int = SEED) -> tuple[np.ndarray, np.ndarray]:
    """[whole distance, centroid difference, spread difference] for the labels, and for random relabellings."""
    values = shares.to_numpy()

    def stats(labels: np.ndarray) -> np.ndarray:
        return np.array([distance(values, labels).sum(),
                         np.median(centroid[labels]) - np.median(centroid[~labels]),
                         np.subtract(*spreads(values, labels))])

    rng = np.random.default_rng(seed)
    return stats(is_b), np.array([stats(rng.permutation(is_b)) for _ in range(permutations)])


def p_values(observed: np.ndarray, null: np.ndarray) -> np.ndarray:
    """Whole distance: one-sided (larger). Centroid and spread differences: two-sided (larger in size)."""
    size = np.abs(null)
    size[:, 0] = null[:, 0]
    target = np.r_[observed[0], np.abs(observed[1:])]
    return (np.sum(size >= target - 1e-12, axis=0) + 1) / (len(null) + 1)
# [/test]


def draw(shares: pd.DataFrame, is_b: np.ndarray, null: np.ndarray, observed: float, a: str, b: str,
         path: Path) -> None:
    """The two classes' mean profiles with their middle halves (top), the distance against relabellings (bottom)."""
    import matplotlib
    matplotlib.use("Agg")
    matplotlib.rcParams["font.size"] = 12
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 1, figsize=(7.5, 10), gridspec_kw={"height_ratios": [1.6, 1]})
    ax = axes[0]
    centre = shares.columns.to_numpy(float) + STRATUM_BIN / 2
    for labels, name, colour, style in ((~is_b, a, "#0072B2", "-"), (is_b, b, "#E69F00", "--")):
        rows = shares[labels]
        ax.fill_betweenx(centre, rows.quantile(0.25), rows.quantile(0.75), color=colour, alpha=0.22, lw=0)
        ax.plot(rows.mean(), centre, color=colour, lw=2.5, ls=style, marker="o", ms=4,
                label=f"{name} ({int(labels.sum())} cells)")
    ax.set_ylim(1.02, -0.02)
    ax.set_xlim(0, None)
    ax.set_ylabel("IPL depth (0 = INL border, 1 = GCL border)")
    ax.set_xlabel("share of a cell's IPL cable")
    ax.set_title("Mean profile (line) and middle half of the cells (band)", fontsize=12)
    ax.legend(frameon=False, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)

    ax = axes[1]
    ax.hist(null, bins=50, color="0.65", label="random relabellings of the same cells")
    ax.axvline(observed, color="#c45a00", lw=2, label=f"{a} against {b}: {observed:.2f}")
    ax.set_xlabel("distance between the mean profiles (0 = the same, 1 = no depth in common)")
    ax.set_ylabel("relabellings")
    ax.legend(frameon=False, fontsize=10, loc="upper right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--a", required=True, help="first class label, exactly as in RC1 (e.g. CBb3)")
    parser.add_argument("--b", required=True, help="second class label (e.g. CBb3n)")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the result (needs matplotlib)")
    args = parser.parse_args()
    a, b = args.a, args.b
    groups = {}
    for label in (a, b):
        cells = class_cells(label)
        cells = cells[cells["Label"] == label]  # OData's "eq" ignores case; keep the exact label only
        if cells.empty:
            parser.error(f"no cell is labelled {label!r}; labels must match exactly, including case and spaces")
        groups[label] = cells.index.tolist()
    profiles, cells = run(groups)
    shares = profile_matrix(profiles, cells, MIN_IPL_CABLE_UM)
    is_b = (cells.loc[shares.index, "Class"] == b).to_numpy()
    n_a, n_b = int((~is_b).sum()), int(is_b.sum())
    if min(n_a, n_b) < 3:
        raise SystemExit(f"{n_a} {a} and {n_b} {b} cells have {MIN_IPL_CABLE_UM:g} um of cable in the IPL; "
                         "each class needs at least 3")
    centroid = cells.loc[shares.index, "Centroid"].to_numpy(float)
    observed, null = relabel_test(shares, centroid, is_b)
    p = p_values(observed, null)
    spread_a, spread_b = spreads(shares.to_numpy(), is_b)
    table = pd.DataFrame({"Value": observed, "NullMedian": np.median(null, axis=0),
                          "Null95": np.percentile(np.abs(null), 95, axis=0), "p": p},
                         index=pd.Index(["whole profile distance", f"median centroid, {b} minus {a}",
                                         f"spread, {a} minus {b}"], name="Test")).round(4)
    bins = pd.DataFrame({"A_mean": shares[~is_b].mean(), "B_mean": shares[is_b].mean(),
                         "Part": distance(shares.to_numpy(), is_b)}).rename_axis("Bin").round(4)
    bins["ShareOfDistance_pct"] = (100 * bins["Part"] / observed[0]).round(1)

    print(f"\n{n_a} {a} and {n_b} {b} cells with at least {MIN_IPL_CABLE_UM:g} um of cable in the IPL "
          f"({len(cells) - len(shares)} cells with less left out)")
    with pd.option_context("display.width", 200):
        print(table.to_string())
        print(f"\nDepth bins that differ most (A = {a}, B = {b}):")
        print(bins.sort_values("Part", ascending=False).head(6).to_string())
    print(f"\nSpread of the cells around their own class's mean: {a} {spread_a:.3f}, {b} {spread_b:.3f}")
    args.out.mkdir(parents=True, exist_ok=True)
    stem = f"rc1_{label_stem(a)}_vs_{label_stem(b)}"
    table.to_csv(args.out / f"{stem}_strata_test.csv")
    bins.to_csv(args.out / f"{stem}_strata_bins.csv")
    columns = ["Class", "IPLCable_um", "Centroid", "P10", "P90", "Peak", "FarFromMarkers %"]
    cells[columns].assign(Tested=cells.index.isin(shares.index)).to_csv(args.out / f"{stem}_strata_test_cells.csv")
    print(f"wrote {stem}_strata_test.csv, {stem}_strata_bins.csv and {stem}_strata_test_cells.csv in {args.out}")
    if args.figure:
        draw(shares, is_b, null[:, 0], observed[0], a, b, args.out / f"{stem}_strata_test.png")
        print(f"wrote {args.out / f'{stem}_strata_test.png'}")


if __name__ == "__main__":
    main()
