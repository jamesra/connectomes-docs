# Gates for a page change

A change is pushed only when every gate that applies passes. Shared gates that apply from
[core/gates-core.md](core/gates-core.md): Acceptance list, Executable doc checks, Commit. The code gates (tests,
mutation, benchmarks) do not apply to page-only changes.

## Every change

1. **Builds clean:** `$PY -m sphinx -W --keep-going -b html <copy>\source <tmp>`, where `<copy>` is `git archive
   HEAD` plus the change (writers) or the staged tree (merge script); for a change in a code repo's docs,
   that repo's build too (Viking `Documentation/source`, nornir `docs/` per its `nornir-documentation` skill).
2. **Links:** `$PY -m sphinx -b linkcheck` on the changed pages' site; no new broken link.
3. **Page kind and sources:** front matter has `page-kind:` (one kind; don't mix) and, except landing pages,
   `sources:` naming the code or data the page describes.
4. **True:** every command, option, path, port and name on the page is checked against the source it names at the
   current head: run commands that can run here, on copies, never on live data (`nornir-build <Pipeline> --help`, `stack.ps1 help`, VikingAU
   `--help`, Python snippets), and read the code for the rest. A command that cannot run here is marked in the
   commit message. Scientific claims (resolution, section thickness, what a stage does to the image) cite the source
   or paper. A page whose example fails is not pushed. `$PY scripts\check_examples.py` passes, with new examples
   marked as in [docs.md](docs.md) (Examples run in the build); CI runs it too.
5. **Style (docs.md):** one-line summary first; short, literal sentences; numbered steps with copy-paste commands;
   names capitalized (Nornir, Viking, Pyre); one source of truth (link, don't restate); no hand-kept counts.
6. **Readable:** most readers use a desktop and the site must look fantastic there; iPad comes second (James,
   2026-12-06). Every page with a diagram, figure or table wider than text is screenshotted with headless Edge at
   1920, 1280, 1024 and 768 px and must read well there:
   `$EDGE --headless=new --disable-gpu --virtual-time-budget=8000 --window-size=1024,1300 --screenshot=<png>
   file:///<built page>`. At 420 px (phone) it must only be free of errors: no horizontal overflow, cut-off tables or
   broken navigation. Headless Edge clips a narrow window's right edge (an artifact), so load the page in a 420 px
   wide `<iframe>` inside a wider wrapper page and screenshot that. Diagrams top-to-bottom; text in a figure at
   least body size at 768 px.
7. **Public-safe:** no secrets, tokens, private hostnames or internal IPs; tissue images only from volumes in
   `source/reference/example-volumes.md`; nobody's personal data in screenshots.
8. **Accessible:** every image has alt text that says what it shows; every movie has captions and a still image;
   colours pass for colour-blind readers (never colour alone to carry meaning); jargon links to the glossary; the
   common path comes first and rare options sit in reference. Figures and UI screenshots pass a colour-vision
   simulation (deuteranopia, protanopia, tritanopia).
10. **Version stamp:** front matter `checked:` updated to the Viking and Nornir versions the page was verified
    against (once backlog item 13 is done).
11. **what-lives-where** updated when a page is added, moved or removed.

## Commit and publish

- Writers never commit or stage. `$SITE` changes go in through a merge script (main-session.md Merge): stage by
  path, build the staged tree (`git checkout-index`, `pull_reference.py`, `fetch_media.py`, Sphinx `-W`,
  `check_examples.py --offline`), commit and push only when both are clean. The main session's own edit needs no merge
  script: `bash scripts/commit_checked.sh <message file> <path>...`. Never stash. Message says what changed and
  what was checked, trailer `Docs-Loop: <job>`, then the attribution lines. In a code repo (moves): one commit by
  path, pushed first; for nornir, the submodule commit then the umbrella bump.
- `$SITE`: wait for the CI run (`gh run watch`), then for the live page to serve the new build (compare
  `searchindex.js` with `site`, poll up to 10 minutes). Not live within 10 minutes: record it and tell HypV1 and the
  Dispatcher; do not re-push.

## Media

- Every figure, animation and movie comes from a script in `$SITE/media/scripts/` (or the repo that owns the
  subject), run by the writer, never hand-made. `media/manifest.json` records per file: script, inputs with
  hashes, output sha256, release tag. Writers hand in manifest objects; the merge script merges them
  (`scripts/merge_manifest.py`).
- Binaries never go in git. The merge script uploads them to the `media-<YYYY-MM-DD><letter>` GitHub Release of
  connectomes-docs that the main session assigned (the authoritative copy) and keeps the working copy in
  `$MEDIA\<dir>\`. Never keep a file only locally.
- Movies: H.264 MP4, captions burned in or a `.vtt`, under 30 s each, no audio unless narrated; each has a still
  image fallback on the page.
- Window screenshots of a desktop program come from a clean build of the released commit, on a hidden desktop, so they
  never take the keyboard. The script puts back the user's settings and every file the run writes
  (`media/scripts/hamr_window_shots.ps1` is the pattern).
- Viking screen recordings drive the Viking UI on this workstation: the first one needs a decision (when the user
  is away from the desktop), later ones follow the answer.
