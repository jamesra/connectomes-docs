# To regenerate (from D:\src\git\connectomes-docs; needs the Nornir TestIDocBuild test build, see nornir_pipeline_figures.py):
#   D:\src\git\nornir\venv\pyre314\Scripts\python.exe media\scripts\anim_brute_force.py --out-dir <dir> --manifest-snippet <file.json>
"""Animation "Brute force: the rotation search", from Nornir's own scorer on real test data.

Nornir's slice-to-slice brute force (``nornir_imageregistration.stos_brute``, method BruteForce
(``-Method BruteForce``; the pipeline default is ``LogPolar``)) registers one section onto its neighbour on
blob-filtered images. For each candidate angle (0-356 degrees in 2 degree steps when no range is given) it rotates the moving section, finds the best shift by masked normalized
cross-correlation, and scores the pose by the significance of that peak (``_MaskedPoseScorer.score``). The best
angle is then refined in finer steps, together with the scale, and the flipped section is tried too
(``SliceToSliceRigidRegistration``).

This script calls exactly those functions on the test build's section pair 694 -> 693 at downsample 16 (the level the
test build registered them at; a production build uses 64):

1. ``_MaskedPoseScorer.score(angle, 1.0)`` for every angle of the default sweep, at scale 1.0 (one of the scales the
   search tries); each frame shows the moving section at that angle and the shift Nornir found for it, and the score
   curve grows.
2. ``SliceToSliceRigidRegistration`` (the full search, as ``stos_brute_pairs.run_stos_brute_pair`` calls it) for the
   final pose, shown locked in.
3. The final pose applied to the Leveled images as a checkerboard, where cell outlines continue across squares.

The script prints the sweep's best angle, the final pose and the pose in the test build's ``StosBrute16`` file, so the
animation can be checked against what the pipeline wrote.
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anim_common as ac  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import patheffects  # noqa: E402

import nornir_imageregistration as nir  # noqa: E402
from nornir_imageregistration import stos_brute  # noqa: E402
from nornir_imageregistration.files.stosfile import StosFile  # noqa: E402

SCRIPT_REL = "media/scripts/anim_brute_force.py"
BASE = "brute-force"
CONTROL, MAPPED = "0693", "0694"
DOWNSAMPLE = 16
#: Downsample of the images in the close-up at the end.
FINE_DOWNSAMPLE = 8
#: The caption band is on top; the last ~80 px stay blank: the player's controls cover them.
HEIGHT = 1100
#: Pixel layout (from the top) of the 800 x HEIGHT frame.
TOP = 128  # caption band above the header: three lines (``wrap`` asserts it); the x label must clear the controls
IMG_TOP, IMG_SIZE = TOP + 56, 500
LEGEND_Y = TOP + 568
PLOT_TOP, PLOT_H = TOP + 624, 180
CAPTION_TOP = 8
#: Side of the close-up at the end, in pixels of the downsample-16 image (about 70 µm of RC2 tissue).
ZOOM_SIZE = 200

ALTS = {
    "webm": "Movie, about 26 seconds, with captions. Top: two blob-filtered sections overlaid, section 693 in magenta "
            "and section 694 in green, while 694 turns through every angle in 2 degree steps. Below: a plot of the "
            "match score for each angle, which stays low except for one sharp peak near 136 degrees. At that angle "
            "the magenta and green shapes overlap. The movie ends on a checkerboard of the two sections in which "
            "cell outlines continue across the squares.",
    "still": "Last frame of the brute-force movie: a checkerboard of sections 693 and 694 after brute force, cell "
             "outlines continuing across the squares, above the score plot with one sharp peak near 136 degrees.",
    "vtt": "Captions of the brute-force movie in WebVTT.",
}


def wrap(text: str) -> str:
    """Wrap a caption to the frame width at ``CAPTION_PX``."""
    lines = textwrap.wrap(text, 46)
    assert len(lines) <= 3, text
    return "\n".join(lines)


def band(img: NDArray) -> NDArray[np.float32]:
    """A blob image shown as bright features on black: textured (dark) areas of the blob image become bright."""
    return 1.0 - ac.stretch(img)


def warp(record: nir.AlignmentRecord, target_shape: tuple[int, int], source: NDArray,
         source_shape: tuple[int, int]) -> NDArray[np.float32]:
    """``source`` warped into the target frame by ``record`` (as Nornir writes it to a .stos file)."""
    transform = record.ToImageTransform(target_shape, source_shape)
    out = nir.assemble.TransformImage(transform, np.asarray(target_shape), source, CropUndefined=False,
                                      enforce_background_cval=0)
    return np.nan_to_num(np.asarray(nir.EnsureNumpyArray(out), dtype=np.float32))


def checkerboard(a: NDArray, b: NDArray, squares: int = 6) -> NDArray[np.float32]:
    """Interleave two images in a ``squares`` x ``squares`` checkerboard."""
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    use_a = ((yy * squares // a.shape[0]) + (xx * squares // a.shape[1])) % 2 == 0
    return np.where(use_a, a, b).astype(np.float32)


def main() -> None:
    """Score every angle, run the full search, draw and encode the movie."""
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

    inputs = [img(CONTROL, "Blob"), img(MAPPED, "Blob"), img(CONTROL, "Mask"), img(MAPPED, "Mask"),
              img(CONTROL, "Leveled"), img(MAPPED, "Leveled")]
    built_stos = tem / f"StosBrute{DOWNSAMPLE}" / f"{int(MAPPED)}-{int(CONTROL)}_ctrl-TEM_Blob_map-TEM_Blob.stos"
    inputs.append(built_stos)

    def fine(section: str) -> Path:
        return (tem / section / "TEM" / "Leveled" / "Images" / f"{FINE_DOWNSAMPLE:03d}"
                / f"{section}_TEM_Leveled.png")

    inputs += [fine(CONTROL), fine(MAPPED)]

    # The same preprocessing SliceToSliceRigidRegistration does: masked pixels and extrema become noise, and the
    # blended mask marks the valid pixels.
    target = nir.ImagePermutationHelper(str(img(CONTROL, "Blob")), str(img(CONTROL, "Mask")))
    source = nir.ImagePermutationHelper(str(img(MAPPED, "Blob")), str(img(MAPPED, "Mask")))
    t_img = np.asarray(nir.EnsureNumpyArray(target.ImageWithMaskAsNoise), dtype=np.float32)
    s_img = np.asarray(nir.EnsureNumpyArray(source.ImageWithMaskAsNoise), dtype=np.float32)
    t_shape, s_shape = t_img.shape, s_img.shape
    t_valid = np.asarray(nir.EnsureNumpyArray(target.BlendedMask), dtype=bool)
    s_valid = np.asarray(nir.EnsureNumpyArray(source.BlendedMask), dtype=bool)
    scorer = stos_brute._MaskedPoseScorer(target.ImageWithMaskAsNoise, target.BlendedMask,
                                          source.ImageWithMaskAsNoise, source.BlendedMask, 0.5)
    angles = [float(a) for a in range(0, 358, 2)]  # SliceToSliceRigidRegistration's default AngleSearchRange
    sweep = [scorer.score(a, 1.0) for a in angles]
    weights = np.array([float(r.weight) for r in sweep])
    best_i = int(np.argmax(weights))
    final = stos_brute.SliceToSliceRigidRegistration(
        str(img(CONTROL, "Blob")), str(img(MAPPED, "Blob")), str(img(CONTROL, "Mask")), str(img(MAPPED, "Mask")),
        method=nir.settings.SliceToSliceMethod.BruteForce)
    built = nir.transforms.factory.LoadTransform(StosFile.Load(str(built_stos), resolve_paths=False).Transform, 1)
    runner_up = max(w for a, w in zip(angles, weights) if abs(((a - angles[best_i] + 180) % 360) - 180) > 4)
    print(f"sweep best {angles[best_i]:.1f} deg, score {weights[best_i]:.1f}; best at another angle "
          f"{runner_up:.1f} ({weights[best_i] / runner_up:.1f}x)")
    print(f"final pose: angle {final.angle:.2f} deg, scale {final.scale:.4f}, flipped {final.flippedud}, "
          f"peak {np.round(final.peak, 2)}")
    print(f"test build {built_stos.name}: {built.ToITKString()} "
          f"(angle {math.degrees(built.angle) if hasattr(built, 'angle') else float('nan'):.2f} deg)")

    # Display images: masked-out pixels black.
    t_show = band(t_img) * t_valid
    s_show = band(s_img) * s_valid
    lev_t = ac.stretch(np.asarray(nir.EnsureNumpyArray(nir.LoadImage(str(img(CONTROL, "Leveled")))), dtype=np.float32))
    lev_s = ac.stretch(np.asarray(nir.EnsureNumpyArray(nir.LoadImage(str(img(MAPPED, "Leveled")))), dtype=np.float32))

    fig = plt.figure(figsize=(ac.WIDTH / 100, HEIGHT / 100), dpi=100, facecolor="white")
    W, H = ac.WIDTH, HEIGHT

    def box(left: float, top: float, w: float, h: float) -> list[float]:
        return [left / W, 1 - (top + h) / H, w / W, h / H]

    fig.text(16 / W, 1 - (TOP + 12) / H, "Brute force: turn section 694 to fit 693", va="top", ha="left",
             fontsize=ac.px_to_pt(ac.HEADER_PX), fontweight="bold")
    ax_img = fig.add_axes(box((W - IMG_SIZE) / 2, IMG_TOP, IMG_SIZE, IMG_SIZE))
    ax_img.set_axis_off()
    im = ax_img.imshow(ac.magenta_green(t_show, np.zeros_like(t_show)), interpolation="lanczos")
    badge = ax_img.text(0.02, 0.98, "", transform=ax_img.transAxes, va="top", ha="left",
                        fontsize=ac.px_to_pt(26), fontweight="bold", color="black",
                        bbox=dict(facecolor="white", edgecolor="black", boxstyle="square,pad=0.3"))
    legend = fig.text(0.5, 1 - LEGEND_Y / H, "", ha="center", va="top", fontsize=ac.px_to_pt(ac.PLOT_PX))
    ax_plot = fig.add_axes(box(110, PLOT_TOP, W - 150, PLOT_H))
    ax_plot.set_xlim(0, 360)
    ax_plot.set_ylim(0, weights.max() * 1.25)
    ax_plot.set_xticks([0, 90, 180, 270, 360])
    ax_plot.tick_params(labelsize=ac.px_to_pt(ac.PLOT_PX))
    ax_plot.set_xlabel("Rotation of section 694 (degrees)", fontsize=ac.px_to_pt(ac.PLOT_PX))
    ax_plot.set_ylabel("Match", fontsize=ac.px_to_pt(ac.PLOT_PX))
    ax_plot.spines[["top", "right"]].set_visible(False)
    (curve,) = ax_plot.plot([], [], color="black", lw=2)
    cursor = ax_plot.axvline(0, color="#555555", lw=1.5, ls="--")
    best_mark = ax_plot.plot([], [], marker="v", ms=16, color="black", ls="none")[0]
    best_text = ax_plot.text(0, 0, "", ha="center", va="bottom", fontsize=ac.px_to_pt(ac.PLOT_PX),
                             fontweight="bold")
    caption = fig.text(16 / W, 1 - CAPTION_TOP / H, "", ha="left", va="top", fontsize=ac.px_to_pt(ac.CAPTION_PX),
                       linespacing=1.25)
    outline = [patheffects.withStroke(linewidth=3, foreground="white")]
    best_text.set_path_effects(outline)

    movie = ac.Movie(args.out_dir, BASE, fig, crf=(48, 33))

    def say(text: str) -> None:
        caption.set_text(wrap(text))
        movie.caption(text)

    overlay_legend = "Magenta: section 693, fixed.  Green: section 694, turned."
    legend.set_text(overlay_legend)
    say("Brute force turns section 694 through every angle in 2° steps and scores the best shift at each one.")
    best_so_far = -1
    for i, (angle, rec) in enumerate(zip(angles, sweep)):
        moved = warp(nir.AlignmentRecord(rec.peak, rec.weight, angle), t_shape, s_show, s_shape)
        im.set_data(ac.magenta_green(t_show, moved))
        badge.set_text(f"{angle:.0f}°")
        curve.set_data(angles[:i + 1], weights[:i + 1])
        cursor.set_xdata([angle, angle])
        if best_so_far < 0 or weights[i] > weights[best_so_far]:
            best_so_far = i
        best_mark.set_data([angles[best_so_far]], [weights[best_so_far] * 1.04])
        movie.frame()

    cursor.set_visible(False)
    best_text.set_position((angles[best_i], weights[best_i] * 1.08))
    best_text.set_text(f"best {angles[best_i]:.0f}°")
    rec = sweep[best_i]
    im.set_data(ac.magenta_green(t_show, warp(nir.AlignmentRecord(rec.peak, rec.weight, angles[best_i]),
                                              t_shape, s_show, s_shape)))
    badge.set_text(f"{angles[best_i]:.0f}°")
    say(f"Only one angle, {angles[best_i]:.0f}°, makes the shapes of both sections overlap: the score peaks there.")
    movie.hold(3.0)

    final_show = warp(final, t_shape, s_show, s_shape)
    im.set_data(ac.magenta_green(t_show, final_show))
    badge.set_text(f"{final.angle:.1f}°, ×{final.scale:.2f}")
    say(f"Nornir refines angle and scale near the peak ({final.angle:.1f}°, scale {final.scale:.2f}) "
        "and checks the section flipped over.")
    movie.hold(3.5)

    final_lev = warp(final, t_shape, lev_s, s_shape)
    board = checkerboard(lev_t, final_lev, squares=10)
    board_rgb = np.repeat(board[..., None], 3, axis=2)
    start = ac.magenta_green(t_show, final_show)
    legend.set_text("Checkerboard: squares alternate between 693 and 694.")
    badge.set_text("Locked in")
    say("With this pose, cell outlines continue from one section into the next, so a tracer can follow a cell.")
    n = round(1.0 * movie.fps)
    for k in range(1, n + 1):
        t = k / n
        im.set_data(np.clip((1 - t) * start + t * board_rgb, 0, 1))
        movie.frame()
    movie.hold(1.5)

    # Zoom into the middle of the area both sections cover, so single cell outlines are visible.
    ys, xs = np.nonzero(t_valid & (final_lev > 0))
    cy, cx = float(np.median(ys)), float(np.median(xs))
    full = (-0.5, t_shape[1] - 0.5, t_shape[0] - 0.5, -0.5)
    zoom = (cx - ZOOM_SIZE / 2, cx + ZOOM_SIZE / 2, cy + ZOOM_SIZE / 2, cy - ZOOM_SIZE / 2)
    n = round(1.5 * movie.fps)
    for k in range(1, n + 1):
        t = 0.5 - 0.5 * math.cos(math.pi * k / n)
        x0, x1, y0, y1 = ((1 - t) * f + t * z for f, z in zip(full, zoom))
        ax_img.set_xlim(x0, x1)
        ax_img.set_ylim(y0, y1)
        movie.frame()
    # Same checkerboard from the downsample-8 images (the same pose scaled by 2), so the close-up is sharp.
    fine_t = ac.stretch(np.asarray(nir.EnsureNumpyArray(nir.LoadImage(str(fine(CONTROL)))), dtype=np.float32))
    fine_s = ac.stretch(np.asarray(nir.EnsureNumpyArray(nir.LoadImage(str(fine(MAPPED)))), dtype=np.float32))
    fine_transform = final.ToImageTransform(t_shape, s_shape)
    fine_transform.Scale(DOWNSAMPLE / FINE_DOWNSAMPLE)
    fine_moved = nir.assemble.TransformImage(fine_transform, np.asarray(fine_t.shape), fine_s, CropUndefined=False,
                                             enforce_background_cval=0)
    fine_moved = np.nan_to_num(np.asarray(nir.EnsureNumpyArray(fine_moved), dtype=np.float32))
    im.set_data(np.repeat(checkerboard(fine_t, fine_moved, squares=10)[..., None], 3, axis=2))
    im.set_extent(full)
    badge.set_text("Close-up")
    movie.hold(3.5)

    paths = movie.close()
    plt.close(fig)
    ac.copy_to_static(paths, args.static_dir)
    if args.manifest_snippet:
        alts = {"webm": ALTS["webm"] + " (VP9 WebM)", "mp4": ALTS["webm"] + " (H.264 MP4)",
                "still": ALTS["still"], "vtt": ALTS["vtt"]}
        ac.write_manifest_snippet(args.manifest_snippet, paths, SCRIPT_REL, inputs, alts)


if __name__ == "__main__":
    main()
