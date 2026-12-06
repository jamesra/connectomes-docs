"""Record scripted Viking documentation clips with Viking's headless ``--record`` mode.

For each clip in ``clips/*.yaml`` this converts the YAML to the JSON Viking reads (see ``SPEC.md``), runs
``Viking.exe --demo --record <clip.json> --out <dir>``, waits for it to exit, then encodes the PNG frames it wrote
into WebM (VP9), MP4 (H.264), a poster still and WebVTT captions, and prints entries for ``media/manifest.json``.

Run with the Nornir venv (it has PyYAML and imageio-ffmpeg; ffmpeg on PATH is used first)::

    D:\\src\\git\\nornir\\venv\\pyre314\\Scripts\\python.exe media\\scripts\\viking_clips\\runner.py [clip names]

Environment: ``VIKING_EXE`` overrides the Viking path (default: the Velopack install in %LOCALAPPDATA%\\Viking).
Output: ``D:\\Docker\\Data\\connectomes-docs\\media\\viking-clips\\`` unless ``--out`` is given.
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
OPS = {"open", "section", "pan", "zoom", "hold", "caption"}
TIMEOUT_SECONDS = 900


def default_viking_exe() -> Path:
    """Viking.exe from ``VIKING_EXE``, else the per-user Velopack install (``current\\Viking.exe``)."""
    env = os.environ.get("VIKING_EXE")
    if env:
        return Path(env)
    local = Path(os.environ.get("LOCALAPPDATA", ""))
    return local / "Viking" / "current" / "Viking.exe"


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
    for i, step in enumerate(spec["steps"]):
        if step.get("op") not in OPS:
            raise SystemExit(f"{path.name}: step {i} has unknown op {step.get('op')!r}")
    return spec


def to_viking_json(spec: dict[str, Any]) -> dict[str, Any]:
    """The subset of the spec Viking reads (docs-only keys such as title and alt are dropped)."""
    return {k: spec[k] for k in ("name", "volume", "fps", "width", "height", "steps")}


def run_viking(exe: Path, clip_json: Path, out_dir: Path) -> None:
    """Run Viking in record mode; fail clearly if Viking is missing or too old to know ``--record``."""
    if not exe.is_file():
        raise SystemExit(f"Viking not found at {exe}. Install Viking or set VIKING_EXE.")
    cmd = [str(exe), "--demo", "--record", str(clip_json), "--out", str(out_dir)]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired as exc:
        raise SystemExit(f"Viking did not exit within {TIMEOUT_SECONDS} s for {clip_json.name}") from exc
    err = (proc.stderr or "") + (proc.stdout or "")
    if "unknown option" in err.lower() and "record" in err.lower():
        raise SystemExit(f"{exe} does not support --record yet (needs the Viking build with record mode).")
    if proc.returncode != 0:
        raise SystemExit(f"Viking exited {proc.returncode} for {clip_json.name}:\n{err.strip()[-2000:]}")
    if not (out_dir / "steps.json").is_file() or not (out_dir / "frames" / "frame_000001.png").is_file():
        raise SystemExit(f"Viking exited 0 but wrote no frames or steps.json in {out_dir}. "
                         "Old Viking builds ignore unknown options: check the build has --record.")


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
    """Encode frames to WebM, MP4 and a poster PNG (the last frame); return the paths."""
    pattern = str(frames_dir / "frame_%06d.png")
    base = [ffmpeg, "-y", "-loglevel", "error", "-framerate", str(fps), "-i", pattern]
    jobs = {
        "webm": [*base, "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "34", "-row-mt", "1", "-an", "-pix_fmt", "yuv420p"],
        "mp4": [*base, "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-movflags", "+faststart", "-an",
                "-pix_fmt", "yuv420p"],
    }
    paths: dict[str, Path] = {}
    for ext, cmd in jobs.items():
        path = out / f"{name}.{ext}"
        if subprocess.run([*cmd, str(path)]).returncode != 0:
            raise SystemExit(f"ffmpeg failed for {path}")
        paths[ext] = path
    last = sorted(frames_dir.glob("frame_*.png"))[-1]
    still = out / f"{name}-still.png"
    shutil.copyfile(last, still)
    paths["still"] = still
    return paths


def sha256(path: Path) -> str:
    """SHA-256 hex of a file."""
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def manifest_entries(spec: dict[str, Any], paths: dict[str, Path], clip_yaml: Path) -> dict[str, dict[str, Any]]:
    """Entries in the shape of media/manifest.json, keyed ``viking-clips/<file>``."""
    alt = spec.get("alt", spec.get("title", spec["name"]))
    kinds = {"webm": " (VP9 WebM)", "mp4": " (H.264 MP4)", "still": " Last frame of the clip.",
             "vtt": " Captions in WebVTT."}
    return {
        f"viking-clips/{p.name}": {
            "script": SCRIPT_REL,
            "inputs": [{"path": str(clip_yaml), "sha256": sha256(clip_yaml)}],
            "output_sha256": sha256(p),
            "data": DATA,
            "alt": "Movie with captions: " + alt + kinds[kind] if kind in ("webm", "mp4") else alt + kinds[kind],
            "release_tag": None,
        }
        for kind, p in paths.items()
    }


def record_clip(clip_yaml: Path, exe: Path, out_root: Path, work_root: Path, ffmpeg: str) -> dict[str, dict[str, Any]]:
    """Convert, record, encode one clip; return its manifest entries."""
    spec = load_spec(clip_yaml)
    name = spec["name"]
    work = work_root / name
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    clip_json = work / f"{name}.json"
    clip_json.write_text(json.dumps(to_viking_json(spec), indent=2), encoding="utf-8")
    run_viking(exe, clip_json, work)
    steps = json.loads((work / "steps.json").read_text(encoding="utf-8"))
    frames_dir = work / "frames"
    frame_count = len(list(frames_dir.glob("frame_*.png")))
    out_root.mkdir(parents=True, exist_ok=True)
    paths = encode(ffmpeg, frames_dir, int(spec["fps"]), out_root, name)
    vtt = out_root / f"{name}.vtt"
    vtt.write_text(build_vtt(steps, int(spec["fps"]), frame_count), encoding="utf-8", newline="\n")
    paths["vtt"] = vtt
    shutil.rmtree(work)
    return manifest_entries(spec, paths, clip_yaml)


def main() -> None:
    """CLI entry point."""
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("clips", nargs="*", help="clip names (default: all in clips/)")
    p.add_argument("--out", type=Path, default=DEFAULT_OUT)
    p.add_argument("--work", type=Path, default=Path(os.environ.get("TEMP", ".")) / "viking-clips-work")
    p.add_argument("--viking", type=Path, default=None, help="Viking.exe (default: $VIKING_EXE or the install)")
    p.add_argument("--manifest-snippet", type=Path, default=None, help="also write the entries to this JSON file")
    args = p.parse_args()

    yamls = sorted(CLIPS_DIR.glob("*.yaml"))
    if args.clips:
        yamls = [y for y in yamls if y.stem in args.clips]
        missing = set(args.clips) - {y.stem for y in yamls}
        if missing:
            raise SystemExit(f"no such clip: {', '.join(sorted(missing))}")
    exe = args.viking or default_viking_exe()
    ffmpeg = find_ffmpeg()
    entries: dict[str, dict[str, Any]] = {}
    for y in yamls:
        print(f"recording {y.stem} ...", file=sys.stderr)
        entries.update(record_clip(y, exe, args.out, args.work, ffmpeg))
    text = json.dumps(entries, indent=2)
    if args.manifest_snippet:
        args.manifest_snippet.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
