"""Put two recorded Viking clips side by side, labelled, as one before/after movie.

The two halves are recorded first with ``viking_clips/runner.py`` (each half its own clip YAML, same size, same steps
and captions, so their frames line up). This script reads the PNG frames from the runner's work folders, pastes them
side by side with a label over each half and a thin divider, and encodes the result with the runner's own settings
(WebM, MP4, a still, WebVTT from the right half's captions; each movie at most 3 MB). It prints entries for
``media/manifest.json``.

Run with the Nornir venv (Pillow and imageio-ffmpeg)::

    D:\\src\\git\\nornir\\venv\\pyre314\\Scripts\\python.exe media\\scripts\\before_after.py ^
        --left <work>\\why-registration-matters-before --right <work>\\why-registration-matters ^
        --left-label "Not registered" --right-label "Registered" --name why-registration-matters --out <dir> ^
        --viking <Viking.exe> --release-tag <tag>

``--left`` and ``--right`` are the runner's work folders (``--work`` of runner.py, one folder per clip), which hold
``frames\\``, ``steps.json`` and the clip JSON the runner wrote.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent / "viking_clips"))
import runner  # noqa: E402  (viking_clips/runner.py: encode, build_vtt, file_version, sha256)

SCRIPT_REL = "media/scripts/before_after.py"
CLIPS_DIR = runner.CLIPS_DIR
#: Label size: at a 420 px wide player a 1280 px frame shows at a third, so 40 px text reads as about 13 px.
FONT_PX = 40
FONTS = (r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf")
DIVIDER_PX = 4


def font() -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """A bold sans font for the labels (Segoe UI Bold, else Arial Bold, else Pillow's default)."""
    for path in FONTS:
        if Path(path).is_file():
            return ImageFont.truetype(path, FONT_PX)
    return ImageFont.load_default(FONT_PX)


def label(draw: ImageDraw.ImageDraw, text: str, x0: int, width: int, face: Any) -> None:
    """Draw ``text`` centred at the top of the half that starts at ``x0``, white on a dark box."""
    left, top, right, bottom = draw.textbbox((0, 0), text, font=face)
    pad = 12
    w, h = right - left + 2 * pad, bottom - top + 2 * pad
    bx = x0 + (width - w) // 2
    by = 14
    draw.rectangle((bx, by, bx + w, by + h), fill=(0, 0, 0))
    draw.text((bx + pad - left, by + pad - top), text, font=face, fill=(255, 255, 255))


def compose(left: Path, right: Path, out_frames: Path, left_label: str, right_label: str) -> int:
    """Write the side-by-side frames; return how many."""
    lf = sorted((left / "frames").glob("frame_*.png"))
    rf = sorted((right / "frames").glob("frame_*.png"))
    if len(lf) != len(rf) or not lf:
        raise SystemExit(f"the halves differ in frame count ({len(lf)} left, {len(rf)} right); record them from clips "
                         "with the same steps")
    if out_frames.exists():
        shutil.rmtree(out_frames)
    out_frames.mkdir(parents=True)
    face = font()
    for i, (a, b) in enumerate(zip(lf, rf), start=1):
        ia, ib = Image.open(a).convert("RGB"), Image.open(b).convert("RGB")
        if ia.size != ib.size:
            raise SystemExit(f"{a.name}: the halves differ in size ({ia.size} and {ib.size})")
        w, h = ia.size
        frame = Image.new("RGB", (2 * w, h))
        frame.paste(ia, (0, 0))
        frame.paste(ib, (w, 0))
        draw = ImageDraw.Draw(frame)
        draw.rectangle((w - DIVIDER_PX // 2, 0, w + DIVIDER_PX // 2 - 1, h), fill=(255, 255, 255))
        label(draw, left_label, 0, w, face)
        label(draw, right_label, w, w, face)
        frame.save(out_frames / f"frame_{i:06d}.png")
    return len(lf)


def main() -> None:
    """CLI entry point."""
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--left", type=Path, required=True, help="runner work folder of the left half")
    p.add_argument("--right", type=Path, required=True, help="runner work folder of the right half")
    p.add_argument("--left-label", required=True)
    p.add_argument("--right-label", required=True)
    p.add_argument("--name", required=True, help="output base name (e.g. why-registration-matters)")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--poster-frame", type=int, default=0, help="1-based frame for the still (default: the last)")
    p.add_argument("--viking", type=Path, required=True, help="the Viking.exe both halves were recorded with")
    p.add_argument("--release-tag", default=None)
    p.add_argument("--alt", required=True, help="description of the movie for the manifest")
    p.add_argument("--manifest-snippet", type=Path, default=None)
    args = p.parse_args()

    work = args.out / f"{args.name}-frames"
    frames = work / "frames"
    n = compose(args.left, args.right, frames, args.left_label, args.right_label)
    # The runner writes the clip JSON it ran as <work>/<clip name>.json.
    fps = int(json.loads((args.right / f"{args.right.name}.json").read_text(encoding="utf-8"))["fps"])
    if args.poster_frame:
        shutil.copyfile(frames / f"frame_{args.poster_frame:06d}.png", work / "poster.png")
    paths = runner.encode(runner.find_ffmpeg(), frames, fps, args.out, args.name)
    steps = json.loads((args.right / "steps.json").read_text(encoding="utf-8"))
    vtt = args.out / f"{args.name}.vtt"
    vtt.write_text(runner.build_vtt(steps, fps, n), encoding="utf-8", newline="\n")
    paths["vtt"] = vtt

    numbers, product = runner.file_version(args.viking)
    viking = {"path": str(args.viking), "version": runner.version_text(numbers), "commit": product.partition("+")[2][:8]}
    yamls = [CLIPS_DIR / f"{d.name}.yaml" for d in (args.left, args.right)]
    inputs = [{"path": str(y), "sha256": runner.sha256(y)} for y in yamls] + [viking]
    kinds = {"webm": " (VP9 WebM)", "mp4": " (H.264 MP4)", "still": " Still from the movie.",
             "vtt": " Captions in WebVTT."}
    entries = {
        f"viking-clips/{path.name}": {
            "script": SCRIPT_REL,
            "inputs": inputs,
            "output_sha256": runner.sha256(path),
            "data": runner.DATA,
            "alt": ("Movie with captions: " + args.alt + kinds[kind]) if kind in ("webm", "mp4") else args.alt + kinds[kind],
            "release_tag": args.release_tag,
        }
        for kind, path in paths.items()
    }
    text = json.dumps(entries, indent=2)
    if args.manifest_snippet:
        args.manifest_snippet.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
