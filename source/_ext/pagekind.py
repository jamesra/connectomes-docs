"""Require every page to declare its Diataxis kind, so pages never mix tutorial, how-to, reference and explanation."""

from sphinx.application import Sphinx
from sphinx.util import logging

logger = logging.getLogger(__name__)

PAGE_KINDS: frozenset[str] = frozenset({"tutorial", "how-to", "reference", "explanation", "landing"})


def check_page_kind(app: Sphinx, docname: str, source: list[str]) -> None:
    """Warn (an error under -W) when a page lacks a valid ``page-kind`` in its front matter or field list."""
    if docname == "404":
        return
    kind: str | None = None
    for line in source[0].splitlines()[:20]:
        stripped = line.strip()
        for prefix in ("page-kind:", ":page-kind:"):
            if stripped.startswith(prefix):
                kind = stripped[len(prefix):].strip()
    if kind not in PAGE_KINDS:
        logger.warning(
            "page-kind missing or not one of %s (found %r)", ", ".join(sorted(PAGE_KINDS)), kind,
            location=docname,
        )


def setup(app: Sphinx) -> dict[str, object]:
    """Register the check on every page source as it is read."""
    app.connect("source-read", check_page_kind)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
