"""Make the landing page's images: banner, footer strip, network graph, Nornir card and the featured clip's poster.

The banner, footer and network graph come from the pictures the Viking documentation used (Viking-Net4.8
``Documentation/source``); they show the RC1 volume. The Nornir card is the still of the Viking clip
``rc1-section-overview`` (one whole RC1 section, recorded by ``viking_clips/runner.py``), cropped to 16:9 to drop
Viking's section-number column. The poster is one frame of the ``open-rc1`` clip, taken while the opening view is
held (the clip's own still is its last, closest frame, where labels are cut by the frame edge).

Each image is cropped if asked, resized for the web (at most its own width and ``--max-width``) and saved as a
progressive JPEG, lowering the quality until the file is under its size limit. Outputs go to
``source/_static/figures/landing/`` and their entries in ``media/manifest.json`` are replaced (other entries are
kept).

Usage::

    python media/scripts/landing_images.py --release-tag media-2026-12-06a

Needs Pillow, and ``imageio-ffmpeg`` (or ffmpeg on PATH) for the poster; the Nornir pyre314 venv has both.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[2]
VIKING_DOCS = Path(r"D:\src\git\Viking-Net4.8\Documentation\source")
CLIPS = Path(r"D:\Docker\Data\connectomes-docs\media\viking-clips")  # runner.py's default --out
OLD_SITE = "RC1 (pictures from the old Viking documentation site)"
RECORDED = "RC1 public volume, anonymous access (Viking --demo --record)"


@dataclass(frozen=True)
class Output:
    """One landing image: output name, source picture (or movie), width, alt text and where the data came from.

    ``crop`` is a (left, top, right, bottom) box in source pixels; ``frame_seconds`` takes that frame of a movie;
    ``max_kb`` overrides ``--max-kb``.
    """

    name: str
    source: Path
    width: int
    alt: str
    data: str = OLD_SITE
    crop: tuple[int, int, int, int] | None = None
    frame_seconds: float | None = None
    max_kb: int | None = None


OUTPUTS = [
    Output(
        "banner.jpg",
        VIKING_DOCS / "Banner_V2.jpg",
        1600,
        "Top: an electron micrograph of retina in Viking, with traced cells filled in blue, orange and green and "
        "labelled with their structure numbers. Bottom: the same kind of traced cells as 3D reconstructions on black, "
        "a green neuron with coloured synapse markers on the left and a dense network of cyan processes on the right.",
    ),
    Output(
        "footer.jpg",
        VIKING_DOCS / "Footer_V2.jpg",
        1600,
        "3D reconstructions of traced retinal neurons on black: a green neuron studded with coloured synapse markers "
        "and a dense network of cyan processes.",
    ),
    Output(
        "network.jpg",
        VIKING_DOCS / "export" / "Network_2014_11_25.png",
        1000,
        "A network graph exported from Viking on black: thousands of cyan, yellow and red edges branching from "
        "a dense centre, with fan-shaped clusters where one cell connects to many partners.",
    ),
    Output(
        "nornir-section.jpg",
        CLIPS / "rc1-section-overview-still.png",
        960,
        "One whole section of RC1 seen in Viking at low magnification: a disc of gray tissue about 250 µm across, "
        "assembled from many microscope tiles into one seamless image. Its stepped rim shows where the tiles end.",
        data=RECORDED,
        crop=(240, 200, 1680, 1010),  # 16:9 around the section; drops the section numbers and the scale label
        max_kb=150,
    ),
    Output(
        "open-rc1-poster.jpg",
        CLIPS / "open-rc1.mp4",
        1280,
        "Viking showing a field of cell bodies in RC1, each traced cell filled with a colour and labelled with its "
        "number, with cell 180 in the middle.",
        data=RECORDED,
        frame_seconds=1.5,
    ),
]


def find_ffmpeg() -> str:
    """ffmpeg on PATH, else the binary bundled with ``imageio-ffmpeg``."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    import imageio_ffmpeg  # type: ignore[import-not-found]

    return str(imageio_ffmpeg.get_ffmpeg_exe())


def read_source(out: Output) -> Image.Image:
    """The source picture, or the movie frame at ``out.frame_seconds``, as RGB."""
    if out.frame_seconds is None:
        return Image.open(out.source).convert("RGB")
    cmd = [find_ffmpeg(), "-loglevel", "error", "-ss", str(out.frame_seconds), "-i", str(out.source),
           "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"]
    png = subprocess.run(cmd, capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGB")


def sha256(path: Path) -> str:
    """Hex SHA-256 of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encode(image: Image.Image, max_kb: int) -> bytes:
    """Progressive JPEG at the highest quality from 85 down to 60 that fits in ``max_kb``."""
    data = b""
    for quality in range(85, 59, -5):
        buffer = io.BytesIO()
        image.save(buffer, "JPEG", quality=quality, optimize=True, progressive=True)
        data = buffer.getvalue()
        if len(data) <= max_kb * 1024:
            break
    return data


def build(out: Output, dest: Path, max_width: int, max_kb: int) -> Path:
    """Resize and save one image; return its path."""
    image = read_source(out)
    if out.crop:
        image = image.crop(out.crop)
    width = min(out.width, max_width, image.width)
    if width < image.width:
        image = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
    path = dest / out.name
    path.write_bytes(encode(image, out.max_kb or max_kb))
    return path


def main() -> None:
    """Parse arguments, write the images and update the manifest."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--release-tag", required=True, help="GitHub Release that will hold the files")
    parser.add_argument("--dest", type=Path, default=REPO / "source" / "_static" / "figures" / "landing")
    parser.add_argument("--manifest", type=Path, default=REPO / "media" / "manifest.json")
    parser.add_argument("--max-width", type=int, default=1600)
    parser.add_argument("--max-kb", type=int, default=250)
    args = parser.parse_args()

    args.dest.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    for out in OUTPUTS:
        path = build(out, args.dest, args.max_width, args.max_kb)
        with Image.open(path) as written:
            size = written.size
        print(f"{path.name}: {size[0]}x{size[1]}, {path.stat().st_size // 1024} KB")
        manifest["files"][f"landing/{out.name}"] = {
            "script": "media/scripts/landing_images.py",
            "inputs": [{"path": str(out.source), "sha256": sha256(out.source)}],
            "output_sha256": sha256(path),
            "data": out.data,
            "alt": out.alt,
            "release_tag": args.release_tag,
        }
    args.manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
