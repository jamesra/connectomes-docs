"""Frames for the intro movie's Segmentation chapter: one click, then the outline SAM2 proposes.

A stand-in until Viking's record mode has a segment step: this sends the full-resolution frame of cell 410's cell body
(clip ``intro-seg-input``, downsample 1) to the Viking segmentation server's demo API with one foreground click, and
draws the returned mask, scaled to downsample 5, over the last frame of clip ``intro-volume`` (same section and
centre, overlays off). Frames: the plain view, a click marker that pulses in, the proposal fading in as a translucent
fill with a solid outline, then a hold.

The demo API (Sam2Trainer ``SegmentationServer/segmentation_server/segmentation_server/demo_site.py``) is plain HTTP on
the model container's demo port on this computer; it needs the header ``X-Demo-Client: 1`` and no token. The server
address never appears in the frames.

Usage (Nornir's pyre314 venv has requests, numpy and Pillow)::

    python media/scripts/intro_segmentation.py --input <intro-seg-input frame_000001.png>
        --base <intro-volume last frame> --out <frames folder> [--server http://127.0.0.1:40549] [--click 1100,900]

Writes ``frame_000001.png`` ... (1280 x 720, 24 fps), ``mask.png`` (the mask on the input frame) and ``segment.json``
(score, mask origin, click, server answer without the image) into ``--out``.
"""

from __future__ import annotations

import argparse
import base64
import io
import json
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFilter

#: Seconds to wait for the demo server: an upload, one segment call (the model runs), and the cleanup delete.
#: Provisional: no measured answer times.
UPLOAD_TIMEOUT_SECONDS, SEGMENT_TIMEOUT_SECONDS, DELETE_TIMEOUT_SECONDS = 300, 600, 60
FPS = 24
#: Downsample of the input frame and of the base frame (clip specs intro-seg-input and intro-volume).
INPUT_DS, BASE_DS = 1, 5
#: Frames: plain, click appears, wait (the server works), proposal fades in, hold.
PLAIN, CLICK, WAIT, FADE, HOLD = 18, 12, 18, 18, 54
#: Proposal colours: a light fill and outline that stand out on grey EM in every colour-vision type (yellow).
FILL = (255, 214, 10)
FILL_ALPHA = 0.30
OUTLINE_PX = 4
CLICK_COLOUR = (255, 255, 255)


def segment(server: str, png: Path, click: tuple[int, int]) -> tuple[np.ndarray, dict]:
    """Upload ``png``, segment it with one foreground click; the full-size mask (bool) and the answer's metadata."""
    headers = {"X-Demo-Client": "1"}
    image = Image.open(png).convert("RGB")
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    r = requests.post(f"{server}/api/images", data=buf.getvalue(), headers={**headers, "Content-Type": "image/png"},
                      timeout=UPLOAD_TIMEOUT_SECONDS)
    r.raise_for_status()
    image_id = r.headers["X-Image-Id"]
    body = {"points": [{"x": click[0], "y": click[1], "label": 1}]}
    r = requests.post(f"{server}/api/images/{image_id}/segment", json=body, headers=headers, timeout=SEGMENT_TIMEOUT_SECONDS)
    r.raise_for_status()
    segments = r.json()["segments"]
    requests.delete(f"{server}/api/images/{image_id}", headers=headers, timeout=DELETE_TIMEOUT_SECONDS)
    if not segments:
        raise SystemExit("the server proposed no segment for this click")
    full = np.zeros((image.height, image.width), dtype=bool)
    meta = []
    for s in segments:
        crop = np.asarray(Image.open(io.BytesIO(base64.b64decode(s["mask_png_base64"])))) > 0
        full[s["y"]:s["y"] + crop.shape[0], s["x"]:s["x"] + crop.shape[1]] |= crop
        meta.append({k: s[k] for k in ("index", "island", "score", "x", "y")} | {"pixels": int(crop.sum())})
    return full, {"click": click, "segments": meta}


