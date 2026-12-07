"""Animated partner summary of one RC1 cell for the intro movie's Analysis chapter.

Counts the cell's synapses and gap junctions per partner cell class from the cell's structure links (the same
``synapse_links`` as the tutorial script ``analyze_cell_network.py``, which reads RC1's public OData service), then
draws them as frames, top to bottom: inputs above the cell, gap junction partners beside it, outputs below; one
group per partner class appears in turn, its cell and link counts growing. Meaning is carried by words (each group
says "95 ribbon in") and line style (solid ribbon, dashed conventional, dotted gap junction), never by colour alone;
colours are the tutorial's. Text is at least 27 px tall in the 960 px frame, so about 12 px in a 420 px wide player.

Usage (needs ``requests``, ``pandas`` and ``matplotlib``, like analyze_cell_network.py, and
``compare_cell_class.py`` in the same folder)::

    python media/scripts/intro_analysis_animation.py --cell 410 --out <frames folder>

Writes ``frame_000001.png`` ... (960 x 540, 24 fps), ``groups.json`` (the counts drawn) and the downloaded
``rc1_cell<ID>_links.csv`` / ``_children.csv`` into ``--out``. ``--links <csv>`` reuses a links CSV instead of
downloading. ``media/scripts/intro_movie.py`` reads the frames.
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from analyze_cell_network import EDGE_STYLE, LINK_TYPES, OTHER, synapse_links  # noqa: E402
from compare_cell_class import doubtful  # noqa: E402

WIDTH, HEIGHT, DPI = 960, 540, 100
FPS = 24
BACKGROUND = "#080a0e"  # the landing page's dark hero background
FOREGROUND = "#ffffff"
MUTED = "#b8bcc4"
#: Frames: the cell fades in, then each group, then a hold on the whole picture.
INTRO_FRAMES, GROUP_FRAMES, LINE_FRAMES, HOLD_FRAMES = 12, 30, 10, 60
#: Axes are 16 x 9 units, so positions read like the frame.
CENTRE = (8.0, 4.9)
#: Verdana draws capital I with bars, so "AII" does not read as "All"; DejaVu Sans is the fallback.
plt.rcParams["font.family"] = ["Verdana", "DejaVu Sans"]
#: A link type is listed under a group only when it is at least this share of the group's links (drops 1-link noise).
MIN_SHARE = 0.05
#: Font sizes in points at 100 dpi: 20 pt is 28 px in the 960 px frame, 12 px in a 420 px wide player.
NAME_PT, TEXT_PT, CELL_PT = 22, 20, 26
#: Height of one name line in axes units (a unit is 60 px).
NAME_LINE = 0.62


@dataclass
class Group:
    """One partner class: where its text and line are drawn, which link type the line shows, and its counts."""

    name: str
    text: tuple[float, float]  # top centre of the group's text block
    line: tuple[tuple[float, float], tuple[float, float]]  # from, to (the arrow head is at "to")
    line_type: str  # key of EDGE_STYLE
    partners: list[int] = field(default_factory=list)
    counts: dict[str, int] = field(default_factory=dict)  # "<link type> <in|out|both>" -> links


def partner_group(label: str) -> str | None:
    """The group a partner class label belongs to (RC1 labels: RodBC, GAC Aii, CBb5, CBa1, AC, yAC Ai, ...).

    A doubtful label (``GAC Aii?``) joins no group: it is left out like a cell with no label.
    """
    if doubtful(label):
        return None
    if label.startswith("RodBC"):
        return "Rod bipolar"
    if "Aii" in label:
        return "AII amacrine"
    if label.startswith("CBb"):
        return "ON cone\nbipolar"
    if label.startswith("CBa"):
        return "OFF cone bipolar"
    if "AC" in label:
        return "Other amacrine"
    return None  # unclassified and rare classes are left out of the picture and counted in groups.json


def make_groups(links: pd.DataFrame) -> tuple[list[Group], dict[str, int]]:
    """Groups in drawing order with their partners and counts, and the links left out (by class label)."""
    groups = [
        # Top to bottom: inputs above the cell, gap junction partners beside it, outputs below.
        Group("Rod bipolar", (3.9, 8.85), ((4.7, 6.95), (7.2, 5.65)), "ribbon synapse"),
        Group("Other amacrine", (12.1, 8.85), ((11.3, 6.95), (8.8, 5.65)), "conventional synapse"),
        Group("AII amacrine", (2.4, 5.6), ((5.0, 4.9), (7.0, 4.9)), "gap junction"),
        Group("ON cone\nbipolar", (13.6, 6.1), ((11.0, 4.9), (9.0, 4.9)), "gap junction"),
        Group("OFF cone bipolar", (8.0, 2.5), ((8.0, 3.85), (8.0, 2.6)), "conventional synapse"),
    ]
    by_name = {g.name: g for g in groups}
    left_out: dict[str, int] = {}
    synapses = links[links["LinkType"] != OTHER]
    for (label, cell, link_type, direction), n in (
        synapses.groupby(["PartnerCellLabel", "PartnerCellID", "LinkType", "Direction"]).size().items()
    ):
        name = partner_group(label)
        if name is None:
            left_out[label or "(no class)"] = left_out.get(label or "(no class)", 0) + int(n)
            continue
        g = by_name[name]
        if cell not in g.partners:
            g.partners.append(int(cell))
        key = f"{link_type} {direction}"
        g.counts[key] = g.counts.get(key, 0) + int(n)
    return groups, left_out


def count_lines(g: Group, fraction: float) -> list[str]:
    """The group's count lines in words, the largest first, scaled by ``fraction`` while it grows."""
    words = {"in": "in", "out": "out", "both": ""}
    out = []
    total = sum(g.counts.values()) or 1
    for key, n in [kv for kv in sorted(g.counts.items(), key=lambda kv: -kv[1]) if kv[1] / total >= MIN_SHARE][:2]:
        link_type, direction = key.rsplit(" ", 1)
        shown = round(n * fraction)
        if link_type == "gap junction":
            out.append(f"{shown} gap junction{'s' if shown != 1 else ''}")
        else:  # "95 ribbon in": short enough for 12 px text on a phone; the caption says these are synapses
            out.append(f"{shown} {link_type.removesuffix(' synapse')} {words[direction]}".strip())
    return out


