"""Record scripted Viking documentation clips with Viking's headless ``--record`` mode.

For each clip in ``clips/*.yaml`` this converts the YAML to the JSON Viking reads (see ``SPEC.md``), runs
``Viking.exe --demo --record <clip.json> --out <dir>``, waits for it to exit, then encodes the PNG frames it wrote
into WebM (VP9), MP4 (H.264), a poster still and WebVTT captions, and prints entries for ``media/manifest.json``.

Run with the Nornir venv (it has PyYAML and imageio-ffmpeg; ffmpeg on PATH is used first)::

    D:\\src\\git\\nornir\\venv\\pyre314\\Scripts\\python.exe media\\scripts\\viking_clips\\runner.py [clip names]

Viking: ``--viking <path>``, else ``VIKING_EXE``, else Viking Test (``%LOCALAPPDATA%\\VikingTest\\current``), else
production Viking (``%LOCALAPPDATA%\\Viking\\current``). Installed builds are used only from FileVersion 1.2.157 (the
first with record mode; older builds open the login window and wait). An explicit ``--viking`` or ``VIKING_EXE`` below
that version is used with a warning (dev builds). Viking is killed (by PID) when it overruns its timeout.
Output: ``D:\\Docker\\Data\\connectomes-docs\\media\\viking-clips\\`` unless ``--out`` is given.

A ``segment`` step names its server only by environment variable (``endpoint: $VIKING_CLIP_SEG_ENDPOINT``,
``tls_name: $VIKING_CLIP_SEG_TLS_NAME``); the runner fills in the values, so no address is kept in a clip file.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

HERE = Path(__file__).resolve().parent
CLIPS_DIR = HERE / "clips"
DEFAULT_OUT = Path(r"D:\Docker\Data\connectomes-docs\media\viking-clips")
SCRIPT_REL = "media/scripts/viking_clips/runner.py"
DATA = "RC1 public volume, anonymous access (Viking --demo --record)"
OPS = {"open", "section", "pan", "zoom", "hold", "caption", "overlays", "channel", "contrast", "segment", "ui", "pen", "resegment", "autopoly", "transform",
       "drag", "click", "wheel", "menu"}
#: Mouse and menu steps (Viking-Net4.8 91034b3c or later).
MOUSE_OPS = {"drag", "click", "wheel", "menu"}
#: ui dialogs (Viking-Net4.8 6fbaa5a4 or later).
UI_DIALOGS = ("goto_location", "goto_structure", "goto_location_id")
# overlays, channel and contrast need a build from Viking-Net4.8 5fb8fef3 or later (still FileVersion 1.2.157); an
# older build exits 2 with "unknown op". segment needs Viking-Net4.8 186c67ad or later.
OPS_5FB8FEF3 = {"overlays", "channel", "contrast"}
#: segment fields that must name an environment variable ("$NAME"), so clip files hold no server address.
SEGMENT_ENV_FIELDS = ("endpoint", "tls_name")
MIN_VERSION = (1, 2, 157)
# Startup and sign-in, then a budget per rendered frame (Viking waits up to 60 s for one frame's tiles; this is the
# typical case with margin, not the worst case).
TIMEOUT_BASE_SECONDS = 180
TIMEOUT_PER_FRAME_SECONDS = 5
# A segment step waits for the server up to 3 minutes before it fails.
TIMEOUT_PER_SEGMENT_SECONDS = 180
# Encode limits: each movie at most 3 MB; the bitrate cap leaves a margin for VP9 and x264 overshoot.
MAX_BYTES = 3_000_000
MAX_KBIT = 2200
BYTES_MARGIN = 0.85


def file_version(exe: Path) -> tuple[tuple[int, ...], str]:
    """(FileVersion as ints, ProductVersion string) of a Windows executable; ((), "") if it has none."""
    import ctypes
    from ctypes import wintypes

    ver = ctypes.WinDLL("version", use_last_error=True)
    size = ver.GetFileVersionInfoSizeW(str(exe), None)
    if not size:
        return (), ""
    buf = ctypes.create_string_buffer(size)
    if not ver.GetFileVersionInfoW(str(exe), 0, size, buf):
        return (), ""
    ptr = ctypes.c_void_p()
    length = wintypes.UINT()
    numbers: tuple[int, ...] = ()
    if ver.VerQueryValueW(buf, "\\", ctypes.byref(ptr), ctypes.byref(length)) and length.value:
        ms, ls = ctypes.cast(ptr, ctypes.POINTER(wintypes.DWORD * 4)).contents[2:4]
        numbers = (ms >> 16, ms & 0xFFFF, ls >> 16, ls & 0xFFFF)
    product = ""
    if ver.VerQueryValueW(buf, "\\VarFileInfo\\Translation", ctypes.byref(ptr), ctypes.byref(length)) and length.value:
        lang, codepage = ctypes.cast(ptr, ctypes.POINTER(wintypes.WORD * 2)).contents
        key = f"\\StringFileInfo\\{lang:04x}{codepage:04x}\\ProductVersion"
        if ver.VerQueryValueW(buf, key, ctypes.byref(ptr), ctypes.byref(length)) and length.value:
            product = ctypes.wstring_at(ptr.value, length.value).rstrip("\0")
    return numbers, product


def version_text(numbers: tuple[int, ...]) -> str:
    """``1.2.157.0`` from a version tuple."""
    return ".".join(str(n) for n in numbers) or "unknown"


def choose_viking_exe(explicit: Path | None) -> Path:
    """The Viking.exe to record with (see the module docstring for the order)."""
    explicit = explicit or (Path(os.environ["VIKING_EXE"]) if os.environ.get("VIKING_EXE") else None)
    if explicit is not None:
        if not explicit.is_file():
            raise SystemExit(f"Viking not found at {explicit}.")
        numbers, _ = file_version(explicit)
        if numbers[:3] < MIN_VERSION:
            print(f"warning: {explicit} is version {version_text(numbers)}, below "
                  f"{version_text(MIN_VERSION)}; using it because it was given explicitly", file=sys.stderr)
        return explicit
    local = Path(os.environ.get("LOCALAPPDATA", ""))
    tried = []
    for exe in (local / "VikingTest" / "current" / "Viking.exe", local / "Viking" / "current" / "Viking.exe"):
        if not exe.is_file():
            tried.append(f"{exe} (missing)")
            continue
        numbers, _ = file_version(exe)
        if numbers[:3] >= MIN_VERSION:
            return exe
        tried.append(f"{exe} ({version_text(numbers)})")
    raise SystemExit(f"No Viking with record mode (>= {version_text(MIN_VERSION)}) found: " + "; ".join(tried)
                     + ". Pass --viking <path> or set VIKING_EXE to a dev build.")


def frames_rendered(spec: dict[str, Any]) -> int:
    """Frames Viking renders (a hold renders once and copies the rest), for the timeout."""
    n = 0
    for step in spec["steps"]:
        op = step["op"]
        if op == "hold":
            n += 1
        elif op in ("pan", "zoom"):
            n += int(step["frames"])
        elif op == "ui":
            n += 1
        elif op == "section":
            n += abs(int(step["delta"]))
        elif op == "segment":
            n += 1 + TIMEOUT_PER_SEGMENT_SECONDS // TIMEOUT_PER_FRAME_SECONDS
        elif op == "autopoly":
            n += 1 + TIMEOUT_PER_SEGMENT_SECONDS // TIMEOUT_PER_FRAME_SECONDS
        elif op == "resegment":
            n += int(step.get("grow_frames") or 1) + TIMEOUT_PER_SEGMENT_SECONDS // TIMEOUT_PER_FRAME_SECONDS
        elif op == "pen":
            n += int(step["frames"]) + 2
        elif op in ("drag", "wheel"):
            n += int(step["frames"]) + 1
        elif op in ("click", "menu"):
            n += 2
    return n


def find_ffmpeg() -> str:
    """ffmpeg on PATH, else the binary bundled with ``imageio-ffmpeg``."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg  # type: ignore[import-not-found]
    except ImportError as exc:
        raise SystemExit("ffmpeg not found: put it on PATH or run with the Nornir pyre314 venv") from exc
    return str(imageio_ffmpeg.get_ffmpeg_exe())


