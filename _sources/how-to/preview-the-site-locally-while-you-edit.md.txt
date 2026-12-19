---
page-kind: how-to
sources:
  - connectomes-docs:requirements.txt (sphinx-autobuild is not in it)
  - connectomes-docs:.gitignore (_build/, the two generated folders, .venv/ and venv/ are ignored)
  - connectomes-docs:source/conf.py (exclude_patterns; nothing in it stops sphinx-autobuild)
  - connectomes-docs:scripts/pull_reference.py (writes under _build and swaps source/reference/viking/ in when the pull succeeds)
  - connectomes-docs:scripts/fetch_media.py (skips files whose hash already matches)
  - connectomes-docs:.github/workflows/site.yml (CI builds into a fresh folder every run)
  - "Checked 2026-12-07 with Sphinx 9.2.0, myst-parser 5.2.0 and sphinx-autobuild 2025.8.25 on Windows 11, on a scratch copy of the site: first build, one-page rebuild, a broken link, an unchanged page with a warning, and a renamed page"
---

# Preview the site locally while you edit

Serve this site from your own computer, so the page in your browser rebuilds and reloads each time you save a file,
and then run the clean build that tells you what CI will say.

This page is for contributors to the site. The first-time setup (clone, install, one full build) is step 1 of
[Add or change a page on this site](contribute-to-this-site.md); do that first.

## 1. Make a virtual environment outside the checkout

The site's `.gitignore` ignores a virtual environment inside the checkout only when it is named `.venv` or `venv`;
any other name shows up in `git status` as untracked. Putting it next to the checkout, as below, works with any name.

On Windows (PowerShell), from the folder that holds `connectomes-docs`:

% check: skip Activate.ps1 is written by python -m venv, not a script in the code repositories
```powershell
python -m venv docs-venv
docs-venv\Scripts\Activate.ps1
python -m pip install -r connectomes-docs\requirements.txt sphinx-autobuild
cd connectomes-docs
```

On Linux or macOS:

```bash
python3 -m venv docs-venv
source docs-venv/bin/activate
python -m pip install -r connectomes-docs/requirements.txt sphinx-autobuild
cd connectomes-docs
```

`sphinx-autobuild` is not in `requirements.txt`: CI does not need it. Every command below runs from the root of the
checkout with the environment active.

## 2. Pull the generated pages and figures

```bash
python scripts/pull_reference.py
python scripts/fetch_media.py
```

`pull_reference.py` copies the Viking reference pages into `source/reference/viking/` (from your own Viking
checkouts when it finds them; see [Fix a page pulled from the Viking repository that breaks the
build](fix-a-page-pulled-from-the-viking-repository-that-breaks-the-build.md)). `fetch_media.py` downloads the
figures and movies into `source/_static/figures/`, skipping files that are already there. Without them the build
stops on links to the Viking reference and on missing images. Run them again when the Viking pages or
`media/manifest.json` change.

## 3. Serve the site with sphinx-autobuild

```bash
python -m sphinx_autobuild source _build/html -W --keep-going
```

It builds the whole site once, then serves it at <http://127.0.0.1:8000/> (only your own computer can reach it;
`--port` picks another port). Open the page you are writing, for example
`http://127.0.0.1:8000/how-to/contribute-to-this-site.html`.

The first build reads every page and takes a few minutes. After that, each save rebuilds only the pages that changed
and the open browser tab reloads itself, within seconds. `-W --keep-going` are the options CI uses; with them, a
warning is printed like this and the server keeps serving the last good build:

```text
...\source\how-to\contribute-to-this-site.md:134: WARNING: 'myst' cross-reference target not found: 'no-such-page.md' [myst.xref_missing]
build finished with problems, 1 warning (with warnings treated as errors).
The server will continue serving the build folder, but the contents being served are no longer in sync with the documentation sources. Please fix the cause of the error above or press Ctrl+C to stop the server.
```

Press Ctrl+C to stop it.

### If sphinx-autobuild is not available

Build once and serve the output folder with Python's own web server:

```bash
python -m sphinx -W --keep-going -b html source _build/html
python -m http.server 8000 --bind 127.0.0.1 --directory _build/html
```

This does not watch your files: after each change, stop the server, run the build again and reload the page.

(preview-stale-build)=
## 4. What a reused build folder hides

Both ways above reuse `_build/html` and Sphinx's saved state from the last build, so a rebuild re-reads only the pages
you changed. That is what makes it fast, and it hides two kinds of error:

| You did | The incremental build says | CI says |
|---|---|---|
| Saved page B while page A still had a broken link | `build succeeded`: A was not re-read, so its warning is not printed again. | The warning on page A. |
| Renamed or deleted a page | `build succeeded`, and the old page is still served at its old address, so links to it still work in your browser. | `cross-reference target not found` on every page that links to the old name. |

Sphinx never deletes a page from the output folder; only a fresh build shows the real state.

## 5. Check with a fresh build before you push

Stop the server, then build into a new folder, as CI does:

On Windows:

```powershell
Remove-Item -Recurse -Force _build\html
python -m sphinx -E -W --keep-going -b html source _build/html
python scripts/check_examples.py --offline
```

On Linux or macOS:

```bash
rm -rf _build/html
python -m sphinx -E -W --keep-going -b html source _build/html
python scripts/check_examples.py --offline
```

`-E` makes Sphinx read every page again instead of trusting its saved state. The build takes a few minutes. Every
warning it prints fails CI; [Read a failed site CI run](read-a-failed-site-ci-run.md) says what each one means.
Then finish with step 6 of [Add or change a page on this site](contribute-to-this-site.md).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `No module named sphinx_autobuild` | It is not in `requirements.txt`. | `python -m pip install sphinx-autobuild` in the active environment. |
| A link to `reference/viking/...` is missing, or the build warns `unknown document` on a Viking page | `pull_reference.py` was not run, or the Viking pages changed since. | Step 2. |
| `image file not readable: _static/figures/...` | `fetch_media.py` was not run, or a new figure was added to the manifest. | `python scripts/fetch_media.py`. |
| `ERROR: [Errno 10048] error while attempting to bind on address ('127.0.0.1', 8000)` (Linux: `[Errno 98] ... address already in use`) | Another server (perhaps an earlier one you did not stop) holds the port. | Stop it, or add `--port 8001`. |
| The page shows your old text | The rebuild failed (see the printed warning), or the browser shows a cached copy. | Fix the warning; reload with Ctrl+F5. |
| The local build succeeds and CI fails | A reused build folder ({ref}`step 4 <preview-stale-build>`), or CI pulled newer Viking pages from GitHub than your checkouts hold. | Step 5; for the Viking pages, `python scripts/pull_reference.py --clone`. |
