"""Score how well two tiles of a Nornir section match where the translated mosaic puts them, and at offsets you give.

Used by the how-to "Fix a section's tile placement with manual offsets". It reads one section's
``Translated_Prune_Max0.5.mosaic`` and the two tiles' images at downsample 4 (the level Translate registers at), and
prints the normalized cross-correlation (NCC) of their overlap: first at the offset the mosaic holds, then at each
candidate offset. An offset is tile B's position minus tile A's, ``Y X`` in full-resolution pixels, the order the
manual offsets file uses. Near 1 means the texture continues across the overlap; near 0 means it does not.

Run it in the build appliance (it needs NumPy and Pillow, which the Nornir image has)::

    python3 tile_overlap_ncc.py <volume> <section> <A> <B> [Y X ...]

Options:

* ``--filter``: the filter whose tiles to read (default ``Quantized``; ``Leveled`` for sections built with
  ``TEMBuildLegacy``).
* ``--channel``: the channel (default ``TEM``).

It only reads the volume.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
from PIL import Image

#: The downsample level Translate registers tiles at (``Mosaic -RegistrationDownsample 4``).
LEVEL = 4


def layout_positions(mosaic: Path) -> dict[int, tuple[float, float]]:
    """Return each tile's (Y, X) position in full-resolution pixels from a translated ``.mosaic`` file."""
    text = mosaic.read_text()
    found = re.findall(r"(\d+)\.png\s+\S+ vp 3 \S+ (\S+) (\S+)", text)
    return {int(name): (float(y), float(x)) for name, x, y in found}


def overlap_ncc(tile_a: np.ndarray, tile_b: np.ndarray, y: float, x: float) -> float:
    """NCC of the pixels two tiles share when B sits at (y, x) full-resolution pixels from A."""
    dy, dx = round(y / LEVEL), round(x / LEVEL)
    height, width = tile_a.shape
    y0, y1 = max(0, dy), min(height, dy + height)
    x0, x1 = max(0, dx), min(width, dx + width)
    if y1 <= y0 or x1 <= x0:
        return float("nan")
    part_a = tile_a[y0:y1, x0:x1]
    part_b = tile_b[y0 - dy:y1 - dy, x0 - dx:x1 - dx]
    both = (part_a > 0) & (part_b > 0)
    if both.sum() < 100:
        return float("nan")
    u = part_a[both] - part_a[both].mean()
    v = part_b[both] - part_b[both].mean()
    return float((u * v).sum() / np.sqrt((u * u).sum() * (v * v).sum()))


def main() -> None:
    """Print the NCC at the layout's offset and at each candidate offset."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("volume", type=Path)
    parser.add_argument("section", type=int)
    parser.add_argument("A", type=int)
    parser.add_argument("B", type=int)
    parser.add_argument("offsets", nargs="*", type=float, help="candidate offsets: Y X [Y X ...]")
    parser.add_argument("--filter", default="Quantized")
    parser.add_argument("--channel", default="TEM")
    args = parser.parse_args()
    if len(args.offsets) % 2:
        parser.error("give each candidate offset as two numbers, Y X")

    channel = args.volume / args.channel / f"{args.section:04d}" / args.channel
    tiles = channel / args.filter / "TilePyramid" / f"{LEVEL:03d}"
    tile_a = np.asarray(Image.open(tiles / f"{args.A:03d}.png"), dtype=np.float64)
    tile_b = np.asarray(Image.open(tiles / f"{args.B:03d}.png"), dtype=np.float64)
    layout = layout_positions(channel / "Translated_Prune_Max0.5.mosaic")

    y = layout[args.B][0] - layout[args.A][0]
    x = layout[args.B][1] - layout[args.A][1]
    print(f"layout    Y={y:8.1f} X={x:8.1f} NCC={overlap_ncc(tile_a, tile_b, y, x):.2f}")
    for y, x in zip(args.offsets[0::2], args.offsets[1::2]):
        print(f"candidate Y={y:8.1f} X={x:8.1f} NCC={overlap_ncc(tile_a, tile_b, y, x):.2f}")


if __name__ == "__main__":
    main()
