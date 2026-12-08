# To regenerate (from D:\src\git\connectomes-docs), on a fresh copy of the test data built with the published image:
#   D:\src\git\nornir\venv\pyre314\Scripts\python.exe media\scripts\nornir_stage_clips.py --build-dir <volume> --out-dir <dir> --manifest-snippet <file.json> --release-tag <tag>
"""Five short clips, one per stage of the Nornir TEM pipeline, from real builds of the Nornir test data.

Each clip shows what one stage does to the tissue images, before and after, drawn from the files the build wrote
(tiles, ``.mosaic``, ``.stos``, assembled images, prune scores); nothing is drawn by hand:

1. ``import-prune``: the tiles of one section at their stage positions, then every tile's prune score against the
   build's cutoff, with the border band the score is measured in.
2. ``mosaic-seams``: the overlap of two tiles at full resolution placed by the stage, after Translate and after grid
   refine, as a magenta/green overlay and as a flip between the two tiles.
3. ``assemble``: the whole section with the tiles averaged at their stage positions, a full-resolution close-up where
   four tiles meet fading to the assembled tileset (``AssembleTiles``, the same Grid mosaic), then the whole
   assembled section.
4. ``section-registration``: two neighbouring sections before registration, after brute force and after grid
   refine, as a magenta/green overlay and as a flip between the two sections.
5. ``slice-to-volume``: three sections stepped through as built, then in the volume (``Registered_TEM`` images).

Clips 4 and 5 show crops with each section's gray levels evened out (``contrast``), because neighbouring Leveled
images differ a lot in brightness.

Colour never carries the meaning alone: every overlay is followed by a flip between its two images (two per second,
well under the three flashes a second WCAG allows), where agreement shows as a still picture and disagreement as a
jump, and the badge names the image on screen.

Clips 1-3 read ``--build-dir``: a volume folder made by ``TEMImport`` and ``TEMBuild`` on a fresh copy of
nornir-testdata ``PlatformRaw/IDOC/RC2_4Square`` sections 691 and 693 to 695 (crushed import). Clips 4-5 read
``--registration-build-dir``, by default Nornir's ``TestIDocBuild`` test build (see ``REGISTRATION_DATA`` for why).
Run it with a Python that has ``nornir_imageregistration`` and matplotlib (Nornir's
``pyre314`` venv)::

    D:\\src\\git\\nornir\\venv\\pyre314\\Scripts\\python.exe media\\scripts\\nornir_stage_clips.py --build-dir <volume>

Options:

* ``--build-dir``: the volume folder (holds ``TEM/<section>``).
* ``--registration-build-dir``: the build for clips 4-5 (default ``nornir_pipeline_figures.DEFAULT_BUILD_DIR``).
* ``--out-dir``: where the clips go (webm, mp4, still, vtt per clip).
* ``--static-dir``: copies for a local site build (default ``source/_static/figures/nornir-stage-clips``).
* ``--manifest-snippet`` and ``--release-tag``: write ``media/manifest.json`` entries for the 20 files.
* ``--only``: make only the named clips.

Layout and encoding come from ``anim_common.py``; tile placement, overlays and warping from
``nornir_pipeline_figures.py``; prune scores and the display window from ``nornir_prune_pyramid_figures.py``.
"""
from __future__ import annotations

import argparse
import json
import sys
import textwrap
from contextlib import contextmanager
from pathlib import Path
from typing import Callable, Iterator

import numpy as np
from numpy.typing import NDArray
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anim_common as ac  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import patheffects  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

import nornir_pipeline_figures as npf  # noqa: E402
from nornir_prune_pyramid_figures import (  # noqa: E402
    _display_window, _prune_data, _scored_band, _tile_name, _tileset,
)

SCRIPT_REL = "media/scripts/nornir_stage_clips.py"
GROUP = "nornir-stage-clips"
DATA = ("Nornir test data RC2_4Square sections 691 and 693-695, a fresh copy built with the published nornir image "
        "(prod-1.7.43, crushed import)")
