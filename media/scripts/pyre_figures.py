# To regenerate (from D:\src\git\connectomes-docs, on Windows with a desktop session; windows stay off screen):
#   D:\src\git\nornir\venv\pyre314\Scripts\python.exe media\scripts\pyre_figures.py --manifest-snippet <file.json>
# Writes three JPEG stills, an MP4 clip, its poster and WebVTT captions; merge the snippet into media/manifest.json.
"""Stills and a clip of correcting a registration in Pyre, rendered by Pyre itself.

The script starts Pyre's real windows (``pyre.launcher.build_container`` and ``StosWindow``) with
``WA_DontShowOnScreen``, opens a slice-to-slice transform that Nornir wrote for the RC2 test data (sections 695 onto
694, ``Grid8``, Leveled images at downsample 8), and grabs the Composite window with ``QWidget.grab()``. Every pixel
of the window is Pyre's own drawing: its overlay colours (Source magenta, Target green), control points and menus.

The pair in the test data is registered correctly. To show a wrong pair, the script introduces an error for the
demonstration: it rotates and shifts the whole grid of control points (a wrong rough pose) and moves four control
points of one grid cell (a local error). The clip then moves the points back along straight paths; that motion is
scripted, not a Pyre registration run. Points are moved through the transform's own ``UpdateTargetPointsByIndex``
and selected through the window's selection set, as Pyre's mouse commands do; the selected-point blink is held on so
every frame shows it. Pyre's settings file is never written (saving is patched out and the process
leaves with ``os._exit``).

Options:

* ``--input-dir`` or ``NORNIR_TESTINPUTPATH``: the Nornir test data (holds ``PlatformRaw/IDOC/RC2_4Square_Aligned``).
* ``--out-dir``: where the outputs go (default ``D:\\Docker\\Data\\connectomes-docs\\media\\pyre-correction``).
* ``--static-dir``: copies for a local docs build (default ``source/_static/figures/pyre-correction``).
* ``--manifest-snippet``: write manifest entries for the outputs to this JSON file.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

# Fixed scale so the window grab has the same size on every display.
os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "0"
os.environ["QT_SCALE_FACTOR"] = "1.5"

import numpy as np  # noqa: E402
from numpy.typing import NDArray  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

GROUP = "pyre-correction"
RELEASE_TAG = "media-2026-12-06l"
SCRIPT_REL = "media/scripts/pyre_figures.py"
#: Window size in logical pixels; the grab is 1.5 times this (900 x 780).
WINDOW = (600, 520)
FPS = 15
CAPTION_PX = 26
CAPTION_H = 92
STILL_LIMIT = 300 * 1024
CLIP_LIMIT = 3 * 1024 * 1024
#: The error introduced for the demonstration: rotation (degrees) and shift (y, x, pixels at downsample 8).
ROTATION_DEG = 6.0
SHIFT_YX = (25.0, -35.0)
#: Grid cell (row, column of its first corner) whose four corners get a local error, and the offsets (y, x).
LOCAL_CELL = (3, 3)
LOCAL_OFFSETS = ((-30.0, 34.0), (34.0, 30.0), (-34.0, -30.0), (30.0, -34.0))
PAIR = "695-694_ctrl-TEM_Leveled_map-TEM_Leveled.stos"


@dataclass
class Inputs:
    """The Nornir test data files this script reads."""

    root: Path

    @property
    def aligned(self) -> Path:
        return self.root / "PlatformRaw" / "IDOC" / "RC2_4Square_Aligned" / "TEM"

    @property
    def stos(self) -> Path:
        return self.aligned / "Grid8" / PAIR

    def section(self, number: int, kind: str) -> Path:
        name = "Leveled" if kind == "image" else "Mask"
        return self.aligned / f"{number:04d}" / "TEM" / name / "Images" / "008" / f"{number:04d}_TEM_{name}.png"

    def all(self) -> list[Path]:
        return [self.stos] + [self.section(n, k) for n in (694, 695) for k in ("image", "mask")]


def sha256(path: Path) -> str:
    """Hex SHA-256 of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """A sans-serif font of ``size`` pixels, falling back to PIL's default."""
    for name in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def local_stos(inputs: Inputs, work: Path) -> Path:
    """Copy the pair's .stos with image and mask paths that point into the test data (it holds build paths)."""
    from nornir_imageregistration.files.stosfile import StosFile

    stos = StosFile.Load(str(inputs.stos))
    stos.ControlImageFullPath = str(inputs.section(694, "image"))
    stos.MappedImageFullPath = str(inputs.section(695, "image"))
    stos.ControlMaskFullPath = str(inputs.section(694, "mask"))
    stos.MappedMaskFullPath = str(inputs.section(695, "mask"))
    work.mkdir(parents=True, exist_ok=True)
    out = work / PAIR
    stos.Save(str(out))
    return out


