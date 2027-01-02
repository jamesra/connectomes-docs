"""Write one RC1 cell's partners as a small JSON file for the partner explorer, and a still PNG of the same summary.

The explorer (``source/_static/interactive/cell-network.js``) on the tutorial "Analyse cell 180's connections in
Python" reads the JSON. The PNG is its still-image fallback (no JavaScript, and the image's alt text).

Reads RC1's public, read-only OData service (no account):

* the cell's structure links, through ``synapse_links`` in ``analyze_cell_network.py`` (same folder), which uses
  ``export_cell`` in ``export_rc1_example.py``: ``Structures(<ID>)/Children`` with their links, then the linked
  structures and their parent cells;
* one annotation point per partner: ``Locations?$filter=ParentID in (...)`` on the partner's side of one contact.

Partners are grouped by class label as in the intro movie (``intro_analysis_animation.partner_group``; a doubtful
label such as ``GAC Aii?`` joins no class group: it is under "Other or no class" with the unlabelled partners). Contacts
that are not synapses or gap junctions (adherens, touch, unknown) are left out of the explorer and the still, but
counted in ``other_contacts``. The JSON's ``alt`` is a text summary built from the data (``alt_text``, every count
computed); the script prints it so you can paste it into the page as the still's text version. The manifest keeps no
alt text: the page is its one source. The page's own alt text carries no counts.

Usage::

    python media/scripts/cell_network_json.py --cell 410 --work <scratch folder> \\
        --json source/_static/interactive/rc1_cell410_network.json --png <media folder>/rc1_cell410_partners.png

Needs ``requests``, ``pandas``, ``networkx`` and ``matplotlib``, like analyze_cell_network.py.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import requests  # noqa: E402

from analyze_cell_network import OTHER, synapse_links  # noqa: E402
from export_rc1_example import CHUNK_SIZE, ODATA_URL, TIMEOUT_SECONDS, get_by_ids  # noqa: E402
from intro_analysis_animation import partner_group  # noqa: E402

#: Contact types in the order the explorer lists them: key, link type, direction, line style, words for one link.
#: Direction is the cell's view: "in" means the partner is presynaptic, "out" that the cell is.
TYPES = [
    ("ribbon-in", "ribbon synapse", "in", "solid", "ribbon synapse onto {cell}"),
    ("ribbon-out", "ribbon synapse", "out", "solid", "ribbon synapse from {cell}"),
    ("conventional-in", "conventional synapse", "in", "dashed", "conventional synapse onto {cell}"),
    ("conventional-out", "conventional synapse", "out", "dashed", "conventional synapse from {cell}"),
    ("conventional-both", "conventional synapse", "both", "dashed", "conventional synapse, no direction recorded"),
    ("bc-conventional-in", "BC conventional synapse", "in", "dashdot", "BC conventional synapse onto {cell}"),
    ("bc-conventional-out", "BC conventional synapse", "out", "dashdot", "BC conventional synapse from {cell}"),
    ("gap-junction", "gap junction", "both", "dotted", "gap junction"),
]
#: Line colours (the tutorial figure's); the style and the words carry the meaning, colour only helps.
COLOURS = {"ribbon synapse": "#257de0", "conventional synapse": "#d95f1e", "BC conventional synapse": "#8a5cc7",
           "gap junction": "#00a888"}

#: Partner groups and where each sits around the cell, top to bottom: inputs above, gap junction partners beside,
#: outputs and the rest below.
GROUPS = [
    ("rod-bipolar", "Rod bipolar", "top-left"),
    ("other-amacrine", "Other amacrine", "top-right"),
    ("aii-amacrine", "AII amacrine", "middle-left"),
    ("on-cone-bipolar", "ON cone bipolar", "middle-right"),
    ("off-cone-bipolar", "OFF cone bipolar", "bottom-left"),
    ("other", "Other or no class", "bottom-right"),
]
GROUP_KEY = {"Rod bipolar": "rod-bipolar", "AII amacrine": "aii-amacrine", "ON cone bipolar": "on-cone-bipolar",
             "OFF cone bipolar": "off-cone-bipolar", "Other amacrine": "other-amacrine"}


def type_key(link_type: str, direction: str) -> str:
    """The TYPES key for a link type and direction."""
    for key, name, d, *_ in TYPES:
        if name == link_type and d == direction:
            return key
    raise KeyError(f"{link_type} {direction}")


def partner_locations(child_ids: list[int]) -> dict[int, dict[str, float]]:
    """One annotation point per structure: the one with the lowest location ID, in volume coordinates."""
    with requests.Session() as session:
        session.headers["Accept"] = "application/json"
        rows = []
        for start in range(0, len(child_ids), CHUNK_SIZE):
            chunk = ",".join(str(i) for i in sorted(child_ids)[start:start + CHUNK_SIZE])
            response = session.get(f"{ODATA_URL}/Locations", timeout=TIMEOUT_SECONDS, params={
                "$filter": f"ParentID in ({chunk})", "$select": "ID,ParentID,VolumeX,VolumeY,Z"})
            response.raise_for_status()
            body = response.json()
            rows.extend(body["value"])
            assert "@odata.nextLink" not in body, "Locations page was truncated; use smaller chunks"
    best: dict[int, dict[str, float]] = {}
    for row in sorted(rows, key=lambda r: r["ID"]):
        best.setdefault(row["ParentID"], {"id": row["ID"], "x": round(row["VolumeX"]), "y": round(row["VolumeY"]),
                                          "z": row["Z"]})
    return best


def build(cell_id: int, cell_label: str, work: Path) -> dict:
    """The explorer's data for one cell."""
    links = synapse_links(cell_id, work)
    cell_label = cell_label or str(pd.read_csv(work / f"rc1_cell{cell_id}_children.csv")["CellLabel"].iloc[0])
    # Contacts the explorer leaves out, by the type the annotators recorded (Adherens, Touch, ...), for the alt text.
    other = links[links["LinkType"] == OTHER]
    other_types = other["ChildType"].where(other["ChildType"] != "Postsynapse", other["PartnerChildType"])
    other_contacts = {str(k): int(n) for k, n in other_types.fillna("Unknown").value_counts().items()}
    links = links[links["LinkType"] != OTHER].copy()
    links["Type"] = [type_key(t, d) for t, d in zip(links["LinkType"], links["Direction"], strict=True)]
    order = {key: i for i, (key, *_) in enumerate(TYPES)}
    links["Order"] = links["Type"].map(order)
    # The point to visit: the partner's own half of its most common contact type, lowest structure ID.
    counts = links.groupby(["PartnerCellID", "Type"]).size().rename("n").reset_index()
    links = links.merge(counts, on=["PartnerCellID", "Type"])
    visit = (links.sort_values(["PartnerCellID", "n", "Order", "PartnerChildID"], ascending=[True, False, True, True])
             .drop_duplicates("PartnerCellID").set_index("PartnerCellID")["PartnerChildID"].astype(int))
    locations = partner_locations(list(visit.values))

    partners = []
    for partner, rows in links.groupby("PartnerCellID"):
        label = rows["PartnerCellLabel"].iloc[0]
        group = partner_group(label)
        contacts = {key: int(n) for key, n in rows.groupby("Type").size().items()}
        partners.append({
            "id": int(partner),
            "label": label,
            "group": GROUP_KEY.get((group or "").replace("\n", " "), "other"),
            "contacts": dict(sorted(contacts.items(), key=lambda kv: order[kv[0]])),
            "location": locations.get(int(visit[partner])),
        })
    partners.sort(key=lambda p: (-sum(p["contacts"].values()), p["id"]))
    used = {k for p in partners for k in p["contacts"]}
    cell = f"cell {cell_id}"
    data = {
        "volume": "RC1",
        "cell": {"id": cell_id, "label": cell_label},
        "date": datetime.date.today().isoformat(),
        "source": f"{ODATA_URL}/ Structures({cell_id})/Children with SourceOfLinks/TargetOfLinks, Structures, "
                  "Locations (media/scripts/cell_network_json.py)",
        "types": [{"key": k, "name": name, "direction": d, "style": style, "colour": COLOURS[name],
                   "words": words.format(cell=cell)} for k, name, d, style, words in TYPES if k in used],
        "groups": [{"key": k, "name": name, "slot": slot} for k, name, slot in GROUPS],
        "partners": partners,
        "other_contacts": other_contacts,
    }
    data["alt"] = alt_text(data)
    return data


