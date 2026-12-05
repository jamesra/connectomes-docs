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

1. **Glossary** (reference): section, tile, mosaic, transform, `.stos`, volume, downsample, structure, location,
   location link, synapse, gap junction, CMP, annotation, StosGroup. One or two lines each, defined once; pages link
   terms to it.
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
10. **Proposal, not a page:** Viking's reference has no current published site (`gh-pages` dates from 2016). Raise a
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

The loop changes no code. A usability wake writes one proposal (what, where, the simpler form, who it helps, the
evidence) and sends it to the owning agent; a proposal that removes or changes an option or user-visible behaviour
also becomes a decision for James (Questions), since he decides options. Meanwhile the page documents the simplest
working path, puts rare options in reference, and names the rough edge plainly. Fixes inside the docs themselves
(accessibility of pages, figures and movies) are ordinary candidates in tracks 2-5.

## 7. Audit (weekly)

Every 7 days (`lastAuditAt`): run every command and example on the umbrella that can run on this host, re-screenshot
every diagram at 1280 and 420 px, compare what-lives-where with both old sites' toctrees (a page on neither list is a
finding), spot-check five reference pages in the code repos against their code. Each finding becomes a candidate,
a `reportedMismatches` entry, or a backlog line. The audit wake itself publishes only fixes it can finish in the time
box.
