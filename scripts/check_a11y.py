"""WCAG 2 AA check of the built site (_build/html) with pa11y-ci.

Serves the build locally, checks every page. Pages under reference/viking/ are legacy pulled pages: their problems
are counted and reported but do not fail the run. Any problem on another page fails it (exit 1).

Usage: python scripts/check_a11y.py [html_dir]      (needs Node; runs `npx pa11y-ci`)
Set PA11Y_CHROME to a Chrome/Edge executable to use it instead of Puppeteer's own download.
"""

import functools
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

LEGACY = "reference/viking/"


def serve(root: Path):
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        """Serves the built site without writing a log line per request to stderr."""

        def log_message(self, format, *args):
            pass

    handler = functools.partial(QuietHandler, directory=str(root))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


PA11Y_PAGE_TIMEOUT_MS = 60000  # milliseconds per page: limit protecting the run from a hung browser (provisional)
ERROR_TAIL_CHARS = 2000  # characters of pa11y output echoed on failure


def run_pa11y(urls: list[str], workdir: Path, name: str) -> dict:
    launch = {"args": ["--no-sandbox", "--disable-setuid-sandbox"]}
    if os.environ.get("PA11Y_CHROME"):
        launch["executablePath"] = os.environ["PA11Y_CHROME"]
    config = {"defaults": {"standard": "WCAG2AA", "timeout": PA11Y_PAGE_TIMEOUT_MS, "chromeLaunchConfig": launch}, "urls": urls}
    cfg = workdir / f"{name}.json"
    cfg.write_text(json.dumps(config), encoding="utf-8")
    proc = subprocess.run(
        ["npx", "--yes", "pa11y-ci", "--config", str(cfg), "--json"],
        capture_output=True, text=True, shell=(os.name == "nt"),
    )
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        sys.stderr.write(proc.stdout[-ERROR_TAIL_CHARS:] + proc.stderr[-ERROR_TAIL_CHARS:])
        raise SystemExit("pa11y-ci produced no JSON result")


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "_build/html").resolve()
    pages = sorted(p.relative_to(root).as_posix() for p in root.rglob("*.html"))
    server = serve(root)
    base = f"http://127.0.0.1:{server.server_port}/"
    umbrella = [p for p in pages if not p.startswith(LEGACY)]
    legacy = [p for p in pages if p.startswith(LEGACY)]
    failed = False
    with tempfile.TemporaryDirectory() as tmp:
        for name, group, strict in (("umbrella", umbrella, True), ("legacy", legacy, False)):
            result = run_pa11y([base + p for p in group], Path(tmp), name)
            total = 0
            for url, issues in result["results"].items():
                issues = [i for i in issues if i.get("type") == "error"] if isinstance(issues, list) else []
                total += len(issues)
                for i in issues:
                    print(f"{url.removeprefix(base)}: {i['code']}\n    {i['message']}\n    {i['selector']}")
            print(f"[{name}] {len(group)} pages, {total} errors" + ("" if strict else " (reported, not failing)"))
            failed |= strict and total > 0
    server.shutdown()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