#: Where each partner group's slot sits in the still, in words.
SLOT_WORDS = {"top": "Above", "middle": "Beside it", "bottom": "Below"}
#: How each line style looks, in words.
STYLE_WORDS = {"solid": "solid", "dashed": "dashed", "dashdot": "dash-dot", "dotted": "dotted"}


def plural_words(words: str, n: int) -> str:
    """'ribbon synapse onto cell 410' with n in front, the noun made plural when n is not 1."""
    if n != 1:
        for noun in ("synapse", "junction"):
            if noun in words:
                words = words.replace(noun, noun + "s", 1)
                break
    return f"{n} {words}"


def group_cells(name: str, n: int) -> str:
    """'12 rod bipolar cells', '8 AII amacrine cells', '23 cells of other or no class'."""
    cells = "cell" if n == 1 else "cells"
    if name.startswith("Other or no"):
        return f"{n} {cells} of {name[0].lower() + name[1:]}"
    first, _, rest = name.partition(" ")
    first = first if first.isupper() else first.lower()  # keep AII, ON, OFF
    return f"{n} {first} {rest} {cells}".replace("  ", " ")


def alt_text(data: dict) -> str:
    """The still's alt text and the explorer's summary, from the data: every count is computed, none typed by hand.

    Lists each group's cells and contacts, the line style of each contact type, and the contacts the figure leaves
    out (adherens, touch, unknown, ...), so the text accounts for every link of the cell.
    """
    cell, types = data["cell"], {t["key"]: t for t in data["types"]}
    name = "AII amacrine" if partner_group(cell["label"]) == "AII amacrine" else cell["label"]
    parts = [f"Cell {cell['id']} ({name}) in the middle, its partner cells grouped by class around it."]
    groups = summary(data)
    for row in ("top", "middle", "bottom"):
        items = []
        for g in groups.values():
            if not g["cells"] or not g["slot"].startswith(row):
                continue
            keys = sorted(g["links"], key=lambda k: (-g["links"][k], k))
            contacts = ", ".join(plural_words(types[k]["words"], g["links"][k]) for k in keys)
            items.append(f"{group_cells(g['name'], g['cells'])} ({contacts})")
        if items:
            parts.append(f"{SLOT_WORDS[row]}: " + "; ".join(items) + ".")
    styles: dict[str, str] = {}
    for t in data["types"]:
        styles.setdefault(t["name"], f"{STYLE_WORDS[t['style']]} lines"
                          + (" without arrows" if t["direction"] == "both" else " with arrows"))
    parts.append("Lines: " + "; ".join(f"{n}, {s}" for n, s in styles.items()) + ".")
    other = data.get("other_contacts") or {}
    if other:
        total = sum(other.values())
        listed = ", ".join(f"{n} {' '.join(w if w.isupper() else w.lower() for w in k.split())}"
                           for k, n in sorted(other.items(), key=lambda kv: (-kv[1], kv[0])))
        parts.append(f"Not drawn: {total} other contact{'s' if total != 1 else ''} that are not synapses ({listed}).")
    parts.append("A legend names each line style.")
    return " ".join(parts)