#: The registration clips come from Nornir's TestIDocBuild test build instead (the build the page's figures use):
#: the published TEMAlign brute force (downsample 64, and 16 in a trial) chose wrong poses for 694 -> 693 on these
#: four-tile sections (weights under 3, logged as ambiguous), and a clip of a wrong registration would mislead.
REGISTRATION_DATA = "Nornir test data RC2_4Square (TestIDocBuild output)"
#: Section of the per-section clips (import, mosaic, assemble), the registered pair and the fly-through sections.
SECTION = "0693"
PAIR = ("0693", "0694")  # (control, mapped)
FLY = ("0693", "0694", "0695")
#: Frame height; the width is ``ac.WIDTH``. Caption band, header, the image, a plot or legend, blank bottom.
HEIGHT = 948
#: Caption band: up to three lines of ``ac.CAPTION_PX`` type (the clips are short, so the captions are too).
TOP = 132
IMG_TOP, IMG_SIZE = TOP + 50, 560
BELOW_TOP = IMG_TOP + IMG_SIZE + 12
#: Side of the full-resolution crop around the seam of two tiles (clip 2), in pixels.
SEAM_CROP = 800
#: Side of the full-resolution close-up where four tiles meet (clip 3), in pixels.
ZOOM = 1200
#: Side of the crop of the slice-to-slice and slice-to-volume clips, in pixels at downsample 16.
SECTION_CROP = 320
STOS_LEVEL = 16
#: Spread of the evened-out gray levels in clips 4 and 5 (see ``contrast``).
CONTRAST_SD = 0.2
#: One flip between two images lasts this long (two flips a second).
FLIP_SECONDS = 0.5
HALO = [patheffects.withStroke(linewidth=4, foreground="black")]


def wrap(text: str) -> str:
    """Wrap a caption to the frame width at ``ac.CAPTION_PX``."""
    lines = textwrap.wrap(text, 46)
    assert len(lines) <= 3, text
    return "\n".join(lines)


# ---------------------------------------------------------------------------------------------------------------
# Frame
# ---------------------------------------------------------------------------------------------------------------


class Clip:
    """One captioned clip: header, an image with a badge, and a plot or a legend line below it."""

    def __init__(self, out_dir: Path, base: str, title: str, plot: bool = False) -> None:
        self.fig = plt.figure(figsize=(ac.WIDTH / 100, HEIGHT / 100), dpi=100, facecolor="white")
        self.fig.text(16 / ac.WIDTH, 1 - (TOP + 10) / HEIGHT, title, va="top", ha="left",
                      fontsize=ac.px_to_pt(ac.HEADER_PX), fontweight="bold")
        self.ax = self.fig.add_axes(self.box((ac.WIDTH - IMG_SIZE) / 2, IMG_TOP, IMG_SIZE, IMG_SIZE))
        self.ax.set_axis_off()
        self.im = None
        self.badge = self.ax.text(0.015, 0.985, "", transform=self.ax.transAxes, va="top", ha="left", zorder=5,
                                  fontsize=ac.px_to_pt(26), fontweight="bold",
                                  bbox=dict(facecolor="white", edgecolor="black", boxstyle="square,pad=0.3"))
        self.caption = self.fig.text(16 / ac.WIDTH, 1 - 8 / HEIGHT, "", ha="left", va="top",
                                     fontsize=ac.px_to_pt(ac.CAPTION_PX), linespacing=1.25)
        self.legend = self.fig.text(0.5, 1 - BELOW_TOP / HEIGHT, "", ha="center", va="top",
                                    fontsize=ac.px_to_pt(ac.PLOT_PX))
        self.plot = self.fig.add_axes(self.box(150, BELOW_TOP + 4, 600, 86)) if plot else None
        self.movie = ac.Movie(out_dir, base, self.fig, crf=(44, 30))

    @staticmethod
    def box(left: float, top: float, bw: float, bh: float) -> list[float]:
        """Figure coordinates of a box given in pixels from the top left."""
        return [left / ac.WIDTH, 1 - (top + bh) / HEIGHT, bw / ac.WIDTH, bh / HEIGHT]

    def say(self, text: str) -> None:
        """Burn ``text`` into the caption band and start its WebVTT cue."""
        self.caption.set_text(wrap(text))
        self.movie.caption(text)

    def show(self, arr: NDArray[np.float32], badge: str | None = None) -> None:
        """Put a 0-1 gray (H, W) or colour (H, W, 3) image in the image box."""
        rgb = np.repeat(arr[..., None], 3, axis=2) if arr.ndim == 2 else arr
        rgb = np.clip(rgb, 0.0, 1.0)
        if self.im is None or self.im.get_array().shape != rgb.shape:
            if self.im is not None:
                self.im.remove()
            self.im = self.ax.imshow(rgb, interpolation="lanczos")
            self.ax.set_xlim(-0.5, rgb.shape[1] - 0.5)
            self.ax.set_ylim(rgb.shape[0] - 0.5, -0.5)
        else:
            self.im.set_data(rgb)
        if badge is not None:
            self.badge.set_text(badge)
            self.badge.set_visible(bool(badge))

    def hold(self, seconds: float) -> None:
        self.movie.hold(seconds)

    def fade(self, a: NDArray[np.float32], b: NDArray[np.float32], seconds: float, badge_a: str,
             badge_b: str) -> None:
        """Cross-fade from ``a`` to ``b``; the badge switches half way."""
        n = max(2, round(seconds * self.movie.fps))
        for k in range(1, n + 1):
            t = k / n
            self.show((1 - t) * a + t * b, badge_b if t >= 0.5 else badge_a)
            self.movie.frame()

    def flip(self, a: NDArray[np.float32], b: NDArray[np.float32], badge_a: str, badge_b: str,
             flips: int = 4) -> None:
        """Alternate ``a`` and ``b``, ``FLIP_SECONDS`` each: agreement looks still, disagreement jumps."""
        for i in range(flips):
            self.show(a if i % 2 == 0 else b, badge_a if i % 2 == 0 else badge_b)
            self.hold(FLIP_SECONDS)

    def close(self) -> dict[str, Path]:
        paths = self.movie.close()
        plt.close(self.fig)
        return paths


