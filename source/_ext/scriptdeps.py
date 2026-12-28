"""Offer, on every page that offers a script, the other files the script imports.

Pages link the scripts a reader runs. This adds one line after the first of them with downloads for the modules they
import (``scripts/script_deps.py``). After the build it reads each written page back and warns, which fails the
``-W`` build, when a script linked there imports a file the page does not link.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from docutils import nodes
from sphinx import addnodes
from sphinx.application import Sphinx
from sphinx.util import logging

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from script_deps import SCRIPTS, missing  # noqa: E402

LOGGER = logging.getLogger(__name__)
LINKED = re.compile(r'href="[^"]*_downloads/[^"]*/([\w.-]+\.py)"')
# Before Sphinx collects download links (its collector runs at the default priority, 500).
BEFORE_DOWNLOAD_COLLECTOR = 400


def script_of(app: Sphinx, node: nodes.Node) -> str | None:
    """The ``media/scripts`` file a download link or an included code block shows, else None."""
    if isinstance(node, addnodes.download_reference):
        path = Path(app.env.relfn2path(node.get("reftarget", ""), app.env.docname)[1])
    elif isinstance(node, nodes.literal_block) and node.get("source"):
        path = Path(node["source"])
    else:
        return None
    path = path.resolve()
    return path.name if path.suffix == ".py" and path.parent == SCRIPTS else None


def add_links(app: Sphinx, doctree: nodes.document) -> None:
    shown = [(node, name) for node in doctree.findall() if (name := script_of(app, node))]
    needed = missing(name for _, name in shown)
    if not needed:
        return
    anchor = shown[0][0]
    while not isinstance(anchor, (nodes.paragraph, nodes.literal_block)):
        anchor = anchor.parent
    line = nodes.paragraph("", "")
    line += nodes.Text("The scripts also import these files, so save them in the same folder: ")
    root = "../" * app.env.docname.count("/")
    for i, name in enumerate(needed):
        if i:
            line += nodes.Text(", ")
        target = f"{root}../media/scripts/{name}"
        link = addnodes.download_reference(
            "", "", refdoc=app.env.docname, reftype="download", refdomain="", reftarget=target, refexplicit=True)
        link += nodes.literal("", name, classes=["xref", "download"])
        line += link
    line += nodes.Text(".")
    anchor.parent.insert(anchor.parent.index(anchor) + 1, line)


def check_pages(app: Sphinx, exception: Exception | None) -> None:
    if exception or app.builder.format != "html":
        return
    for docname in sorted(app.env.found_docs):
        page = Path(app.builder.get_outfilename(docname))
        if not page.is_file():
            continue
        linked = set(LINKED.findall(page.read_text(encoding="utf-8")))
        if lacking := missing(name for name in linked if (SCRIPTS / name).is_file()):
            LOGGER.warning("a script offered here imports %s, which the page does not offer", ", ".join(lacking),
                           location=docname)


def setup(app: Sphinx) -> dict[str, object]:
    app.connect("doctree-read", add_links, priority=BEFORE_DOWNLOAD_COLLECTOR)
    app.connect("build-finished", check_pages)
    return {"version": "1.0", "parallel_read_safe": True, "parallel_write_safe": True}
