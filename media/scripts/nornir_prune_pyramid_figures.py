"""Prune and tile-pyramid figures for the Nornir explanation pages.

Two figures, each drawn top to bottom so they stay readable in a phone-width column:

* ``nornir-pipeline/prune.png`` (page "What the Nornir TEM pipeline does to the images", Prune): every tile's prune
  score as Nornir wrote it (``PruneScores*.txt``), sorted, with the cutoff the build used, and the lowest-scoring tile
  beside a typical one, with the border band the score is measured in drawn on each.
* ``nornir-volume/tile-pyramid.png`` (page "How a Nornir volume folder is organised"): one section's 512 px display
  tiles (the ``Tileset`` that ``AssembleTiles`` writes) at three pyramid levels, with the tile grid, the part of the
  section a 1280 x 800 pixel view covers at that level's zoom, and the tiles a viewer loads for it.

Data: the tutorial build (RC2 sections 695 and 696, crushed import, ``nornir:prod``). Every number in the figures is
read from the build (``VolumeData.xml``, the prune score files, the ``.mosaic`` files, the tile files on disk);
nothing is typed in by hand. The script recomputes every prune score with Nornir's own ``image_stats.Prune`` on the
downsample-4 tiles and checks it against the file, so the band drawn on the tiles is the one that was scored.

Run it with a Python that has ``nornir_imageregistration`` and matplotlib (for example Nornir's ``pyre314`` venv)::

    D:\\src\\git\\nornir\\venv\\pyre314\\Scripts\\python.exe media\\scripts\\nornir_prune_pyramid_figures.py

Options:

* ``--tutorial-dir``: the tutorial build, holding ``volume`` (default ``DEFAULT_TUTORIAL_DIR``).
* ``--out-dir``: where the PNGs go, in subfolders ``nornir-pipeline`` and ``nornir-volume``
  (default ``D:\\Docker\\Data\\connectomes-docs\\media``).
* ``--static-dir``: copies of the PNGs the pages use, under the same subfolders, each only if under 300 KB
  (default ``source/_static/figures``, where ``scripts/fetch_media.py`` puts them).
* ``--manifest-snippet``: a JSON file for this script's ``media/manifest.json`` entries (name -> entry; merge by hand).
* ``--release-tag``: the release the PNGs are uploaded to, written into the entries.

Drawing helpers come from ``nornir_pipeline_figures.py`` and ``nornir_contrast_figures.py`` beside this script.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from numpy.typing import NDArray  # noqa: E402
from PIL import Image  # noqa: E402

from nornir_contrast_figures import (  # noqa: E402
    BLUE, DEFAULT_TUTORIAL_DIR, DPI, FIG_WIDTH_PX, GRAY, ORANGE, TEXT_PT, TITLE_PT, VERMILLION, Made, _style,
    _to_image,
)
from nornir_pipeline_figures import STATIC_LIMIT_BYTES, save_small_png, sha256  # noqa: E402

from nornir_imageregistration.image_stats import Prune  # noqa: E402

SCRIPT_REL = "media/scripts/nornir_prune_pyramid_figures.py"

#: Pyramid figure: the section, the levels shown (zoomed out first), and the size of the view in screen pixels.
PYRAMID_SECTION = "0695"
PYRAMID_LEVELS = (16, 4, 1)
VIEW_PX = (1280, 800)
#: Shown outside the section's image (the padding of edge tiles), never for code 0 inside it.
EMPTY_GRAY = 0.86


# ---------------------------------------------------------------------------------------------------------------
# Shared reading helpers
# ---------------------------------------------------------------------------------------------------------------


def _sections(tutorial: Path) -> list[Path]:
    """The channel folders (``TEM/<section>/TEM``) of the tutorial build, in section order."""
    return sorted(p for p in (tutorial / "volume" / "TEM").glob("[0-9][0-9][0-9][0-9]/TEM") if p.is_dir())


def _display_window(channel: Path) -> tuple[float, float]:
    """The Leveled display range of a crushed section, in camera counts (codes at level 1, step and offset)."""
    q = ET.parse(channel / "Quantized" / "VolumeData.xml").getroot()
    step, offset = float(q.get("CrushStep")), float(q.get("CrushOffset"))
    dmin, dmax = float(q.get("CrushDisplayMin")), float(q.get("CrushDisplayMax"))
    return (dmin + 0.5) * step + offset, (dmax + 0.5) * step + offset


def decode_tile(path: Path, window: tuple[float, float]) -> NDArray[np.float32]:
    """A crushed tile as 0-1 gray over the section's display window.

    Decoded with the step and offset in the tile's own ``nornir_crush`` chunk (the tileset's VolumeData.xml leaves
    CrushStep off its coarsest level, so the chunk is the reliable source). Code 0 is the darkest real value (the
    dense dark structure in RC2_4Square section 693 has it), so it is never treated as "no image": callers that need
    the tile's extent take it from the mosaic or from ``image_extent``.
    """
    with Image.open(path) as im:
        chunk = json.loads(im.text["nornir_crush"])
        codes = np.asarray(im).astype(np.float64)
    counts = (codes + 0.5) * float(chunk["step"]) + float(chunk["offset"])
    lo, hi = window
    return np.clip((counts - lo) / (hi - lo), 0.0, 1.0).astype(np.float32)


def image_extent(codes: NDArray) -> tuple[int, int]:
    """(height, width) of the image in a padded tile: the last row and column that hold any code above 0.

    Tiles at the right and bottom edge of a tileset are padded with code 0 beyond the section. A real code 0 inside
    the image is surrounded by other values, so a whole row or column of 0 only occurs in the padding.
    """
    rows, cols = np.nonzero((codes > 0).any(axis=1))[0], np.nonzero((codes > 0).any(axis=0))[0]
    return int(rows[-1]) + 1, int(cols[-1]) + 1


def _mosaic_count(path: Path) -> int:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("number_of_images:"):
            return int(line.split(":")[1])
    raise ValueError(f"{path} has no number_of_images line")


# ---------------------------------------------------------------------------------------------------------------
# Prune figure
# ---------------------------------------------------------------------------------------------------------------


def _scored_band(height: int, width: int, max_overlap: float) -> tuple[int, int, int, int]:
    """(top, bottom, left, right) of the unscored centre of a tile, as ``image_stats.__PruneFileSciPy__`` lays it out.

    The score sums the standard deviation of every ``SampleSize`` square outside this rectangle: the tile's border,
    where it overlaps its neighbours.
    """
    max_overlap = min(max_overlap, 0.5)
    sample = int(math.ceil(max(height, width) / 32))
    vert, horz = int(max_overlap * height), int(max_overlap * width)
    top = vert + (sample - vert % 32)
    left = horz + (sample - horz % 32)
    return top, height - top, left, width - left


def _prune_data(channel: Path) -> dict:
    """Scores, cutoff and counts of one section's Prune stage, read from its VolumeData.xml and files."""
    quantized = channel / "Quantized"
    qroot = ET.parse(quantized / "VolumeData.xml").getroot()
    prune = qroot.find("Prune")
    if prune is None:
        raise ValueError(f"{quantized} has no Prune map")
    data_path = quantized / prune.find("Data").get("Path")
    ptype = prune.get("Type")  # e.g. _FilQuantized_Lev4.0_Ove0.1_Stage
    level = int(float(ptype.split("_Lev")[1].split("_")[0]))
    overlap = float(prune.get("Overlap"))
    croot = ET.parse(channel / "VolumeData.xml").getroot()
    tnode = croot.find("Transform[@Name='Prune']")
    stage = croot.find("Transform[@Name='Stage']")
    threshold = float(tnode.get("Threshold"))
    assert float(prune.get("UserRequestedCutoff")) == threshold
    scores: dict[str, float] = {}
    for line in data_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            path, score = line.split("\t")
            scores[path.replace("\\", "/").rsplit("/", 1)[1]] = float(score)
    # Scores of a crushed filter are in level-1 steps: the scored level's step over the level-1 step.
    pyramid = ET.parse(quantized / "TilePyramid" / "VolumeData.xml").getroot()
    lnode = pyramid.find(f"Level[@Downsample='{level}']")
    scale = float(lnode.get("CrushStep")) / float(qroot.get("CrushStep"))
    tile_dir = quantized / "TilePyramid" / lnode.get("Path")
    return dict(section=int(channel.parent.name), channel=channel, scores=scores, threshold=threshold,
                units=prune.get("ScoreUnits"), level=level, overlap=overlap, scale=scale, tile_dir=tile_dir,
                stage_count=_mosaic_count(channel / stage.get("Path")),
                prune_count=_mosaic_count(channel / tnode.get("Path")),
                inputs=[quantized / "VolumeData.xml", channel / "VolumeData.xml", data_path,
                        quantized / "TilePyramid" / "VolumeData.xml"])


