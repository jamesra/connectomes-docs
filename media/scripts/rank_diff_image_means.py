"""Rank the sections of a Nornir volume by how badly they match their neighbours, from the pair difference images.

Nornir writes ``diff_<mapped>-<control>_....png`` for every section pair it registers (``AssembleStosOverlays``):
``|control - warped mapped|``, dark where the two sections agree and bright where they differ. A torn, folded or
stained section differs from both of its neighbours, so every pair it is in has a high mean, while an undamaged
section next to it still has one good pair. This script reads those images and prints:

1. every pair, highest mean first, with its mean as a multiple of the median of all pairs in the group;
2. every section in order, with the ratio of each pair it is in, marked ``all above`` when every one of its pairs is
   above the median. A section with only one pair (the ends of the series) is marked ``one pair``: it cannot be told
   apart from its neighbour. Two damaged sections in a row can match each other well, so read the list as a profile
   along the series, not only the marks.

The mean is the same number Nornir's ``SelectBestRegistrationChain`` compares (ImageMagick ``%[mean]`` of the
diff image, here divided by 65535).

Read-only: it opens the PNG files and the block's ``VolumeData.xml`` (to mark sections already marked damaged) and
writes nothing. Run it in the build appliance (it needs numpy and Pillow, which the Nornir image has):

    python3 rank_diff_image_means.py /path/to/volume
    python3 rank_diff_image_means.py /path/to/volume --group Grid32 --top 10
"""

from __future__ import annotations

import argparse
import re
import statistics
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

DIFF_NAME = re.compile(r"^diff_(\d+)-(\d+)_.*\.png$")


def image_mean(path: Path) -> float:
    """Mean pixel value as a fraction of full scale (0 = identical, 1 = white everywhere)."""
    with Image.open(path) as im:
        a = np.asarray(im)
    if a.ndim == 3:
        a = a[..., :3].mean(axis=2)
    full = np.iinfo(a.dtype).max if np.issubdtype(a.dtype, np.integer) else 1.0
    return float(a.mean()) / float(full)


def marked_damaged(block_folder: Path) -> set[int]:
    """Sections listed in the block's NonStosSectionNumbers (MarkSectionsDamaged), read without changing anything."""
    xml = block_folder / "VolumeData.xml"
    if not xml.exists():
        return set()
    node = ET.parse(xml).getroot().find("NonStosSectionNumbers")
    if node is None or not (node.text or "").strip():
        return set()
    return {int(x) for x in node.text.split(",") if x.strip()}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("volume", type=Path, help="the volume folder (the one holding VolumeData.xml)")
    p.add_argument("--block", default="TEM", help="block folder name (default TEM)")
    p.add_argument("--group", default="StosBrute64",
                   help="StosGroup folder whose diff_ images to read (default StosBrute64; Grid32 after refine)")
    p.add_argument("--top", type=int, default=0, help="print only the first N rows of each list (default all)")
    args = p.parse_args(argv)

    block = args.volume / args.block
    folder = block / args.group
    files = sorted(folder.glob("diff_*.png")) if folder.is_dir() else []
    if not files:
        print(f"No diff_*.png in {folder}: run TEMAlign through AssembleStosOverlays first.", file=sys.stderr)
        return 1

    # One value per section pair: a pair registered both ways (after a center change) is averaged.
    by_pair: dict[tuple[int, int], list[float]] = defaultdict(list)
    names: dict[tuple[int, int], str] = {}
    for f in files:
        m = DIFF_NAME.match(f.name)
        if not m:
            continue
        mapped, control = int(m.group(1)), int(m.group(2))
        key = (min(mapped, control), max(mapped, control))
        by_pair[key].append(image_mean(f))
        names.setdefault(key, f"{mapped}-{control}")

    pair_mean = {k: statistics.fmean(v) for k, v in by_pair.items()}
    median = statistics.median(pair_mean.values())
    if median <= 0:
        print("Every difference image is black; nothing to rank.", file=sys.stderr)
        return 1
    ratio = {k: v / median for k, v in pair_mean.items()}
    damaged = marked_damaged(block)
    top = args.top or None

    print(f"Pairs in {args.group}, highest mean first (median of {len(pair_mean)} pairs: {median:.4f})")
    print(f"{'mean':>7} {'x median':>8}  pair")
    for k in sorted(pair_mean, key=pair_mean.get, reverse=True)[:top]:
        print(f"{pair_mean[k]:7.4f} {ratio[k]:8.2f}  {names[k]}")

    pairs_of: dict[int, list[tuple[int, int]]] = defaultdict(list)
    for k in pair_mean:
        pairs_of[k[0]].append(k)
        pairs_of[k[1]].append(k)

    print()
    print("Sections in order, with each pair they are in (x median); 'all above' = every pair above the median")
    for s in sorted(pairs_of):
        ks = sorted(pairs_of[s], key=lambda k: k[1] if k[0] == s else k[0])
        detail = ", ".join(f"{names[k]} {ratio[k]:.2f}" for k in ks)
        notes = []
        if len(ks) == 1:
            notes.append("one pair")
        elif all(ratio[k] > 1.0 for k in ks):
            notes.append("all above")
        if s in damaged:
            notes.append("marked damaged")
        note = f"  [{'; '.join(notes)}]" if notes else ""
        print(f"{s:>7}  {detail}{note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
