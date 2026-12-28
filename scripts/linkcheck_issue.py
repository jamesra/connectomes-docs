"""Turn a Sphinx linkcheck result into one GitHub issue labelled "linkcheck".

Broken links (and links that timed out) open the issue, or replace its text if it is already open. When every link
works, an open issue is closed with a comment. Redirects are listed in the run's log only; they don't open an issue.

Usage: python scripts/linkcheck_issue.py _build/linkcheck/output.json      (needs `gh`, GH_TOKEN, RUN_URL optional)
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

LABEL = "linkcheck"
TITLE = "Broken links on the documentation site"
REPORTED = ("broken", "timeout")
# Figures are release assets: linkcheck runs without them, the site build fetches each one in this manifest.
MANIFEST = Path(__file__).resolve().parent.parent / "media" / "manifest.json"
FIGURES = "_static/figures/"
INFO_MAX_CHARS = 200  # characters of one linkcheck message in the issue table (readability, chosen by eye)


def gh(*args: str) -> str:
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def fetched_at_build(uri: str, figures: set[str]) -> bool:
    return FIGURES in uri and "://" not in uri and uri.split(FIGURES, 1)[1] in figures


def manifest_files(manifest: object) -> set[str]:
    """Every file path the media manifest names, at any depth."""
    found: set[str] = set()
    if isinstance(manifest, dict):
        for key, value in manifest.items():
            if isinstance(value, dict) and "output_sha256" in value:
                found.add(key)
            else:
                found |= manifest_files(value)
    return found


def main() -> int:
    rows = [json.loads(line) for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if line.strip()]
    figures = manifest_files(json.loads(MANIFEST.read_text(encoding="utf-8")))
    bad = sorted((r for r in rows if r.get("status") in REPORTED and not fetched_at_build(r["uri"], figures)
                  and not str(r.get("info", "")).startswith("429 ")),  # the site asks us to slow down
                 key=lambda r: (r["filename"], r["lineno"]))
    moved = [r for r in rows if r.get("status") == "redirected"]
    print(f"linkcheck: {len(rows)} links, {len(bad)} broken or timed out, {len(moved)} redirected")
    for r in moved:
        print(f"  redirected {r['filename']}:{r['lineno']} {r['uri']} -> {r.get('info', '')}")

    gh("label", "create", LABEL, "--force", "--color", "B60205", "--description", "Weekly linkcheck results")
    found = json.loads(gh("issue", "list", "--label", LABEL, "--state", "open", "--json", "number", "--limit", "1"))
    number = str(found[0]["number"]) if found else None
    run = os.environ.get("RUN_URL", "")

    if not bad:
        if number:
            gh("issue", "close", number, "--comment", f"Every link works again ({run}).")
            print(f"closed issue #{number}")
        return 0

    lines = [f"The weekly linkcheck ({run}) found {len(bad)} links that don't work. "
             "How to fix each kind: source/how-to/fix-a-linkcheck-failure.md.", "",
             "| Page | Line | Status | Link | Detail |", "|---|---|---|---|---|"]
    for r in bad:
        info = str(r.get("info", "")).replace("|", "\\|").replace("\n", " ")[:INFO_MAX_CHARS]
        lines.append(f"| `{r['filename']}` | {r['lineno']} | {r['status']} | {r['uri']} | {info} |")
    body = "\n".join(lines)
    if number:
        gh("issue", "edit", number, "--body", body)
        print(f"updated issue #{number}")
    else:
        print(gh("issue", "create", "--title", TITLE, "--label", LABEL, "--body", body).strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
