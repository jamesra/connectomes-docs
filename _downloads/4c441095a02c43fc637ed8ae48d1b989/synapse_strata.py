"""Compare where an RC1 cell class makes and receives synapses in the inner plexiform layer (IPL) with where its arbor is.

Reads Viking's public, read-only OData service for RC1; no account is needed. For each cell of each class it

* builds the skeleton and its **cable profile** (share of IPL cable per depth bin) as ``stratification.py`` does;
* places every synapse and gap junction on the skeleton as ``synapse_density.py`` does, and keeps only those on it
  (not on an unlinked piece, not further than ``MAX_GAP_UM`` outside the process), so contacts and cable come from
  the same traced arbor;
* gives each contact the IPL depth of its own position (the mean of its locations), and makes a **contact profile**
  for each group in ``GROUPS``: outputs (the cell is presynaptic), inputs (postsynaptic) and gap junctions.

Then per cell and group: the contacts in the IPL, their centroid depth and 10th and 90th percentile depths, the
**shift** (contact centroid minus cable centroid) and the **overlap** of the contact profile with the cable profile
(1 = the contacts sit where the cable is, in proportion). Per class: the mean profile of each group over the cells
with at least ``MIN_CONTACTS`` such contacts in the IPL, and the overlap of the class's output and input profiles.

Usage::

    python synapse_strata.py --label CBb6 --label "GAC Aii" --out . --figure

writes ``rc1_<labels>_synapse_strata.csv`` (one row per cell, group and depth bin), ``rc1_<...>_synapse_strata_cells.csv``
(one row per cell and group), ``rc1_<...>_synapse_strata_classes.csv`` (one row per class, group and bin; group
``Cable`` is the cable profile) and with ``--figure`` ``rc1_<...>_synapse_strata.png``. Needs ``requests``, ``numpy``
and ``pandas`` (``matplotlib`` too for ``--figure``) and ``stratification.py``, ``synapse_density.py``,
``cell_skeleton.py``, ``compare_cell_class.py`` and ``ipl_depth.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import class_cells, get_all, label_stem
from ipl_depth import IPL, load_ipl
from stratification import MIN_IPL_CABLE_UM, STRATUM_BIN, _bins, _weighted_quantile, cell_profile, overlap
from synapse_density import MAX_GAP_UM, TRIM_UM, load_skeleton, on_skeleton, place_contacts

#: Contact types in each group. Outputs are the synapses the cell makes (it is the presynaptic side); a Postsynapse
#: is where it receives one. Gap junctions conduct both ways.
GROUPS = {"Output": ["Ribbon Synapse", "Conventional", "BC Conventional Synapse"],
          "Input": ["Postsynapse"],
          "Gap junction": ["Gap Junction"]}
#: A cell joins a class's profile for a group only with at least this many contacts of the group in the IPL.
MIN_CONTACTS = 10


# [cell]
def contact_profiles(contacts: pd.DataFrame, cable: pd.DataFrame, row: dict, ipl: IPL) -> tuple[list[dict], list[dict]]:
    """(per-bin rows, per-group summary rows) for one cell's contacts, against its cable profile ``cable``.

    ``contacts`` are the cell's contacts placed on its skeleton; only those counted on it are used. Each contact
    sits at the IPL depth of its mean position.
    """
    counted = contacts[on_skeleton(contacts, MAX_GAP_UM)]
    depth = ipl.depth(counted[["VolumeX", "VolumeY", "Z"]])["IPLDepth"].to_numpy() if len(counted) else np.array([])
    edges = _bins()
    cable_share = cable.set_index("Bin")["Share"].dropna()
    bins, summary = [], []
    for group, types in GROUPS.items():
        d = depth[counted["Contact"].isin(types).to_numpy()]
        inside = d[(d >= 0) & (d <= 1)]
        count, _ = np.histogram(d, bins=edges)
        share = pd.Series(count / len(inside) if len(inside) else np.nan, index=edges[:-1])
        share[(share.index < 0) | (share.index >= 1)] = np.nan
        bins += [{"Cell": row["Cell"], "Group": group, "Bin": b, "Contacts": int(c), "Share": round(float(s), 4)}
                 for b, c, s in zip(edges[:-1], count, share)]
        out = {"Cell": row["Cell"], "Group": group, "Contacts": len(d), "InIPL": len(inside)}
        if len(inside):
            centroid = float(inside.mean())
            out |= {"Centroid": round(centroid, 3),
                    "P10": round(_weighted_quantile(inside, np.ones(len(inside)), 0.1), 3),
                    "P90": round(_weighted_quantile(inside, np.ones(len(inside)), 0.9), 3),
                    "Shift": round(centroid - row["Centroid"], 3) if "Centroid" in row else np.nan,
                    "OverlapWithCable": overlap(share.dropna(), cable_share) if cable_share.sum() else np.nan}
        summary.append(out)
    return bins, summary
# [/cell]


def run(groups: dict[str, list[int]], ipl: IPL) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """(cable per bin, cable summary per cell, contacts per bin, contact summary per cell and group)."""
    scale_row = get_all("Scale()")[0]
    scale = (scale_row["X"]["Value"], scale_row["Z"]["Value"])
    types = {row["ID"]: row["Name"].strip() for row in get_all("StructureTypes", {"$select": "ID,Name"})}
    cable, cells, bins, summary = [], [], [], []
    total, n = sum(map(len, groups.values())), 0
    for name, ids in groups.items():
        for cell in ids:
            n += 1
            skeleton = load_skeleton(cell, scale, TRIM_UM)
            if not skeleton.edges:
                print(f"  {n}/{total} cell {cell}: no linked locations, left out", flush=True)
                continue
            profile, row = cell_profile(skeleton, ipl)
            contacts = place_contacts(skeleton, scale, types, linked=set())
            cell_bins, cell_summary = contact_profiles(contacts, profile, row, ipl)
            cable.append(profile)
            cells.append({"Class": name, **row})
            bins += cell_bins
            summary += [{"Class": name, **s} for s in cell_summary]
            counts = ", ".join(f"{s['InIPL']} {s['Group'].lower()}" for s in cell_summary)
            print(f"  {n}/{total} cell {cell} ({name}): {row['IPLCable_um']:.0f} um of IPL cable; in the IPL {counts}",
                  flush=True)
    return (pd.concat(cable, ignore_index=True), pd.DataFrame(cells).set_index("Cell"), pd.DataFrame(bins),
            pd.DataFrame(summary))


# [classes]
def class_profiles(cable: pd.DataFrame, cells: pd.DataFrame, bins: pd.DataFrame, summary: pd.DataFrame) -> pd.DataFrame:
    """Per class, group and IPL bin: the mean share over the cells that qualify, with the quartiles.

    Group ``Cable`` uses the cells with ``MIN_IPL_CABLE_UM`` µm of IPL cable; a contact group uses the cells that
    also have ``MIN_CONTACTS`` contacts of the group in the IPL. Every cell counts once.
    """
    kept = cells.index[cells["IPLCable_um"] >= MIN_IPL_CABLE_UM]
    parts = [cable[cable["Cell"].isin(kept)].assign(Group="Cable")]
    enough = summary[summary["Cell"].isin(kept) & (summary["InIPL"] >= MIN_CONTACTS)][["Cell", "Group"]]
    parts.append(bins.merge(enough, on=["Cell", "Group"]))
    rows = pd.concat(parts, ignore_index=True)[["Cell", "Group", "Bin", "Share"]].dropna()
    rows["Class"] = rows["Cell"].map(cells["Class"])
    grouped = rows.groupby(["Class", "Group", "Bin"])["Share"]
    return pd.DataFrame({"Cells": grouped.size(), "Mean": grouped.mean().round(4),
                         "Q25": grouped.quantile(0.25).round(4), "Q75": grouped.quantile(0.75).round(4)}).reset_index()


def class_summary(summary: pd.DataFrame, cells: pd.DataFrame, classes: pd.DataFrame) -> pd.DataFrame:
    """Per class and group: the qualifying cells' median centroid, shift and overlap with cable, and the overlap of
    the class's mean output and input profiles."""
    kept = summary[summary["Cell"].isin(cells.index[cells["IPLCable_um"] >= MIN_IPL_CABLE_UM])
                   & (summary["InIPL"] >= MIN_CONTACTS)]
    grouped = kept.groupby(["Class", "Group"])
    table = pd.DataFrame({"Cells": grouped.size(), "Centroid": grouped["Centroid"].median(),
                          "Shift": grouped["Shift"].median(),
                          "OverlapWithCable": grouped["OverlapWithCable"].median()}).round(3)
    cable = cells[cells["IPLCable_um"] >= MIN_IPL_CABLE_UM].groupby("Class")["Centroid"].agg(["size", "median"])
    for name, (size, centroid) in cable.iterrows():
        table.loc[(name, "Cable"), ["Cells", "Centroid"]] = [size, round(centroid, 3)]
    mean = classes.pivot_table(index="Bin", columns=["Class", "Group"], values="Mean").fillna(0.0)
    for name in table.index.get_level_values("Class").unique():
        if (name, "Output") in mean and (name, "Input") in mean:
            table.loc[(name, "Output"), "OutputInputOverlap"] = overlap(mean[(name, "Output")], mean[(name, "Input")])
    return table.sort_index()
