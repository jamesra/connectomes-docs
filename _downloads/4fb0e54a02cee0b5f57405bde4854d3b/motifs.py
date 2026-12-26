"""Find reciprocal and serial synapse motifs in RC1 from linked contacts, e.g. RodBC -> yAC Ai -> RodBC.

Reads Viking's public, read-only OData service for RC1; no account is needed. A motif is a chain of three cell
classes ``A -> B -> C`` joined by chemical synapses: a cell of A synapses onto a cell of B, and that same B cell
synapses onto a cell of C. When the C cell is the A cell the chain is a **loop** (reciprocal: B feeds back onto the
cell that drives it); otherwise it is **serial** (B passes the signal on to another cell). Only linked synapses count,
as in ``connectivity_matrix.py``; an unlinked synapse has no known partner.

For each synapse of the first step, the script also measures how far (µm, in volume space) it lies from the nearest
synapse of the second step on the same B cell: back onto the same A cell (``Return_um``) and onto any other C cell
(``Onward_um``). A reciprocal synapse in the classic sense sits next to the synapse that drives it; a loop whose two
synapses are far apart is a network loop, not a local one.

Usage::

    python motifs.py --motif RodBC "yAC Ai" RodBC --out . --figure

A class name ending in ``*`` matches every label that starts with it (``"CBa*"``). Writes
``rc1_motif_<A>_<B>_<C>_chains.csv`` (one row per cell chain) and ``..._synapses.csv`` (one row per first-step
synapse) and, with ``--figure``, ``..._distance.png``. Needs ``requests`` and ``pandas`` (``numpy`` and
``matplotlib`` too for ``--figure``) and ``compare_cell_class.py``, ``partner_classes.py`` and
``connectivity_matrix.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import chunks, get_all
from connectivity_matrix import matrix_links

#: Synapses closer than this (µm) count as local in the summary. Chosen from RC1's RodBC -> yAC Ai -> RodBC
#: distances: the return synapses form a peak below it and the onward synapses start above it (see the how-to page).
NEAR_UM = 2.0
#: Histogram of distances between synapses, log-spaced (figure constants, chosen by eye): from 0.05 um to the larger of 200 um and the longest distance, in 40 bins.
HIST_MIN_UM = 0.05
HIST_MAX_FLOOR_UM = 200.0
HIST_BINS = 40


def matches(classes: pd.Series, pattern: str) -> pd.Series:
    """True where the class is ``pattern``, or starts with it when ``pattern`` ends in ``*``."""
    if pattern.endswith("*"):
        return classes.str.startswith(pattern[:-1])
    return classes == pattern


def positions(ids: set[int], fetch=get_all) -> pd.DataFrame:
    """Mean volume-space position (µm) of each structure's locations, by structure ID."""
    scale = fetch("Scale()")[0]
    xy, z = scale["X"]["Value"] / 1000, scale["Z"]["Value"] / 1000
    rows = []
    for chunk in chunks(ids):
        rows += fetch("Locations", {"$filter": f"ParentID in ({chunk})", "$select": "ParentID,VolumeX,VolumeY,Z"})
    where = pd.DataFrame(rows, columns=["ParentID", "VolumeX", "VolumeY", "Z"]).groupby("ParentID").mean()
    return pd.DataFrame({"x": where["VolumeX"] * xy, "y": where["VolumeY"] * xy, "z": where["Z"] * z})


