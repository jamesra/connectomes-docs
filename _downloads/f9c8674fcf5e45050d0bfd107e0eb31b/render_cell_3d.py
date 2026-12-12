"""Draw one cell's skeleton in 3D at true scale, from a volume's public Morphology export, as a PNG.

The Morphology export (``/Export/Morphology/tlp``) gives every location of the cell as a node at its position in
volume space, in nanometres, and every location link as an edge. This script draws each link as a line, in
micrometres, with the three axes at the same scale, so the cell's depth is not stretched or squashed. Lines are
coloured by depth (section) as well as placed by it, so the colour repeats what the axes show.

Two views, top to bottom: an oblique 3D view, and a side view (x against depth) that shows how the cell's
processes stratify through the sections.

Positions are as the export gives them: registered, not corrected, on RC1 today (see the page "Corrected
positions in exports").

Usage::

    python render_cell_3d.py --cell 180 --out .

Writes ``<volume>_cell<ID>_3d.png``. Needs ``matplotlib`` (``pip install matplotlib``). Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import re
import urllib.request
from pathlib import Path

SERVICE = "https://websvc.codepharm.net"
TIMEOUT_SECONDS = 120


def download_morphology(cell: int, volume: str = "RC1") -> str:
    """Return the Morphology export of one structure as TLP text."""
    url = f"{SERVICE}/{volume}/Export/Morphology/tlp?ids={cell}"
    with urllib.request.urlopen(url, timeout=TIMEOUT_SECONDS) as response:
        return response.read().decode("utf-8")


def node_values(text: str, name: str) -> dict[int, str]:
    """Return {location ID: value text} for one node property of a TLP file."""
    start = text.index(f'"{name}"')
    end = text.find("(property", start)
    block = text[start:end if end > 0 else None]
    return {int(k): v for k, v in re.findall(r'\(node (\d+) "([^"]*)"\)', block)}


def read_morphology(text: str) -> tuple[dict[int, tuple[float, float, float]], list[tuple[int, int]], str]:
    """Return (location ID -> (x, y, z) in um, links as location ID pairs, the cell's subgraph name)."""
    xyz = {k: tuple(float(c) / 1000 for c in v.strip("()").split(","))
           for k, v in node_values(text, "viewLayout").items()}
    edges = [(int(a), int(b)) for a, b in re.findall(r"^\(edge \d+ (\d+) (\d+)\)", text, re.M)]
    name = re.search(r'^\(cluster \d+ "[^"#]*#([^"]*)"', text, re.M)  # "180 #CBb6": the label
    return xyz, edges, name.group(1) if name else ""


def draw(xyz: dict[int, tuple[float, float, float]], edges: list[tuple[int, int]], title: str, png: Path) -> None:
    """Draw the links in an oblique 3D view and a side view, all axes at one scale, and save a PNG."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Line3DCollection

    segments = [(xyz[a], xyz[b]) for a, b in edges if a in xyz and b in xyz]
    depth = [(p[2] + q[2]) / 2 for p, q in segments]
    lo = [min(p[i] for p in xyz.values()) for i in range(3)]
    hi = [max(p[i] for p in xyz.values()) for i in range(3)]
    span = [max(h - l, 1.0) for l, h in zip(lo, hi)]

    plt.rcParams.update({"font.size": 13})
    fig = plt.figure(figsize=(7.5, 8), dpi=150)
    # (title, elevation, azimuth, axes rectangle in figure fractions), top to bottom
    views = [("Oblique view", 22, -58, [0.0, 0.43, 0.86, 0.47]),
             ("Side view: x against depth", 0, -90, [0.0, 0.0, 0.86, 0.42])]
    for row, (label, elev, azim, rect) in enumerate(views):
        ax = fig.add_axes(rect, projection="3d")
        lines = Line3DCollection(segments, cmap="viridis", linewidths=0.9)
        lines.set_array(depth)
        lines.set_clim(lo[2], hi[2])
        ax.add_collection3d(lines)
        ax.set_xlim(lo[0], hi[0])
        ax.set_ylim(lo[1], hi[1])
        ax.set_zlim(lo[2], hi[2])
        ax.set_box_aspect(span)  # one micrometre is the same length on every axis
        ax.view_init(elev=elev, azim=azim)
        ax.set_xlabel("x (µm)", labelpad=8)
        ax.set_ylabel("y (µm)", labelpad=8)
        ax.set_zlabel("depth z (µm)", labelpad=4)
        if elev == 0:
            ax.set_yticks([])
            ax.set_ylabel("")
            ax.set_xlabel("x (µm)", labelpad=16)
        ax.set_title(label, pad=2)
        if row == 0:
            bar = fig.colorbar(lines, cax=fig.add_axes([0.87, 0.52, 0.025, 0.3]))
            bar.set_label("depth (µm)")
    fig.suptitle(title, y=0.985)
    fig.savefig(png)
    plt.close(fig)


def main() -> None:
    """Download the cell's Morphology export and draw it."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--cell", type=int, required=True, help="structure ID of the cell, e.g. 180")
    parser.add_argument("--volume", default="RC1", help="volume name in the service URL (default RC1)")
    parser.add_argument("--out", type=Path, default=Path("."), help="folder for the PNG (default: here)")
    args = parser.parse_args()

    xyz, edges, name = read_morphology(download_morphology(args.cell, args.volume))
    if not xyz:
        raise SystemExit(f"structure {args.cell} has no locations in the Morphology export")
    zs = [p[2] for p in xyz.values()]
    print(f"cell {args.cell} ({name}): {len(xyz)} locations, {len(edges)} links, "
          f"depth {min(zs):.2f} to {max(zs):.2f} um")
    args.out.mkdir(parents=True, exist_ok=True)
    png = args.out / f"{args.volume.lower()}_cell{args.cell}_3d.png"
    draw(xyz, edges, f"{args.volume} cell {args.cell} ({name}), Morphology export, registered positions", png)
    print(f"wrote {png}")


if __name__ == "__main__":
    main()
