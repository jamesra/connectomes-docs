# Tracks and candidates

One candidate per wake. The scout takes the first track in this order that has one; inside build-out it takes the
first backlog item not in `backlogDone`, `deferred` or blocked on a decision. A `focus:` or `avoid:` line in
`STEERING.md` overrides the order.

## 1. Broken (always first)

- The last CI run on `$SITE` main failed, or `sphinx-build -W` fails locally.
- https://connectomes.pitt.edu/ or a page the last commit published does not answer 200, or serves an older build
  than `site` (compare `searchindex.js` with the branch). The serving host is HypV1's (session `HypV1:`); a host
  problem is reported to it and the Dispatcher, not fixed here.
- `linkcheck` finds a broken link on the umbrella.

## 2. Freshness (pages stay current with the code)

Every umbrella page except landing pages declares its sources in front matter:

```yaml
sources:
  - nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml
  - Viking-Net4.8:Clients/Viking/WebAnnotation/Commands/**
```

`pageSources` in the ledger is rebuilt from that front matter each daily report. Each wake the scout runs, per repo,
`git log --oneline <lastSeen>..<head> -- <globs>` for every page's globs. A page whose sources changed is a
candidate: the implementer reads the diff, decides whether the page is still true (commands, options, paths, names,
behaviour, screenshots, figures), fixes what is not, regenerates affected media (track 4 rules), and sets
`lastSeen` for that repo once every page touched by the range is checked. A range with no page affected just advances
`lastSeen`.

