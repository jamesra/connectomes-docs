"""Keep authors' HTML comments (notes such as "media wanted") out of the published pages."""

from docutils import nodes


def _strip(app, doctree):
    for node in list(doctree.findall(nodes.raw)):
        text = node.astext().strip()
        if text.startswith("<!--") and text.endswith("-->"):
            node.parent.remove(node)


def setup(app):
    app.connect("doctree-read", _strip)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
