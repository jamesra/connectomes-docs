"""Screenshots of a Nornir ``MosaicReport.html`` for the how-to "Read the mosaic report and decide what to fix".

Renders the report of the volume the Nornir tutorial builds (RC2 sections 695 and 696 from Nornir's test data) in
headless Microsoft Edge and crops it into PNGs: one whole section row, and close-ups of its columns. Nothing is
hand-drawn: every pixel is the report ``TEMBuild`` wrote.

One change is made before rendering, and the figure captions say so: Nornir writes ``bgcolor="None"`` on the report's
table cells, which browsers draw as a near-black background (black text on it is unreadable). The script removes that
attribute so the cells are white. Everything else is the report as written.

Run it with the docs venv (it needs Pillow)::

    python media\\scripts\\nornir_mosaic_report_figures.py --manifest-snippet <scratch>\\manifest-mosaic-report.json

Options:

* ``--volume``: the volume folder holding ``MosaicReport.html`` (default ``DEFAULT_VOLUME``). It is only read.
* ``--out-dir``: where the PNGs go (default ``D:\\Docker\\Data\\connectomes-docs\\media\\mosaic-report``).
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
from pathlib import Path

from PIL import Image

DEFAULT_VOLUME = r"D:\Docker\Data\connectomes-docs\nornir-tutorial-1732\volume"
DEFAULT_OUT = r"D:\Docker\Data\connectomes-docs\media\mosaic-report"
DEFAULT_EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
SCRIPT_REL = "media/scripts/nornir_mosaic_report_figures.py"
DATA = "Nornir test data RC2 sections 695 and 696 (the Nornir tutorial volume, built with nornir:prod)"
#: Browser window for the render, wide enough that no report column wraps.
WINDOW = (2300, 1400)
#: Crops of the raw screenshot, (left, top, right, bottom) in pixels, for the first section row (section 696).
#: Measured on the render of the tutorial volume's report at ``WINDOW``.
CROPS: dict[str, tuple[int, int, int, int]] = {
    "mosaic-report/mosaic-report-row.png": (0, 0, 2300, 652),
    "mosaic-report/mosaic-report-image-defocus.png": (0, 0, 785, 600),
    "mosaic-report/mosaic-report-drift.png": (780, 0, 1650, 630),
    "mosaic-report/mosaic-report-prune.png": (1650, 0, 2300, 360),
}
#: Figure names under source/_static/figures, alt text for each.
FIGURES: dict[str, str] = {
    "mosaic-report/mosaic-report-row.png":
        "One row of a Nornir mosaic report, for section 696. From left: the assembled section image with an "
        "Unoptimized and an Unlocked label and the range 15 - 35; a 3D plot of defocus deviation from a plane with "
        "the microscope settings below it; a plot of stage drift against dwell time and a grid of capture "
        "positions, with capture times and drift figures below; links to the manual offsets, translate settings "
        "and translate report; a histogram of tile prune scores with the threshold 400 marked. A grey notes bar "
        "runs along the bottom.",
    "mosaic-report/mosaic-report-image-defocus.png":
        "Left part of a mosaic report row for section 696: the assembled section image, grey tissue full of cell "
        "profiles, with a thin dark strip along the bottom-left edge where no tile covers; below it the labels "
        "Unoptimized, Unlocked, 15 - 35 and Gamma 1. To the right a 3D surface titled Defocus deviation from planar "
        "fit, mostly flat with a few spikes, and the settings Exposure Time 0.5 sec, Magnification 5000 X, Pixel "
        "Spacing 21.76, Spot Size 2, Target Defocus -0.5.",
    "mosaic-report/mosaic-report-drift.png":
        "Middle part of a mosaic report row for section 696: a line plot titled Stage settle time, max drift 5.42, "
        "drift in nm per second against dwell time in seconds, one line per tile, falling to about 2 to 4 nm per "
        "second; a grid of grey squares, one per capture position, in a circle; below, tables of capture timing "
        "(813 tiles, total time 5:17:14) and tile drift (average 2.22, min 0.8, max 5.42 nm per second).",
    "mosaic-report/mosaic-report-prune.png":
        "Right part of a mosaic report row for section 696: links Manual Offsets, Translate Mosaic Settings and "
        "Translate Report, and a histogram titled Threshold 400.0 of tile prune scores (counts against intensity "
        "400 to 700), with a green line at 400 and every bar to the right of it, near 650 and 700.",
}


def sha256(path: Path) -> str:
    """Return the hex SHA-256 of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def patched_report(volume: Path, work: Path) -> Path:
    """Copy the report into ``work`` with ``bgcolor="None"`` removed and a base URL pointing at the volume."""
    html = (volume / "MosaicReport.html").read_text(encoding="utf-8")
    html = html.replace(' bgcolor="None"', "")
    base = f'<base href="{volume.as_uri()}/">'
    html = html.replace("<html>", "<html>" + base, 1)
    out = work / "MosaicReport.patched.html"
    out.write_text(html, encoding="utf-8")
    return out


def render(edge: Path, page: Path, png: Path) -> None:
    """Screenshot ``page`` with headless Edge at ``WINDOW``."""
    # A profile of its own, or Edge hands the job to a running Edge and returns before the file exists.
    profile = png.parent / "edge-profile"
    subprocess.run([str(edge), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=5000",
                    f"--user-data-dir={profile}",
                    f"--window-size={WINDOW[0]},{WINDOW[1]}", f"--screenshot={png}", page.as_uri()], check=True)
    if not png.exists():
        raise SystemExit(f"Edge wrote no screenshot: {png}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--volume", type=Path, default=Path(DEFAULT_VOLUME))
    parser.add_argument("--out-dir", type=Path, default=Path(DEFAULT_OUT))
    parser.add_argument("--work-dir", type=Path, default=None)
    parser.add_argument("--edge", type=Path, default=Path(DEFAULT_EDGE))
    parser.add_argument("--manifest-snippet", type=Path, default=None)
    parser.add_argument("--release-tag", default="media-2026-12-07c")
    args = parser.parse_args()

    work = args.work_dir or Path(tempfile.mkdtemp(prefix="mosaic-report-"))
    work.mkdir(parents=True, exist_ok=True)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    raw = work / "MosaicReport.raw.png"
    render(args.edge, patched_report(args.volume, work), raw)

    entries: dict[str, dict[str, object]] = {}
    inputs = [{"path": str(args.volume / "MosaicReport.html"), "sha256": sha256(args.volume / "MosaicReport.html")}]
    with Image.open(raw) as shot:
        print(f"raw screenshot {shot.size} at {raw}")
        for name, box in CROPS.items():
            out = args.out_dir / Path(name).name
            shot.crop(box).convert("RGB").save(out, optimize=True)
            entries[name] = {"script": SCRIPT_REL, "inputs": inputs, "output_sha256": sha256(out), "data": DATA,
                             "alt": FIGURES[name], "release_tag": args.release_tag}
            print(f"{out}  {out.stat().st_size} bytes")
    if args.manifest_snippet is not None:
        args.manifest_snippet.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
