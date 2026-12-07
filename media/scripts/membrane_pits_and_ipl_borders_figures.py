"""Figures for "Mark endocytosis, coated pits and caveolae on the membrane" and "Mark the layer boundaries and Depth
markers": RC1 examples drawn in the registered volume's orientation, as Viking shows them.

- ``membrane-pits.jpg``: three membrane pits at one scale, a yellow tick pair pointing at each: Endocytosis 133379
  on AII amacrine cell 514 (section 235), Caveola 174281 and Coated Pits 174301, both on Muller cell 5048 (sections
  156 and 203).
- ``ipl-border-markers.jpg``: two whole-section views with every boundary marker on that section drawn as a yellow
  ring: INL-IPL Boundary markers on section 110 and IPL-GCL Boundary markers on section 339. The section cuts the
  curved layer border, so the markers run along the edge of the band of cell bodies.

The script stops if an example location no longer belongs to the structure, or the structure's type or parent
changed. The close-up views are cut as in ``small_structure_figures.py`` (each section's volume-to-mosaic map fitted by
least squares from the circles near the view; tiles from the public tile server; Viking's Auto contrast). The
whole-section views fit one affine map to the circles of the whole section, so the picture may sit a few output pixels
off the drawn markers; the fit residuals are printed and stored in the manifest's ``data``. Tiles outside the round
mosaic (HTTP 404) are drawn black. Annotations are only read.

Usage (Nornir venv ``venv\\pyre314``: Pillow, numpy, scipy, matplotlib)::

    python media/scripts/membrane_pits_and_ipl_borders_figures.py --work <dir> --out <dir> [--static]
        [--manifest-snippet <json>]

``--work`` keeps the downloaded tiles and VikingXML between runs. ``--static`` also copies the outputs to
``source/_static/figures/pits-and-borders/``, where ``scripts/fetch_media.py`` puts them, for a local build.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import shutil
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import small_structure_figures as ssf  # noqa: E402
from organelle_gallery import ODATA, VIKINGXML, fetch  # noqa: E402
from small_structure_figures import fit_section, level_for, odata, render, small_bar, ticks  # noqa: E402
from structure_gallery import LABEL_PX, ROOT, boxed_text, font, save_jpeg, sha256  # noqa: E402

SCRIPT_REL = "media/scripts/membrane_pits_and_ipl_borders_figures.py"
GROUP = "pits-and-borders"
STATIC = ROOT / "source" / "_static" / "figures" / GROUP
DATA = "RC1 public tiles (crushed Tileset) and RC1 OData, read 2026-12-06"
RELEASE_TAG = "media-2026-12-08c"
MARK_RGB = (255, 200, 0)
GAP = 8

PIT_PANEL = 400
PIT_DS = 0.6
#: (structure, type ID, parent cell, location, label) for each pit, left to right.
PITS = [
    (133379, 220, 514, 1320085, "Endo"),
    (174281, 247, 5048, 1477334, "Cav"),
    (174301, 262, 5048, 1477413, "CP"),
]
PITS_ALT = (
    "Three electron micrographs from RC1 at the same scale, yellow ticks pointing at the centre of each. Left, "
    "labelled Endo: on an AII amacrine cell, the cell membrane dips into the cell as a small omega-shaped pit about "
    "the size of a synaptic vesicle. Middle, labelled Cav: on a Muller cell, a pale round pit about a tenth of a "
    "micrometre across, with a thin smooth rim, beside the cell membrane. Right, labelled CP: on the same Muller "
    "cell, a slightly larger round pit hanging from the membrane on a short neck, its rim thick and dark."
)

BORDER_PANEL = 600
BORDER_DS = 160.0
#: Fit the whole section's map: wider than any section.
BORDER_FIT_RADIUS = 60000.0
#: (type ID, type name, section) for each panel, left to right.
BORDERS = [
    (224, "INL-IPL Boundary", 110),
    (235, "IPL-GCL Boundary", 339),
]
BORDERS_ALT = (
    "Two low-magnification electron micrographs of whole RC1 sections, each about 200 micrometres across, with small "
    "yellow rings. Left, section 110: a band of fine-textured neuropil, the inner plexiform layer, runs across the "
    "middle, with rows of large round cell bodies of the inner nuclear layer above and below; the rings, INL-IPL "
    "Boundary markers, sit along both edges of the band, near where the cell bodies begin. Right, section 339: mostly "
    "smooth tissue with scattered large cell bodies, the ganglion cell layer, with patches of neuropil at the top "
    "right and bottom; the rings, IPL-GCL Boundary markers, sit along the edges of those patches."
)


def get(path: str) -> dict:
    """One OData entity (read only)."""
    with urllib.request.urlopen(f"{ODATA}/{path}", timeout=120) as rsp:
        return json.loads(rsp.read().decode("utf-8-sig"))


def get_all(path: str) -> list[dict]:
    """Every row of an OData collection, following next links (read only)."""
    rows: list[dict] = []
    url: str | None = f"{ODATA}/{path}"
    while url:
        with urllib.request.urlopen(url, timeout=300) as rsp:
            page = json.loads(rsp.read().decode("utf-8-sig"))
        rows += page["value"]
        url = page.get("@odata.nextLink")
    return rows


def _fetch_or_black(url: str, cache: Path) -> bytes:
    """Like ``fetch``, but a tile outside the round mosaic (HTTP 404) is drawn black."""
    try:
        return fetch(url, cache)
    except SystemExit as err:
        if "HTTP 404" not in str(err):
            raise
        buf = io.BytesIO()
        Image.new("L", (512, 512), 0).save(buf, "PNG")
        return buf.getvalue()


def um_bar(draw: ImageDraw.ImageDraw, size: int, ds: float, um: int) -> None:
    """A scale bar labelled in micrometres, bottom left (``small_bar`` labels nanometres)."""
    length = round(um * 1000 / (2.176 * ds))
    f = font(LABEL_PX - 12)
    x0, y1 = 16, size - 16
    label = f"{um} µm"
    tw = draw.textlength(label, font=f)
    draw.rectangle((x0 - 8, y1 - 44, x0 + max(length, tw) + 8, y1 + 8), fill=(0, 0, 0))
    draw.rectangle((x0, y1 - 8, x0 + length, y1), fill=(255, 255, 255))
    draw.text((x0, y1 - 40), label, font=f, fill=(255, 255, 255))


def pits_figure(volume: ET.Element, host: str, tiles: Path, urls: list[str]) -> tuple[Image.Image, str]:
    """The three pits side by side, and the manifest's data text."""
    panels, described = [], []
    for sid, type_id, cell, loc_id, label in PITS:
        rec = get(f"Structures({sid})?$select=TypeID,ParentID")
        if (rec["TypeID"], rec["ParentID"]) != (type_id, cell):
            raise SystemExit(f"structure {sid} is now type {rec['TypeID']} on {rec['ParentID']}, "
                             f"not type {type_id} on cell {cell}")
        loc = get(f"Locations({loc_id})?$select=ParentID,VolumeX,VolumeY,Z,Radius")
        if int(loc["ParentID"]) != sid:
            raise SystemExit(f"location {loc_id} is no longer on structure {sid}: {loc}")
        z, cx, cy = int(loc["Z"]), float(loc["VolumeX"]), float(loc["VolumeY"])
        fit = fit_section(z, cx, cy)
        print(f"pit {sid} section {z}: {fit.n} circles, residual median {fit.median:.1f} px, "
              f"largest {fit.worst:.1f} px")
        panel = render(level_for(volume, host, z, max(PIT_DS, 1.0)), fit, cx, cy, PIT_DS, PIT_PANEL, 1.0, tiles, urls)
        d = ImageDraw.Draw(panel)
        ticks(d, PIT_PANEL, gap=46, length=26)
        boxed_text(d, (12, 10), f"{z}  {label}", LABEL_PX - 8)
        if not panels:
            small_bar(d, PIT_PANEL, PIT_DS, 200)
        panels.append(panel)
        described.append(f"structure {sid} (type {type_id}, cell {cell}) location {loc_id} section {z} "
                         f"(volume X {cx:.1f} Y {cy:.1f}, radius {float(loc['Radius']):.1f} px), map from {fit.n} "
                         f"circles, residual median {fit.median:.1f} px max {fit.worst:.1f} px")
    grid = Image.new("RGB", (PIT_PANEL * 3 + GAP * 2, PIT_PANEL), (255, 255, 255))
    for i, panel in enumerate(panels):
        grid.paste(panel, (i * (PIT_PANEL + GAP), 0))
    return grid, f"view downsample {PIT_DS}; " + "; ".join(described)