def load_spec(path: Path) -> dict[str, Any]:
    """Read and validate one clip YAML."""
    spec = yaml.safe_load(path.read_text(encoding="utf-8"))
    for key in ("name", "volume", "fps", "width", "height", "steps"):
        if key not in spec:
            raise SystemExit(f"{path.name}: missing '{key}'")
    if not str(spec["volume"]).lower().startswith(("https://", "http://")):
        raise SystemExit(f"{path.name}: 'volume' must be the volume's VikingXML URL")
    for i, step in enumerate(spec["steps"]):
        if step.get("op") not in OPS:
            raise SystemExit(f"{path.name}: step {i} has unknown op {step.get('op')!r}")
        problem = check_new_op(step)
        if problem:
            raise SystemExit(f"{path.name}: step {i} ({step['op']}): {problem}")
    return spec


def check_new_op(step: dict[str, Any]) -> str:
    """The rule an overlays, channel or contrast step breaks (Viking's ClipStep.Parse rules), or "" if none."""
    op = step["op"]
    if op == "overlays" and not isinstance(step.get("show"), bool):
        return "'show' must be true or false"
    if op == "channel" and ("name" not in step or not (step["name"] is None or isinstance(step["name"], str))):
        return "'name' must be a channel name (e.g. GABA.VikingTEM), or null for each section's own channels"
    if op == "transform" and ("name" not in step or not (step["name"] is None or isinstance(step["name"], str))):
        return "'name' must be a volume transform name (e.g. SliceToVolumeLinear1), or null for none (unregistered)"
    if op == "contrast":
        if step.get("auto") is True:
            return ""
        black, white, gamma = step.get("black"), step.get("white"), step.get("gamma")
        if not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (black, white)):
            return "give 'black' and 'white' (stored codes 0-255), or 'auto: true'"
        if black < 0 or white > 255 or white <= black:
            return "'black' and 'white' are stored codes 0 to 255, and 'white' must be above 'black'"
        if gamma is not None and (not isinstance(gamma, (int, float)) or isinstance(gamma, bool) or gamma <= 0):
            return "'gamma' must be a positive number, or omitted for Auto gamma"
    if op == "ui":
        if str(step.get("dialog", "")).lower() not in UI_DIALOGS:
            return f"'dialog' must be one of {', '.join(UI_DIALOGS)}"
        if not isinstance(step.get("text"), str):
            return "'text' (what is typed into the dialog) is required"
        for key in ("hold", "type_frames"):
            required = key == "hold"
            if (required or step.get(key) is not None) and (not isinstance(step.get(key), int) or step[key] < 1):
                return f"'{key}' must be a positive whole number"
    if op == "pen":
        pts = step.get("points")
        if not isinstance(pts, list) or len(pts) < 2 or not all(
                isinstance(p, list) and len(p) == 2
                and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in p) for p in pts):
            return "'points' must be at least two [x, y]"
        for key in ("frames", "hold"):
            if not isinstance(step.get(key), int) or step[key] < 1:
                return f"'{key}' must be a positive whole number"
        if step.get("choose") is not None and (not isinstance(step.get("choose_hold"), int) or step["choose_hold"] < 1):
            return "'choose' needs 'choose_hold' (frames)"
        if step.get("keep") is not None:
            if not isinstance(step["keep"], bool):
                return "'keep' must be true or false"
            if step["keep"] and step.get("choose") is None:
                return "'keep' needs 'choose' (the choice to run)"
            if step["keep"] and (not isinstance(step.get("keep_hold"), int) or step["keep_hold"] < 1):
                return "'keep' needs 'keep_hold' (frames)"
    if op == "segment":
        def is_number(v: Any) -> bool:
            return isinstance(v, (int, float)) and not isinstance(v, bool)

        has_disc = "x" in step or "y" in step
        if has_disc and not (is_number(step.get("x")) and is_number(step.get("y"))):
            return "'x' and 'y' (volume pixels on the current section) must both be numbers"
        strokes = step.get("strokes") or []
        if not isinstance(strokes, list):
            return "'strokes' must be a list of {points: [[x, y], ...], background: bool, radius: number}"
        for i, stroke in enumerate(strokes):
            points = stroke.get("points") if isinstance(stroke, dict) else None
            if not points or not all(isinstance(p, list) and len(p) == 2 and all(is_number(v) for v in p) for p in points):
                return f"stroke {i}: 'points' must be a list of [x, y]"
            if not isinstance(stroke.get("background", False), bool):
                return f"stroke {i}: 'background' must be true or false"
        if not has_disc and not any(not s.get("background", False) for s in strokes):
            return "give 'x' and 'y' for a disc, or a foreground stroke in 'strokes'"
        for key in ("paint_frames", "accept_hold"):
            if key in step and step[key] is not None and (not isinstance(step[key], int) or step[key] < 1):
                return f"'{key}' must be a positive whole number"
        if not isinstance(step.get("hold"), int) or step["hold"] < 1:
            return "'hold' (frames the proposal is shown) must be a positive whole number"
        return check_service_fields(step)
    if op == "resegment":
        location = step.get("location_id")
        if not isinstance(location, int) or isinstance(location, bool) or location < 1:
            return "'location_id' must be a location ID (a polygon on the current section)"
        grow = step.get("grow_nm", 0)
        if grow is not None and (not isinstance(grow, (int, float)) or isinstance(grow, bool)):
            return "'grow_nm' must be a number of nanometres (negative shrinks)"
        for key in ("edit_hold", "hold"):
            if not isinstance(step.get(key), int) or step[key] < 1:
                return f"'{key}' must be a positive whole number"
        for key in ("grow_frames", "pending_hold", "accept_hold"):
            if key in step and step[key] is not None and (not isinstance(step[key], int) or step[key] < 1):
                return f"'{key}' must be a positive whole number"
        return check_service_fields(step)
    if op == "autopoly":
        if not isinstance(step.get("hold"), int) or step["hold"] < 1:
            return "'hold' (frames the proposals are shown) must be a positive whole number"
        accept = step.get("accept")
        if accept is not None:
            if not isinstance(accept, int) or isinstance(accept, bool) or accept < 1:
                return "'accept' must be the location ID of a circle that gets a proposal"
            if not isinstance(step.get("accept_hold"), int) or step["accept_hold"] < 1:
                return "'accept' needs 'accept_hold' (frames)"
        return check_service_fields(step)
    if op in MOUSE_OPS:
        return check_mouse_op(step)
    return ""