def rigid(points: NDArray, center: NDArray, t: float) -> NDArray:
    """Target points rotated about ``center`` and shifted, by fraction ``t`` of the introduced error."""
    a = np.deg2rad(ROTATION_DEG * t)
    rot = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    out = points.copy()
    out[:, 0:2] = (points[:, 0:2] - center) @ rot.T + center + np.asarray(SHIFT_YX) * t
    return out


def ease(t: float) -> float:
    """Smooth start and stop."""
    return 0.5 - 0.5 * np.cos(np.pi * min(max(t, 0.0), 1.0))


class PyreScene:
    """Pyre's real windows, off screen, with the pair loaded."""

    def __init__(self, stos_path: Path) -> None:
        import atexit

        import pyre.launcher as launcher
        import pyre.settings.persistence as persistence

        # Never write Pyre's settings file: no save, no atexit hook.
        persistence.save_app_settings = lambda settings: "(not saved)"
        launcher.SaveSettings = lambda *a, **k: None
        register = atexit.register
        atexit.register = lambda *a, **k: None
        try:
            self.container = launcher.build_container()
        finally:
            atexit.register = register

        import pyre.state
        import pyre.ui.widgets.imagetransformviewpanel as panel_module

        # A selected point blinks on a clock; hold it in its "selected" phase so every grab shows it.
        panel_module.selected_blink_phase = lambda now=None: 1
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QApplication
        from pyre.interfaces.viewtype import ViewType
        from pyre.qt_eventmanager import init_main_thread_dispatcher
        from pyre.ui.windows.stoswindow import StosWindow

        c = self.container
        self.controller = c.transform_controller()
        pyre.state.set_current_stos_config(pyre.state.StosState(
            transform_controller=self.controller, image_manager=c.image_manager(),
            image_viewmodel_manager=c.image_viewmodel_manager(), image_loader=c.image_loader(),
            window_manager=c.window_manager()))
        launcher.DefineDefaultSurface()
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts, True)
        self.app = QApplication(sys.argv[:1])
        init_main_thread_dispatcher()
        wm = c.window_manager()
        for vt, title in ((ViewType.Source, "Source Image"), (ViewType.Target, "Target Image"),
                          (ViewType.Composite, "Composite")):
            w = StosWindow(None, vt, title, vt)
            w.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
            w.resize(*WINDOW)
            wm.add(vt, w)
            w.show()
        self.window = wm[ViewType.Composite]
        self.panel = self.window.imagepanel
        self.settle(0.3)
        StosWindow.loadStos(str(stos_path))
        self.settle(1.5)
        import nornir_imageregistration

        points = self.controller.TransformModel.points
        self._xp = type(points).__module__.split(".")[0]  # "numpy" or "cupy": SetPoints keeps the model's kind
        self.good = np.asarray(nornir_imageregistration.EnsureNumpyArray(points), dtype=np.float64)
        self.selected = self.panel._selected_points  # the set the window's mouse commands edit

    def settle(self, seconds: float) -> None:
        """Run Qt's event loop for ``seconds`` so coalesced updates and loads finish."""
        import time

        end = time.monotonic() + seconds
        while time.monotonic() < end:
            self.app.processEvents()
            time.sleep(0.01)

    def set_points(self, points: NDArray) -> None:
        """Move every control point's target-space position, as dragging points in the Composite window does."""
        target = points[:, 0:2].astype(np.float64)
        index = np.arange(points.shape[0])
        if self._xp == "cupy":
            import cupy

            target, index = cupy.asarray(target), cupy.asarray(index)
        self.controller.TransformModel.UpdateTargetPointsByIndex(index, target, remove_duplicates=False)

    def select(self, indices: set[int]) -> None:
        self.selected.clear()
        for i in indices:
            self.selected.add(i)

    def fit(self) -> None:
        self.panel.center_camera()

    def look(self, center_yx: NDArray, scale: float) -> None:
        self.panel.camera.lookat = center_yx
        self.panel.camera.scale = scale

    def grab(self) -> Image.Image:
        """The Composite window as Pyre draws it."""
        self.settle(0.05)
        self.panel._glpanel.update()
        self.settle(0.05)
        q = self.window.grab().toImage()
        q = q.convertToFormat(q.Format.Format_RGB888)
        w, h = q.width(), q.height()
        buf = q.constBits().asstring(q.sizeInBytes())
        arr = np.frombuffer(buf, np.uint8).reshape(h, q.bytesPerLine())[:, : w * 3].reshape(h, w, 3)
        return Image.fromarray(arr.copy())