def _check_scores(d: dict) -> None:
    """Recompute the section's scores with Nornir's Prune on its tiles; they must match the score file."""
    files = [str(d["tile_dir"] / name) for name in d["scores"]]
    fresh = Prune(files, d["overlap"])
    for name, want in d["scores"].items():
        got = fresh[str(d["tile_dir"] / name)] * d["scale"]
        if not math.isclose(got, want, rel_tol=1e-6):
            raise ValueError(f"Section {d['section']} tile {name}: score file {want}, recomputed {got}")


def fig_prune(tutorial: Path) -> Made:
    """Sorted prune scores with the cutoff, and the lowest-scoring tile beside a typical one."""
    sections = [_prune_data(ch) for ch in _sections(tutorial)]
    for d in sections:
        _check_scores(d)
    thresholds = {d["threshold"] for d in sections}
    assert len(thresholds) == 1, "sections use different cutoffs"
    cutoff = thresholds.pop()
    rows = sorted(((d["scores"][n], d, n) for d in sections for n in d["scores"]), key=lambda r: r[0])
    pruned = sum(1 for s, _, _ in rows if s < cutoff)
    removed = sum(d["stage_count"] - d["prune_count"] for d in sections)
    assert pruned == removed, f"{pruned} scores below the cutoff but {removed} tiles removed from the mosaics"
    low = rows[0]
    typical = rows[len(rows) // 2]
    window = {d["section"]: _display_window(d["channel"]) for d in sections}

    _style()
    fig_w = FIG_WIDTH_PX / DPI
    bar_h = 0.42 * len(rows) + 0.3
    tile_w = (fig_w - 0.45) / 2
    # Inches from the top: title 1, chart, axis label, title 2, tile labels, tiles.
    chart_top, chart_bottom = 0.75, 0.85
    tiles_top = 1.1
    fig_h = chart_top + bar_h + chart_bottom + tiles_top + tile_w + 0.2
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=DPI)

    # 1. Scores, lowest first, with the cutoff and the "removed" side hatched.
    ax = fig.add_axes((2.0 / fig_w, (fig_h - chart_top - bar_h) / fig_h, (fig_w - 2.3) / fig_w, bar_h / fig_h))
    ys = np.arange(len(rows))[::-1]
    xmax = max(r[0] for r in rows) * 1.18
    ax.axvspan(0, cutoff, facecolor="#F2F2F2", hatch="//", edgecolor=GRAY, linewidth=0, zorder=0)
    ax.barh(ys, [r[0] for r in rows], height=0.7, color=BLUE, zorder=2)
    ax.axvline(cutoff, color="black", linestyle="--", linewidth=2.5, zorder=3)
    ax.text(cutoff * 0.5, len(rows) - 0.35, "removed", ha="center", va="bottom", color="#555555")
    ax.text(cutoff + xmax * 0.01, len(rows) - 0.35, f"cutoff {cutoff:g}", ha="left", va="bottom")
    ax.set_yticks(ys, [f"{d['section']} · tile {Path(n).stem}" for _, d, n in rows])
    ax.tick_params(axis="y", length=0)
    for (score, _, _), y in zip(rows, ys):
        mark = "A" if (score, y) == (low[0], ys[0]) else "B" if score == typical[0] else ""
        ax.text(score + xmax * 0.01, y, f"{score:.0f}" + (f"  {mark}" if mark else ""), va="center", ha="left",
                weight="bold" if mark else "normal")
    ax.set_xlim(0, xmax)
    ax.set_ylim(-0.6, len(rows) + 0.4)
    ax.set_xlabel("Prune score (noise steps)")
    fig.text(0.15 / fig_w, 1 - 0.15 / fig_h, "1. Score of every tile, lowest first", fontsize=TITLE_PT,
             weight="bold", va="top")

    # 2. The lowest-scoring tile and a typical one, each with its scored border band.
    inputs = [p for d in sections for p in d["inputs"]]
    y_title = fig_h - chart_top - bar_h - chart_bottom
    for i, (label, (score, d, name)) in enumerate((("A. Lowest", low), ("B. Typical", typical))):
        path = d["tile_dir"] / name
        inputs.append(path)
        img = decode_tile(path, window[d["section"]])
        h, w = img.shape
        top, bottom, left, right = _scored_band(h, w, d["overlap"])
        x0 = 0.15 + i * (tile_w + 0.15)
        axt = fig.add_axes((x0 / fig_w, 0.2 / fig_h, tile_w / fig_w, tile_w / fig_h))
        axt.imshow(img, cmap="gray", vmin=0, vmax=1, interpolation="lanczos")
        # Fade the unscored centre so the scored band stands out; outline the band's inner edge.
        axt.add_patch(Rectangle((left, top), right - left, bottom - top, facecolor="white", alpha=0.55,
                                edgecolor=ORANGE, linewidth=3, linestyle=(0, (4, 2))))
        axt.set_xticks([])
        axt.set_yticks([])
        fig.text(x0 / fig_w, (y_title - 0.45) / fig_h, f"{label}, score {score:.0f}\n"
                 f"{d['section']} · tile {Path(name).stem}", fontsize=TEXT_PT, va="top")
    fig.text(0.15 / fig_w, y_title / fig_h, "2. Where the score is measured",
             fontsize=TITLE_PT, weight="bold", va="top")

    n_tiles = len(rows)
    sec_list = " and ".join(str(d["section"]) for d in sections)
    if pruned:
        verdict = f"{pruned} of the {n_tiles} tiles fall below the cutoff and were removed."
    else:
        verdict = (f"No tile falls below the cutoff, so all {n_tiles} stay in the mosaic; a tile of bare resin or a "
                   "fold would fall in the hatched area.")
    alt = (f"Top, a horizontal bar chart of the prune score of each of the {n_tiles} tiles of RC2 sections "
           f"{sec_list}, lowest at the top, from {rows[0][0]:.0f} to {rows[-1][0]:.0f}, with a dashed line at the "
           f"cutoff {cutoff:g} and the area below it hatched and marked removed. {verdict} Below, two tiles side by "
           f"side: A, the lowest-scoring tile ({low[1]['section']} tile {Path(low[2]).stem}), and B, a typical "
           f"tile ({typical[1]['section']} tile {Path(typical[2]).stem}); both show cell membranes and organelles "
           "across the whole tile. On each, a dashed rectangle outlines the faded centre; the score is measured "
           "only in the border band outside it, where the tile overlaps its neighbours.")
    made = Made("nornir-pipeline/prune", _to_image(fig), alt, inputs,
                f"Nornir test data RC2_4Square sections {sec_list} (tutorial build, crushed import)")
    made.summary = dict(cutoff=cutoff, pruned=pruned, n=n_tiles, units=sections[0]["units"],  # type: ignore[attr-defined]
                        level=sections[0]["level"], low=rows[0][0], high=rows[-1][0])
    return made


