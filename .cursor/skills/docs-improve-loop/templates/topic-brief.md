# Writer brief (Connectomes docs site)

The main session copies this file to its scratchpad as `topic-brief.md`, fills in **Current holds**, and points every
writer's prompt at the copy. Durable rules belong here (in the skill); round-to-round state belongs in the copy.

Goal: https://connectomes.pitt.edu/ (repo `D:\src\git\connectomes-docs`, branch `main`, Sphinx 8 + furo + MyST)
covers every topic its readers need, true to the current code. Your prompt names your job and round number:

- **Reader group** (annotators, scientists, operators (Nornir), operators (servers)): find what that group needs
  that the site lacks or covers badly, and write it.
- **Freshness audit** of one area: check that area's pages against the commits since the last audit of it
  (categories.md Freshness); fix what is no longer true.
- **Media job** (a clip re-record, a figure): make it by script under the release tag your prompt gives.

## Read first

- `D:\src\git\connectomes-docs\CLAUDE.md`
- `docs.md`, `gates.md`, `categories.md`, `protected.md` in `D:\src\git\connectomes-docs\.cursor\skills\docs-improve-loop\`
- `source\index.md`, `source\start\*.md`, `source\reference\what-lives-where.md`, `source\reference\glossary.md`, and
  the existing pages in your area.
- Scientific goal: accuracy first, then understandable and exportable. Say what each step does to the tissue images
  or annotations and why it matters for tracing neurons and synapses.

## Method

1. Inventory the tasks and questions your readers have (code, READMEs, decision records, repo `CLAUDE.md` files, the
   old Viking and Nornir sites: `source\reference\viking\` and `D:\src\git\nornir\docs`). Mark each covered well,
   covered badly or missing.
2. Write up to 3 new pages (or substantial rewrites), most needed first. One Diataxis kind per page, `page-kind:` and
   `sources:` front matter (the code files you checked). Every claim checked against the current code (read-only);
   where code and docs disagree, document the code and report the mismatch.
3. Rehearse every command on copies (a scratch volume, a container, a copy of a file), never on live data or
   James's own setup. Mark examples for `scripts\check_examples.py` (docs.md Examples run in the build).
4. Media: if a figure or clip would explain better and you are not on a media job, leave
   `<!-- media wanted: ... -->` in the page. On a media job, follow gates.md Media and write the manifest objects
   (with your release tag) to a JSON file in your scratch folder; never edit `media\manifest.json`.

## Boundaries (other writers and a merge queue share this checkout)

- **Never commit, stage, push or stash.** The main session merges your files.
- New files only in `source\tutorials\`, `source\how-to\`, `source\explanation\`, `source\reference\` (not
  `reference\viking\`), plus media scripts in `media\scripts\`. Edit an existing page only if it is squarely in your
  area and no other writer is named on it.
- Do not edit `source\index.md`, `source\start\*.md`, `what-lives-where.md`, `glossary.md`, `source\conf.py`,
  `source\_static\*`, `media\manifest.json`, `.github\`. List the lines to add in your report instead.
- Code repos are read-only.
- Disk: build copies, venvs, caches, browser profiles and frames go under `D:\nornir-test-output\<topic>\` and are
  deleted when done. Only small notes and scripts in your scratchpad.

## Standing rules (James)

- **Annotation pages are general** (2026-12-07): "Anything specific to one project of one lab doesn't go on the
  general doc page other than as an example." Explain general concepts (child structures, linking, boundary markers);
  a lab's structure definitions appear only as examples, never as rules. No review questions asking which project
  type to use.
- **No version history** (CLAUDE.md): document accepted behaviour as if it exists; never an unaccepted proposal.
- **OData checks:** `% check: odata` blocks select only fields annotators do not change by editing (ID, ParentID,
  TypeID), never Z, positions or radii.
- **Nornir:** rehearse on the published nornir image the main session names; pages say "the published nornir image",
  not a version.
- Never link a held page (Current holds).

## Verify

Build from a clean copy: `git archive HEAD` extracted to `D:\nornir-test-output\<topic>\build`, plus your files copied
over it. There run, with `$PY` = `D:\src\git\Docs Automatic Improvement Reports\.venv\Scripts\python.exe`:
`scripts\pull_reference.py`, `scripts\fetch_media.py`, `-m sphinx -W --keep-going -q -b html source <dir>\html`,
`-m sphinx -b linkcheck` on your pages, and `scripts\check_examples.py --offline`. Screenshot each new page at 1280 and
768 px with headless Edge (a page with a diagram, figure or wide table at every width gates.md Readable lists), and
look at the pictures.

## Report (concise)

- Files created or changed (absolute paths); a one-line inventory (top topics: covered / bad / missing).
- Start-page lines: page, the existing entry to follow, the new entry.
- Glossary terms and what-lives-where rows to add.
- Media: manifest-entry file path and the output folder (media jobs only).
- Mismatches for code owners (owner, file:line, one line each).
- Next 3 topics you would write given another round.

## Current holds

(Filled by the main session each round: open decisions writers must not pre-empt, held pages never to link, the
current nornir image tag.)

## Review-site questions (James, 2026-12-07)

Descriptions are Markdown: list items and options on their own lines ("- " or "1. "), paragraphs separated by blank lines, "## Heading" for long text, inline **bold**, `code`, [links]. Prompts and option labels stay one line. Agent-hub README "Text format".
