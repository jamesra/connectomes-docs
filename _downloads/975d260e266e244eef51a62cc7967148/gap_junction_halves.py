"""Check that both halves of every RC1 gap junction agree: one partner, two-way link, same sections, same length.

Reads Viking's public, read-only OData service for RC1; no account is needed. A gap junction is two structures of
type Gap Junction, one on each of the two cells, joined by one two-way (``Bidirectional``) StructureLink. Each half
is drawn as a line on every section the junction crosses. The script reads every gap junction half and every link
that touches one, and lists what does not fit:

* ``checks()``: one row per finding, with the half (``Structure``), its cell and label, the other half or structure
  if there is one, and a location to go to in Viking. ``Check`` is one of ``no partner`` (an unlinked half),
  ``two partners``, ``partner not a gap junction``, ``one-way link``, ``stored twice`` (a link from A to B and
  another from B to A), ``same cell`` (both halves on one cell) or ``sections differ`` (a section where only one
  half has a line);
* ``section_pairs()``: one row per linked pair of halves and section where both have a line: both lengths, both
  anonymous annotators (ids as in ``synapse_length_agreement.py``), the log of the ratio (lower structure ID over
  higher), ``Same`` (one annotator drew both) and ``Copy`` (the lengths agree within 0.5 %: one line was made from
  the other, not drawn twice);
* ``pair_summary()``: same annotator or two: pairs, junctions, the share of copies and, without the copies, the
  median ratio, its quartiles and the spread (interquartile range of the log ratio) with a 95 % interval from
  resampling junctions.

Usage::

    python gap_junction_halves.py --out . --figure

prints the halves per check and the summary, and writes ``rc1_gj_checks.csv``, ``rc1_gj_pairs.csv``,
``rc1_gj_summary.csv`` and, with ``--figure``, ``rc1_gj_halves.png``. Needs ``requests``, ``numpy`` and ``pandas``
(``matplotlib`` too for ``--figure``), with ``pre_post_lengths.py``, ``synapse_length_agreement.py`` and
``compare_cell_class.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import chunks, get_all, percent
from pre_post_lengths import COPY_TOLERANCE, iqr
from synapse_length_agreement import contact_lines

GAP_JUNCTION = "Gap Junction"
#: Resamples of junctions for the 95 % intervals.
BOOTSTRAP = 1000
#: Bin width of the histogram of log(length ratio) between two drawings, chosen by eye. The axis reaches the largest
#: ratio in the data, so no ratio is piled at an end.
LOG_RATIO_BIN = 0.05
CHECKS = ("no partner", "two partners", "partner not a gap junction", "one-way link", "stored twice", "same cell",
          "sections differ")


# [read]
def read_halves() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Every gap junction half (ID, Cell, Label) and every link with a gap junction half at one end or both."""
    types = pd.DataFrame(get_all("StructureTypes", {"$select": "ID,Name"}))
    types = types.assign(Name=types["Name"].str.strip()).set_index("ID")["Name"]
    gj_type = int(types[types == GAP_JUNCTION].index[0])
    halves = pd.DataFrame(get_all("Structures", {"$filter": f"TypeID eq {gj_type}", "$select": "ID,ParentID"}),
                          columns=["ID", "ParentID"]).rename(columns={"ParentID": "Cell"}).set_index("ID")
    labels = pd.DataFrame(get_all("Structures", {"$filter": "TypeID eq 1", "$select": "ID,Label"}),
                          columns=["ID", "Label"]).set_index("ID")["Label"].fillna("").str.rstrip()
    halves["Label"] = halves["Cell"].map(labels).fillna("")
    links = pd.DataFrame(get_all("StructureLinks", {"$select": "SourceID,TargetID,Bidirectional"}),
                         columns=["SourceID", "TargetID", "Bidirectional"])
    links = links[links["SourceID"].isin(halves.index) | links["TargetID"].isin(halves.index)].reset_index(drop=True)
    others = sorted(set(links["SourceID"]).union(links["TargetID"]) - set(halves.index))
    kind = {}
    for chunk in chunks(others):
        for row in get_all("Structures", {"$filter": f"ID in ({chunk})", "$select": "ID,TypeID"}):
            kind[row["ID"]] = types.get(row["TypeID"], "")
    links["SourceType"] = links["SourceID"].map(lambda i: GAP_JUNCTION if i in halves.index else kind.get(i, ""))
    links["TargetType"] = links["TargetID"].map(lambda i: GAP_JUNCTION if i in halves.index else kind.get(i, ""))
    return halves, links
