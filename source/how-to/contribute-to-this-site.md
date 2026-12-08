---
page-kind: how-to
sources:
  - connectomes-docs:README.md
  - connectomes-docs:CLAUDE.md
  - connectomes-docs:requirements.txt
  - connectomes-docs:source/conf.py
  - connectomes-docs:source/_ext/pagekind.py
  - connectomes-docs:source/_ext/checked.py
  - connectomes-docs:scripts/pull_reference.py
  - connectomes-docs:scripts/fetch_media.py
  - connectomes-docs:scripts/check_examples.py
  - connectomes-docs:scripts/check_a11y.py
  - connectomes-docs:media/manifest.json
  - connectomes-docs:media/scripts/README.md
  - connectomes-docs:.github/workflows/site.yml
---

# Add or change a page on this site

Write a page for this site, mark its examples so the build runs them, add a generated figure, and check it before
you push.

The site is built with Sphinx (furo theme, MyST Markdown) from
[connectomes-docs](https://github.com/jamesra/connectomes-docs), branch `main`. A push to `main` builds and
publishes it. Reference pages for one repository's code (API, settings, command-line options) stay in that
repository; [What lives where](../reference/what-lives-where.md) says where each topic belongs.

## 1. Get the source and build it once

```bash
git clone -b main https://github.com/jamesra/connectomes-docs.git
cd connectomes-docs
python -m pip install -r requirements.txt
python scripts/pull_reference.py
python scripts/fetch_media.py
python -m sphinx -W --keep-going -b html source _build/html
```

`pull_reference.py` copies Viking's reference pages into `source/reference/viking/` (generated; edit those pages in
the Viking repository). `fetch_media.py` downloads the figures and movies listed in `media/manifest.json`.

## 2. Pick the folder and the kind

Each page is one kind (see [Diátaxis](https://diataxis.fr/)) and lives in that kind's folder; each folder's
`index.md` lists its pages automatically.

| Folder | Kind | For |
|---|---|---|
| `source/tutorials/` | `tutorial` | A guided first run with a known result |
| `source/how-to/` | `how-to` | One task, in numbered steps |
| `source/explanation/` | `explanation` | Why it works this way; what a step does to the tissue images |
| `source/reference/` | `reference` | Site-wide lookups (glossary, ports, example volumes) |

## 3. Write the page

Start with front matter: the kind, and the code files the page describes (`<repository>:<path or glob>`). The build
fails without `page-kind:`; `sources:` lets maintainers find the pages a code change affects.

```yaml
---
page-kind: how-to
sources:
  - nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml
---
```

Then:

1. A title, and one line saying what the page is for.
2. Short, literal sentences; numbered steps with one command each; real error messages in troubleshooting tables.
3. Nornir, Viking and Pyre capitalized in prose.
4. Link to the page that already explains something instead of repeating it. Link glossary terms with
   ``{term}`volume` ``.
5. Tissue images only from the volumes on [Example volumes](../reference/example-volumes.md). No passwords, tokens,
   private host names or internal addresses.
6. Diagrams as `mermaid` blocks drawn top to bottom with short labels.
7. Add a row for the page to [What lives where](../reference/what-lives-where.md).

## 4. Mark examples so the build checks them

`scripts/check_examples.py` runs or checks every example. Put a MyST comment line directly above a block:

| Mark | Effect |
|---|---|
| `% check: run` | Above a `python` or `console` block: run it in a fresh virtual environment, as a reader would. Every such block needs this mark or a skip. |
| `% check: odata Locations(6735)` | Above a `json` block: compare each key with that RC1 record. |
| `% check: skip <reason>` | Leave the block out. |
| `% check: skip-inline <reason>` | Above a paragraph or table: leave out its inline code. |

`bash` and `powershell` blocks need no mark: the script checks that the scripts, `stack.ps1` actions, options,
`git clone` branches and pytest markers they name exist in the code on GitHub. Its docstring lists exactly what is
checked.

## 5. Add a figure or movie

Figures and movies are made by scripts, never by hand, and are not stored in git. The full procedure, including
replacing a figure (always in a new release: overwriting an asset breaks older builds), is
[Add or replace a scripted figure on this site](add-or-replace-a-scripted-figure-on-this-site.md). In short:

1. Write the script in `media/scripts/` and run it on data from an example volume.
2. Create a new dated release of connectomes-docs (a letter after the date if that name is taken; `gh release list`
   shows the newest) and upload the output to it:

   ```bash
   gh release create media-<YYYY-MM-DD><letter> --repo jamesra/connectomes-docs --title media-<YYYY-MM-DD><letter> --notes "<what the files are>"
   gh release upload media-<YYYY-MM-DD><letter> <file> --repo jamesra/connectomes-docs
   ```

3. Add the file to `media/manifest.json`: `script`, `inputs` (each `path` with its `sha256`), `output_sha256`,
   `release_tag`, and `alt` (what the image shows, for screen readers).
4. Refer to it on the page as `../_static/figures/<name>`; `fetch_media.py` puts it there at build time.

## 6. Check, then push

Build into a fresh folder (`-E`): a reused one can hide a broken link on a page you didn't change, or still serve a
page you renamed ([Preview the site locally while you edit](preview-the-site-locally-while-you-edit.md)).

```bash
python -m sphinx -E -W --keep-going -b html source _build/html
python scripts/check_examples.py --offline
python scripts/check_a11y.py _build/html
```

`check_examples.py` without `--offline` also fetches the RC1 examples and runs the `% check: run` blocks; CI does
the fetches on every push (`--no-runs`) and runs the examples once a day, keeping one GitHub issue labelled `examples`
open while any fail ([Read and fix a check_examples.py failure](read-and-fix-a-check-examples-failure.md)).
`check_a11y.py` needs Node. Look at a new
diagram or wide table at desktop and iPad widths, and check a phone width for errors
([Check a page at phone and iPad width](check-a-page-at-phone-and-ipad-width.md)). Commit by path on `main` and push; the build
publishes the site within a few minutes.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `page-kind missing or not one of explanation, how-to, landing, reference, tutorial` | Front matter lacks `page-kind:` or has another value. | Add one of those. |
| `image '<file>' has no alt text` | An image without alt text. | Add alt text that says what the image shows. |
| `fetch_media: <name> has no release_tag` | A manifest entry was added before its upload. | Upload the file and set `release_tag`. |
| `document isn't included in any toctree` | A page outside the globbed folders. | Put it in one of the folders in step 2. |
