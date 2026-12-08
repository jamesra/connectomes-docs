"""Sort glob-expanded toctree entries of the section index pages by page title instead of file name."""

import re

from docutils import nodes
from sphinx import addnodes
from sphinx.application import Sphinx
from sphinx.environment import BuildEnvironment
from sphinx.transforms.post_transforms import SphinxPostTransform
from sphinx.util.matching import patmatch

SORTED_INDEXES: frozenset[str] = frozenset({"how-to/index", "explanation/index", "reference/index", "tutorials/index"})
GLOB_CHARS: re.Pattern[str] = re.compile(r"[*?\[]")
LEADING_ARTICLE: re.Pattern[str] = re.compile(r"^(a|an|the)\s+", re.IGNORECASE)
TOCTREE_BLOCK: re.Pattern[str] = re.compile(r"^```\{toctree\}[^\n]*\n(.*?)^```", re.MULTILINE | re.DOTALL)
GLOBS_ATTRIBUTE: str = "titlesort_globs"

Entry = tuple[str | None, str]


def title_key(title: str) -> str:
    """Case-insensitive sort key for a page title, ignoring a leading "A ", "An " or "The "."""
    return LEADING_ARTICLE.sub("", title.strip()).casefold()


def glob_patterns(source: str) -> list[str]:
    """Return the wildcard patterns written in the toctree blocks of a MyST source (explicit entries are left out)."""
    patterns: list[str] = []
    for block in TOCTREE_BLOCK.findall(source):
        for line in block.splitlines():
            line = line.strip()
            if line and not line.startswith(":") and GLOB_CHARS.search(line) and "<" not in line:
                patterns.append(line)
    return patterns


def record_globs(app: Sphinx, doctree: nodes.document) -> None:
    """Remember on each toctree node of a section index which patterns were wildcards (the node keeps only the result)."""
    docname = app.env.docname
    if docname not in SORTED_INDEXES:
        return
    patterns = glob_patterns(app.env.doc2path(docname).read_text(encoding="utf-8"))
    for node in doctree.findall(addnodes.toctree):
        node[GLOBS_ATTRIBUTE] = patterns


def sort_entries(env: BuildEnvironment, node: addnodes.toctree) -> list[str]:
    """Reorder the wildcard-derived entries of ``node`` by title, in the slots they already occupy; return the new order."""
    patterns: list[str] = node.get(GLOBS_ATTRIBUTE, [])
    entries: list[Entry] = node["entries"]
    slots = [i for i, (_, ref) in enumerate(entries) if any(patmatch(ref, _absolute(env, node, p)) for p in patterns)]
    ordered = sorted((entries[i] for i in slots), key=lambda e: title_key(_title(env, e[1])))
    for slot, entry in zip(slots, ordered):
        entries[slot] = entry
    node["includefiles"] = [ref for _, ref in entries if ref in node["includefiles"]]
    return [ref for _, ref in entries]


def _absolute(env: BuildEnvironment, node: addnodes.toctree, pattern: str) -> str:
    """Resolve a pattern against the directory of the document holding the toctree."""
    base = node.get("parent", "")
    prefix = base.rpartition("/")[0]
    return f"{prefix}/{pattern}" if prefix else pattern


def _title(env: BuildEnvironment, docname: str) -> str:
    """The title of a page, falling back to its name."""
    title = env.titles.get(docname)
    return title.astext() if title is not None else docname


def sort_environment(app: Sphinx, env: BuildEnvironment) -> list[str]:
    """Sort the toctrees stored in the environment (sidebar and previous/next links); return no changed documents."""
    for docname in SORTED_INDEXES & set(env.tocs):
        for node in env.tocs[docname].findall(addnodes.toctree):
            order = sort_entries(env, node)
            if docname in env.toctree_includes:
                env.toctree_includes[docname] = order
    return []


class SortIndexToctrees(SphinxPostTransform):
    """Sort the toctrees of an index page before they are resolved into the page's list of links."""

    default_priority = 5

    def run(self, **kwargs: object) -> None:
        """Sort every recorded toctree node of the document being written."""
        if self.env.docname not in SORTED_INDEXES:
            return
        for node in self.document.findall(addnodes.toctree):
            sort_entries(self.env, node)


def setup(app: Sphinx) -> dict[str, object]:
    """Register the glob recorder, the environment sort and the page-list sort."""
    app.connect("doctree-read", record_globs, priority=400)
    app.connect("env-updated", sort_environment)
    app.add_post_transform(SortIndexToctrees)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
