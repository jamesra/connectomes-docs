"""Show "Checked against Viking <v>, Nornir <v> on <date>" under a page's title when its front matter has ``checked:``."""

import json

from docutils import nodes
from sphinx.application import Sphinx


def add_stamp(app: Sphinx, doctree: nodes.document) -> None:
    """Insert a stamp paragraph after the page's first section title."""
    checked = app.env.metadata.get(app.env.docname, {}).get("checked")
    if isinstance(checked, str):  # MyST stores front matter values as JSON text
        try:
            checked = json.loads(checked)
        except ValueError:
            return
    if not isinstance(checked, dict):
        return
    parts = [f"{name} {checked[key]}" for key, name in (("viking", "Viking"), ("nornir", "Nornir")) if checked.get(key)]
    if not parts and not checked.get("date"):
        return
    text = "Checked against " + ", ".join(parts) if parts else "Checked"
    if checked.get("date"):
        text += f" on {checked['date']}"
    section = next(iter(doctree.findall(nodes.section)), None)
    if section is None:
        return
    para = nodes.paragraph("", text, classes=["checked-stamp"])
    index = 1 if section.children and isinstance(section.children[0], nodes.title) else 0
    section.insert(index, para)


def setup(app: Sphinx) -> dict[str, object]:
    """Register the stamp on every page read."""
    app.connect("doctree-read", add_stamp)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
