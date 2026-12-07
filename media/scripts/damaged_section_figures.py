"""Figures for "Recognise damaged and missing sections while tracing": a fold, a tear and dirt in RC1, each on its
damaged section between the good sections above and below, drawn in the registered volume's orientation as Viking
shows them.

- ``fold.jpg``: section 253, with 252 and 254. A fold several micrometres wide crosses the whole section; inside it
  two or more layers of the section lie on top of each other, so it is darker than any membrane. The view shows its
  edge and a thin crease beside it.
- ``tear.jpg``: section 257, with 256 and 258. A tear crosses the whole section; the gap holds no tissue, so the beam
  passes freely and the gap is white.
- ``dirt.jpg``: section 261, with 259 and 262 (RC1 has no section 260). Black specks of stain precipitate or dirt and
  a grey haze over the membranes. Gap Junction 92521's notes call this section "blown" (it could not be re-imaged).

Each damage was found on a downsample-128 overview of its section; its centre (``mosaic``) is in the damaged
section's own mosaic and is mapped to volume coordinates by an inverse fit from the circles near it. Each panel is cut
as in ``small_structure_figures.py`` (volume-to-mosaic map fitted by least squares from the circles near the view,
tiles from the public tile server, Viking's Auto contrast), except that the fit here drops circles whose residual is
far above the rest and fits again. Fit residuals are printed and stored in the manifest's ``data``. The tear's
centre lies near the left end of the tear: nearer the middle of section 257, section 258's circles fitted no single
affine map (median residual over 100 px on 2026-12-06), so the panels would not have shown the same place.

Annotations are only read.

Usage (Nornir venv ``venv\\pyre314``: Pillow, numpy, scipy, matplotlib)::

    python media/scripts/damaged_section_figures.py --work <dir> --out <dir> [--static] [--manifest-snippet <json>]

``--work`` keeps the downloaded tiles and VikingXML between runs. ``--static`` also copies the outputs to
``source/_static/figures/damaged-sections/``, where ``scripts/fetch_media.py`` puts them, for a local build.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from organelle_gallery import VIKINGXML, fetch
from small_structure_figures import Fit, level_for, odata, render, small_bar, ticks
from structure_gallery import LABEL_PX, ROOT, boxed_text, save_jpeg, sha256

SCRIPT_REL = "media/scripts/damaged_section_figures.py"
GROUP = "damaged-sections"
STATIC = ROOT / "source" / "_static" / "figures" / GROUP
DATA = "RC1 public tiles (crushed Tileset) and RC1 OData, read 2026-12-06"
RELEASE_TAG = "media-2026-12-07w"
PANEL = 400
GAP = 8
DS = 8.0
#: Volume (or mosaic) pixels round the centre whose circles fit a section's map.
FIT_RADIUS = 3000


@dataclass(frozen=True)
class Damage:
    key: str
    label: str
    section: int
    sections: list[int]
    mosaic: tuple[float, float]
    alt: str


DAMAGES = [
    Damage("fold", "fold", 253, [252, 253, 254], (76500.0, 40000.0),
           "Three electron micrographs of the same place on RC1 sections 252, 253 and 254, side by side, yellow ticks "
           "pointing at the centre. On 253, labelled fold, a black area with straight edges covers the lower left of "
           "the view, with fainter overlapping layers inside it, and a thin dark crease runs from it to the right "
           "edge; neurites show in the rest of the view. On 252 and 254 the same place shows neurites and their "
           "membranes, with no black area."),
    Damage("tear", "tear", 257, [256, 257, 258], (30000.0, 52500.0),
           "Three electron micrographs of the same place on RC1 sections 256, 257 and 258, side by side, yellow ticks "
           "pointing at the centre. On 257, labelled tear, a white band with ragged edges runs from top to bottom "
           "through the centre: there is no tissue in it. On 256 and 258 the same place shows neurites with no gap."),
    Damage("dirt", "dirt", 261, [259, 261, 262], (0.0, 0.0),
           "Three electron micrographs of the same place on RC1 sections 259, 261 and 262, side by side, yellow ticks "
           "pointing at the centre. On 261, labelled dirt, the tissue is hazy and low in contrast, membranes are "
           "blurred, and black specks of different sizes lie over it. On 259 and 262 the same neurites show with "
           "sharp membranes and no specks."),
]
#: The dirt view is centred on Gap Junction 92521's location on section 261 (its notes call the section "blown").
DIRT_STRUCTURE = 92521


def robust_lstsq(src: np.ndarray, dst: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Affine least squares src -> dst that drops points far off the fit and fits again; returns a, residuals, kept."""
    keep = np.ones(len(src), bool)
    for _ in range(4):
        a, *_ = np.linalg.lstsq(src[keep], dst[keep], rcond=None)
        res = np.linalg.norm(src @ a - dst, axis=1)
        limit = max(3.0 * float(np.median(res[keep])), 20.0)
        new = res <= limit
        if new.sum() < 4 or (new == keep).all():
            break
        keep = new
    return a, res, keep


def circles(z: int, xcol: str, ycol: str, x: float, y: float) -> list[dict]:
    """Circles on section z within FIT_RADIUS of (x, y) in the given columns (read only)."""
    r = FIT_RADIUS
    # OData answers 400 to long decimals, so the bounds are whole pixels.
    flt = (f"TypeCode eq 1 and Z eq {z} and {xcol} gt {x - r:.0f} and {xcol} lt {x + r:.0f} "
           f"and {ycol} gt {y - r:.0f} and {ycol} lt {y + r:.0f}")
    rows = odata("$filter=" + urllib.parse.quote(flt) + "&$select=ID,X,Y,VolumeX,VolumeY&$top=500")
    if len(rows) < 4:
        raise SystemExit(f"section {z}: only {len(rows)} circles near ({x:.0f}, {y:.0f}); cannot fit its map")
    return rows


