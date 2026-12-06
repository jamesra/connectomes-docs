"""Record and compose the structure gallery: one RC1 example per common structure type, without and with annotations.

For each example in ``EXAMPLES`` Viking's headless record mode (``viking_clips/runner.py``, ``SPEC.md``) renders one
frame with every overlay off (the tissue as the electron micrograph shows it) and one with overlays on (Viking's
annotations, labels and scale bar), at the same view. All examples go into one clip, so Viking starts once. Each frame
then gets a short label ("Tissue" or "Annotated") and the tissue frame a scale bar, and is written as a JPEG of at most
300 KB. The page (``source/explanation/recognise-structures.md``) shows each pair side by side on a wide screen and
stacked on a phone.

Examples were picked from RC1's public OData service (``https://websvc.codepharm.net/RC1/OData/``) on 2026-12-06:
children of cell 180 (CBb6, the cell of the first-Viking-session tutorial) whose linked partner sits on the same
section, plus one ribbon cluster. Each view opens on the location by its ID (Viking centres it), not on OData's
VolumeX and VolumeY: those are a cache and put the view 100-200 pixels off on some sections (2026-12-06).

Usage (Nornir venv: PyYAML, Pillow, matplotlib for its bundled font)::

    python media/scripts/structure_gallery.py record --viking <Viking.exe> --work <dir>
    python media/scripts/structure_gallery.py compose --work <dir> --out <dir> [--static] [--manifest-snippet <json>]

``record`` refuses a build stamped ``.dirty`` (as the clip runner does). ``compose --static`` also copies the outputs
to ``source/_static/figures/structure-gallery/``, where ``scripts/fetch_media.py`` puts them, for a local build.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE / "viking_clips"))
import runner  # noqa: E402  (viking_clips/runner.py: Viking version checks and the record-mode run)

SCRIPT_REL = "media/scripts/structure_gallery.py"
GROUP = "structure-gallery"
STATIC = ROOT / "source" / "_static" / "figures" / GROUP
VOLUME = "https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML"
DATA = "RC1 public volume, anonymous access (Viking --demo --record); examples from RC1 OData, 2026-12-06"
#: RC1 pixel size at downsample 1 (OData Scale(), checked 2026-12-05).
NM_PER_PIXEL = 2.176
#: Rendered frame size; the page shows each frame at about 360 px (desktop, side by side) or 380 px (phone, stacked).
SIZE = 720
MAX_BYTES = 300_000
LABEL_PX = 34
RELEASE_TAG = "media-2026-12-06j"


@dataclass(frozen=True)
class Example:
    """One gallery entry: a view of RC1 centred on a structure."""

    key: str
    structure_id: int
    location_id: int
    z: int
    ds: float
    alt_tissue: str
    alt_annotated: str


EXAMPLES: list[Example] = [
    Example("ribbon-synapse", 6060, 466091, 250, 1.0,
            "Electron micrograph, RC1 section 250: a bipolar cell axon terminal with a dark bar, the synaptic ribbon, "
            "standing at the membrane and ringed by small round vesicles; two smaller processes across the membrane "
            "below it, each with a dark thickening on its membrane.",
            "The same view with Viking's annotations: ribbon synapse R 6060 on cell 180 at the ribbon, and two "
            "postsynaptic densities (PSD) on the two processes below it, linked to the ribbon by thin lines."),
    Example("postsynapse", 94659, 1059141, 233, 1.0,
            "Electron micrograph, RC1 section 233: a long dark ribbon lies along the membrane of a bipolar cell "
            "terminal, ringed by vesicles; across the narrow cleft, the membrane of the process below is darker and "
            "thicker for the same length, and that process has no vesicle cloud at the contact.",
            "The same view with Viking's annotations: a green line on the ribbon (ribbon synapse R 6056 on cell 180) "
            "and a brown line just below it on the thickened membrane (postsynaptic density PSD 94659 on cell 94633)."),
    Example("conventional-synapse", 96012, 1318029, 232, 1.25,
            "Electron micrograph, RC1 section 232: a long membrane runs diagonally across the view between a bipolar "
            "cell terminal (upper left) and an amacrine cell process (lower right), with small round vesicles near it "
            "and no ribbon.",
            "The same view with Viking's annotations: conventional synapse CS 96012 on amacrine cell 96011, drawn as a "
            "long line along that membrane, and the postsynaptic density PSD 14153 on cell 180."),
    Example("bc-conventional-synapse", 95352, 1063995, 292, 1.0,
            "Electron micrograph, RC1 section 292: a bipolar cell terminal full of small round vesicles, with no "
            "ribbon, meets a small process at a short stretch of dark, thickened membrane.",
            "The same view with Viking's annotations: a line along that contact for BC conventional synapse BCS 95352 "
            "on cell 180 (CBb6), and the postsynaptic density PSD 95353 on cell 95349 beside it."),
    Example("ribbon-cluster", 133046, 1318595, 231, 0.7,
            "Electron micrograph, RC1 section 231 at higher magnification: inside a bipolar cell terminal, a dark, "
            "irregular clump of ribbon material lies among the vesicles, away from the membrane.",
            "The same view with Viking's annotations: an orange disc labelled RibCl 133046 on the clump, inside the "
            "disc of cell 180 (CBb6)."),
    Example("gap-junction", 16167, 299908, 255, 1.0,
            "Electron micrograph, RC1 section 255: two neighbouring processes whose membranes merge for a short "
            "stretch into one dark band, darker than the membranes around them, with no visible space between the "
            "cells.",
            "The same view with Viking's annotations: gap junction G 16167 on cell 180 and G 16166 on cell 6169, an "
            "AII amacrine cell, drawn as a short bar along the contact."),
    Example("adherens", 95288, 1063611, 300, 1.0,
            "Electron micrograph, RC1 section 300: two processes joined by a short patch of feathery dense material on "
            "their membranes, with an even, dark extracellular gap between them and no vesicles gathered at it.",
            "The same view with Viking's annotations: adherens A 95288 on cell 180 and A 95289 on cell 6169, an AII "
            "amacrine cell, drawn as a short bar with blue ends along the contact."),
]


def clip_spec() -> dict:
    """One record-mode clip with two frames per example: overlays off, then on, at the same view."""
    steps: list[dict] = []
    for ex in EXAMPLES:
        steps += [
            {"op": "overlays", "show": False},
            {"op": "open", "location_id": ex.location_id, "ds": ex.ds},
            {"op": "hold", "frames": 1},
            {"op": "overlays", "show": True},
            {"op": "hold", "frames": 1},
        ]
    return {"name": GROUP, "volume": VOLUME, "fps": 24, "width": SIZE, "height": SIZE, "steps": steps}


def record(viking: Path | None, work: Path, allow_dirty: bool) -> None:
    """Run Viking once for every example; frames land in ``work/frames`` (two per example, in EXAMPLES order)."""
    exe = runner.choose_viking_exe(viking)
    numbers, product = runner.file_version(exe)
    stamp = product.partition("+")[2]
    if stamp.endswith(".dirty") and not allow_dirty:
        raise SystemExit(f"{exe} was built with uncommitted changes ({product}); use a committed build.")
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    clip_json = work / f"{GROUP}.json"
    spec = clip_spec()
    clip_json.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    timeout = runner.TIMEOUT_BASE_SECONDS + runner.TIMEOUT_PER_FRAME_SECONDS * runner.frames_rendered(spec)
    runner.run_viking(exe, clip_json, work, timeout)
    (work / "viking.json").write_text(json.dumps({"path": str(exe), "version": runner.version_text(numbers),
                                                  "commit": stamp[:8]}, indent=2), encoding="utf-8")
    print(f"recorded {len(EXAMPLES) * 2} frames with Viking {runner.version_text(numbers)} ({stamp[:8]})")


def font(px: int) -> ImageFont.FreeTypeFont:
    """DejaVu Sans Bold (bundled with matplotlib) at ``px`` pixels."""
    return ImageFont.truetype(font_manager.findfont("DejaVu Sans:bold"), px)


def boxed_text(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, px: int) -> None:
    """White text on a dark box, readable over any tissue."""
    f = font(px)
    left, top, right, bottom = draw.textbbox(xy, text, font=f)
    pad = px // 4
    draw.rectangle((left - pad, top - pad, right + pad, bottom + pad), fill=(0, 0, 0))
    draw.text(xy, text, font=f, fill=(255, 255, 255))


def scale_bar(draw: ImageDraw.ImageDraw, ds: float, nm: int = 250) -> None:
    """A white bar of ``nm`` nanometres with its label, bottom left, on a dark box."""
    length = round(nm / (NM_PER_PIXEL * ds))
    x0, y1 = 24, SIZE - 24
    f = font(LABEL_PX - 6)
    label = f"{nm} nm"
    tw = draw.textlength(label, font=f)
    draw.rectangle((x0 - 10, y1 - 60, x0 + max(length, tw) + 10, y1 + 10), fill=(0, 0, 0))
    draw.rectangle((x0, y1 - 10, x0 + length, y1), fill=(255, 255, 255))
    draw.text((x0, y1 - 54), label, font=f, fill=(255, 255, 255))


def save_jpeg(img: Image.Image, path: Path) -> None:
    """Save at the best JPEG quality that keeps the file at or under MAX_BYTES."""
    for quality in range(90, 40, -5):
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
        if buf.tell() <= MAX_BYTES:
            path.write_bytes(buf.getvalue())
            return
    raise SystemExit(f"{path.name}: over {MAX_BYTES} bytes even at quality 45")


def sha256(path: Path) -> str:
    """SHA-256 hex of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compose(work: Path, out: Path, static: bool, snippet: Path | None) -> None:
    """Label the recorded frames, write the JPEGs and the manifest entries."""
    frames = sorted((work / "frames").glob("frame_*.png"))
    if len(frames) != 2 * len(EXAMPLES):
        raise SystemExit(f"{work / 'frames'} has {len(frames)} frames, expected {2 * len(EXAMPLES)}; record again")
    viking = json.loads((work / "viking.json").read_text(encoding="utf-8"))
    out.mkdir(parents=True, exist_ok=True)
    entries: dict[str, dict] = {}
    for i, ex in enumerate(EXAMPLES):
        for kind, frame, alt in (("tissue", frames[2 * i], ex.alt_tissue),
                                 ("annotated", frames[2 * i + 1], ex.alt_annotated)):
            img = Image.open(frame).convert("RGB")
            if img.size != (SIZE, SIZE):
                raise SystemExit(f"{frame} is {img.size}, expected {SIZE}x{SIZE}")
            draw = ImageDraw.Draw(img)
            boxed_text(draw, (16, 14), "Tissue" if kind == "tissue" else "Annotated", LABEL_PX)
            if kind == "tissue":  # the annotated frame carries Viking's own scale bar
                scale_bar(draw, ex.ds)
            path = out / f"{ex.key}-{kind}.jpg"
            save_jpeg(img, path)
            entries[f"{GROUP}/{path.name}"] = {
                "script": SCRIPT_REL,
                "inputs": [{"path": str(Path(__file__).resolve()), "sha256": sha256(Path(__file__).resolve())},
                           viking],
                "output_sha256": sha256(path),
                "data": f"{DATA}; structure {ex.structure_id}, location {ex.location_id}, section {ex.z}",
                "alt": alt,
                "release_tag": RELEASE_TAG,
            }
            print(f"{path} {path.stat().st_size} bytes")
            if static:
                STATIC.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, STATIC / path.name)
    text = json.dumps(entries, indent=2)
    if snippet:
        snippet.write_text(text + "\n", encoding="utf-8")


def main() -> None:
    """CLI entry point."""
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record", help="render the frames with Viking record mode")
    r.add_argument("--viking", type=Path, default=None)
    r.add_argument("--work", type=Path, required=True)
    r.add_argument("--allow-dirty", action="store_true")
    c = sub.add_parser("compose", help="label the frames and write the JPEGs and manifest entries")
    c.add_argument("--work", type=Path, required=True)
    c.add_argument("--out", type=Path, required=True)
    c.add_argument("--static", action="store_true", help="also copy to source/_static/figures/structure-gallery")
    c.add_argument("--manifest-snippet", type=Path, default=None)
    args = p.parse_args()
    if args.cmd == "record":
        record(args.viking, args.work, args.allow_dirty)
    else:
        compose(args.work, args.out, args.static, args.manifest_snippet)


if __name__ == "__main__":
    main()
