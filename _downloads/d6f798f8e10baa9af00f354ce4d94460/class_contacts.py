"""Where two RC1 cell classes contact each other in the inner plexiform layer (IPL): the depth of every linked contact.

Reads Viking's public, read-only OData service for RC1; no account is needed. A contact between the two classes is
a **link** between a child structure of a cell of the first class (``--label``) and a child structure of a cell of
the second (``--partner``), found as ``partner_classes.py`` finds them. Unlinked contacts have no known partner and
are not counted. For each linked contact the script

* takes the position of each half (the mean of its locations) and the distance between the two halves
  (``Separation_um``): the halves of one synapse or gap junction lie a fraction of a micrometre apart, so a large
  separation is a link worth checking in Viking (``SUSPECT_UM``);
* gives the contact the IPL depth of the point midway between the halves (``ipl_depth.py``);
* groups the contacts by direction and type: the first class's outputs onto the second, its inputs from it, and
  links with no direction (gap junctions);
* draws, for each group, the depth profile of the contacts with the partner beside the profile of **every** contact
  of the same type on the first class, linked or not (the background), so you can see whether the partner takes a
  part of the class's stratum or all of it.

Usage::

    python class_contacts.py --label "GAC Aii" --partner CBb6 --out . --figure

writes ``rc1_<label>_<partner>_contacts.csv`` (one row per linked contact), ``rc1_<...>_contact_depths.csv`` (one
row per group and depth bin) and with ``--figure`` ``rc1_<...>_contact_depths.png``. Needs ``requests``, ``numpy``
and ``pandas`` (``matplotlib`` too for ``--figure``) and ``partner_classes.py``, ``stratification.py``,
``synapse_density.py``, ``cell_skeleton.py``, ``compare_cell_class.py`` and ``ipl_depth.py`` in the same folder.
Python 3.10 or later.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from compare_cell_class import CONTACTS, chunks, class_cells, get_all, label_stem
from ipl_depth import IPL, load_ipl
from partner_classes import partner_links
from stratification import STRATUM_BIN, _bins, _weighted_quantile, overlap

#: The two halves of a contact further apart than this (µm) are flagged: one half may sit on the wrong cell or
#: section. The halves of a synapse drawn on the same section lie well under 1 µm apart.
SUSPECT_UM = 2.0
#: Contact types whose link has no direction; every other link runs from the presynaptic half to the postsynaptic.
UNDIRECTED = "both"


def _positions(ids: set[int]) -> pd.DataFrame:
    """Mean VolumeX, VolumeY and Z of each structure's locations, by structure ID."""
    columns = ["ParentID", "VolumeX", "VolumeY", "Z"]
    rows = []
    for chunk in chunks(ids):
        rows += get_all("Locations", {"$filter": f"ParentID in ({chunk})", "$select": ",".join(columns)})
    return pd.DataFrame(rows, columns=columns).groupby("ParentID").mean()


def _group(label: str, partner: str, direction: str, contact: str, partner_contact: str) -> str:
    """A name for one direction and contact type, by the presynaptic half where there is one (ASCII arrows, so any
    terminal can print it)."""
    if direction == "out":
        return f"{label} -> {partner} ({contact})"
    if direction == "in":
        return f"{partner} -> {label} ({partner_contact})"
    return f"{label} <-> {partner} ({contact})"