def borders_figure(volume: ET.Element, host: str, tiles: Path, urls: list[str]) -> tuple[Image.Image, str]:
    """The two whole-section views with their boundary markers, and the manifest's data text."""
    panels, described = [], []
    old_radius, old_fetch = ssf.FIT_RADIUS, ssf.fetch
    ssf.FIT_RADIUS, ssf.fetch = BORDER_FIT_RADIUS, _fetch_or_black
    try:
        for type_id, name, z in BORDERS:
            flt = f"Parent/TypeID eq {type_id} and Z eq {z}"
            markers = odata("$filter=" + urllib.parse.quote(flt) + "&$select=ID,ParentID,VolumeX,VolumeY,Radius")
            if len(markers) < 10:
                raise SystemExit(f"section {z} has only {len(markers)} {name} markers")
            xs = [float(m["VolumeX"]) for m in markers]
            ys = [float(m["VolumeY"]) for m in markers]
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            fit = fit_section(z, cx, cy)
            print(f"{name} section {z}: {len(markers)} markers; map from {fit.n} circles, residual median "
                  f"{fit.median:.0f} px, largest {fit.worst:.0f} px")
            panel = render(level_for(volume, host, z, BORDER_DS), fit, cx, cy, BORDER_DS, BORDER_PANEL, 1.0,
                           tiles, urls)
            d = ImageDraw.Draw(panel)
            for m in markers:
                x = (float(m["VolumeX"]) - cx) / BORDER_DS + BORDER_PANEL / 2
                y = (float(m["VolumeY"]) - cy) / BORDER_DS + BORDER_PANEL / 2
                d.ellipse((x - 5, y - 5, x + 5, y + 5), outline=MARK_RGB, width=2)
            boxed_text(d, (12, 10), f"{z}  {name}", LABEL_PX - 10)
            if not panels:
                um_bar(d, BORDER_PANEL, BORDER_DS, 50)
            panels.append(panel)
            owners = sorted({int(m["ParentID"]) for m in markers})
            described.append(f"{name} (type {type_id}) section {z}: {len(markers)} marker locations of structures "
                             f"{', '.join(map(str, owners))}, view centre volume X {cx:.0f} Y {cy:.0f}; whole-section "
                             f"map from {fit.n} circles, residual median {fit.median:.0f} px max {fit.worst:.0f} px")
    finally:
        ssf.FIT_RADIUS, ssf.fetch = old_radius, old_fetch
    grid = Image.new("RGB", (BORDER_PANEL * 2 + GAP, BORDER_PANEL), (255, 255, 255))
    for i, panel in enumerate(panels):
        grid.paste(panel, (i * (BORDER_PANEL + GAP), 0))
    return grid, f"view downsample {BORDER_DS:g}; " + "; ".join(described)