# ---------------------------------------------------------------------------------------------------------------
# Reading the build
# ---------------------------------------------------------------------------------------------------------------


def channel(build: Path, section: str) -> Path:
    """The TEM channel folder of a section."""
    return build / "TEM" / section / "TEM"


@contextmanager
def decoded_tiles(window: tuple[float, float]) -> Iterator[None]:
    """Make ``npf.place_tiles`` read crushed tiles through the section's display window.

    ``npf.load_gray`` stretches each tile on its own, which would make a brightness step at every seam. Decoding
    each tile's codes with the step and offset in its ``nornir_crush`` chunk and mapping them over the one window the
    import chose shows every tile with the same gray scale, as Viking does.
    """
    original = npf.load_gray
    npf.load_gray = lambda path: decode_tile(path, window)
    try:
        yield
    finally:
        npf.load_gray = original


def decode_tile(path: Path, window: tuple[float, float]) -> NDArray[np.float32]:
    """A crushed tile as 0-1 gray over the section's display window.

    Decoded with the step and offset in the tile's own ``nornir_crush`` chunk. Code 0 is the darkest real value
    here (the dense dark structure in section 693 has it), so it is not treated as "no image": the tile's extent
    comes from the mosaic instead.
    """
    with Image.open(path) as im:
        chunk = json.loads(im.text["nornir_crush"])
        codes = np.asarray(im).astype(np.float64)
    counts = (codes + 0.5) * float(chunk["step"]) + float(chunk["offset"])
    lo, hi = window
    return np.clip((counts - lo) / (hi - lo), 0.0, 1.0).astype(np.float32)


