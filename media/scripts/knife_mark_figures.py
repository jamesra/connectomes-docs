"""Figure for "Tell a knife mark or chatter from a membrane": a knife mark on RC1 section 104 and the same place on
sections 103 and 105.

``knife-mark.jpg``: four panels in the registered volume's orientation, as Viking shows them, two by two.

1. Section 103 at downsample 32 (about 28 micrometres across): neurites and cell bodies, no straight line.
2. Section 104, the same place and zoom: a pale straight band runs from top to bottom through the centre, across cell
   bodies and neurites alike, with a ragged white split along part of it; a yellow box marks panel 4.
3. Section 105, the same place and zoom: no pale band; a thin dark straight line (a crease) runs from the top edge to
   the right edge.
4. Section 104 at downsample 6, in the yellow box: the band is pale and flat, membranes fade inside it, and the split
   opens as white gaps along it.

The centre (``CENTRE``, volume pixels) was found by eye on whole-section overviews and probe renders on 2026-12-07.
Each panel is cut as in ``damaged_section_figures.py`` (volume-to-mosaic map fitted from the circles near the view
with outliers dropped, tiles from the public tile server, Viking's Auto contrast). Annotations are only read.

Usage (Nornir venv ``venv\\pyre314``: Pillow, numpy, scipy, matplotlib)::

    python media/scripts/knife_mark_figures.py --work <dir> --out <dir> [--static] [--manifest-snippet <json>]

``--static`` also copies the output to ``source/_static/figures/knife-mark/`` for a local build.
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
from damaged_section_figures import fit_section
from organelle_gallery import VIKINGXML, fetch
from small_structure_figures import MARK_RGB, level_for, render, small_bar, ticks
from structure_gallery import LABEL_PX, ROOT, boxed_text, save_jpeg, sha256

SCRIPT_REL = "media/scripts/knife_mark_figures.py"
GROUP = "knife-mark"
STATIC = ROOT / "source" / "_static" / "figures" / GROUP
DATA = "RC1 public tiles (crushed Tileset) and RC1 OData, read 2026-12-07"
#: Placeholder: the main session assigns the release at merge.
RELEASE_TAG = "media-2026-12-09t"
PANEL = 400
GAP = 8
SECTION = 104
#: Volume position of the knife mark's centre on section 104.
CENTRE = (96300.0, 52800.0)
WIDE_DS = 32.0
CLOSE_DS = 6.0
#: Circles within this many volume pixels fit each view's map (the wide views need a wide fit).
WIDE_FIT = 8000.0
CLOSE_FIT = 4000.0
ALT = ("Four electron micrographs of the same place in RC1, two by two. Top left, section 103, about 28 micrometres "
       "across: cell bodies and neurites, no straight line. Top right, section 104 at the same place: a pale, straight "
       "band runs from top to bottom through the centre, across cell bodies and neurites alike, with a ragged white "
       "split along part of it; a yellow box marks the close view. Bottom left, section 105 at the same place: no pale "
       "band; a thin dark straight line runs from the top edge to the right edge. Bottom right, section 104 zoomed in on the box, about "
       "5 micrometres across: inside the band the tissue is pale and flat, membranes fade, and white gaps open along "
       "it.")


def build(work: Path, out: Path, static: bool, snippet: Path | None) -> None:
    """Write the JPEG and its manifest entry."""
    xml_bytes = fetch(VIKINGXML, work / "SliceToVolume.VikingXML")
    volume = ET.fromstring(xml_bytes)
    host = VIKINGXML.rsplit("/", 1)[0]
    out.mkdir(parents=True, exist_ok=True)
    tiles = work / "tiles"
    cx, cy = CENTRE
    views = [(SECTION - 1, WIDE_DS, WIDE_FIT, f"{SECTION - 1}"),
             (SECTION, WIDE_DS, WIDE_FIT, f"{SECTION}  knife mark"),
             (SECTION + 1, WIDE_DS, WIDE_FIT, f"{SECTION + 1}"),
             (SECTION, CLOSE_DS, CLOSE_FIT, f"{SECTION}  close")]
    grid = Image.new("RGB", (PANEL * 2 + GAP, PANEL * 2 + GAP), (255, 255, 255))
    urls: list[str] = []
    notes = []
    for i, (z, ds, r, label) in enumerate(views):
        fit = fit_section(z, cx, cy, r)
        note = (f"panel {i + 1}: section {z}, volume X {cx:.1f} Y {cy:.1f}, downsample {ds}, map from {fit.n} circles, "
                f"residual median {fit.median:.1f} px max {fit.worst:.1f} px")
        print(note)
        notes.append(note)
        panel = render(level_for(volume, host, z, ds), fit, cx, cy, ds, PANEL, 1.0, tiles, urls)
        d = ImageDraw.Draw(panel)
        if i == 1:
            h = PANEL * CLOSE_DS / WIDE_DS / 2
            c = PANEL / 2
            d.rectangle((c - h, c - h, c + h, c + h), outline=MARK_RGB, width=3)
        elif i == 3:
            ticks(d, PANEL, gap=60, length=26)
        boxed_text(d, (12, 10), label, LABEL_PX - 8)
        small_bar(d, PANEL, ds, 5000 if ds >= 16 else 1000)
        grid.paste(panel, ((i % 2) * (PANEL + GAP), (i // 2) * (PANEL + GAP)))
    path = out / "knife-mark.jpg"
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
    p.add_argument("--static", action="store_true", help="also copy to source/_static/figures/knife-mark")
    p.add_argument("--manifest-snippet", type=Path, default=None)
    args = p.parse_args()
    build(args.work, args.out, args.static, args.manifest_snippet)


if __name__ == "__main__":
    main()
