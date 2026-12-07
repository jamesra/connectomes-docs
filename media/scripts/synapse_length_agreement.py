"""Measure how consistently annotators size synapses in RC1: the line drawn along each contact, by annotator.

Reads Viking's public, read-only OData service for RC1; no account is needed. Annotators draw a synapse or gap
junction as a line along the contact on every section it crosses; the server's contact area is the sum of those
lines' lengths times the section thickness. Many contacts were drawn by more than one person, a section or two each.
A contact changes from one 70 nm section to the next, but not by who draws it, so where one annotator's line meets
another's on the neighbouring sections the difference is partly how the two draw. Viking stores on each shape the
name of the last person to change it (``Username``).

The script reads every line (polyline or open curve) of every contact of the types in
``compare_cell_class.CONTACTS``, sums the lines per contact and section, and replaces annotators by anonymous ids
(``A01`` drew the most contact lines); a blank name, a network address, or a section whose lines two people drew
counts as ``unknown``.

* ``neighbour_offsets()``: each section of a contact against the median length other annotators drew on the same
  contact within ``WINDOW`` sections (``Offset``, natural log of the ratio);
* ``annotator_offsets()``: per annotator, the median offset in per cent of length, with a 95 % interval from
  resampling contacts, and how many sections and contacts it rests on;
* ``section_steps()``: the change of length between two consecutive sections of a contact, split into steps where
  the same annotator drew both and handovers where two different annotators did;
* ``type_summary()``: per contact type, the contacts, the share with a handover, and the median steps;
* ``class_offsets()``: per cell class, the share of its contact sections each annotator drew, and the offset that
  mix alone would give the class.

Usage::

    python synapse_length_agreement.py --out . --figure

prints the summary and writes ``rc1_synapse_annotator_offsets.csv`` (one row per annotator),
``rc1_synapse_steps.csv`` (one row per pair of consecutive sections), ``rc1_synapse_types.csv`` (one row per
contact type), ``rc1_synapse_class_offsets.csv`` (one row per class) and, with ``--figure``,
``rc1_synapse_length_agreement.png``. Needs ``requests``, ``numpy`` and
``pandas`` (``matplotlib`` too for ``--figure``) and ``compare_cell_class.py`` in the same folder. Python 3.10 or
later.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import CONTACTS, get_all

#: Line shapes: polyline (3) and open curve (5). Viking's Radius of a line is half its length.
LINE_SHAPES = (3, 5)
#: Sections either side of a section whose lines it is compared with.
WINDOW = 2
#: Fewest other-annotator sections a section needs within the window to be compared.
MIN_REFERENCE = 1
#: Fewest sections, and contacts, an annotator needs for an offset to be reported.
MIN_SECTIONS, MIN_CONTACTS = 200, 50
#: Fewest cells with contact lines a class needs for ``class_offsets``.
MIN_CLASS_CELLS = 5
#: Labels that name no class (see "Which labels to trust").
NO_CLASS = ("", "NULL", "Reference Annotation")
#: Resamples of contacts for the 95 % intervals.
BOOTSTRAP = 2000
#: A Username that is a network address was written by early clients; it names a computer, not a person.
ADDRESS = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")


def percent(log_ratio: float | np.ndarray) -> float | np.ndarray:
    """A natural-log length ratio as a per-cent change of length."""
    return (np.exp(log_ratio) - 1) * 100


# [lines]
def contact_lines(contacts: list[str] = CONTACTS) -> pd.DataFrame:
    """One row per contact and section: summed line length (µm), contact type, cell, class, anonymous annotator."""
    um = float(get_all("Scale()")[0]["X"]["Value"]) / 1000
    types = pd.DataFrame(get_all("StructureTypes", {"$select": "ID,Name"}))
    types = types.assign(Name=types["Name"].str.strip()).set_index("ID")["Name"]
    types = types[types.isin(contacts)]
    structures = pd.DataFrame(get_all("Structures", {"$filter": f"TypeID in ({','.join(map(str, types.index))})",
                                                     "$select": "ID,TypeID,ParentID"})).set_index("ID")
    cells = pd.DataFrame(get_all("Structures", {"$filter": "TypeID eq 1", "$select": "ID,Label"}),
                         columns=["ID", "Label"]).set_index("ID")["Label"].fillna("").str.rstrip()
    rows = get_all("Locations", {"$filter": f"TypeCode in {LINE_SHAPES}",
                                 "$select": "ID,ParentID,Z,Radius,Username"})
    lines = pd.DataFrame(rows, columns=["ID", "ParentID", "Z", "Radius", "Username"])
    lines = lines[lines["ParentID"].isin(structures.index) & (lines["Radius"] > 0)].copy()  # contact lines only
    lines["Length_um"] = 2 * lines.pop("Radius") * um
    name = lines.pop("Username").fillna("").str.strip()
    known = (name != "") & ~name.str.match(ADDRESS)
    ranks = name[known].value_counts()
    ranks = ranks.rename_axis("name").reset_index().sort_values(["count", "name"], ascending=[False, True])
    anonymous = {person: f"A{i + 1:02d}" for i, person in enumerate(ranks["name"])}
    lines["Annotator"] = name.map(anonymous).fillna("unknown")  # the names themselves are not kept
    sections = lines.groupby(["ParentID", "Z"]).agg(
        Length_um=("Length_um", "sum"), Lines=("ID", "size"),
        Annotator=("Annotator", lambda who: who.iloc[0] if who.nunique() == 1 else "unknown")).reset_index()
    sections["Type"] = sections["ParentID"].map(structures["TypeID"]).map(types)
    sections["Cell"] = sections["ParentID"].map(structures["ParentID"]).astype("Int64")
    sections["Label"] = sections["Cell"].map(cells).fillna("")
    return sections.sort_values(["ParentID", "Z"]).reset_index(drop=True)
# [/lines]


# [offsets]
def neighbour_offsets(sections: pd.DataFrame, window: int = WINDOW,
                      min_reference: int = MIN_REFERENCE) -> pd.DataFrame:
    """Each section of a contact against the median length other annotators drew within ``window`` sections."""
    rows = []
    mixed = sections.groupby("ParentID")["Annotator"].transform(lambda who: who[who != "unknown"].nunique()) > 1
    for contact, mine in sections[mixed].groupby("ParentID"):
        z, length, who = mine["Z"].to_numpy(), mine["Length_um"].to_numpy(), mine["Annotator"].to_numpy()
        for i in np.flatnonzero(who != "unknown"):
            near = (np.abs(z - z[i]) <= window) & (z != z[i]) & (who != who[i]) & (who != "unknown")
            if near.sum() >= min_reference:
                rows.append({"ParentID": contact, "Type": mine["Type"].iloc[0], "Z": z[i], "Annotator": who[i],
                             "Offset": np.log(length[i] / np.median(length[near]))})
    return pd.DataFrame(rows)


def contact_bootstrap(values: pd.Series, contacts: pd.Series, repeats: int = BOOTSTRAP) -> tuple[float, float]:
    """95 % interval of the median, resampling whole contacts (sections of one contact are not independent)."""
    rng = np.random.default_rng(0)
    groups = [group.to_numpy() for _, group in values.groupby(contacts)]
    medians = [np.median(np.concatenate([groups[k] for k in rng.integers(0, len(groups), len(groups))]))
               for _ in range(repeats)]
    return float(np.quantile(medians, 0.025)), float(np.quantile(medians, 0.975))


def annotator_offsets(offsets: pd.DataFrame, min_sections: int = MIN_SECTIONS,
                      min_contacts: int = MIN_CONTACTS) -> pd.DataFrame:
    """Per annotator with enough sections: median offset in per cent of length, its 95 % interval, sections, contacts."""
    rows = {}
    for who, mine in offsets.groupby("Annotator"):
        if len(mine) < min_sections or mine["ParentID"].nunique() < min_contacts:
            continue
        low, high = contact_bootstrap(mine["Offset"], mine["ParentID"])
        rows[who] = {"Sections": len(mine), "Contacts": mine["ParentID"].nunique(),
                     "Offset_pct": percent(mine["Offset"].median()), "Low_pct": percent(low),
                     "High_pct": percent(high)}
    out = pd.DataFrame.from_dict(rows, orient="index")
    out.index.name = "Annotator"
    return out.round(1).sort_values("Offset_pct")
# [/offsets]


# [steps]
def section_steps(sections: pd.DataFrame) -> pd.DataFrame:
    """Consecutive sections of a contact, both with a known annotator: the length change, and whether it is a handover."""
    after = sections.groupby("ParentID").shift(-1)
    pairs = sections.assign(NextZ=after["Z"], NextLength=after["Length_um"], NextAnnotator=after["Annotator"])
    pairs = pairs[(pairs["NextZ"] == pairs["Z"] + 1) & (pairs["Annotator"] != "unknown")
                  & (pairs["NextAnnotator"] != "unknown")]
    return pd.DataFrame({"ParentID": pairs["ParentID"], "Type": pairs["Type"], "Z": pairs["Z"],
                         "Step": np.abs(np.log(pairs["NextLength"] / pairs["Length_um"])),
                         "Handover": pairs["Annotator"] != pairs["NextAnnotator"]})


def type_summary(sections: pd.DataFrame, steps: pd.DataFrame) -> pd.DataFrame:
    """Per contact type: contacts, median sections and length per section, handover share, and median steps (%)."""
    per_contact = sections.groupby("ParentID").agg(Type=("Type", "first"), Sections=("Z", "size"))
    handover = steps.groupby("ParentID")["Handover"].any()
    rows = {}
    for kind, mine in per_contact.groupby("Type"):
        own = steps[steps["Type"] == kind]
        rows[kind] = {"Contacts": len(mine), "Sections_median": mine["Sections"].median(),
                      "Length_median_um": sections.loc[sections["Type"] == kind, "Length_um"].median(),
                      "Pairs": len(own), "Handover_share": own["Handover"].mean(),
                      "ContactsWithHandover": int(handover.reindex(mine.index, fill_value=False).sum()),
                      "SameStep_pct": percent(own.loc[~own["Handover"], "Step"].median()),
                      "HandoverStep_pct": percent(own.loc[own["Handover"], "Step"].median())}
    out = pd.DataFrame.from_dict(rows, orient="index")
    out.index.name = "Type"
    return out.round({"Length_median_um": 3, "Handover_share": 3, "SameStep_pct": 1, "HandoverStep_pct": 1})
# [/steps]


# [classes]
def class_offsets(sections: pd.DataFrame, annotators: pd.DataFrame, offsets: pd.DataFrame,
                  min_cells: int = MIN_CLASS_CELLS) -> pd.DataFrame:
    """Per cell class: cells, the share of contact sections by its main annotator, and the offset the mix gives.

    ``MixOffset_pct`` weights each annotator's offset by the share of the class's contact sections they drew;
    sections by an annotator without a reported offset count as 0 and are given as ``Unrated_share``.
    """
    pooled = offsets["Offset"].median()
    effect = np.log1p(annotators["Offset_pct"] / 100) - pooled  # each annotator against the pooled median
    rows = {}
    for label, mine in sections[~sections["Label"].isin(NO_CLASS)].groupby("Label"):
        if mine["Cell"].nunique() < min_cells:
            continue
        share = mine["Annotator"].value_counts(normalize=True)
        rated = share.index.isin(effect.index)
        rows[label] = {"Cells": mine["Cell"].nunique(), "Contacts": mine["ParentID"].nunique(),
                       "Sections": len(mine), "Annotators": mine["Annotator"].nunique(), "Main": share.index[0],
                       "Main_share": share.iloc[0], "Unrated_share": share[~rated].sum(),
                       "MixOffset_pct": percent((share[rated] * effect.reindex(share.index[rated])).sum())}
    out = pd.DataFrame.from_dict(rows, orient="index")
    out.index.name = "Label"
    return out.round({"Main_share": 2, "Unrated_share": 2, "MixOffset_pct": 1}).sort_values("Cells", ascending=False)
# [/classes]


def draw(annotators: pd.DataFrame, pooled_pct: float, steps: pd.DataFrame, path: Path) -> None:
    """Top: each annotator's offset. Bottom: length change between consecutive sections, same annotator or handover."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 1, figsize=(7.5, 10.5), gridspec_kw={"height_ratios": [1.5, 1]})
    ax = axes[0]
    order = annotators.sort_values("Offset_pct")
    y = np.arange(len(order))
    ax.errorbar(order["Offset_pct"], y, xerr=[order["Offset_pct"] - order["Low_pct"],
                                              order["High_pct"] - order["Offset_pct"]],
                fmt="o", color="#2f6f4f", ecolor="#8fb8a0", capsize=2, ms=5)
    ax.axvline(pooled_pct, color="0.5", lw=1, ls="--", label=f"all annotators: {pooled_pct:+.1f} %")
    ax.axvline(0, color="0.8", lw=1)
    ax.set_yticks(y, [f"{who} ({int(row.Contacts)} contacts)" for who, row in order.iterrows()], fontsize=8)
    ax.set_xlabel("line length against other annotators' lines within 2 sections (%, median, 95 % interval)")
    ax.set_title("how long each annotator draws a synapse line", fontsize=11)
    ax.legend(fontsize=8, frameon=False, loc="lower right")

    ax = axes[1]
    bins = np.linspace(0, 150, 51)
    for handover, colour, name in ((False, "#2f6f4f", "same annotator"), (True, "#c45a00", "handover")):
        step = percent(steps.loc[steps["Handover"] == handover, "Step"])
        ax.hist(step.clip(upper=150), bins=bins, histtype="step", lw=1.8, color=colour, density=True,
                label=f"{name}: median {step.median():.0f} % (n = {len(step)})")
    ax.set_xlabel("length change between consecutive sections of a contact (%, above 150 shown at 150)")
    ax.set_ylabel("share of pairs")
    ax.set_title("section to section: one annotator against a handover", fontsize=11)
    ax.legend(fontsize=8, frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    parser.add_argument("--figure", action="store_true", help="also draw the offsets and the steps")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    sections = contact_lines()
    named = sections[sections["Annotator"] != "unknown"]
    per_contact = named.groupby("ParentID")["Annotator"].nunique()
    print(f"contact sections drawn as lines: {len(sections)} on {sections['ParentID'].nunique()} contacts, "
          f"{(sections['Annotator'] == 'unknown').mean():.1%} by unknown annotators; contacts drawn by two or more "
          f"named annotators: {(per_contact > 1).sum()} of {len(per_contact)}")

    offsets = neighbour_offsets(sections)
    pooled = offsets["Offset"].median()
    annotators = annotator_offsets(offsets)
    annotators.to_csv(args.out / "rc1_synapse_annotator_offsets.csv")
    spread = np.log1p(annotators["Offset_pct"] / 100)
    print(f"sections compared with other annotators' lines: {len(offsets)} on {offsets['ParentID'].nunique()} "
          f"contacts; pooled median offset {percent(pooled):+.1f} % of length (quartiles "
          f"{percent(offsets['Offset'].quantile(0.25)):+.1f} to {percent(offsets['Offset'].quantile(0.75)):+.1f})")
    print(f"  {len(annotators)} annotators with at least {MIN_SECTIONS} sections on {MIN_CONTACTS} contacts: "
          f"offsets from {annotators['Offset_pct'].min():+.1f} to {annotators['Offset_pct'].max():+.1f} %, "
          f"standard deviation {spread.std() * 100:.1f} % of length")
    with pd.option_context("display.width", 200):
        print(annotators.to_string())

    steps = section_steps(sections)
    steps.to_csv(args.out / "rc1_synapse_steps.csv")
    for handover, rows in steps.groupby("Handover"):
        step = percent(rows["Step"])
        print(f"{'handover' if handover else 'same annotator'}: {len(rows)} pairs, length change median "
              f"{step.median():.1f} % (quartiles {step.quantile(0.25):.1f} to {step.quantile(0.75):.1f})")
    types = type_summary(sections, steps)
    types.to_csv(args.out / "rc1_synapse_types.csv")
    with pd.option_context("display.width", 200):
        print(types.to_string())
    classes = class_offsets(sections, annotators, offsets)
    classes.to_csv(args.out / "rc1_synapse_class_offsets.csv")
    print(f"{len(classes)} classes with contact lines on at least {MIN_CLASS_CELLS} cells: mix offsets from "
          f"{classes['MixOffset_pct'].min():+.1f} to {classes['MixOffset_pct'].max():+.1f} % of length")
    with pd.option_context("display.width", 200, "display.max_rows", 200):
        print(classes.to_string())
    print("wrote rc1_synapse_annotator_offsets.csv, rc1_synapse_steps.csv, rc1_synapse_types.csv and "
          f"rc1_synapse_class_offsets.csv in {args.out}")
    if args.figure:
        draw(annotators, percent(pooled), steps, args.out / "rc1_synapse_length_agreement.png")
        print("wrote rc1_synapse_length_agreement.png")


if __name__ == "__main__":
    main()
