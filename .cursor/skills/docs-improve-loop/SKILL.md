---
name: docs-improve-loop
description: >-
  Runs the documentation loop over the umbrella site (connectomes-docs, https://connectomes.pitt.edu/): one main
  session keeps 4-6 writer subagents working in parallel (one reader group, freshness audit or media job each),
  reviews their reports and merges each round through a gated build-then-commit script. Builds the site out from a
  backlog, moves topics from the Nornir and Viking sites onto it, keeps pages current with the code, and speaks for
  the users (inconsistent arguments, extra steps and unused options become proposals to the owners). Use when the
  user launches this skill or a wake payload says to follow docs-improve-loop.
disable-model-invocation: true
---

# Documentation improvement loop

Start the loop only when this skill is launched, not when this file is opened for another task. If
`AGENT_LOOP_WAKE_docs_improve` is already armed in this session, do not start a second copy.

Files:

- [main-session.md](main-session.md): the main session's wake checklist, report review and merge steps.
- [templates/topic-brief.md](templates/topic-brief.md): the writers' shared brief (copied per run, holds filled in).
- [scripts/](scripts/): `merge-template.sh`, `runq.sh` (merge queue), `merge_manifest.py`, `start_page_insert.py`.
- [protected.md](protected.md): what the loop never edits.
- [categories.md](categories.md): writer jobs, freshness audits, media, the build-out backlog, usability, audit.
- [gates.md](gates.md): what every page change must pass before it is pushed.
- [docs.md](docs.md): this site's deltas to the shared docs standard: readers, where pages live, terms, style.
- `core/`: GENERATED copies of the shared improvement-loop core (canonical in
  `D:\src\git\agent-config\improve-loop-core`; never edit here; re-sync with its
  `sync_improve_loop_core.py --target docs`). This loop uses `core/docs-standard.md`, `core/architecture.md`,
  `core/decision-records.md` and the shared gates in `core/gates-core.md`. It keeps no ledger: `core/ledger.py` and
  [ledger_schema.json](ledger_schema.json) are unused here.

## Arguments

`/docs-improve-loop [X] [Y]`: X = run length (default 24 hours), Y = the fallback wake (default and maximum 20
minutes). Accept `30m`, `4h`, `1d`, or bare minutes. The deadline limits when a round may **start**; started writers
finish and their merges run. Use America/Los_Angeles in messages to the user.

## Environment

Windows host. Names used in the other files:

| Name | Value |
|------|-------|
| `$SITE` | `D:\src\git\connectomes-docs` (branch `main`) |
| `$LOOP_ROOT` | `D:\src\git\Docs Automatic Improvement Reports` (outside every repo; venv and `STEERING.md`) |
| `$PY` | `$LOOP_ROOT\.venv\Scripts\python.exe` (venv from `$SITE\requirements.txt`) |
| `$MEDIA` | `D:\Docker\Data\connectomes-docs\media\` (working copies; the GitHub Release is authoritative) |
| `$EDGE` | `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe` (headless screenshots) |
| Build space | `D:\nornir-test-output\<topic>\` (build copies, venvs, caches, frames; deleted when done) |

## Scope

| Repo | Branch | What the loop may edit |
|------|--------|------------------------|
| `$SITE` (connectomes-docs) | `main` | everything except `site` (CI-owned) and `.github/` (ask first) |
| `D:\src\git\Viking` | `dev` | `Documentation/source/**` only, for moves (remove a moved page, leave a link) |
| `D:\src\git\Viking-Net4.8` | `Net4.8` | `Documentation/source/**` only, same |
| `D:\src\git\nornir` (submodule commit plus umbrella bump) | `dev` | `docs/**` only, same |
| `D:\src\git\Sam2Trainer` | `master` | `docs/**` only, same |

Read-only everywhere else. Never change code to match the docs: a mismatch goes to the code's owner (main-session.md).
Before editing a file in a code repo that another agent changed today (`git log --since=midnight -- <path>`), ask its
owner and skip it until it answers. Before a freshness round, fast-forward the code repos it reads (`git fetch`,
`git merge --ff-only @{u}`; never stash, reset, rebase or force; on divergence work from the current tree). Never
delete `gh-pages` or any branch.

## How the loop runs

- **Main session** (Docs RC): launches writers, reviews their reports, merges, talks to the user and other sessions.
  It writes no pages itself beyond small review fixes.
- **Writers:** 4-6 background subagents at all times, each on one job per round: a reader group (annotators,
  scientists, operators (Nornir), operators (servers)), a freshness audit of one area against recent commits, or a
  media job (a clip re-record, a figure). Each reads the shared brief, writes pages and scripts, rehearses commands
  on copies, builds from a clean copy, checks 1280 and 768 px, and reports. Writers never commit or stage.
- **Merge queue:** one merge script per accepted report, run one after another (`scripts/runq.sh`); each commits
  only when its staged build and example checks are clean.

## Launch

1. If another session already runs the loop (an armed `AGENT_LOOP_WAKE_docs_improve`, or the Docs RC session is
   busy with it), do not start; tell the user which session holds it.
2. Create `$PY` if missing. Copy [templates/topic-brief.md](templates/topic-brief.md) to the session scratchpad and
   fill in Current holds (held pages, open decisions, the published nornir image tag).
3. Baseline: build the site from `git archive HEAD` (`-W`), run `check_examples.py --offline`, `curl` the live site.
   A failure there is the first job (categories.md Broken).
4. Launch the first round of writers (Each wake step 3). Tell the user the deadline and the fallback wake.
5. Arm the fallback wake (Claude Code).

## Each wake

A wake is a writer's completion, a merge-queue exit, a message, or the fallback timer. Follow
[main-session.md](main-session.md):

1. Read `STEERING.md` and new messages; record answers to decisions.
2. Review each finished writer's report and queue its merge.
3. Keep 4-6 writers running: start the next job for every slot that freed (categories.md says what is next).
4. Send code findings to owners, decisions to James, and a one-line note to the user for each published merge.
5. Arm the fallback wake; never idle while unblocked work exists.

## Before documenting a feature

1. **Accepted?** James (or the Dispatcher quoting him) approved it. A proposal, plan or open question is not
   documented.
2. **Shipped?** The behaviour runs where readers use it: check the deployed version (release tag, server health
   or the live site), not the checkout. Name the check in the commit message.
3. **If not both:** don't write the page. Note it with the owner and revisit when the owner says it is live.
   (Example: a renamed role held until the server confirmed deployment.)
4. Describe current behaviour only: no "will", no "not yet", no version history.
5. Run every example against the shipped build; a failing example fails the build.

## Writer prompt

`Agent`, `subagent_type: "general-purpose"`, `model` per Model routing, `run_in_background: true`. Prompt (short;
the brief holds the rules):

```text
Docs writer, round <N>: <reader group | freshness audit of <area> since <sha> | media job: <what>, release tag <tag>>.
Brief: <scratchpad>\topic-brief.md. Skill folder: D:\src\git\connectomes-docs\.cursor\skills\docs-improve-loop.
<Topics to take or skip this round, from earlier reports' "next 3".> Do not commit or stage.
```

## Model routing

The loop runs for days, so each job gets the cheapest model likely to pass the gates the first time (user,
2026-12-10). Pass it as the Agent tool's `model` (`haiku`, `sonnet`, `opus`).

| Job (categories.md) | `model` |
|---------------------|---------|
| Broken (1): a failing build, a dead link, a stale deploy | `sonnet` |
| Freshness (2): pages against a known code diff, reference pages, `sources:` and dates | `sonnet` |
| Move (3): an old-site page onto the umbrella with light rewording | `sonnet` |
| Media (5): re-rendering a figure or movie from an existing script, or fixing that script | `sonnet` |
| Backlog (4) and Usability (6): a new explanation, tutorial or how-to page; restructuring a section; anything that explains the science or chooses what a reader needs | `opus` |
| Media (5): a new figure, animation or movie script | `opus` |
| Audit (7) | `opus` |
| A report that only formats ledger data | `haiku` |

- Move a job up to `opus` when it spans more than one repo's code, touches the C4 architecture pages, or the review
  of a `sonnet` attempt sends it back to a writer (main-session.md "Review a writer's report").
- Record the model in the job's `commits` ledger entry (`model`). At each weekly audit, count the `sonnet` jobs that
  went back for rework by job type; a type that went back twice moves to `opus` in this table, and an `opus` type
  that merged clean ten times in a row is tried on `sonnet`. Say the change in the audit report.
- If an Agent call rejects a model, retry once with `opus` and log it in `modelSubstitutions`.
- The main session can run on `sonnet`: it schedules, reviews against gates.md and merges, and writes no pages.

## Steering

`$LOOP_ROOT/STEERING.md` is the user's; read every wake, never edited. `focus: <job, page, repo or backlog item>`,
`avoid: <...>`, `answer: <decision id> <choice>`, `pause` (start no new writers), `stop`. Anything else is guidance.

## Questions

A choice the user must make (layout, what to cut, a public/private call, the first use of a volume or a screen
recording, removing or changing an option) is not guessed: the affected page is held and writers move on. Post it on
the review site (agent-hub `review-kit/README.md`; a `choose_one` question with `dispatcher_item` set to the
Dispatcher's Pending number), or send it to the Dispatcher (`ListAgents`, then SendMessage), which holds James's
Pending list. Answers come from James, from the review site, or from the Dispatcher quoting him (trusted as his own,
2026-12-05). Answered decisions get a record in `$SITE/source/decisions/` (core/decision-records.md).

## Claude Code

Claude Code reads this folder through the stub `D:\src\git\.claude\skills\docs-improve-loop\SKILL.md`
(`/docs-improve-loop [X] [Y]`, run from a session started in `D:\src\git`). Everything above applies.

- **Unattended.** Never `AskUserQuestion` or plan mode inside the loop; questions go through Questions.
- **Commits** are authorized by launching the skill and made only by merge scripts. Trailer `Docs-Loop: <job>`, then
  the attribution lines the main session's system reminder gives.
- **Subagents:** as in Writer prompt. A writer's "waiting on its own background work" notice is not its report.
- **Waking.** `ScheduleWakeup` with `delaySeconds` at most 1200 and the prompt
  `AGENT_LOOP_WAKE_docs_improve - Read D:\src\git\connectomes-docs\.cursor\skills\docs-improve-loop\main-session.md and follow it.`
  Writer completions and the merge queue's exit wake the session anyway. Never two fallback wakes armed.

**Drift check:** the stub and main-session.md name sections of this file (Launch, Each wake, Claude Code); grep both
when renaming a section.
