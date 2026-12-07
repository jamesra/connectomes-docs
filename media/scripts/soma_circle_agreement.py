"""Measure how consistently annotators draw soma circles in RC1, and how circles compare with outlines on one cell.

Reads Viking's public, read-only OData service for RC1; no account is needed. RC1's sections run parallel to the
retinal layers, so each section cuts a soma en face, and on each section an annotator drew the soma as a circle or
an outline. Most somata were drawn by several people, a few sections each. A soma changes little from one 70 nm
section to the next, so where one annotator's circle meets another's on the neighbouring sections, the difference
is mostly how the two draw. Viking stores on each shape the name of the last person to change it (``Username``).

The script reads every circle or outline in RC1 at least ``MIN_SOMA_UM`` in radius (the radius of a circle of equal
area) on a cell, keeps the widest shape per cell and section, and keeps the run of sections around each cell's
widest cross-section where the cell stays at least half as wide (``soma_size.height_run``). Annotators are replaced
by anonymous ids (``A01`` drew the most soma shapes); a blank name or a network address counts as ``unknown``.

* ``neighbour_offsets()``: for each circle on a neuron, its area against the median area of the shapes other
  annotators drew on the same cell within ``WINDOW`` sections (``Offset``, natural log of the ratio);
* ``annotator_offsets()``: per annotator, the median offset in per cent of area, with a 95 % interval from
  resampling cells, and how many circles and cells it rests on;
* ``section_steps()``: the change of area between two consecutive sections drawn as circles, split into steps where
  the same annotator drew both and handovers where two different annotators did;
* ``circle_vs_outline()``: on cells drawn partly with circles and partly with outlines, each circle against the
  outlines within ``WINDOW`` sections of it;
* ``class_offsets()``: per class, the share of its soma circles each annotator drew, and the offset that mix alone
  would give the class.

Usage::

    python soma_circle_agreement.py --out . --figure

prints the summary and writes ``rc1_soma_annotator_offsets.csv`` (one row per annotator), ``rc1_soma_steps.csv``
(one row per pair of consecutive sections), ``rc1_soma_circle_vs_outline.csv`` (one row per circle near an
outline), ``rc1_soma_class_offsets.csv`` (one row per class) and, with ``--figure``,
``rc1_soma_circle_agreement.png``. Needs ``requests``, ``numpy`` and ``pandas`` (``matplotlib`` too for
``--figure``), and ``soma_size.py`` with the scripts it reads, in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import chunks, get_all
from edge_effects import nm_per_px
from soma_size import HEIGHT_SHARE, height_run
from z_truncation import MIN_SOMA_UM

#: Labels of glia in RC1: Müller cells (MC) and microglia (uG, uG?).
GLIA = ("MC", "uG", "uG?")
#: Labels that name no class (see "Which labels to trust").
NO_CLASS = ("", "NULL", "Reference Annotation")
#: Sections either side of a circle whose shapes it is compared with.
WINDOW = 2
#: Fewest other-annotator sections a circle needs within the window to be compared.
MIN_REFERENCE = 2
#: Fewest circles, and cells, an annotator needs for an offset to be reported.
MIN_CIRCLES, MIN_CELLS = 50, 5
#: Fewest cells with soma circles a class needs for ``class_offsets``.
MIN_CLASS_CELLS = 5
#: Resamples of cells for the 95 % intervals.
BOOTSTRAP = 2000
#: A Username that is a network address was written by early clients; it names a computer, not a person.
ADDRESS = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")


def percent(log_ratio: float | np.ndarray) -> float | np.ndarray:
    """A natural-log area ratio as a per-cent change of area."""
    return (np.exp(log_ratio) - 1) * 100


# [shapes]
def soma_shapes(min_soma_um: float = MIN_SOMA_UM) -> pd.DataFrame:
    """Every cell's soma sections: the widest circle or outline per section, with an anonymous annotator id."""
    um = nm_per_px() / 1000
    rows = get_all("Locations", {"$filter": f"TypeCode in (1,4,6) and Radius ge {min_soma_um / um:.0f}",
                                 "$select": "ID,ParentID,Z,Radius,TypeCode,Username"})
    shapes = pd.DataFrame(rows, columns=["ID", "ParentID", "Z", "Radius", "TypeCode", "Username"])
    labels = []
    for chunk in chunks(shapes["ParentID"]):
        labels += get_all("Structures", {"$filter": f"TypeID eq 1 and ID in ({chunk})", "$select": "ID,Label"})
    labels = pd.DataFrame(labels, columns=["ID", "Label"]).set_index("ID")["Label"].fillna("").str.rstrip()
    shapes = shapes[shapes["ParentID"].isin(labels.index)].copy()  # cells only
    shapes["Label"] = shapes["ParentID"].map(labels)
    shapes["Group"] = np.select([shapes["Label"].isin(GLIA), shapes["Label"].isin(NO_CLASS)],
                                ["glia", "unlabelled"], default="neuron")
    name = shapes.pop("Username").fillna("").str.strip()
    known = (name != "") & ~name.str.match(ADDRESS)
    ranks = name[known].value_counts()
    ranks = ranks.rename_axis("name").reset_index().sort_values(["count", "name"], ascending=[False, True])
    anonymous = {person: f"A{i + 1:02d}" for i, person in enumerate(ranks["name"])}
    shapes["Annotator"] = name.map(anonymous).fillna("unknown")  # the names themselves are not kept
    shapes["Radius_um"] = shapes.pop("Radius") * um
    shapes["Area_um2"] = np.pi * shapes["Radius_um"] ** 2
    shapes = shapes.sort_values("Radius_um").drop_duplicates(["ParentID", "Z"], keep="last")
    runs = []
    for cell, profile in shapes.groupby("ParentID"):
        widest = profile.loc[profile["Radius_um"].idxmax()]
        low, high = height_run(profile, int(widest["Z"]), float(widest["Radius_um"]))
        runs.append(profile[profile["Z"].between(low, high)
                            & (profile["Radius_um"] >= HEIGHT_SHARE * widest["Radius_um"])])
    return pd.concat(runs).sort_values(["ParentID", "Z"]).set_index("ID")
