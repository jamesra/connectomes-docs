# To regenerate (from D:\src\git\connectomes-docs), with the frames from the three steps below in one work folder:
#   1. Viking clips, one runner call each (frames stay in --work; the runner's 3 MB check on each clip's own encode
#      stops a multi-clip call but does not matter here); intro-segment needs Viking-Net4.8 186c67ad or later and
#      VIKING_CLIP_SEG_ENDPOINT, VIKING_CLIP_SEG_TLS_NAME (viking_clips/SPEC.md):
#      D:\src\git\nornir\venv\pyre314\Scripts\python.exe media\scripts\viking_clips\runner.py intro-volume
#          --viking <Viking.exe> --work <work> --out <work>\clips        (then intro-annotation, intro-segment)
#   2. Only without intro-segment (needs clip intro-seg-input): ...\python.exe media\scripts\intro_segmentation.py
#          --input <work>\intro-seg-input\frames\frame_000001.png --base <last frame of <work>\intro-volume\frames>
#          --out <work>\intro-segmentation
#   3. Analysis (needs pandas): python media\scripts\intro_analysis_animation.py --cell 410 --out <work>\intro-analysis
#   4. ...\python.exe media\scripts\intro_movie.py --work <work> [--manifest-snippet <file.json>]
"""Intro movie for the landing page: one AII amacrine cell (RC1 cell 410) through Volume, Annotation, Segmentation
and Analysis, each chapter opened by a title card.

Reads PNG frames (24 fps) from ``--work``:

* ``intro-volume/frames`` and ``intro-annotation/frames``: Viking record-mode clips (``viking_clips/clips``), with
  their captions from each clip's ``steps.json``;
* ``intro-segment/frames``: Viking clip ``intro-segment`` (the segment step: a brush mark and SAM2's proposal on the
  same cell); without it ``intro-segmentation`` (``intro_segmentation.py``, the same through the server's demo API);
  without either, a card "Segmentation (coming)" stands in;
* ``intro-analysis``: ``intro_analysis_animation.py`` (the cell's partners by class).

Each frame is scaled to 960 x 540 with the caption burned in above it (frame 960 x 624), so captions stay readable on
a 420 px wide phone and the player's controls, which cover the bottom of the picture, never hide them. Writes ``intro.webm`` (VP9), ``intro.mp4`` (H.264), ``intro-still.jpg`` (poster: the traced cell
body) and ``intro.vtt`` into ``--out``, each at most ``MAX_BYTES``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SCRIPT_REL = "media/scripts/intro_movie.py"
FPS = 24
IMAGE_W, IMAGE_H = 960, 540
BAND_H = 84
WIDTH, HEIGHT = IMAGE_W, IMAGE_H + BAND_H
CAPTION_SIZE = 28
BACKGROUND = (8, 10, 14)  # the landing page's dark hero background
CARD_FRAMES = 36  # 1.5 s
FADE_FRAMES = 6
MAX_BYTES = 6_000_000
MAX_KBIT = 2200
BYTES_MARGIN = 0.85
BASE = "intro"


@dataclass
class Chapter:
    """One chapter: its title card and where its frames and captions come from."""

    number: int
    title: str
    subtitle: str
    folder: str  # under --work
    frames_sub: str  # "frames" for Viking clips, "" for frames directly in the folder
    caption: str = ""  # one caption for the whole chapter; Viking clips use their steps.json captions instead
    fallback: str = ""  # folder (frames directly in it) used when ``folder`` has no frames


CHAPTERS = [
    Chapter(1, "Volume", "Nornir assembles microscope tiles into sections and aligns them into one volume",
            "intro-volume", "frames"),
    Chapter(2, "Annotation", "In Viking, annotators trace each cell and its connections", "intro-annotation", "frames"),
    Chapter(3, "Segmentation", "SAM2 proposes outlines for the annotator to check", "intro-segment", "frames",
            "SAM2 proposes an outline from one click; the annotator accepts or corrects it", "intro-segmentation"),
    Chapter(4, "Analysis", "Export the network and count a cell's partners in Python", "intro-analysis", "",
            "Cell 410's partners by class: arrows are synapses (in or out), dotted lines gap junctions"),
]
#: Chapter and frame (1-based, in the chapter's frames) used as the poster.
POSTER = (2, 1)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """A sans-serif font of ``size`` pixels, falling back to PIL's default."""
    # Verdana first: its capital I has bars, so "AII" does not read as "All".
    for name in (("verdanab.ttf", "DejaVuSans-Bold.ttf") if bold else ("verdana.ttf", "DejaVuSans.ttf")):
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