# ---------------------------------------------------------------------------------------------------------------
# Tile-pyramid figure
# ---------------------------------------------------------------------------------------------------------------


def _tileset(channel: Path) -> tuple[Path, ET.Element, dict[int, ET.Element]]:
    tdir = channel / "Quantized" / "Tileset"
    root = ET.parse(tdir / "VolumeData.xml").getroot()
    levels = {int(float(lv.get("Downsample"))): lv for lv in root.findall("Level")}
    return tdir, root, levels


def _tile_name(root: ET.Element, ix: int, iy: int) -> str:
    fmt = "{:" + root.get("CoordFormat") + "}"
    return f"{root.get('FilePrefix')}X{fmt.format(ix)}_Y{fmt.format(iy)}{root.get('FilePostfix')}"


def fig_pyramid(tutorial: Path) -> Made:
    """One section at several tileset levels: tile grid, the view at that level's zoom, and the tiles it loads."""
    channel = tutorial / "volume" / "TEM" / PYRAMID_SECTION / "TEM"
    tdir, root, levels = _tileset(channel)
    tw, th = int(root.get("TileXDim")), int(root.get("TileYDim"))
    window = _display_window(channel)
    nm_per_px = float(ET.parse(channel / "VolumeData.xml").getroot().find("Scale/X").get("UnitsPerPixel"))

    def tile_display(path: Path, ix: int, iy: int, d: int) -> NDArray:
        """A tile of level ``d`` as 0-1 gray; the padding beyond the section's image is ``EMPTY_GRAY``."""
        out = decode_tile(path, window).astype(np.float64)
        # Section extent in this level's pixels, from the coarsest tile (code 0 inside the image is real).
        w_px, h_px = -(-ext_w // d), -(-ext_h // d)
        out[max(0, h_px - iy * th):, :] = EMPTY_GRAY
        out[:, max(0, w_px - ix * tw):] = EMPTY_GRAY
        return out

    # The whole section from the coarsest level, as the background of every overview.
    coarsest = max(levels)
    lv = levels[coarsest]
    gx, gy = int(lv.get("GridDimX")), int(lv.get("GridDimY"))
    over = np.full((gy * th, gx * tw), EMPTY_GRAY)
    inputs = [tdir / "VolumeData.xml", channel / "Quantized" / "VolumeData.xml"]
    # Extent of the section's image in full-resolution pixels: the part of the coarsest grid holding any code above 0.
    coarse_codes = np.zeros((gy * th, gx * tw), dtype=np.uint8)
    for ix in range(gx):
        for iy in range(gy):
            p = tdir / lv.get("path", lv.get("Path")) / _tile_name(root, ix, iy)
            if p.exists():
                with Image.open(p) as im:
                    coarse_codes[iy * th:(iy + 1) * th, ix * tw:(ix + 1) * tw] = np.asarray(im)
    ext_h, ext_w = (n * coarsest for n in image_extent(coarse_codes))
    for ix in range(gx):
        for iy in range(gy):
            p = tdir / lv.get("path", lv.get("Path")) / _tile_name(root, ix, iy)
            if p.exists():
                over[iy * th:(iy + 1) * th, ix * tw:(ix + 1) * tw] = tile_display(p, ix, iy, coarsest)
                inputs.append(p)
    extent_px = gx * tw * coarsest  # section width covered by the grid, full-resolution pixels
    # Centre of the views: the centre of the part of the section that has image.
    has = over < EMPTY_GRAY - 1e-6
    rows_, cols_ = np.nonzero(has.any(axis=1))[0], np.nonzero(has.any(axis=0))[0]
    cx = (cols_[0] + cols_[-1] + 1) / 2 * coarsest
    cy = (rows_[0] + rows_[-1] + 1) / 2 * coarsest

    _style()
    fig_w = FIG_WIDTH_PX / DPI
    ov_w = 2.85
    view_w = fig_w - ov_w - 0.45
    view_h = view_w * VIEW_PX[1] / VIEW_PX[0]
    row_title, row_gap = 0.95, 0.35
    row_h = row_title + ov_w + row_gap
    fig_h = row_h * len(PYRAMID_LEVELS) + 0.1
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=DPI)
    summary = []
    for r, d in enumerate(PYRAMID_LEVELS):
        lv = levels[d]
        ldir = tdir / lv.get("path", lv.get("Path"))
        gx, gy = int(lv.get("GridDimX")), int(lv.get("GridDimY"))
        on_disk = len(list(ldir.glob(f"{root.get('FilePrefix')}X*{root.get('FilePostfix')}")))
        # The view: VIEW_PX screen pixels at downsample d cover VIEW_PX * d full-resolution pixels.
        vx0, vy0 = cx - VIEW_PX[0] * d / 2, cy - VIEW_PX[1] * d / 2
        vx1, vy1 = vx0 + VIEW_PX[0] * d, vy0 + VIEW_PX[1] * d
        tile_span = (tw * d, th * d)  # one tile of this level, in full-resolution pixels
        ix0, ix1 = max(0, int(vx0 // tile_span[0])), min(gx - 1, int(math.ceil(vx1 / tile_span[0])) - 1)
        iy0, iy1 = max(0, int(vy0 // tile_span[1])), min(gy - 1, int(math.ceil(vy1 / tile_span[1])) - 1)
        in_view = [(ix, iy) for ix in range(ix0, ix1 + 1) for iy in range(iy0, iy1 + 1)
                   if (ldir / _tile_name(root, ix, iy)).exists()]
        summary.append(dict(downsample=d, grid=(gx, gy), on_disk=on_disk, loaded=len(in_view)))

        # The screen: the loaded tiles of this level, cut to the view.
        screen = np.full((VIEW_PX[1], VIEW_PX[0]), EMPTY_GRAY)
        for ix, iy in in_view:
            p = ldir / _tile_name(root, ix, iy)
            inputs.append(p)
            tile = tile_display(p, ix, iy, d)
            # Tile origin in screen pixels.
            sx, sy = int(round(ix * tw - vx0 / d)), int(round(iy * th - vy0 / d))
            a0, b0 = max(0, sx), max(0, sy)
            a1, b1 = min(VIEW_PX[0], sx + tw), min(VIEW_PX[1], sy + th)
            if a1 > a0 and b1 > b0:
                screen[b0:b1, a0:a1] = tile[b0 - sy:b1 - sy, a0 - sx:a1 - sx]

        top = fig_h - r * row_h
        fig.text(0.15 / fig_w, (top - 0.1) / fig_h, f"{r + 1}. Downsample {d}", fontsize=TITLE_PT,
                 weight="bold", va="top")
        fig.text(0.15 / fig_w, (top - 0.48) / fig_h,
                 f"{gx} × {gy} grid, {on_disk} {'tile' if on_disk == 1 else 'tiles'} on disk; "
                 f"{len(in_view)} loaded for the view",
                 fontsize=TEXT_PT, va="top")
        # Overview: the section, this level's grid, the view and the loaded tiles.
        axo = fig.add_axes((0.15 / fig_w, (top - row_title - ov_w) / fig_h, ov_w / fig_w, ov_w / fig_h))
        axo.imshow(over, cmap="gray", vmin=0, vmax=1, extent=(0, extent_px, extent_px, 0), interpolation="lanczos")
        for k in range(1, gx):
            axo.axvline(k * tile_span[0], color="white", linewidth=1.0, alpha=0.9)
        for k in range(1, gy):
            axo.axhline(k * tile_span[1], color="white", linewidth=1.0, alpha=0.9)
        for ix, iy in in_view:
            axo.add_patch(Rectangle((ix * tile_span[0], iy * tile_span[1]), *tile_span, facecolor=BLUE, alpha=0.35,
                                    edgecolor="none"))
            axo.add_patch(Rectangle((ix * tile_span[0], iy * tile_span[1]), *tile_span, facecolor="none",
                                    edgecolor=BLUE, linewidth=2))
        axo.add_patch(Rectangle((vx0, vy0), vx1 - vx0, vy1 - vy0, facecolor="none", edgecolor=ORANGE, linewidth=3.5,
                                linestyle=(0, (4, 2)), clip_on=True))
        axo.set_xlim(0, extent_px)
        axo.set_ylim(extent_px, 0)
        axo.set_xticks([])
        axo.set_yticks([])
        # Screen: what the viewer draws from those tiles.
        vx = 0.15 + ov_w + 0.15
        axs = fig.add_axes((vx / fig_w, (top - row_title - (ov_w + view_h) / 2) / fig_h, view_w / fig_w,
                            view_h / fig_h))
        axs.imshow(screen, cmap="gray", vmin=0, vmax=1, interpolation="lanczos", aspect="auto")
        for ix, iy in in_view:
            axs.add_patch(Rectangle((ix * tw - vx0 / d, iy * th - vy0 / d), tw, th, facecolor="none",
                                    edgecolor=BLUE, linewidth=1.5, linestyle=(0, (2, 2))))
        axs.set_xlim(0, VIEW_PX[0])
        axs.set_ylim(VIEW_PX[1], 0)
        axs.set_xticks([])
        axs.set_yticks([])
        for s in axs.spines.values():
            s.set_visible(True)
            s.set_color(ORANGE)
            s.set_linewidth(3.5)
            s.set_linestyle((0, (4, 2)))
        um = VIEW_PX[0] * d * nm_per_px / 1000
        axs.text(0, -12, f"View: {um:.0f} µm wide", fontsize=TEXT_PT, va="bottom")

    parts = "; ".join(f"downsample {s['downsample']}: a {s['grid'][0]} by {s['grid'][1]} grid with {s['on_disk']} "
                      f"tiles on disk, {s['loaded']} loaded" for s in summary)
    alt = (f"Three rows, top to bottom, of RC2 section {int(PYRAMID_SECTION)} at downsample "
           + ", ".join(str(d) for d in PYRAMID_LEVELS)
           + ". In each row, left, the whole section with that level's 512-pixel tile grid in white, a dashed "
             "rectangle for the part a 1280 by 800 pixel view covers at that zoom, and the tiles under it shaded; "
             "right, the view drawn from only those tiles. Zoomed out, one coarse tile shows the whole section; "
             "zoomed in, a few full-resolution tiles show membranes and vesicles. " + parts + ".")
    made = Made("nornir-volume/tile-pyramid", _to_image(fig), alt, inputs,
                f"Nornir test data RC2_4Square section {int(PYRAMID_SECTION)} (tutorial build, AssembleTiles "
                "tileset)")
    made.summary = summary  # type: ignore[attr-defined]
    # Every listed input once, in order.
    made.inputs = list(dict.fromkeys(made.inputs))
    return made


# ---------------------------------------------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------------------------------------------


def main() -> None:
    """Build both figures and write the PNGs and manifest entries."""
    repo = Path(__file__).resolve().parents[2]
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--tutorial-dir", type=Path, default=Path(DEFAULT_TUTORIAL_DIR))
    p.add_argument("--out-dir", type=Path, default=Path(r"D:\Docker\Data\connectomes-docs\media"))
    p.add_argument("--static-dir", type=Path, default=repo / "source" / "_static" / "figures")
    p.add_argument("--manifest-snippet", type=Path, default=None)
    p.add_argument("--release-tag", default=None)
    args = p.parse_args()

    made = [fig_prune(args.tutorial_dir), fig_pyramid(args.tutorial_dir)]
    entries: dict[str, dict] = {}
    for fig in made:
        path = args.out_dir / f"{fig.name}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        save_small_png(fig.image, path)
        size = path.stat().st_size
        if size < STATIC_LIMIT_BYTES:
            target = args.static_dir / f"{fig.name}.png"
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
        print(f"{path} {fig.image.width}x{fig.image.height} {size} bytes"
              f"{'' if size < STATIC_LIMIT_BYTES else ' (too large, not copied)'}")
        print(f"  {fig.summary}")  # type: ignore[attr-defined]
        entries[f"{fig.name}.png"] = {
            "script": SCRIPT_REL,
            "inputs": [{"path": str(i), "sha256": sha256(i)} for i in fig.inputs],
            "output_sha256": sha256(path),
            "data": fig.data,
            "alt": fig.alt,
            "release_tag": args.release_tag,
        }
    if args.manifest_snippet is not None:
        args.manifest_snippet.parent.mkdir(parents=True, exist_ok=True)
        args.manifest_snippet.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n",
                                         encoding="utf-8")


if __name__ == "__main__":
    main()
