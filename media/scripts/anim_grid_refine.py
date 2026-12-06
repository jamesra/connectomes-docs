# To regenerate (from D:\src\git\connectomes-docs; needs the Nornir TestIDocBuild test build, see nornir_pipeline_figures.py):
#   D:\src\git\nornir\venv\pyre314\Scripts\python.exe media\scripts\anim_grid_refine.py --out-dir <dir> --manifest-snippet <file.json>
"""Animation "Slice-to-slice grid refinement", from Nornir's own refinement passes on real test data.

``RefineSectionAlignment`` runs ``local_distortion_correction.RefineStosFile``, which calls ``RefineTransform``: each
pass lays a grid of points on the moving section (``CenteredGridDivision``), maps them through the current transform,
measures the offset of a small cell around each point by correlation (``_RefineGridPointsForTwoImages``), builds a new
mesh transform from the trusted points, and locks points that stop moving; later passes measure only unlocked points.

This script runs ``RefineTransform`` on the test build's pair 694 -> 693, starting from the test build's brute-force
transform (``StosBrute16``, scaled to downsample 8), on the Leveled images and masks at downsample 8, with the
``RefineSectionAlignment`` defaults from ``Pipelines.xml`` (grid spacing 192, cell 256, at most 10 passes). It records

* the points each pass measured and their offsets (by wrapping ``_RefineGridPointsForTwoImages``; the wrapper only
  copies the return value), and
* the transform after each pass (``RefineTransform``'s own per-pass preview through ``progress_callback``),

and animates them: the points, an arrow per measured offset, and the section warping from one pass's transform to
the next (the warp between two transforms is a linear blend of where each pixel samples the moving section). The end
is a close-up of the same area after brute force and after grid refinement.
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import textwrap
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from PIL import Image
from scipy.ndimage import map_coordinates

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anim_common as ac  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import patheffects  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

import nornir_imageregistration as nir  # noqa: E402
from nornir_imageregistration import local_distortion_correction as ldc  # noqa: E402
from nornir_imageregistration.files.stosfile import StosFile  # noqa: E402

SCRIPT_REL = "media/scripts/anim_grid_refine.py"
BASE = "grid-refine"
CONTROL, MAPPED = "0693", "0694"
BRUTE_DOWNSAMPLE, DOWNSAMPLE = 16, 8
#: RefineSectionAlignment defaults (nornir-buildmanager config/Pipelines.xml).
GRID_SPACING, CELL_SIZE, ITERATIONS = 192, 256, 10
#: Arrows are drawn this many times longer than the offset they show.
ARROW_SCALE = 2.0
#: The caption band is on top; the last ~80 px stay blank: the player's controls cover them.
HEIGHT = 1100
TOP = ac.CAPTION_BAND  # the caption band is above the header
IMG_TOP, IMG_SIZE = TOP + 52, 760
LEGEND_Y = TOP + 820
CAPTION_TOP = 8
#: Side of the close-up at the end, in pixels of the downsample-8 image; the close-up itself is drawn from the
#: full-resolution (downsample 1) Leveled images through the same transforms.
ZOOM_SIZE = 150
CLOSE_DOWNSAMPLE = 1

ALTS = {
    "webm": "Movie, about 27 seconds, with captions. Sections 693 (magenta) and 694 (green) of the Nornir test data "
            "overlaid after brute force; gray where they agree, coloured fringes where membranes miss. A 5 by 5 grid "
            "of points appears, each with an arrow showing how far its patch has to move to match. The section warps "
            "so each point moves by its arrow; points that stop moving are marked as locked squares, and a second "
            "pass measures the rest. The movie ends on a full-resolution close-up that switches between brute force, "
            "with patches of magenta and green where the sections disagree, and grid refinement, where the "
            "membranes of both sections line up as dark lines.",
    "still": "Last frame of the grid refinement movie: a full-resolution close-up of sections 693 and 694 after grid "
             "refinement, the membranes of both sections lined up as dark lines.",
    "vtt": "Captions of the grid refinement movie in WebVTT.",
}


def wrap(text: str) -> str:
    """Wrap a caption to the frame width at ``CAPTION_PX``."""
    return "\n".join(textwrap.wrap(text, 46))


def np_points(arr: object) -> NDArray[np.float64]:
    """A transform's output as a NumPy (N, 2) float array."""
    return np.asarray(nir.EnsureNumpyArray(arr), dtype=np.float64).reshape(-1, 2)


