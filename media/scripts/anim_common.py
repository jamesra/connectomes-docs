"""Shared parts of the Nornir algorithm animations (``anim_*.py``): frame layout, encoding, captions, manifest.

Each animation draws its frames with matplotlib (Agg) in a fixed top-to-bottom layout, 800 px wide: a burned-in
caption band, a header line, the image and an optional plot. Frames are piped to ffmpeg as they are drawn and written as a
VP9 WebM and an H.264 MP4 (no audio). The caption of each segment is also written as a WebVTT cue, and the last
frame is saved as the still image (poster and fallback).

ffmpeg is found on ``PATH``, else through ``imageio-ffmpeg``.
"""
from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from numpy.typing import NDArray  # noqa: E402
from PIL import Image  # noqa: E402

#: Frame width in pixels; the page shows the video at 100 % of the text column.
WIDTH = 800
#: Caption type size in pixels. At a 420 px phone width it is still about 16 px.
CAPTION_PX = 30
HEADER_PX = 30
#: Height of the caption band at the top of every frame: up to four lines of ``CAPTION_PX`` type. The player's
#: controls cover the bottom of a paused video, so captions sit above the picture, never below it.
CAPTION_BAND = 160
#: Tick and label size of plots, in pixels.
PLOT_PX = 22
FPS = 15
MAX_BYTES = 3 * 1024 * 1024
RELEASE_TAG = "media-2026-12-06p"
GROUP = "nornir-algorithms"
DEFAULT_BUILD_DIR = r"D:\nornir-test-output\TestIDocBuild"  # durable build of the Nornir TestIDocBuild test
DATA = "Nornir test data RC2_4Square (TestIDocBuild output)"


def px_to_pt(px: float) -> float:
    """Matplotlib font size in points for ``px`` pixels at 100 dpi."""
    return px * 72.0 / 100.0


def find_ffmpeg() -> str:
    """Path of an ffmpeg executable: on PATH, else the one bundled with ``imageio-ffmpeg``."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg  # type: ignore[import-not-found]
    except ImportError as exc:
        raise SystemExit("ffmpeg not found: put it on PATH or `pip install imageio-ffmpeg`") from exc
    return str(imageio_ffmpeg.get_ffmpeg_exe())


def sha256(path: Path) -> str:
    """Hex sha256 of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


#: Percentiles of the values mapped to 0 and 1 by ``stretch``, so a few bright or dark pixels do not set the contrast.
#: The two levels come from each image; the fractions are a drawing choice, chosen by eye. On the 35 Leveled and Blob
#: images of TestIDocBuild sections 690-699 (2026-12-23), 1-99 gives a range 2.5 % narrower than 0.5-99.5 (median).
STRETCH_LOW_PCT, STRETCH_HIGH_PCT = 0.5, 99.5


def stretch(arr: NDArray, mask: NDArray[np.bool_] | None = None) -> NDArray[np.float32]:
    """Map the 0.5-99.5 percentile range of ``arr`` (inside ``mask``) to 0-1, clipped."""
    arr = np.asarray(arr, dtype=np.float32)
    values = arr[mask] if mask is not None and mask.any() else arr
    lo, hi = np.percentile(values, [STRETCH_LOW_PCT, STRETCH_HIGH_PCT])
    if not hi > lo:
        raise ValueError(f"cannot stretch contrast: percentiles {STRETCH_LOW_PCT} and {STRETCH_HIGH_PCT} are both {lo}")
    print(f"contrast stretch {lo:g} to {hi:g}")
    return np.clip((arr - lo) / (hi - lo), 0.0, 1.0).astype(np.float32)


def magenta_green(a: NDArray[np.float32], b: NDArray[np.float32]) -> NDArray[np.float32]:
    """``a`` in magenta, ``b`` in green: gray where they agree, a colour where only one has a feature.

    Magenta/green stays distinguishable for red-green colour-blind readers (it becomes blue/yellow).
    """
    return np.clip(np.stack([a, b, a], axis=-1), 0.0, 1.0)


