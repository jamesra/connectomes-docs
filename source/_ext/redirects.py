"""Write a small redirect page at the old address of every merged or renamed page listed in redirects.txt."""

import html
from pathlib import Path

from sphinx.application import Sphinx
from sphinx.util import logging

LOGGER = logging.getLogger(__name__)
LIST_FILE: str = "redirects.txt"

PAGE: str = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>This page has moved</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{target}">
<meta http-equiv="refresh" content="0; url={target}">
</head>
<body>
<p>This page has moved to <a href="{target}">{target}</a>.</p>
</body>
</html>
"""


def read_list(path: Path) -> list[tuple[str, str]]:
    """Return (old page, new page) pairs from `old -> new` lines; blank lines and # comments are skipped."""
    pairs: list[tuple[str, str]] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        text = line.split("#", 1)[0].strip()
        if not text:
            continue
        old, arrow, new = (part.strip() for part in text.partition("->"))
        if not arrow or not old or not new:
            raise ValueError(f"{path}:{number}: expected `old/page -> new/page`")
        pairs.append((old, new))
    return pairs


def relative_link(old: str, new: str) -> str:
    """Link from the old page's folder to the new page's .html."""
    depth = old.count("/")
    return "../" * depth + new + ".html"


def write_pages(app: Sphinx, exception: Exception | None) -> None:
    """Check every pair against the built pages, then write the redirect pages."""
    if exception is not None or app.builder.name != "html":
        return
    list_path = Path(app.srcdir) / LIST_FILE
    if not list_path.exists():
        return
    for old, new in read_list(list_path):
        if new not in app.env.found_docs:
            LOGGER.warning("redirects.txt: target page %s does not exist (for %s)", new, old)
            continue
        if old in app.env.found_docs:
            LOGGER.warning("redirects.txt: %s still exists, so it cannot be a redirect", old)
            continue
        out = Path(app.outdir) / (old + ".html")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(PAGE.format(target=html.escape(relative_link(old, new))), encoding="utf-8")


def setup(app: Sphinx) -> dict[str, object]:
    app.connect("build-finished", write_pages)
    return {"version": "1.0", "parallel_read_safe": True, "parallel_write_safe": True}
