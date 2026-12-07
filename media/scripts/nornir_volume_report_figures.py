"""Figures for the how-to "Find bad section pairs": a ``VolumeReport.html`` row and a pair's overlay and difference.

Uses the volume the Nornir tutorial builds (RC2 sections 695 and 696 from Nornir's test data):

* ``volume-report/volume-report-rows.png``: the two section rows of ``VolumeReport.html``, rendered in headless
  Microsoft Edge and cropped to the first two image columns (the registered image and the section's own mosaic).
  The volume is built with Nornir 1.7.34, which no longer writes the ``bgcolor="None"`` cell attribute that
  browsers draw near-black, so the report is rendered as written (the copy only gets a ``<base>`` element).
* ``volume-report/pair-overlay-diff.png``: the ``overlay_`` and ``diff_`` images ``AssembleStosOverlays`` wrote for
  pair 696-695 in ``TEM/Grid32``, side by side, enlarged 2x with nearest-neighbour sampling. Nothing else is
  changed.

Run it with the docs venv (it needs Pillow)::

    python media\\scripts\\nornir_volume_report_figures.py --manifest-snippet <scratch>\\manifest-volume-report.json

Options:

* ``--volume``: the volume folder (default ``DEFAULT_VOLUME``). It is only read.
* ``--out-dir``: where the PNGs go (default ``D:\\Docker\\Data\\connectomes-docs\\media\\volume-report``).
* ``--work-dir``: scratch folder for the patched HTML and the raw screenshot (default: a temporary folder).
* ``--edge``: path of ``msedge.exe``.
* ``--manifest-snippet``: a JSON file to write this script's ``media/manifest.json`` entries to (merge them by hand).
* ``--release-tag``: the release the PNGs are uploaded to, written into the entries.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tempfile
import time
from pathlib import Path

from PIL import Image

DEFAULT_VOLUME = r"D:\Docker\Data\connectomes-docs\nornir-tutorial-1734\volume"
DEFAULT_OUT = r"D:\Docker\Data\connectomes-docs\media\volume-report"
DEFAULT_EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
SCRIPT_REL = "media/scripts/nornir_volume_report_figures.py"
DATA = "Nornir test data RC2 sections 695 and 696 (the Nornir tutorial volume, built with nornir:prod 1.7.34)"
PAIR = "696-695_ctrl-TEM_Leveled_map-TEM_Leveled"
#: Browser window for the render.
WINDOW = (2300, 1600)
#: Alt text of each figure, by name under source/_static/figures.
FIGURES: dict[str, str] = {
    "volume-report/volume-report-rows.png":
        "Two rows of a Nornir volume report, for sections 696 (top) and 695 (bottom). Each row has the section "
        "number, then a column captioned Registered_TEM.Leveled with the section's image in volume space, then a "
        "column captioned TEM.Leveled with the section's own mosaic image. Under each image are a lock label "
        "(Unlocked), the display range and a tiles label: Unoptimized (Quantized) under the registered image, "
        "Optimized (Quantized) under the mosaic. The registered image of 696 is turned a few degrees, with grey corners "
        "where it does not cover the frame; the registered image of 695, the centre section, is not turned.",
    "volume-report/pair-overlay-diff.png":
        "Left: the overlay image of section pair 696-695 at downsample 32, section 696 in magenta over section 695 "
        "in green. Where both sections have tissue the image is grey with a green tint and only small magenta and "
        "green fringes, so the membranes line up; a strip along the right and bottom edges is pure green, where "
        "only section 695 has tissue. Right: the difference image of the same pair, dark where the sections agree, "
        "with faint bright membrane lines, and bright in the strip only one section covers.",
}


def sha256(path: Path) -> str:
    """Return the hex SHA-256 of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def patched_report(volume: Path, work: Path) -> Path:
    """Copy the report into ``work`` with a base URL pointing at the volume."""
    html = (volume / "VolumeReport.html").read_text(encoding="utf-8")
    html = html.replace("<html>", f'<html><base href="{volume.as_uri()}/">', 1)
    out = work / "VolumeReport.patched.html"
    out.write_text(html, encoding="utf-8")
    return out