# [/shapes]


# [offsets]
def neighbour_offsets(shapes: pd.DataFrame, window: int = WINDOW, min_reference: int = MIN_REFERENCE) -> pd.DataFrame:
    """Each circle on a neuron against the median area other annotators drew within ``window`` sections."""
    rows = []
    for cell, soma in shapes[shapes["Group"] == "neuron"].groupby("ParentID"):
        z, area, who = soma["Z"].to_numpy(), soma["Area_um2"].to_numpy(), soma["Annotator"].to_numpy()
        for i in np.flatnonzero((soma["TypeCode"] == 1).to_numpy() & (who != "unknown")):
            near = (np.abs(z - z[i]) <= window) & (z != z[i]) & (who != who[i])
            if near.sum() >= min_reference:
                rows.append({"ID": soma.index[i], "ParentID": cell, "Label": soma["Label"].iloc[0], "Z": z[i],
                             "Annotator": who[i], "Offset": np.log(area[i] / np.median(area[near]))})
    return pd.DataFrame(rows).set_index("ID")


def cell_bootstrap(values: pd.Series, cells: pd.Series, repeats: int = BOOTSTRAP) -> tuple[float, float]:
    """95 % interval of the median, resampling whole cells (circles of one cell are not independent)."""
    rng = np.random.default_rng(0)
    groups = [group.to_numpy() for _, group in values.groupby(cells)]
    medians = [np.median(np.concatenate([groups[k] for k in rng.integers(0, len(groups), len(groups))]))
               for _ in range(repeats)]
    return float(np.quantile(medians, 0.025)), float(np.quantile(medians, 0.975))


def annotator_offsets(offsets: pd.DataFrame, min_circles: int = MIN_CIRCLES,
                      min_cells: int = MIN_CELLS) -> pd.DataFrame:
    """Per annotator with enough circles: median offset in per cent of area, its 95 % interval, circles and cells."""
    rows = {}
    for who, mine in offsets.groupby("Annotator"):
        if len(mine) < min_circles or mine["ParentID"].nunique() < min_cells:
            continue
        low, high = cell_bootstrap(mine["Offset"], mine["ParentID"])
        rows[who] = {"Circles": len(mine), "Cells": mine["ParentID"].nunique(),
                     "Offset_pct": percent(mine["Offset"].median()), "Low_pct": percent(low),
                     "High_pct": percent(high)}
    out = pd.DataFrame.from_dict(rows, orient="index")
    out.index.name = "Annotator"
    return out.round(1).sort_values("Offset_pct")
# [/offsets]


# [steps]
def section_steps(shapes: pd.DataFrame) -> pd.DataFrame:
    """Consecutive sections of a neuron's soma both drawn as circles: the area change, and whether it is a handover."""
    soma = shapes[shapes["Group"] == "neuron"].sort_values(["ParentID", "Z"])
    after = soma.groupby("ParentID").shift(-1)
    pairs = soma.assign(NextZ=after["Z"], NextArea=after["Area_um2"], NextAnnotator=after["Annotator"],
                        NextType=after["TypeCode"])
    pairs = pairs[(pairs["NextZ"] == pairs["Z"] + 1) & (pairs["TypeCode"] == 1) & (pairs["NextType"] == 1)
                  & (pairs["Annotator"] != "unknown") & (pairs["NextAnnotator"] != "unknown")]
    return pd.DataFrame({"ParentID": pairs["ParentID"], "Z": pairs["Z"],
                         "Step": np.abs(np.log(pairs["NextArea"] / pairs["Area_um2"])),
                         "Handover": pairs["Annotator"] != pairs["NextAnnotator"]})
