# To regenerate (from D:\src\git\connectomes-docs; the build is read from NORNIR_DOCS_TESTBUILD, default below):
#   set NORNIR_DOCS_TESTBUILD=D:\nornir-test-output\TestIDocBuild   (optional; this is the default)
#   D:\src\git\nornir\venv\pyre314\Scripts\python.exe media\scripts\nornir_pipeline_figures.py
#   D:\src\git\nornir\venv\pyre314\Scripts\python.exe media\scripts\nornir_pipeline_movie.py --manifest-snippet <file.json>
# Figures write the 7 PNGs and update media/manifest.json; the movie writes webm, mp4, still and vtt, and its manifest
# entries go to the snippet file (merge them into media/manifest.json). Raw tiles come from D:\nornir-testdata.
"""Before/after figures for the explanation page "What the Nornir TEM pipeline does to the images".

Reads the output of Nornir's ``TestIDocBuild`` test (a legacy ``Raw8`` build of the ``RC2_4Square`` test data: four
SerialEM tiles per section, sections 690-697) and the raw SerialEM tiles from the Nornir test data, and writes one PNG
per pipeline stage. Nothing here is hand-drawn: every pixel comes from the test data and the transforms Nornir wrote.

Run it with a Python that has ``nornir_imageregistration`` installed (for example Nornir's ``pyre314`` venv)::

    D:\\src\\git\\nornir\\venv\\pyre314\\Scripts\\python.exe media\\scripts\\nornir_pipeline_figures.py

Options and environment:

* ``--build-dir`` or ``NORNIR_DOCS_TESTBUILD``: the finished ``TestIDocBuild`` test build (default ``DEFAULT_BUILD_DIR``).
* ``--input-dir`` or ``NORNIR_TESTINPUTPATH``: the Nornir test data (holds ``PlatformRaw/IDOC/RC2_4Square``).
* ``--out-dir``: where the PNGs go (default ``D:\\Docker\\Data\\connectomes-docs\\media\\nornir-pipeline``).
* ``--static-dir``: copies of the PNGs the page uses, each only if under 300 KB.
* ``--manifest``: ``media/manifest.json``; entries for this script's outputs are replaced, others are kept.

Every figure is built from ``Panel`` frames (one per state of the image). A later movie step can take the same
frames from ``build_figures()`` and fade between them instead of placing them side by side.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates

import nornir_imageregistration
from nornir_imageregistration import assemble
from nornir_imageregistration.files.stosfile import StosFile
from nornir_imageregistration.mosaic import Mosaic

#: Width of one panel in a two-panel figure, in pixels. Two panels plus the gap stay under 900 px.
PANEL_WIDTH = 380
#: Gap between panels and around the figure, in pixels.
GAP = 12
#: Label font size in pixels: at least body size when the figure is shown in the 1280 px text column.
LABEL_SIZE = 26
#: Largest size of a figure copied into the docs repo.
STATIC_LIMIT_BYTES = 300 * 1024

DEFAULT_BUILD_DIR = r"D:\nornir-test-output\TestIDocBuild"  # durable build of the Nornir TestIDocBuild test
SCRIPT_REL = "media/scripts/nornir_pipeline_figures.py"


@dataclass
class Panel:
    """One state of the image, e.g. "before" or "after" a stage; also one frame of a future movie."""

    label: str
    image: Image.Image


@dataclass
class Figure:
    """A finished figure: its panels, the files it was made from, and alt text for the page."""

    name: str
    panels: list[Panel]
    alt: str
    inputs: list[Path] = field(default_factory=list)


# ---------------------------------------------------------------------------------------------------------------
# Loading and drawing helpers
# ---------------------------------------------------------------------------------------------------------------


def load_gray(path: Path) -> NDArray[np.float32]:
    """Load an image as float32 grayscale scaled to 0-1, stretched to its 0.5-99.5 percentiles."""
    arr = np.asarray(Image.open(path)).astype(np.float32)
    if arr.ndim == 3:
        arr = arr.mean(axis=2)
    return stretch(arr)


def stretch(arr: NDArray[np.float32], mask: NDArray[np.bool_] | None = None) -> NDArray[np.float32]:
    """Linearly map the 0.5-99.5 percentile range of ``arr`` (inside ``mask``) to 0-1, clipped."""
    values = arr[mask] if mask is not None and mask.any() else arr
    lo, hi = np.percentile(values, [0.5, 99.5])
    if hi <= lo:
        hi = lo + 1.0
    return np.clip((arr - lo) / (hi - lo), 0.0, 1.0).astype(np.float32)


def to_pil(arr: NDArray[np.float32]) -> Image.Image:
    """Convert a 0-1 grayscale (H, W) or colour (H, W, 3) array to an 8-bit PIL image."""
    return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))


def magenta_green(a: NDArray[np.float32], b: NDArray[np.float32]) -> NDArray[np.float32]:
    """Overlay two grayscale images: ``a`` in magenta, ``b`` in green.

    Where the two agree the result is gray; where they disagree one colour shows. Magenta/green stays
    distinguishable for red-green colour-blind readers (it becomes blue/yellow), unlike red/green.
    """
    return np.stack([a, b, a], axis=-1)


def font(size: int = LABEL_SIZE) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """A sans-serif font of ``size`` pixels, falling back to PIL's default."""
    for name in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def fit_width(img: Image.Image, width: int) -> Image.Image:
    """Resize ``img`` to ``width`` pixels wide, keeping its aspect ratio."""
    height = round(img.height * width / img.width)
    return img.resize((width, height), Image.LANCZOS)


