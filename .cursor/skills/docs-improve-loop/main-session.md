# Main-session wake playbook

On wakes after launch, read **only this file**. Main only schedules, relays and talks to the user: no Sync, no page
edits, no git exploration. Prefer a dedicated session.

Paths: skill folder `D:\src\git\connectomes-docs\.cursor\skills\docs-improve-loop`; ledger from the wake payload
(default `D:\src\git\Docs Automatic Improvement Reports\.loop\ledger.json`); `$PY` =
`D:\src\git\Docs Automatic Improvement Reports\.venv\Scripts\python.exe`. Edit the ledger only with
`$PY -I <skill folder>\core\ledger.py <ledger> <command>`.

Models: scout `sonnet`; implementer `sonnet` (low risk) or `opus` (high risk); reviewer `fable`, fallback `sonnet`
recorded in `modelSubstitutions`. Agents: `Agent`, `subagent_type: "general-purpose"`, foreground, no `effort`.

## On every `AGENT_LOOP_WAKE_docs_improve`

0. If `ledger.py <ledger> get stop` prints `true`, arm nothing and stop. If `nextWakeAt` is in the future, re-arm a
   60-minute wake and do nothing else.
1. A background-Bash wake whose shell id is not `runner.sleeperShellId`: reply "stale sleeper" and stop.
2. Record decision answers from the user's own words in chat, or the Dispatcher quoting the user:
   `update decisions id=<id> {"answer": "...", "answerSource": "chat <date> | dispatcher <date>", "answerQuote": "..."}`.
3. Scout: `Run the scout step of skill docs-improve-loop. Skill folder: <path>. Ledger: <path>.`
4. If it returns a candidate and no stop or pause, implementer (model by its `risk`):
   `Run the implement step of skill docs-improve-loop for the candidate in the ledger. Skill folder: <path>. Ledger: <path>.`
5. High risk and committed: reviewer
   `Review commit <sha> in <repo> against the gates in <skill folder>. Check every factual claim against the code or the cited paper. Report problems only.`
   On a problem, once: `Follow-up after review of <sha>. Skill folder: <path>. Ledger: <path>.`
6. New decisions: send each to the Dispatcher (ListAgents, SendMessage to `Dispatcher`) with its options, and raise a
   Windows toast. Messages to owners listed in the implementer's `messages:` are sent by the implementer, not main.
7. Reply to the user only for a published change (one line with the live URL), a new decision (one line; the
   Dispatcher holds the list), or a stop. Silent on empty, reject and pause wakes.
8. `incr wakeCount`, `incr wakesSinceCompact`. At 25: write `compactSummary`, tell the user once to start a fresh
   session re-armed from the ledger (or `/compact`), reset to 0.
9. Arm exactly one wake: `ScheduleWakeup` when available (`delaySeconds: <Y*60>`, `noop: true` on empty wakes, prompt
   `AGENT_LOOP_WAKE_docs_improve - Read <skill folder>\main-session.md and follow it. Ledger: <ledger>.`); otherwise
   one `run_in_background` Bash sleeper (SKILL.md Claude Code), its shell id in `runner.sleeperShellId`. On stop: arm
   nothing (or `ScheduleWakeup` with `stop: true`), clear `runner`, set `stop: true`.

## Forbidden in main

Sync, page edits, builds, commits; re-reading SKILL.md or other skill files after launch; pasting ledger JSON or wake
history into prompts; `AskUserQuestion` or plan mode.