Reference pages in the code repos are their owners'. When a commit changes behaviour that a reference page in its own
repo describes and the page did not change in the same commit, do not edit it: send the owner (ListAgents, then
SendMessage: Viking Server, Viking Client, Nornir: General, Sam2Trainer's session) the page, the commit, and the
mismatch in one message, record it in `reportedMismatches`, and check it again at the next daily report.

## 3. Move (old site → umbrella)

A topic in `source/reference/what-lives-where.md` that belongs on the umbrella (tutorial, how-to, explanation, a topic
documented twice). One topic per wake, in one change across repos:

1. write the umbrella page (rewritten to this site's standard, not copied),
2. remove the old page(s) and leave a one-line link to the new URL in their place (a stub page or a toctree entry),
3. move its row in what-lives-where to "Moved to this site",
4. commit each repo by path, naming the counterpart commits; push the code repo first, then `$SITE`.

Ask the owner first when the old file changed today (SKILL.md Scope).

## 4. Build-out backlog

Ordered. Each item is one or more wakes; mark it in `backlogDone` when its pages are live.

**First, from what users actually ask** (Slack, review site, issues; survey of 2026-12-05). These outrank the
numbered items below:

- A. **Connect to a volume and troubleshoot login** (how-to): the most frequent support topic; exact error table;
  how to report a problem (paste the text, Viking version, volume and server).
- B. **Draw outlines: Pen Mode and segmentation** (how-to): Pen Mode, `*`, accepting, resegmenting, simplifying.
- C. **Keyboard shortcuts and rebinding** (reference, Viking client; where it publishes depends on the Viking
  reference decision).
- D. **Export annotations** (how-to): CSV of a cell's child structures, OData, other formats (item 14).
- E. **Answer review-site questions** (how-to): each question type, what each answer changes, reading the overlay.
- F. **What's new in Viking** (reference): the user changelog published, linked from Help > Change Log.
- G. **Structure types and allowed links** (reference): which types may link to which (users hit refusals).

**Next, from the coverage audit** (2026-12-05):

- H. **Annotation data model** (explanation): structures, locations, links and what each means in the tissue.
- I. **View the CMP channels** (how-to): show the light-microscopy molecular channels over the EM in Viking.
- J. **Analyse a cell's network** (tutorial): from one cell to its partners and a network file you can analyse.
- K. **Share a location** (how-to): Ctrl+C / Ctrl+G positions, location numbers, bookmarks, `viking://` links.
- L. **Capture images and frames** (how-to): blocked until we know which released build has working Export Frames and
  Export Tiles.
- M. **Accuracy, limits and citing** (explanation): blocked on James's wording.
- N. **Segmentation assist** (explanation): blocked on the Sam2Trainer owner's current model and metrics.
- O. **CMP and light-microscopy path** (explanation): blocked on CMP test data from Nornir: General.
- P. **Trace a cell and mark a synapse** (how-to; = item 7): blocked on a write-capable demo volume.
- Q. **Pulled Viking stubs** (`deployment/accounts_and_tokens.rst`, `ports_and_remote_access.rst`):
  `pull_reference.py` already marks them orphan and drops them from the toctrees, but Viking dev
  `deployment/index.rst` still links to them; ask Viking to link the umbrella pages and delete the stubs.

1. **Glossary** (reference): section, tile, mosaic, transform, `.stos`, volume, downsample, structure, location,
   location link, synapse, gap junction, CMP, annotation, StosGroup. One or two lines each, defined once; pages link
   terms to it. Each entry also lists what peer tools call the same thing ("Also called": CATMAID, webKnossos,
   Neuroglancer, VAST, common EM and image-registration usage; web search to confirm). Those mappings live only in
   the glossary. When our term differs from the common one, or one of ours means something different elsewhere, add
   a `termFlags` entry and send James (Questions) the term, where we use it (count of code and doc uses), the common
   term, and a proposed fix (keep and map, rename in docs only, or rename in code with a migration plan). Never
   rename on our own: a term used pervasively in code is confusing to change.
2. **What a Nornir pipeline does** (explanation, plus media): per-stage before/after figures for the TEM path (import,
   prune, mosaic, blob filter, slice-to-slice, refine, slice-to-volume, assemble) rendered from
   `nornir-testdata` by a script in `$SITE/media/scripts/`; then one captioned clip per pipeline.
3. **C4 context and container pages** (explanation/architecture): who uses the system and which containers exist
   (Nornir build appliance, dashboard, proxy, Identity, annotation, segmentation, IIS legacy services, Viking client).
   Generated diagrams; container boxes link to each repo's component page. Check against `connectomes-deploy`
   `stacks.psd1` and the improve loops' dependency graphs.
4. **Accounts and tokens** (how-to): merge Nornir's and Viking's `deployment/accounts_and_tokens.rst` (track 3).
5. **Ports and remote access** (reference): merge the two `ports_and_remote_access.rst` (track 3).
6. **Tutorial: first Viking session on RC1**: install, open RC1, move through sections, find a cell, read its
   annotations. Needs screen recording (decision before the first one).
7. **How-to: trace a cell and mark a synapse in Viking**: one short captioned clip per command (VikingAU or UI
   automation, captured with ffmpeg).
8. **Export how-tos** (move Viking `export/` pages): OData in Excel or Python, morphology and network export.
9. **Nornir explanation pages** (move `overview_alignment_theory.rst`, `concepts.rst`) onto the umbrella.
10. **Entry pages by role** (landing): scientist, annotator, operator, developer; each the shortest path for that
    role, linking the pages it needs in order.
11. **"Report a problem" link** on every page: a pre-filled GitHub issue on connectomes-docs (page URL and title in the
    issue body).
12. **Accessibility check in CI:** pa11y-ci (or axe) over the built site in `.github/workflows/site.yml`; fail on new
    WCAG AA problems. (James approved CI changes for this, 2026-12-05.)
13. **Version stamp:** every page's front matter `checked:` names the Viking and Nornir versions (and date) it was
    verified against; the theme shows it under the title. The freshness track refreshes it.
14. **Export check** (how-to plus findings): export RC1 annotations and open them in Python (pandas), CSV, SWC
    readers and Neuroglancer; document what works, report what does not to the owner.
15. **Error message catalogue** (reference, by area): the error strings users can see (grep the code), each with
    cause and fix in a troubleshooting table; unclear messages become usability proposals.
16. **Root files browsers and crawlers ask for** (from the first 404 summary, 2026-12-05): `favicon.ico` (scripted
    from a site icon; `html_favicon`), `sitemap.xml` (sphinx-sitemap, once robots.txt allows indexing), and
    `/.well-known/security.txt` (done 2026-12-05, James #138: GitHub private vulnerability report on Viking;
    renew its `Expires:` before 2027-12-05 in a weekly audit).
    **Indexing** (James, 2026-12-05: "Not until you consider the site complete. Wait a few days"): robots.txt keeps
    `Disallow: /` until the backlog is done and the site has been stable a few days; then switch to `Allow: /` with
    the sitemap and tell James.
17. **Proposal, not a page:** Viking's reference has no current published site (`gh-pages` dates from 2016). Raise a
    decision with options (build Viking's reference into the umbrella under `/reference/viking/`, or publish it from
    Viking dev by CI) before item 6 links to it.

New items: a page any agent asks for, a gap found by the audit, a question users ask in Slack or on the review site.
Append them here (this file is the loop's to edit) with a one-line reason.

## 5. Media

A figure, animation or movie whose generating script or inputs changed (`media/manifest.json` hash differs), or a
page that would explain better with one (a concept with no figure, a command with no clip). Media rules: gates.md
Media.

## 6. Usability (advocate for the user)

Writing and checking pages is when the loop meets the tools as a user would. Every implementer records what made a
page hard to write in `usability` (ledger), and the scout picks one finding per usability wake (at most one wake in
four, and whenever a finding blocks a page):

- **Inconsistent arguments:** one idea with different flag names, spellings, units, defaults or volume names across
  Nornir pipelines, `stack.ps1`, VikingAU, Viking settings and server configs.
- **Inconsistent configuration:** containers or stacks that set hosts, ports, certificates, data paths or secrets in
  different ways where one way would do (compare compose files and `connectomes-deploy` `stacks.psd1`).
- **Extra steps and unused options:** a step every user repeats that could be automatic, an option with one sensible
  value, a choice users never make in practice (check the TEM scripts, deploy run envs, Slack and review-site
  questions for what people actually use).
- **Accessibility:** jargon with no glossary entry, a figure with no alt text, a movie with no still fallback or
  captions, colours that fail for colour-blind readers, a page unusable on a phone, an error message that does not
  say what to do.
- **Colour-blind-unfriendly UI:** any tool UI (Viking structure-type colours and overlays, selection and highlight
  colours, the build dashboard, the segmentation galleries, Pyre) where meaning rests on red/green or other confusable
  hues. Check screenshots with a colour-vision-deficiency simulation (deuteranopia, protanopia, tritanopia, e.g.
  Machado 2009 matrices in a script). Propose a fix that can be enabled without changing the default for others: a
  colour-blind palette setting (Okabe-Ito or viridis-family), shape, pattern or label cues alongside colour, higher
  contrast outlines. James approved a colour-blind mode in every
  tool (2026-12-05: "Just have a color-blind mode, and we'll fix it if user's complain. Don't prompt me every time."):
  send the proposal to the owner only, never as a decision.

### Fresh-user runs

Run every tutorial through to success, as a new user would: start from nothing in a clean environment (a fresh
container, a new Windows user profile or VM; never James's own setup), follow the page exactly as written, and
reach the outcome it promises. Fix the page (or report the code problem to its owner) and run again until it
succeeds end to end. Time it and count the steps from zero to the outcome (first-run step count); every stall,
unclear step, missing prerequisite or confusing option becomes a page fix or a usability finding.

- Each tutorial is run once to success; a new tutorial counts as done only after that run.
- Re-run a tutorial when the code it relies on changes: a commit in its `sources:` since the heads recorded in
  `freshRuns` for that tutorial.
- At most one fresh-user run per day; a failing tutorial outranks a new one.

### Real questions

At each daily report, read what users actually asked since `questionsReadAt`: Slack (#ai, #ai-requests, #betatest,
read only), the review-site inbox (`D:\Docker\Logs\review-kit\dispatcher-inbox.log`), the `jamesra/nornir-review`
issues and connectomes-docs issues. A question the docs answer gets a link back (by its owner, not the loop, in
Slack); a question they don't becomes a backlog line or an FAQ/troubleshooting entry. Ask HypV1 (by SendMessage) for
a weekly summary of the docs site's 404 paths with counts (paths only, no IPs or user data); a path people request
that does not exist becomes a redirect or a page. Ignore hits from the loop's own live-page polling (15 s apart, right after a
push).

The loop changes no code. A usability wake writes one proposal (what, where, the simpler form, who it helps, the
evidence) and sends it to the owning agent; a proposal that removes or changes an option or user-visible behaviour
also becomes a decision for James (Questions), since he decides options. Meanwhile the page documents the simplest
working path, puts rare options in reference, and names the rough edge plainly. Fixes inside the docs themselves
(accessibility of pages, figures and movies) are ordinary candidates in tracks 2-5.

## 7. Audit (weekly)

Every 7 days (`lastAuditAt`): run every command and example on the umbrella that can run on this host, re-screenshot
every diagram at 768, 1024 and 1280 px (and check 420 px for errors only), compare what-lives-where with both old sites' toctrees (a page on neither list is a
finding), spot-check five reference pages in the code repos against their code, check the 404 summary and the open
`termFlags`, and re-run the colour-vision simulation on every figure and movie on the site. Each finding becomes a candidate,
a `reportedMismatches` entry, or a backlog line. The audit wake itself publishes only fixes it can finish in the time
box.
