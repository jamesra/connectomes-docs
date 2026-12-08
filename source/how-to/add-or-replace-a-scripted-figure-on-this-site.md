---
page-kind: how-to
sources:
  - connectomes-docs:CLAUDE.md (media made by scripts, Release assets, no binaries in git; example volumes only)
  - connectomes-docs:scripts/fetch_media.py (manifest schema it reads: files, output_sha256, release_tag, asset; download URL; error messages)
  - connectomes-docs:scripts/check_examples.py (python <media script> --option is checked against add_argument)
  - connectomes-docs:scripts/check_a11y.py
  - connectomes-docs:media/manifest.json (keys in use: script, inputs, output_sha256, data, release_tag)
  - connectomes-docs:media/scripts/anim_common.py (sha256, copy_to_static, write_manifest_snippet)
  - connectomes-docs:media/scripts/soma_size.py (a script with --out and --figure)
  - connectomes-docs:source/how-to/measure-soma-size-per-class.md (figure directive with alt and a caption naming the command)
  - connectomes-docs:source/explanation/nornir-tem-pipeline.md (movie: still, WebM, MP4, captions)
  - connectomes-docs:.cursor/skills/docs-improve-loop/gates.md (Media; accessible and readable gates)
  - "Checked 2026-12-07 (read-only): gh release list and gh release view on jamesra/connectomes-docs; manifest entries counted by key"
---

# Add or replace a scripted figure on this site

Make a figure or movie for a page from a script, publish the file as a GitHub Release asset, record it in
`media/manifest.json`, and show it on the page, so that anyone can rebuild it and the build proves it is the file
the script made.

