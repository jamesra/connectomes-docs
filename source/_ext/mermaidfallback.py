"""Show a diagram's text description when JavaScript is off.

sphinxcontrib-mermaid writes each diagram as ``<pre class="mermaid">`` holding the Mermaid source and draws it with
JavaScript. Without JavaScript a reader would see the raw source. Every diagram on this site has an ``accTitle`` and an
``accDescr`` line; this extension puts them after the diagram in a ``<noscript>`` block, and hides the raw source
(with a ``<noscript>`` style in the page head) on pages that have a diagram. With JavaScript on nothing changes.
"""

from __future__ import annotations

import html
import re

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.util import logging
from sphinxcontrib.mermaid import mermaid

logger = logging.getLogger(__name__)

#: ``accTitle: text`` on one line.
_TITLE = re.compile(r"^\s*accTitle\s*:\s*(.+?)\s*$", re.MULTILINE)
#: ``accDescr: text`` on one line, or ``accDescr { ... }`` over several lines.
_DESCR_LINE = re.compile(r"^\s*accDescr\s*:\s*(.+?)\s*$", re.MULTILINE)
_DESCR_BLOCK = re.compile(r"^\s*accDescr\s*\{(.*?)\}", re.MULTILINE | re.DOTALL)

#: Hide every diagram's raw source when JavaScript is off; the fallback text follows each diagram instead.
HEAD_STYLE = (
    "<noscript><style>pre.mermaid{display:none}"
    ".mermaid-fallback{border-left:.25rem solid var(--color-background-border);padding:.25rem 1rem}"
    "</style></noscript>"
)


def accessibility_text(code: str) -> tuple[str, str]:
    """Return the ``(accTitle, accDescr)`` text of Mermaid source; an empty string for one that is missing."""
    title = _TITLE.search(code)
    block = _DESCR_BLOCK.search(code)
    line = _DESCR_LINE.search(code)
    descr = " ".join(block.group(1).split()) if block else (line.group(1) if line else "")
    return (title.group(1) if title else ""), descr


def add_fallback(app: Sphinx, doctree: nodes.document, docname: str) -> None:
    """Insert the no-JavaScript text block after each diagram of an HTML page."""
    if app.builder.format != "html":
        return
    for node in list(doctree.findall(mermaid)):
        title, descr = accessibility_text(node.get("code", ""))
        if not title and not descr:
            logger.warning("diagram has no accTitle or accDescr, so it has no text without JavaScript",
                           location=node)
            continue
        label = f"<strong>Diagram: {html.escape(title)}.</strong> " if title else "<strong>Diagram.</strong> "
        text = f'<noscript><p class="mermaid-fallback">{label}{html.escape(descr)}</p></noscript>'
        node.parent.insert(node.parent.index(node) + 1, nodes.raw("", text, format="html"))


def hide_source(app: Sphinx, pagename: str, templatename: str, context: dict[str, object], doctree: nodes.document | None) -> None:
    """Add the head style to pages that have a diagram."""
    if doctree is not None and doctree.next_node(mermaid) is not None:
        context["metatags"] = str(context.get("metatags", "")) + HEAD_STYLE


def setup(app: Sphinx) -> dict[str, object]:
    """Register the two hooks."""
    app.connect("doctree-resolved", add_fallback)
    app.connect("html-page-context", hide_source)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