# [/read]


def first_locations(ids: list[int]) -> pd.Series:
    """The lowest location ID of each structure: a place to go to with Viking's Goto Location (F12)."""
    rows = []
    for chunk in chunks(ids):
        rows += get_all("Locations", {"$apply": f"filter(ParentID in ({chunk}))"
                                                "/groupby((ParentID),aggregate(ID with min as Location))"})
    return pd.DataFrame(rows, columns=["ParentID", "Location"]).set_index("ParentID")["Location"]


# [checks]
def junctions(links: pd.DataFrame) -> pd.DataFrame:
    """Links between two gap junction halves, one row per pair (``A`` the lower ID), however many rows store it."""
    both = links[(links["SourceType"] == GAP_JUNCTION) & (links["TargetType"] == GAP_JUNCTION)]
    pairs = pd.DataFrame({"A": both[["SourceID", "TargetID"]].min(axis=1),
                          "B": both[["SourceID", "TargetID"]].max(axis=1), "Bidirectional": both["Bidirectional"]})
    return pairs.groupby(["A", "B"]).agg(Rows=("Bidirectional", "size"),
                                         Bidirectional=("Bidirectional", "all")).reset_index()


def checks(halves: pd.DataFrame, links: pd.DataFrame, sections: pd.DataFrame) -> pd.DataFrame:
    """One row per finding: ``Check``, the half, its cell and label, the other structure, a location to go to."""
    pairs = junctions(links)
    rows = []

    def add(check: str, half: int, other: int | None = None) -> None:
        rows.append({"Check": check, "Structure": half, "Cell": halves.at[half, "Cell"],
                     "Label": halves.at[half, "Label"], "Other": other})

    ends = pd.concat([links.loc[links["SourceType"] == GAP_JUNCTION, "SourceID"],
                      links.loc[links["TargetType"] == GAP_JUNCTION, "TargetID"]])
    for half in sorted(set(halves.index) - set(ends)):
        add("no partner", half)
    partners = pd.concat([pairs[["A", "B"]].set_axis(["Half", "Other"], axis=1),
                          pairs[["B", "A"]].set_axis(["Half", "Other"], axis=1)])
    for half, mine in partners.groupby("Half"):
        if len(mine) > 1:
            for other in mine["Other"]:
                add("two partners", half, other)
    for _, link in links.iterrows():
        source_gj, target_gj = link["SourceType"] == GAP_JUNCTION, link["TargetType"] == GAP_JUNCTION
        if source_gj != target_gj:
            half, other = (link["SourceID"], link["TargetID"]) if source_gj else (link["TargetID"], link["SourceID"])
            add("partner not a gap junction", half, other)
    for _, pair in pairs.iterrows():
        if not pair["Bidirectional"]:
            add("one-way link", pair["A"], pair["B"])
        if pair["Rows"] > 1:
            add("stored twice", pair["A"], pair["B"])
        if halves.at[pair["A"], "Cell"] == halves.at[pair["B"], "Cell"]:
            add("same cell", pair["A"], pair["B"])
    drawn = sections.groupby("ParentID")["Z"].apply(set)
    for _, pair in pairs.iterrows():
        za, zb = drawn.get(pair["A"], set()), drawn.get(pair["B"], set())
        if za != zb:
            add("sections differ", pair["A"], pair["B"])
    found = pd.DataFrame(rows, columns=["Check", "Structure", "Cell", "Label", "Other"])
    found["Other"] = found["Other"].astype("Int64")
    found["Location"] = found["Structure"].map(first_locations(found["Structure"].unique().tolist())).astype("Int64")
    found["Check"] = pd.Categorical(found["Check"], CHECKS, ordered=True)
    return found.sort_values(["Check", "Structure"]).reset_index(drop=True)