@dataclass
class Clip:
    """Frames piped to ffmpeg as H.264, with a caption band burned in and WebVTT cues."""

    out_dir: Path
    base: str
    size: tuple[int, int]
    cues: list[tuple[float, float, str]] = field(default_factory=list)
    frames: int = 0
    last: Image.Image | None = None
    _caption: str = ""
    _start: float = 0.0

    def __post_init__(self) -> None:
        import imageio_ffmpeg

        ffmpeg = shutil.which("ffmpeg") or imageio_ffmpeg.get_ffmpeg_exe()
        w, h = self.size[0], self.size[1] + CAPTION_H
        self.full = (w, h)
        self.proc = subprocess.Popen(
            [ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r",
             str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "30", "-movflags", "+faststart",
             "-an", "-pix_fmt", "yuv420p", str(self.path("mp4"))], stdin=subprocess.PIPE)

    def path(self, kind: str) -> Path:
        names = {"mp4": f"{self.base}.mp4", "poster": f"{self.base}-poster.jpg", "vtt": f"{self.base}.vtt"}
        return self.out_dir / names[kind]

    @property
    def seconds(self) -> float:
        return self.frames / FPS

    def caption(self, text: str) -> None:
        if self._caption:
            self.cues.append((self._start, self.seconds, self._caption))
        self._caption, self._start = text, self.seconds

    def add(self, img: Image.Image, repeat: int = 1) -> None:
        frame = Image.new("RGB", self.full, (24, 24, 24))
        frame.paste(img.resize(self.size), (0, 0))
        draw = ImageDraw.Draw(frame)
        fnt = font(CAPTION_PX)
        lines = wrap(self._caption, fnt, self.full[0] - 32)
        y = self.size[1] + (CAPTION_H - len(lines) * (CAPTION_PX + 6)) // 2
        for line in lines:
            draw.text((16, y), line, font=fnt, fill=(255, 255, 255))
            y += CAPTION_PX + 6
        data = np.asarray(frame).tobytes()
        assert self.proc.stdin is not None
        for _ in range(repeat):
            self.proc.stdin.write(data)
            self.frames += 1
        self.last = frame

    def hold(self, img: Image.Image, seconds: float) -> None:
        self.add(img, max(1, round(seconds * FPS)))

    def close(self) -> dict[str, Path]:
        assert self.proc.stdin is not None and self.last is not None
        self.proc.stdin.close()
        if self.proc.wait() != 0:
            raise SystemExit("ffmpeg failed")
        self.cues.append((self._start, self.seconds, self._caption))
        self.last.save(self.path("poster"), quality=80, optimize=True)
        lines = ["WEBVTT", ""]
        for i, (a, b, text) in enumerate(self.cues, 1):
            lines += [str(i), f"{stamp(a)} --> {stamp(b)}", text, ""]
        self.path("vtt").write_text("\n".join(lines), encoding="utf-8", newline="\n")
        print(f"clip: {self.frames} frames, {self.seconds:.1f} s, {self.full[0]}x{self.full[1]}")
        return {k: self.path(k) for k in ("mp4", "poster", "vtt")}