@dataclass
class Movie:
    """Streams frames from a matplotlib figure to ffmpeg and records caption cues."""

    out_dir: Path
    base: str
    fig: plt.Figure
    fps: int = FPS
    #: Constant-quality settings (VP9, H.264); higher is smaller. Rotating noisy EM texture needs high values.
    crf: tuple[int, int] = (40, 28)
    cues: list[tuple[float, float, str]] = field(default_factory=list)
    frames: int = 0
    _procs: list[subprocess.Popen] = field(default_factory=list)
    _last: NDArray[np.uint8] | None = None
    _caption: str | None = None
    _caption_start: float = 0.0

    def __post_init__(self) -> None:
        self.out_dir.mkdir(parents=True, exist_ok=True)
        w, h = (int(round(v)) for v in self.fig.get_size_inches() * self.fig.dpi)
        assert w % 2 == 0 and h % 2 == 0, "H.264 4:2:0 needs an even frame size"
        self.size = (w, h)
        ffmpeg = find_ffmpeg()
        outputs = [
            (self.path("webm"), ["-c:v", "libvpx-vp9", "-b:v", "0", "-crf", str(self.crf[0]), "-row-mt", "1", "-an"]),
            (self.path("mp4"), ["-c:v", "libx264", "-preset", "slow", "-crf", str(self.crf[1]), "-movflags", "+faststart",
                                "-an"]),
        ]
        for path, codec in outputs:
            cmd = [ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                   "-r", str(self.fps), "-i", "-", *codec, "-pix_fmt", "yuv420p", str(path)]
            self._procs.append(subprocess.Popen(cmd, stdin=subprocess.PIPE))

    def path(self, kind: str) -> Path:
        """Output path of one kind: webm, mp4, still, vtt."""
        names = {"webm": f"{self.base}.webm", "mp4": f"{self.base}.mp4", "still": f"{self.base}-still.png",
                 "vtt": f"{self.base}.vtt"}
        return self.out_dir / names[kind]

    @property
    def seconds(self) -> float:
        """Length so far, in seconds."""
        return self.frames / self.fps

    def caption(self, text: str) -> None:
        """Start a new caption cue at the current time (closes the previous one)."""
        if self._caption is not None:
            self.cues.append((self._caption_start, self.seconds, self._caption))
        self._caption, self._caption_start = text, self.seconds

    def frame(self, repeat: int = 1) -> None:
        """Draw the figure and write it ``repeat`` times."""
        self.fig.canvas.draw()
        rgb = np.asarray(self.fig.canvas.buffer_rgba())[..., :3].copy()
        data = rgb.tobytes()
        for _ in range(repeat):
            for proc in self._procs:
                assert proc.stdin is not None
                proc.stdin.write(data)
            self.frames += 1
        self._last = rgb

    def hold(self, seconds: float) -> None:
        """Repeat the current figure for ``seconds``."""
        self.frame(max(1, round(seconds * self.fps)))

    def close(self) -> dict[str, Path]:
        """Finish encoding, write the still and the WebVTT file; return the output paths."""
        for proc in self._procs:
            assert proc.stdin is not None
            proc.stdin.close()
            if proc.wait() != 0:
                raise SystemExit(f"ffmpeg failed for {self.base}")
        if self._caption is not None:
            self.cues.append((self._caption_start, self.seconds, self._caption))
        assert self._last is not None
        Image.fromarray(self._last).quantize(256, method=Image.Quantize.MEDIANCUT,
                                             dither=Image.Dither.NONE).save(self.path("still"), optimize=True)
        lines = ["WEBVTT", ""]
        for i, (start, end, text) in enumerate(self.cues, 1):
            lines += [str(i), f"{timestamp(start)} --> {timestamp(end)}", text, ""]
        self.path("vtt").write_text("\n".join(lines), encoding="utf-8", newline="\n")
        paths = {k: self.path(k) for k in ("webm", "mp4", "still", "vtt")}
        for p in paths.values():
            size = p.stat().st_size
            print(f"{p} {size} bytes{'  OVER LIMIT' if size > MAX_BYTES else ''}")
        print(f"{self.frames} frames, {self.seconds:.1f} s at {self.fps} fps, {self.size[0]}x{self.size[1]}")
        return paths


