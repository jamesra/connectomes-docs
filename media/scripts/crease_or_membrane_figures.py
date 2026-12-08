"""Figure for "Tell a fold's crease from a membrane": a crease on RC1 section 253 and the same place on 254.

``crease.jpg``: three panels in the registered volume's orientation, as Viking shows them.

1. Section 253 at downsample 8 (about 7 micrometres across): the edge of the large fold at the lower left, and the
   narrow crease that leaves it and runs straight across the neurites towards the right.
2. Section 253 at downsample 2 (about 1.7 micrometres across), at the yellow box of panel 1: the two dark edges of
   the crease run straight through several processes and their mitochondria; the membranes curve round each process.
3. Section 254 at downsample 2, the same place: the same processes, whole, with no crease.

The fold's centre (``FOLD_MOSAIC``, the same point as ``damaged_section_figures.py``) is mapped to volume coordinates
by an inverse fit from the circles near it; the views are offset from it (``OVERVIEW``, ``CLOSE``, volume pixels),
found by eye on probe renders on 2026-12-07. Each panel is cut as in ``damaged_section_figures.py`` (volume-to-mosaic
map fitted from the circles near the view with outliers dropped, tiles from the public tile server, Viking's Auto
contrast). Annotations are only read.

Usage (Nornir venv ``venv\\pyre314``: Pillow, numpy, scipy, matplotlib)::

    python media/scripts/crease_or_membrane_figures.py --work <dir> --out <dir> [--static] [--manifest-snippet <json>]

``--static`` also copies the output to ``source/_static/figures/crease-or-membrane/`` for a local build.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from damaged_section_figures import fit_section, mosaic_to_volume
from organelle_gallery import VIKINGXML, fetch
from small_structure_figures import MARK_RGB, level_for, render, small_bar, ticks
from structure_gallery import LABEL_PX, ROOT, boxed_text, save_jpeg, sha256

SCRIPT_REL = "media/scripts/crease_or_membrane_figures.py"
GROUP = "crease-or-membrane"
STATIC = ROOT / "source" / "_static" / "figures" / GROUP
DATA = "RC1 public tiles (crushed Tileset) and RC1 OData, read 2026-12-07"
#: Placeholder: the main session assigns the release at merge.
RELEASE_TAG = "media-2026-12-09s"
PANEL = 400
GAP = 8
FOLD_SECTION = 253
FOLD_MOSAIC = (76500.0, 40000.0)
#: Offsets from the fold's centre, in volume pixels, and each view's downsample.
OVERVIEW = (1600.0, 600.0, 8.0)
CLOSE = (1280.0, 620.0, 2.0)
ALT = ("Three electron micrographs from RC1. Left, section 253 zoomed out, about 7 micrometres across: a black fold "
       "covers the lower left corner, and from its edge a narrow dark band with straight edges runs to the right, "
       "straight across several neurites; a yellow box marks the middle panel. Middle, section 253 zoomed in on the "
       "box: two dark, slightly blurred lines run straight from left to right through several processes and the "
       "mitochondria inside them, while the thin sharp membranes curve round each process. Right, section 254 at the "
       "same place and zoom: the same processes and mitochondria, whole, with only curved membranes and no straight "
       "band.")


def build(work: Path, out: Path, static: bool, snippet: Path | None) -> None:
    """Write the JPEG and its manifest entry."""
    xml_bytes = fetch(VIKINGXML, work / "SliceToVolume.VikingXML")
    volume = ET.fromstring(xml_bytes)
    host = VIKINGXML.rsplit("/", 1)[0]
    out.mkdir(parents=True, exist_ok=True)
    tiles = work / "tiles"
    fx, fy, n, med = mosaic_to_volume(FOLD_SECTION, *FOLD_MOSAIC)
    notes = [f"fold centre at section {FOLD_SECTION} mosaic X {FOLD_MOSAIC[0]:.0f} Y {FOLD_MOSAIC[1]:.0f} (volume "
             f"X {fx:.1f} Y {fy:.1f}, inverse fit from {n} circles, residual median {med:.1f} px)"]
    print(notes[0])
    views = [(FOLD_SECTION, OVERVIEW, f"{FOLD_SECTION}"), (FOLD_SECTION, CLOSE, f"{FOLD_SECTION}  crease"),
             (FOLD_SECTION + 1, CLOSE, f"{FOLD_SECTION + 1}")]
    grid = Image.new("RGB", (PANEL * 3 + GAP * 2, PANEL), (255, 255, 255))
    urls: list[str] = []
    for i, (z, (dx, dy, ds), label) in enumerate(views):
        cx, cy = fx + dx, fy + dy
        fit = fit_section(z, cx, cy)
        note = (f"panel {i + 1}: section {z}, volume X {cx:.1f} Y {cy:.1f}, downsample {ds}, map from {fit.n} circles, "
                f"residual median {fit.median:.1f} px max {fit.worst:.1f} px")
        print(note)
        notes.append(note)
        panel = render(level_for(volume, host, z, ds), fit, cx, cy, ds, PANEL, 1.0, tiles, urls)
        d = ImageDraw.Draw(panel)
        if i == 0:
            # The close views' area, drawn on the overview.
            ox, oy, ods = CLOSE
            bx = PANEL / 2 + (ox - dx) / ds
            by = PANEL / 2 + (oy - dy) / ds
            h = PANEL * ods / ds / 2
            d.rectangle((bx - h, by - h, bx + h, by + h), outline=MARK_RGB, width=3)
        else:
            ticks(d, PANEL, gap=46, length=26)
        boxed_text(d, (12, 10), label, LABEL_PX - 8)
        small_bar(d, PANEL, ds, 2000 if ds >= 8 else 500)
        grid.paste(panel, (i * (PANEL + GAP), 0))
    path = out / "crease.jpg"
    save_jpeg(grid, path)
    script = Path(__file__).resolve()
    helpers = [HERE / "damaged_section_figures.py", HERE / "small_structure_figures.py", HERE / "organelle_gallery.py",
               HERE / "structure_gallery.py"]
    inputs = [{"path": str(p), "sha256": sha256(p)} for p in [script, *helpers]]
    inputs.append({"path": VIKINGXML, "sha256": hashlib.sha256(xml_bytes).hexdigest()})
    inputs += [{"path": u, "sha256": sha256(tiles / u.split("//", 1)[1])} for u in urls]
    entry = {
        "script": SCRIPT_REL,
        "inputs": inputs,
        "output_sha256": sha256(path),
        "data": f"{DATA}; {'; '.join(notes)}",
        "alt": ALT,
        "release_tag": RELEASE_TAG,
    }
    print(f"{path} {path.stat().st_size} bytes")
    if static:
        STATIC.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, STATIC / path.name)
    if snippet:
        snippet.write_text(json.dumps({f"{GROUP}/{path.name}": entry}, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    """CLI entry point."""
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--work", type=Path, required=True, help="cache for the VikingXML and tiles")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--static", action="store_true", help="also copy to source/_static/figures/crease-or-membrane")
    p.add_argument("--manifest-snippet", type=Path, default=None)
    args = p.parse_args()
    build(args.work, args.out, args.static, args.manifest_snippet)


if __name__ == "__main__":
    main()
