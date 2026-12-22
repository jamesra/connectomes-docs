"""Warn (an error under -W) when a page has no row in reference/what-lives-where.md, the source of truth for topics."""

import posixpath
import re
from pathlib import Path

from sphinx.application import Sphinx
from sphinx.util import logging

logger = logging.getLogger(__name__)

WLW_DOC = "reference/what-lives-where"
FRONT_MATTER_CHARS = 600  # characters of a page searched for its page-kind line (same window idea as pagekind.FRONT_MATTER_LINES)
SECTIONS: tuple[str, ...] = ("tutorials", "how-to", "explanation", "reference")
# Pages that never get a row: held pages, and the held tutorial that is kept off the site.
EXCLUDED: frozenset[str] = frozenset({
    "tutorials/build-your-first-volume.md",
    "how-to/back-up-identity-on-a-schedule.md",
    "how-to/copy-backups-off-the-hosts.md",
})
# Pages that are not topics: the glossary, generated pages, and the table itself.
NOT_TOPICS: frozenset[str] = frozenset({"reference/glossary.md", "reference/what-lives-where.md"})
LINK = re.compile(r"\]\(([^)\s#]+\.(?:md|rst))(?:#[^)]*)?\)")


def is_missing(source: Path, page: str) -> bool:
    """True when a linked page is absent; reference/viking/ is generated at build time (pull_reference.py), so skipped."""
    return not page.startswith("reference/viking/") and not (source / page).exists()


def linked_pages(wlw_text: str, source: Path) -> set[str]:
    """Return the source-relative paths (posix) that the table links to; the file sits in ``reference/``."""
    return {
        posixpath.normpath(posixpath.join("reference", target))
        for target in LINK.findall(wlw_text)
        if "://" not in target
    }


def pages_needing_rows(source: Path) -> set[str]:
    """Return source-relative paths of topic pages: not landing pages, generated pages, glossary or held pages."""
    pages: set[str] = set()
    for section in SECTIONS:
        for path in (source / section).rglob("*.md"):
            rel = path.relative_to(source).as_posix()
            if rel.startswith("reference/viking/") or path.name == "index.md":
                continue
            if rel in EXCLUDED or rel in NOT_TOPICS:
                continue
            head = path.read_text(encoding="utf-8", errors="replace")[:FRONT_MATTER_CHARS]
            if re.search(r"^page-kind:\s*landing\s*$", head, re.M):
                continue
            pages.add(rel)
    return pages


def check_rows(app: Sphinx) -> None:
    """Warn for each topic page without a row and each row that links to a missing page."""
    source = Path(app.srcdir)
    wlw = source / (WLW_DOC + ".md")
    if not wlw.exists():
        return
    linked = linked_pages(wlw.read_text(encoding="utf-8"), source)
    for page in sorted(pages_needing_rows(source) - linked):
        logger.warning("page has no row in reference/what-lives-where.md", location=page.removesuffix(".md"))
    for page in sorted(p for p in linked if is_missing(source, p)):
        logger.warning("row links to missing page %s", page, location=WLW_DOC)


def setup(app: Sphinx) -> dict[str, bool]:
    """Register the check to run once the build environment is ready."""
    app.connect("builder-inited", check_rows)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
