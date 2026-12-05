---
name: docs-improve-loop
description: >-
  Runs a timed documentation loop over the umbrella site (connectomes-docs, https://connectomes.pitt.edu/) and the
  Nornir, Viking, Viking-Net4.8 and Sam2Trainer docs it maps: one finished, verified, published page change per
  wake. Builds the site out from a backlog (tutorials, how-tos, explanation, glossary, C4 pages, scripted figures and
  movies), moves topics from the old sites onto the umbrella, and keeps every page current with the code by
  checking each page's sources against new commits. Acts as the users' advocate: inconsistent arguments
  or configuration, extra steps and unused options become proposals to the owners. Use when the user launches this skill or a wake payload says to
  follow docs-improve-loop.
disable-model-invocation: true
---

# Documentation improvement loop

Start the loop only when this skill is launched, not when this file is opened for another task. If
`AGENT_LOOP_WAKE_docs_improve` is already sleeping in this session, do not start a second copy.

Files (each subagent reads only its own, see Each wake; prompts carry the skill folder and ledger paths, never file
bodies):

- [main-session.md](main-session.md): wake playbook for the **main** session only; after launch, main reads nothing
  else here.
- [protected.md](protected.md): what the loop never edits.
- [categories.md](categories.md): the tracks (build-out, freshness, move, media, audit), their candidates, and the
  build-out backlog.
- [gates.md](gates.md): what every page change must pass before it is pushed.
- [docs.md](docs.md): this loop's deltas to the shared docs standard: readers, where pages live, terms, style.
- [ledger_schema.json](ledger_schema.json): the ledger's top-level keys and the extra keys `brief` prints.
- `core/`: GENERATED copies of the shared improvement-loop core (canonical in
  `D:\src\git\agent-config\improve-loop-core`; never edit here; re-sync with its
  `sync_improve_loop_core.py --target docs`, `--check` reports drift):
  - [core/docs-standard.md](core/docs-standard.md): Diátaxis reader model, Where pages go, rules for every page.
  - [core/architecture.md](core/architecture.md): C4 levels; context and container pages are this site's.
  - [core/decision-records.md](core/decision-records.md): record format; this loop writes records for its own
    answered decisions in `connectomes-docs/source/decisions/`.
  - [core/gates-core.md](core/gates-core.md): the shared gates; [gates.md](gates.md) says which apply to docs.
  - [core/ledger.py](core/ledger.py): the only way to read or edit the ledger.

## Arguments

`/docs-improve-loop [X] [Y]`: X = run length (default 24 hours), Y = sleep after each wake (default 20 minutes).
Accept `30m`, `4h`, `1d`, or bare minutes. Deadline = launch time + X. Use America/Los_Angeles in messages to the
user. The deadline limits when a wake may **start**; a started wake finishes and publishes its change.

## Environment

Windows host only (`environment: windows`). Names used in the other files:

| Name | Value |
|------|-------|
| `$SITE` | `D:\src\git\connectomes-docs` (branch `main`) |
| `$PY` | `$LOOP_ROOT\.venv\Scripts\python.exe`, created at launch from `$SITE\requirements.txt` |
| `$LOOP_ROOT` | `$env:DOCS_LOOP_ROOT`, else `D:\src\git\Docs Automatic Improvement Reports` (outside every repo) |
| `$MEDIA` | `D:\Docker\Data\connectomes-docs\media\` (working copies; the GitHub Release is authoritative) |
| `$EDGE` | `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe` (headless screenshots) |
| Shell | PowerShell; Git Bash only for the fallback sleeper |
| Decision alert | Windows toast from PowerShell, plus a message to the Dispatcher (Questions) |

One runner: the ledger's `runner` holds `{ host, startedAt, heartbeatAt, sleeperShellId }`. At launch, if another
runner's heartbeat is newer than `max(3 * Y minutes, 30 minutes)`, do not start; tell the user which runner holds it.

## Scope

Write access, each on its branch, committed by path, pushed when green:

| Repo | Branch | What the loop may edit |
|------|--------|------------------------|
| `$SITE` (connectomes-docs) | `main` | everything except `site` (CI-owned) and `.github/` (ask first) |
| `D:\src\git\Viking` | `dev` | `Documentation/source/**` only, for moves (remove a moved page, leave a link) and fixes in pages it owns |
| `D:\src\git\Viking-Net4.8` | `Net4.8` | `Documentation/source/**` only, same |
| `D:\src\git\nornir` (submodule commit plus umbrella bump) | `dev` | `docs/**` only, same |
| `D:\src\git\Sam2Trainer` | `master` | `docs/**` only, same |

Read-only everywhere else (code, configs, compose files, `connectomes-deploy`). Never change code to match the docs:
a mismatch in a reference page is reported to its owner (categories.md Freshness). Before editing a file in a code repo
that another agent changed today (`git log --since=midnight -- <path>`), ask its owner by SendMessage and skip the
candidate until it answers. Never delete `gh-pages` or any branch.

## Sync from the remote

The scout runs Sync every wake (main once at Launch): in each repo above and `D:\src\git\connectomes-deploy`,
`git fetch origin` then `git merge --ff-only @{u}` on the checked-out branch; nornir also fetches submodules the same
way, never `git submodule update`. Fast-forward only; on divergence or local edits in the way, work from the current
tree and record `{repo, reason, date}` in `syncSkips`. Never stash, reset, rebase or force. Record each repo's
fetched head in `lastSync`.

## Time box

About 45 minutes per wake. A candidate that has not cleared the gates by then is reverted (nothing pushed), added to
`deferred` with why, and the wake ends. Movie or figure renders get their own cap (15 minutes per script run).

## Launch

1. Check the one-runner rule. Use the dynamic local schedule with sentinel `AGENT_LOOP_WAKE_docs_improve`; never arm
   a fixed repeating sleeper.
2. Create `$LOOP_ROOT`, `.loop/ledger.json` and `STEERING.md` if missing. An earlier run's ledger (`stop` true, or no
   `runner` and its deadline passed) is renamed `.loop/ledger.<startedAt date>.json`; the new one copies only
   `pageSources`, `lastSeen`, `deferred`, `proposals`, `reportedMismatches`, `backlogDone`, `lastAuditAt` and open
   `decisions`. Run Sync.
3. Create `$PY` (a venv from `$SITE\requirements.txt`; Sphinx's own `linkcheck` builder needs nothing more). Record
   the build, linkcheck and screenshot commands in `toolCommands`.
4. Baseline: build the site (`-W`), run `linkcheck`, `curl` the live site, and record failures in `baselineFailures`.
   Build `pageSources` (categories.md Freshness) and set `lastSeen` to each repo's current head if it is empty.
5. Run one wake immediately. Tell the user the deadline, the interval, and that `STEERING.md` is read every wake.
6. Arm the next wake (Claude Code section).

## Each wake

Main only schedules, relays and talks to the user, per [main-session.md](main-session.md). All work runs in fresh
`general-purpose` subagents, foreground, one at a time; each gets only the skill folder path and the ledger path.

1. Main: read the payload; record chat decision answers into the ledger.
2. **Scout** (reads SKILL.md, protected.md, categories.md, docs.md, the ledger, `STEERING.md`). Prompt exactly:
   `Run the scout step of skill docs-improve-loop. Skill folder: <path>. Ledger: <path>.` In order:
   1. Sync; refresh `runner.heartbeatAt`; check the last push's CI run and the live site (categories.md Broken);
   2. `core/ledger.py <ledger> brief`;
   3. on `stop`, a wake starting after the deadline, or `emptyWakes` reaching 3: write the `final` report, set `stop`,
      stop. On `pause`, end the wake;
   4. 24 hours after `lastReportAt`: write the `daily` report; 7 days after `lastAuditAt`: the next candidate is the
      weekly audit (categories.md Audit);
   5. otherwise pick one candidate in the priority order of categories.md and write it to `candidate`: track, pages,
      repos, sources, one-paragraph plan, risk `low` or `high`. Edit nothing.
   Return only:
   ```text
   candidate: <track: page or topic | none: why>
   risk: low | high
   decisions: none new | <ids>
   report: none | <path>
   stop: yes | no | pause
   ```
3. **Implementer** (reads SKILL.md Scope and Time box, protected.md, gates.md, docs.md, core/docs-standard.md, the
   ledger, and the source files the candidate names). Prompt exactly:
   `Run the implement step of skill docs-improve-loop for the candidate in the ledger. Skill folder: <path>. Ledger: <path>.`
   Writes the change, passes gates.md, records anything that made the page hard to write in `usability`
   (categories.md Usability), commits and pushes, confirms CI and the live page, updates the ledger
   (`commits`, `pageSources`, `lastSeen`, `backlogDone`), clears `candidate`. Return only:
   ```text
   outcome: <repo sha + summary + live URL | why nothing passed>
   decisions: none new | <ids>
   messages: none | <owner: one line each>
   ```
4. **Reviewer, high risk only** (reads gates.md and docs.md; gets the commit and the live URL, not the implementer's
   reasoning). Prompt: `Review commit <sha> in <repo> against the gates in <skill folder>. Check every factual claim
   against the code or the cited paper. Report problems only.` On a problem, one follow-up implementer run
   (`Follow-up after review of <sha>. Skill folder: <path>. Ledger: <path>.`) or a revert.
5. Main: post only for a published change (one line with its live URL), a new decision, or a stop; arm the next wake.

## Steering

`$LOOP_ROOT/STEERING.md` is the user's; read every wake, never edited. `focus: <track, page, repo or backlog item>`,
`avoid: <...>`, `answer: <decision id> <choice>`, `pause`, `stop`. Anything else is guidance.

## Questions

A choice the user must make (layout, what to cut, a public/private call, the first use of a volume or recording the
screen) becomes a `decisions` entry with options; the loop moves on to another candidate. Main sends the question to
the Dispatcher (`ListAgents`, then SendMessage to `Dispatcher`), which holds the user's Pending list, and raises the
toast. Answers come from the user in chat, from the Dispatcher quoting the user (the user said to trust the
Dispatcher's requests as his own, 2026-12-05), or from `STEERING.md`; record `answerSource` and `answerQuote`.
Answered decisions get a record in `$SITE/source/decisions/` (core/decision-records.md).

## Ledger

`$LOOP_ROOT/.loop/ledger.json`, edited only with `$PY -I <skill folder>/core/ledger.py <ledger> <command>` (`brief`,
`keys`, `get`, `set`, `append`, `incr`, `update`, `upsert`, `remove`, `unset`). Add a top-level key here and in
[ledger_schema.json](ledger_schema.json) before writing it.

```json
{
  "startedAt": "", "deadline": "", "intervalMinutes": 20, "nextWakeAt": null, "stop": false,
  "environment": "windows", "runner": {}, "toolCommands": {}, "baselineFailures": [],
  "wakeCount": 0, "wakesSinceCompact": 0, "compactSummary": "", "emptyWakes": 0, "lastTrack": "",
  "candidate": { "track": "broken|freshness|move|build-out|media|usability|audit", "pages": [], "repos": [], "sources": [],
                 "plan": "", "risk": "low|high" },
  "commits": [{ "repo": "", "sha": "", "track": "", "pages": [], "liveUrl": "", "summary": "", "risk": "",
                "models": {}, "review": "" }],
  "pageSources": { "<page path>": ["<repo>:<path glob>"] },
  "lastSeen": { "<repo>": "<sha>" },
  "backlogDone": [],
  "usability": [{ "kind": "arguments|config|steps|accessibility", "where": "", "finding": "", "proposal": "",
                  "owner": "", "sentAt": null, "decision": null, "resolvedSha": null }],
  "freshRuns": [{ "tutorial": "", "at": "", "result": "success|failed", "heads": {}, "steps": 0, "minutes": 0,
                 "findings": [] }],
  "termFlags": [{ "term": "", "ours": "", "common": "", "uses": 0, "proposal": "", "sentAt": null, "decision": null }],
  "questionsReadAt": null,
  "reportedMismatches": [{ "page": "", "owner": "", "mismatch": "", "sentAt": "", "fixedSha": null }],
  "deferred": [], "proposals": [],
  "decisions": [{ "id": "", "question": "", "options": [], "askedAt": "", "answer": null, "answerSource": null,
                  "answerQuote": null, "record": null }],
  "lastAuditAt": null, "lastSync": {}, "syncSkips": [], "modelSubstitutions": [],
  "lastReportAt": null, "reports": []
}
```

Reports go in `$LOOP_ROOT` as `<YYYY-MM-DD_HHMM>_<daily|final|requested>.md`: pages published (live URLs),
mismatches reported and whether fixed, open decisions, deferred items, backlog progress.

## Claude Code

Claude Code reads this folder through the stub `D:\src\git\.claude\skills\docs-improve-loop\SKILL.md`
(`/docs-improve-loop [X] [Y]`, run from a session started in `D:\src\git`). Everything above applies.

- **Unattended.** Never `AskUserQuestion` or plan mode inside the loop; questions go through Questions.
- **Commits** are authorized by launching the skill. Trailer `Docs-Loop: <track>`, then the attribution lines the
  session's system reminder gives.
- **Subagents:** `Agent`, `subagent_type: "general-purpose"`, foreground, no `effort`, prompts exactly as in Each wake,
  `Skill folder:` = `D:\src\git\connectomes-docs\.cursor\skills\docs-improve-loop`.
- **Waking.** Preferred: `ScheduleWakeup` (under `/loop` dynamic mode) with `delaySeconds: <Y*60>` and the prompt
  `AGENT_LOOP_WAKE_docs_improve - Read D:\src\git\connectomes-docs\.cursor\skills\docs-improve-loop\main-session.md and follow it. Ledger: <ledger>.`
  Otherwise one `run_in_background` Bash call `sleep <Y*60>; echo 'AGENT_LOOP_WAKE_docs_improve {"prompt":"Follow skill docs-improve-loop.","deadline":"<ISO-8601>","intervalMinutes":<Y>}'`,
  its shell id in `runner.sleeperShellId`. Never two wakes armed.

| Role | `model` | When |
|------|---------|------|
| Scout, reports | `sonnet` | |
| Low-risk implementer | `sonnet` | freshness fixes, link fixes, what-lives-where rows, glossary entries, a page with no new scientific claim |
| High-risk implementer | `opus` | new explanation or tutorial pages, any scientific claim, moves that delete a page from an old site, media scripts, C4 pages |
| Reviewer (high risk only) | `fable` | fallback `sonnet`, recorded in `modelSubstitutions` |

**Drift check:** the stub and main-session.md name sections of this file (Launch, Each wake, Claude Code); grep both
when renaming a section.
