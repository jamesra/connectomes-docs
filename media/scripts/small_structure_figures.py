"""Figures for "Judge a small structure": one dense-core vesicle in RC1 seen zoomed out and in, at two contrasts, and on
six adjacent sections.

The subject is Dense Core Vesicle 164992 in AII amacrine cell 2610, circled on sections 238 to 240 (the same vesicle
as in ``organelle_gallery.py``). Unlike that gallery, these views are drawn in the registered volume's orientation, as
Viking shows them, so the six sections line up and the reader sees what stepping through the sections shows.

How a view is cut: RC1's public OData service gives, for every circle location, its mosaic X and Y (in the section's
own image) and its volume X and Y (a cache of the same point after registration). For each section the script reads
the circles within ``FIT_RADIUS`` volume pixels of the view centre and fits an affine map from volume to mosaic
coordinates by least squares (the fit's median and largest residual are printed and stored in the manifest's
``data``; on 2026-12-06 they were a few pixels). Each output pixel is mapped through that fit and sampled (bilinear)
from the section's crushed tiles on the public tile server, at the pyramid level nearest the view's zoom. A coarse level
stores codes of its own step and offset (the tile's ``nornir_crush`` chunk), so each tile is first converted to the
section's level-1 codes (``read_tile``), in which the contrast is defined. Contrast is
Viking's default for the section (``organelle_gallery.auto_window``: the Auto window and Auto gamma from the section's
``CodeHistogram``); the brighter view narrows the window as **Ctrl+Shift+Plus** does, two presses (Viking-Net4.8
``SectionViewerControl.CrushDisplayWindowFor``: white = black + (white - black) / CrushContrast, each press multiplies
CrushContrast by 2^0.25).

Outputs (JPEG, at most 300 KB each, ``structure_gallery.save_jpeg``):

- ``zoom-out.jpg``, ``zoom-in.jpg``: the vesicle's section at 4 and 0.4 mosaic pixels per screen pixel; the first
  outlines the area of the second.
- ``contrast-default.jpg``, ``contrast-brighter.jpg``: the zoomed-in view at the default contrast and two presses
  brighter.
- ``adjacent-sections.jpg``: sections 236 to 241 at the same place, three by two, the centre marked by four ticks.

Tile names come from each section's Tileset (FilePrefix differs between RC1 sections); a missing tile stops the script.
Annotations are only read.

Usage (Nornir venv ``venv\\pyre314``: nornir_imageregistration, Pillow, numpy, scipy, matplotlib)::

    python media/scripts/small_structure_figures.py --work <dir> --out <dir> [--static] [--manifest-snippet <json>]

``--work`` keeps the downloaded tiles and VikingXML between runs. ``--static`` also copies the outputs to
``source/_static/figures/small-structure/``, where ``scripts/fetch_media.py`` puts them, for a local build.
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import io
import json
import shutil
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from nornir_imageregistration.noise_crush import PNG_TEXT_KEY, CrushParams, convert_codes
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from organelle_gallery import HTTP_TIMEOUT_SECONDS, ODATA, VIKINGXML, auto_window, fetch, location
from structure_gallery import (
    LABEL_PX,
    NM_PER_PIXEL,
    ROOT,
    SIZE,
    boxed_text,
    font,
    save_jpeg,
    scale_bar,
    sha256,
)
from anim_common import neutral_path  # noqa: E402

SCRIPT_REL = "media/scripts/small_structure_figures.py"
GROUP = "small-structure"
STATIC = ROOT / "source" / "_static" / "figures" / GROUP
DATA = "RC1 public tiles (crushed Tileset) and RC1 OData, read 2026-12-06"
RELEASE_TAG = "media-2026-12-07t"
MARK_RGB = (255, 200, 0)

STRUCTURE_ID = 164992
#: The middle of the vesicle's three circles (section 239); every view is centred on its volume position.
CENTRE_LOCATION = 1414693
#: The vesicle's own section for the zoom and contrast views (location 1414692).
OWN_SECTION = 238
ADJACENT = [236, 237, 238, 239, 240, 241]
#: Volume pixels round the centre whose circles fit each section's volume-to-mosaic map.
FIT_RADIUS = 1500.0
ZOOM_OUT_DS = 4.0
ZOOM_IN_DS = 0.4
ADJACENT_DS = 0.5
#: Two presses of Ctrl+Shift+Plus: CrushContrast = 2^0.25 per press.
BRIGHTER = 2 ** 0.5
PANEL = 400


def odata(query: str) -> list[dict]:
    """Rows of an OData Locations query (read only)."""
    with urllib.request.urlopen(f"{ODATA}/Locations?{query}", timeout=HTTP_TIMEOUT_SECONDS) as response:
        return json.loads(response.read().decode("utf-8-sig"))["value"]


@dataclass(frozen=True)
class Fit:
    """Least-squares affine map from volume to mosaic pixels on one section, near the view."""

    a: np.ndarray  # 3 x 2: [vx, vy, 1] @ a = [x, y]
    n: int
    median: float
    worst: float

    def to_mosaic(self, vx: np.ndarray, vy: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        m = np.stack([vx, vy, np.ones_like(vx)], axis=-1) @ self.a
        return m[..., 0], m[..., 1]


def fit_section(z: int, vx: float, vy: float) -> Fit:
    """Fit the section's volume-to-mosaic map from the circles near (vx, vy)."""
    r = FIT_RADIUS
    # OData answers 400 to long decimals, so the bounds are whole pixels.
    flt = (f"TypeCode eq 1 and Z eq {z} and VolumeX gt {vx - r:.0f} and VolumeX lt {vx + r:.0f} "
           f"and VolumeY gt {vy - r:.0f} and VolumeY lt {vy + r:.0f}")
    rows = odata("$filter=" + urllib.parse.quote(flt) + "&$select=ID,X,Y,VolumeX,VolumeY&$top=500")
    if len(rows) < 4:
        raise SystemExit(f"section {z}: only {len(rows)} circles near the view; cannot fit its map")
    v = np.array([[q["VolumeX"], q["VolumeY"], 1.0] for q in rows])
    m = np.array([[q["X"], q["Y"]] for q in rows])
    a, *_ = np.linalg.lstsq(v, m, rcond=None)
    res = np.linalg.norm(v @ a - m, axis=1)
    return Fit(a, len(rows), float(np.median(res)), float(res.max()))