def draw_frame(groups: list[Group], cell_label: str, shown: int, progress: float, centre_alpha: float,
               path: Path) -> None:
    """One frame: groups before ``shown`` complete, group ``shown`` at ``progress`` (0-1), the rest hidden."""
    fig = plt.figure(figsize=(WIDTH / DPI, HEIGHT / DPI), dpi=DPI, facecolor=BACKGROUND)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")
    ax.set_facecolor(BACKGROUND)
    total = sum(sum(g.counts.values()) for g in groups) or 1
    for i, g in enumerate(groups):
        if i > shown:
            break
        frac = 1.0 if i < shown else progress
        style = EDGE_STYLE[g.line_type]
        line_frac = min(1.0, frac * GROUP_FRAMES / LINE_FRAMES)
        # Width grows with the group's share of all the cell's links.
        width = 2 + 12 * math.sqrt(sum(g.counts.values()) / total)
        (x0, y0), (x1, y1) = g.line
        end = (x0 + (x1 - x0) * line_frac, y0 + (y1 - y0) * line_frac)
        ax.annotate("", xy=end, xytext=(x0, y0), arrowprops={
            "arrowstyle": "-|>" if style["arrows"] else "-", "color": style["color"], "lw": width,
            "linestyle": style["style"], "mutation_scale": 30, "shrinkA": 0, "shrinkB": 0})
        ax.text(g.text[0], g.text[1], g.name, ha="center", va="top", fontsize=NAME_PT, fontweight="bold",
                color=FOREGROUND, linespacing=1.0)
        lines = [f"{round(len(g.partners) * frac)} cells"] + count_lines(g, frac)
        below_name = g.text[1] - NAME_LINE * (g.name.count("\n") + 1)
        ax.text(g.text[0], below_name, "\n".join(lines), ha="center", va="top", fontsize=TEXT_PT, color=MUTED,
                linespacing=1.1)
    ax.add_patch(plt.Circle(CENTRE, 0.95, facecolor="#2a2f38", edgecolor=FOREGROUND, lw=3, alpha=centre_alpha))
    ax.text(CENTRE[0], CENTRE[1], cell_label, ha="center", va="center", fontsize=CELL_PT, fontweight="bold",
            color=FOREGROUND, alpha=centre_alpha)
    fig.savefig(path, dpi=DPI, facecolor=BACKGROUND)
    plt.close(fig)


def main() -> None:
    """Count, then draw every frame."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--cell", type=int, default=410)
    p.add_argument("--label", default="AII\n410", help="text in the cell's circle")
    p.add_argument("--out", type=Path, required=True, help="folder for the frames")
    p.add_argument("--links", type=Path, default=None, help="reuse this rc1_cell<ID>_links.csv (no download)")
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for old in args.out.glob("frame_*.png"):
        old.unlink()

    if args.links:
        links = pd.read_csv(args.links)
        links = links[links["PartnerCellID"].notna() & (links["PartnerCellID"] != args.cell)].copy()
        pre = links["ChildType"].where(links["ChildType"] != "Postsynapse", links["PartnerChildType"])
        links["LinkType"] = pre.map(LINK_TYPES).fillna(OTHER)
        links["Direction"] = links["Direction"].replace({"bidirectional": "both"})
        links["PartnerCellID"] = links["PartnerCellID"].astype(int)
        links["PartnerCellLabel"] = links["PartnerCellLabel"].fillna("").str.strip()
    else:
        links = synapse_links(args.cell, args.out)
    groups, left_out = make_groups(links)
    (args.out / "groups.json").write_text(json.dumps({
        "cell": args.cell,
        "groups": [{"name": g.name, "partners": len(g.partners), "counts": g.counts} for g in groups],
        "left_out_by_label": left_out,
    }, indent=2) + "\n", encoding="utf-8")

    n = 0

    def frame(shown: int, progress: float, alpha: float) -> None:
        nonlocal n
        n += 1
        draw_frame(groups, args.label, shown, progress, alpha, args.out / f"frame_{n:06d}.png")

    for k in range(INTRO_FRAMES):
        frame(-1, 0.0, (k + 1) / INTRO_FRAMES)
    for i in range(len(groups)):
        for k in range(GROUP_FRAMES):
            frame(i, (k + 1) / GROUP_FRAMES, 1.0)
    for _ in range(HOLD_FRAMES):
        frame(len(groups), 0.0, 1.0)
    print(f"{n} frames, {n / FPS:.1f} s, in {args.out}")


if __name__ == "__main__":
    main()