def compose(panels: list[Panel], panel_width: int = PANEL_WIDTH) -> Image.Image:
    """Place panels side by side on white with a label above each."""
    fnt = font()
    scaled = [fit_width(p.image.convert("RGB"), panel_width) for p in panels]
    label_h = LABEL_SIZE + 10
    height = max(s.height for s in scaled) + label_h + 2 * GAP
    width = len(scaled) * panel_width + (len(scaled) + 1) * GAP
    canvas = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(canvas)
    for i, (panel, img) in enumerate(zip(panels, scaled)):
        x = GAP + i * (panel_width + GAP)
        draw.text((x, GAP), panel.label, fill="black", font=fnt)
        canvas.paste(img, (x, GAP + label_h))
    return canvas


def crop_center(arr: NDArray, center: tuple[float, float], size: tuple[int, int]) -> NDArray:
    """Crop ``size`` (h, w) around ``center`` (y, x), clamped to the array."""
    h, w = size
    y0 = int(np.clip(round(center[0] - h / 2), 0, max(arr.shape[0] - h, 0)))
    x0 = int(np.clip(round(center[1] - w / 2), 0, max(arr.shape[1] - w, 0)))
    return arr[y0:y0 + h, x0:x0 + w]


# ---------------------------------------------------------------------------------------------------------------
# Mosaic helpers
# ---------------------------------------------------------------------------------------------------------------


@dataclass
class PlacedTiles:
    """Tiles of one section warped into a shared canvas by one .mosaic file."""

    images: dict[str, NDArray[np.float32]]
    masks: dict[str, NDArray[np.bool_]]