@dataclass(frozen=True)
class Level:
    """One pyramid level of a section's crushed Tileset."""

    url: str
    prefix: str
    postfix: str
    coord_format: str
    tile: int
    downsample: int
    histogram: list[int]
    #: The section's level-1 (step, offset), which the histogram and contrast window are in; None if not crushed.
    quanta: tuple[float, float] | None


def level_for(volume: ET.Element, host: str, z: int, ds: float) -> Level:
    """The section's Tileset level with the largest downsample not above ``ds`` (at least level 1)."""
    for section in volume.iter("Section"):
        if int(section.get("Number", "-1")) != z:
            continue
        ts = section.find("Tileset")
        if ts is None:
            break
        levels = sorted(ts.findall("Level"), key=lambda lv: int(lv.get("Downsample", "1")))
        chosen = levels[0]
        for lv in levels:
            if int(lv.get("Downsample", "1")) <= max(ds, 1.0):
                chosen = lv
        hist = [int(v) for v in ts.findtext("CodeHistogram", "").split()]
        step = ts.get("CrushStep")
        quanta = None if step is None else (float(step), float(ts.get("CrushOffset", "0")))
        return Level(f"{host}/{section.get('Path')}/{ts.get('path')}/{chosen.get('path')}",
                     ts.get("FilePrefix", ""), ts.get("FilePostfix", ".png"), ts.get("CoordFormat", "03d"),
                     int(ts.get("TileXDim", "512")), int(chosen.get("Downsample", "1")), hist, quanta)
    raise SystemExit(f"section {z} has no Tileset in {VIKINGXML}")


def read_tile(data: bytes, quanta: tuple[float, float] | None, url: str) -> np.ndarray:
    """A tile as float32 codes of the section's level-1 ``quanta``, so every level shows the same counts alike."""
    with Image.open(io.BytesIO(data)) as im:
        chunk = im.info.get(PNG_TEXT_KEY)
        codes = np.asarray(im.convert("L"), np.float32)
        unsupported = [key for key in im.info if key == "nornir_shade"]
    if chunk is None and quanta is None:
        return codes
    if chunk is None or quanta is None:
        raise SystemExit(f"{url}: the tile's {PNG_TEXT_KEY} chunk and the section's CrushStep must both be present")
    if unsupported or "gain" in json.loads(chunk):
        raise SystemExit(f"{url}: the tile carries a gain or shade correction, which this script does not apply")
    held = CrushParams.from_json(chunk)
    section = dataclasses.replace(held, step=quanta[0], offset=quanta[1])
    return np.asarray(convert_codes(codes, held, section), np.float32)


