"""Cut the organelle gallery from RC1's public tiles: one example each of five organelle types, without and with the circle.

For each example in ``EXAMPLES`` the script reads the location from RC1's public OData service (its section, mosaic
X and Y, and radius), fetches the full-resolution tiles around it from the public tile server (the section's
``Tileset`` in the VikingXML), and cuts a square crop centred on the location. Contrast is Viking's default for a
crushed section: the Auto window (the codes that clip the darkest and brightest 0.1% of the section's pixels, from the
section's ``CodeHistogram``) and the Auto gamma (the section's median code at mid grey), as in Viking-Net4.8
``Clients/VolumeModel/CrushInfo.cs``. Each example gives two JPEGs: **Tissue**, with a 250 nm scale bar, and
**Marked**, with the annotator's circle (centre and radius as stored in OData) drawn on it.

The crops are in the section's own (mosaic) orientation, not the registered volume view Viking opens on, so the same
place looks rotated in Viking. Annotations are only read.

Examples were picked from RC1 OData on 2026-12-06 by looking at candidates of each type (``Locations`` whose parent
has that type, circles only) and keeping the clearest. Sections above about 280 are not complete on the public tile
server, so all examples lie below it; a missing tile stops the script rather than leaving a black patch.

The labels, scale bar and JPEG writing come from ``structure_gallery.py``.

Usage (Nornir venv: Pillow, numpy, PyYAML and matplotlib, which ``structure_gallery`` needs)::

    python media/scripts/organelle_gallery.py --work <dir> --out <dir> [--static] [--manifest-snippet <json>]

``--work`` keeps the downloaded tiles and VikingXML between runs. ``--static`` also copies the outputs to
``source/_static/figures/organelle-gallery/``, where ``scripts/fetch_media.py`` puts them, for a local build.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import shutil
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from structure_gallery import (  # noqa: E402  (shared label, scale bar and JPEG helpers)
    LABEL_PX, ROOT, SIZE, boxed_text, save_jpeg, scale_bar, sha256,
)

SCRIPT_REL = "media/scripts/organelle_gallery.py"
GROUP = "organelle-gallery"
STATIC = ROOT / "source" / "_static" / "figures" / GROUP
VIKINGXML = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
ODATA = "https://websvc.codepharm.net/RC1/OData"
DATA = "RC1 public tiles (full-resolution Tileset) and RC1 OData, read 2026-12-06"
RELEASE_TAG = "media-2026-12-07r"
#: Colour of the drawn circle: reads on any grey.
CIRCLE_RGB = (255, 200, 0)


@dataclass(frozen=True)
class Example:
    """One gallery entry: a circle location of an organelle and the zoom it is shown at."""

    key: str
    type_name: str
    structure_id: int
    location_id: int
    #: Mosaic pixels per output pixel: 0.5 shows the tissue at twice full resolution.
    ds: float
    alt_tissue: str
    alt_marked: str


EXAMPLES: list[Example] = [
    Example("multivesicular-body", "multivesicular body", 45513, 665349, 0.6,
            "Electron micrograph, RC1 section 245, in a ganglion cell: a round body about 0.4 micrometres across, "
            "bounded by a single membrane and filled with small round vesicles, beside a long band of membranes.",
            "The same view with the annotator's circle for multivesicular body 45513 drawn round the body."),
    Example("dense-core-vesicle", "Dense Core Vesicle", 164992, 1414692, 0.4,
            "Electron micrograph, RC1 section 238, in an AII amacrine cell process: one round vesicle about "
            "130 nanometres across with a very dark core, larger than the clear vesicles near it.",
            "The same view with the annotator's circle for dense core vesicle 164992 drawn on the dark vesicle."),
    Example("cilium", "Cilium", 173157, 1465300, 0.5,
            "Electron micrograph, RC1 section 60, in an amacrine cell: a cilium cut across, a round profile about "
            "250 nanometres across with a dark rim, sitting in a pale pocket of the cell.",
            "The same view with the annotator's circle for cilium 173157 drawn round the cross-section."),
    Example("caveola", "Caveola", 164868, 1414173, 0.35,
            "Electron micrograph, RC1 section 137, in an AII amacrine cell: a small pale round pit, about "
            "75 nanometres across, at the cell membrane where two processes meet.",
            "The same view with the annotator's circle for caveola 164868 drawn on the pit."),
    Example("coated-pit", "Coated Pits", 174723, 1478336, 0.4,
            "Electron micrograph, RC1 section 280, at a Muller glial cell: a round pit about 130 nanometres across, "
            "joined to the membrane above it by a narrow neck, its rim darker than the membranes around it.",
            "The same view with the annotator's circle for coated pit 174723 drawn round the pit."),
]


def fetch(url: str, cache: Path) -> bytes:
    """GET ``url``, keeping the bytes in ``cache`` so a second run reads the disk."""
    if cache.exists():
        return cache.read_bytes()
    try:
        with urllib.request.urlopen(url, timeout=120) as response:
            data = response.read()
    except urllib.error.HTTPError as err:
        raise SystemExit(f"{url}: HTTP {err.code}; the public tile server has no such tile") from err
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_bytes(data)
    return data


@dataclass(frozen=True)
class Tileset:
    """The full-resolution level of one section's crushed Tileset, and the section's code histogram."""

    url: str  # folder of the level-1 tiles
    prefix: str
    postfix: str
    coord_format: str
    tile: int
    histogram: list[int]


def tileset(volume: ET.Element, host: str, z: int) -> Tileset:
    """The section's TEM Tileset as the VikingXML lists it."""
    for section in volume.iter("Section"):
        if int(section.get("Number", "-1")) != z:
            continue
        # A section can list CMP channel Tilesets before the TEM one (e.g. RC1 section 61).
        sets = section.findall("Tileset")
        ts = next((t for t in sets if t.get("path", "").startswith("TEM")), None)
        if ts is None:
            break
        level = next(lv for lv in ts.findall("Level") if lv.get("Downsample") == "1")
        hist = [int(v) for v in ts.findtext("CodeHistogram", "").split()]
        return Tileset(f"{host}/{section.get('Path')}/{ts.get('path')}/{level.get('path')}",
                       ts.get("FilePrefix", ""), ts.get("FilePostfix", ".png"), ts.get("CoordFormat", "03d"),
                       int(ts.get("TileXDim", "512")), hist)
    raise SystemExit(f"section {z} has no Tileset in {VIKINGXML}")


