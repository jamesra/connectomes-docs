"""Contrast and registration-chain figures for "What the Nornir TEM pipeline does to the images".

Two figures, each drawn top to bottom so they stay readable in a phone-width column:

* ``contrast.png``: how a crushed import stores intensities and how the Leveled images are made from them. The
  section's code histogram with the display range Nornir chose, the same strip of one tile as raw camera counts and as
  stored codes (both leveled over that display range), and the intensities along one line, where the stored steps are
  compared with the detector noise. Data: the tutorial build (RC2 section 695, crushed import, ``nornir:prod``) and its
  raw SerialEM tile.
* ``registration-chain.png``: which section registers to which, drawn from the ``FinalStosMap`` of Nornir's
  ``TestIDocBuild`` test build (RC2 sections 690-697 without 692), with the centre section marked, and a checkerboard
  of the pair that spans the missing section after grid refinement.

Every number in the figures is read from the builds (``VolumeData.xml``, the tiles' ``nornir_crush`` chunks, the
``.stos`` files); nothing is typed in by hand. The script checks that the stored codes equal the raw counts divided by
the tile's gain and the step, so the raw tile and the code tile are the same capture.

Run it with a Python that has ``nornir_imageregistration`` and matplotlib (for example Nornir's ``pyre314`` venv)::

    D:\\src\\git\\nornir\\venv\\pyre314\\Scripts\\python.exe media\\scripts\\nornir_contrast_figures.py

Options:

* ``--tutorial-dir``: the tutorial build, holding ``capture`` and ``volume`` (default ``DEFAULT_TUTORIAL_DIR``).
* ``--build-dir``: the ``TestIDocBuild`` test build (default ``nornir_pipeline_figures.DEFAULT_BUILD_DIR``).
* ``--out-dir``: where the PNGs go (default ``D:\\Docker\\Data\\connectomes-docs\\media\\nornir-pipeline``).
* ``--static-dir``: copies of the PNGs the page uses, each only if under 300 KB.
* ``--manifest-snippet``: a JSON file for this script's ``media/manifest.json`` entries (name -> entry; merge by hand).
* ``--release-tag``: the release the PNGs are uploaded to, written into the entries.

Drawing helpers come from ``nornir_pipeline_figures.py`` beside this script.
"""
from __future__ import annotations

import argparse
import io
import json
import shutil
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402
from numpy.typing import NDArray  # noqa: E402
from PIL import Image  # noqa: E402

from nornir_pipeline_figures import (  # noqa: E402
    DEFAULT_BUILD_DIR, STATIC_LIMIT_BYTES, Data, _mosaic_image, _stos_path, checker_crop, load_gray,
    save_small_png, sha256, warp_stos,
)

DEFAULT_TUTORIAL_DIR = r"D:\Docker\Data\connectomes-docs\nornir-tutorial-1732"
SCRIPT_REL = "media/scripts/nornir_contrast_figures.py"

#: Figure width in pixels (dpi 100). Narrower than the 2-panel figures so text stays large on a phone.
FIG_WIDTH_PX = 720
#: The chain figure is narrower, so its labels stay large when the page shrinks it to a phone column.
CHAIN_WIDTH_PX = 520
DPI = 100
#: Font sizes in points; at dpi 100 one point is 1.39 px, so 19 pt is about 26 px, the other figures' label size.
TITLE_PT = 19
TEXT_PT = 16
#: Okabe-Ito colour-blind-safe colours. Meaning never rests on colour alone: lines also differ in width and style.
BLUE = "#0072B2"
ORANGE = "#E69F00"
VERMILLION = "#D55E00"
GRAY = "#999999"

#: Contrast figure: section and tile of the tutorial build, and the strip of the tile that is shown.
CONTRAST_SECTION = "0695"
CONTRAST_TILE = "10000.tif"
#: Strip (height, width) in full-resolution pixels, and how far below the tile centre it starts (rows).
STRIP_SHAPE = (170, 660)
#: The profile line, in strip pixels: a column and its first and last rows. It crosses the pair of membranes.
PROFILE_X = 400
PROFILE_ROWS = (55, 135)