def place_tiles(mosaic_file: Path, tile_dir: Path, downsample: int,
                origin: tuple[float, float] | None = None,
                shape: tuple[int, int] | None = None) -> tuple[PlacedTiles, tuple[float, float], tuple[int, int]]:
    """Warp every tile named in ``mosaic_file`` into one canvas at ``downsample``.

    ``origin`` (y, x, full resolution) and ``shape`` (canvas pixels) default to the mosaic's own bounding box, so
    several mosaics of the same section can share one canvas when the first call's values are passed on.
    """
    mosaic = Mosaic.LoadFromMosaicFile(str(mosaic_file))
    transforms = mosaic.ImageToTransform
    if origin is None:
        # Rigid (Stage, Translated) transforms carry no extent: give each its tile's size, then ask for the box.
        mosaic.EnsureTransformsHaveMappedBoundingBoxes(1.0 / downsample, str(tile_dir))
        min_y, min_x, max_y, max_x = mosaic.FixedBoundingBox.ToTuple()
        origin = (float(min_y), float(min_x))
        shape = (int(np.ceil((max_y - min_y) / downsample)) + 1,
                 int(np.ceil((max_x - min_x) / downsample)) + 1)
    assert shape is not None
    images: dict[str, NDArray[np.float32]] = {}
    masks: dict[str, NDArray[np.bool_]] = {}
    # Full-resolution mosaic coordinates (y, x) of every canvas pixel.
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float64)
    canvas_pts = np.column_stack([yy.ravel() * downsample + origin[0], xx.ravel() * downsample + origin[1]])
    for name, transform in sorted(transforms.items()):
        tile = load_gray(tile_dir / name)
        # Inverse transform: mosaic position -> position in the tile, then sample the tile there.
        src = np.asarray(nornir_imageregistration.EnsureNumpyArray(transform.InverseTransform(canvas_pts)),
                         dtype=np.float64) / downsample
        inside = ((src[:, 0] >= 0) & (src[:, 0] <= tile.shape[0] - 1) &
                  (src[:, 1] >= 0) & (src[:, 1] <= tile.shape[1] - 1))
        values = map_coordinates(tile, src.T, order=1, mode="constant", cval=0.0)
        images[name] = np.where(inside, values, 0.0).reshape(shape).astype(np.float32)
        masks[name] = inside.reshape(shape)
    return PlacedTiles(images, masks), origin, shape


def mean_of_tiles(placed: PlacedTiles) -> NDArray[np.float32]:
    """Average overlapping tiles: where tiles disagree, structures appear doubled or blurred."""
    total = sum(placed.images[k] * placed.masks[k] for k in placed.images)
    count = sum(placed.masks[k].astype(np.float32) for k in placed.masks)
    return np.where(count > 0, total / np.maximum(count, 1), 1.0).astype(np.float32)


def largest_overlap_pair(placed: PlacedTiles) -> tuple[str, str]:
    """The two tiles whose coverage overlaps the most."""
    names = sorted(placed.masks)
    best = max(((a, b) for i, a in enumerate(names) for b in names[i + 1:]),
               key=lambda ab: int(np.count_nonzero(placed.masks[ab[0]] & placed.masks[ab[1]])))
    return best


def seam_overlay(placed: PlacedTiles, pair: tuple[str, str], center: tuple[float, float],
                 size: tuple[int, int]) -> NDArray[np.float32]:
    """Magenta/green overlay of two tiles' overlap, cropped around ``center``.

    Outside the overlap the single tile present is shown in faded gray, so only the overlap carries colour.
    """
    a, b = pair
    both = placed.masks[a] & placed.masks[b]
    rgb = magenta_green(placed.images[a], placed.images[b])
    single = np.where(placed.masks[a], placed.images[a], placed.images[b])
    faded = 0.45 + 0.55 * single
    rgb[~both] = np.repeat(faded[~both][:, None], 3, axis=1)
    return crop_center(rgb, center, size)


def overlap_center(placed: PlacedTiles, pair: tuple[str, str]) -> tuple[float, float]:
    """Centre (y, x) of the overlap of two tiles."""
    ys, xs = np.nonzero(placed.masks[pair[0]] & placed.masks[pair[1]])
    return float(ys.mean()), float(xs.mean())


# ---------------------------------------------------------------------------------------------------------------
# Slice-to-slice helpers
# ---------------------------------------------------------------------------------------------------------------


