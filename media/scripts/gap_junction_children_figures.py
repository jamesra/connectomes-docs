"""Figures for "Annotate annular gap junctions and GJ Endo" and "When to use Touch": RC1 examples of the gap-junction
child types and of Touch, drawn in the registered volume's orientation as Viking shows them.

- ``annular-gap-junction.jpg``: Annular Gap Junction 123707 on AII cell 5464, section 181 (its notes: "Annular gap
  junction id confirmed" by a tilted re-imaging), and Annular Gap Junction 123699 on CBb5 cell 5623, sections 248 and
  249 (notes: "consistent with Annular Gap junction that is enclosed in endosome").
- ``gj-endo-bud.jpg``: GJ Endo 164651 on AII cell 6153, sections 295 to 297, beside gap junction 29520 on the same
  cell: the junction's membrane bulging into the cell as a pocket that is still open to the surface.
- ``touch.jpg``: Touch 121216 / 121217 (CBb5 485, CBb3n 6155), sections 218 to 220 (notes: "Touch confirmed, no GJ,
  and no obvious density"), and Touch 124062 / 124063 (cells 57353 and 5464), sections 188 to 190 (notes: "Touch
  confirmed - no gap junction").

The script stops if a note no longer says what the page relies on. The views are cut as in
``small_structure_figures.py`` (each section's volume-to-mosaic map fitted by least squares from the circles near the
view; tiles from the public tile server; Viking's Auto contrast). Fit residuals are printed and stored in the
manifest's ``data``. Annotations are only read.

Usage (Nornir venv ``venv\\pyre314``: Pillow, numpy, scipy, matplotlib)::

    python media/scripts/gap_junction_children_figures.py --work <dir> --out <dir> [--static] [--manifest-snippet <json>]

``--work`` keeps the downloaded tiles and VikingXML between runs. ``--static`` also copies the outputs to
``source/_static/figures/gap-junction-children/``, where ``scripts/fetch_media.py`` puts them, for a local build.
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

SCRIPT_REL = "media/scripts/gap_junction_children_figures.py"
GROUP = "gap-junction-children"
STATIC = ROOT / "source" / "_static" / "figures" / GROUP
DATA = "RC1 public tiles (crushed Tileset) and RC1 OData, read 2026-12-06"
RELEASE_TAG = "media-2026-12-08a"
PANEL = 400
GAP = 8
DS = 0.6

#: Each figure: key, alt text, and its rows. A row is (structure, note text that must be in its Notes or "",
#: location whose volume position centres the row, sections, panel label).
FIGURES = [
    ("annular-gap-junction",
     "Three electron micrographs from RC1, yellow ticks pointing at the centre of each. Left, section 181: a small "
     "round profile inside a process, about a tenth of a micrometre across, with a thick dark wall and a pale "
     "centre. Middle and right, sections 248 and 249 at another place: a similar dark-walled ring, its wall "
     "doubled, sitting inside a larger pale vacuole among synaptic vesicles.",
     [(123707, "confirmed", 1260736, [181], "AnGJ"),
      (123699, "consistent with Annular", 1260611, [248, 249], "AnGJ")]),
    ("gj-endo-bud",
     "Three electron micrographs of the same place on RC1 sections 295 to 297, yellow ticks pointing at the centre. "
     "On 295 a membrane between two processes runs across the view. On 296, labelled GJe, that dark membrane "
     "bulges up into the upper process as a round pocket whose neck is still joined to the cell surface. On 297, "
     "also labelled GJe, the membrane is flat again at the centre, with a dark-walled ring above and to the right.",
     [(164651, "", 1413126, [295, 296, 297], "GJe")]),
    ("touch",
     "Six electron micrographs from RC1 in two rows of three, yellow ticks pointing at the centre. Top row, sections "
     "218 to 220: where three vesicle-filled processes meet, the membranes at the centre run close together and, "
     "on 219, labelled Y, look a little darker, like a junction seen at a slant. Bottom row, sections 188 to 190: "
     "two processes run side by side and their membranes stay close along a long stretch, labelled Y on 189, as "
     "thin lines without a dark plaque.",
     [(121216, "Touch confirmed", 1229322, [218, 219, 220], "Y"),
      (124062, "Touch confirmed", 1262481, [188, 189, 190], "Y")]),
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

    for key, alt, rows in FIGURES:
        panels: list[Image.Image] = []
        urls: list[str] = []
        notes: list[str] = []
        described: list[str] = []
        for sid, must, loc_id, zs, label in rows:
            rec = get(f"Structures({sid})?$select=TypeID,ParentID,Notes")
            if must and must not in (rec.get("Notes") or ""):
                raise SystemExit(f"structure {sid}'s notes no longer say {must!r}: {rec.get('Notes')!r}")
            loc = get(f"Locations({loc_id})?$select=ParentID,VolumeX,VolumeY,Z")
            if int(loc["ParentID"]) != sid:
                raise SystemExit(f"location {loc_id} is no longer on structure {sid}: {loc}")
            cx, cy = float(loc["VolumeX"]), float(loc["VolumeY"])
            marked = sorted({int(q["Z"]) for q in
                             odata("$filter=" + urllib.parse.quote(f"ParentID eq {sid}") + "&$select=Z")})
            described.append(f"structure {sid} (type {rec['TypeID']}, cell {rec['ParentID']}) annotated on sections "
                             f"{', '.join(map(str, marked))}, notes {(rec.get('Notes') or '').strip()[:160]!r}, "
                             f"centred on location {loc_id} (volume X {cx:.1f} Y {cy:.1f})")
            for z in zs:
                fit = fit_section(z, cx, cy)
                print(f"{key} {sid} section {z}: {fit.n} circles, residual median {fit.median:.1f} px, "
                      f"largest {fit.worst:.1f} px")
                notes.append(f"{sid} section {z} map from {fit.n} circles, residual median {fit.median:.1f} px "
                             f"max {fit.worst:.1f} px")
                panel = render(level_for(volume, host, z, max(DS, 1.0)), fit, cx, cy, DS, PANEL, 1.0, tiles, urls)
                d = ImageDraw.Draw(panel)
                ticks(d, PANEL, gap=46, length=26)
                boxed_text(d, (12, 10), f"{z}" + (f"  {label}" if z in marked else ""), LABEL_PX - 8)
                if not panels:
                    small_bar(d, PANEL, DS, 200)
                panels.append(panel)
            # a row of fewer than three panels is followed by the next example in the same row
        n_rows = (len(panels) + 2) // 3
        grid = Image.new("RGB", (PANEL * 3 + GAP * 2, PANEL * n_rows + GAP * (n_rows - 1)), (255, 255, 255))
        for i, panel in enumerate(panels):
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
            "data": f"{DATA}; {'; '.join(described)}; view downsample {DS}; {'; '.join(notes)}",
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
    p.add_argument("--static", action="store_true", help="also copy to source/_static/figures/gap-junction-children")
    p.add_argument("--manifest-snippet", type=Path, default=None)
    args = p.parse_args()
    build(args.work, args.out, args.static, args.manifest_snippet)


if __name__ == "__main__":
    main()