def summary(data: dict) -> dict[str, dict]:
    """Per group: partner count and links per contact type."""
    out = {g["key"]: {"name": g["name"], "slot": g["slot"], "cells": 0, "links": {}} for g in data["groups"]}
    for p in data["partners"]:
        g = out[p["group"]]
        g["cells"] += 1
        for k, n in p["contacts"].items():
            g["links"][k] = g["links"].get(k, 0) + n
    return out


def draw_png(data: dict, path: Path) -> None:
    """The still fallback: each group's partner and link counts in words, joined to the cell by one line per type."""
    plt.rcParams["font.family"] = ["Verdana", "DejaVu Sans"]  # Verdana's capital I has bars: "AII", not "All"
    types = {t["key"]: t for t in data["types"]}
    groups = summary(data)
    slots = {"top-left": (2.6, 10.0), "top-right": (9.4, 10.0), "middle-left": (1.7, 6.6),
             "middle-right": (10.3, 6.6), "bottom-left": (2.6, 3.9), "bottom-right": (9.4, 3.9)}
    centre, radius = (6.0, 6.0), 0.75
    fig = plt.figure(figsize=(8, 7), dpi=150, facecolor="white")
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10.5)
    ax.axis("off")
    styles = {"solid": "-", "dashed": (0, (5, 3)), "dashdot": (0, (6, 2, 1.5, 2)), "dotted": (0, (1, 2))}

    def arrow(start: tuple[float, float], end: tuple[float, float], t: dict) -> None:
        ax.annotate("", xy=end, xytext=start, arrowprops={
            "arrowstyle": "-" if t["direction"] == "both" else "-|>", "color": t["colour"], "lw": 2.2,
            "linestyle": styles[t["style"]], "mutation_scale": 16, "shrinkA": 0, "shrinkB": 0})

    for g in groups.values():
        if not g["cells"]:
            continue
        x, y = slots[g["slot"]]
        keys = sorted((k for k in types if k in g["links"]), key=lambda k: -g["links"][k])
        lines = [f"{g['cells']} cell{'s' if g['cells'] != 1 else ''}"]
        lines += [f"{g['links'][k]} {short_words(types[k])}" for k in keys]
        ax.text(x, y, g["name"], ha="center", va="top", fontsize=13, fontweight="bold", color="#111111")
        ax.text(x, y - 0.45, "\n".join(lines), ha="center", va="top", fontsize=11, color="#333333", linespacing=1.3)
        # Each line runs from the group's side nearest the cell to the cell's rim, one beside the other.
        if g["slot"].startswith("top"):
            anchor = (x + (0.6 if x < 6 else -0.6), y - 0.6 - 0.37 * len(lines))
        elif g["slot"].startswith("bottom"):
            anchor = (x + (0.6 if x < 6 else -0.6), y + 0.25)
        else:
            anchor = (x + (1.7 if x < 6 else -1.7), y - 0.5)
        dx, dy = centre[0] - anchor[0], centre[1] - anchor[1]
        length = (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / length, dy / length
        for i, k in enumerate(keys):
            off = (i - (len(keys) - 1) / 2) * 0.22  # sideways, perpendicular to the line
            px, py = -uy * off, ux * off
            start = (anchor[0] + px, anchor[1] + py)
            end = (centre[0] - ux * (radius + 0.08) + px, centre[1] - uy * (radius + 0.08) + py)
            t = types[k]
            arrow(*((end, start) if t["direction"] == "out" else (start, end)), t)
    ax.add_patch(plt.Circle(centre, radius, facecolor="#e8e8e8", edgecolor="black", lw=2))
    name = "AII" if partner_group(data["cell"]["label"]) == "AII amacrine" else data["cell"]["label"]
    ax.text(*centre, f"{name}\n{data['cell']['id']}", ha="center", va="center", fontsize=14, fontweight="bold")
    # Legend: one row per link type, its line style and how to read the arrow.
    seen: dict[str, dict] = {}
    for t in data["types"]:
        seen.setdefault(t["name"], t)
    for i, t in enumerate(seen.values()):
        yy = 1.6 - i * 0.4
        arrow((3.0, yy), (4.0, yy), t if t["direction"] == "both" else {**t, "direction": "in"})
        words = "no direction" if t["direction"] == "both" else "arrow points to the postsynaptic cell"
        ax.text(4.2, yy, f"{t['name']}: {words}", va="center", fontsize=10, color="#111111")
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


def short_words(t: dict) -> str:
    """'95 ribbon in' style words for the still image."""
    name = t["name"].removesuffix(" synapse")
    return name + "s" if t["direction"] == "both" else f"{name} {t['direction']}"


def main() -> None:
    """Download, write the JSON and draw the PNG."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--cell", type=int, default=410)
    p.add_argument("--work", type=Path, required=True, help="folder for the downloaded CSV files")
    p.add_argument("--json", type=Path, required=True)
    p.add_argument("--png", type=Path, required=True)
    args = p.parse_args()
    data = build(args.cell, "", args.work)
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8")
    args.png.parent.mkdir(parents=True, exist_ok=True)
    draw_png(data, args.png)
    for name, g in summary(data).items():
        print(f"{name}: {g['cells']} cells, {g['links']}")
    print(f"{len(data['partners'])} partners, {sum(sum(q['contacts'].values()) for q in data['partners'])} links")
    print(f"Text summary (for the page, not the manifest): {data['alt']}")
    for f in (args.json, args.png):
        print(f"Wrote {f} ({f.stat().st_size} bytes, sha256 {hashlib.sha256(f.read_bytes()).hexdigest()})")


if __name__ == "__main__":
    main()