# [/classes]


def draw(classes: pd.DataFrame, path: Path) -> None:
    """One panel per class: IPL depth down the page (INL at the top), the cable profile as a grey area and each
    contact group's profile as a line with its own colour, marker and dash."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    style = {"Output": ("#D55E00", "-", "o"), "Input": ("#0072B2", "--", "s"), "Gap junction": ("#009E73", ":", "^")}
    names = list(dict.fromkeys(classes["Class"]))
    fig, axes = plt.subplots(1, len(names), figsize=(3.6 * len(names) + 1.6, 7.0), sharey=True, squeeze=False)
    for ax, name in zip(axes[0], names):
        rows = classes[classes["Class"] == name]
        cable = rows[rows["Group"] == "Cable"]
        centre = cable["Bin"] + STRATUM_BIN / 2
        ax.fill_betweenx(centre, 0, cable["Mean"], color="#bbbbbb", alpha=0.6, linewidth=0,
                         label=f"cable ({int(cable['Cells'].max())} cells)")
        for group, (colour, dash, marker) in style.items():
            part = rows[rows["Group"] == group]
            if part.empty:
                continue
            ax.plot(part["Mean"], part["Bin"] + STRATUM_BIN / 2, color=colour, linestyle=dash, marker=marker,
                    markersize=4, linewidth=2.2, label=f"{group.lower()}s ({int(part['Cells'].max())} cells)")
        ax.set_title(name, fontsize=13)
        ax.set_xlabel("share per bin")
        ax.spines[["top", "right"]].set_visible(False)
        for border in (0, 1):
            ax.axhline(border, color="#555555", linewidth=0.8, linestyle="--")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), fontsize=11, frameon=False)
    axes[0][0].set_ylim(1.05, -0.05)
    axes[0][0].set_ylabel("IPL depth (0 = INL border, 1 = GCL border)")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--label", action="append", required=True, help="cell class label, e.g. CBb6; repeat for more")
    parser.add_argument("--figure", action="store_true", help="also draw the class profiles (needs matplotlib)")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    groups = {label: class_cells(label).index.tolist() for label in args.label}
    for label, cells in groups.items():
        if not cells:
            parser.error(f"no cell is labelled {label!r}; labels must match exactly, including case and spaces")
    ipl = load_ipl()
    cable, cells, bins, summary = run(groups, ipl)
    classes = class_profiles(cable, cells, bins, summary)
    name = "rc1_" + "_".join(label_stem(label) for label in args.label) + "_synapse_strata"
    args.out.mkdir(parents=True, exist_ok=True)
    bins.to_csv(args.out / f"{name}.csv", index=False)
    summary.to_csv(args.out / f"{name}_cells.csv", index=False)
    classes.to_csv(args.out / f"{name}_classes.csv", index=False)
    with pd.option_context("display.width", 200, "display.max_columns", 20, "display.max_rows", 400):
        print(f"\nPer class (median over cells with {MIN_IPL_CABLE_UM:g} um of IPL cable and, for a contact group, "
              f"{MIN_CONTACTS} contacts of it in the IPL; depth 0 = INL border, 1 = GCL border):")
        print(class_summary(summary, cells, classes).to_string())
    print(f"wrote {name}.csv, {name}_cells.csv and {name}_classes.csv in {args.out}")
    if args.figure:
        draw(classes, args.out / f"{name}.png")
        print(f"wrote {args.out / (name + '.png')}")


if __name__ == "__main__":
    main()