def check_mouse_op(step: dict[str, Any]) -> str:
    """drag, click, wheel, menu (Viking-Net4.8 91034b3c or later): "" when the fields are valid, else the problem."""
    op = step["op"]

    def is_point(v: Any) -> bool:
        return isinstance(v, list) and len(v) == 2 and all(
            isinstance(c, (int, float)) and not isinstance(c, bool) for c in v)

    def positive(key: str) -> bool:
        return isinstance(step.get(key), int) and not isinstance(step[key], bool) and step[key] >= 1

    for key in {"drag": ("from", "to"), "click": ("at",), "wheel": ("at",), "menu": ()}[op]:
        if not is_point(step.get(key)):
            return f"'{key}' must be [x, y] in volume pixels"
    for key in {"drag": ("frames", "hold"), "click": ("hold",), "wheel": ("frames", "hold"), "menu": ("hold",)}[op]:
        if not positive(key):
            return f"'{key}' must be a positive whole number"
    if op in ("drag", "click") and step.get("button") not in (None, "left", "right", "middle"):
        return "'button' must be left, right or middle"
    mods = step.get("modifiers")
    if op != "menu" and mods is not None and (
            not isinstance(mods, list) or any(m not in ("shift", "ctrl", "control", "alt") for m in mods)):
        return "'modifiers' must be a list of shift, ctrl, alt"
    if op == "click" and step.get("double") is not None and not isinstance(step["double"], bool):
        return "'double' must be true or false"
    if op == "wheel" and (not isinstance(step.get("delta"), int) or isinstance(step["delta"], bool) or step["delta"] == 0):
        return "'delta' must be a whole number of wheel notches, not 0"
    if op == "menu":
        if not isinstance(step.get("choose"), str) or not step["choose"].strip():
            return "'choose' must be the item's caption ('Change Shape > Circle' for a submenu item)"
        if step.get("keep") is not None and not isinstance(step["keep"], bool):
            return "'keep' must be true or false"
        if step.get("keep") and not positive("keep_hold"):
            return "'keep' needs 'keep_hold' (frames)"
    return ""


