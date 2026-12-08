"""Figures for the tutorial "Build your first volume with Nornir".

Reads the volume the tutorial builds (RC2 sections 695 and 696 from Nornir's test data, four SerialEM tiles each,
built with ``TEMImport``, ``TEMBuild`` and ``TEMAlign`` in the ``nornir:prod`` image) and writes three PNGs: a raw
tile, the two assembled sections, and the pair before and after registration (the "after" panel is the pair as
``TEMAlign`` exported it to ``Registered/``, Nornir 1.7.32 or later). Nothing is hand-drawn: every pixel comes from the
tutorial's own build.

Run it with a Python that has ``nornir_imageregistration`` installed (for example Nornir's ``pyre314`` venv)::

    D:\\src\\git\\nornir\\venv\\pyre314\\Scripts\\python.exe media\\scripts\\nornir_tutorial_figures.py

Options:

* ``--tutorial-dir``: the tutorial's folder, holding ``capture`` and ``volume`` (default ``DEFAULT_TUTORIAL_DIR``).
* ``--out-dir``: where the PNGs go (default ``D:\\Docker\\Data\\connectomes-docs\\media\\nornir-tutorial``).
* ``--static-dir``: copies of the PNGs the page uses, each only if under 300 KB.
* ``--manifest-snippet``: a JSON file to write this script's ``media/manifest.json`` entries to (merge them by hand).
* ``--release-tag``: the release the PNGs are uploaded to, written into the entries.

Drawing helpers (panels, contrast stretch, overlay, warping) come from ``nornir_pipeline_figures.py`` beside this
script.
"""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from nornir_pipeline_figures import (
    PANEL_WIDTH, STATIC_LIMIT_BYTES, Figure, Panel, compose, crop_center, load_gray, magenta_green, pad_to,
    save_small_png, sha256, to_pil,
)

DEFAULT_TUTORIAL_DIR = r"D:\Docker\Data\connectomes-docs\nornir-tutorial-1732"
SCRIPT_REL = "media/scripts/nornir_tutorial_figures.py"
#: Control and mapped section of the tutorial's one registered pair.
CONTROL, MAPPED = "0695", "0696"
#: Downsample of the assembled images shown as mosaics.
LEVEL = 16
#: Downsample of TEMAlign's ``Registered/`` export (ExportImages -Downsample 32).
REGISTERED_LEVEL = 32
#: Side of the full-resolution crop of the raw tile, in camera pixels (about 1.3 um at 2.18 nm per pixel).
RAW_CROP = 600


def leveled(volume: Path, section: str, level: int = LEVEL) -> Path:
    """The assembled, contrast-mapped image of a section at ``level``."""
    return volume / "TEM" / section / "TEM" / "Leveled" / "Images" / f"{level:03d}" / f"{section}_TEM_Leveled.png"


def fig_raw_tile(tutorial: Path) -> Figure:
    """One raw SerialEM tile, whole and as a full-resolution crop."""
    tile = tutorial / "capture" / str(int(CONTROL)) / "10000.tif"
    arr = load_gray(tile)
    crop = crop_center(arr, (arr.shape[0] / 2, arr.shape[1] / 2), (RAW_CROP, RAW_CROP))
    return Figure(
        "tutorial-raw-tile",
        [Panel("One raw tile", to_pil(arr)), Panel("Its centre, full size", to_pil(crop))],
        [tile],
    )


def fig_mosaics(volume: Path) -> Figure:
    """The two assembled sections side by side, each in its own mosaic space."""
    cpath, mpath = leveled(volume, CONTROL), leveled(volume, MAPPED)
    return Figure(
        "tutorial-mosaics",
        [Panel(f"Section {int(CONTROL)}", to_pil(load_gray(cpath))),
         Panel(f"Section {int(MAPPED)}", to_pil(load_gray(mpath)))],
        [cpath, mpath],
    )


def overlay_crop(a: NDArray[np.float32], b: NDArray[np.float32]) -> NDArray[np.float32]:
    """Magenta/green overlay of the central square of two images of the same shape."""
    side = min(a.shape) * 2 // 3
    center = (a.shape[0] / 2, a.shape[1] / 2)
    return magenta_green(crop_center(a, center, (side, side)), crop_center(b, center, (side, side)))


def registered(volume: Path, section: str) -> Path:
    """The section as TEMAlign exported it to ``Registered/``, in volume space at ``REGISTERED_LEVEL``."""
    return volume / "Registered" / f"{section}_Registered_TEM_Leveled.png"


def fig_registered_pair(volume: Path) -> Figure:
    """The pair as a magenta/green overlay before registration and as TEMAlign exported it, registered."""
    cpath, mpath = leveled(volume, CONTROL, REGISTERED_LEVEL), leveled(volume, MAPPED, REGISTERED_LEVEL)
    rc_path, rm_path = registered(volume, CONTROL), registered(volume, MAPPED)
    c = load_gray(cpath)
    before = pad_to(load_gray(mpath), c.shape)
    rc, rm = load_gray(rc_path), load_gray(rm_path)
    return Figure(
        "tutorial-registered-pair",
        [Panel("Before registration", to_pil(overlay_crop(c, before))),
         Panel("After registration", to_pil(overlay_crop(rc, rm)))],
        [cpath, mpath, rc_path, rm_path],
    )


def main() -> None:
    """Build the figures and write the PNGs and manifest entries."""
    repo = Path(__file__).resolve().parents[2]
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--tutorial-dir", type=Path, default=Path(DEFAULT_TUTORIAL_DIR))
    p.add_argument("--out-dir", type=Path, default=Path(r"D:\Docker\Data\connectomes-docs\media\nornir-tutorial"))
    p.add_argument("--static-dir", type=Path, default=repo / "source" / "_static" / "figures" / "nornir-tutorial")
    p.add_argument("--manifest-snippet", type=Path, default=None)
    p.add_argument("--release-tag", default=None)
    args = p.parse_args()

    volume = args.tutorial_dir / "volume"
    figures = [fig_raw_tile(args.tutorial_dir), fig_mosaics(volume), fig_registered_pair(volume)]
    args.out_dir.mkdir(parents=True, exist_ok=True)
    entries: dict[str, dict] = {}
    for fig in figures:
        path = args.out_dir / f"{fig.name}.png"
        save_small_png(compose(fig.panels, PANEL_WIDTH), path)
        size = path.stat().st_size
        if size < STATIC_LIMIT_BYTES:
            args.static_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, args.static_dir / path.name)
        print(f"{path} {size} bytes{'' if size < STATIC_LIMIT_BYTES else ' (too large, not copied)'}")
        entries[f"nornir-tutorial/{path.name}"] = {
            "script": SCRIPT_REL,
            "inputs": [{"path": str(i), "sha256": sha256(i)} for i in fig.inputs],
            "output_sha256": sha256(path),
            "data": "Nornir test data RC2_4Square sections 695-696 (tutorial build, nornir:prod 1.7.32)",
            "release_tag": args.release_tag,
        }
    if args.manifest_snippet is not None:
        args.manifest_snippet.parent.mkdir(parents=True, exist_ok=True)
        args.manifest_snippet.write_text(json.dumps({"files": entries}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