def warp_stos(stos_path: Path, control: NDArray[np.float32], mapped: NDArray[np.float32],
              scale: float = 1.0) -> NDArray[np.float32]:
    """Warp ``mapped`` into ``control``'s space with the transform in ``stos_path`` scaled by ``scale``."""
    stos = StosFile.Load(str(stos_path), resolve_paths=False)
    transform = nornir_imageregistration.transforms.factory.LoadTransform(stos.Transform, 1)
    if scale != 1.0:
        transform.Scale(scale)
    warped = assemble.TransformImage(transform, np.asarray(control.shape), mapped, CropUndefined=False,
                                     enforce_background_cval=0)
    return np.nan_to_num(np.asarray(nornir_imageregistration.EnsureNumpyArray(warped), dtype=np.float32))


def pad_to(arr: NDArray[np.float32], shape: tuple[int, int]) -> NDArray[np.float32]:
    """Centre ``arr`` on a zero canvas of ``shape`` (cropping if larger)."""
    out = np.zeros(shape, dtype=np.float32)
    h, w = min(arr.shape[0], shape[0]), min(arr.shape[1], shape[1])
    y0, x0 = (shape[0] - h) // 2, (shape[1] - w) // 2
    sy, sx = (arr.shape[0] - h) // 2, (arr.shape[1] - w) // 2
    out[y0:y0 + h, x0:x0 + w] = arr[sy:sy + h, sx:sx + w]
    return out


# ---------------------------------------------------------------------------------------------------------------
# Figures, one per stage
# ---------------------------------------------------------------------------------------------------------------


@dataclass
class Data:
    """Paths into the test build and the raw test data."""

    build: Path
    raw: Path
    section: str = "0690"

    def tem(self, section: str | None = None) -> Path:
        """The TEM channel folder of a section."""
        return self.build / "TEM" / (section or self.section) / "TEM"


def fig_import(d: Data) -> Figure:
    """A raw SerialEM tile as captured, and the four tiles placed where the stage said they were."""
    raw_tile = d.raw / "690" / "10000.tif"
    raw = load_gray(raw_tile)
    raw_small = to_pil(raw).resize((510, 510), Image.LANCZOS)
    tiles = d.tem() / "Leveled" / "TilePyramid" / "008"
    stage = d.tem() / "Stage.mosaic"
    placed, _, _ = place_tiles(stage, tiles, 8)
    layout = mean_of_tiles(placed)
    img = to_pil(layout).convert("RGB")
    draw = ImageDraw.Draw(img)
    for name in sorted(placed.masks):
        ys, xs = np.nonzero(placed.masks[name])
        draw.rectangle((xs.min(), ys.min(), xs.max(), ys.max()), outline=(255, 200, 0), width=4)
    return Figure(
        "01-import",
        [Panel("One captured tile", raw_small), Panel("Four tiles at stage positions", img)],
        "Left: one raw SerialEM tile of section 690, a gray field of cell membranes and organelles. Right: the "
        "four tiles of the section placed at the stage coordinates SerialEM recorded, outlined in yellow; the "
        "strips where they overlap are blurred and doubled because the stage positions are not exact.",
        [raw_tile, stage, *sorted(tiles.glob("*.png"))],
    )


def fig_translate_refine(d: Data) -> Figure:
    """The overlap of two tiles after stage placement, after Translate, and after grid refinement."""
    tiles = d.tem() / "Leveled" / "TilePyramid" / "004"
    files = [d.tem() / "Stage.mosaic", d.tem() / "Translated_Prune_Max0.5.mosaic",
             next(d.tem().glob("Grid_*.mosaic"))]
    labels = ["Stage", "Translate", "Grid refine"]
    panels: list[Panel] = []
    for label, mosaic_file in zip(labels, files):
        placed, _, _ = place_tiles(mosaic_file, tiles, 4)
        pair = largest_overlap_pair(placed)
        center = overlap_center(placed, pair)
        crop = seam_overlay(placed, pair, center, (240, 240))
        panels.append(Panel(label, to_pil(crop)))
    return Figure(
        "02-translate-refine",
        panels,
        "The overlap of two neighbouring tiles of section 690, one drawn in magenta and one in green, at three "
        "stages. Placed by the stage, membranes appear twice, once in each colour. After Translate most of the "
        "overlap is gray because the tiles agree. After grid refinement the remaining coloured fringes are gone.",
        [*files, *sorted(tiles.glob("*.png"))],
    )


