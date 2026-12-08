# connectomes-docs

Source of the umbrella documentation site for Nornir and Viking, served at <https://connectomes.pitt.edu/>.

- Pages: `source/` (MyST Markdown or reStructuredText, Sphinx with the furo theme). Every page declares
  `page-kind:` (tutorial, how-to, reference, explanation, landing) in its front matter; the build fails without it.
- Where each topic lives (this site, Nornir's site or Viking's): `source/reference/what-lives-where.md`, the source
  of truth.
- Publishing: a push to `main` builds the site (`.github/workflows/site.yml`) and force-pushes the HTML to the `site`
  branch. The web host pulls `site` every few minutes. Never edit `site` by hand. The same workflow runs on pull
  requests (without publishing) and every three hours; it also checks the commands on the pages
  (`scripts/check_examples.py`) and accessibility (`scripts/check_a11y.py`). Two more workflows open GitHub issues:
  `examples.yml` runs every page example daily, `linkcheck.yml` checks outside links weekly.
- Media: made by scripts (`media/scripts/`); the files are GitHub Release assets of this repo (the authoritative
  copy), with local working copies in `D:\Docker\Data\connectomes-docs\media\`. No media binaries in git.

## Build locally

```
pip install -r requirements.txt
python scripts/pull_reference.py
python scripts/fetch_media.py
sphinx-build -W --keep-going -b html source _build/html
python scripts/check_examples.py --offline
```

CI uses Python 3.13. `scripts/fetch_media.py` downloads the figures and movies listed in `media/manifest.json` into
`source/_static/figures/` (generated, not in git); without it the build stops on missing images. The first full build
takes several minutes. How to add a page, a figure or a movie, and how to read a failed run:
`source/how-to/contribute-to-this-site.md`.

`scripts/pull_reference.py` copies Viking's reference pages into `source/reference/viking/` (generated, not in git):
the client pages from the Viking `Net4.8` branch and the server pages from `dev`, read from the local checkouts
(`VIKING_NET48_DIR`, `VIKING_DEV_DIR`) or cloned from GitHub when those are missing. Edit those pages in the Viking
repo, never here. The script prints the fix-ups it had to make; those belong in the Viking source too.
