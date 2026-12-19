"""Sweep the fragment cut of a pathway analysis, e.g. rod bipolar onto AII: how the result moves with the cut.

Reads Viking's public, read-only OData service for RC1; no account is needed. A cell spanning fewer than
``min_sections`` sections is called a fragment (``convergence.MIN_SECTIONS``, 100 by default). The cut decides three
things at once: which presynaptic cells are whole enough to count their divergence, which postsynaptic cells are
whole enough to count their convergence, and which partners count as real cells rather than fragments. This script
reads the pathway once (``convergence.pathway`` with no cut) and then, for every cut from 0 to ``--max-cut`` in steps
of ``--step`` sections, recomputes:

* ``Pre kept`` and ``Divergence``: whole presynaptic cells (span at or above the cut, nothing off the edge) with at
  least ``--min-ribbons`` output synapses drawn (``terminal_completeness.MIN_RIBBONS``), and the median and
  quartiles of the postsynaptic cells each reaches;
* ``Post kept`` and ``Convergence``: whole postsynaptic cells, and the median and quartiles of the presynaptic cells
  onto each;
* ``Convergence, whole partners``: the same, counting only partners that span at or above the cut, so two fragments
  of one real cell no longer count as two partners.

It also writes how many sections each cell with a contact spans, so the cut can be read from the gap between
fragments and traced cells before looking at the result.

Usage::

    python fragment_cut_sweep.py --pre RodBC --post "GAC Aii" --out . --figure

writes ``rc1_fragment_cut_<pre>_<post>.csv`` (one row per cut), ``..._spans.csv`` (one row per cell: side, sections
spanned, off the edge) and, with ``--figure``, ``..._cut.png``. Takes under a minute. Needs ``requests``, ``numpy``
and ``pandas`` (``matplotlib`` too for ``--figure``) and ``convergence.py``, ``terminal_completeness.py``,
``compare_cell_class.py``, ``partner_classes.py``, ``connectivity_matrix.py`` and ``motifs.py`` in the same folder.
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd

from convergence import MIN_SECTIONS, pathway
from terminal_completeness import MIN_RIBBONS

#: Largest cut swept, and the step between cuts, in sections.
MAX_CUT = 300
STEP = 5


def quartiles(values: pd.Series, name: str) -> dict:
    return {name: values.median(), f"{name} Q1": values.quantile(0.25), f"{name} Q3": values.quantile(0.75)}


# [sweep]
def sweep(result: dict[str, pd.DataFrame], cuts: list[int], min_ribbons: int = MIN_RIBBONS) -> pd.DataFrame:
    """One row per cut: cells kept on each side and the median (and quartiles) of divergence and convergence."""
    pre, post, pairs = result["pre"], result["post"], result["pairs"]
    pre_span = pairs["PreCell"].map(pre["Sections"])  # sections spanned by each pair's presynaptic cell
    rows = []
    for cut in cuts:
        drawn = (pre["Sections"] >= cut) & (pre["OffEdge"] == 0) & (pre["Outputs"] >= min_ribbons)
        whole_post = (post["Sections"] >= cut) & (post["OffEdge"] == 0)
        real = pairs[pre_span >= cut]  # pairs whose presynaptic partner is not a fragment at this cut
        conv_real = real.groupby("PostCell").size().reindex(post.index, fill_value=0)
        rows.append({"Min sections": cut,
                     "Pre kept": int(drawn.sum()), **quartiles(pre.loc[drawn, "Divergence"], "Divergence"),
                     "Post kept": int(whole_post.sum()), **quartiles(post.loc[whole_post, "Convergence"], "Convergence"),
                     **quartiles(conv_real[whole_post], "Convergence, whole partners")})
    return pd.DataFrame(rows)
# [/sweep]


def spans(result: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Sections spanned and locations off the edge, one row per cell with a contact of the pathway's kinds."""
    return pd.concat([result[side][["Sections", "OffEdge"]].assign(Side=side) for side in ("pre", "post")])