# [chains]
def find_motif(a: str, b: str, c: str, fetch=get_all) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Cell chains A -> B -> C and, per first-step synapse, the distance to the nearest second-step synapse.

    Returns ``(chains, synapses)``. ``chains`` has one row per (A cell, B cell, C cell) with the links in each step
    and ``Loop`` true when the C cell is the A cell. ``synapses`` has one row per linked synapse from an A cell onto
    a B cell that makes at least one linked synapse onto a C cell.
    """
    links, _ = matrix_links(min_cells=1, fetch=fetch)  # min_cells=1: every label is its own class
    chemical = links[links["Kind"] == "chemical"]
    classes = pd.Series(sorted(set(chemical["PreClass"]) | set(chemical["PostClass"])))
    for pattern in (a, b, c):
        if not matches(classes, pattern).any():
            raise ValueError(f"no cell labelled {pattern!r} has a linked synapse; labels must match exactly, including case and spaces")
    step1 =chemical[matches(chemical["PreClass"], a) & matches(chemical["PostClass"], b)]
    step2 = chemical[matches(chemical["PreClass"], b) & matches(chemical["PostClass"], c)]
    pairs = step1.merge(step2, left_on="PostCell", right_on="PreCell", suffixes=("1", "2"))
    pairs = pairs[pairs["PostCell2"] != pairs["PostCell1"]]  # C must not be the B cell itself
    if pairs.empty:
        raise ValueError(f"no linked chain {a} -> {b} -> {c}: {len(step1)} links in the first step, "
                         f"{len(step2)} in the second")

    chains = pairs.groupby(["PreCell1", "PostCell1", "PostCell2"]).agg(
        Links1=("PreChild1", "nunique"), Links2=("PreChild2", "nunique")).reset_index()
    chains.columns = ["CellA", "CellB", "CellC", "Links A->B", "Links B->C"]
    chains["Loop"] = chains["CellA"] == chains["CellC"]

    where = positions(set(pairs["PostChild1"]) | set(pairs["PreChild2"]), fetch)
    # A structure with no locations has no position; its distances stay empty (NaN).
    p_in = where.reindex(pairs["PostChild1"]).to_numpy()  # where B receives from A
    p_out = where.reindex(pairs["PreChild2"]).to_numpy()  # where B sends to C
    pairs = pairs.assign(Distance_um=np.linalg.norm(p_in - p_out, axis=1), Loop=pairs["PostCell2"] == pairs["PreCell1"])
    per_synapse = pairs.groupby(["PreChild1", "PostChild1", "PreCell1", "PostCell1"])
    synapses = pd.DataFrame({
        "Return_um": per_synapse.apply(lambda g: g.loc[g["Loop"], "Distance_um"].min(), include_groups=False),
        "Onward_um": per_synapse.apply(lambda g: g.loc[~g["Loop"], "Distance_um"].min(), include_groups=False),
    }).round(2).reset_index()
    synapses.columns = ["SynapseA", "PostsynapseB", "CellA", "CellB", "Return_um", "Onward_um"]
    return chains, synapses
# [/chains]


def summary(a: str, b: str, c: str, chains: pd.DataFrame, synapses: pd.DataFrame, near: float) -> pd.DataFrame:
    """Counts of chains and synapses, loops and serial, with the share of first-step synapses that have a local one."""
    loops, serial = chains[chains["Loop"]], chains[~chains["Loop"]]
    n = len(synapses)
    rows = {
        f"B cells ({b}) in a chain": chains["CellB"].nunique(),
        "Cell chains, loop (C is A)": len(loops),
        "Cell chains, serial (C is another cell)": len(serial),
        "A-B cell pairs with a loop": loops[["CellA", "CellB"]].drop_duplicates().shape[0],
        f"Synapses A->B with any B->C synapse": n,
        f"  with a return synapse onto A within {near} um": int((synapses["Return_um"] < near).sum()),
        f"  with a synapse onto another C cell within {near} um": int((synapses["Onward_um"] < near).sum()),
        "  median distance to the nearest return synapse (um)": round(synapses["Return_um"].median(), 2),
        "  median distance to the nearest onward synapse (um)": round(synapses["Onward_um"].median(), 2),
    }
    return pd.Series(rows, name=f"{a} -> {b} -> {c}", dtype=object).to_frame()


def draw(synapses: pd.DataFrame, motif: tuple[str, str, str], near: float, path: Path) -> None:
    """Two histograms, one above the other, of the distance from each first-step synapse to the nearest return and
    onward synapse; log distance axis, one hue, the ``near`` line dashed."""
    import matplotlib

    matplotlib.use("Agg")
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    a, b, c = motif
    values = [synapses["Return_um"].dropna(), synapses["Onward_um"].dropna()]
    names = [f"to the nearest {b} synapse back onto the same {a} cell",
             f"to the nearest {b} synapse onto another {c} cell"]
    bins = np.logspace(np.log10(HIST_MIN_UM), np.log10(max(HIST_MAX_FLOOR_UM, max(v.max() for v in values if len(v)))), HIST_BINS)
    fig, axes = plt.subplots(2, 1, figsize=(8, 7.5), sharex=True)
    for ax, v, name in zip(axes, values, names):
        ax.hist(v, bins=bins, color="#0072B2", edgecolor="white", linewidth=0.5)
        ax.axvline(near, color="black", linestyle="--", linewidth=1)
        ax.set_xscale("log")
        ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
        ax.set_ylabel(f"{a} → {b} synapses")
        ax.set_title(f"{name}\n{len(v)} synapses, median {v.median():.2f} µm", fontsize=13, loc="left")
        ax.spines[["top", "right"]].set_visible(False)
    axes[1].set_xlabel(f"distance (µm, log scale; dashed line {near:g} µm)")
    fig.suptitle(f"{a} → {b} → {c}, RC1: distance from each {a} → {b} synapse", fontsize=13)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--motif", nargs=3, required=True, metavar=("A", "B", "C"),
                        help='three class labels, e.g. RodBC "yAC Ai" RodBC; end one with * to match a prefix')
    parser.add_argument("--near", type=float, default=NEAR_UM,
                        help=f"µm within which two synapses count as local in the summary (default {NEAR_UM})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the distance histograms (needs matplotlib)")
    args = parser.parse_args()
    a, b, c = args.motif
    chains, synapses = find_motif(a, b, c)
    name = "rc1_motif_" + "_".join(re.sub(r"[^A-Za-z0-9]+", "", part.replace("*", "x")) for part in args.motif)
    with pd.option_context("display.width", 200):
        print(summary(a, b, c, chains, synapses, args.near).to_string())
    args.out.mkdir(parents=True, exist_ok=True)
    chains.to_csv(args.out / f"{name}_chains.csv", index=False)
    synapses.to_csv(args.out / f"{name}_synapses.csv", index=False)
    print(f"wrote {name}_chains.csv and {name}_synapses.csv in {args.out}")
    if args.figure:
        draw(synapses, (a, b, c), args.near, args.out / f"{name}_distance.png")
        print(f"wrote {args.out / (name + '_distance.png')}")


if __name__ == "__main__":
    main()
