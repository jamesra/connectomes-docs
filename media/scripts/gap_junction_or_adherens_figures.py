"""Figures for "Tell an oblique gap junction from an adherens junction": two RC1 contacts that both look like a dark
smudge on the membrane where the section cuts them at a slant, and that a tilted re-imaging (goniometric tilt series,
40,000x) later told apart. Drawn in the registered volume's orientation as Viking shows them, six sections each.

- ``oblique-gap-junction.jpg``: Gap Junction 53818 on CBb5 cell 593, linked to 53826 on CBb5 cell 5649, annotated on
  sections 247 to 251; sections 246 to 251. Its notes: "Gap junction id confirmed (... plus 40/45 deg tilt)".
- ``oblique-adherens.jpg``: Adherens 66308 on CBb6 cell 180, linked to 66309 on CBbwf cell 5283, annotated on
  sections 238 to 240; sections 236 to 241. Its notes: "Adherens id confirmed (... plus 45-55 deg tilt)".

The script stops if either note no longer says "confirmed". The views are cut as in ``small_structure_figures.py``
(each section's volume-to-mosaic map fitted by least squares from the circles near the view; tiles from the public
tile server; Viking's Auto contrast). Fit residuals are printed and stored in the manifest's ``data``.

Annotations are only read.

Usage (Nornir venv ``venv\\pyre314``: Pillow, numpy, scipy, matplotlib)::

    python media/scripts/gap_junction_or_adherens_figures.py --work <dir> --out <dir> [--static] [--manifest-snippet <json>]

``--work`` keeps the downloaded tiles and VikingXML between runs. ``--static`` also copies the outputs to
``source/_static/figures/gap-junction-or-adherens/``, where ``scripts/fetch_media.py`` puts them, for a local build.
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

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from organelle_gallery import ODATA, VIKINGXML, fetch
from small_structure_figures import fit_section, level_for, odata, render, small_bar, ticks
from structure_gallery import LABEL_PX, ROOT, boxed_text, save_jpeg, sha256

SCRIPT_REL = "media/scripts/gap_junction_or_adherens_figures.py"
GROUP = "gap-junction-or-adherens"
STATIC = ROOT / "source" / "_static" / "figures" / GROUP
DATA = "RC1 public tiles (crushed Tileset) and RC1 OData, read 2026-12-06"
RELEASE_TAG = "media-2026-12-07w"
PANEL = 400
GAP = 8
DS = 1.0

#: key, structure, its partner, the location whose volume position centres the view, sections, panel label, alt text.
EXAMPLES = [
    ("oblique-gap-junction", 53818, 53826, 732155, [246, 247, 248, 249, 250, 251], "G",
     "Six electron micrographs of the same place on RC1 sections 246 to 251, in two rows of three, yellow ticks "
     "pointing at the centre. Two vesicle-filled processes meet along a membrane that runs from left to right. On "
     "247, 248 and 249, labelled G, a stretch of that membrane at the centre is dark and thickened, without a "
     "visible gap between the two cells; on 250 and 251 the membrane and its dark stretch lie above the centre, "
     "broader and fuzzier; on 246 the membrane is thin."),
    ("oblique-adherens", 66308, 66309, 846776, [236, 237, 238, 239, 240, 241], "A",
     "Six electron micrographs of the same place on RC1 sections 236 to 241, in two rows of three, yellow ticks "
     "pointing at the centre. On 238, 239 and 240, labelled A, a fuzzy dark patch sits on the membrane where two "
     "processes meet, with no sharp edges and no visible gap between the cells; on 236, 237 and 241 the membranes "
     "at the centre are thin."),
]


def get(path: str) -> dict:
    """One OData entity (read only)."""
    with urllib.request.urlopen(f"{ODATA}/{path}", timeout=120) as rsp:
        return json.loads(rsp.read().decode("utf-8-sig"))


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

    for key, sid, partner, loc_id, zs, label, alt in EXAMPLES:
        rec = get(f"Structures({sid})?$select=TypeID,ParentID,Notes")
        if "confirmed" not in (rec.get("Notes") or ""):
            raise SystemExit(f"structure {sid}'s notes no longer say 'confirmed': {rec.get('Notes')!r}")
        loc = get(f"Locations({loc_id})?$select=ParentID,VolumeX,VolumeY,Z")
        if int(loc["ParentID"]) != sid:
            raise SystemExit(f"location {loc_id} is no longer on structure {sid}: {loc}")
        cx, cy = float(loc["VolumeX"]), float(loc["VolumeY"])
        marked = sorted({int(q["Z"]) for q in odata("$filter=" + urllib.parse.quote(f"ParentID eq {sid}") + "&$select=Z")})
        rows = (len(zs) + 2) // 3
        grid = Image.new("RGB", (PANEL * 3 + GAP * 2, PANEL * rows + GAP * (rows - 1)), (255, 255, 255))
        urls: list[str] = []
        notes = []
        for i, z in enumerate(zs):
            fit = fit_section(z, cx, cy)
            print(f"{key} section {z}: {fit.n} circles, residual median {fit.median:.1f} px, largest {fit.worst:.1f} px")
            notes.append(f"section {z} map from {fit.n} circles, residual median {fit.median:.1f} px "
                         f"max {fit.worst:.1f} px")
            panel = render(level_for(volume, host, z, DS), fit, cx, cy, DS, PANEL, 1.0, tiles, urls)
            d = ImageDraw.Draw(panel)
            ticks(d, PANEL, gap=46, length=26)
            boxed_text(d, (12, 10), f"{z}" + (f"  {label}" if z in marked else ""), LABEL_PX - 8)
            if i == 0:
                small_bar(d, PANEL, DS, 200)
            grid.paste(panel, ((i % 3) * (PANEL + GAP), (i // 3) * (PANEL + GAP)))
        path = out / f"{key}.jpg"
        save_jpeg(grid, path)
        inputs = [{"path": str(p), "sha256": sha256(p)} for p in [script, *helpers]]
        inputs.append({"path": VIKINGXML, "sha256": hashlib.sha256(xml_bytes).hexdigest()})
        inputs += [{"path": u, "sha256": sha256(tiles / u.split("//", 1)[1])} for u in urls]
        entries[f"{GROUP}/{path.name}"] = {
            "script": SCRIPT_REL,
            "inputs": inputs,
            "output_sha256": sha256(path),
            "data": (f"{DATA}; structure {sid} (type {rec['TypeID']}, cell {rec['ParentID']}, partner {partner}), "
                     f"annotated on sections {', '.join(map(str, marked))}, notes say the identification was confirmed by a recapture tilt series; centred "
                     f"on location {loc_id} (volume X {cx:.1f} Y {cy:.1f}); sections {zs[0]}-{zs[-1]}, view "
                     f"downsample {DS}; {'; '.join(notes)}"),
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
    p.add_argument("--static", action="store_true", help="also copy to source/_static/figures/gap-junction-or-adherens")
    p.add_argument("--manifest-snippet", type=Path, default=None)
    args = p.parse_args()
    build(args.work, args.out, args.static, args.manifest_snippet)


if __name__ == "__main__":
    main()