# [contacts]
def class_contacts(label: str, partner: str, ipl: IPL) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(one row per linked contact between the classes, every child of the first class with its IPL depth).

    Only synapses and gap junctions count (``CONTACTS``; not adherens junctions or touches). A link between two
    cells of the same class (``label == partner``) appears from both ends; it is kept once. Links whose two ends are
    on one cell are left out.
    """
    links, children = partner_links(label)
    pair = links[(links["PartnerLabel"] == partner) & ~links["SameCell"] & links["Contact"].isin(CONTACTS)].copy()
    if label == partner:
        key = pair.apply(lambda r: frozenset((r["Child"], r["PartnerChild"])), axis=1)
        pair = pair[~key.duplicated()]
    pair["Group"] = [_group(label, partner, *row) for row in
                     pair[["Direction", "Contact", "PartnerContact"]].itertuples(index=False)]
    where = _positions(set(pair["Child"]) | set(pair["PartnerChild"]) | set(children.index))
    ours = where.reindex(pair["Child"]).to_numpy()
    theirs = where.reindex(pair["PartnerChild"]).to_numpy()
    sx, sy, sz = ipl.scale
    pair["Separation_um"] = np.round(np.linalg.norm((ours - theirs) * [sx, sy, sz], axis=1) / 1000, 2)
    mid = pd.DataFrame((ours + theirs) / 2, columns=["VolumeX", "VolumeY", "Z"], index=pair.index)
    pair = pair.join(ipl.depth(mid)[["VolumeX", "VolumeY", "Z", "IPLDepth", "NearestMarker_um"]])
    pair["Suspect"] = pair["Separation_um"] > SUSPECT_UM
    background = children.join(where).dropna(subset=["VolumeX"])
    background = background.join(ipl.depth(background[["VolumeX", "VolumeY", "Z"]])[["IPLDepth"]])
    return pair.reset_index(drop=True), background
# [/contacts]


# [profiles]
def depth_profiles(pair: pd.DataFrame, background: pd.DataFrame) -> pd.DataFrame:
    """Per group and depth bin: contacts with the partner, their share of the group's contacts in the IPL, the cells
    of each class behind them, and the share of every contact of the same type on the first class (``Background``).
    """
    edges = _bins()
    rows = []
    for group, part in pair.groupby("Group", sort=False):
        depth = part["IPLDepth"].to_numpy()
        inside = (depth >= 0) & (depth <= 1)
        count, _ = np.histogram(depth, bins=edges)
        same_type = background[background["Contact"] == part["Contact"].iloc[0]]["IPLDepth"].to_numpy()
        all_count, _ = np.histogram(same_type, bins=edges)
        all_inside = ((same_type >= 0) & (same_type <= 1)).sum()
        which = np.digitize(depth, edges) - 1
        for i, low in enumerate(edges[:-1]):
            in_bin = part[which == i]
            ipl_bin = 0 <= low < 1
            rows.append({"Group": group, "Bin": low, "Contacts": int(count[i]),
                         "Share": round(count[i] / inside.sum(), 4) if ipl_bin and inside.sum() else np.nan,
                         "ClassCells": in_bin["Cell"].nunique(), "PartnerCells": in_bin["PartnerCell"].nunique(),
                         "Background": int(all_count[i]),
                         "BackgroundShare": round(all_count[i] / all_inside, 4) if ipl_bin and all_inside else np.nan})
    return pd.DataFrame(rows)


def group_summary(pair: pd.DataFrame, profiles: pd.DataFrame) -> pd.DataFrame:
    """Per group: the first class's own contact type, contacts, cells of each class, depths, the median of the per-cell median depths, and the overlap
    of the contact profile with the background profile."""
    rows = []
    for group, part in pair.groupby("Group", sort=False):
        d = part["IPLDepth"].to_numpy()
        inside = d[(d >= 0) & (d <= 1)]
        per_cell = part.groupby("Cell")["IPLDepth"].median()
        bins = profiles[profiles["Group"] == group].set_index("Bin")
        rows.append({"Group": group, "Contact": part["Contact"].iloc[0], "Contacts": len(part), "InIPL": len(inside),
                     "ClassCells": part["Cell"].nunique(), "PartnerCells": part["PartnerCell"].nunique(),
                     "Median": round(float(np.median(inside)), 3) if len(inside) else np.nan,
                     "P10": round(_weighted_quantile(inside, np.ones(len(inside)), 0.1), 3) if len(inside) else np.nan,
                     "P90": round(_weighted_quantile(inside, np.ones(len(inside)), 0.9), 3) if len(inside) else np.nan,
                     "CellMedian": round(float(per_cell.median()), 3),
                     "OverlapWithBackground": overlap(bins["Share"].dropna(), bins["BackgroundShare"].dropna())
                     if len(inside) else np.nan,
                     "Suspect": int(part["Suspect"].sum())})
    return pd.DataFrame(rows).set_index("Group")
# [/profiles]


def draw(profiles: pd.DataFrame, summary: pd.DataFrame, label: str, path: Path) -> None:
    """One panel per group: IPL depth down the page (INL at the top); the background as a grey area and the
    contacts with the partner as a line."""
    import matplotlib

    matplotlib.use("Agg")  # draw to a file; no window needed
    matplotlib.rcParams["font.size"] = 13  # body size or larger when the page is 768 px wide
    import matplotlib.pyplot as plt

    groups = list(summary.index)
    fig, axes = plt.subplots(1, len(groups), figsize=(3.9 * len(groups) + 1.4, 7.0), sharey=True, squeeze=False)
    for ax, group in zip(axes[0], groups):
        rows = profiles[(profiles["Group"] == group) & profiles["Share"].notna()]
        centre = rows["Bin"] + STRATUM_BIN / 2
        ax.fill_betweenx(centre, 0, rows["BackgroundShare"], color="#bbbbbb", alpha=0.7, linewidth=0,
                         label=f"every {label} {summary.at[group, 'Contact']}, linked or not")
        ax.plot(rows["Share"], centre, color="#0072B2", linewidth=2.5, marker="o", markersize=4,
                label=f"with the partner ({summary.at[group, 'InIPL']} contacts)")
        title, contact = group.rsplit(" (", 1)
        ax.set_title(f"{title}\n{contact.rstrip(')')}", fontsize=13)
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
    parser.add_argument("--label", required=True, help="first cell class label, e.g. 'GAC Aii'")
    parser.add_argument("--partner", required=True, help="second cell class label, e.g. CBb6")
    parser.add_argument("--figure", action="store_true", help="also draw the depth profiles (needs matplotlib)")
    parser.add_argument("--out", type=Path, default=Path("."), help="output folder (default: current folder)")
    args = parser.parse_args()
    for name in (args.label, args.partner):
        if class_cells(name).empty:
            parser.error(f"no cell is labelled {name!r}; labels must match exactly, including case and spaces")
    ipl = load_ipl()
    pair, background = class_contacts(args.label, args.partner, ipl)
    if pair.empty:
        parser.error(f"no linked contact between {args.label!r} and {args.partner!r} cells")
    profiles = depth_profiles(pair, background)
    summary = group_summary(pair, profiles)
    name = f"rc1_{label_stem(args.label)}_{label_stem(args.partner)}"
    args.out.mkdir(parents=True, exist_ok=True)
    pair.to_csv(args.out / f"{name}_contacts.csv", index=False)
    profiles.to_csv(args.out / f"{name}_contact_depths.csv", index=False)
    with pd.option_context("display.width", 220, "display.max_columns", 20):
        print(f"Linked contacts between {args.label} and {args.partner} cells "
              "(depth 0 = INL border, 1 = GCL border):")
        print(summary.to_string())
    suspects = pair[pair["Suspect"]]
    if len(suspects):
        print(f"\nHalves more than {SUSPECT_UM:g} um apart (check in Viking):")
        print(suspects[["Cell", "Child", "PartnerCell", "PartnerChild", "Group", "Separation_um"]].to_string(index=False))
    print(f"wrote {name}_contacts.csv and {name}_contact_depths.csv in {args.out}")
    if args.figure:
        draw(profiles, summary, args.label, args.out / f"{name}_contact_depths.png")
        print(f"wrote {args.out / (name + '_contact_depths.png')}")


if __name__ == "__main__":
    main()