def check_service_fields(step: dict[str, Any]) -> str:
    """segment, resegment and autopoly: the service fields name environment variables; "" when they do."""
    for key in SEGMENT_ENV_FIELDS:
        value = step.get(key)
        required = key == "endpoint" or value is not None
        if required and not (isinstance(value, str) and value.startswith("$") and len(value) > 1):
            return f"'{key}' must name an environment variable, e.g. $VIKING_CLIP_SEG_" \
                   f"{'ENDPOINT' if key == 'endpoint' else 'TLS_NAME'}; clip files hold no server address"
    return ""


def expand_env(step: dict[str, Any]) -> dict[str, Any]:
    """A segment, resegment or autopoly step with its ``$NAME`` fields replaced by the environment's values (other steps unchanged)."""
    if step["op"] not in ("segment", "resegment", "autopoly"):
        return step
    out = dict(step)
    for key in SEGMENT_ENV_FIELDS:
        if key in out:
            name = out[key][1:]
            value = os.environ.get(name, "").strip()
            if not value:
                raise SystemExit(f"{step['op']} step: environment variable {name} is not set (it gives the '{key}')")
            out[key] = value
    return out


def to_viking_json(spec: dict[str, Any]) -> dict[str, Any]:
    """The subset of the spec Viking reads (docs-only keys such as title and alt are dropped), with segment steps'
    environment variables filled in."""
    out = {k: spec[k] for k in ("name", "volume", "fps", "width", "height")}
    if spec.get("poster_frame") is not None:
        out["poster_frame"] = spec["poster_frame"]
    out["steps"] = [expand_env(s) for s in spec["steps"]]
    return out