def build(work: Path, out: Path, static: bool, snippet: Path | None) -> None:
    """Write the JPEGs and the manifest entries."""
    xml_bytes = fetch(VIKINGXML, work / "SliceToVolume.VikingXML")
    volume = ET.fromstring(xml_bytes)
    host = VIKINGXML.rsplit("/", 1)[0]
    out.mkdir(parents=True, exist_ok=True)
    tiles = work / "tiles"
    script = Path(__file__).resolve()
    helpers = [HERE / "small_structure_figures.py", HERE / "organelle_gallery.py", HERE / "structure_gallery.py"]
    entries: dict[str, dict] = {}
    for key, maker, alt in (("membrane-pits", pits_figure, PITS_ALT),
                            ("ipl-border-markers", borders_figure, BORDERS_ALT)):
        urls: list[str] = []
        image, data = maker(volume, host, tiles, urls)
        path = out / f"{key}.jpg"
        save_jpeg(image, path)
        inputs = [{"path": str(p), "sha256": sha256(p)} for p in [script, *helpers]]
        inputs.append({"path": VIKINGXML, "sha256": hashlib.sha256(xml_bytes).hexdigest()})
        # tiles outside the round mosaic were never downloaded (drawn black), so they are not inputs
        inputs += [{"path": u, "sha256": sha256(tiles / u.split("//", 1)[1])} for u in urls
                   if (tiles / u.split("//", 1)[1]).exists()]
        entries[f"{GROUP}/{path.name}"] = {
            "script": SCRIPT_REL,
            "inputs": inputs,
            "output_sha256": sha256(path),
            "data": f"{DATA}; {data}",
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
    p.add_argument("--static", action="store_true", help="also copy to source/_static/figures/pits-and-borders")
    p.add_argument("--manifest-snippet", type=Path, default=None)
    args = p.parse_args()
    build(args.work, args.out, args.static, args.manifest_snippet)


if __name__ == "__main__":
    main()
