"""Require every page to declare its Diataxis kind, so pages never mix tutorial, how-to, reference and explanation."""

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.util import logging

logger = logging.getLogger(__name__)

PAGE_KINDS: frozenset[str] = frozenset({"tutorial", "how-to", "reference", "explanation", "landing"})


def is_exempt(app: Sphinx, docname: str) -> bool:
    """True for pages under a ``pagekind_exempt`` prefix (pages pulled from another repo, checked there over time)."""
    return docname == "404" or docname.startswith(tuple(app.config.pagekind_exempt))


def check_page_kind(app: Sphinx, docname: str, source: list[str]) -> None:
    """Warn (an error under -W) when a page lacks a valid ``page-kind`` in its front matter or field list."""
    if is_exempt(app, docname):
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


def check_alt_text(app: Sphinx, doctree: nodes.document) -> None:
    """Warn (an error under -W) when an image or figure has no alt text."""
    if is_exempt(app, app.env.docname):
        return
    for image in doctree.findall(nodes.image):
        if not image.get("alt", "").strip():
            logger.warning("image %r has no alt text", image.get("uri"), location=image)


def setup(app: Sphinx) -> dict[str, object]:
    """Register the check on every page source as it is read."""
    app.add_config_value("pagekind_exempt", [], "env", types=[list])
    app.connect("source-read", check_page_kind)
    app.connect("doctree-read", check_alt_text)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