def run_viking(exe: Path, clip_json: Path, out_dir: Path, timeout: int) -> None:
    """Run Viking in record mode; kill it (by PID) if it overruns ``timeout`` seconds; fail with its reason."""
    cmd = [str(exe), "--demo", "--record", str(clip_json), "--out", str(out_dir)]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
        proc.kill()
        proc.communicate()
        raise SystemExit(f"Viking (PID {proc.pid}) did not exit within {timeout} s for {clip_json.name}; killed it. "
                         "A build without record mode opens the login window and waits.") from exc
    err = (err or "") + (out or "")
    error_txt = out_dir / "error.txt"
    if error_txt.is_file():
        err += "\n" + error_txt.read_text(encoding="utf-8", errors="replace")
    if proc.returncode == 4:
        raise SystemExit("Viking exited 4: another record-mode Viking is running on this computer. Wait for it to "
                         "finish (or ask its owner), then run again; not retrying.")
    if proc.returncode != 0:
        meaning = {2: "bad arguments or clip", 3: "sign-in, volume or step failed"}.get(proc.returncode, "")
        raise SystemExit(f"Viking exited {proc.returncode} ({meaning}) for {clip_json.name}:\n{err.strip()[-2000:]}")
    if not (out_dir / "steps.json").is_file() or not (out_dir / "frames" / "frame_000001.png").is_file():
        raise SystemExit(f"Viking exited 0 but wrote no frames or steps.json in {out_dir}. "
                         "Check the build has record mode.")


def timestamp(seconds: float) -> str:
    """WebVTT time ``hh:mm:ss.mmm``."""
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}.{ms % 1000:03d}"


