"""Figure for the how-to "Read the stos warp-metric heat maps": the warp metric of one section pair, two passes.

Uses the volume the Nornir tutorial builds (RC2 sections 695 and 696 from Nornir's test data, built with
nornir:prod 1.7.34). It is only read.

* ``warp-metrics/warp-grid32-grid16.png``: for pair 696-695, the warp metric that ``CalculateStosGroupWarpMetrics``
  draws, for the ``Grid32`` pair (left) and the ``Grid16`` pair (right), over section 696's assembled ``Leveled``
  image at downsample 16, on one colour scale in degrees. The metric is Nornir's own
  ``nornir_imageregistration.transforms.metrics.TriangleVertexAngleDelta``: for each control point, the largest
  change of any corner angle of the triangles that meet there, between the two sections. It is drawn the way
  ``TransformWarpView.GenerateWarpImage`` draws it (Gouraud-shaded triangles at the control points in the mapped
  section's space), but in degrees and on a shared scale, over the tissue. Control points are marked with dots.

Run it with a Python that has ``nornir_imageregistration`` and matplotlib (for example Nornir's ``pyre314`` venv)::

    D:\\src\\git\\nornir\\venv\\pyre314\\Scripts\\python.exe media\\scripts\\nornir_warp_metric_figures.py --manifest-snippet <scratch>\\manifest-warp-metrics.json

Options:

* ``--volume``: the volume folder (default ``DEFAULT_VOLUME``).
* ``--out-dir``: where the PNG goes (default ``DEFAULT_OUT``).
* ``--manifest-snippet``: a JSON file to write this script's ``media/manifest.json`` entry to (merge it by hand).
* ``--release-tag``: the release the PNG is uploaded to, written into the entry.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import nornir_imageregistration  # noqa: E402
from nornir_imageregistration.transforms import factory  # noqa: E402
from nornir_imageregistration.transforms.metrics import TriangleVertexAngleDelta  # noqa: E402

DEFAULT_VOLUME = r"D:\Docker\Data\connectomes-docs\nornir-tutorial-1734\volume"
DEFAULT_OUT = r"D:\Docker\Data\connectomes-docs\media\warp-metrics"
SCRIPT_REL = "media/scripts/nornir_warp_metric_figures.py"
DATA = "Nornir test data RC2 sections 695 and 696 (the Nornir tutorial volume, built with nornir:prod 1.7.34)"
PAIR = "696-695_ctrl-TEM_Leveled_map-TEM_Leveled"
NAME = "warp-metrics/warp-grid32-grid16.png"
#: (StosGroup folder, downsample of its .stos) for each panel, left to right.
GROUPS: list[tuple[str, int]] = [("Grid32", 32), ("Grid16", 16)]
#: Downsample of the background image of section 696.
IMAGE_DOWNSAMPLE = 16
ALT = ("Two panels of the same image of section 696, a gray field of cell membranes and organelles, with a "
       "colour wash over it and the control points of the section-pair transform as small white dots. Left, "
       "labelled Grid32: a three by three grid of points and a uniformly dark purple wash, near zero degrees "
       "everywhere. Right, labelled Grid16: a four by four grid of points and a green wash over most of "
       "the section, brightest yellow-green left of centre in the lower half, at about 1.6 degrees, and bluer at "
       "the upper left edge and the right-hand corners. One colour bar for both panels runs from 0 to 2 degrees.")


def sha256(path: Path) -> str:
    """Return the hex SHA-256 of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def warp_metric(stos_path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return the mapped-section points (Y, X), the triangles and the per-point metric in degrees of a .stos."""
    stos = nornir_imageregistration.StosFile.Load(str(stos_path))
    transform = factory.LoadTransform(stos.Transform, 1)
    deltas = TriangleVertexAngleDelta(transform)
    metric = np.degrees(np.asarray([np.max(d) for d in deltas]))
    points = nornir_imageregistration.EnsureNumpyArray(transform.SourcePoints)
    triangles = nornir_imageregistration.EnsureNumpyArray(transform.FixedTriangles)
    return points, triangles, metric


def draw(volume: Path, out: Path) -> list[Path]:
    """Draw the two panels into ``out``; return the input files."""
    image_path = volume / "TEM" / "0696" / "TEM" / "Leveled" / "Images" / f"{IMAGE_DOWNSAMPLE:03d}" / "0696_TEM_Leveled.png"
    background = np.asarray(Image.open(image_path).convert("L"))
    inputs = [image_path]
    panels = []
    for group, downsample in GROUPS:
        stos_path = volume / "TEM" / group / f"{PAIR}.stos"
        inputs.append(stos_path)
        points, triangles, metric = warp_metric(stos_path)
        points = points * (downsample / IMAGE_DOWNSAMPLE)
        panels.append((group, points, triangles, metric))
        print(f"{group}: {len(metric)} control points, metric max {metric.max():.4g} deg, "
              f"median {np.median(metric):.4g} deg")

    vmax = max(2.0, float(np.ceil(max(p[3].max() for p in panels))))
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.2), dpi=120, layout="constrained")
    tpc = None
    for ax, (group, points, triangles, metric) in zip(axes, panels):
        ax.imshow(background, cmap="gray", origin="upper")
        tpc = ax.tripcolor(points[:, 1], points[:, 0], triangles, metric, vmin=0, vmax=vmax, shading="gouraud",
                           alpha=0.55, cmap="viridis")
        ax.plot(points[:, 1], points[:, 0], "o", color="white", markersize=3)
        ax.set_xlim(-0.5, background.shape[1] - 0.5)
        ax.set_ylim(background.shape[0] - 0.5, -0.5)
        ax.set_title(f"{group}: largest {metric.max():.2g}°", fontsize=11)
        ax.axis("off")
    cbar = fig.colorbar(tpc, ax=axes, shrink=0.85)
    cbar.set_label("Largest corner-angle change at the point (degrees)")
    fig.savefig(out)
    plt.close(fig)
    return inputs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--volume", type=Path, default=Path(DEFAULT_VOLUME))
    parser.add_argument("--out-dir", type=Path, default=Path(DEFAULT_OUT))
    parser.add_argument("--manifest-snippet", type=Path, default=None)
    parser.add_argument("--release-tag", default="media-2026-12-07k")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    out = args.out_dir / Path(NAME).name
    inputs = draw(args.volume, out)
    print(f"{out}  {out.stat().st_size} bytes")
    entry = {NAME: {"script": SCRIPT_REL, "inputs": [{"path": str(p), "sha256": sha256(p)} for p in inputs],
                    "output_sha256": sha256(out), "data": DATA, "alt": ALT, "release_tag": args.release_tag}}
    if args.manifest_snippet is not None:
        args.manifest_snippet.write_text(json.dumps(entry, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