# [/steps]


# [outlines]
def circle_vs_outline(shapes: pd.DataFrame, window: int = WINDOW) -> pd.DataFrame:
    """On cells drawn with both, each circle's area over the median outline area within ``window`` sections."""
    rows = []
    for cell, soma in shapes.groupby("ParentID"):
        circle = (soma["TypeCode"] == 1).to_numpy()
        if circle.all() or not circle.any():
            continue
        z, area = soma["Z"].to_numpy(), soma["Area_um2"].to_numpy()
        for i in np.flatnonzero(circle):
            near = (np.abs(z - z[i]) <= window) & ~circle
            if near.any():
                rows.append({"ID": soma.index[i], "ParentID": cell, "Label": soma["Label"].iloc[0],
                             "Group": soma["Group"].iloc[0], "Z": z[i], "Annotator": soma["Annotator"].iloc[i],
                             "Ratio": area[i] / np.median(area[near])})
    return pd.DataFrame(rows).set_index("ID").round({"Ratio": 3})
# [/outlines]


# [classes]
def class_offsets(shapes: pd.DataFrame, annotators: pd.DataFrame, offsets: pd.DataFrame,
                  min_cells: int = MIN_CLASS_CELLS) -> pd.DataFrame:
    """Per class: cells, the share of soma circles by its main annotator, and the offset the annotator mix gives.

    ``MixOffset_pct`` weights each annotator's offset by the share of the class's circles they drew; circles by an
    annotator without a reported offset count as 0 and are given as ``Unrated_share``.
    """
    pooled = offsets["Offset"].median()
    effect = np.log1p(annotators["Offset_pct"] / 100) - pooled  # each annotator against the pooled median
    circles = shapes[(shapes["Group"] == "neuron") & (shapes["TypeCode"] == 1)]
    rows = {}
    for label, mine in circles.groupby("Label"):
        if mine["ParentID"].nunique() < min_cells:
            continue
        share = mine["Annotator"].value_counts(normalize=True)
        rated = share.index.isin(effect.index)
        rows[label] = {"Cells": mine["ParentID"].nunique(), "Circles": len(mine),
                       "Annotators": mine["Annotator"].nunique(), "Main": share.index[0],
                       "Main_share": share.iloc[0], "Unrated_share": share[~rated].sum(),
                       "MixOffset_pct": percent((share[rated] * effect.reindex(share.index[rated])).sum())}
    out = pd.DataFrame.from_dict(rows, orient="index")
    out.index.name = "Label"
    return out.round({"Main_share": 2, "Unrated_share": 2, "MixOffset_pct": 1}).sort_values("Cells", ascending=False)
# [/classes]