def main() -> None:
    """Run the refinement, draw and encode the movie."""
    repo = Path(__file__).resolve().parents[2]
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--build-dir", type=Path, default=Path(os.environ.get("NORNIR_DOCS_TESTBUILD",
                                                                          ac.DEFAULT_BUILD_DIR)))
    p.add_argument("--out-dir", type=Path, default=Path(r"D:\Docker\Data\connectomes-docs\media") / ac.GROUP)
    p.add_argument("--static-dir", type=Path, default=repo / "source" / "_static" / "figures" / ac.GROUP)
    p.add_argument("--manifest-snippet", type=Path, default=None)
    args = p.parse_args()
    if hasattr(nir, "seed_random_data"):
        nir.seed_random_data(0)

    tem = args.build_dir / "TEM"

    def img(section: str, filt: str) -> Path:
        return tem / section / "TEM" / filt / "Images" / f"{DOWNSAMPLE:03d}" / f"{section}_TEM_{filt}.png"

    brute_stos = tem / f"StosBrute{BRUTE_DOWNSAMPLE}" / f"{int(MAPPED)}-{int(CONTROL)}_ctrl-TEM_Blob_map-TEM_Blob.stos"
    inputs = [img(CONTROL, "Leveled"), img(MAPPED, "Leveled"), img(CONTROL, "Mask"), img(MAPPED, "Mask"), brute_stos]

    brute = nir.transforms.factory.LoadTransform(StosFile.Load(str(brute_stos), resolve_paths=False).Transform, 1)
    brute.Scale(BRUTE_DOWNSAMPLE / DOWNSAMPLE)
    start_transform = nir.transforms.factory.LoadTransform(brute.ToITKString(), 1)  # a copy RefineTransform may not touch

    target = nir.ImagePermutationHelper(str(img(CONTROL, "Leveled")), str(img(CONTROL, "Mask")),
                                        extrema_mask_size_cuttoff=None)
    source = nir.ImagePermutationHelper(str(img(MAPPED, "Leveled")), str(img(MAPPED, "Mask")),
                                        extrema_mask_size_cuttoff=None)

    measured: list[list[tuple[tuple[int, int], NDArray, NDArray, NDArray]]] = []
    original = ldc._RefineGridPointsForTwoImages

    def spy(*a, **k):
        result = original(*a, **k)
        measured.append([((int(r.ID[0]), int(r.ID[1])), np.asarray(r.TargetPoint, float).copy(),
                          np.asarray(r.SourcePoint, float).copy(), np.asarray(r.peak, float).copy())
                         for r in result])
        return result

    previews: list[object] = []

    def on_progress(current, total, label, preview=None):
        if preview is not None:
            previews.append(preview)

    ldc._RefineGridPointsForTwoImages = spy
    try:
        with nir.settings.GridRefinement.CreateWithPreprocessedImages(
                target, source, num_iterations=ITERATIONS, cell_size=CELL_SIZE,
                grid_spacing=GRID_SPACING) as settings:
            final = ldc.RefineTransform(start_transform, settings, progress_callback=on_progress)
    finally:
        ldc._RefineGridPointsForTwoImages = original
    # One preview per pass, then the final transform again ("Refine complete").
    transforms = [brute, *previews[:len(measured)], final]
    print(f"passes: {len(measured)}, points measured per pass: {[len(m) for m in measured]}, "
          f"previews: {len(previews)}")

    t_img = ac.stretch(np.asarray(nir.EnsureNumpyArray(nir.LoadImage(str(img(CONTROL, "Leveled")))), np.float32))
    s_img = ac.stretch(np.asarray(nir.EnsureNumpyArray(nir.LoadImage(str(img(MAPPED, "Leveled")))), np.float32))
    t_mask = np.asarray(nir.EnsureNumpyArray(nir.LoadImage(str(img(CONTROL, "Mask")))), dtype=bool)
    h, w = t_img.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    target_pts = np.column_stack([yy.ravel(), xx.ravel()])

    def sample_coords(transform) -> NDArray[np.float64]:
        """Where each target pixel samples the moving section under ``transform``: (2, h*w), (y, x)."""
        return np_points(transform.InverseTransform(target_pts)).T

    coords = [sample_coords(t) for t in transforms]
    check = nir.assemble.TransformImage(brute, np.asarray((h, w)), s_img, CropUndefined=False,
                                        enforce_background_cval=0)
    mine = map_coordinates(s_img, coords[0], order=1, mode="constant", cval=0.0).reshape(h, w)
    print(f"resampling check against assemble.TransformImage: median |diff| "
          f"{np.median(np.abs(np.nan_to_num(np.asarray(nir.EnsureNumpyArray(check))) - mine)):.4f}")

    s_ones = np.ones_like(s_img)

    def warped(c: NDArray[np.float64]) -> NDArray[np.float32]:
        """The moving section through sample coordinates ``c``; NaN where it has no pixels."""
        out = map_coordinates(s_img, c, order=1, mode="constant", cval=0.0).reshape(h, w).astype(np.float32)
        inside = map_coordinates(s_ones, c, order=1, mode="constant", cval=0.0).reshape(h, w) > 0.99
        return np.where(inside, out, np.nan).astype(np.float32)

    def overlay(moving: NDArray[np.float32], fixed: NDArray[np.float32] | None = None,
                fixed_mask: NDArray[np.bool_] | None = None) -> NDArray[np.float32]:
        """Magenta/green where both sections have tissue; the fixed section in faded gray elsewhere."""
        fixed = t_img if fixed is None else fixed
        fixed_mask = t_mask if fixed_mask is None else fixed_mask
        both = fixed_mask & np.isfinite(moving)
        rgb = ac.magenta_green(fixed, np.nan_to_num(moving))
        faded = np.where(fixed_mask, 0.45 + 0.55 * fixed, 1.0)
        rgb[~both] = faded[~both][:, None]
        return rgb

    # Each grid point is fixed on the moving section (its SourcePoint); where it lands depends on the transform.
    source_points: dict[tuple[int, int], NDArray] = {}
    for m in measured:
        for pid, _tp, sp, _pk in m:
            source_points.setdefault(pid, sp)
    ids = sorted(source_points)
    src = np.array([source_points[i] for i in ids])
    landed = [np_points(t.Transform(src)) for t in transforms]
    # Check the arrow direction: a point's measured offset should point where the next transform moves it.
    first = {pid: (tp, pk) for pid, tp, _sp, pk in measured[0]}
    moves = np.array([landed[1][ids.index(pid)] - first[pid][0] for pid in first])
    peaks = np.array([first[pid][1] for pid in first])
    cos = np.sum(moves * peaks, axis=1) / (np.linalg.norm(moves, axis=1) * np.linalg.norm(peaks, axis=1) + 1e-9)
    sign = 1.0 if np.median(cos) >= 0 else -1.0
    print(f"pass 1: median offset {np.median(np.linalg.norm(peaks, axis=1)):.1f} px, max "
          f"{np.linalg.norm(peaks, axis=1).max():.1f} px (downsample {DOWNSAMPLE}); median cosine between offset and "
          f"the move the next transform makes {np.median(cos):.2f}; arrows drawn with sign {sign:+.0f}")

    fig = plt.figure(figsize=(ac.WIDTH / 100, HEIGHT / 100), dpi=100, facecolor="white")
    W, H = ac.WIDTH, HEIGHT

    def box(left: float, top: float, bw: float, bh: float) -> list[float]:
        return [left / W, 1 - (top + bh) / H, bw / W, bh / H]

    fig.text(16 / W, 1 - (TOP + 10) / H, "Grid refinement: fit 694 to 693 point by point", va="top", ha="left",
             fontsize=ac.px_to_pt(ac.HEADER_PX), fontweight="bold")
    ax = fig.add_axes(box((W - IMG_SIZE) / 2, IMG_TOP, IMG_SIZE, IMG_SIZE))
    ax.set_axis_off()
    im = ax.imshow(overlay(warped(coords[0])), interpolation="lanczos")
    ax.set_xlim(-0.5, w - 0.5)
    ax.set_ylim(h - 0.5, -0.5)
    badge = ax.text(0.015, 0.985, "", transform=ax.transAxes, va="top", ha="left", fontsize=ac.px_to_pt(26),
                    fontweight="bold", bbox=dict(facecolor="white", edgecolor="black", boxstyle="square,pad=0.3"))
    legend = fig.text(0.5, 1 - LEGEND_Y / H, "", ha="center", va="top", fontsize=ac.px_to_pt(ac.PLOT_PX))
    caption = fig.text(16 / W, 1 - CAPTION_TOP / H, "", ha="left", va="top", fontsize=ac.px_to_pt(ac.CAPTION_PX),
                       linespacing=1.25)
    halo = [patheffects.withStroke(linewidth=4, foreground="black")]
    open_pts = ax.scatter([], [], s=150, facecolors="none", edgecolors="white", linewidths=2.5, zorder=3)
    open_pts.set_path_effects(halo)
    locked_pts = ax.scatter([], [], s=120, marker="s", facecolors="white", edgecolors="black", linewidths=2,
                            zorder=3)
    quiver = None
    cell_box = Rectangle((0, 0), CELL_SIZE, CELL_SIZE, fill=False, ec="white", lw=2.5, ls="--", zorder=2)
    cell_box.set_path_effects(halo)
    cell_box.set_visible(False)
    ax.add_patch(cell_box)

    movie = ac.Movie(args.out_dir, BASE, fig, crf=(44, 30))

    def say(text: str) -> None:
        caption.set_text(wrap(text))
        movie.caption(text)

    def xy(points_yx: NDArray) -> NDArray:
        return points_yx[:, ::-1]

    def set_points(pos: NDArray, measured_ids: set[tuple[int, int]], locked_ids: set[tuple[int, int]]) -> None:
        m = [i for i, pid in enumerate(ids) if pid in measured_ids]
        lk = [i for i, pid in enumerate(ids) if pid in locked_ids]
        open_pts.set_offsets(xy(pos[m]) if m else np.empty((0, 2)))
        locked_pts.set_offsets(xy(pos[lk]) if lk else np.empty((0, 2)))

    def set_arrows(pos_yx: NDArray, vec_yx: NDArray, scale: float) -> None:
        nonlocal quiver
        if quiver is not None:
            quiver.remove()
            quiver = None
        if len(pos_yx) == 0 or scale <= 0:
            return
        v = vec_yx * sign * ARROW_SCALE * scale
        quiver = ax.quiver(pos_yx[:, 1], pos_yx[:, 0], v[:, 1], v[:, 0], angles="xy", scale_units="xy", scale=1,
                           color="white", edgecolor="black", linewidth=1.2, width=0.006, headwidth=3.5,
                           headlength=4, headaxislength=3.5, zorder=4)

    def morph(a: int, b: int, seconds: float, measured_ids, locked_ids) -> None:
        n = max(1, round(seconds * movie.fps))
        for k in range(1, n + 1):
            t = 0.5 - 0.5 * math.cos(math.pi * k / n)
            im.set_data(overlay(warped((1 - t) * coords[a] + t * coords[b])))
            set_points((1 - t) * landed[a] + t * landed[b], measured_ids, locked_ids)
            movie.frame()

    legend.set_text("Magenta: section 693.  Green: section 694.  Gray: both agree.")
    badge.set_text("After brute force")
    say("After brute force, one rotation and shift fits the whole section, but membranes still miss in places.")
    movie.hold(3.0)

    locked: set[tuple[int, int]] = set()
    for k, m in enumerate(measured):
        ids_k = {pid for pid, *_ in m}
        pos = np.array([tp for _pid, tp, _sp, _pk in m])
        vec = np.array([pk for *_x, pk in m])
        badge.set_text(f"Pass {k + 1}")
        set_points(landed[k], ids_k, locked)
        if k == 0:
            legend.set_text(f"Circles: grid points.  Arrows: offset, drawn {ARROW_SCALE:g}× long.")
            centre = pos[np.argmin(np.linalg.norm(pos - np.array([h / 2, w / 2]), axis=1))]
            cell_box.set_xy((centre[1] - CELL_SIZE / 2, centre[0] - CELL_SIZE / 2))
            cell_box.set_visible(True)
            say("Nornir lays a grid of points over the pair and matches the patch around each point (dashed square).")
            movie.hold(3.0)
            cell_box.set_visible(False)
            say("Each arrow shows how far that patch must move to match the other section.")
        else:
            legend.set_text("Circles: measured again.  Squares: locked, they stopped moving.")
            rest = "1 point is" if len(m) == 1 else f"{len(m)} points are"
            say(f"Pass {k + 1}: points that stopped moving are locked; the other {rest} measured again.")
        n = round(1.0 * movie.fps)
        for j in range(1, n + 1):
            set_arrows(pos, vec, j / n)
            movie.frame()
        movie.hold(1.5 if k == 0 else 1.0)
        if k == 0:
            say("The section is warped so each part moves by its own offset; the coloured fringes shrink.")
        set_arrows(pos, vec, 0)
        morph(k, k + 1, 2.0 if k == 0 else 1.2, ids_k, locked)
        nxt = {pid for pid, *_ in measured[k + 1]} if k + 1 < len(measured) else set()
        locked |= ids_k - nxt
        set_points(landed[k + 1], nxt, locked)
        movie.hold(0.6)

    # Final mesh (RefineTransform's return value), then the close-up.
    badge.set_text("After grid refinement")
    legend.set_text("Squares: locked grid points.")
    say("The finished transform fits the section point by point.")
    morph(len(measured), len(transforms) - 1, 0.8, set(), set(ids))
    movie.hold(1.2)

    # Close-up around the pass-1 point with the largest offset whose window lies inside both sections.
    first_pos = np.array([tp for _pid, tp, _sp, _pk in measured[0]])
    first_len = np.linalg.norm(np.array([pk for *_x, pk in measured[0]]), axis=1)
    covered = t_mask & np.isfinite(warped(coords[0])) & np.isfinite(warped(coords[-1]))
    half = ZOOM_SIZE // 2
    order = np.argsort(-first_len)
    cy, cx = first_pos[order[0]]
    for i in order:
        y, x = (int(round(v)) for v in first_pos[i])
        if half <= y < h - half and half <= x < w - half and covered[y - half:y + half, x - half:x + half].all():
            cy, cx = float(y), float(x)
            print(f"close-up at point {i}: offset {first_len[i]:.1f} px at downsample {DOWNSAMPLE}")
            break
    open_pts.set_offsets(np.empty((0, 2)))
    locked_pts.set_offsets(np.empty((0, 2)))
    full = (-0.5, w - 0.5, h - 0.5, -0.5)
    zoom = (cx - half, cx + half, cy + half, cy - half)
    n = round(1.2 * movie.fps)
    for k in range(1, n + 1):
        t = 0.5 - 0.5 * math.cos(math.pi * k / n)
        x0, x1, y0, y1 = ((1 - t) * f + t * z for f, z in zip(full, zoom))
        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)
        movie.frame()

    # The same window from the full-resolution images: transforms work in downsample-8 pixels, so a full-resolution
    # pixel p samples the moving section at InverseTransform(p / f) * f with f = DOWNSAMPLE / CLOSE_DOWNSAMPLE.
    f = DOWNSAMPLE / CLOSE_DOWNSAMPLE
    y0, x0 = int(round((cy - half) * f)), int(round((cx - half) * f))
    side = int(round(ZOOM_SIZE * f))
    close_t_path = (tem / CONTROL / "TEM" / "Leveled" / "Images" / f"{CLOSE_DOWNSAMPLE:03d}"
                    / f"{CONTROL}_TEM_Leveled.png")
    close_s_path = (tem / MAPPED / "TEM" / "Leveled" / "Images" / f"{CLOSE_DOWNSAMPLE:03d}"
                    / f"{MAPPED}_TEM_Leveled.png")
    inputs += [close_t_path, close_s_path]
    Image.MAX_IMAGE_PIXELS = None
    with Image.open(close_t_path) as im_t:
        close_t = ac.stretch(np.asarray(im_t.convert("L").crop((x0, y0, x0 + side, y0 + side)), np.float32))
    cyy, cxx = np.mgrid[0:side, 0:side].astype(np.float64)
    close_pts = np.column_stack([(cyy.ravel() + y0) / f, (cxx.ravel() + x0) / f])

    def close_view(transform) -> NDArray[np.float32]:
        src_yx = np_points(transform.InverseTransform(close_pts)) * f
        lo = np.floor(src_yx.min(axis=0)).astype(int) - 2
        hi = np.ceil(src_yx.max(axis=0)).astype(int) + 2
        with Image.open(close_s_path) as im_s:
            region = np.asarray(im_s.convert("L").crop((lo[1], lo[0], hi[1], hi[0])), np.float32)
        moved = map_coordinates(region, (src_yx - lo).T, order=1, mode="constant", cval=np.nan).reshape(side, side)
        moved = ac.stretch(moved, np.isfinite(moved))
        return overlay(moved, close_t, np.ones_like(close_t, dtype=bool))

    before, after = close_view(transforms[0]), close_view(transforms[-1])
    im.set_data(after)
    im.set_extent(zoom)
    legend.set_text("Close-up at full resolution, where the offset was large.")
    say("Close-up: after brute force the colours show the sections disagree; after grid refinement membranes "
        "line up, so a tracer stays on the same cell.")
    for state, image in (("Brute force", before), ("Grid refinement", after), ("Brute force", before),
                         ("Grid refinement", after)):
        badge.set_text(state)
        im.set_data(image)
        movie.hold(1.3)

    paths = movie.close()
    plt.close(fig)
    ac.copy_to_static(paths, args.static_dir)
    if args.manifest_snippet:
        alts = {"webm": ALTS["webm"] + " (VP9 WebM)", "mp4": ALTS["webm"] + " (H.264 MP4)",
                "still": ALTS["still"], "vtt": ALTS["vtt"]}
        ac.write_manifest_snippet(args.manifest_snippet, paths, SCRIPT_REL, inputs, alts)


if __name__ == "__main__":
    main()