def auto_window(hist: list[int]) -> tuple[float, float, float]:
    """Viking's Auto window and gamma for a crushed section (CrushInfo.AutoRange, AutoGamma): black, white, gamma."""
    counts = hist[1:]  # bin 0 is the empty area round the section
    total = sum(counts)
    if total == 0:
        # Some sections' Tilesets carry no CodeHistogram (on RC1, the "Quantized_" sections from about 287 up).
        raise SystemExit("this section's Tileset has no CodeHistogram, so Viking's Auto window can't be reproduced; "
                         "pick another section")
    low = high = None
    running = 0
    for code, n in enumerate(counts, start=1):
        running += n
        if low is None and running >= total * 0.001:
            low = code
        if running >= total * 0.999:
            high = code
            break
    black, white = float(round(low)), float(round(high))
    inside = sum(n for code, n in enumerate(counts, start=1) if black <= code <= white)
    running, median = 0, 1
    for code, n in enumerate(counts, start=1):
        if black <= code <= white:
            running += n
            if running * 2 >= inside:
                median = code
                break
    t = min(max((median - black) / (white - black), 0.02), 0.98)
    gamma = min(max(np.log(t) / np.log(0.5), 0.25), 4.0)
    return black, white, float(gamma)


def crop(ts: Tileset, cx: float, cy: float, ds: float, cache: Path) -> tuple[Image.Image, list[str]]:
    """A SIZE x SIZE view centred on mosaic (cx, cy), SIZE * ds mosaic pixels wide, in Viking's default contrast."""
    side = SIZE * ds
    x0, y0 = cx - side / 2, cy - side / 2
    ix0, iy0 = int(np.floor(x0)) - 2, int(np.floor(y0)) - 2
    ix1, iy1 = int(np.ceil(x0 + side)) + 2, int(np.ceil(y0 + side)) + 2
    codes = np.zeros((iy1 - iy0, ix1 - ix0), np.float32)
    urls: list[str] = []
    for ty in range(iy0 // ts.tile, (iy1 - 1) // ts.tile + 1):
        for tx in range(ix0 // ts.tile, (ix1 - 1) // ts.tile + 1):
            name = f"{ts.prefix}X{tx:{ts.coord_format}}_Y{ty:{ts.coord_format}}{ts.postfix}"
            url = f"{ts.url}/{name}"
            urls.append(url)
            local = cache / ts.url.split("//", 1)[1] / name
            tile = np.asarray(Image.open(io.BytesIO(fetch(url, local))).convert("L"), np.float32)
            ox, oy = tx * ts.tile, ty * ts.tile
            a0, a1 = max(iy0, oy), min(iy1, oy + tile.shape[0])
            b0, b1 = max(ix0, ox), min(ix1, ox + tile.shape[1])
            codes[a0 - iy0:a1 - iy0, b0 - ix0:b1 - ix0] = tile[a0 - oy:a1 - oy, b0 - ox:b1 - ox]
    black, white, gamma = auto_window(ts.histogram)
    shown = np.clip((codes - black) / (white - black), 0.0, 1.0) ** (1.0 / gamma)
    img = Image.fromarray((shown * 255 + 0.5).astype(np.uint8))
    box = (x0 - ix0, y0 - iy0, x0 - ix0 + side, y0 - iy0 + side)
    return img.resize((SIZE, SIZE), Image.Resampling.LANCZOS, box=box).convert("RGB"), urls


def location(location_id: int) -> dict:
    """X, Y, Z, Radius, TypeCode and ParentID of one location (read only)."""
    url = f"{ODATA}/Locations({location_id})?$select=ID,ParentID,X,Y,Z,Radius,TypeCode"
    with urllib.request.urlopen(url, timeout=120) as response:
        return json.loads(response.read().decode("utf-8-sig"))


def build(work: Path, out: Path, static: bool, snippet: Path | None) -> None:
    """Write the JPEGs and the manifest entries."""
    xml_bytes = fetch(VIKINGXML, work / "SliceToVolume.VikingXML")
    volume = ET.fromstring(xml_bytes)
    host = VIKINGXML.rsplit("/", 1)[0]
    out.mkdir(parents=True, exist_ok=True)
    script = Path(__file__).resolve()
    helper = HERE / "structure_gallery.py"
    entries: dict[str, dict] = {}
    for ex in EXAMPLES:
        loc = location(ex.location_id)
        if loc["ParentID"] != ex.structure_id or loc["TypeCode"] != 1:
            raise SystemExit(f"location {ex.location_id} is no longer a circle of structure {ex.structure_id}: {loc}")
        z = int(loc["Z"])
        ts = tileset(volume, host, z)
        tissue, urls = crop(ts, loc["X"], loc["Y"], ex.ds, work / "tiles")
        marked = tissue.copy()
        r = loc["Radius"] / ex.ds
        c = SIZE / 2
        ImageDraw.Draw(marked).ellipse((c - r, c - r, c + r, c + r), outline=CIRCLE_RGB, width=3)
        inputs = [{"path": str(script), "sha256": sha256(script)},
                  {"path": str(helper), "sha256": sha256(helper)},
                  {"path": VIKINGXML, "sha256": hashlib.sha256(xml_bytes).hexdigest()}]
        inputs += [{"path": u, "sha256": sha256(work / "tiles" / u.split("//", 1)[1])} for u in urls]
        for kind, img, alt in (("tissue", tissue, ex.alt_tissue), ("marked", marked, ex.alt_marked)):
            draw = ImageDraw.Draw(img)
            boxed_text(draw, (16, 14), "Tissue" if kind == "tissue" else "Marked", LABEL_PX)
            scale_bar(draw, ex.ds)
            path = out / f"{ex.key}-{kind}.jpg"
            save_jpeg(img, path)
            entries[f"{GROUP}/{path.name}"] = {
                "script": SCRIPT_REL,
                "inputs": inputs,
                "output_sha256": sha256(path),
                "data": (f"{DATA}; {ex.type_name} {ex.structure_id}, location {ex.location_id}, section {z}, "
                         f"mosaic X {loc['X']:.1f} Y {loc['Y']:.1f}, radius {loc['Radius']:.1f} px, view downsample {ex.ds}"),
                "alt": alt,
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
    p.add_argument("--static", action="store_true", help="also copy to source/_static/figures/organelle-gallery")
    p.add_argument("--manifest-snippet", type=Path, default=None)
    args = p.parse_args()
    build(args.work, args.out, args.static, args.manifest_snippet)


if __name__ == "__main__":
    main()
