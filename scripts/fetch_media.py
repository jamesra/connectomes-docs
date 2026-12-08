"""Download the site's generated media from GitHub Release assets into ``source/_static/figures``.

Media binaries are not kept in git. ``media/manifest.json`` lists every file with the release that holds it
(``release_tag``), its asset name (``asset``, default the file's base name) and its SHA-256. The build runs this
script first; a missing asset or a hash mismatch fails the build.

Usage: ``python scripts/fetch_media.py [--repo jamesra/connectomes-docs]``
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT: Path = Path(__file__).resolve().parent.parent
MANIFEST: Path = ROOT / "media" / "manifest.json"
DEST: Path = ROOT / "source" / "_static" / "figures"


def sha256(path: Path) -> str:
    """Return the hex SHA-256 of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch(repo: str) -> int:
    """Download every manifest file whose local copy is missing or stale; return the number of failures."""
    files: dict[str, dict[str, object]] = json.loads(MANIFEST.read_text(encoding="utf-8"))["files"]
    failures = 0
    for name, entry in files.items():
        target = DEST / name
        want = str(entry["output_sha256"])
        if target.exists() and sha256(target) == want:
            continue
        tag = entry.get("release_tag")
        if not tag:
            print(f"fetch_media: {name} has no release_tag", file=sys.stderr)
            failures += 1
            continue
        asset = str(entry.get("asset") or Path(name).name)
        url = f"https://github.com/{repo}/releases/download/{tag}/{asset}"
        target.parent.mkdir(parents=True, exist_ok=True)
        error: Exception | None = None
        for attempt in range(3):  # GitHub's download host answers a 5xx now and then
            try:
                with urllib.request.urlopen(url, timeout=60) as response:
                    target.write_bytes(response.read())
                error = None
                break
            except urllib.error.HTTPError as e:
                error = e
                if e.code < 500:
                    break
            except (urllib.error.URLError, TimeoutError) as e:
                error = e
            time.sleep(5 * (attempt + 1))
        if error is not None:
            print(f"fetch_media: {name} from {url} failed: {error}", file=sys.stderr)
            failures += 1
            continue
        if sha256(target) != want:
            print(f"fetch_media: {name} from {url} does not match its manifest hash", file=sys.stderr)
            failures += 1
    return failures


def main() -> None:
    """Parse arguments and fetch."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", default="jamesra/connectomes-docs")
    sys.exit(1 if fetch(parser.parse_args().repo) else 0)


if __name__ == "__main__":
    main()
