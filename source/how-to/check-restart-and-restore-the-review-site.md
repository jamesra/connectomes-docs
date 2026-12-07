---
page-kind: how-to
sources:
  - agent-hub:stacks.psd1
  - agent-hub:review-kit/compose.yaml
  - agent-hub:review-kit/Dockerfile
  - agent-hub:review-kit/example.review-kit.run.env
  - agent-hub:review-kit/server/review_service.py
  - agent-hub:review-kit/server/store.py
  - agent-hub:review-kit/server/relay.py
  - agent-hub:review-kit/host-scripts/Watch-ReviewAnswers.ps1
  - agent-hub:.claude/skills/review-kit-service/SKILL.md
  - connectomes-deploy:lib/StackLib.ps1
  - "Read-only checks on the dev box, 2026-12-07: docker ps, docker inspect, the data folder listing, GET /api/types and /api/answers?latest=1&limit=1; the restore command was run against a scratch folder, not the live database"
---

# Check, restart and restore the review site

Keep the review site, where people answer the Nornir repair sessions' questions, running without losing an answer:
check it, restart it safely, and put its database back from the hourly snapshot.

How to answer questions is in [Answer volume review questions](answer-review-questions.md). This page is for the
person who runs the container.

```{note}
The checks below were run on the dev box on 2026-12-07. The restart was **not** run while writing this page. The
restore command was run against a copy in a scratch folder, not against the live database.
```

## What runs, and what each part holds

The site is the `review-kit` stack on the [dev box](../reference/host-layout.md), one container,
`review-kit-review-kit-1`. Its code and its `stacks.psd1` entry live in the agent-hub repository; `stack.ps1` finds
them through `AGENT_HUB_REPO_ROOT_HOST` in `Run/_host/host.env`. The Agent Hub session owns the code and the deploy.