def _style() -> None:
    plt.rcParams.update({
        "font.family": ["Arial", "DejaVu Sans"],
        "font.size": TEXT_PT,
        "axes.titlesize": TITLE_PT,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def _to_image(fig: plt.Figure) -> Image.Image:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=DPI, facecolor="white")
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


@dataclass
class Made:
    """A finished figure image, the files it was made from, and alt text for the page."""

    name: str
    image: Image.Image
    alt: str
    inputs: list[Path]
    data: str


# ---------------------------------------------------------------------------------------------------------------
# Contrast figure
# ---------------------------------------------------------------------------------------------------------------


def _filter_node(channel_xml: Path, name: str) -> ET.Element:
    root = ET.parse(channel_xml).getroot()
    node = root.find(f"Filter_Link[@Name='{name}']")
    if node is None:
        raise ValueError(f"{channel_xml} has no {name} filter")
    return node


def _matching_code_tile(pyramid_level1: Path, raw: NDArray, step: int) -> tuple[Path, float]:
    """The level-1 code tile whose codes equal ``floor(raw / gain / step)``, and that tile's import gain."""
    for png in sorted(pyramid_level1.glob("*.png")):
        with Image.open(png) as im:
            chunk = json.loads(im.text["nornir_crush"])
            codes = np.asarray(im)
        if codes.shape != raw.shape:
            continue
        gain = float(chunk.get("import_gain", 1.0))
        if np.array_equal(np.floor(raw / gain / step).clip(0, 255).astype(np.uint8), codes):
            return png, gain
    raise ValueError(f"No tile in {pyramid_level1} holds the codes of the raw tile")


def fig_contrast(tutorial: Path) -> Made:
    """Code histogram with cutoffs, raw vs stored strip, and a line profile of counts against code steps."""
    channel = tutorial / "volume" / "TEM" / CONTRAST_SECTION / "TEM"
    quantized_xml = channel / "Quantized" / "VolumeData.xml"
    q = ET.parse(quantized_xml).getroot()
    leveled = _filter_node(channel / "VolumeData.xml", "Leveled")
    step = int(q.get("CrushStep"))
    sigma = float(q.get("CrushSigma"))
    k = float(q.get("CrushK"))
    dmin, dmax = float(q.get("CrushDisplayMin")), float(q.get("CrushDisplayMax"))
    # The Leveled filter records the same window as its contrast cutoffs.
    assert (float(leveled.get("MinIntensityCutoff")), float(leveled.get("MaxIntensityCutoff"))) == (dmin, dmax)
    hist = np.array([int(v) for v in q.find("CodeHistogram").text.split()], dtype=np.int64)

    raw_path = tutorial / "capture" / str(int(CONTRAST_SECTION)) / CONTRAST_TILE
    raw = np.asarray(Image.open(raw_path)).astype(np.float64)
    code_path, gain = _matching_code_tile(channel / "Quantized" / "TilePyramid" / "001", raw, step)
    codes = np.asarray(Image.open(code_path)).astype(np.float64)
    scale_node = ET.parse(channel / "VolumeData.xml").getroot().find("Scale/X")
    nm_per_px = float(scale_node.get("UnitsPerPixel"))

    # Nornir's leveling (AutolevelAssembledImage): codes mapped linearly from the display range to 0-255.
    def level_codes(c: NDArray) -> NDArray:
        return np.clip(np.round((c - dmin) * 255.0 / (dmax - dmin)), 0, 255) / 255.0

    # The raw counts over the same window, in counts: code c covers counts [c*step, (c+1)*step) after the gain.
    def level_counts(r: NDArray) -> NDArray:
        return np.clip(((r / gain) / step - dmin) * 255.0 / (dmax - dmin), 0, 255) / 255.0

    h, w = STRIP_SHAPE
    y0 = raw.shape[0] // 2 + 400
    x0 = (raw.shape[1] - w) // 2
    raw_strip, code_strip = raw[y0:y0 + h, x0:x0 + w], codes[y0:y0 + h, x0:x0 + w]
    r0, r1 = PROFILE_ROWS
    prof_raw = raw_strip[r0:r1, PROFILE_X] / gain
    prof_code = code_strip[r0:r1, PROFILE_X]

    _style()
    # Layout top to bottom, in inches: (left, height) of each axes and the space above it (title) and below it.
    fig_w = FIG_WIDTH_PX / DPI
    strip_w = fig_w - 0.3
    strip_h = strip_w * h / w
    rows = [  # (left, width, space above, height, space below)
        (1.0, fig_w - 1.15, 0.5, 2.9, 0.75),
        (0.15, strip_w, 0.5, strip_h, 0.15),
        (0.15, strip_w, 0.5, strip_h, 0.15),
        (1.0, fig_w - 1.15, 0.5, 3.1, 0.75),
    ]
    fig_h = sum(r[2] + r[3] + r[4] for r in rows)
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=DPI)
    axes = []
    top = fig_h
    for left, width, above, height, below in rows:
        top -= above
        axes.append(fig.add_axes((left / fig_w, (top - height) / fig_h, width / fig_w, height / fig_h)))
        top -= height + below

    # 1. Histogram of the whole section's codes, with the display window.
    ax = axes[0]
    nz = np.nonzero(hist)[0]
    lo, hi = max(0, nz.min() - 2), min(len(hist) - 1, nz.max() + 2)
    xs = np.arange(lo, hi + 1)
    inside = (xs >= dmin) & (xs <= dmax)
    ax.bar(xs[inside], hist[lo:hi + 1][inside], width=0.85, color=BLUE, label="Shown as gray levels")
    ax.bar(xs[~inside], hist[lo:hi + 1][~inside], width=0.85, color=GRAY, hatch="//", edgecolor="white",
           label="Clipped to black or white")
    ax.set_yscale("log")
    for value, text, ha in ((dmin, f"min {dmin:g}\n= black", "right"), (dmax, f"max {dmax:g}\n= white", "left")):
        ax.axvline(value, color="black", linestyle="--", linewidth=2)
        ax.text(value + (-0.6 if ha == "right" else 0.6), hist.max() * 0.9, text, ha=ha, va="top")
    ax.set_title(f"1. Section {int(CONTRAST_SECTION)}: pixels per stored code")
    ax.set_xlabel(f"Code (1 code = {step} camera counts)")
    ax.set_ylabel("Pixels")
    ax.set_xlim(lo - 0.5, hi + 0.5)

    # 2, 3. The same strip from raw counts and from stored codes, both over the display window.
    for i, (title, img) in enumerate((("2. Raw camera counts, leveled", level_counts(raw_strip)),
                                      ("3. Stored codes, leveled (Leveled)", level_codes(code_strip))), start=1):
        ax = axes[i]
        ax.imshow(img, cmap="gray", vmin=0, vmax=1, interpolation="nearest", aspect="equal")
        ax.plot([PROFILE_X, PROFILE_X], [r0, r1 - 1], color=ORANGE, linewidth=4, linestyle=(0, (3, 1.5)))
        ax.set_title(title)
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)

    # 4. Intensities along the dashed line: raw counts against the stored code steps and the noise.
    ax = axes[3]
    dist = np.arange(r1 - r0) * nm_per_px
    centres = prof_code * step + step / 2.0
    ax.plot(dist, prof_raw, color="#444444", linewidth=1.2, label="Raw counts")
    ax.step(dist, centres, where="mid", color=BLUE, linewidth=3, label="Stored code")
    ymin = (min(prof_raw.min(), centres.min()) // step) * step
    ymax = (max(prof_raw.max(), centres.max()) // step + 3) * step  # headroom for the legend
    for edge in np.arange(ymin, ymax + 1, step):
        ax.axhline(edge, color=GRAY, linewidth=0.8, zorder=0, label="Code edges" if edge == ymin else None)
    # Noise bar: plus and minus one sigma around a code centre at the right end.
    xbar = dist[-1] * 1.12
    ybar = (ymin + ymax) / 2 - step
    ax.errorbar([xbar], [ybar], yerr=[[sigma], [sigma]], color=VERMILLION, capsize=6, linewidth=3)
    ax.text(xbar + 0.03 * dist[-1], ybar, "noise\n±1σ", color=VERMILLION, ha="left", va="center")
    ax.set_xlim(0, dist[-1] * 1.42)
    ax.set_ylim(ymin, ymax)
    ax.set_title("4. Down the dashed line")
    ax.set_xlabel("Distance (nm)")
    ax.set_ylabel("Camera counts")
    ax.legend(loc="upper left", frameon=False, fontsize=TEXT_PT - 1, ncol=3, borderaxespad=0.1, columnspacing=0.8,
              handlelength=1.4)

    alt = (f"Four panels, top to bottom, from RC2 section {int(CONTRAST_SECTION)}. 1: a bar chart of how many pixels "
           f"of the section have each stored code, with dashed lines at the display range Nornir chose (min "
           f"{dmin:g} becomes black, max {dmax:g} white); the few codes outside it are hatched gray. 2 and 3: the "
           "same strip of one tile, from the raw camera counts and from the stored codes, both mapped over that "
           "range; they look the same. 4: the intensity down a short line across a pair of membranes: the raw "
           "counts "
           f"wander by about the noise bar, and the stored code follows them in steps of {step} counts "
           f"({k:g} times the noise).")
    inputs = [quantized_xml, channel / "VolumeData.xml", raw_path, code_path]
    return Made("contrast", _to_image(fig), alt, inputs,
                f"Nornir test data RC2_4Square section {int(CONTRAST_SECTION)} (tutorial build, crushed import)")


# ---------------------------------------------------------------------------------------------------------------
# Registration-chain figure
# ---------------------------------------------------------------------------------------------------------------


def _stos_map(block_xml: Path, name: str = "FinalStosMap") -> tuple[int, dict[int, int], list[int], set[int]]:
    """(centre, mapped -> control, sections present, sections never used as control) from a block's StosMap."""
    root = ET.parse(block_xml).getroot()
    node = root.find(f"StosMap[@Name='{name}']")
    if node is None:
        raise ValueError(f"{block_xml} has no StosMap {name}")
    centre = int(node.get("CenterSection"))
    mapped_to: dict[int, int] = {}
    for m in node.findall("Mapping"):
        for s in (m.get("Mapped") or "").split(","):
            if s.strip():
                mapped_to[int(s)] = int(m.get("Control"))
    sections = sorted(int(s.get("Number")) for s in root.findall("Section_Link"))
    nonstos_node = root.find("NonStosSectionNumbers")
    nonstos = {int(v) for v in (nonstos_node.text or "").replace(",", " ").split()} if nonstos_node is not None else set()
    return centre, mapped_to, sections, nonstos


def fig_chain(build: Path) -> Made:
    """Top-to-bottom chain of slice-to-slice registrations, and the pair that spans a missing section."""
    block_xml = build / "TEM" / "VolumeData.xml"
    centre, mapped_to, sections, nonstos = _stos_map(block_xml)
    numbers = list(range(sections[0], sections[-1] + 1))
    present = set(sections)
    # The pair that spans a gap: a mapping whose two sections are not neighbours in number.
    span = next(((m, c) for m, c in sorted(mapped_to.items()) if abs(m - c) > 1), None)

    _style()
    row = 0.62
    diag_h = row * len(numbers) + 0.5
    checker_h = 4.0 if span else 0.0
    fig_w = CHAIN_WIDTH_PX / DPI
    fig = plt.figure(figsize=(fig_w, diag_h + checker_h + 0.6), dpi=DPI)
    total = diag_h + checker_h + 0.6
    ax = fig.add_axes((0.0, (checker_h + 0.3) / total, 1.0, diag_h / total))
    ax.set_xlim(0, fig_w)
    ax.set_ylim(-len(numbers) * row - 0.1, 0.4)
    ax.axis("off")
    ax.text(0.15, 0.25, "1. The registration chain", fontsize=TITLE_PT, weight="bold", va="center")

    bx, bw, bh = 0.4, 1.5, 0.44
    note_x = bx + bw + 0.85
    ys = {n: -(i + 0.6) * row for i, n in enumerate(numbers)}
    for n in numbers:
        y = ys[n]
        if n not in present:
            style = dict(facecolor="white", edgecolor=GRAY, linestyle="--", linewidth=2)
            note, color = "missing", GRAY
        elif n == centre:
            style = dict(facecolor="#FFF1CC", edgecolor="black", linewidth=4)
            note, color = "center (fixed)", "black"
        elif n in nonstos:
            style = dict(facecolor="white", edgecolor=VERMILLION, linestyle=":", linewidth=3)
            note, color = "damaged", VERMILLION
        else:
            style = dict(facecolor="white", edgecolor="black", linewidth=1.5)
            note, color = "", "black"
        ax.add_patch(FancyBboxPatch((bx, y - bh / 2), bw, bh, boxstyle="round,pad=0.02", **style))
        ax.text(bx + bw / 2, y, str(n), ha="center", va="center", fontsize=TITLE_PT,
                color=GRAY if n not in present else "black", weight="bold" if n == centre else "normal")
        if note:
            ax.text(note_x, y, note, ha="left", va="center", color=color, fontsize=TITLE_PT)
    for m, c in mapped_to.items():
        # Arrows on the right of the boxes, from the section that moves to the one it is registered to.
        rad = -0.5 if m < c else 0.5
        arrow = FancyArrowPatch((bx + bw + 0.05, ys[m]), (bx + bw + 0.05, ys[c]),
                                connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>", mutation_scale=22,
                                color=BLUE, linewidth=2.5)
        ax.add_patch(arrow)
    first_note = next(n for n in numbers if n in present and n != centre and n not in nonstos)
    ax.text(note_x, ys[first_note], "→ registers to", ha="left", va="center", color=BLUE, fontsize=TITLE_PT)

    inputs = [block_xml]
    if span:
        d = Data(build, Path("."))
        mapped, control = (f"{span[0]:04d}", f"{span[1]:04d}")
        cpath, mpath = _mosaic_image(d, control), _mosaic_image(d, mapped)
        c, mm = load_gray(cpath), load_gray(mpath)
        grid = _stos_path(d, "Grid16", control, mapped, "Leveled")
        warped = warp_stos(grid, c, mm)
        board = checker_crop(c, warped, (c.shape[0] / 2, c.shape[1] / 2))
        size_in = 3.4
        axc = fig.add_axes(((fig_w - size_in) / 2 / fig_w, 0.25 / total, size_in / fig_w, size_in / total))
        axc.imshow(board, cmap="gray", vmin=0, vmax=1, interpolation="lanczos")
        axc.axis("off")
        fig.text(0.02, (checker_h + 0.2) / total, f"2. {span[0]} on {span[1]}",
                 fontsize=TITLE_PT, weight="bold", va="top")
        inputs += [cpath, mpath, grid]

    alt = ("A column of section numbers from top to bottom, "
           + ", ".join(str(n) + (" (missing, dashed)" if n not in present else " (center, bold)" if n == centre
                                 else "") for n in numbers)
           + ". Curved arrows point from each section to the section it is registered to; every arrow leads "
             "toward the center section, and the arrow from "
           + (f"{span[0]} skips over the missing section to {span[1]}" if span else "each section goes to its neighbour")
           + "."
           + (f" Below, a checkerboard of sections {span[0]} and {span[1]} after grid refinement: cell outlines "
              "continue across the square borders." if span else ""))
    return Made("registration-chain", _to_image(fig), alt, inputs,
                "Nornir test data RC2_4Square (TestIDocBuild output)")


# ---------------------------------------------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------------------------------------------


def main() -> None:
    """Build both figures and write the PNGs and manifest entries."""
    repo = Path(__file__).resolve().parents[2]
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--tutorial-dir", type=Path, default=Path(DEFAULT_TUTORIAL_DIR))
    p.add_argument("--build-dir", type=Path, default=Path(DEFAULT_BUILD_DIR))
    p.add_argument("--out-dir", type=Path, default=Path(r"D:\Docker\Data\connectomes-docs\media\nornir-pipeline"))
    p.add_argument("--static-dir", type=Path, default=repo / "source" / "_static" / "figures" / "nornir-pipeline")
    p.add_argument("--manifest-snippet", type=Path, default=None)
    p.add_argument("--release-tag", default=None)
    args = p.parse_args()

    made = [fig_contrast(args.tutorial_dir), fig_chain(args.build_dir)]
    args.out_dir.mkdir(parents=True, exist_ok=True)
    entries: dict[str, dict] = {}
    for fig in made:
        path = args.out_dir / f"{fig.name}.png"
        save_small_png(fig.image, path)
        size = path.stat().st_size
        if size < STATIC_LIMIT_BYTES:
            args.static_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, args.static_dir / path.name)
        print(f"{path} {fig.image.width}x{fig.image.height} {size} bytes"
              f"{'' if size < STATIC_LIMIT_BYTES else ' (too large, not copied)'}")
        entries[f"nornir-pipeline/{path.name}"] = {
            "script": SCRIPT_REL,
            "inputs": [{"path": str(i), "sha256": sha256(i)} for i in fig.inputs],
            "output_sha256": sha256(path),
            "data": fig.data,
            "alt": fig.alt,
            "release_tag": args.release_tag,
        }
    if args.manifest_snippet is not None:
        args.manifest_snippet.parent.mkdir(parents=True, exist_ok=True)
        args.manifest_snippet.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