def tileset_region(ch: Path, level: int, top: float, left: float, size: tuple[int, int],
                   window: tuple[float, float]) -> tuple[NDArray[np.float32], list[Path]]:
    """Part of the section's assembled tileset (``AssembleTiles``, the Grid mosaic drawn at full resolution).

    ``top`` and ``left`` are mosaic coordinates at full resolution; ``size`` is (h, w) in pixels of ``level``.
    """
    tdir, root, levels = _tileset(ch)
    tw, th = int(root.get("TileXDim")), int(root.get("TileYDim"))
    ldir = tdir / levels[level].get("Path")
    y0, x0 = int(round(top / level)), int(round(left / level))
    out = np.zeros(size, dtype=np.float32)
    used: list[Path] = []
    for iy in range(max(0, y0 // th), (y0 + size[0] - 1) // th + 1):
        for ix in range(max(0, x0 // tw), (x0 + size[1] - 1) // tw + 1):
            p = ldir / _tile_name(root, ix, iy)
            if not p.exists():
                continue
            tile = decode_tile(p, window)
            ty, tx = iy * th - y0, ix * tw - x0  # tile's top left in the output
            sy0, sx0 = max(0, -ty), max(0, -tx)
            dy0, dx0 = max(0, ty), max(0, tx)
            h = min(th - sy0, size[0] - dy0)
            w = min(tw - sx0, size[1] - dx0)
            if h > 0 and w > 0:
                out[dy0:dy0 + h, dx0:dx0 + w] = tile[sy0:sy0 + h, sx0:sx0 + w]
                used.append(p)
    return out, used


def contrast(arr: NDArray[np.float32]) -> NDArray[np.float32]:
    """Even out one section's gray levels for viewing beside another: the same mean and spread for every section.

    Neighbouring sections' Leveled images differ in brightness and contrast (in the prod-1.7.43 build the median gray
    of 693 is about 1.6 times that of 694), so an overlay of the raw images is one colour almost everywhere. Mapping
    each crop's tissue to mean 0.5 and standard deviation ``CONTRAST_SD`` makes an overlay gray where the tissue
    agrees. Pixels outside the section (0) stay black.
    """
    tissue = arr > 0
    out = np.zeros_like(arr, dtype=np.float32)
    if tissue.any():
        values = arr[tissue]
        out[tissue] = np.clip(0.5 + CONTRAST_SD * (values - values.mean()) / max(values.std(), 1e-6), 0.0, 1.0)
    return out


def load_8bit(path: Path) -> NDArray[np.float32]:
    """An 8-bit image as written (no stretch), 0-1."""
    arr = np.asarray(Image.open(path)).astype(np.float32)
    return (arr.mean(axis=2) if arr.ndim == 3 else arr) / 255.0


def leveled(build: Path, section: str, level: int = STOS_LEVEL, channel_name: str = "TEM") -> Path:
    return build / "TEM" / section / channel_name / "Leveled" / "Images" / f"{level:03d}" / f"{section}_TEM_Leveled.png"


def stos(build: Path, group: str, control: str, mapped: str) -> Path:
    """The one ``.stos`` of a pair in a StosGroup folder."""
    found = sorted((build / "TEM" / group).glob(f"{int(mapped)}-{int(control)}_*.stos"))
    if len(found) != 1:
        raise SystemExit(f"{build / 'TEM' / group}: expected one {int(mapped)}-{int(control)} .stos, found {found}")
    return found[0]


def group_level(build: Path, prefix: str) -> tuple[str, int]:
    """The StosGroup folder whose name starts with ``prefix`` (e.g. StosBrute64) and its downsample."""
    found = sorted(p.name for p in (build / "TEM").glob(f"{prefix}*") if p.is_dir() and p.name[len(prefix):].isdigit())
    if not found:
        raise SystemExit(f"no {prefix}<downsample> folder in {build / 'TEM'}")
    name = max(found, key=lambda n: int(n[len(prefix):]))
    return name, int(name[len(prefix):])


def grid_mosaic(ch: Path) -> Path:
    found = sorted(ch.glob("Grid_*.mosaic"))
    if len(found) != 1:
        raise SystemExit(f"{ch}: expected one Grid_*.mosaic, found {found}")
    return found[0]


def translated_mosaic(ch: Path) -> Path:
    found = sorted(ch.glob("Translated_*.mosaic"))
    if len(found) != 1:
        raise SystemExit(f"{ch}: expected one Translated_*.mosaic, found {found}")
    return found[0]


def crop(arr: NDArray, center: tuple[float, float], side: int) -> NDArray:
    return npf.crop_center(arr, center, (side, side))


# ---------------------------------------------------------------------------------------------------------------
# The five clips. Each returns (output paths, input files, alt texts).
# ---------------------------------------------------------------------------------------------------------------

Result = tuple[dict[str, Path], list[Path], dict[str, str]]


def clip_import_prune(build: Path, out: Path) -> Result:
    ch = channel(build, SECTION)
    pd = _prune_data(ch)
    window = _display_window(ch)
    stage = ch / "Stage.mosaic"
    with decoded_tiles(window):
        placed, _, _ = npf.place_tiles(stage, pd["tile_dir"], pd["level"])
    image = npf.mean_of_tiles(placed)
    names = sorted(placed.masks)
    n = int(SECTION)

    clip = Clip(out, "import-prune", f"1 of 5: Import and prune, section {n}", plot=True)
    clip.show(image, "Stage positions")
    # Tile outlines and numbers, drawn from where each tile lands; the dashed inner box is the unscored centre.
    inner_boxes = []
    for i, name in enumerate(names, 1):
        ys, xs = np.nonzero(placed.masks[name])
        y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
        r = Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="white", lw=2.5, zorder=3)
        r.set_path_effects(HALO)
        clip.ax.add_patch(r)
        clip.ax.text((x0 + x1) / 2, (y0 + y1) / 2, str(i), ha="center", va="center", zorder=4,
                     fontsize=ac.px_to_pt(28),
                     fontweight="bold", bbox=dict(facecolor="white", edgecolor="black", boxstyle="circle,pad=0.25"))
        th, tw = y1 - y0 + 1, x1 - x0 + 1
        top, bottom, left, right = _scored_band(th, tw, pd["overlap"])
        inner = Rectangle((x0 + left, y0 + top), right - left, bottom - top, fill=False, ec="white", lw=2,
                          ls="--", zorder=3, visible=False)
        inner.set_path_effects(HALO)
        clip.ax.add_patch(inner)
        inner_boxes.append(inner)

    scores = [pd["scores"][name] for name in names]
    cutoff = pd["threshold"]
    ax = clip.plot
    assert ax is not None
    xmax = max(max(scores), cutoff) * 1.15
    ax.set_xlim(0, xmax)
    ax.set_ylim(len(names) + 0.5, 0.5)
    ax.axvspan(0, cutoff, facecolor="0.92", hatch="//", edgecolor="0.6", lw=0)
    ax.axvline(cutoff, color="black", ls="--", lw=2)
    ax.set_yticks(range(1, len(names) + 1), [f"Tile {i}" for i in range(1, len(names) + 1)])
    ax.set_xlabel(f"Prune score (hatched, below the {cutoff:g} cutoff: removed)",
                  fontsize=ac.px_to_pt(ac.PLOT_PX))
    ax.tick_params(labelsize=ac.px_to_pt(ac.PLOT_PX))
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    bars = ax.barh(range(1, len(names) + 1), [0] * len(names), color="0.25", height=0.6)
    ax.set_visible(False)

    clip.say("Import places each tile where the microscope stage recorded it. The overlaps do not match yet.")
    clip.hold(3.0)
    clip.say("Prune scores the texture in each tile's border, outside the dashed box: the strip it shares with "
             "its neighbours.")
    for r in inner_boxes:
        r.set_visible(True)
    ax.set_visible(True)
    steps = round(1.5 * ac.FPS)
    for k in range(1, steps + 1):
        for bar, s in zip(bars, scores):
            bar.set_width(s * k / steps)
        clip.movie.frame()
    clip.hold(2.0)
    kept = sum(s >= cutoff for s in scores)
    verdict = ("Here every tile stays." if kept == len(scores)
               else f"Here {len(scores) - kept} of {len(scores)} tiles fall below it.")
    clip.say(f"A tile below the cutoff (resin, a fold) leaves the mosaic, so it can't pull its neighbours out of "
             f"place. {verdict}")
    clip.hold(3.5)
    paths = clip.close()
    inputs = [stage, *pd["inputs"], *sorted(pd["tile_dir"].glob("*.png"))]
    desc = (f"Movie, {clip.movie.seconds:.0f} seconds, with captions: the {len(names)} tiles of RC2 section {n} "
            f"placed where the microscope stage recorded them, outlined and numbered, then a bar per tile growing "
            f"to its prune score next to a dashed cutoff line at {cutoff:g}; {verdict.lower()}")
    alts = {"webm": desc + " (VP9 WebM)", "mp4": desc + " (H.264 MP4)",
            "still": f"The {len(names)} tiles of RC2 section {n} at their stage positions, each with a dashed box "
                     f"marking the unscored centre, above a bar chart of their prune scores and the cutoff.",
            "vtt": "Captions of the import and prune clip in WebVTT."}
    return paths, inputs, alts


def clip_mosaic_seams(build: Path, out: Path) -> Result:
    ch = channel(build, SECTION)
    window = _display_window(ch)
    tp = ch / "Quantized" / "TilePyramid"
    mosaics = [("Stage", ch / "Stage.mosaic"), ("Translate", translated_mosaic(ch)), ("Grid refine", grid_mosaic(ch))]
    n = int(SECTION)
    states = []
    with decoded_tiles(window):
        final4, _, _ = npf.place_tiles(mosaics[-1][1], tp / "004", 4)
        pair = npf.largest_overlap_pair(final4)
        for label, path in mosaics:
            placed4, origin4, _ = npf.place_tiles(path, tp / "004", 4)
            cy, cx = npf.overlap_center(placed4, pair)
            origin = (origin4[0] + cy * 4 - SEAM_CROP / 2, origin4[1] + cx * 4 - SEAM_CROP / 2)
            placed, _, _ = npf.place_tiles(path, tp / "001", 1, origin, (SEAM_CROP, SEAM_CROP))
            a, b = pair
            ma, mb = placed.masks[a], placed.masks[b]
            ia, ib = placed.images[a], placed.images[b]
            centre = (SEAM_CROP / 2, SEAM_CROP / 2)
            overlay = npf.seam_overlay(placed, pair, centre, (SEAM_CROP, SEAM_CROP))
            faded = lambda img: 0.45 + 0.55 * img  # noqa: E731
            only_a = np.where(ma, ia, np.where(mb, faded(ib), 1.0))
            only_b = np.where(mb, ib, np.where(ma, faded(ia), 1.0))
            states.append((label, overlay, only_a, only_b))
    texts = {
        "Stage": "Placed by the stage, two tiles disagree where they overlap: membranes show twice, and the flip "
                 "jumps.",
        "Translate": "Translate slides whole tiles until their overlaps agree: the overlap turns gray, the flip "
                     "barely moves.",
        "Grid refine": "Grid refine moves each part of a tile, so membranes meet at the seam instead of being cut "
                       "or doubled.",
    }
    clip = Clip(out, "mosaic-seams", f"2 of 5: Mosaic, two tiles of section {n}")
    clip.legend.set_text("Overlap: tile 1 magenta, tile 2 green, gray where they agree.\n"
                         "Then the view flips between tile 1 and tile 2.")
    for label, overlay, only_a, only_b in states:
        clip.say(texts[label])
        clip.show(overlay, f"{label}: overlay")
        clip.hold(1.6)
        clip.flip(only_a, only_b, f"{label}: tile 1", f"{label}: tile 2")
    clip.show(states[-1][1], f"{states[-1][0]}: overlay")
    clip.hold(1.2)
    paths = clip.close()
    inputs = [p for _, p in mosaics] + [tp / lvl / name for lvl in ("004", "001") for name in pair]
    desc = (f"Movie, {clip.movie.seconds:.0f} seconds, with captions: where two tiles of RC2 section {n} overlap, at "
            "full resolution, placed by the stage, after Translate and after grid refine. Each state is shown as a "
            "magenta and green overlay, then flips between the two tiles: placed by the stage the membranes show "
            "twice and jump; after Translate and grid refine the overlap is gray and the flip barely moves")
    alts = {"webm": desc + " (VP9 WebM)", "mp4": desc + " (H.264 MP4)",
            "still": f"The overlap of two tiles of RC2 section {n} after grid refine, one tile in magenta and one "
                     "in green: the overlap is gray because the tiles agree.",
            "vtt": "Captions of the mosaic seams clip in WebVTT."}
    return paths, inputs, alts


def crossing(placed: "npf.PlacedTiles") -> tuple[float, float]:
    """Centre (y, x, canvas pixels) of the area covered by the most tiles: where the tiles meet."""
    count = sum(m.astype(np.int32) for m in placed.masks.values())
    ys, xs = np.nonzero(count == count.max())
    return float(ys.mean()), float(xs.mean())


def clip_assemble(build: Path, out: Path) -> Result:
    ch = channel(build, SECTION)
    window = _display_window(ch)
    tp = ch / "Quantized" / "TilePyramid"
    stage, grid = ch / "Stage.mosaic", grid_mosaic(ch)
    half = ZOOM / 2
    with decoded_tiles(window):
        placed4, _, shape4 = npf.place_tiles(stage, tp / "004", 4)
        sy, sx = crossing(placed4)
        zoom_placed, _, _ = npf.place_tiles(stage, tp / "001", 1, (sy * 4 - half, sx * 4 - half), (ZOOM, ZOOM))
        grid4, _, gshape4 = npf.place_tiles(grid, tp / "004", 4)
        gy, gx = crossing(grid4)
    before_full = npf.mean_of_tiles(placed4)
    before_zoom = npf.mean_of_tiles(zoom_placed)
    after_full, used4 = tileset_region(ch, 4, 0, 0, gshape4, window)
    after_zoom, used1 = tileset_region(ch, 1, gy * 4 - half, gx * 4 - half, (ZOOM, ZOOM), window)
    n = int(SECTION)
    side4 = ZOOM / 4

    clip = Clip(out, "assemble", f"3 of 5: Assemble, section {n}")
    box = Rectangle((sx - side4 / 2, sy - side4 / 2), side4, side4, fill=False, ec="white", lw=2.5, ls="--",
                    zorder=3)
    box.set_path_effects(HALO)
    clip.ax.add_patch(box)
    clip.say("The tiles at their stage positions, averaged where they overlap. The box is where four tiles meet.")
    clip.show(before_full, "Tiles at stage positions")
    clip.hold(3.0)
    box.set_visible(False)
    clip.say("Close up at full resolution: the stage error shows each membrane twice where the tiles overlap.")
    clip.show(before_zoom, "Stage positions, close up")
    clip.hold(3.0)
    clip.say("Assembled through the refined mosaic: one image, each membrane once and not cut at a seam.")
    clip.fade(before_zoom, after_zoom, 1.0, "Stage positions, close up", "Assembled, close up")
    clip.hold(3.0)
    clip.say("The whole section is now one seamless image, which registration reads next.")
    box.set_xy((gx - side4 / 2, gy - side4 / 2))
    box.set_visible(True)
    clip.show(after_full, "Assembled")
    clip.hold(3.0)
    paths = clip.close()
    desc = (f"Movie, {clip.movie.seconds:.0f} seconds, with captions: RC2 section {n}, first its tiles averaged at "
            "their stage positions with a box where four tiles meet; then a full-resolution close-up of that place, "
            "where membranes show twice, fading to the assembled image of the same place, where each membrane "
            "shows once; last the whole assembled section, one seamless image")
    alts = {"webm": desc + " (VP9 WebM)", "mp4": desc + " (H.264 MP4)",
            "still": f"The assembled image of RC2 section {n}: one continuous image of the section with no visible "
                     "seams, a dashed box where four tiles meet.",
            "vtt": "Captions of the assemble clip in WebVTT."}
    inputs = [stage, grid, *sorted(tp.glob("00[14]/*.png")), *sorted(set(used4 + used1))]
    return paths, inputs, alts


def clip_section_registration(build: Path, out: Path) -> Result:
    control, mapped = PAIR
    brute_group, brute_level = group_level(build, "StosBrute")
    grid_group, grid_level = "Grid16", 16
    cpath, mpath = leveled(build, control), leveled(build, mapped)
    c, m = load_8bit(cpath), load_8bit(mpath)
    brute = stos(build, brute_group, control, mapped)
    grid = stos(build, grid_group, control, mapped)
    states = [
        ("Before", npf.pad_to(m, c.shape)),
        ("Brute force", npf.warp_stos(brute, c, m, scale=brute_level / STOS_LEVEL)),
        ("Grid refine", npf.warp_stos(grid, c, m, scale=grid_level / STOS_LEVEL)),
    ]
    centre = (c.shape[0] / 2, c.shape[1] / 2)
    cc = contrast(crop(c, centre, SECTION_CROP))
    nc, nm = int(control), int(mapped)
    texts = {
        "Before": f"Sections {nm} and {nc} as built: unrelated tissue overlaps, and the flip between them jumps.",
        "Brute force": f"Brute force turns and shifts {nm} to fit {nc}: cell outlines overlap, with small "
                       "differences left.",
        "Grid refine": f"Grid refine nudges each part of {nm}, so a neurite stays on the same cell from section to "
                       "section.",
    }
    clip = Clip(out, "section-registration", f"4 of 5: Register section {nm} to {nc}")
    clip.legend.set_text(f"Overlay: section {nm} magenta, {nc} green, gray where they agree.\n"
                         f"Then the view flips between section {nm} and {nc}.")
    last = None
    for label, warped in states:
        cm = contrast(crop(warped, centre, SECTION_CROP))
        overlay = ac.magenta_green(cm, cc)
        clip.say(texts[label])
        clip.show(overlay, f"{label}: overlay")
        clip.hold(1.6)
        clip.flip(cm, cc, f"{label}: {nm}", f"{label}: {nc}")
        last = (label, overlay)
    assert last is not None
    clip.show(last[1], f"{last[0]}: overlay")
    clip.hold(1.2)
    paths = clip.close()
    desc = (f"Movie, {clip.movie.seconds:.0f} seconds, with captions: neighbouring RC2 sections {nm} and {nc} "
            "before registration, after brute force and after grid refine, each as a magenta and green overlay and "
            "then flipping between the two sections. Before, unrelated tissue overlaps and the view jumps; after "
            "brute force and grid refine the cell profiles and a dark gap between them stay in place when the "
            "view flips, while their fine detail changes from section to section")
    alts = {"webm": desc + " (VP9 WebM)", "mp4": desc + " (H.264 MP4)",
            "still": f"RC2 section {nm} (magenta) over section {nc} (green) after grid refine: the cell "
                     "profiles and a dark gap of the two sections on top of each other.",
            "vtt": "Captions of the section registration clip in WebVTT."}
    return paths, [cpath, mpath, brute, grid], alts


def clip_slice_to_volume(build: Path, out: Path) -> Result:
    built = {s: load_8bit(leveled(build, s)) for s in FLY}
    shape = (max(a.shape[0] for a in built.values()), max(a.shape[1] for a in built.values()))
    as_built = {s: npf.pad_to(a, shape) for s, a in built.items()}
    # In the volume: the images Nornir drew through each section's slice-to-volume transform (Registered_TEM).
    centre_section = center_of(build, group_level(build, "SliceToVolume")[0])
    inputs = [leveled(build, s) for s in FLY] + [leveled(build, s, channel_name="Registered_TEM") for s in FLY]
    in_volume = {s: load_8bit(leveled(build, s, channel_name="Registered_TEM")) for s in FLY}
    # Crop where every section has tissue in the volume.
    ys, xs = np.nonzero(np.logical_and.reduce([in_volume[s] > 0 for s in FLY]))
    vcentre = (float(ys.mean()), float(xs.mean()))
    bcentre = (shape[0] / 2, shape[1] / 2)
    seq = list(FLY) + list(FLY[-2::-1])  # 693 694 695 694 693

    clip = Clip(out, "slice-to-volume", "5 of 5: Slice to volume, three sections")
    clip.legend.set_text("Watch the ring: it marks the same place in every section.")
    ring = plt.Circle((SECTION_CROP / 2, SECTION_CROP / 2), SECTION_CROP * 0.12, fill=False, ec="white", lw=3,
                      zorder=3)
    ring.set_path_effects(HALO)
    clip.ax.add_patch(ring)

    def step_through(frames: dict[str, NDArray[np.float32]], centre: tuple[float, float], what: str) -> None:
        crops = {s: contrast(crop(frames[s], centre, SECTION_CROP)) for s in FLY}
        clip.show(crops[seq[0]], f"{int(seq[0])} {what}")
        clip.hold(0.9)
        for prev, nxt in zip(seq, seq[1:]):
            clip.fade(crops[prev], crops[nxt], 0.3, f"{int(prev)} {what}", f"{int(nxt)} {what}")
            clip.hold(0.9)

    clip.say("As built, each section has its own coordinates: from section to section, the tissue under the ring "
             "shifts.")
    step_through(as_built, bcentre, "as built")
    clip.say(f"Slice-to-volume maps every section onto the centre section ({int(centre_section)}): the same cells "
             "stay under the ring.")
    step_through(in_volume, vcentre, "in the volume")
    clip.hold(0.8)
    paths = clip.close()
    first, last = int(FLY[0]), int(FLY[-1])
    desc = (f"Movie, {clip.movie.seconds:.0f} seconds, with captions: RC2 sections {first} to {last} stepped "
            "through forward and back at the same place, with a ring marking that place. As built, the tissue "
            "under the ring jumps from section to section; in the volume, after slice-to-volume, the same cells "
            "stay under the ring and change shape gradually")
    alts = {"webm": desc + " (VP9 WebM)", "mp4": desc + " (H.264 MP4)",
            "still": f"RC2 section {first} in the volume, with a ring marking the place to watch.",
            "vtt": "Captions of the slice-to-volume clip in WebVTT."}
    return paths, inputs, alts


def center_of(build: Path, group: str) -> str:
    """The build's centre section: the one section with no slice-to-volume transform of its own."""
    names = {p.stem.split("_")[0] for p in (build / "TEM" / group).glob("*.stos")}
    mapped = {n.split("-")[0] for n in names}
    controls = {n.split("-")[1] for n in names}
    found = sorted(controls - mapped)
    if len(found) != 1:
        raise SystemExit(f"cannot tell the centre section from SliceToVolume: controls {controls}, mapped {mapped}")
    return f"{int(found[0]):04d}"


#: Clips drawn from ``--registration-build-dir``.
REGISTRATION_CLIPS = ("section-registration", "slice-to-volume")
CLIPS: dict[str, Callable[[Path, Path], Result]] = {
    "import-prune": clip_import_prune,
    "mosaic-seams": clip_mosaic_seams,
    "assemble": clip_assemble,
    "section-registration": clip_section_registration,
    "slice-to-volume": clip_slice_to_volume,
}


def main() -> None:
    repo = Path(__file__).resolve().parents[2]
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--build-dir", type=Path, required=True,
                   help="the volume folder of the fresh build (holds TEM/<section>), for clips 1-3")
    p.add_argument("--registration-build-dir", type=Path, default=Path(npf.DEFAULT_BUILD_DIR),
                   help="the build whose registration clips 4-5 show (default: the TestIDocBuild test build)")
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--static-dir", type=Path, default=repo / "source" / "_static" / "figures" / GROUP)
    p.add_argument("--manifest-snippet", type=Path, default=None)
    p.add_argument("--release-tag", default=None)
    p.add_argument("--only", nargs="*", choices=sorted(CLIPS), default=None)
    args = p.parse_args()
    entries: dict[str, dict] = {}
    for name, make in CLIPS.items():
        if args.only and name not in args.only:
            continue
        registration = name in REGISTRATION_CLIPS
        paths, inputs, alts = make(args.registration_build_dir if registration else args.build_dir, args.out_dir)
        data = REGISTRATION_DATA if registration else DATA
        ac.copy_to_static(paths, args.static_dir)
        hashed = [{"path": str(i), "sha256": ac.sha256(i)} for i in inputs]
        for kind, path in paths.items():
            entries[f"{GROUP}/{path.name}"] = {"script": SCRIPT_REL, "inputs": hashed,
                                               "output_sha256": ac.sha256(path), "data": data, "alt": alts[kind],
                                               "release_tag": args.release_tag}
    if args.manifest_snippet:
        args.manifest_snippet.parent.mkdir(parents=True, exist_ok=True)
        args.manifest_snippet.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