| Part | Where | What it holds |
|---|---|---|
| Database `review.db` | Docker named volume `review-kit_db`, `/db` in the container | Every question and answer. It is not on the `D:` bind mount, because SQLite's write-ahead log does not work over that mount. |
| Snapshot `review-snapshot.db` | `<root>\Data\review-kit\` | A copy of the database, made every hour. The only copy that host backups ([Back up the server data](back-up-the-server-data.md)) pick up. |
| `blobs\`, `archive\` | `<root>\Data\review-kit\` | Uploaded images, and questions archived after they were finalized or closed for 7 days. |
| Relay out | Docker volume `review-kit_relay-out` (an SMB share) | Answer files for hosts that cannot reach the site; it reads their questions from an inbox every minute. |
| Answers watcher | A scheduled task on the dev box, outside the container | Sends each new answer to the session that asked. Its place in the answer list is `<root>\Logs\review-kit\watch-cursor.txt`. |

The site has no sign-in yet. How it is reached from outside the dev box:
[Which public names the dev box serves](../explanation/which-public-names-the-dev-box-serves.md).

## 1. Check it

% check: skip review-kit is registered in the private agent-hub repository, which the example check cannot read
```powershell
stack.ps1 review-kit status
docker inspect review-kit-review-kit-1 --format '{{.State.Health.Status}} {{.RestartCount}}'
Get-Item <root>\Data\review-kit\review-snapshot.db | Select-Object LastWriteTime
```

- `status` asks `/api/types` on `REVIEW_KIT_BIND_HOST:REVIEW_KIT_HOST_PORT` (from
  `Run\review-kit\review-kit.run.env`). The container's own health check asks the same page every minute.
- The snapshot is less than an hour old. An older one means the hourly job is failing: the container log has a
  Python traceback.
- Relay import errors show on the site's home page.

## 2. Restart or rebuild it without losing an answer

An answer saved during a restart is lost to the person who gave it. Restart only between answers.

1. Read the newest answer: its number (`cursor`) and time (`at`, UTC).

   % check: skip the address is the dev box's LAN address from the run env
   ```powershell
   curl.exe -s "http://<REVIEW_KIT_BIND_HOST>:8097/api/answers?latest=1&limit=1"
   ```

   Go on only if it is more than two minutes old. Use `latest=1`: without it the list starts at the oldest answer
   and stops after 500, so its `cursor` is not the newest.
2. Restart, or rebuild after a code change:

   % check: skip review-kit is registered in the private agent-hub repository, which the example check cannot read
   ```powershell
   stack.ps1 review-kit restart
   stack.ps1 review-kit rebuild
   ```

   `stack.ps1` saves the console log to `<root>\Logs\review-kit\` first.
3. Check: the `status` action passes, the log's first line reads
   `review service: 0.0.0.0:8097, data /data, db /db/review.db, ...`, and step 1 returns the same `cursor`.

% check: skip-inline review-kit is registered in the private agent-hub repository, which the example check cannot read
`stack.ps1 review-kit down` keeps both named volumes. Never remove `review-kit_db`: it is the live database. The one
volume that may be removed, with the container stopped, is `review-kit_relay-out`, after its share or credentials
change (Docker keeps a share's options from when the volume was created).

## 3. Restore the database from the snapshot

Use this when `review.db` is lost or damaged. Everything after the snapshot's time is lost: answers, new questions,
withdrawals and the Dispatcher's priority changes. Tell the people who answered in that window, and the sessions
that asked, which questions to look at again.

1. Note the snapshot's time (step 1), then stop the site:

   % check: skip review-kit is registered in the private agent-hub repository, which the example check cannot read
   ```powershell
   stack.ps1 review-kit down
   ```

2. Copy the snapshot into the database volume. The command keeps the old files as
   `review.db.before-restore-<time>` (and its `-wal` and `-shm` files), checks the copy's integrity and prints the
   number of questions it holds:

   % check: skip changes the live database volume
   ```powershell
   docker run --rm -u 1000:1000 -v review-kit_db:/db -v <root>\Data\review-kit:/data:ro --entrypoint python review-kit:latest -c "import os, shutil, sys, time; sys.path.insert(0, '/app/server'); from store import copy_database; t = time.strftime('%Y%m%d-%H%M%S'); [os.replace(f'/db/{n}', f'/db/{n}.before-restore-{t}') for n in ('review.db', 'review.db-wal', 'review.db-shm') if os.path.exists(f'/db/{n}')]; shutil.copyfile('/data/review-snapshot.db', '/db/restore.db'); print(copy_database('/db/restore.db', '/db/review.db'), 'questions restored'); os.remove('/db/restore.db')"
   ```

   The old `-wal` file is moved aside on purpose: left in place, SQLite could replay it onto the restored database.
3. Start the site and read the newest answer as in section 2, step 1:

   % check: skip review-kit is registered in the private agent-hub repository, which the example check cannot read
   ```powershell
   stack.ps1 review-kit up
   ```

4. **Reset the answer cursors.** Answer and question numbers continue from the snapshot, so numbers given out after
   it are given out again. The answers watcher, and any session that reads answers from a saved cursor, would skip
   new answers until the numbers pass their old cursor. Write the restored newest `cursor` into
   `<root>\Logs\review-kit\watch-cursor.txt`, and tell the asking sessions to read their answers again from that
   number.

## Troubleshooting

% check: skip-inline review-kit is registered in the private agent-hub repository, which the example check cannot read
| Symptom or log line | Cause | Fix |
|---|---|---|
| `stack.ps1 review-kit` says the stack is unknown | `AGENT_HUB_REPO_ROOT_HOST` is not set in `Run/_host/host.env`, so the agent-hub registry is not loaded. | Set it to the agent-hub checkout. |
| `up` stops and lists `REVIEW_KIT_RELAY_OUT_SHARE` as missing, or compose says `REVIEW_KIT_SMB_USER` needs `secrets.env` | The run env or `Run\review-kit\secrets\secrets.env` lacks the relay share or its credentials. | Fill them from `example.review-kit.run.env`; credentials only in the secrets file. |
| `relay: batch <name> refused: ...` | A relayed batch failed the question checks. The error also goes back to the asking host as `<batch>.error.txt`. | The asking session fixes the batch and rewrites `READY`. |
| `relay: batch <name>: fetch failed, retrying next pass` | The relay inbox could not be read. | It retries every minute; check the inbox's web address in the run env. |
| `mqtt: nornir/review/...` errors | The build dashboard's Mosquitto broker is not running. | Answers still work; only live events are lost. Start `nornir-dashboard` ([Watch builds on the dashboard](watch-builds-on-the-dashboard.md)). |
| Every request is slow and the log is quiet | The database was put back on the `D:` bind mount (the 2026-12-05 outage). | Keep `REVIEW_KIT_DB=/db/review.db`, as `compose.yaml` sets it. |
