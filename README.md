# connectomes-docs

Source of the umbrella documentation site for Nornir and Viking, served at <https://connectomes.pitt.edu/>.

- Pages: `source/` (MyST Markdown or reStructuredText, Sphinx with the furo theme). Every page declares
  `page-kind:` (tutorial, how-to, reference, explanation, landing) in its front matter; the build fails without it.
- Where each topic lives (this site, Nornir's site or Viking's): `source/reference/what-lives-where.md`, the source
  of truth.
- Publishing: a push to `main` builds the site (`.github/workflows/site.yml`) and force-pushes the HTML to the `site`
  branch. The web host pulls `site` every few minutes. Never edit `site` by hand.
- Media: made by scripts (`media/scripts/`); the files are GitHub Release assets of this repo (the authoritative
  copy), with local working copies in `D:\Docker\Data\connectomes-docs\media\`. No media binaries in git.

## Build locally

```
pip install -r requirements.txt
sphinx-build -W --keep-going -b html source _build/html
```