def build_vtt(steps: list[dict[str, Any]], fps: int, frame_count: int) -> str:
    """WebVTT from the ``caption`` steps of steps.json: each cue runs until the next caption or the clip's end."""
    caps = [(s["frame"], s.get("caption") or "") for s in steps if s.get("op") == "caption"]
    lines = ["WEBVTT", ""]
    n = 0
    for i, (frame, text) in enumerate(caps):
        if not text:
            continue
        end_frame = caps[i + 1][0] if i + 1 < len(caps) else frame_count + 1
        if end_frame <= frame:
            continue
        n += 1
        lines += [str(n), f"{timestamp((frame - 1) / fps)} --> {timestamp((end_frame - 1) / fps)}", text, ""]
    return "\n".join(lines)


def encode(ffmpeg: str, frames_dir: Path, fps: int, out: Path, name: str) -> dict[str, Path]:
    """Encode frames to WebM, MP4 and a poster PNG (Viking's poster.png when the clip set poster_frame, else the last
    frame); return the paths."""
    pattern = str(frames_dir / "frame_%06d.png")
    base = [ffmpeg, "-y", "-loglevel", "error", "-framerate", str(fps), "-i", pattern]
    # Capped at 2.2 Mbit/s (labels and membranes stay legible at 420 px), lower for clips over about 10 s so each file
    # stays under 3 MB (cmp-channels, 14 s of CMP colour, came out at 3.17 MB WebM at 2.2 Mbit/s).
    seconds = len(list(frames_dir.glob("frame_*.png"))) / fps
    kbit = min(MAX_KBIT, int(MAX_BYTES * 8 * BYTES_MARGIN / seconds / 1000))
    # VP9 in two passes at the target bitrate: one-pass constrained quality (-b:v with -crf) overshot the cap 2.4x on
    # why-registration-matters (41 distinct noisy TEM frames: 5.7 MB at 1457k), and -maxrate is not honoured by libvpx.
    passlog = str(out / f"{name}-vp9pass")
    vp9 = ["-c:v", "libvpx-vp9", "-b:v", f"{kbit}k", "-row-mt", "1", "-an", "-pix_fmt", "yuv420p",
           "-passlogfile", passlog]
    if subprocess.run([*base, *vp9, "-pass", "1", "-f", "null", os.devnull]).returncode != 0:
        raise SystemExit(f"ffmpeg VP9 first pass failed for {name}")
    jobs = {
        "webm": [*base, *vp9, "-pass", "2"],
        "mp4": [*base, "-c:v", "libx264", "-preset", "slow", "-crf", "26", "-maxrate", f"{kbit}k",
                "-bufsize", f"{2 * kbit}k", "-movflags", "+faststart", "-an", "-pix_fmt", "yuv420p"],
    }
    paths: dict[str, Path] = {}
    for ext, cmd in jobs.items():
        path = out / f"{name}.{ext}"
        if subprocess.run([*cmd, str(path)]).returncode != 0:
            raise SystemExit(f"ffmpeg failed for {path}")
        paths[ext] = path
        if path.stat().st_size > MAX_BYTES:
            raise SystemExit(f"{path} is {path.stat().st_size} bytes, over the {MAX_BYTES}-byte limit; shorten the clip")
    for log in out.glob(f"{name}-vp9pass*.log"):
        log.unlink()
    poster = frames_dir.parent / "poster.png"
    source = poster if poster.exists() else sorted(frames_dir.glob("frame_*.png"))[-1]
    still = out / f"{name}-still.png"
    shutil.copyfile(source, still)
    paths["still"] = still
    return paths


def sha256(path: Path) -> str:
    """SHA-256 hex of a file."""
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def manifest_entries(spec: dict[str, Any], paths: dict[str, Path], clip_yaml: Path,
                     viking: dict[str, str]) -> dict[str, dict[str, Any]]:
    """Entries in the shape of media/manifest.json, keyed ``viking-clips/<file>``."""
    alt = spec.get("alt", spec.get("title", spec["name"]))
    kinds = {"webm": " (VP9 WebM)", "mp4": " (H.264 MP4)", "still": " Last frame of the clip.",
             "vtt": " Captions in WebVTT."}
    return {
        f"viking-clips/{p.name}": {
            "script": SCRIPT_REL,
            "inputs": [{"path": str(clip_yaml), "sha256": sha256(clip_yaml)}, viking],
            "output_sha256": sha256(p),
            "data": DATA,
            "alt": "Movie with captions: " + alt + kinds[kind] if kind in ("webm", "mp4") else alt + kinds[kind],
            "release_tag": None,
        }
        for kind, p in paths.items()
    }


