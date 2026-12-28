# Main-session wake playbook

Paths: skill folder `D:\src\git\connectomes-docs\.cursor\skills\docs-improve-loop` (`$SKILL`); `$PY` =
`D:\src\git\Docs Automatic Improvement Reports\.venv\Scripts\python.exe`; the brief copy and merge scripts live in
this session's scratchpad (`$SP`).

## On every wake

1. `STEERING.md`: on `stop`, start no writers, let running ones and the queue finish, then stop arming wakes. On
   `pause`, start no writers this wake.
2. Answers (chat, review site, Dispatcher quoting James): update Current holds in `$SP\topic-brief.md`, release the
   page the answer unblocks, write the decision record.
3. Each finished writer: review its report (below), then queue its merge.
4. Fill the free writer slots up to 4-6 (SKILL.md Writer prompt). Pick from earlier reports' "next 3", the backlog
   (categories.md), a freshness audit of the area with the most commits since its last audit, or a media job. Don't
   give two writers the same page or area.
5. Tell the user, one line each: a published merge (subject + live URL), a new decision (the Dispatcher holds the
   list), a stop. Silent otherwise.
6. Arm one fallback wake (SKILL.md Claude Code), at most 1200 s.

## Review a writer's report

- Read every new or changed page (diff for edits). Check against gates.md, especially: held pages and items not
  linked (Current holds), public-safe (no secrets, tokens, private hostnames, internal IPs; example volumes only),
  no version history, names capitalized, `page-kind:` and `sources:`.
- Fix small problems yourself with Edit. A page that needs real rework goes back to a writer next round, or is
  dropped from this merge.
- Code findings (mismatches, broken commands, unclear errors, usability proposals): SendMessage to the owning session
  (`ListAgents` first; Viking Server, Viking Client, Nornir: General, Sam2Trainer), one message per owner with page,
  commit or file:line, and the mismatch. Proposals that change options or behaviour also go to James (SKILL.md
  Questions).
- Media: assign the release tag before the job starts (`media-<YYYY-MM-DD><letter>`, next free letter for the day);
  check the manifest objects carry it.

## Merge

1. Copy `$SKILL\scripts\merge-template.sh` to `$SP\merge<N>.sh` and fill it: `PATHS` (every page, start page, media
   script, and `media/manifest.json` when media is merged), the media block (`TAG`, `OUT`, `DIR`, `ENTRIES`) or an
   empty `TAG`, one `start_page_insert.py` call per start-page line from the report, the glossary and
   what-lives-where edits (made with Edit before queueing, their paths in `PATHS`), and the commit message with a
   unique subject, `Docs-Loop:` trailer and your own attribution lines.
2. Queue it after the previous merge: `bash $SKILL/scripts/runq.sh "<previous merge's commit subject>" $SP/merge<N>.sh`
   with `run_in_background`; `-` instead of a subject when nothing is queued. Several merges may share one queue
   call, in order.
3. On `NOT-COMMITTED`: unstage the paths it printed, fix the build or example failure, rerun the merge (the queue
   stops at a failed merge; restart it for the rest).
4. After a push: check the CI run (`gh run list -R jamesra/connectomes-docs -L 1`) and that the live site serves the
   new build (gates.md Commit and publish).

## Forbidden in main

Committing outside a merge script or `commit_checked.sh`; staging files by hand except to unstage after `NOT-COMMITTED`; stashing; idling
with free writer slots while unblocked work exists; `AskUserQuestion` or plan mode.
