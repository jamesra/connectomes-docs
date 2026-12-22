"""Turn a check_examples.py log into one GitHub issue labelled "examples".

A FAIL opens the issue, or replaces its text if it is already open. When the run has no FAIL, an open issue is closed
with a comment. WARN lines (RC1 did not answer) are counted but open nothing.

Usage: python scripts/examples_issue.py examples.log      (needs `gh`, GH_TOKEN; RUN_URL optional)
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

LABEL = "examples"
CELL_MAX_CHARS = 300  # characters of one failure message in the issue table (readability, chosen by eye)
TITLE = "Examples on the documentation site that fail"
MARK = re.compile(r"^  (ok|FAIL|WARN|held|--) ")


def gh(*args: str) -> str:
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def failures(log: list[str]) -> list[tuple[str, str]]:
    """Each FAIL as (its first line, the last line of the error under it)."""
    out = []
    for i, line in enumerate(log):
        if not line.startswith("  FAIL "):
            continue
        detail = ""
        for nxt in log[i + 1:]:
            if MARK.match(nxt) or nxt.startswith("checked:") or re.match(r"^\(\w\) ", nxt):
                break
            if nxt.strip():
                detail = nxt.strip()
        out.append((line[len("  FAIL "):].strip(), detail))
    return out


def main() -> int:
    log = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace").splitlines()
    bad = failures(log)
    warns = sum(1 for line in log if line.startswith("  WARN "))
    print(f"examples: {len(bad)} failures, {warns} warnings (RC1 did not answer)")

    gh("label", "create", LABEL, "--force", "--color", "B60205", "--description", "Daily examples run results")
    found = json.loads(gh("issue", "list", "--label", LABEL, "--state", "open", "--json", "number", "--limit", "1"))
    number = str(found[0]["number"]) if found else None
    run = os.environ.get("RUN_URL", "")

    if not bad:
        if number:
            gh("issue", "close", number, "--comment", f"Every example runs again ({run}).")
            print(f"closed issue #{number}")
        return 0

    lines = [f"The daily examples run ({run}) found {len(bad)} failing examples ({warns} more were not checked because "
             "RC1 did not answer). How to fix each: source/how-to/read-and-fix-a-check-examples-failure.md.", "",
             "| Where | Last error line |", "|---|---|"]
    for where, detail in bad:
        cell = lambda s: s.replace("|", "\\|")[:CELL_MAX_CHARS]
        lines.append(f"| `{cell(where)}` | {cell(detail)} |")
    body = "\n".join(lines)
    if number:
        gh("issue", "edit", number, "--body", body)
        print(f"updated issue #{number}")
    else:
        print(gh("issue", "create", "--title", TITLE, "--label", LABEL, "--body", body).strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