def timestamp(seconds: float) -> str:
    """WebVTT time ``hh:mm:ss.mmm``."""
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}.{ms % 1000:03d}"


def ease(fraction: float) -> float:
    """Cosine ease-in-out: 0 at ``fraction`` 0 and 1 at 1, slow at both ends, for camera moves and morphs."""
    return 0.5 - 0.5 * math.cos(math.pi * fraction)


def copy_to_static(paths: dict[str, Path], static_dir: Path) -> None:
    """Copy the outputs to where ``scripts/fetch_media.py`` puts them, so a local build shows them."""
    static_dir.mkdir(parents=True, exist_ok=True)
    for p in paths.values():
        shutil.copy2(p, static_dir / p.name)


#: Local folders and the neutral name the manifest records for each, most specific first. The manifest is public:
#: it holds no drive letter, user folder or hostname.
_NEUTRAL_ROOTS: tuple[tuple[str, str], ...] = (
    ("D:/Docker/Data/connectomes-docs/viking-release", "<Viking release build>"),
    ("D:/Docker/Data/connectomes-docs", "<docs scratch>"),
    ("D:/src/git/connectomes-docs", "<repo>"),
    ("D:/nornir-test-output", "<Nornir test output>"),
    ("D:/nornir-testdata", "<nornir-testdata>"),
)
#: Web hosts and the neutral name recorded for each.
_NEUTRAL_HOSTS: tuple[tuple[str, str], ...] = (("storage2.connectomes.pitt.edu", "<lab storage server>"),)


def neutral_path(path: str | Path) -> str:
    """The form of ``path`` that a manifest entry records: a neutral root name plus the path below it.

    ``D:\\nornir-test-output\\TestIDocBuild\\x.mosaic`` becomes ``<Nornir test output>/TestIDocBuild/x.mosaic``; a
    ``https://storage2.connectomes.pitt.edu/RC1_Crush/x`` URL becomes ``<lab storage server>/RC1_Crush/x``. A
    ``Viking.exe`` outside the release-build folder keeps its folder name under ``<Viking release build>``. Any other
    path keeps only its file name under ``<elsewhere>``, so a drive letter or host never reaches the manifest.
    Only what is recorded changes; hash the real path.
    """
    text = str(path).replace("\\", "/")
    if "://" in text:
        host, _, rest = text.split("://", 1)[1].partition("/")
        label = dict(_NEUTRAL_HOSTS).get(host.lower(), "<web server>")
        return f"{label}/{rest}"
    for root, label in _NEUTRAL_ROOTS:
        if text.lower() == root.lower() or text.lower().startswith(root.lower() + "/"):
            return label + text[len(root):]
    parts = text.rstrip("/").split("/")
    if parts[-1].lower() == "viking.exe" and len(parts) > 1:
        return f"<Viking release build>/{parts[-2]}/{parts[-1]}"
    return f"<elsewhere>/{parts[-1]}"


def write_manifest_snippet(snippet: Path, paths: dict[str, Path], script_rel: str, inputs: list[Path]) -> None:
    """Write manifest entries (same schema as ``media/manifest.json``) for the four outputs of one movie.

    The manifest has no alt text: it lives on the page that shows the movie. Input paths are recorded in the neutral
    form of ``neutral_path``.
    """
    entries = {}
    hashed = [{"path": neutral_path(p), "sha256": sha256(p)} for p in inputs]
    for kind, p in paths.items():
        entries[f"{GROUP}/{p.name}"] = {
            "script": script_rel,
            "inputs": hashed,
            "output_sha256": sha256(p),
            "data": DATA,
            "release_tag": RELEASE_TAG,
        }
    snippet.parent.mkdir(parents=True, exist_ok=True)
    snippet.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
