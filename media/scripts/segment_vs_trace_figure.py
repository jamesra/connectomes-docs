"""Figure for explanation/automatic-segmentation.md: SAM2's proposal beside the annotator's trace, for three RC1 cells.

The frames come from the Viking clip ``segment-vs-trace`` (``viking_clips/clips/segment-vs-trace.yaml``), recorded
with ``viking_clips/runner.py``: per cell, frame 1 is the annotator's polygon with overlays on, frame 3 the brush mark
and the outline SAM2 proposes with overlays off (frame 2 is the brush alone, frame 4 the proposal over the trace).
This script puts the trace (left) and the proposal (right) side by side, one row per cell, with column headings and a
row label, and prints the entry for ``media/manifest.json``.

Run with the Nornir venv (Pillow)::

    D:\\src\\git\\nornir\\venv\\pyre314\\Scripts\\python.exe media\\scripts\\segment_vs_trace_figure.py ^
        --work <runner --work>\\segment-vs-trace --out <dir> --viking <Viking.exe> --release-tag <tag>
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent / "viking_clips"))
import runner  # noqa: E402  (viking_clips/runner.py: file_version, version_text, sha256)

SCRIPT_REL = "media/scripts/segment_vs_trace_figure.py"
CLIP_YAML = runner.CLIPS_DIR / "segment-vs-trace.yaml"
OUT_NAME = "segment-vs-trace.png"
FRAMES_PER_CELL = 4
#: (trace frame, proposal frame) offsets within a cell's four frames (0-based).
TRACE, PROPOSAL = 0, 2
ROWS = (
    "C 410, AII amacrine cell body, section 70",
    "C 10897, rod bipolar axon terminal, section 224",
    "C 29198, ganglion cell dendrite, section 267",
)
COLUMNS = ("Annotator's trace", "Brush mark and SAM2 proposal (red)")
SCALE = 0.5
GAP = 8
HEAD_PX, ROW_PX = 30, 24
FONTS = (r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf")
ALT = ("Three RC1 cells in rows: an AII amacrine cell body (section 70), a rod bipolar cell axon terminal (section "
       "224) and a ganglion cell dendrite (section 267). Left, the outline an annotator traced, filled in the cell's "
       "colour with Viking's labels. Right, the same view without annotations: a blue brush mark painted inside the "
       "cell and the red outline SAM2 proposes from it. The cell body and the dendrite outlines follow the traced "
       "membrane closely; for the rod bipolar terminal the proposal covers the central part but leaves out the branch "
       "at the top and the end of the arm on the right, which the annotator included.")


def font(px: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Segoe UI Bold, else Arial Bold, else Pillow's default."""
    for path in FONTS:
        if Path(path).is_file():
            return ImageFont.truetype(path, px)
    return ImageFont.load_default(px)


def compose(frames_dir: Path, out: Path) -> None:
    """Write the figure: column headings, then per cell a row label and the two panels."""
    frames = sorted(frames_dir.glob("frame_*.png"))
    if len(frames) != FRAMES_PER_CELL * len(ROWS):
        raise SystemExit(f"expected {FRAMES_PER_CELL * len(ROWS)} frames in {frames_dir}, found {len(frames)}")
    w0, h0 = Image.open(frames[0]).size
    pw, ph = int(w0 * SCALE), int(h0 * SCALE)
    width = 2 * pw + GAP
    height = HEAD_PX + 10 + len(ROWS) * (ROW_PX + 8 + ph + GAP)
    fig = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(fig)
    head, row_face = font(22), font(18)
    for c, text in enumerate(COLUMNS):
        draw.text((c * (pw + GAP) + pw // 2, HEAD_PX // 2 + 2), text, font=head, fill=(0, 0, 0), anchor="mm")
    y = HEAD_PX + 10
    for r, text in enumerate(ROWS):
        draw.text((4, y + ROW_PX // 2), text, font=row_face, fill=(40, 40, 40), anchor="lm")
        y += ROW_PX + 8
        for c, offset in enumerate((TRACE, PROPOSAL)):
            img = Image.open(frames[r * FRAMES_PER_CELL + offset]).convert("RGB").resize((pw, ph), Image.LANCZOS)
            fig.paste(img, (c * (pw + GAP), y))
        y += ph + GAP
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.save(out, optimize=True)


def main() -> None:
    """CLI entry point."""
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--work", type=Path, required=True, help="the runner's work folder for clip segment-vs-trace")
    p.add_argument("--out", type=Path, required=True, help="folder for the PNG")
    p.add_argument("--viking", type=Path, required=True, help="the Viking.exe the clip was recorded with")
    p.add_argument("--release-tag", default=None)
    p.add_argument("--manifest-snippet", type=Path, default=None)
    args = p.parse_args()

    out = args.out / OUT_NAME
    compose(args.work / "frames", out)
    numbers, product = runner.file_version(args.viking)
    viking = {"path": str(args.viking), "version": runner.version_text(numbers),
              "commit": product.partition("+")[2][:8] or args.viking.parent.name}
    entry = {
        f"viking-clips/{OUT_NAME}": {
            "script": SCRIPT_REL,
            "inputs": [{"path": str(CLIP_YAML), "sha256": runner.sha256(CLIP_YAML)}, viking],
            "output_sha256": runner.sha256(out),
            "data": "RC1 public volume, anonymous access (Viking --demo --record, with the segment step against the "
                    "SAM2 segmentation server); annotators' polygons from RC1",
            "alt": ALT,
            "release_tag": args.release_tag,
        }
    }
    text = json.dumps(entry, indent=2)
    if args.manifest_snippet:
        args.manifest_snippet.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