def draw(annotators: pd.DataFrame, pooled_pct: float, steps: pd.DataFrame, versus: pd.DataFrame,
         path: Path) -> None:
    """Top: each annotator's offset. Middle: area change between sections. Bottom: circle over nearby outline."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(3, 1, figsize=(7.5, 12.5), gridspec_kw={"height_ratios": [1.4, 1, 1]})
    ax = axes[0]
    order = annotators.sort_values("Offset_pct")
    y = np.arange(len(order))
    ax.errorbar(order["Offset_pct"], y, xerr=[order["Offset_pct"] - order["Low_pct"],
                                              order["High_pct"] - order["Offset_pct"]],
                fmt="o", color="#2f6f4f", ecolor="#8fb8a0", capsize=2, ms=5)
    ax.axvline(pooled_pct, color="0.5", lw=1, ls="--", label=f"all annotators: {pooled_pct:+.1f} %")
    ax.axvline(0, color="0.8", lw=1)
    ax.set_yticks(y, [f"{who} ({int(row.Cells)} cells)" for who, row in order.iterrows()], fontsize=8)
    ax.set_xlabel("circle area against other annotators' shapes within 2 sections (%, median, 95 % interval)")
    ax.set_title("how large each annotator draws a soma circle", fontsize=11)
    ax.legend(fontsize=8, frameon=False, loc="lower right")

    ax = axes[1]
    bins = np.linspace(0, 60, 41)
    for handover, colour, name in ((False, "#2f6f4f", "same annotator"), (True, "#c45a00", "handover")):
        step = percent(steps.loc[steps["Handover"] == handover, "Step"])
        ax.hist(step.clip(upper=60), bins=bins, histtype="step", lw=1.8, color=colour, density=True,
                label=f"{name}: median {step.median():.1f} % (n = {len(step)})")
    ax.set_xlabel("area change between consecutive sections drawn as circles (%, above 60 shown at 60)")
    ax.set_ylabel("share of pairs")
    ax.set_title("section to section: one annotator against a handover", fontsize=11)
    ax.legend(fontsize=8, frameon=False, loc="upper right")

    ax = axes[2]
    cells = versus.groupby("ParentID").agg(Label=("Label", "first"), Group=("Group", "first"),
                                           Median=("Ratio", "median")).sort_values(["Group", "Median"])
    row = {cell: i for i, cell in enumerate(cells.index)}
    colours = {"neuron": "#2f6f4f", "glia": "#c45a00", "unlabelled": "0.45"}
    for group, mine in versus.groupby("Group"):
        ax.scatter(mine["Ratio"], mine["ParentID"].map(row), s=24, color=colours.get(group, "0.45"),
                   label=f"{group}: {len(mine)} circles on {mine['ParentID'].nunique()} cells")
    ax.axvline(1, color="0.5", lw=1, ls="--")
    ax.set_yticks(range(len(cells)), [f"{cell} ({c.Label or 'no label'})" for cell, c in cells.iterrows()],
                  fontsize=8)
    ax.set_xlabel("circle area / median outline area within 2 sections, same cell")
    ax.set_title("cells drawn partly with circles, partly with outlines", fontsize=11)
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the offsets, steps and circle/outline ratio")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    shapes = soma_shapes()
    neurons = shapes[shapes["Group"] == "neuron"]
    print(f"soma sections: {len(shapes)} on {shapes['ParentID'].nunique()} cells; neurons: {len(neurons)} on "
          f"{neurons['ParentID'].nunique()} cells, {(neurons['TypeCode'] == 1).mean():.1%} circles, "
          f"{(neurons['Annotator'] == 'unknown').mean():.1%} by unknown annotators")
    per_cell = neurons[neurons["Annotator"] != "unknown"].groupby("ParentID")["Annotator"].nunique()
    print(f"  named annotators per neuron soma: median {per_cell.median():.0f}; drawn by one only: "
          f"{(per_cell == 1).sum()} of {len(per_cell)}")

    offsets = neighbour_offsets(shapes)
    pooled = offsets["Offset"].median()
    annotators = annotator_offsets(offsets)
    annotators.to_csv(args.out / "rc1_soma_annotator_offsets.csv")
    spread = np.log1p(annotators["Offset_pct"] / 100)
    print(f"circles compared with other annotators' shapes: {len(offsets)} on {offsets['ParentID'].nunique()} "
          f"cells; pooled median offset {percent(pooled):+.1f} % of area (quartiles "
          f"{percent(offsets['Offset'].quantile(0.25)):+.1f} to {percent(offsets['Offset'].quantile(0.75)):+.1f})")
    print(f"  {len(annotators)} annotators with at least {MIN_CIRCLES} circles on {MIN_CELLS} cells: offsets from "
          f"{annotators['Offset_pct'].min():+.1f} to {annotators['Offset_pct'].max():+.1f} %, standard deviation "
          f"{spread.std() * 100:.1f} % of area")
    with pd.option_context("display.width", 200):
        print(annotators.to_string())

    steps = section_steps(shapes)
    steps.to_csv(args.out / "rc1_soma_steps.csv")
    for handover, rows in steps.groupby("Handover"):
        step = percent(rows["Step"])
        print(f"{'handover' if handover else 'same annotator'}: {len(rows)} pairs, area change median "
              f"{step.median():.1f} % (quartiles {step.quantile(0.25):.1f} to {step.quantile(0.75):.1f})")

    versus = circle_vs_outline(shapes)
    versus.to_csv(args.out / "rc1_soma_circle_vs_outline.csv")
    for group, rows in versus.groupby("Group"):
        print(f"circle / nearby outline, {group}: {len(rows)} circles on {rows['ParentID'].nunique()} cells, median "
              f"{rows['Ratio'].median():.2f} (quartiles {rows['Ratio'].quantile(0.25):.2f} to "
              f"{rows['Ratio'].quantile(0.75):.2f})")

    classes = class_offsets(shapes, annotators, offsets)
    classes.to_csv(args.out / "rc1_soma_class_offsets.csv")
    with pd.option_context("display.width", 200):
        print(classes.to_string())
    print("wrote rc1_soma_annotator_offsets.csv, rc1_soma_steps.csv, rc1_soma_circle_vs_outline.csv and "
          f"rc1_soma_class_offsets.csv in {args.out}")
    if args.figure:
        draw(annotators, percent(pooled), steps, versus, args.out / "rc1_soma_circle_agreement.png")
        print("wrote rc1_soma_circle_agreement.png")


if __name__ == "__main__":
    main()
