"""Figure for "Place boundary markers for a layer": where RC1's two IPL border types have markers, seen from above.

``boundary-markers/marker-coverage.png``: one map per border (INL-IPL Boundary, IPL-GCL Boundary), volume X and Y in
µm. Each marker the depth fit uses is a dot coloured by its section; markers the fit leaves out are black crosses.
Grey shading marks ground more than ``FAR_UM`` from every used marker of that border, where the depth surface is
extrapolated: the threshold the stratification page reports as ``FarFromMarkers %``. The markers and the fit come
from ``ipl_depth.py`` (``load_ipl``), so the figure shows exactly what the depth analyses read. Annotations are only
read.

Usage (any venv with numpy, pandas, requests, matplotlib)::

    python media/scripts/boundary_marker_coverage.py --out <dir> [--static] [--manifest-snippet <json>]

``--static`` also copies the PNG to ``source/_static/figures/boundary-markers/``, where ``scripts/fetch_media.py``
puts it, for a local build.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ipl_depth import BOUNDARIES, load_ipl  # noqa: E402

ROOT = HERE.parent.parent
SCRIPT_REL = "media/scripts/boundary_marker_coverage.py"
GROUP = "boundary-markers"
NAME = "marker-coverage.png"
STATIC = ROOT / "source" / "_static" / "figures" / GROUP
RELEASE_TAG = "media-2026-12-08h"
#: Distance (µm, in X and Y) beyond which a point counts as far from the markers; as in stratification.py.
FAR_UM = 20.0
#: Grid step (µm) for the shading.
STEP_UM = 1.0


def sha256(path: Path) -> str:
    """SHA-256 hex of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(out: Path, static: bool, snippet: Path | None) -> None:
    """Fit both borders, draw the two maps, and write the manifest entry."""
    ipl = load_ipl()
    surfaces = [ipl.inl, ipl.gcl]
    sx, sy, _ = ipl.scale
    every = np.vstack([np.column_stack([s.markers["VolumeX"] * sx, s.markers["VolumeY"] * sy]) / 1000
                       for s in surfaces])
    lo = np.floor(every.min(axis=0) / 10) * 10 - 10
    hi = np.ceil(every.max(axis=0) / 10) * 10 + 10
    gx, gy = np.meshgrid(np.arange(lo[0], hi[0] + STEP_UM, STEP_UM), np.arange(lo[1], hi[1] + STEP_UM, STEP_UM))
    grid = np.column_stack([gx.ravel(), gy.ravel()])
    zmin = min(int(s.markers["Z"].min()) for s in surfaces)
    zmax = max(int(s.markers["Z"].max()) for s in surfaces)

    plt.rcParams.update({"font.size": 12})
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 6.2), sharex=True, sharey=True, constrained_layout=True)
    described = []
    for ax, surface in zip(axes, surfaces):
        far = surface.nearest_marker_um(grid).reshape(gx.shape) > FAR_UM
        ax.contourf(gx, gy, far.astype(float), levels=[0.5, 1.5], colors=["#d9d9d9"])
        used = surface.markers[surface.markers["Used"]]
        left = surface.markers[~surface.markers["Used"]]
        dots = ax.scatter(surface.xyz[:, 0], surface.xyz[:, 1], c=used["Z"].to_numpy(), cmap="viridis",
                          vmin=zmin, vmax=zmax, s=14, edgecolors="none")
        if len(left):
            ax.scatter(left["VolumeX"] * sx / 1000, left["VolumeY"] * sy / 1000, marker="x", c="black", s=60,
                       linewidths=2)
        name = BOUNDARIES[surface.name]
        ax.set_title(name)
        ax.set_xlabel("Volume X (µm)")
        ax.set_aspect("equal")
        ax.invert_yaxis()  # Viking draws Y downwards
        described.append(f"{name}: {len(used)} markers used, {len(left)} left out, on sections "
                         f"{int(surface.markers['Z'].min())} to {int(surface.markers['Z'].max())} "
                         f"({surface.markers['Z'].nunique()} sections)")
    axes[0].set_ylabel("Volume Y (µm)")
    fig.colorbar(dots, ax=axes, shrink=0.8, label="Section")
    out.mkdir(parents=True, exist_ok=True)
    path = out / NAME
    fig.savefig(path, dpi=110)
    plt.close(fig)
    print("\n".join(described))
    print(f"{path} {path.stat().st_size} bytes")

    alt = ("Two maps of RC1 seen from above, volume X and Y in micrometres, one per border, each showing a round "
           "area about 250 micrometres across. Left, INL-IPL Boundary: dots, coloured by section, purple to "
           "blue-green (sections about 20 to 185), are spread evenly over the whole round area, a few to about 15 "
           "micrometres apart. Right, IPL-GCL Boundary: dots, green to yellow (sections about 240 to 370), cover "
           "the same round area, denser and partly in rows. In both, grey shading marks ground more than "
           f"{FAR_UM:.0f} micrometres from every marker: only the corners outside the round area. Black crosses "
           "mark markers the depth fit leaves out: two on the left lie outside the area, one on the right lies "
           "among the others but on a far-off section.")
    inputs = [{"path": str(p), "sha256": sha256(p)}
              for p in [Path(__file__).resolve(), HERE / "ipl_depth.py", HERE / "compare_cell_class.py"]]
    entry = {
        f"{GROUP}/{NAME}": {
            "script": SCRIPT_REL,
            "inputs": inputs,
            "output_sha256": sha256(path),
            "data": (f"RC1 public OData, Scale(), StructureTypes, every Location of INL-IPL Boundary and IPL-GCL "
                     f"Boundary structures, read {date.today().isoformat()} (python boundary_marker_coverage.py); "
                     + "; ".join(described)),
            "alt": alt,
            "release_tag": RELEASE_TAG,
        }
    }
    if static:
        STATIC.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, STATIC / NAME)
    if snippet:
        snippet.write_text(json.dumps(entry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    """CLI entry point."""
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--static", action="store_true", help=f"also copy to source/_static/figures/{GROUP}")
    p.add_argument("--manifest-snippet", type=Path, default=None)
    args = p.parse_args()
    build(args.out, args.static, args.manifest_snippet)


if __name__ == "__main__":
    main()
