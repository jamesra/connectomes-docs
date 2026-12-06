"""List the error and warning strings the WCF Viking client can show to a user.

Scans ``Clients/**/*.cs`` of the Viking-Net4.8 checkout for string literals passed to the calls that put text in
front of the user, and prints one row per call: ``file:line``, the call, and the text (the literals of the call,
joined; ``{...}`` marks a value Viking inserts). The reference page ``source/reference/viking-error-messages.md``
is written from this list plus the code around each line, so rerun it when the client changes and compare.

Calls scanned (see ``CALLS``): ``MessageBox.Show``, ``ErrorDialog.Show``, ``ShowTransientStatus``,
``SetViewModelStatusMessage``, ``SetStatus``, ``LogAndShowOnce`` and ``StatusMessage =``.
Skipped: ``obj``/``bin`` folders, test projects, commented lines and code inside ``#if DEBUG`` blocks.
A MessageBox call lists its message first and its title second.

Usage::

    python viking_error_strings.py [--root D:/src/git/Viking-Net4.8/Clients] [--filter TEXT]
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

DEFAULT_ROOT = Path("D:/src/git/Viking-Net4.8/Clients")

CALLS: tuple[str, ...] = (
    r"MessageBox\.Show",
    r"ErrorDialog\.Show",
    r"ShowTransientStatus",
    r"SetViewModelStatusMessage",
    r"SetStatus",
    r"LogAndShowOnce",
)
CALL_RE = re.compile(r"(?P<call>" + "|".join(CALLS) + r")\s*\(")
ASSIGN_RE = re.compile(r"(?P<call>\bStatusMessage)\s*=(?!=)")
# A C# string literal: regular, interpolated ($"...") or verbatim (@"..."); good enough for message text.
STRING_RE = re.compile(r'\$?@?"(?:[^"\x5c\r\n]|\x5c.)*"')
SKIP_DIRS = {"obj", "bin"}
MAX_CALL_CHARS = 3000


@dataclass(frozen=True)
class Hit:
    """One user-visible string: where it is, which call shows it, and the text."""

    path: Path
    line: int
    call: str
    text: str


def _debug_lines(lines: list[str]) -> set[int]:
    """Return 0-based indexes of lines inside ``#if DEBUG`` (up to its ``#else``)."""
    inside: set[int] = set()
    stack: list[bool] = []
    for i, raw in enumerate(lines):
        s = raw.strip()
        if s.startswith("#if"):
            stack.append(s.replace(" ", "") == "#ifDEBUG")
        elif s.startswith("#else") and stack:
            stack[-1] = False
        elif s.startswith("#endif") and stack:
            stack.pop()
        if any(stack):
            inside.add(i)
    return inside


def _statement(src: str, start: int, is_call: bool) -> str:
    """Return the source from ``start`` to the end of the call (balanced parentheses) or statement (``;``)."""
    depth = 0
    in_str = False
    i = start
    while i < len(src) and i - start < MAX_CALL_CHARS:
        c = src[i]
        if in_str:
            if c == "\\":
                i += 1
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if is_call and depth <= 0:
                break
        elif c == ";" and depth <= 0:
            break
        i += 1
    return src[start : i + 1]


def _join_literals(text: str) -> str:
    """Join the string literals of a statement into the message text."""
    parts = []
    for lit in STRING_RE.findall(text):
        body = re.sub(r'^\$?@?"', "", lit)[:-1]
        parts.append(body.replace("\n", " / ").replace('\\"', '"'))
    return " | ".join(p for p in parts if p)


def scan_file(path: Path, root: Path) -> Iterator[Hit]:
    """Yield the hits in one file."""
    try:
        src = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:  # a file the checkout does not let us read
        return
    lines = src.splitlines()
    skip = _debug_lines(lines)
    for rx, is_call in ((CALL_RE, True), (ASSIGN_RE, False)):
        for m in rx.finditer(src):
            line = src.count("\n", 0, m.start())
            if line in skip or lines[line].lstrip().startswith("//"):
                continue
            begin = m.end() - 1 if is_call else m.end()
            text = _join_literals(_statement(src, begin, is_call))
            if text:
                yield Hit(path.relative_to(root), line + 1, m.group("call"), text)


def scan(root: Path) -> list[Hit]:
    """Scan every non-test ``.cs`` file under ``root``, in path order."""
    hits: list[Hit] = []
    for path in sorted(root.rglob("*.cs")):
        rel = path.relative_to(root).parts
        if set(rel) & SKIP_DIRS or any("Test" in p for p in rel[:-1]):
            continue
        hits.extend(scan_file(path, root))
    return hits


def main(argv: list[str] | None = None) -> int:
    """Print the table to stdout and the count to stderr; return 0."""
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="Clients folder of the Viking-Net4.8 checkout")
    ap.add_argument("--filter", default="", help="only rows whose text contains this (case-insensitive)")
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    rows = [h for h in scan(args.root) if args.filter.lower() in h.text.lower()]
    print("| file:line | call | text |\n|---|---|---|")
    for h in rows:
        text = h.text.replace("|", "/")
        print(f"| {h.path.as_posix()}:{h.line} | {h.call} | {text} |")
    print(f"{len(rows)} strings", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