def wrap(text: str, fnt: ImageFont.FreeTypeFont | ImageFont.ImageFont, width: int) -> list[str]:
    """Greedy word wrap to ``width`` pixels."""
    lines: list[str] = []
    for word in text.split():
        trial = f"{lines[-1]} {word}" if lines else word
        if lines and fnt.getlength(trial) <= width:
            lines[-1] = trial
        else:
            lines.append(word)
    return lines


def stamp(seconds: float) -> str:
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}.{ms % 1000:03d}"


def save_still(img: Image.Image, path: Path) -> Path:
    """JPEG at the highest quality that stays under the still size limit."""
    for quality in (85, 80, 75, 70, 65, 60):
        img.save(path, quality=quality, optimize=True)
        if path.stat().st_size <= STILL_LIMIT:
            break
    return path


ALTS = {
    "01-wrong-pair.jpg": "Pyre's Composite window showing sections 695 (magenta) and 694 (green) overlaid. The magenta "
                         "section is rotated and shifted against the green one, so every membrane appears twice, once "
                         "in each colour; yellow circles mark the grid of control points.",
    "02-move-points.jpg": "Pyre's Composite window zoomed in on one grid cell after the rough pose is right. One "
                          "control point is selected and has been moved into place; around the three corners not yet "
                          "moved, membranes still appear twice, in magenta and green, offset from each other.",
    "03-registered.jpg": "The same zoomed view after the four control points are back in place. The overlay is mostly "
                         "gray and each membrane appears once, running continuously from section 695 into 694.",
    "correction.mp4": "Clip of Pyre's Composite window: a wrongly registered pair is rotated and shifted into rough "
                      "register, the view zooms in on a grid cell where membranes still appear twice, and four "
                      "control points are moved one at a time until each membrane appears once.",
    "correction-poster.jpg": "Last frame of the clip: the zoomed Composite view after correction, membranes appearing "
                             "once, with the caption 'Registered'.",
    "correction.vtt": "Captions for the Pyre correction clip.",
}


