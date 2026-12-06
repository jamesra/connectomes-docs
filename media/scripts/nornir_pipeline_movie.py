# To regenerate (from D:\src\git\connectomes-docs; the build is read from NORNIR_DOCS_TESTBUILD, default below):
#   set NORNIR_DOCS_TESTBUILD=D:\nornir-test-output\TestIDocBuild   (optional; this is the default)
#   D:\src\git\nornir\venv\pyre314\Scripts\python.exe media\scripts\nornir_pipeline_figures.py
#   D:\src\git\nornir\venv\pyre314\Scripts\python.exe media\scripts\nornir_pipeline_movie.py --manifest-snippet <file.json>
# Figures write the 7 PNGs and update media/manifest.json; the movie writes webm, mp4, still and vtt, and its manifest
# entries go to the snippet file (merge them into media/manifest.json). Raw tiles come from D:\nornir-testdata.
"""Captioned movie "What the Nornir TEM pipeline does to the images", one stage after another.

Takes the before/after ``Panel`` frames from ``nornir_pipeline_figures.build_figures()`` (the same Nornir test data and
transforms as the page's figures; nothing is drawn by hand), cross-fades before to after for each of eight stages, and
burns a plain-words caption above the image. Writes, into ``--out-dir``:

* ``nornir-pipeline.webm`` (VP9) and ``nornir-pipeline.mp4`` (H.264), no audio;
* ``nornir-pipeline-still.png``, the poster and fallback image (the last stage, after the fade);
* ``nornir-pipeline.vtt``, the same captions as WebVTT for the player's caption button;
* ``nornir-pipeline.manifest.json`` (only with ``--manifest-snippet``), entries ready to paste into
  ``media/manifest.json``.

Run it with the Python that has ``nornir_imageregistration`` installed (Nornir's ``pyre314`` venv), after the figure
script's test build exists::

    D:\\src\\git\\nornir\\venv\\pyre314\\Scripts\\python.exe media\\scripts\\nornir_pipeline_movie.py

ffmpeg is found on ``PATH``, else through ``imageio-ffmpeg`` (``pip install imageio-ffmpeg`` in that venv).

Layout at 800 x 832 px: a caption band in 30 px type, a header line (step and name), the image, then blank space the player controls cover (the page shows the
video at 100 % width, so it stays at least 24 px-equivalent down to a 420 px wide phone screen at 800 px width).
Meaning is carried by words and position, not by red or green; the magenta/green overlay of the figures is kept.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nornir_pipeline_figures import Data, Figure, Panel, build_figures, sha256  # noqa: E402

DEFAULT_BUILD_DIR = r"D:\nornir-test-output\TestIDocBuild"  # durable build of the Nornir TestIDocBuild test
SCRIPT_REL = "media/scripts/nornir_pipeline_movie.py"
#: Output base name (without extension).
BASE = "nornir-pipeline"
#: Frame size in pixels. Both even, as H.264 4:2:0 needs.
WIDTH, HEIGHT = 800, 832
CAPTION_H = 160  # caption band above the picture (4 lines); the player's controls cover the bottom instead
HEADER_H = 52
IMAGE_H = 548
CAPTION_SIZE = 30
HEADER_SIZE = 28
FPS = 15
#: Seconds per stage: still before, cross-fade, still after.
HOLD_BEFORE, FADE, HOLD_AFTER = 1.0, 1.0, 2.2
STAGE_SECONDS = HOLD_BEFORE + FADE + HOLD_AFTER
MAX_BYTES = 5 * 1024 * 1024
DATA = "Nornir test data RC2_4Square (TestIDocBuild output)"


@dataclass
class Stage:
    """One stage of the movie: which two panels to fade between, and what to say."""

    figure: str  # Figure.name from build_figures()
    before: int  # panel index of the "before" state
    after: int  # panel index of the "after" state
    title: str
    caption: str


#: The eight stages, in pipeline order. Captions say what the stage does to the image and why tracing needs it.
STAGES: list[Stage] = [
    Stage("01-import", 0, 1, "Import",
          "Tiles are placed where the microscope stage says. The edges do not match yet."),
    Stage("02-translate-refine", 0, 1, "Translate",
          "Whole tiles slide until their overlaps agree, so structures are no longer doubled."),
    Stage("02-translate-refine", 1, 2, "Grid refine",
          "Each part of a tile moves a little, so membranes meet at the seams."),
    Stage("03-assemble", 0, 1, "Assemble",
          "The tiles become one seamless image of the section, so a cell is not cut at a seam."),
    Stage("04-blob", 0, 1, "Blob filter",
          "Fine texture becomes large shapes that survive shrinking, so sections can be matched."),
    Stage("05-brute", 0, 1, "Brute force",
          "Each section is rotated and shifted to fit its neighbour, so cell outlines continue."),
    Stage("06-grid-refine", 0, 1, "Grid refine",
          "Each part of the section is nudged to fit, so a neurite stays on the same cell."),
    Stage("07-slice-to-volume", 0, 1, "Slice to volume",
          "Every section joins one volume, so a tracer can follow a cell from section to section."),
]
#: Index of the stage whose "after" frame is the still image.
STILL_STAGE = len(STAGES) - 1


# ---------------------------------------------------------------------------------------------------------------
# Drawing
# ---------------------------------------------------------------------------------------------------------------


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """A sans-serif font of ``size`` pixels, falling back to PIL's default."""
    names = ("arialbd.ttf", "DejaVuSans-Bold.ttf") if bold else ("arial.ttf", "DejaVuSans.ttf")
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def wrap(text: str, font: ImageFont.FreeTypeFont | ImageFont.ImageFont, width: int) -> list[str]:
    """Break ``text`` into lines no wider than ``width`` pixels."""
    lines: list[str] = []
    current = ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if font.getlength(trial) <= width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_image(img: Image.Image, box: tuple[int, int]) -> Image.Image:
    """Scale ``img`` to fit inside ``box`` and centre it on white."""
    rgb = img.convert("RGB")
    scale = min(box[0] / rgb.width, box[1] / rgb.height)
    size = (max(1, round(rgb.width * scale)), max(1, round(rgb.height * scale)))
    canvas = Image.new("RGB", box, "white")
    canvas.paste(rgb.resize(size, Image.LANCZOS), ((box[0] - size[0]) // 2, (box[1] - size[1]) // 2))
    return canvas


def draw_frame(image: Image.Image, state_label: str, index: int, stage: Stage) -> Image.Image:
    """One video frame: header (step, name, progress bar), the image with a state badge, and the caption."""
    frame = Image.new("RGB", (WIDTH, HEIGHT), "white")
    draw = ImageDraw.Draw(frame)
    head = load_font(HEADER_SIZE, bold=True)
    draw.text((16, CAPTION_H + 10), f"{index + 1} of {len(STAGES)}: {stage.title}", fill="black", font=head)
    # Progress bar: filled to this stage, with a dark outline so it does not rely on colour.
    bar_y = CAPTION_H + HEADER_H - 8
    draw.rectangle((0, bar_y, WIDTH - 1, bar_y + 5), outline="black", fill="white")
    draw.rectangle((0, bar_y, round(WIDTH * (index + 1) / len(STAGES)), bar_y + 5), fill="black")
    top = CAPTION_H + HEADER_H
    frame.paste(fit_image(image, (WIDTH, IMAGE_H)), (0, top))
    badge_font = load_font(26, bold=True)
    pad = 8
    w = int(badge_font.getlength(state_label)) + 2 * pad
    draw.rectangle((10, top + 10, 10 + w, top + 10 + 26 + 2 * pad), fill="white", outline="black", width=2)
    draw.text((10 + pad, top + 10 + pad - 2), state_label, fill="black", font=badge_font)
    cap_font = load_font(CAPTION_SIZE)
    lines = wrap(stage.caption, cap_font, WIDTH - 32)
    assert len(lines) <= 4, stage.caption
    y = 8
    for line in lines:
        draw.text((16, y), line, fill="black", font=cap_font)
        y += CAPTION_SIZE + 6
    return frame


def stage_frames(stage: Stage, index: int, panels: list[Panel]) -> list[Image.Image]:
    """All frames of one stage: hold before, cross-fade, hold after."""
    a, b = panels[stage.before], panels[stage.after]
    size = (WIDTH, IMAGE_H)
    ia = fit_image(a.image, size)
    ib = fit_image(b.image, size)
    frames: list[Image.Image] = []
    n_hold_a, n_fade, n_hold_b = round(HOLD_BEFORE * FPS), round(FADE * FPS), round(HOLD_AFTER * FPS)
    for _ in range(n_hold_a):
        frames.append(draw_frame(ia, a.label, index, stage))
    for k in range(1, n_fade + 1):
        t = k / (n_fade + 1)
        mixed = Image.blend(ia, ib, t)
        frames.append(draw_frame(mixed, (b if t >= 0.5 else a).label, index, stage))
    for _ in range(n_hold_b):
        frames.append(draw_frame(ib, b.label, index, stage))
    return frames


# ---------------------------------------------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------------------------------------------


def find_ffmpeg() -> str:
    """Path of an ffmpeg executable: on PATH, else the one bundled with ``imageio-ffmpeg``."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg  # type: ignore[import-not-found]
    except ImportError as exc:
        raise SystemExit("ffmpeg not found: put it on PATH or `pip install imageio-ffmpeg`") from exc
    return str(imageio_ffmpeg.get_ffmpeg_exe())


def encode(frames: list[Image.Image], ffmpeg: str, out_webm: Path, out_mp4: Path) -> None:
    """Write the frames as a VP9 WebM and an H.264 MP4 (yuv420p, no audio, faststart)."""
    outputs = [
        (out_webm, ["-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "36", "-row-mt", "1", "-an"]),
        (out_mp4, ["-c:v", "libx264", "-preset", "slow", "-crf", "26", "-movflags", "+faststart", "-an"]),
    ]
    for path, codec_args in outputs:
        cmd = [ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-", *codec_args, "-pix_fmt", "yuv420p", str(path)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None
        for frame in frames:
            proc.stdin.write(np.asarray(frame).tobytes())
        proc.stdin.close()
        if proc.wait() != 0:
            raise SystemExit(f"ffmpeg failed for {path}")


def timestamp(seconds: float) -> str:
    """WebVTT time ``hh:mm:ss.mmm``."""
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}.{ms % 1000:03d}"


def write_vtt(path: Path) -> None:
    """One cue per stage, the stage's whole duration."""
    lines = ["WEBVTT", ""]
    for i, stage in enumerate(STAGES):
        start, end = i * STAGE_SECONDS, (i + 1) * STAGE_SECONDS
        lines += [f"{i + 1}", f"{timestamp(start)} --> {timestamp(end)}",
                  f"{i + 1} of {len(STAGES)}, {stage.title}: {stage.caption}", ""]
    path.write_text("\n".join(lines), encoding="utf-8", newline="\n")


ALT = {
    "webm": "Movie, 31 seconds, with captions: one section of tissue through eight stages of the Nornir TEM pipeline. "
            "Each stage fades from the image before to the image after, with a caption saying what changed.",
}


def manifest_entries(figures: list[Figure], out_dir: Path, names: dict[str, str]) -> dict[str, dict]:
    """Manifest entries (same shape as the figure script's) for each output file."""
    inputs: dict[str, str] = {}
    for fig in figures:
        for p in fig.inputs:
            inputs[str(p)] = sha256(p)
    alts = {
        "webm": ALT["webm"] + " (VP9 WebM)",
        "mp4": ALT["webm"] + " (H.264 MP4)",
        "still": "Last frame of the movie: a checkerboard of two sections placed in one volume, cell outlines "
                 "continuing across the squares, captioned 'Every section joins one volume'.",
        "vtt": "Captions of the movie, one line per stage, in WebVTT.",
    }
    entries: dict[str, dict] = {}
    for kind, fname in names.items():
        entries[f"nornir-pipeline/{fname}"] = {
            "script": SCRIPT_REL,
            "inputs": [{"path": p, "sha256": h} for p, h in inputs.items()],
            "output_sha256": sha256(out_dir / fname),
            "data": DATA,
            "alt": alts[kind],
            "release_tag": None,
        }
    return entries


def main() -> None:
    """Build the frames, encode, and write the side files."""
    build_dir = os.environ.get("NORNIR_DOCS_TESTBUILD", DEFAULT_BUILD_DIR)
    test_in = os.environ.get("NORNIR_TESTINPUTPATH", os.environ.get("TESTINPUTPATH", r"D:\nornir-testdata"))
    repo = Path(__file__).resolve().parents[2]
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--build-dir", type=Path, default=Path(build_dir))
    p.add_argument("--input-dir", type=Path, default=Path(test_in))
    p.add_argument("--out-dir", type=Path, default=Path(r"D:\Docker\Data\connectomes-docs\media\nornir-pipeline"))
    p.add_argument("--static-dir", type=Path, default=repo / "source" / "_static" / "figures" / "nornir-pipeline")
    p.add_argument("--manifest-snippet", type=Path, default=None,
                   help="write the manifest entries for the four outputs to this JSON file")
    args = p.parse_args()

    data = Data(args.build_dir, args.input_dir / "PlatformRaw" / "IDOC" / "RC2_4Square")
    figures = build_figures(data)
    by_name = {f.name: f for f in figures}

    frames: list[Image.Image] = []
    still: Image.Image | None = None
    for i, stage in enumerate(STAGES):
        stage_list = stage_frames(stage, i, by_name[stage.figure].panels)
        if i == STILL_STAGE:
            still = stage_list[-1]
        frames += stage_list
    assert still is not None
    duration = len(frames) / FPS

    out = args.out_dir
    out.mkdir(parents=True, exist_ok=True)
    names = {"webm": f"{BASE}.webm", "mp4": f"{BASE}.mp4", "still": f"{BASE}-still.png", "vtt": f"{BASE}.vtt"}
    encode(frames, find_ffmpeg(), out / names["webm"], out / names["mp4"])
    still.save(out / names["still"], optimize=True)
    write_vtt(out / names["vtt"])

    args.static_dir.mkdir(parents=True, exist_ok=True)
    for fname in names.values():
        size = (out / fname).stat().st_size
        if size > MAX_BYTES:
            print(f"WARNING {fname} is {size} bytes, over {MAX_BYTES}")
        shutil.copy2(out / fname, args.static_dir / fname)
        print(f"{out / fname} {size} bytes")
    print(f"{len(frames)} frames, {duration:.1f} s at {FPS} fps, {WIDTH}x{HEIGHT}")
    if args.manifest_snippet:
        args.manifest_snippet.write_text(
            json.dumps(manifest_entries(figures, out, names), indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
