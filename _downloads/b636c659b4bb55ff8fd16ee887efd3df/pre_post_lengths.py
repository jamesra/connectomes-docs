"""Compare the presynaptic and postsynaptic line lengths of each RC1 synapse, drawn by one annotator or by two.

Reads Viking's public, read-only OData service for RC1; no account is needed. A chemical synapse is two linked
structures: the presynaptic half on one cell (Ribbon Synapse, Conventional or BC Conventional Synapse) and the
postsynaptic half (Postsynapse) on the other, each drawn as a line on every section it crosses. On a section where
both halves have lines, the two lengths describe one contact from its two sides. The script pairs them, section by
section, and asks how much the ratio varies when the same anonymous annotator drew both lines and when two did.

* ``synapse_links()``: every StructureLink from a presynaptic half to a postsynaptic one, presynaptic end first;
* ``section_pairs()``: one row per link and section where both halves have lines: both lengths, both anonymous
  annotators (ids as in ``synapse_length_agreement.py``), the log of pre over post (``LogRatio``), ``Same`` (one
  annotator drew both) and ``Copy`` (the two lengths match within ``COPY_TOLERANCE``: one line was made from the
  other, not drawn twice);
* ``pair_summary()``: per presynaptic type, same annotator or two: pairs, links, the share of copies, and, without
  the copies, the median ratio and the spread (interquartile range of ``LogRatio``) with a 95 % interval from
  resampling presynaptic halves.

Usage::

    python pre_post_lengths.py --out . --figure

prints the summary and writes ``rc1_pre_post_pairs.csv`` (one row per link and section),
``rc1_pre_post_summary.csv`` and, with ``--figure``, ``rc1_pre_post_lengths.png``. Needs ``requests``, ``numpy``
and ``pandas`` (``matplotlib`` too for ``--figure``), with ``synapse_length_agreement.py`` and
``compare_cell_class.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import get_all, percent
from synapse_length_agreement import contact_lines

#: Presynaptic halves, by their RC1 structure type names, and the postsynaptic half they link to.
PRE = ("Ribbon Synapse", "Conventional", "BC Conventional Synapse")
POST = "Postsynapse"
#: Two lengths whose log ratio is smaller than this (0.5 %) count as one line copied from the other.
COPY_TOLERANCE = 0.005
#: Resamples of presynaptic halves for the 95 % intervals.
BOOTSTRAP = 1000


# [pairs]
def synapse_links(sections: pd.DataFrame) -> pd.DataFrame:
    """Every link between a presynaptic and a postsynaptic half, as ``Pre`` and ``Post`` structure IDs."""
    kind = sections.groupby("ParentID")["Type"].first()
    links = pd.DataFrame(get_all("StructureLinks", {"$select": "SourceID,TargetID"}),
                         columns=["SourceID", "TargetID"])
    source, target = links["SourceID"].map(kind), links["TargetID"].map(kind)
    forward = links[source.isin(PRE) & (target == POST)].set_axis(["Pre", "Post"], axis=1)
    backward = links[(source == POST) & target.isin(PRE)][["TargetID", "SourceID"]].set_axis(["Pre", "Post"], axis=1)
    return pd.concat([forward, backward]).drop_duplicates().reset_index(drop=True)


def section_pairs(sections: pd.DataFrame, links: pd.DataFrame) -> pd.DataFrame:
    """One row per link and section where both halves have lines drawn by known annotators."""
    columns = ["ParentID", "Z", "Length_um", "Annotator", "Type", "Cell", "Label"]
    pre = sections[columns].set_axis(["Pre", "Z", "PreLength_um", "PreAnnotator", "PreType", "PreCell",
                                      "PreLabel"], axis=1)
    post = sections[columns].drop(columns="Type").set_axis(["Post", "Z", "PostLength_um", "PostAnnotator",
                                                            "PostCell", "PostLabel"], axis=1)
    pairs = links.merge(pre, on="Pre").merge(post, on=["Post", "Z"])
    pairs = pairs[(pairs["PreAnnotator"] != "unknown") & (pairs["PostAnnotator"] != "unknown")].copy()
    pairs["LogRatio"] = np.log(pairs["PreLength_um"] / pairs["PostLength_um"])
    pairs["Same"] = pairs["PreAnnotator"] == pairs["PostAnnotator"]
    pairs["Copy"] = pairs["LogRatio"].abs() < COPY_TOLERANCE
    return pairs.sort_values(["Pre", "Post", "Z"]).reset_index(drop=True)
# [/pairs]


# [summary]
def iqr(values: np.ndarray) -> float:
    """Interquartile range: the spread of the middle half."""
    low, high = np.quantile(values, [0.25, 0.75])
    return float(high - low)


def spread_interval(drawn: pd.DataFrame, repeats: int = BOOTSTRAP) -> tuple[float, float]:
    """95 % interval of the spread, resampling presynaptic halves (sections and dyad partners of one are dependent)."""
    rng = np.random.default_rng(0)
    groups = [group.to_numpy() for _, group in drawn["LogRatio"].groupby(drawn["Pre"])]
    spreads = [iqr(np.concatenate([groups[k] for k in rng.integers(0, len(groups), len(groups))]))
               for _ in range(repeats)]
    return float(np.quantile(spreads, 0.025)), float(np.quantile(spreads, 0.975))


def pair_summary(pairs: pd.DataFrame) -> pd.DataFrame:
    """Per presynaptic type and same or different annotators: copies, and the ratio of lines drawn twice."""
    rows = []
    for (kind, same), mine in pairs.groupby(["PreType", "Same"]):
        drawn = mine[~mine["Copy"]]
        if len(drawn) < 4:  # too few lines drawn twice for quartiles
            continue
        low, high = spread_interval(drawn)
        quartiles = drawn["LogRatio"].quantile([0.25, 0.5, 0.75]).to_numpy()
        rows.append({"PreType": kind, "Annotators": "same" if same else "different", "Pairs": len(mine),
                     "Links": len(mine[["Pre", "Post"]].drop_duplicates()), "Copy_share": mine["Copy"].mean(),
                     "Drawn": len(drawn), "Median_pct": percent(quartiles[1]), "Q1_pct": percent(quartiles[0]),
                     "Q3_pct": percent(quartiles[2]), "Spread": iqr(drawn["LogRatio"].to_numpy()),
                     "Spread_low": low, "Spread_high": high})
    out = pd.DataFrame(rows).set_index(["PreType", "Annotators"])
    return out.round({"Copy_share": 3, "Median_pct": 1, "Q1_pct": 1, "Q3_pct": 1, "Spread": 3, "Spread_low": 3,
                      "Spread_high": 3})
# [/summary]


def draw(pairs: pd.DataFrame, path: Path) -> None:
    """One panel per presynaptic type: pre over post length, same annotator against two, copies left out."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    kinds = [kind for kind in PRE if kind in set(pairs["PreType"])]
    fig, axes = plt.subplots(len(kinds), 1, figsize=(7.5, 3.4 * len(kinds)), squeeze=False)
    bins = np.linspace(-1.5, 1.5, 61)
    for ax, kind in zip(axes[:, 0], kinds):
        mine = pairs[(pairs["PreType"] == kind) & ~pairs["Copy"]]
        copies = pairs.loc[pairs["PreType"] == kind, "Copy"].mean()
        for same, colour, style, name in ((True, "#2f6f4f", "-", "same annotator"),
                                          (False, "#c45a00", "--", "two annotators")):
            ratio = mine.loc[mine["Same"] == same, "LogRatio"]
            ax.hist(ratio.clip(-1.5, 1.5), bins=bins, histtype="step", lw=1.8, ls=style, color=colour,
                    density=True, label=f"{name}: n = {len(ratio)}, middle half {percent(ratio.quantile(0.25)):+.0f} "
                                        f"to {percent(ratio.quantile(0.75)):+.0f} %")
        ax.axvline(0, color="0.6", lw=1)
        ticks = np.log([0.25, 0.5, 1, 2, 4])
        ax.set_xticks(ticks, ["1/4", "1/2", "1", "2", "4"])
        ax.set_xlim(-1.5, 1.5)
        ax.set_ylabel("share of pairs (density)")
        ax.set_title(f"{kind}: {copies:.0%} of section pairs are copies (left out)", fontsize=10)
        ax.legend(fontsize=8, frameon=False, loc="upper left")
    axes[-1, 0].set_xlabel("presynaptic / postsynaptic line length on one section\n"
                           "(log scale; ratios beyond 1/4.5 or 4.5 piled at the ends)")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the ratio histograms")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    sections = contact_lines()
    links = synapse_links(sections)
    pairs = section_pairs(sections, links)
    print(f"links from a presynaptic to a postsynaptic half: {len(links)}; with lines on a shared section: "
          f"{len(pairs[['Pre', 'Post']].drop_duplicates())} links, {len(pairs)} section pairs, "
          f"{pairs['Same'].mean():.0%} drawn by one annotator")
    summary = pair_summary(pairs)
    pairs.to_csv(args.out / "rc1_pre_post_pairs.csv", index=False)
    summary.to_csv(args.out / "rc1_pre_post_summary.csv")
    with pd.option_context("display.width", 200):
        print(summary.to_string())
    print(f"wrote rc1_pre_post_pairs.csv and rc1_pre_post_summary.csv in {args.out}")
    if args.figure:
        draw(pairs, args.out / "rc1_pre_post_lengths.png")
        print("wrote rc1_pre_post_lengths.png")


if __name__ == "__main__":
    main()