# [/checks]


# [pairs]
def section_pairs(sections: pd.DataFrame, pairs: pd.DataFrame, halves: pd.DataFrame) -> pd.DataFrame:
    """One row per pair of linked halves on two cells and section where both have lines by known annotators."""
    pairs = pairs[pairs["A"].map(halves["Cell"]) != pairs["B"].map(halves["Cell"])]
    columns = ["ParentID", "Z", "Length_um", "Annotator", "Cell", "Label"]
    a = sections[columns].set_axis(["A", "Z", "LengthA_um", "AnnotatorA", "CellA", "LabelA"], axis=1)
    b = sections[columns].set_axis(["B", "Z", "LengthB_um", "AnnotatorB", "CellB", "LabelB"], axis=1)
    out = pairs[["A", "B"]].merge(a, on="A").merge(b, on=["B", "Z"])
    out = out[(out["AnnotatorA"] != "unknown") & (out["AnnotatorB"] != "unknown")].copy()
    out["LogRatio"] = np.log(out["LengthA_um"] / out["LengthB_um"])
    out["Same"] = out["AnnotatorA"] == out["AnnotatorB"]
    out["Copy"] = out["LogRatio"].abs() < COPY_TOLERANCE
    return out.sort_values(["A", "B", "Z"]).reset_index(drop=True)


def spread_interval(drawn: pd.DataFrame, repeats: int = BOOTSTRAP) -> tuple[float, float]:
    """95 % interval of the spread, resampling junctions (the sections of one junction are not independent)."""
    rng = np.random.default_rng(0)
    groups = [group.to_numpy() for _, group in drawn["LogRatio"].groupby(drawn["A"])]
    spreads = [iqr(np.concatenate([groups[k] for k in rng.integers(0, len(groups), len(groups))]))
               for _ in range(repeats)]
    return float(np.quantile(spreads, 0.025)), float(np.quantile(spreads, 0.975))


def pair_summary(pairs: pd.DataFrame) -> pd.DataFrame:
    """Same annotator or two: section pairs, junctions, the share of copies, and the ratio of lines drawn twice."""
    rows = []
    for same, mine in pairs.groupby("Same"):
        drawn = mine[~mine["Copy"]]
        row = {"Annotators": "same" if same else "different", "Pairs": len(mine),
               "Junctions": mine["A"].nunique(), "Copy_share": mine["Copy"].mean(), "Drawn": len(drawn)}
        if len(drawn) >= 4:  # enough lines drawn twice for quartiles
            low, high = spread_interval(drawn)
            quartiles = drawn["LogRatio"].quantile([0.25, 0.5, 0.75]).to_numpy()
            row |= {"Median_pct": percent(quartiles[1]), "Q1_pct": percent(quartiles[0]),
                    "Q3_pct": percent(quartiles[2]), "Spread": iqr(drawn["LogRatio"].to_numpy()),
                    "Spread_low": low, "Spread_high": high}
        rows.append(row)
    out = pd.DataFrame(rows).set_index("Annotators")
    return out.round({"Copy_share": 3, "Median_pct": 1, "Q1_pct": 1, "Q3_pct": 1, "Spread": 3, "Spread_low": 3,
                      "Spread_high": 3})
# [/pairs]