def fig_assemble(d: Data) -> Figure:
    """Stage-placed tiles averaged, against the assembled mosaic of the same section."""
    tiles = d.tem() / "Leveled" / "TilePyramid" / "016"
    stage = d.tem() / "Stage.mosaic"
    placed, _, _ = place_tiles(stage, tiles, 16)
    before = mean_of_tiles(placed)
    assembled_path = d.tem() / "Leveled" / "Images" / "016" / f"{d.section}_TEM_Leveled.png"
    after = load_gray(assembled_path)
    return Figure(
        "03-assemble",
        [Panel("Tiles at stage positions", to_pil(before)), Panel("Assembled mosaic", to_pil(after))],
        "Section 690 at one sixteenth of full resolution. Left: the four tiles averaged where the stage put "
        "them, with blurred cross-shaped seams where they overlap. Right: the assembled mosaic Nornir wrote, "
        "one continuous image with no visible seams.",
        [stage, *sorted(tiles.glob("*.png")), assembled_path],
    )


def fig_blob(d: Data) -> Figure:
    """The leveled mosaic and its blob-filtered version at the same downsample."""
    leveled = d.tem() / "Leveled" / "Images" / "016" / f"{d.section}_TEM_Leveled.png"
    blob = d.tem() / "Blob" / "Images" / "016" / f"{d.section}_TEM_Blob.png"
    return Figure(
        "04-blob",
        [Panel("Mosaic", to_pil(load_gray(leveled))), Panel("Blob filter", to_pil(load_gray(blob)))],
        "Section 690 at one sixteenth of full resolution. Left: the assembled mosaic, where fine membranes "
        "are already hard to see. Right: the blob-filtered image, dark rounded outlines on white that mark "
        "where the texture changes; these large shapes stay visible when the image is shrunk further.",
        [leveled, blob],
    )


#: Downsample of the section images in the slice-to-slice figures: the level the .stos files were computed at.
STOS_FIG_LEVEL = 16
#: Size (h, w) of the close-up crops in the slice-to-slice figures, in pixels at ``STOS_FIG_LEVEL``.
STOS_CROP = (160, 160)


def _mosaic_image(d: Data, section: str, registered: bool = False) -> Path:
    """The assembled Leveled image of a section at ``STOS_FIG_LEVEL``, in mosaic or volume space."""
    channel = "Registered_TEM" if registered else "TEM"
    return (d.build / "TEM" / section / channel / "Leveled" / "Images" / f"{STOS_FIG_LEVEL:03d}"
            / f"{section}_TEM_Leveled.png")


#: Squares per side of the checkerboard in the slice-to-slice figures.
CHECKER_SQUARES = 4