def to_base(mask: np.ndarray, input_size: tuple[int, int], base_size: tuple[int, int]) -> Image.Image:
    """The mask on the base frame: both frames share their centre, and the base is ``BASE_DS / INPUT_DS`` coarser."""
    scale = INPUT_DS / BASE_DS
    small = Image.fromarray(mask.astype(np.uint8) * 255).resize(
        (round(input_size[0] * scale), round(input_size[1] * scale)), Image.BILINEAR)
    out = Image.new("L", base_size, 0)
    out.paste(small, ((base_size[0] - small.width) // 2, (base_size[1] - small.height) // 2))
    return out.point(lambda v: 255 if v >= 128 else 0)


def overlay(base: Image.Image, mask: Image.Image, strength: float) -> Image.Image:
    """Base with the proposal drawn at ``strength`` (0-1): translucent fill plus a solid outline."""
    if strength <= 0:
        return base.copy()
    edge = Image.fromarray(
        (np.asarray(mask.filter(ImageFilter.MaxFilter(2 * OUTLINE_PX + 1))) > 0)
        & ~(np.asarray(mask.filter(ImageFilter.MinFilter(3))) > 0))
    fill = Image.new("RGB", base.size, FILL)
    out = Image.composite(fill, base, mask.point(lambda v: round(v * FILL_ALPHA * strength)))
    return Image.composite(fill, out, edge.convert("L").point(lambda v: round(v * strength)))


def draw_click(img: Image.Image, at: tuple[float, float], t: float) -> Image.Image:
    """A click marker: a white ring with a dark edge, growing in over ``t`` (0-1), then a filled centre."""
    out = img.copy()
    d = ImageDraw.Draw(out)
    r = 18 + 24 * (1 - t)
    x, y = at
    d.ellipse((x - r - 4, y - r - 4, x + r + 4, y + r + 4), outline=(0, 0, 0), width=4)
    d.ellipse((x - r, y - r, x + r, y + r), outline=CLICK_COLOUR, width=5)
    d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=CLICK_COLOUR, outline=(0, 0, 0), width=2)
    return out


def main() -> None:
    """Segment, then write the frames."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--input", type=Path, required=True, help="intro-seg-input frame (downsample 1)")
    p.add_argument("--base", type=Path, required=True, help="intro-volume last frame (downsample 5, overlays off)")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--server", default="http://127.0.0.1:40549", help="segmentation server demo API (default: the "
                   "'latest' model on this computer)")
    p.add_argument("--click", default="", help="x,y on the input frame (default: its centre)")
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for old in args.out.glob("frame_*.png"):
        old.unlink()

    size = Image.open(args.input).size
    click = tuple(int(v) for v in args.click.split(",")) if args.click else (size[0] // 2, size[1] // 2)
    mask, meta = segment(args.server, args.input, click)  # type: ignore[arg-type]
    Image.fromarray(mask.astype(np.uint8) * 255).save(args.out / "mask.png")
    (args.out / "segment.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    base = Image.open(args.base).convert("RGB")
    base_mask = to_base(mask, size, base.size)
    scale = INPUT_DS / BASE_DS
    at = (base.width / 2 + (click[0] - size[0] / 2) * scale, base.height / 2 + (click[1] - size[1] / 2) * scale)
    frames = [base] * PLAIN
    frames += [draw_click(base, at, (k + 1) / CLICK) for k in range(CLICK)]
    frames += [draw_click(base, at, 1.0)] * WAIT
    frames += [draw_click(overlay(base, base_mask, (k + 1) / FADE), at, 1.0) for k in range(FADE)]
    frames += [draw_click(overlay(base, base_mask, 1.0), at, 1.0)] * HOLD
    for i, f in enumerate(frames, 1):
        f.save(args.out / f"frame_{i:06d}.png")
    print(f"{len(frames)} frames, {len(frames) / FPS:.1f} s; segments {meta['segments']}")


if __name__ == "__main__":
    main()
