# Docs deltas for the umbrella site

Read with [core/docs-standard.md](core/docs-standard.md) and [core/over-engineering.md](core/over-engineering.md); where they differ, this file wins for `$SITE`.

## Readers

1. **Scientists** using the volumes: what the data are, what each processing step did to the tissue images, how to
   find and export cells and connections. Assume a biologist, not a programmer.
2. **Annotators** tracing in Viking: tutorials and how-tos with clips.
3. **Operators** building volumes with Nornir and running the servers: how-tos with copy-paste commands.
4. **Developers and agents**: architecture (C4 context and container here; components in each repo), decisions.

For every step that changes the images, say what it does to the tissue images and why it matters for tracing neurons
and synapses (scientific goal: accuracy first, then understandable and exportable).

## Where pages live

`source/reference/what-lives-where.md` is the source of truth. Umbrella folders: `source/tutorials/`,
`source/how-to/`, `source/explanation/` (with `explanation/architecture/` for C4), `source/reference/` (site-wide
reference only: glossary, example volumes, what-lives-where, ports). Decision records stay in each code repo's
`decisions/` folder. Each folder has an
`index.md` with a glob toctree.

## Sources for explanation pages

- James's papers: `D:\Claude\Portfolio\Papers\<PMID>.pdf`. The first-author (Anderson) papers hold the early method
  descriptions (imaging, mosaicking, registration, Viking's design), e.g. 19855814 (PLoS Biol 2009) and 21311605
  (Mol Vis 2011, RC1). Summarize in our own words and cite; never copy figures or text.
- Lab website: https://bwjoneslab.com/
- Vision background for explanation pages and the glossary: Webvision, https://www.webvision.pitt.edu/ (link to it
  rather than re-explaining retinal anatomy).

## Terms

Defined once in the glossary (backlog item 1); pages link the first use. Names: Nornir, Viking, Pyre, VikingAU,
SerialEM, SAM2 (capitalized in prose; lower case only in code, paths, URLs and package names).

## Advocate for the user

The loop speaks for the people who will use these tools: consistent arguments and configuration across tools and
containers, fewer steps, fewer rarely-used options, plain language and accessible pages. Findings become proposals to
the owners (categories.md Usability); the docs never paper over a rough edge, they show the simplest working path and
name the problem.

## Style

- One purpose per page; the first line says what the page is for.
- Short literal sentences; peer-to-peer tone; no history, no design essays (decision records hold those).
- Current behaviour only: never "not yet released"; a version only for a major change; no "before, X happened".
- No names or initials (RC1 tag names are initials). Annotation examples use polygons, not circle chains.
- A glossary term goes in with the page it links, in the same commit, or the `-W` build fails.
- Numbered steps with one command each; real error messages in troubleshooting tables.
- MyST Markdown for new pages.
- Diagrams: mermaid, top-to-bottom, short labels; scripted figures for anything with image data.

## Examples run in the build

Every command and example runs in the CI build (`scripts/check_examples.py`; its docstring lists what is and isn't
checked). Mark a block with a MyST comment line directly above it (invisible on the page):

- `% check: run` above a `python` or `console` block, or a `{literalinclude}` snippet: the build runs it the way a
  reader would (fresh virtual environment, the page's downloads, Python blocks as one `>>>` session). Every such
  block needs `run` or `% check: skip <reason>`.
- `% check: odata <path>` above a `json` block, e.g. `Locations(6735)`: each key is compared with that RC1 record.
- `bash` and `powershell` blocks and inline `stack.ps1`/`TEM*`/`*.ps1` commands need no mark: their scripts,
  stacks, actions, options and pipeline steps are checked against the code on GitHub. `% check: skip <reason>` leaves
  a block out; `% check: skip-inline <reason>` above a paragraph or table leaves out its inline code (retired names).
- Every literal `https://websvc.codepharm.net/RC1/...` URL is fetched (Motif exports never).

Run it before pushing: `$PY scripts\check_examples.py` (`--offline` skips RC1, `-v` lists every check).
