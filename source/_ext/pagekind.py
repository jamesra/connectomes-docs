"""Require every page to declare its Diataxis kind, so pages never mix tutorial, how-to, reference and explanation."""

from html.parser import HTMLParser

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.util import logging

logger = logging.getLogger(__name__)

PAGE_KINDS: frozenset[str] = frozenset({"tutorial", "how-to", "reference", "explanation", "landing"})
LONG_ALT_CHARS: int = 600  # characters; info-level hint only, chosen by eye
FRONT_MATTER_LINES: int = 20  # page-kind must sit in the first lines of a page


def is_exempt(app: Sphinx, docname: str) -> bool:
    """True for pages under a ``pagekind_exempt`` prefix (pages pulled from another repo, checked there over time)."""
    return docname == "404" or docname.startswith(tuple(app.config.pagekind_exempt))


def check_page_kind(app: Sphinx, docname: str, source: list[str]) -> None:
    """Warn (an error under -W) when a page lacks a valid ``page-kind`` in its front matter or field list."""
    if is_exempt(app, docname):
        return
    kind: str | None = None
    for line in source[0].splitlines()[:FRONT_MATTER_LINES]:
        stripped = line.strip()
        for prefix in ("page-kind:", ":page-kind:"):
            if stripped.startswith(prefix):
                kind = stripped[len(prefix):].strip()
    if kind not in PAGE_KINDS:
        logger.warning(
            "page-kind missing or not one of %s (found %r)", ", ".join(sorted(PAGE_KINDS)), kind,
            location=docname,
        )


class MediaAccessibilityParser(HTMLParser):
    """Collect accessibility problems in a raw HTML fragment as ``(line, message)`` pairs, line counted from 1."""

    def __init__(self) -> None:
        super().__init__()
        self.problems: list[tuple[int, str]] = []
        self._video: tuple[int, dict[str, str | None], bool] | None = None  # line, attributes, has captions track

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Check ``<img>`` on sight; remember ``<video>`` until its end tag so its ``<track>`` children are seen."""
        attributes = dict(attrs)
        line = self.getpos()[0]
        if tag == "img" and not (attributes.get("alt") or "").strip():
            self.problems.append((line, "<img> has no alt text (empty or missing alt)"))
        elif tag == "video":
            self._video = (line, attributes, False)
        elif tag == "track" and self._video is not None and (attributes.get("kind") or "").lower() == "captions":
            self._video = (self._video[0], self._video[1], True)

    def handle_endtag(self, tag: str) -> None:
        """Report what the closing ``</video>`` shows the element lacked."""
        if tag != "video" or self._video is None:
            return
        line, attributes, has_captions = self._video
        self._video = None
        if not (attributes.get("poster") or "").strip():
            self.problems.append((line, "<video> has no poster attribute"))
        if not ((attributes.get("aria-label") or "").strip() or (attributes.get("aria-labelledby") or "").strip()):
            self.problems.append((line, "<video> has no aria-label or aria-labelledby"))
        if not has_captions:
            self.problems.append((line, '<video> has no <track kind="captions"> child'))

    def close(self) -> None:
        """Finish parsing; a ``<video>`` never closed is reported as lacking its checks."""
        super().close()
        if self._video is not None:
            self.handle_endtag("video")


def raw_html_problems(html: str) -> list[tuple[int, str]]:
    """Return ``(line, message)`` for each accessibility problem in the HTML fragment, line counted from 1."""
    parser = MediaAccessibilityParser()
    parser.feed(html)
    parser.close()
    return parser.problems


def check_alt_text(app: Sphinx, doctree: nodes.document) -> None:
    """Warn (an error under -W) when an image has no alt text, or raw HTML has an unlabelled img or video.

    Raw HTML is checked for ``<img>`` without non-empty ``alt``, and ``<video>`` without ``poster``,
    ``aria-label``/``aria-labelledby`` or a ``<track kind="captions">`` child. Code examples are literal blocks,
    not ``nodes.raw``, so they are not checked. Alt text over ``LONG_ALT_CHARS`` is logged at info level only.
    """
    if is_exempt(app, app.env.docname):
        return
    for image in doctree.findall(nodes.image):
        alt = image.get("alt", "").strip()
        if not alt:
            logger.warning("image %r has no alt text", image.get("uri"), location=image)
        elif len(alt) > LONG_ALT_CHARS:
            logger.info("image %r alt text is %d characters (over %d)", image.get("uri"), len(alt), LONG_ALT_CHARS,
                        location=image)
    for raw in doctree.findall(nodes.raw):
        if "html" not in raw.get("format", "").split():
            continue
        first_line = raw.line or 1  # the first line of the block's content on the page
        for line, message in raw_html_problems(raw.astext()):
            logger.warning("raw HTML: %s", message, location=(app.env.docname, first_line + line - 1))


def setup(app: Sphinx) -> dict[str, object]:
    """Register the check on every page source as it is read."""
    app.add_config_value("pagekind_exempt", [], "env", types=[list])
    app.connect("source-read", check_page_kind)
    app.connect("doctree-read", check_alt_text)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