def render(lv: Level, fit: Fit, cx: float, cy: float, ds: float, size: int, contrast: float,
           cache: Path, urls: list[str]) -> Image.Image:
    """A size x size view in volume orientation centred on volume (cx, cy), ds volume pixels per output pixel."""
    offs = (np.arange(size) - size / 2 + 0.5) * ds
    vx, vy = np.meshgrid(cx + offs, cy + offs)
    mx, my = fit.to_mosaic(vx, vy)
    lx, ly = mx / lv.downsample, my / lv.downsample
    ix0, iy0 = int(np.floor(lx.min())) - 2, int(np.floor(ly.min())) - 2
    ix1, iy1 = int(np.ceil(lx.max())) + 2, int(np.ceil(ly.max())) + 2
    codes = np.zeros((iy1 - iy0, ix1 - ix0), np.float32)
    for ty in range(iy0 // lv.tile, (iy1 - 1) // lv.tile + 1):
        for tx in range(ix0 // lv.tile, (ix1 - 1) // lv.tile + 1):
            name = f"{lv.prefix}X{tx:{lv.coord_format}}_Y{ty:{lv.coord_format}}{lv.postfix}"
            url = f"{lv.url}/{name}"
            if url not in urls:
                urls.append(url)
            local = cache / lv.url.split("//", 1)[1] / name
            tile = read_tile(fetch(url, local), lv.quanta, url)
            ox, oy = tx * lv.tile, ty * lv.tile
            a0, a1 = max(iy0, oy), min(iy1, oy + tile.shape[0])
            b0, b1 = max(ix0, ox), min(ix1, ox + tile.shape[1])
            codes[a0 - iy0:a1 - iy0, b0 - ix0:b1 - ix0] = tile[a0 - oy:a1 - oy, b0 - ox:b1 - ox]
    # Pixel centres: tile pixel (i, j) covers [i, i+1); sample at the centre of each output pixel.
    sampled = map_coordinates(codes, [ly - iy0 - 0.5, lx - ix0 - 0.5], order=1, mode="nearest")
    black, white, gamma = auto_window(lv.histogram)
    white = black + (white - black) / contrast
    shown = np.clip((sampled - black) / (white - black), 0.0, 1.0) ** (1.0 / gamma)
    return Image.fromarray((shown * 255 + 0.5).astype(np.uint8)).convert("RGB")


def ticks(draw: ImageDraw.ImageDraw, size: int, gap: int, length: int, width: int = 3) -> None:
    """Four short marks pointing at the centre, leaving the centre itself clear."""
    c = size / 2
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        draw.line((c + dx * gap, c + dy * gap, c + dx * (gap + length), c + dy * (gap + length)),
                  fill=MARK_RGB, width=width)


def small_bar(draw: ImageDraw.ImageDraw, size: int, ds: float, nm: int) -> None:
    """A scale bar for a panel smaller than SIZE, bottom left."""
    length = round(nm / (NM_PER_PIXEL * ds))
    f = font(LABEL_PX - 12)
    x0, y1 = 16, size - 16
    label = f"{nm} nm"
    tw = draw.textlength(label, font=f)
    draw.rectangle((x0 - 8, y1 - 44, x0 + max(length, tw) + 8, y1 + 8), fill=(0, 0, 0))
    draw.rectangle((x0, y1 - 8, x0 + length, y1), fill=(255, 255, 255))
    draw.text((x0, y1 - 40), label, font=f, fill=(255, 255, 255))


def build(work: Path, out: Path, static: bool, snippet: Path | None) -> None:
    """Write the JPEGs and the manifest entries."""
    xml_bytes = fetch(VIKINGXML, work / "SliceToVolume.VikingXML")
    volume = ET.fromstring(xml_bytes)
    host = VIKINGXML.rsplit("/", 1)[0]
    out.mkdir(parents=True, exist_ok=True)
    tiles = work / "tiles"

    centre = location(CENTRE_LOCATION)
    if centre["ParentID"] != STRUCTURE_ID:
        raise SystemExit(f"location {CENTRE_LOCATION} is no longer on structure {STRUCTURE_ID}: {centre}")
    with urllib.request.urlopen(f"{ODATA}/Locations({CENTRE_LOCATION})?$select=VolumeX,VolumeY", timeout=HTTP_TIMEOUT_SECONDS) as rsp:
        vol = json.loads(rsp.read().decode("utf-8-sig"))
    cx, cy = float(vol["VolumeX"]), float(vol["VolumeY"])
    marked = sorted(int(q["Z"]) for q in odata("$filter=" + urllib.parse.quote(f"ParentID eq {STRUCTURE_ID}") + "&$select=Z"))

    fits = {z: fit_section(z, cx, cy) for z in ADJACENT}
    for z, f in fits.items():
        print(f"section {z}: {f.n} circles, residual median {f.median:.1f} px, largest {f.worst:.1f} px")

    images: dict[str, tuple[Image.Image, list[str], str, str]] = {}

    def fit_note(zs: list[int]) -> str:
        return "; ".join(f"section {z} map from {fits[z].n} circles, residual median {fits[z].median:.1f} px "
                         f"max {fits[z].worst:.1f} px" for z in zs)

    # Zoom pair.
    urls: list[str] = []
    lv = level_for(volume, host, OWN_SECTION, ZOOM_OUT_DS)
    zoom_out = render(lv, fits[OWN_SECTION], cx, cy, ZOOM_OUT_DS, SIZE, 1.0, tiles, urls)
    d = ImageDraw.Draw(zoom_out)
    half = SIZE * ZOOM_IN_DS / ZOOM_OUT_DS / 2
    c = SIZE / 2
    d.rectangle((c - half, c - half, c + half, c + half), outline=MARK_RGB, width=3)
    boxed_text(d, (16, 14), "Zoomed out", LABEL_PX)
    scale_bar(d, ZOOM_OUT_DS, 1000)
    images["zoom-out"] = (zoom_out, urls, f"section {OWN_SECTION}, view downsample {ZOOM_OUT_DS}")

    urls = []
    lv = level_for(volume, host, OWN_SECTION, ZOOM_IN_DS)
    base = render(lv, fits[OWN_SECTION], cx, cy, ZOOM_IN_DS, SIZE, 1.0, tiles, urls)
    zoom_in = base.copy()
    d = ImageDraw.Draw(zoom_in)
    boxed_text(d, (16, 14), "Zoomed in", LABEL_PX)
    scale_bar(d, ZOOM_IN_DS)
    images["zoom-in"] = (zoom_in, urls, f"section {OWN_SECTION}, view downsample {ZOOM_IN_DS}")

    # Contrast pair.
    default = base.copy()
    d = ImageDraw.Draw(default)
    boxed_text(d, (16, 14), "Default contrast", LABEL_PX)
    scale_bar(d, ZOOM_IN_DS)
    images["contrast-default"] = (default, list(urls), (f"section {OWN_SECTION}, view downsample {ZOOM_IN_DS}, "
                                  "Viking's Auto window and gamma"))
    urls = []
    brighter = render(lv, fits[OWN_SECTION], cx, cy, ZOOM_IN_DS, SIZE, BRIGHTER, tiles, urls)
    d = ImageDraw.Draw(brighter)
    boxed_text(d, (16, 14), "Ctrl+Shift+Plus twice", LABEL_PX)
    scale_bar(d, ZOOM_IN_DS)
    images["contrast-brighter"] = (brighter, urls, (f"section {OWN_SECTION}, view downsample {ZOOM_IN_DS}, "
                                   f"window narrowed by {BRIGHTER:.3f} (two presses of Ctrl+Shift+Plus)"))

    # Adjacent sections, three by two.
    urls = []
    grid = Image.new("RGB", (PANEL * 3 + 8 * 2, PANEL * 2 + 8), (255, 255, 255))
    for i, z in enumerate(ADJACENT):
        lv = level_for(volume, host, z, ADJACENT_DS)
        panel = render(lv, fits[z], cx, cy, ADJACENT_DS, PANEL, 1.0, tiles, urls)
        d = ImageDraw.Draw(panel)
        ticks(d, PANEL, gap=46, length=26)
        boxed_text(d, (12, 10), f"{z}" + ("  circled" if z in marked else ""), LABEL_PX - 8)
        if i == 0:
            small_bar(d, PANEL, ADJACENT_DS, 100)
        grid.paste(panel, ((i % 3) * (PANEL + 8), (i // 3) * (PANEL + 8)))
    images["adjacent-sections"] = (grid, urls, f"sections {ADJACENT[0]}-{ADJACENT[-1]}, view downsample {ADJACENT_DS}")

    script = Path(__file__).resolve()
    helpers = [HERE / "organelle_gallery.py", HERE / "structure_gallery.py"]
    entries: dict[str, dict] = {}
    for key, (img, used, where) in images.items():
        path = out / f"{key}.jpg"
        save_jpeg(img, path)
        zs = ADJACENT if key == "adjacent-sections" else [OWN_SECTION]
        inputs = [{"path": neutral_path(p), "sha256": sha256(p)} for p in [script, *helpers]]
        inputs.append({"path": neutral_path(VIKINGXML), "sha256": hashlib.sha256(xml_bytes).hexdigest()})
        inputs += [{"path": neutral_path(u), "sha256": sha256(tiles / u.split("//", 1)[1])} for u in used]
        entries[f"{GROUP}/{path.name}"] = {
            "script": SCRIPT_REL,
            "inputs": inputs,
            "output_sha256": sha256(path),
            "data": (f"{DATA}; Dense Core Vesicle {STRUCTURE_ID} (circled on sections {', '.join(map(str, marked))}), "
                     f"centred on volume X {cx:.1f} Y {cy:.1f} (location {CENTRE_LOCATION}); {where}; {fit_note(zs)}"),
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
    p.add_argument("--static", action="store_true", help="also copy to source/_static/figures/small-structure")
    p.add_argument("--manifest-snippet", type=Path, default=None)
    args = p.parse_args()
    build(args.work, args.out, args.static, args.manifest_snippet)


if __name__ == "__main__":
    main()
