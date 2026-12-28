"""Sphinx configuration for the connectomes umbrella documentation site (https://connectomes.pitt.edu/)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "_ext"))

project = "Connectomes: Nornir and Viking"
author = "James Anderson and contributors"
html_show_copyright = False
# Publish rendered pages only: no _sources/*.md.txt copies (front matter and comments are authors' notes).
html_copy_source = False
html_show_sourcelink = False

extensions = [
    "myst_parser",
    "notfound.extension",
    "sphinxcontrib.mermaid",
    "mermaidfallback",
    "pagekind",
    "checked",
    "wlwcheck",
    "titlesort",
    "redirects",
    "scriptdeps",
    "nocomments",
    # Viking's pulled reference pages (scripts/pull_reference.py) use the HTTP domain (.. http:get::).
    "sphinxcontrib.httpdomain",
    "sphinx_sitemap",
]

# reference/viking/ is copied from the Viking repos at build time; those pages gain page-kind and alt text over time.
pagekind_exempt = ["reference/viking/"]

# Mermaid names each SVG "mermaid-<Date.now()>" by default, so diagrams rendered in the same millisecond share an
# id and are drawn into one SVG (seen on pages with several diagrams). Deterministic ids are mermaid-0, -1, ...
mermaid_init_config = {"startOnLoad": False, "deterministicIds": True}
# Mermaid is served from this site, not a CDN: _static/mermaid-local.js loads figures/vendor/mermaid.min.js (manifest.json, 11.12.1).
mermaid_use_local = "mermaid-local.js"

source_suffix = {".rst": "restructuredtext", ".md": "markdown"}
myst_enable_extensions = ["colon_fence", "deflist", "fieldlist"]
# Anchors for headings down to ###, so links like page.md#a-heading resolve (and the build checks them).
myst_heading_anchors = 3
exclude_patterns = ["_build"]

html_theme = "furo"
html_title = "Connectomes"
html_static_path = ["_static"]
templates_path = ["_templates"]
html_favicon = "_static/favicon.ico"
html_baseurl = "https://connectomes.pitt.edu/"
html_css_files = ["site.css"]
# Each diagram drawn at most its natural width (_static/mermaid-natural-size.js).
html_js_files = ["mermaid-natural-size.js"]
# The site mark (also the favicon; media/scripts/site_icons.py) beside the name in the sidebar
# (templates/sidebar/brand.html).
html_logo = "_static/site-mark.png"
# Fonts are the system's own (Segoe UI Variable on Windows 11); no web fonts are downloaded.
_fonts = {
    "font-stack": '"Segoe UI Variable Text", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, '
    'sans-serif, "Apple Color Emoji", "Segoe UI Emoji"',
    "font-stack--headings": '"Segoe UI Variable Display", system-ui, -apple-system, "Segoe UI", Roboto, '
    '"Helvetica Neue", Arial, sans-serif',
    "font-stack--monospace": '"Cascadia Mono", "SFMono-Regular", Menlo, Consolas, "Liberation Mono", monospace',
}
html_theme_options = {"light_css_variables": _fonts}
# Served at the site root; robots.txt says whether search engines may index it.
html_extra_path = ["_extra"]

# The 404 page is served for any missing path, so its links must be absolute.
notfound_urls_prefix = "/"

# sitemap.xml at the site root (html_baseurl is the host); no language/version prefix in the URLs.
sitemap_url_scheme = "{link}"

# linkcheck: these hosts answer automated requests with 403 (bot blocking), not because the page is gone.
linkcheck_ignore = [
    r"https://pubmed\.ncbi\.nlm\.nih\.gov/.*",
    r"https://doi\.org/10\.1002/.*",
    r"https://doi\.org/10\.1523/.*",
    # Publishers that answer automated requests with 403 (checked by hand 2026-12-07).
    r"https://doi\.org/10\.1091/.*",
    r"https://doi\.org/10\.1098/.*",
    r"https://doi\.org/10\.1111/.*",
    r"https://doi\.org/10\.1073/.*",
    r"https://doi\.org/10\.1083/.*",
    r"https://doi\.org/10\.1126/.*",
    r"https://doi\.org/10\.1152/.*",
    r"https://doi\.org/10\.1080/.*",  # 403 to automated requests, as above (2026-12-28)
    r"http://127\.0\.0\.1:.*",  # addresses on the reader's own computer
    r"https?://marclab\.org/.*",
    r"https://tulip\.labri\.fr/.*",
]
# GitHub draws Markdown pages from embedded data, so linkcheck sees no heading anchors there;
# scripts/check_examples.py checks them against the file's headings.
linkcheck_anchors_ignore_for_url = [r"https://github\.com/.*/blob/.*"]