Every figure and movie on this site is made by a script in `media/scripts/`, from data of a volume on
[Example volumes](../reference/example-volumes.md) or from the Nornir test data. The binary files are not in git: each
is an asset of a `media-*` release of [connectomes-docs](https://github.com/jamesra/connectomes-docs/releases), and
`scripts/fetch_media.py` downloads it at build time into `source/_static/figures/` and checks its SHA-256. The short
version is step 5 of [Add or change a page on this site](contribute-to-this-site.md); this page is the full
procedure. You need write access to the repository to create a release.

## Add a figure

1. **Write the script** in `media/scripts/<topic>.py`. Start it with a docstring that says what it reads, what it
   draws and how to run it; take options with `argparse`, including `--out` for the output folder. Draw with
   matplotlib's `Agg` backend. Follow the existing scripts for the details the site's gates check:
   - text in the figure at least body size when the page is 768 px wide;
   - colours that survive colour-blindness (never colour alone to carry a meaning;
     [check a figure for colour-blind readers](check-a-figure-for-colour-blind-readers.md));
   - tissue images only from the example volumes; no host names, user names or tokens in the image.

2. **Run it** on the real data and look at the output:

   ```bash
   python media/scripts/soma_size.py --label "GAC Aii" --out <folder> --figure
   ```

   Put outputs in a folder outside the repository; binaries never go in git. Install the packages the scripts need
   once: `python -m pip install -r media/requirements.txt`. A new script that needs another package adds it there. A script that imports others (`soma_size.py`
   does) must run from `media/scripts/` or have them beside it.

3. **Hash the output and each input.** The manifest records both, so a later reader can tell whether the figure
   still matches its data:

   ```bash
   sha256sum <folder>/<file>.png
   ```

   ```powershell
   (Get-FileHash <folder>\<file>.png -Algorithm SHA256).Hash.ToLower()
   ```

   An input read over OData has no file to hash: name the query and the date in the manifest's `data` field instead
   (step 6). A script that makes many files can write its own manifest entries; `write_manifest_snippet` in
   `media/scripts/anim_common.py` is the example.

4. **Create a new release** for this batch of files. Name it `media-<YYYY-MM-DD>` with a letter after the date if
   that name is taken (`gh release list` shows the newest):

   ```bash
   gh release list --repo jamesra/connectomes-docs --limit 5
   gh release create media-<YYYY-MM-DD><letter> --repo jamesra/connectomes-docs --title media-<YYYY-MM-DD><letter> --notes "<what the files are>"
   ```

5. **Upload the files**:

   ```bash
   gh release upload media-<YYYY-MM-DD><letter> <folder>/<file>.png --repo jamesra/connectomes-docs
   ```

   The asset's name is the file's base name, so two files of one release cannot share a base name. If they must,
   give the asset another name and set `asset` in the manifest entry.

6. **Add the manifest entry** to `media/manifest.json` under `files`. The key is the file's path below
   `source/_static/figures/`, a folder per topic:

   ```json
   {
     "soma-size/rc1_GAC_Aii_soma.png": {
       "script": "media/scripts/soma_size.py",
       "inputs": [],
       "output_sha256": "<sha256 of the file>",
       "data": "RC1 OData, label GAC Aii, 2026-12-07",
       "release_tag": "media-<YYYY-MM-DD><letter>"
     }
   }
   ```

   | Field | Holds |
   |---|---|
   | `script` | Path of the script, from the repository root. |
   | `inputs` | Each input file as `{"path": ..., "sha256": ...}`; empty when the data came over OData. `fetch_media.py` does not read it; the path is a note for the next maintainer, so use a path from the repository root for files in git and a neutral description for anything else (`<Nornir test output>/...`, `<lab storage server>/...`): no hostnames, drive letters or personal folders. |
   | `output_sha256` | SHA-256 of the uploaded file; `fetch_media.py` fails the build on any other file. |
   | `data` | Which volume or test data, and the query or date. |
      | `release_tag` | The release holding the file. |
   | `asset` | Optional: the asset name, when it is not the file's base name. |

   The manifest holds no alt text: the page's `:alt:` is its one source. Edit the file by hand (or paste a snippet in); don't load and re-dump it with a JSON library, which reflows
   every entry and hides your change in the diff.

7. **Show it on the page.** A figure:

   ````markdown
   ```{figure} ../_static/figures/soma-size/rc1_GAC_Aii_soma.png
   :alt: <what the image shows>
   :width: 90%

   <caption: what to see, the command that made it, the volume and the date>
   ```
   ````

   A movie needs a still image (the `poster`), WebM and MP4 sources and a captions track; copy the `{raw} html`
   `<video>` block from [How Nornir builds a volume](../explanation/nornir-tem-pipeline.md). Keep movies under
   30 seconds, without sound.

8. **Build and check.** To try the page before the upload, copy the file to `source/_static/figures/<key>`: with a
   matching hash `fetch_media.py` skips the download, whatever `release_tag` says.

   ```bash
   python scripts/fetch_media.py
   python -m sphinx -W --keep-going -b html source _build/html
   python scripts/check_a11y.py _build/html
   ```

   `check_a11y.py` needs Node. Read the figure's text at desktop and iPad widths
   ([Check a page at phone and iPad width](check-a-page-at-phone-and-ipad-width.md)). Commit the script, the manifest and
   the page together.

## Replace a figure

Upload the new file to a **new** release (steps 4 and 5) and change that entry's `output_sha256` and
`release_tag`, with its `inputs` and `data` if they changed. Don't overwrite the asset in its old release
(`gh release upload --clobber`): every earlier commit of the site names the old hash, and its build would then fail.

## Leave a request instead

If you can't make the figure yet, describe it in an HTML comment on the page, where the next maintainer will find
it:

```markdown
<!-- media wanted: one RC1 section with the soma outlines of two classes in two shapes, 1280 px wide -->
```

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `fetch_media: <name> has no release_tag` | The entry was added before the upload. | Upload the file (step 5) and set `release_tag`. |
| `fetch_media: <name> from <url> does not match its manifest hash` | The asset was replaced, or `output_sha256` was taken from another file. | Hash the uploaded file again (step 3); if the asset changed, publish under a new release (Replace a figure). |
| `urllib.error.HTTPError: HTTP Error 404: Not Found` from `fetch_media.py` | No asset of that name in that release: a typo in `release_tag`, or the asset name differs from the file name. | `gh release view <tag> --repo jamesra/connectomes-docs` lists the assets; fix `release_tag` or set `asset`. |
| `image '<file>' has no alt text` | A figure without `:alt:`. | Add alt text that says what the image shows. |
| `raw HTML: <img> has no alt text` | An `<img>` in a `{raw} html` block without a non-empty `alt` (a `<video>` needs `poster`, `aria-label` and a captions `<track>` too). | Add the attribute; the message gives the page line. |
| `image file not readable: _static/figures/<name>` | `fetch_media.py` was not run, or the page's path differs from the manifest key. | Run `fetch_media.py`; make the path after `figures/` match the key exactly. |