def with_caption(image: Image.Image, caption: str) -> Image.Image:
    """A caption band over the image scaled to 960 x 540 (letterboxed if its aspect differs)."""
    frame = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    rgb = image.convert("RGB")
    scale = min(IMAGE_W / rgb.width, IMAGE_H / rgb.height)
    size = (round(rgb.width * scale), round(rgb.height * scale))
    frame.paste(rgb.resize(size, Image.LANCZOS), ((IMAGE_W - size[0]) // 2, BAND_H + (IMAGE_H - size[1]) // 2))
    if caption:
        draw = ImageDraw.Draw(frame)
        font = load_font(CAPTION_SIZE)
        lines = wrap(caption, font, WIDTH - 32)[:2]
        y = (BAND_H - len(lines) * (CAPTION_SIZE + 6)) // 2
        for line in lines:
            draw.text((WIDTH // 2, y), line, fill="white", font=font, anchor="ma")
            y += CAPTION_SIZE + 6
    return frame


def title_card(chapter: Chapter, total: int) -> Image.Image:
    """A dark card: "1 of 4", the chapter title large, the subtitle wrapped below."""
    card = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
    draw = ImageDraw.Draw(card)
    draw.text((WIDTH // 2, 170), f"{chapter.number} of {total}", fill=(184, 188, 196), font=load_font(34),
              anchor="ma")
    draw.text((WIDTH // 2, 220), chapter.title, fill="white", font=load_font(88, bold=True), anchor="ma")
    font = load_font(36)
    y = 350
    for line in wrap(chapter.subtitle, font, WIDTH - 120):
        draw.text((WIDTH // 2, y), line, fill="white", font=font, anchor="ma")
        y += 46
    # Progress: one bar per chapter, the current one filled (shape, not colour, marks it).
    bar_w, gap = 120, 16
    x0 = (WIDTH - total * bar_w - (total - 1) * gap) // 2
    for i in range(total):
        box = (x0 + i * (bar_w + gap), 120, x0 + i * (bar_w + gap) + bar_w, 130)
        draw.rectangle(box, outline="white", fill="white" if i + 1 <= chapter.number else None, width=2)
    return card


def viking_captions(clip_dir: Path, n_frames: int) -> list[str]:
    """The caption in force at each frame, from the clip's steps.json."""
    steps = json.loads((clip_dir / "steps.json").read_text(encoding="utf-8"))
    out = [""] * n_frames
    for s in steps:
        if s.get("op") == "caption":
            for i in range(s["frame"] - 1, n_frames):
                out[i] = s.get("caption") or ""
    return out


def chapter_frames(ch: Chapter, work: Path) -> tuple[list[Path] | None, list[str]]:
    """Frame paths and per-frame captions; (None, []) when the chapter's frames are missing."""
    folder = work / ch.folder
    frames_dir = folder / ch.frames_sub if ch.frames_sub else folder
    paths = sorted(frames_dir.glob("frame_*.png"))
    if not paths and ch.fallback:
        paths = sorted((work / ch.fallback).glob("frame_*.png"))
        return (paths, [ch.caption] * len(paths)) if paths else (None, [])
    if not paths:
        return None, []
    if ch.frames_sub:
        return paths, viking_captions(folder, len(paths))
    return paths, [ch.caption] * len(paths)


def fade(frame: Image.Image, t: float) -> Image.Image:
    """``frame`` faded from the background colour by ``t`` (0-1)."""
    return Image.blend(Image.new("RGB", frame.size, BACKGROUND), frame, t)


def find_ffmpeg() -> str:
    """ffmpeg on PATH, else the binary bundled with ``imageio-ffmpeg``."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    import imageio_ffmpeg  # type: ignore[import-not-found]

    return str(imageio_ffmpeg.get_ffmpeg_exe())


def timestamp(seconds: float) -> str:
    """WebVTT time ``hh:mm:ss.mmm``."""
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}.{ms % 1000:03d}"


def sha256(path: Path) -> str:
    """SHA-256 hex of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    """Assemble, encode, write poster and captions."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--work", type=Path, required=True, help="folder holding the chapters' frame folders")
    p.add_argument("--out", type=Path, default=Path(r"D:\Docker\Data\connectomes-docs\media\intro"))
    p.add_argument("--manifest-snippet", type=Path, default=None)
    p.add_argument("--keep-frames", type=Path, default=None, help="also save every assembled frame here (to check)")
    p.add_argument("--viking", type=Path, default=None, help="the Viking.exe the clips were recorded with, named in "
                   "the manifest entries (its FileVersion and source commit)")
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    # Build the sequence as (source, caption) so frames are rendered while streaming to ffmpeg.
    sequence: list[tuple[str, object, str]] = []  # (kind, payload, caption for VTT)
    poster: Image.Image | None = None
    for ch in CHAPTERS:
        card = title_card(ch, len(CHAPTERS))
        cue = f"{ch.number} of {len(CHAPTERS)}, {ch.title}: {ch.subtitle}"
        for k in range(CARD_FRAMES):
            sequence.append(("image", fade(card, min(1.0, (k + 1) / FADE_FRAMES)), cue))
        paths, captions = chapter_frames(ch, args.work)
        if paths is None:
            missing = Chapter(ch.number, f"{ch.title} (coming)", "This chapter is not recorded yet", "", "")
            for _ in range(CARD_FRAMES * 2):
                sequence.append(("image", title_card(missing, len(CHAPTERS)), f"{ch.title} (coming)"))
            continue
        for i, (path, cap) in enumerate(zip(paths, captions, strict=True)):
            sequence.append(("path", path, cap))
            if (ch.number, i + 1) == POSTER:
                poster = with_caption(Image.open(path), cap)

    n = len(sequence)
    seconds = n / FPS
    kbit = min(MAX_KBIT, int(MAX_BYTES * 8 * BYTES_MARGIN / seconds / 1000))
    ffmpeg = find_ffmpeg()
    raw = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-"]
    jobs = {
        "webm": ["-c:v", "libvpx-vp9", "-b:v", f"{kbit}k", "-crf", "36", "-row-mt", "1", "-an", "-pix_fmt", "yuv420p"],
        "mp4": ["-c:v", "libx264", "-preset", "slow", "-crf", "24", "-maxrate", f"{kbit}k", "-bufsize", f"{2 * kbit}k",
                "-movflags", "+faststart", "-an", "-pix_fmt", "yuv420p"],
    }
    procs = {ext: subprocess.Popen([ffmpeg, "-y", "-loglevel", "error", *raw, *codec, str(args.out / f"{BASE}.{ext}")],
                                   stdin=subprocess.PIPE) for ext, codec in jobs.items()}
    if args.keep_frames:
        args.keep_frames.mkdir(parents=True, exist_ok=True)
    for i, (kind, payload, cap) in enumerate(sequence):
        frame = payload if kind == "image" else with_caption(Image.open(payload), cap)  # type: ignore[arg-type]
        data = np.asarray(frame, dtype=np.uint8).tobytes()
        for proc in procs.values():
            assert proc.stdin is not None
            proc.stdin.write(data)
        if args.keep_frames:
            frame.save(args.keep_frames / f"frame_{i + 1:06d}.png")
    for ext, proc in procs.items():
        assert proc.stdin is not None
        proc.stdin.close()
        if proc.wait() != 0:
            raise SystemExit(f"ffmpeg failed for {ext}")

    # WebVTT: one cue per run of frames with the same caption.
    lines = ["WEBVTT", ""]
    start, cue_n = 0, 0
    for i in range(1, n + 1):
        if i == n or sequence[i][2] != sequence[start][2]:
            if sequence[start][2]:
                cue_n += 1
                lines += [str(cue_n), f"{timestamp(start / FPS)} --> {timestamp(i / FPS)}", sequence[start][2], ""]
            start = i
    names = {"webm": f"{BASE}.webm", "mp4": f"{BASE}.mp4", "still": f"{BASE}-still.jpg", "vtt": f"{BASE}.vtt"}
    (args.out / names["vtt"]).write_text("\n".join(lines), encoding="utf-8", newline="\n")
    assert poster is not None, "poster frame missing"
    poster.save(args.out / names["still"], quality=88, optimize=True)  # JPEG: the landing page loads it at once

    too_big = []
    for fname in names.values():
        size = (args.out / fname).stat().st_size
        print(f"{args.out / fname} {size} bytes")
        if size > MAX_BYTES:
            too_big.append(fname)
    print(f"{n} frames, {seconds:.1f} s at {FPS} fps, {WIDTH}x{HEIGHT}, cap {kbit} kbit/s")
    if args.manifest_snippet:
        alt = (f"Movie, {seconds:.0f} seconds, with captions: AII amacrine cell 410 in RC1 in four chapters. Volume: "
               "a whole section, then a zoom onto the cell body. Annotation: its traced outline through sections, then "
               "its dendrites beside partner cells. Segmentation: one click and the outline SAM2 proposes. Analysis: "
               "its partners grouped by cell class with synapse and gap junction counts.")
        alts = {"webm": alt + " (VP9 WebM)", "mp4": alt + " (H.264 MP4)",
                "still": "The cell body of AII amacrine cell 410 filled with its traced outline, labelled C 410.",
                "vtt": "Captions of the intro movie in WebVTT."}
        here = Path(__file__).resolve().parent
        sources = [here / "viking_clips" / "clips" / f"{c}.yaml" for c in ("intro-volume", "intro-annotation",
                                                                           "intro-segment")]
        sources += [here / "intro_analysis_animation.py", here / "analyze_cell_network.py"]
        inputs: list[dict[str, str]] = [{"path": str(pth), "sha256": sha256(pth)} for pth in sources]
        if args.viking:
            from viking_clips.runner import file_version, version_text

            numbers, product = file_version(args.viking)
            inputs.append({"path": str(args.viking), "version": version_text(numbers),
                           "commit": product.partition("+")[2][:8]})
        entries = {f"intro/{fname}": {
            "script": SCRIPT_REL,
            "inputs": inputs,
            "output_sha256": sha256(args.out / fname),
            "data": "RC1 public volume, anonymous access (Viking --demo --record, with the segment step against the "
                    "SAM2 segmentation server); cell 410's links from RC1's public OData",
            "alt": alts[kind],
            "release_tag": None,
        } for kind, fname in names.items()}
        args.manifest_snippet.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
    if too_big:
        raise SystemExit(f"over {MAX_BYTES} bytes: {', '.join(too_big)}")


if __name__ == "__main__":
    main()