def checker_crop(a: NDArray[np.float32], b: NDArray[np.float32], center: tuple[float, float],
                 size: tuple[int, int] = STOS_CROP) -> NDArray[np.float32]:
    """Crop both images around ``center`` and interleave them as a checkerboard.

    Where the two sections are registered, membranes run straight across the square borders; where they are not,
    each membrane breaks at the border. A checkerboard carries no meaning in colour, so it reads the same for
    colour-blind readers.
    """
    ca, cb = crop_center(a, center, size), crop_center(b, center, size)
    yy, xx = np.mgrid[0:ca.shape[0], 0:ca.shape[1]]
    sy, sx = ca.shape[0] / CHECKER_SQUARES, ca.shape[1] / CHECKER_SQUARES
    use_a = ((yy // sy).astype(int) + (xx // sx).astype(int)) % 2 == 0
    return np.where(use_a, ca, cb).astype(np.float32)


def _stos_path(d: Data, group: str, control: str, mapped: str, filt: str) -> Path:
    return d.build / "TEM" / group / f"{int(mapped)}-{int(control)}_ctrl-TEM_{filt}_map-TEM_{filt}.stos"


def fig_brute(d: Data, control: str = "0693", mapped: str = "0694") -> Figure:
    """Two adjacent sections as a checkerboard before and after the brute-force rotation and translation."""
    cpath, mpath = _mosaic_image(d, control), _mosaic_image(d, mapped)
    c, m = load_gray(cpath), load_gray(mpath)
    stos = _stos_path(d, "StosBrute16", control, mapped, "Blob")
    after = warp_stos(stos, c, m, scale=16 / STOS_FIG_LEVEL)
    before = pad_to(m, c.shape)
    center = (c.shape[0] / 2, c.shape[1] / 2)
    return Figure(
        "05-brute",
        [Panel("Before", to_pil(checker_crop(c, before, center))),
         Panel("After brute force", to_pil(checker_crop(c, after, center)))],
        f"A checkerboard of sections {int(control)} and {int(mapped)}: the squares alternate between the two "
        "sections. Before: every square shows unrelated tissue and membranes break at each square border. After "
        "brute-force registration, cell outlines continue from one square into the next, with small breaks where "
        "the sections are distorted differently.",
        [cpath, mpath, stos],
    )


def fig_grid_refine(d: Data, control: str = "0693", mapped: str = "0694") -> Figure:
    """The same checkerboard after brute force and after grid refinement."""
    cpath, mpath = _mosaic_image(d, control), _mosaic_image(d, mapped)
    c, m = load_gray(cpath), load_gray(mpath)
    brute = _stos_path(d, "StosBrute16", control, mapped, "Blob")
    grid = _stos_path(d, "Grid16", control, mapped, "Leveled")
    after_brute = warp_stos(brute, c, m, scale=16 / STOS_FIG_LEVEL)
    after_grid = warp_stos(grid, c, m, scale=16 / STOS_FIG_LEVEL)
    center = (c.shape[0] / 2, c.shape[1] / 2)
    return Figure(
        "06-grid-refine",
        [Panel("Brute force", to_pil(checker_crop(c, after_brute, center))),
         Panel("Grid refine", to_pil(checker_crop(c, after_grid, center)))],
        f"The same checkerboard of sections {int(control)} and {int(mapped)} after brute force and after grid "
        "refinement. Grid refinement moves each part of the image separately, so membranes that were offset at "
        "square borders after brute force line up.",
        [cpath, mpath, brute, grid],
    )


def fig_slice_to_volume(d: Data, far: str = "0690", center: str = "0693") -> Figure:
    """A section two steps from the centre and the centre section, before and after slice-to-volume."""
    far_m, cen_m = _mosaic_image(d, far), _mosaic_image(d, center)
    far_v, cen_v = _mosaic_image(d, far, registered=True), _mosaic_image(d, center, registered=True)
    c = load_gray(cen_m)
    f = pad_to(load_gray(far_m), c.shape)
    cv, fv = load_gray(cen_v), load_gray(far_v)
    ys, xs = np.nonzero((cv > 0) & (fv > 0))
    return Figure(
        "07-slice-to-volume",
        [Panel("Mosaics as built", to_pil(checker_crop(c, f, (c.shape[0] / 2, c.shape[1] / 2)))),
         Panel("In the volume", to_pil(checker_crop(cv, fv, (ys.mean(), xs.mean()))))],
        f"A checkerboard of centre section {int(center)} and section {int(far)}, which reaches the centre "
        "through section 691. Left: the two mosaics as built; the squares show unrelated tissue. Right: both "
        "sections drawn in volume space with their slice-to-volume transforms; cell outlines continue across "
        "the square borders.",
        [far_m, cen_m, far_v, cen_v],
    )




def build_figures(d: Data) -> list[Figure]:
    """Every figure, in pipeline order."""
    return [fig_import(d), fig_translate_refine(d), fig_assemble(d), fig_blob(d), fig_brute(d),
            fig_grid_refine(d), fig_slice_to_volume(d)]


# ---------------------------------------------------------------------------------------------------------------
# Output and manifest
# ---------------------------------------------------------------------------------------------------------------


def save_small_png(image: Image.Image, path: Path) -> None:
    """Save as 8-bit grayscale when the figure has no colour, else as a 256-colour palette PNG.

    Electron micrographs are noisy, so full 24-bit PNGs of them are several times larger with no visible gain at
    the size the page shows them.
    """
    rgb = np.asarray(image.convert("RGB")).astype(np.int16)
    if np.abs(rgb[..., 0] - rgb[..., 1]).max() <= 2 and np.abs(rgb[..., 1] - rgb[..., 2]).max() <= 2:
        image.convert("L").save(path, optimize=True)
    else:
        image.convert("RGB").quantize(256, method=Image.Quantize.MEDIANCUT,
                                      dither=Image.Dither.NONE).save(path, optimize=True)


def sha256(path: Path) -> str:
    """Hex sha256 of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_outputs(figures: list[Figure], out_dir: Path, static_dir: Path | None, manifest: Path | None,
                  data: Data) -> None:
    """Save each figure, copy small ones into the docs tree, and update the manifest entries."""
    out_dir.mkdir(parents=True, exist_ok=True)
    entries: dict[str, dict] = {}
    for fig in figures:
        panel_width = PANEL_WIDTH if len(fig.panels) <= 2 else 280
        image = compose(fig.panels, panel_width)
        path = out_dir / f"{fig.name}.png"
        save_small_png(image, path)
        size = path.stat().st_size
        copied = False
        if static_dir is not None and size < STATIC_LIMIT_BYTES:
            static_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, static_dir / path.name)
            copied = True
        print(f"{path} {image.width}x{image.height} {size} bytes{' (copied)' if copied else ''}")
        entries[f"nornir-pipeline/{path.name}"] = {
            "script": SCRIPT_REL,
            "inputs": [{"path": str(p), "sha256": sha256(p)} for p in fig.inputs],
            "output_sha256": sha256(path),
            "data": "Nornir test data RC2_4Square (TestIDocBuild output)",
            "alt": fig.alt,
            "release_tag": None,
        }
    if manifest is not None:
        existing: dict = {}
        if manifest.exists():
            existing = json.loads(manifest.read_text(encoding="utf-8"))
        files = existing.setdefault("files", {})
        files.update(entries)
        manifest.parent.mkdir(parents=True, exist_ok=True)
        manifest.write_text(json.dumps(existing, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    """Parse arguments, build every figure, and write the outputs."""
    build_dir = os.environ.get("NORNIR_DOCS_TESTBUILD", DEFAULT_BUILD_DIR)
    test_in = os.environ.get("NORNIR_TESTINPUTPATH", os.environ.get("TESTINPUTPATH", r"D:\nornir-testdata"))
    repo = Path(__file__).resolve().parents[2]
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--build-dir", type=Path, default=Path(build_dir))
    p.add_argument("--input-dir", type=Path, default=Path(test_in))
    p.add_argument("--out-dir", type=Path, default=Path(r"D:\Docker\Data\connectomes-docs\media\nornir-pipeline"))
    p.add_argument("--static-dir", type=Path, default=repo / "source" / "_static" / "figures" / "nornir-pipeline")
    p.add_argument("--manifest", type=Path, default=repo / "media" / "manifest.json")
    args = p.parse_args()
    data = Data(args.build_dir, args.input_dir / "PlatformRaw" / "IDOC" / "RC2_4Square")
    write_outputs(build_figures(data), args.out_dir, args.static_dir, args.manifest, data)


if __name__ == "__main__":
    main()
