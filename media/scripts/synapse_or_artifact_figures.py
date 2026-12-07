"""Figures for "Tell a conventional synapse from an oblique membrane cut or a fold": three strips of adjacent RC1
sections at one place each, drawn in the registered volume's orientation as Viking shows them.

- ``synapse-sections.jpg``: Conventional synapse 96012 of amacrine cell 96011 onto cell 180, sections 229 to 234
  (all annotated). Vesicles gather at one dark stretch of membrane on every section, in the same place.
- ``oblique-sections.jpg``: the spot of the Gap Junction pair 59789/59790 (cells 593 and 180, section 233), whose notes
  record a tilt-series recapture that found the membrane "too oblique, no obvious density". Sections 231 to 236: a
  grey smudge at the centre on 233 (fainter on 234), sharp membranes round a vesicle-filled process on the
  neighbours.
- ``fold-sections.jpg``: a fold on section 205, with sections 204 and 207 (RC1 has no section 206). The fold is a dark
  band that crosses cell membranes and shows on one section only.

The views are cut as in ``small_structure_figures.py`` (each section's volume-to-mosaic map is fitted by least squares
from the circles near the view; tiles from the public tile server; Viking's Auto contrast). The fold's centre is chosen
in section 205's own mosaic (``FOLD_MOSAIC``, read off a downsample-128 overview) and mapped to volume coordinates by
the inverse fit from the circles near it. Fit residuals are printed and stored in the manifest's ``data``.

Annotations are only read.

Usage (Nornir venv ``venv\\pyre314``: Pillow, numpy, scipy, matplotlib)::

    python media/scripts/synapse_or_artifact_figures.py --work <dir> --out <dir> [--static] [--manifest-snippet <json>]

``--work`` keeps the downloaded tiles and VikingXML between runs. ``--static`` also copies the outputs to
``source/_static/figures/synapse-or-artifact/``, where ``scripts/fetch_media.py`` puts them, for a local build.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from organelle_gallery import ODATA, VIKINGXML, fetch
from small_structure_figures import fit_section, level_for, odata, render, small_bar, ticks
from structure_gallery import LABEL_PX, ROOT, boxed_text, save_jpeg, sha256

SCRIPT_REL = "media/scripts/synapse_or_artifact_figures.py"
GROUP = "synapse-or-artifact"
STATIC = ROOT / "source" / "_static" / "figures" / GROUP
DATA = "RC1 public tiles (crushed Tileset) and RC1 OData, read 2026-12-06"
RELEASE_TAG = "media-2026-12-07u"
PANEL = 400
GAP = 8

SYNAPSE = 96012
#: Fixed view centre (volume pixels) near the middle of the synapse's lines on 229 to 234.
SYNAPSE_CENTRE = (54200.0, 49960.0)
SYNAPSE_SECTIONS = [229, 230, 231, 232, 233, 234]
OBLIQUE = (59789, 59790)
OBLIQUE_SECTIONS = [231, 232, 233, 234, 235, 236]
CLOSE_DS = 1.5
FOLD_SECTION = 205
#: A point on the narrow fold in section 205's mosaic (mosaic pixels).
FOLD_MOSAIC = (75900.0, 30700.0)
FOLD_SECTIONS = [204, 205, 207]
FOLD_DS = 8.0


def volume_xy_of_location(location_id: int) -> tuple[float, float, int, int]:
    """VolumeX, VolumeY, Z and ParentID of one location (read only)."""
    with urllib.request.urlopen(f"{ODATA}/Locations({location_id})?$select=VolumeX,VolumeY,Z,ParentID",
                                timeout=120) as rsp:
        q = json.loads(rsp.read().decode("utf-8-sig"))
    return float(q["VolumeX"]), float(q["VolumeY"]), int(q["Z"]), int(q["ParentID"])


def mosaic_to_volume(z: int, mx: float, my: float, radius: float = 3000.0) -> tuple[float, float, int, float]:
    """Map a mosaic point on section z to volume pixels by a least-squares fit from the circles near it."""
    flt = (f"TypeCode eq 1 and Z eq {z} and X gt {mx - radius} and X lt {mx + radius} "
           f"and Y gt {my - radius} and Y lt {my + radius}")
    rows = odata("$filter=" + urllib.parse.quote(flt) + "&$select=X,Y,VolumeX,VolumeY&$top=500")
    if len(rows) < 4:
        raise SystemExit(f"section {z}: only {len(rows)} circles near mosaic ({mx}, {my}); cannot fit")
    m = np.array([[q["X"], q["Y"], 1.0] for q in rows])
    v = np.array([[q["VolumeX"], q["VolumeY"]] for q in rows])
    a, *_ = np.linalg.lstsq(m, v, rcond=None)
    res = np.linalg.norm(m @ a - v, axis=1)
    vx, vy = np.array([mx, my, 1.0]) @ a
    # Rounded: OData rejects a literal with more digits than a double holds.
    return round(float(vx), 1), round(float(vy), 1), len(rows), float(np.median(res))


def strip(volume: ET.Element, host: str, tiles: Path, cx: float, cy: float, ds: float, zs: list[int],
          labels: dict[int, str], cols: int, bar_nm: int, urls: list[str]) -> tuple[Image.Image, str]:
    """Panels of the same volume place on sections zs, centre ticked, cols per row; returns the image and fit notes."""
    rows = (len(zs) + cols - 1) // cols
    grid = Image.new("RGB", (PANEL * cols + GAP * (cols - 1), PANEL * rows + GAP * (rows - 1)), (255, 255, 255))
    notes = []
    for i, z in enumerate(zs):
        fit = fit_section(z, cx, cy)
        print(f"section {z}: {fit.n} circles, residual median {fit.median:.1f} px, largest {fit.worst:.1f} px")
        notes.append(f"section {z} map from {fit.n} circles, residual median {fit.median:.1f} px max {fit.worst:.1f} px")
        panel = render(level_for(volume, host, z, ds), fit, cx, cy, ds, PANEL, 1.0, tiles, urls)
        d = ImageDraw.Draw(panel)
        ticks(d, PANEL, gap=46, length=26)
        boxed_text(d, (12, 10), f"{z}" + (f"  {labels[z]}" if z in labels else ""), LABEL_PX - 8)
        if i == 0:
            small_bar(d, PANEL, ds, bar_nm)
        grid.paste(panel, ((i % cols) * (PANEL + GAP), (i // cols) * (PANEL + GAP)))
    return grid, "; ".join(notes)


def build(work: Path, out: Path, static: bool, snippet: Path | None) -> None:
    """Write the JPEGs and the manifest entries."""
    xml_bytes = fetch(VIKINGXML, work / "SliceToVolume.VikingXML")
    volume = ET.fromstring(xml_bytes)
    host = VIKINGXML.rsplit("/", 1)[0]
    out.mkdir(parents=True, exist_ok=True)
    tiles = work / "tiles"
    images: dict[str, tuple[Image.Image, list[str], str, str]] = {}

    # Conventional synapse.
    marked = sorted({int(q["Z"]) for q in odata("$filter=" + urllib.parse.quote(f"ParentID eq {SYNAPSE}") + "&$select=Z")})
    missing = [z for z in SYNAPSE_SECTIONS if z not in marked]
    if missing:
        raise SystemExit(f"synapse {SYNAPSE} is no longer annotated on sections {missing}")
    cx, cy = SYNAPSE_CENTRE
    urls: list[str] = []
    img, notes = strip(volume, host, tiles, cx, cy, CLOSE_DS, SYNAPSE_SECTIONS, {}, 3, 200, urls)
    images["synapse-sections"] = (
        img, urls,
        (f"Conventional synapse {SYNAPSE} (annotated on sections {marked[0]}-{marked[-1]}), centred on volume X {cx:.0f} "
         f"Y {cy:.0f}; sections {SYNAPSE_SECTIONS[0]}-{SYNAPSE_SECTIONS[-1]}, view downsample {CLOSE_DS}; {notes}"),
        ("Six electron micrographs of the same place on RC1 sections 229 to 234, in two rows of three, yellow ticks "
         "pointing at the centre. On every section a membrane runs diagonally from upper left to lower right through "
         "the centre; along it the membrane is dark and thickened, and small round vesicles crowd against it. The dark "
         "stretch and the vesicles stay in the same place from section to section."))

    # Oblique membrane at the gap junction pair the tilt series called too oblique.
    with urllib.request.urlopen(f"{ODATA}/Structures({OBLIQUE[0]})?$select=Notes&$expand=Locations($select=ID)",
                                timeout=120) as rsp:
        rec = json.loads(rsp.read().decode("utf-8-sig"))
    if "oblique" not in (rec.get("Notes") or ""):
        raise SystemExit(f"structure {OBLIQUE[0]}'s notes no longer mention 'oblique': {rec.get('Notes')!r}")
    loc_id = int(rec["Locations"][0]["ID"])
    cx, cy, oz, parent = volume_xy_of_location(loc_id)
    urls = []
    img, notes = strip(volume, host, tiles, cx, cy, CLOSE_DS, OBLIQUE_SECTIONS, {oz: "annotated"}, 3, 200, urls)
    images["oblique-sections"] = (
        img, urls,
        (f"Gap Junction {OBLIQUE[0]} (location {loc_id}, section {oz}) and its partner {OBLIQUE[1]}, notes: tilt-series "
         f"recapture too oblique, no obvious density; centred on volume X {cx:.1f} Y {cy:.1f}; sections "
         f"{OBLIQUE_SECTIONS[0]}-{OBLIQUE_SECTIONS[-1]}, view downsample {CLOSE_DS}; {notes}"),
        ("Six electron micrographs of the same place on RC1 sections 231 to 236, in two rows of three, yellow ticks "
         "pointing at the centre. On section 233, labelled annotated, the centre holds a diffuse grey smudge with no "
         "sharp membrane, no cleft and no vesicles gathered at it; on 234 a fainter smudge. On 231, 232, 235 and 236 "
         "the same place shows a process full of vesicles, outlined by sharp membranes."))

    # Fold.
    fx, fy, n, med = mosaic_to_volume(FOLD_SECTION, *FOLD_MOSAIC)
    print(f"fold centre: volume X {fx:.1f} Y {fy:.1f} from {n} circles, residual median {med:.1f} px")
    urls = []
    img, notes = strip(volume, host, tiles, fx, fy, FOLD_DS, FOLD_SECTIONS, {FOLD_SECTION: "fold"}, 3, 1000, urls)
    images["fold-sections"] = (
        img, urls,
        (f"Fold on section {FOLD_SECTION} at mosaic X {FOLD_MOSAIC[0]:.0f} Y {FOLD_MOSAIC[1]:.0f} (volume X {fx:.1f} "
         f"Y {fy:.1f}, inverse fit from {n} circles, residual median {med:.1f} px); sections "
         f"{', '.join(map(str, FOLD_SECTIONS))} (no 206 in RC1), view downsample {FOLD_DS}; {notes}"),
        ("Three electron micrographs of the same place on RC1 sections 204, 205 and 207, side by side, yellow ticks "
         "pointing at the centre. On 205, labelled fold, a smooth black band under a micrometre wide runs from top "
         "to bottom straight through several neurites, ignoring their membranes, and the tissue on 205 looks paler. "
         "On 204 and 207 the same neurites show with no band."))

    script = Path(__file__).resolve()
    helpers = [HERE / "small_structure_figures.py", HERE / "organelle_gallery.py", HERE / "structure_gallery.py"]
    entries: dict[str, dict] = {}
    for key, (img, used, data, alt) in images.items():
        path = out / f"{key}.jpg"
        save_jpeg(img, path)
        inputs = [{"path": str(p), "sha256": sha256(p)} for p in [script, *helpers]]
        inputs.append({"path": VIKINGXML, "sha256": hashlib.sha256(xml_bytes).hexdigest()})
        inputs += [{"path": u, "sha256": sha256(tiles / u.split("//", 1)[1])} for u in used]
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
    p.add_argument("--static", action="store_true", help="also copy to source/_static/figures/synapse-or-artifact")
    p.add_argument("--manifest-snippet", type=Path, default=None)
    args = p.parse_args()
    build(args.work, args.out, args.static, args.manifest_snippet)


if __name__ == "__main__":
    main()