def render(edge: Path, page: Path, png: Path) -> None:
    """Screenshot ``page`` with headless Edge at ``WINDOW``."""
    # A profile of its own, or Edge hands the job to a running Edge and returns before the file exists.
    profile = png.parent / "edge-profile"
    subprocess.run([str(edge), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=5000",
                    f"--user-data-dir={profile}",
                    f"--window-size={WINDOW[0]},{WINDOW[1]}", f"--screenshot={png}", page.as_uri()], check=True)
    for _ in range(50):
        if png.exists():
            return
        time.sleep(0.2)
    raise SystemExit(f"Edge wrote no screenshot: {png}")


def rows_box(shot: Image.Image) -> tuple[int, int, int, int]:
    """Crop box around the report's first two image columns of both rows: up to the defocus plots' left edge."""
    return (0, 0, ROWS_RIGHT, min(shot.height, ROWS_BOTTOM))


#: Right edge of the TEM.Leveled column and bottom of the second row, measured on the render at ``WINDOW``.
ROWS_RIGHT = 712
ROWS_BOTTOM = 1080


def overlay_diff(volume: Path, out: Path) -> list[Path]:
    """Write the pair's overlay and difference images side by side, enlarged 2x; return the inputs."""
    group = volume / "TEM" / "Grid32"
    inputs = [group / f"overlay_{PAIR}.png", group / f"diff_{PAIR}.png"]
    images = [Image.open(p).convert("RGB") for p in inputs]
    gap = 16
    width = sum(2 * im.width for im in images) + gap
    height = max(2 * im.height for im in images)
    sheet = Image.new("RGB", (width, height), "white")
    x = 0
    for im in images:
        sheet.paste(im.resize((2 * im.width, 2 * im.height), Image.NEAREST), (x, 0))
        x += 2 * im.width + gap
    sheet.save(out, optimize=True)
    return inputs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--volume", type=Path, default=Path(DEFAULT_VOLUME))
    parser.add_argument("--out-dir", type=Path, default=Path(DEFAULT_OUT))
    parser.add_argument("--work-dir", type=Path, default=None)
    parser.add_argument("--edge", type=Path, default=Path(DEFAULT_EDGE))
    parser.add_argument("--manifest-snippet", type=Path, default=None)
    parser.add_argument("--release-tag", default="media-2026-12-07h")
    args = parser.parse_args()

    work = args.work_dir or Path(tempfile.mkdtemp(prefix="volume-report-"))
    work.mkdir(parents=True, exist_ok=True)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    entries: dict[str, dict[str, object]] = {}

    raw = work / "VolumeReport.raw.png"
    render(args.edge, patched_report(args.volume, work), raw)
    name = "volume-report/volume-report-rows.png"
    out = args.out_dir / Path(name).name
    with Image.open(raw) as shot:
        print(f"raw screenshot {shot.size} at {raw}")
        shot.crop(rows_box(shot)).convert("RGB").save(out, optimize=True)
    report = args.volume / "VolumeReport.html"
    entries[name] = {"script": SCRIPT_REL, "inputs": [{"path": str(report), "sha256": sha256(report)}],
                     "output_sha256": sha256(out), "data": DATA, "alt": FIGURES[name],
                     "release_tag": args.release_tag}
    print(f"{out}  {out.stat().st_size} bytes")

    name = "volume-report/pair-overlay-diff.png"
    out = args.out_dir / Path(name).name
    inputs = overlay_diff(args.volume, out)
    entries[name] = {"script": SCRIPT_REL, "inputs": [{"path": str(p), "sha256": sha256(p)} for p in inputs],
                     "output_sha256": sha256(out), "data": DATA, "alt": FIGURES[name],
                     "release_tag": args.release_tag}
    print(f"{out}  {out.stat().st_size} bytes")

    if args.manifest_snippet is not None:
        args.manifest_snippet.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