def render(scene: PyreScene, out_dir: Path) -> list[Path]:
    """Draw the stills and the clip; return the output paths."""
    good = scene.good
    rows = int(round(np.sqrt(good.shape[0])))
    w, h = scene.controller.width, scene.controller.height
    center = np.array([(h or 0) / 2.0, (w or 0) / 2.0])
    r, c0 = LOCAL_CELL
    cell = [r * rows + c0, r * rows + c0 + 1, (r + 1) * rows + c0, (r + 1) * rows + c0 + 1]
    local = good.copy()
    for idx, off in zip(cell, LOCAL_OFFSETS):
        local[idx, 0:2] += off
    zoom_center = good[cell, 0:2].mean(axis=0)
    zoom_scale = (WINDOW[0] - 40) / (2.2 * np.ptp(good[cell, 1]))
    outputs: list[Path] = []

    # Stills.
    scene.fit()
    scene.set_points(rigid(local, center, 1.0))
    outputs.append(save_still(scene.grab(), out_dir / "01-wrong-pair.jpg"))
    first_moved = local.copy()
    first_moved[cell[0]] = good[cell[0]]
    scene.set_points(first_moved)
    scene.look(zoom_center, zoom_scale)
    scene.select({cell[0]})
    outputs.append(save_still(scene.grab(), out_dir / "02-move-points.jpg"))
    scene.select(set())
    scene.set_points(good)
    outputs.append(save_still(scene.grab(), out_dir / "03-registered.jpg"))

    # Clip.
    scene.fit()
    fit_center, fit_scale = scene.panel.camera.lookat, scene.panel.camera.scale
    scene.set_points(rigid(local, center, 1.0))
    first = scene.grab()
    clip = Clip(out_dir, "correction", first.size)
    clip.caption("A wrong pair: membranes appear twice, once in magenta (695) and once in green (694).")
    clip.hold(first, 2.5)
    clip.caption("Step 3, rough pose: the section is rotated and shifted into place.")
    n = int(3.0 * FPS)
    for i in range(1, n + 1):
        scene.set_points(rigid(local, center, 1.0 - ease(i / n)))
        clip.add(scene.grab())
    clip.hold(scene.grab(), 0.8)
    clip.caption("Step 4: zoom in where membranes still appear twice.")
    n = int(1.5 * FPS)
    for i in range(1, n + 1):
        t = ease(i / n)
        scene.look(fit_center + (zoom_center - fit_center) * t, float(np.exp(np.log(fit_scale) * (1 - t)
                                                                               + np.log(zoom_scale) * t)))
        clip.add(scene.grab())
    clip.caption("Step 4: select a control point and move it until the membranes meet.")
    pts = local.copy()
    for idx in cell:
        scene.select({idx})
        start = pts[idx].copy()
        n = int(0.9 * FPS)
        for i in range(1, n + 1):
            pts[idx] = start + (good[idx] - start) * ease(i / n)
            scene.set_points(pts)
            clip.add(scene.grab())
        clip.hold(scene.grab(), 0.3)
    scene.select(set())
    scene.set_points(good)
    clip.caption("Registered: each membrane appears once and continues from one section to the next.")
    clip.hold(scene.grab(), 3.0)
    outputs.extend(clip.close().values())
    return outputs


def main() -> None:
    """Parse arguments, render, and write the outputs and manifest entries."""
    repo = Path(__file__).resolve().parents[2]
    test_in = os.environ.get("NORNIR_TESTINPUTPATH", os.environ.get("TESTINPUTPATH", r"D:\nornir-testdata"))
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--input-dir", type=Path, default=Path(test_in))
    p.add_argument("--out-dir", type=Path, default=Path(r"D:\Docker\Data\connectomes-docs\media") / GROUP)
    p.add_argument("--static-dir", type=Path, default=repo / "source" / "_static" / "figures" / GROUP)
    p.add_argument("--manifest-snippet", type=Path, default=None)
    args = p.parse_args()

    inputs = Inputs(args.input_dir)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    try:
        scene = PyreScene(local_stos(inputs, args.out_dir / "work"))
        outputs = render(scene, args.out_dir)
    except BaseException:
        import traceback

        traceback.print_exc()
        sys.stdout.flush()
        os._exit(2)  # Pyre's worker pools would otherwise keep the process alive

    import pyre

    version = getattr(pyre, "__version__", None)
    data = "Nornir test data RC2_4Square_Aligned, Grid8 695-694, rendered by Pyre" + (f" {version}" if version else "")
    entries = {}
    hashed = [{"path": str(q), "sha256": sha256(q)} for q in inputs.all()]
    args.static_dir.mkdir(parents=True, exist_ok=True)
    failed = False
    for out in outputs:
        size = out.stat().st_size
        limit = CLIP_LIMIT if out.suffix == ".mp4" else STILL_LIMIT
        print(f"{out} {size} bytes{'  OVER LIMIT' if size > limit else ''}")
        failed |= size > limit
        shutil.copy2(out, args.static_dir / out.name)
        entries[f"{GROUP}/{out.name}"] = {"script": SCRIPT_REL, "inputs": hashed, "output_sha256": sha256(out),
                                          "data": data, "alt": ALTS[out.name], "release_tag": RELEASE_TAG}
    if args.manifest_snippet is not None:
        args.manifest_snippet.parent.mkdir(parents=True, exist_ok=True)
        args.manifest_snippet.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
    sys.stdout.flush()
    # Leave without Qt teardown or atexit hooks: Pyre's own exit path would save its settings.
    os._exit(1 if failed else 0)


if __name__ == "__main__":
    main()