def draw(spanned: pd.DataFrame, swept: pd.DataFrame, names: tuple[str, str], chosen: int, path: Path) -> None:
    """Top: sections spanned per cell. Middle: median of each result against the cut, with quartiles shaded for
    divergence and convergence. Bottom: cells kept.
    A dotted line marks the chosen cut in every panel."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt
    import numpy as np

    pre_name, post_name = names
    fig, axes = plt.subplots(3, 1, figsize=(8, 13), sharex=True)  # top-to-bottom: readable at 768 px
    edges = np.arange(0, max(swept["Min sections"].max(), spanned["Sections"].max()) + 10, 10)
    for side, colour, hatch, label in (("pre", "#0072B2", None, f"{pre_name} cells"),
                                       ("post", "#D55E00", "//", f"{post_name} cells")):
        axes[0].hist(spanned.loc[spanned["Side"] == side, "Sections"], bins=edges, histtype="step", lw=2,
                     color=colour, hatch=hatch, label=label)
    axes[0].set_ylabel("cells")
    axes[0].set_title("sections each cell with a contact spans", fontsize=13)
    lines = (("Divergence", "#0072B2", "-", "o", f"{post_name} cells reached by one {pre_name} cell"),
             ("Convergence", "#D55E00", "--", "s", f"{pre_name} cells onto one {post_name} cell"),
             ("Convergence, whole partners", "#555555", ":", "^", "... counting only partners above the cut"))
    x = swept["Min sections"]
    for column, colour, style, marker, label in lines:
        if column != "Convergence, whole partners":  # its quartiles nearly match those of all partners
            axes[1].fill_between(x, swept[f"{column} Q1"], swept[f"{column} Q3"], color=colour, alpha=0.15, lw=0)
        axes[1].plot(x, swept[column], color=colour, ls=style, marker=marker, markevery=4, lw=2, label=label)
    axes[1].set_ylabel("median per cell (band: quartiles)")
    axes[1].legend(frameon=False, fontsize=11, loc="upper left")
    axes[2].plot(x, swept["Pre kept"], color="#0072B2", lw=2, marker="o", markevery=4,
                 label=f"{pre_name} cells kept (terminal drawn)")
    axes[2].plot(x, swept["Post kept"], color="#D55E00", lw=2, ls="--", marker="s", markevery=4,
                 label=f"{post_name} cells kept")
    axes[2].set_ylabel("whole cells kept")
    axes[2].set_xlabel("fewest sections a whole cell must span (the fragment cut)")
    axes[2].legend(frameon=False, fontsize=11)
    for ax in axes:
        ax.axvline(chosen, color="black", lw=1, ls=":")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend(frameon=False, fontsize=11, loc="upper left")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--pre", default="RodBC", help="presynaptic class label (default RodBC)")
    parser.add_argument("--post", default="GAC Aii", help='postsynaptic class label (default "GAC Aii")')
    parser.add_argument("--min-ribbons", type=int, default=MIN_RIBBONS,
                        help=f"fewest output synapses drawn for a presynaptic cell to count (default {MIN_RIBBONS})")
    parser.add_argument("--max-cut", type=int, default=MAX_CUT, help=f"largest cut swept (default {MAX_CUT})")
    parser.add_argument("--step", type=int, default=STEP, help=f"sections between cuts (default {STEP})")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the sweep")
    args = parser.parse_args()
    try:
        result = pathway(args.pre, args.post, min_sections=0)  # no cut: the sweep applies it
    except ValueError as error:
        parser.error(str(error))
    swept = sweep(result, list(range(0, args.max_cut + 1, args.step)), args.min_ribbons)
    spanned = spans(result)
    args.out.mkdir(parents=True, exist_ok=True)
    stem = "rc1_fragment_cut_" + "_".join(re.sub(r"[^A-Za-z0-9]+", "", n) for n in (args.pre, args.post))
    swept.to_csv(args.out / f"{stem}.csv", index=False)
    spanned.to_csv(args.out / f"{stem}_spans.csv")
    shown = ["Min sections", "Pre kept", "Divergence", "Post kept", "Convergence", "Convergence, whole partners"]
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(swept.loc[swept["Min sections"] % 25 == 0, shown].to_string(index=False))
    print(f"wrote {stem}.csv and {stem}_spans.csv in {args.out}")
    if args.figure:
        draw(spanned, swept, (args.pre, args.post), MIN_SECTIONS, args.out / f"{stem}_cut.png")
        print(f"wrote {stem}_cut.png")


if __name__ == "__main__":
    main()
