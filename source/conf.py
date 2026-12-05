"""Sphinx configuration for the connectomes umbrella documentation site (https://connectomes.pitt.edu/)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "_ext"))

project = "Connectomes: Nornir and Viking"
author = "James Anderson and contributors"
copyright = "University of Pittsburgh and contributors"

extensions = [
    "myst_parser",
    "notfound.extension",
    "sphinxcontrib.mermaid",
    "pagekind",
]

source_suffix = {".rst": "restructuredtext", ".md": "markdown"}
myst_enable_extensions = ["colon_fence", "deflist", "fieldlist"]
exclude_patterns = ["_build"]

html_theme = "furo"
html_title = "Connectomes"
html_static_path = ["_static"]
html_css_files = ["site.css"]
# Served at the site root; robots.txt says whether search engines may index it.
html_extra_path = ["_extra"]

# The 404 page is served for any missing path, so its links must be absolute.
notfound_urls_prefix = "/"