def record_clip(clip_yaml: Path, exe: Path, out_root: Path, work_root: Path, ffmpeg: str,
                viking: dict[str, str]) -> dict[str, dict[str, Any]]:
    """Convert, record, encode one clip; return its manifest entries. The frames stay in the work folder to check."""
    spec = load_spec(clip_yaml)
    name = spec["name"]
    work = work_root / name
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    clip_json = work / f"{name}.json"
    clip_json.write_text(json.dumps(to_viking_json(spec), indent=2), encoding="utf-8")
    timeout = TIMEOUT_BASE_SECONDS + TIMEOUT_PER_FRAME_SECONDS * frames_rendered(spec)
    run_viking(exe, clip_json, work, timeout)
    steps = json.loads((work / "steps.json").read_text(encoding="utf-8"))
    frames_dir = work / "frames"
    frame_count = len(list(frames_dir.glob("frame_*.png")))
    out_root.mkdir(parents=True, exist_ok=True)
    paths = encode(ffmpeg, frames_dir, int(spec["fps"]), out_root, name)
    vtt = out_root / f"{name}.vtt"
    vtt.write_text(build_vtt(steps, int(spec["fps"]), frame_count), encoding="utf-8", newline="\n")
    paths["vtt"] = vtt
    return manifest_entries(spec, paths, clip_yaml, viking)


def main() -> None:
    """CLI entry point."""
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("clips", nargs="*", help="clip names (default: all in clips/)")
    p.add_argument("--out", type=Path, default=DEFAULT_OUT)
    p.add_argument("--work", type=Path, default=Path(os.environ.get("TEMP", ".")) / "viking-clips-work")
    p.add_argument("--viking", type=Path, default=None, help="Viking.exe (default: $VIKING_EXE, then Viking Test, then Viking, "
                   "installed builds only from 1.2.157)")
    p.add_argument("--viking-commit", default="", help="Viking source commit to record when the build's ProductVersion "
                   "lacks one (builds before Viking-Net4.8 2f5e98b8)")
    p.add_argument("--allow-dirty", action="store_true", help="record with a build stamped '.dirty' (uncommitted "
                   "changes); never for published clips")
    p.add_argument("--manifest-snippet", type=Path, default=None, help="also write the entries to this JSON file")
    args = p.parse_args()

    yamls = sorted(CLIPS_DIR.glob("*.yaml"))
    if args.clips:
        yamls = [y for y in yamls if y.stem in args.clips]
        missing = set(args.clips) - {y.stem for y in yamls}
        if missing:
            raise SystemExit(f"no such clip: {', '.join(sorted(missing))}")
    exe = choose_viking_exe(args.viking)
    numbers, product = file_version(exe)
    stamp = product.partition("+")[2]
    if stamp.endswith(".dirty") and not args.allow_dirty:
        raise SystemExit(f"{exe} was built from a checkout with uncommitted changes ({product}); published clips must "
                         "come from a committed build. Rebuild from a clean checkout, or pass --allow-dirty for a test.")
    commit = args.viking_commit[:8] or stamp[:8]
    viking = {"path": str(exe), "version": version_text(numbers), "commit": commit}
    print(f"Viking {viking['version']} ({commit or 'commit unknown'}) at {exe}", file=sys.stderr)
    ffmpeg = find_ffmpeg()
    entries: dict[str, dict[str, Any]] = {}
    for y in yamls:
        print(f"recording {y.stem} ...", file=sys.stderr)
        entries.update(record_clip(y, exe, args.out, args.work, ffmpeg, viking))
    text = json.dumps(entries, indent=2)
    if args.manifest_snippet:
        args.manifest_snippet.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
