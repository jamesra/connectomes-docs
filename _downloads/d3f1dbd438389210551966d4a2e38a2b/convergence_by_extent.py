"""Count convergence and divergence of a pathway per cell, in bands of tracing extent, e.g. rod bipolar onto AII.

Reads Viking's public, read-only OData service for RC1; no account is needed. Uses ``convergence.pathway`` for the
per-cell counts (only linked synapses count) and adds each cell's tracing extent, so cells are compared only with
cells traced about as far:

* **postsynaptic cells** (e.g. AII amacrine cells, ``GAC Aii``): extent is the cell's locations
  (``compare_cell_class.tracing_extent``). Convergence is the number of presynaptic-class cells with a linked synapse
  onto the cell.
* **presynaptic cells** (e.g. rod bipolar cells, ``RodBC``): extent is the number of output structures of the
  pathway's type drawn on the cell (``Outputs``, e.g. ribbon synapses). Divergence is the number of
  postsynaptic-class cells it makes a linked synapse onto.

Only whole cells (spanning ``--min-sections`` sections or more, nothing marked off the edge) are put in bands, with
equal numbers of cells per band (``--bands``, default 3). For each band the script gives the median count and its
interquartile range, and the median ``Linked %``. ``Synapses per partner`` is the cell's linked synapses of the
pathway divided by its partners.

Usage::

    python convergence_by_extent.py --pre RodBC --post "GAC Aii" --out . --figure

writes ``rc1_convergence_by_extent_<pre>_<post>_post.csv`` (one row per postsynaptic cell), ``..._pre.csv`` (one
row per presynaptic cell), ``..._bands.csv`` (one row per side and band) and, with ``--figure``, ``..._bands.png``.
Takes under a minute. Needs ``requests`` and ``pandas`` (``numpy`` and ``matplotlib`` too for ``--figure``) and
``convergence.py``, ``compare_cell_class.py``, ``partner_classes.py``, ``connectivity_matrix.py`` and ``motifs.py``
in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd

from compare_cell_class import tracing_extent
from convergence import MIN_LINKED, MIN_SECTIONS, pathway

BANDS = 3


# [bands]
def per_cell(pre: str, post: str, min_sections: int = MIN_SECTIONS, bands: int = BANDS) -> dict[str, pd.DataFrame]:
    """``post`` and ``pre`` tables of ``convergence.pathway`` with extent, whole-cell flag, band and synapses per
    partner, and one ``bands`` table summarising each side by band."""
    result = pathway(pre, post, min_sections)
    post_cells, pre_cells = result["post"].copy(), result["pre"].copy()
    for cells in (post_cells, pre_cells):
        cells.index = cells.index.astype(int)
        cells.index.name = "Cell"
    post_cells["Locations"] = tracing_extent(post_cells.index.tolist())["Locations"].reindex(post_cells.index)
    sides = (("post", post_cells, "Convergence", "Locations"), ("pre", pre_cells, "Divergence", "Outputs"))
    rows = []
    for side, cells, measure, extent in sides:
        cells["Whole"] = (cells["Sections"] >= min_sections) & (cells["OffEdge"] == 0)
        cells["Synapses per partner"] = (cells["Synapses"] / cells[measure].where(cells[measure] > 0)).round(1)
        whole = cells[cells["Whole"]]
        if not 1 <= bands <= len(whole):
            raise ValueError(f"{len(whole)} whole cells on the {side} side; --bands must be 1 to {len(whole)}")
        rank = whole[extent].rank(method="first")
        cells["Band"] = pd.qcut(rank, bands, labels=range(1, bands + 1)).reindex(cells.index).astype("Int64")
        for band, kept in cells[cells["Whole"]].groupby("Band"):
            values = kept[measure]
            rows.append({"Side": side, "Measure": measure, "Extent": extent, "Band": int(band), "Cells": len(kept),
                         "Extent from": int(kept[extent].min()), "Extent to": int(kept[extent].max()),
                         "Median": values.median(),
                         "IQR": f"{values.quantile(0.25):g}-{values.quantile(0.75):g}",
                         "Max": int(values.max()), "Median Linked %": kept["Linked %"].median()})
    return {"post": post_cells, "pre": pre_cells, "pairs": result["pairs"], "bands": pd.DataFrame(rows)}
# [/bands]


def draw(post: pd.DataFrame, pre: pd.DataFrame, bands: pd.DataFrame, names: tuple[str, str], min_linked: float,
         path: Path) -> None:
    """Top: convergence per postsynaptic cell against its locations. Bottom: divergence per presynaptic cell against
    its outputs. Band medians as black bars over each band's extent; points spread up or down by up to 0.15 so that
    tied counts stay visible."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.ticker import FuncFormatter, MaxNLocator

    rng = np.random.default_rng(1)
    pre_name, post_name = names
    fig, axes = plt.subplots(2, 1, figsize=(8, 11))  # top-to-bottom: readable at 768 px
    panels = ((axes[0], post, "Convergence", "Locations", "post",
               f"{pre_name} cells onto one {post_name} cell", f"locations on the {post_name} cell (log scale)"),
              (axes[1], pre, "Divergence", "Outputs", "pre",
               f"{post_name} cells reached by one {pre_name} cell", f"output synapses drawn on the {pre_name} cell"
               " (log scale)"))
    for ax, cells, measure, extent, side, ylabel, xlabel in panels:
        groups = (("fragment or off the edge", ~cells["Whole"], dict(marker="o", facecolors="none",
                                                                       edgecolors="#777777")),
                  (f"whole, < {min_linked:g} % linked", cells["Whole"] & (cells["Linked %"] < min_linked),
                   dict(marker="o", color="#0072B2", edgecolors="black", linewidths=0.4)),
                  (f"whole, >= {min_linked:g} % linked", cells["Whole"] & (cells["Linked %"] >= min_linked),
                   dict(marker="s", color="#D55E00", edgecolors="black", linewidths=0.4)))
        for label, keep, style in groups:
            jitter = rng.uniform(-0.15, 0.15, int(keep.sum()))  # counts are whole numbers; spread ties apart
            ax.scatter(cells.loc[keep, extent], cells.loc[keep, measure] + jitter, s=42, alpha=0.85, label=label,
                       **style)
        for _, band in bands[bands["Side"] == side].iterrows():
            ax.hlines(band["Median"], band["Extent from"], band["Extent to"], color="black", lw=3)
            ax.axvline(band["Extent from"], color="#999999", lw=0.8, ls=":")
        ax.set_xscale("log")
        ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False, loc="upper left", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--pre", default="RodBC", help="presynaptic class label (default RodBC)")
    parser.add_argument("--post", default="GAC Aii", help='postsynaptic class label (default "GAC Aii")')
    parser.add_argument("--bands", type=int, default=BANDS, help=f"bands of extent per side (default {BANDS})")
    parser.add_argument("--min-sections", type=int, default=MIN_SECTIONS,
                        help=f"fewest sections a whole cell spans (default {MIN_SECTIONS})")
    parser.add_argument("--min-linked", type=float, default=MIN_LINKED,
                        help=f"linked share marked in the figure, in %% (default {MIN_LINKED})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the counts against extent")
    args = parser.parse_args()
    try:
        result = per_cell(args.pre, args.post, args.min_sections, args.bands)
    except ValueError as error:
        parser.error(str(error))
    args.out.mkdir(parents=True, exist_ok=True)
    stem = "rc1_convergence_by_extent_" + "_".join(re.sub(r"[^A-Za-z0-9]+", "", n) for n in (args.pre, args.post))
    result["post"].to_csv(args.out / f"{stem}_post.csv")
    result["pre"].to_csv(args.out / f"{stem}_pre.csv")
    result["bands"].to_csv(args.out / f"{stem}_bands.csv", index=False)
    pairs = result["pairs"]
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(f"{len(pairs)} connected pairs; each counts once in convergence and once in divergence.")
        print(result["bands"].drop(columns=["Side"]).to_string(index=False))
    print(f"wrote {stem}_post.csv, {stem}_pre.csv and {stem}_bands.csv in {args.out}")
    if args.figure:
        draw(result["post"], result["pre"], result["bands"], (args.pre, args.post), args.min_linked,
             args.out / f"{stem}_bands.png")
        print(f"wrote {stem}_bands.png")


if __name__ == "__main__":
    main()