def draw(found: pd.DataFrame, halves: int, junction_count: int, pairs: pd.DataFrame, path: Path) -> None:
    """Top: findings per check. Bottom: ratio of the two halves' lengths on a section, copies left out."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 1, figsize=(7.5, 8), gridspec_kw={"height_ratios": [1, 1.2]})
    ax = axes[0]
    counts = found.drop_duplicates(["Check", "Structure"])["Check"].value_counts().reindex(CHECKS).fillna(0)
    y = np.arange(len(counts))[::-1]
    ax.barh(y, counts.to_numpy(), color="#2f6f4f")
    for yy, value in zip(y, counts.to_numpy()):
        ax.text(value, yy, f" {int(value)}", va="center", fontsize=9)
    ax.set_yticks(y, list(counts.index), fontsize=9)
    ax.set_xscale("symlog", linthresh=10)
    ax.set_xlim(0, max(10, counts.max()) * 4)
    ax.set_xlabel("gap junction halves with the finding (log scale above 10)")
    ax.set_title(f"{halves} gap junction halves, {junction_count} linked pairs", fontsize=11)

    ax = axes[1]
    largest = pairs.loc[~pairs["Copy"], "LogRatio"].abs().max()
    if not np.isfinite(largest):
        raise SystemExit("no pair of lines was drawn twice: there is no length ratio to plot")
    steps = int(np.ceil(largest / LOG_RATIO_BIN))
    bins = np.arange(-steps, steps + 1) * LOG_RATIO_BIN
    limit = float(bins[-1])
    print(f"ratio axis: largest ratio {np.exp(largest):.2f} times, axis to {np.exp(limit):.2f} times either way")
    for same, colour, style, name in ((True, "#2f6f4f", "-", "same annotator"),
                                      (False, "#c45a00", "--", "two annotators")):
        mine = pairs[pairs["Same"] == same]
        ratio = mine.loc[~mine["Copy"], "LogRatio"]
        ax.hist(ratio, bins=bins, histtype="step", lw=1.8, ls=style, color=colour,
                label=f"{name}: {len(ratio)} drawn twice, {mine['Copy'].mean():.0%} of {len(mine)} are copies")
    ax.axvline(0, color="0.6", lw=1)
    marks = [(0.25, "1/4"), (0.5, "1/2"), (2 / 3, "2/3"), (1, "1"), (1.5, "1.5"), (2, "2"), (4, "4")]
    shown = [(np.log(ratio), name) for ratio, name in marks if abs(np.log(ratio)) <= limit]
    ax.set_xticks([x for x, _ in shown], [name for _, name in shown])
    ax.set_xlim(-limit, limit)
    ax.set_yscale("log")
    ax.set_ylabel("section pairs (log scale)")
    ax.set_xlabel("length of one half over the other on a section (log scale)")
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the findings and the length ratios")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    halves, links = read_halves()
    sections = contact_lines([GAP_JUNCTION])
    found = checks(halves, links, sections)
    pairs = section_pairs(sections, junctions(links), halves)
    summary = pair_summary(pairs)
    print(f"{len(halves)} gap junction halves, {len(junctions(links))} linked pairs of halves, "
          f"{len(links)} links touching a half")
    print(found.drop_duplicates(["Check", "Structure"])["Check"].value_counts().reindex(CHECKS)
          .fillna(0).astype(int).to_string())
    with pd.option_context("display.width", 200):
        print(summary.to_string())
    found.to_csv(args.out / "rc1_gj_checks.csv", index=False)
    pairs.to_csv(args.out / "rc1_gj_pairs.csv", index=False)
    summary.to_csv(args.out / "rc1_gj_summary.csv")
    print(f"wrote rc1_gj_checks.csv, rc1_gj_pairs.csv and rc1_gj_summary.csv in {args.out}")
    if args.figure:
        draw(found, len(halves), len(junctions(links)), pairs, args.out / "rc1_gj_halves.png")
        print("wrote rc1_gj_halves.png")


if __name__ == "__main__":
    main()