def fit_section(z: int, vx: float, vy: float) -> Fit:
    """Volume-to-mosaic map of section z near volume (vx, vy), outliers dropped."""
    rows = circles(z, "VolumeX", "VolumeY", vx, vy)
    v = np.array([[q["VolumeX"], q["VolumeY"], 1.0] for q in rows])
    m = np.array([[q["X"], q["Y"]] for q in rows])
    a, res, keep = robust_lstsq(v, m)
    return Fit(a, int(keep.sum()), float(np.median(res[keep])), float(res[keep].max()))


def mosaic_to_volume(z: int, mx: float, my: float) -> tuple[float, float, int, float]:
    """Volume position of mosaic point (mx, my) on section z, from the circles near it, outliers dropped."""
    rows = circles(z, "X", "Y", mx, my)
    m = np.array([[q["X"], q["Y"], 1.0] for q in rows])
    v = np.array([[q["VolumeX"], q["VolumeY"]] for q in rows])
    a, res, keep = robust_lstsq(m, v)
    vx, vy = np.array([mx, my, 1.0]) @ a
    return float(vx), float(vy), int(keep.sum()), float(np.median(res[keep]))


def build(work: Path, out: Path, static: bool, snippet: Path | None) -> None:
    """Write the JPEGs and the manifest entries."""
    xml_bytes = fetch(VIKINGXML, work / "SliceToVolume.VikingXML")
    volume = ET.fromstring(xml_bytes)
    host = VIKINGXML.rsplit("/", 1)[0]
    present = {int(s.get("Number", "-1")) for s in volume.iter("Section")}
    out.mkdir(parents=True, exist_ok=True)
    tiles = work / "tiles"
    script = Path(__file__).resolve()
    helpers = [HERE / "small_structure_figures.py", HERE / "organelle_gallery.py", HERE / "structure_gallery.py"]
    entries: dict[str, dict] = {}

    for dmg in DAMAGES:
        absent = [z for z in dmg.sections if z not in present]
        if absent:
            raise SystemExit(f"{dmg.key}: sections {absent} are not in {VIKINGXML}")
        if dmg.key == "dirt":
            loc = odata("$filter=" + urllib.parse.quote(f"ParentID eq {DIRT_STRUCTURE} and Z eq {dmg.section}")
                        + "&$select=ID,VolumeX,VolumeY")
            if not loc:
                raise SystemExit(f"structure {DIRT_STRUCTURE} has no location on section {dmg.section} any more")
            cx, cy = float(loc[0]["VolumeX"]), float(loc[0]["VolumeY"])
            where = f"centred on Gap Junction {DIRT_STRUCTURE}'s location {loc[0]['ID']} (volume X {cx:.1f} Y {cy:.1f})"
        else:
            cx, cy, n, med = mosaic_to_volume(dmg.section, *dmg.mosaic)
            where = (f"centre at section {dmg.section} mosaic X {dmg.mosaic[0]:.0f} Y {dmg.mosaic[1]:.0f} (volume X "
                     f"{cx:.1f} Y {cy:.1f}, inverse fit from {n} circles, residual median {med:.1f} px)")
        print(f"{dmg.key}: {where}")
        grid = Image.new("RGB", (PANEL * len(dmg.sections) + GAP * (len(dmg.sections) - 1), PANEL), (255, 255, 255))
        urls: list[str] = []
        notes = []
        for i, z in enumerate(dmg.sections):
            fit = fit_section(z, cx, cy)
            print(f"  section {z}: {fit.n} circles, residual median {fit.median:.1f} px, largest {fit.worst:.1f} px")
            notes.append(f"section {z} map from {fit.n} circles, residual median {fit.median:.1f} px "
                         f"max {fit.worst:.1f} px")
            panel = render(level_for(volume, host, z, DS), fit, cx, cy, DS, PANEL, 1.0, tiles, urls)
            d = ImageDraw.Draw(panel)
            ticks(d, PANEL, gap=46, length=26)
            boxed_text(d, (12, 10), f"{z}" + (f"  {dmg.label}" if z == dmg.section else ""), LABEL_PX - 8)
            if i == 0:
                small_bar(d, PANEL, DS, 1000)
            grid.paste(panel, (i * (PANEL + GAP), 0))
        path = out / f"{dmg.key}.jpg"
        save_jpeg(grid, path)
        inputs = [{"path": str(p), "sha256": sha256(p)} for p in [script, *helpers]]
        inputs.append({"path": VIKINGXML, "sha256": hashlib.sha256(xml_bytes).hexdigest()})
        inputs += [{"path": u, "sha256": sha256(tiles / u.split("//", 1)[1])} for u in urls]
        entries[f"{GROUP}/{path.name}"] = {
            "script": SCRIPT_REL,
            "inputs": inputs,
            "output_sha256": sha256(path),
            "data": (f"{DATA}; {dmg.label.capitalize()} on section {dmg.section}, {where}; sections "
                     f"{', '.join(map(str, dmg.sections))}, view downsample {DS}; {'; '.join(notes)}"),
            "alt": dmg.alt,
            "release_tag": RELEASE_TAG,
        }
        print(f"{path} {path.stat().st_size} bytes")
        if static:
            STATIC.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, STATIC / path.name)
    if snippet:
        snippet.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    """CLI entry point."""
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--work", type=Path, required=True, help="cache for the VikingXML and tiles")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--static", action="store_true", help="also copy to source/_static/figures/damaged-sections")
    p.add_argument("--manifest-snippet", type=Path, default=None)
    args = p.parse_args()
    build(args.work, args.out, args.static, args.manifest_snippet)


if __name__ == "__main__":
    main()
