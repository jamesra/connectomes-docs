---
page-kind: how-to
sources:
  - "connectomes-deploy:stack.ps1 (status, doctor, logs; restart, rebuild and down save Logs/<stack>/<stack>-before-<action>-<time>.log first; restart = compose up -d --force-recreate)"
  - "Viking:Servers/proxy/docker-compose.yml and explanation/architecture/containers.md (calls to the services pass through viking-proxy; every client signs in at Identity)"
  - "The how-to pages linked in each step, which hold the commands, log locations and fixes"
  - "Not run as a whole: this page orders existing pages; each linked page says what was run for it."
---

(run-an-incident)=

# Run an incident from first report to all-clear

An ordered checklist for an unplanned fault in the servers, from the first report to the all-clear and the notes
afterwards. Each step links the page that holds the commands; this page only sets the order.

The order matters because the evidence and the users' work are both at stake. A restart before the logs are saved
loses the cause, so the same fault comes back. Annotators who keep tracing during a fault can lose edits to cells
and synapses without knowing it, so they are told early and told exactly what was lost at the end.

```{important}
One person runs the incident: they decide each restart and write the notes. Others report what they see to that
person and restart nothing on their own. Planned work is not an incident: use
[Plan a maintenance window](plan-a-maintenance-window.md).
```

(run-an-incident-checklist)=

## The checklist

| Step | Do | Page |
|---|---|---|
| 1 | Confirm the report and find its scope | [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md), steps 1 and 2 |
| 2 | Tell users and the owners who need it | [Tell users about a change](tell-users-about-a-change.md) |
| 3 | Save every host's logs before anything restarts | [Save every host's logs before a restart](save-incident-logs) |
| 4 | Pick the host to look at first | This page, step 4 |
| 5 | Fix, or restart through the stack's own page | The page for the fault |
| 6 | Verify from inside and from outside the campus network | [Check the services each day](check-the-services-each-day.md), steps 2 and 4 |
| 7 | Post the all-clear | [Tell users about a change](tell-users-about-a-change.md), step 3 |
| 8 | Record what happened and what follows | This page, step 8 |

(run-an-incident-confirm)=

## 1. Confirm the report and find its scope

1. Get the exact message, the volume, what the person was doing and the time with its time zone
   ([Find the log line](find-the-log-line-behind-a-failure.md), step 1). Look the message up in
   [Viking error messages](../reference/viking-error-messages.md): many are not server faults.
2. Turn the time into UTC and write it down. Every later step uses this window.
3. Try the same action yourself, on the same volume. Note where you tried it from (on campus or off).
4. Find the scope, and write one line for each:
   - **Who:** one person, one lab, or everyone.
   - **Which volumes:** one, or all.
   - **Which service:** the table in [Find the log line](find-the-log-line-behind-a-failure.md), step 2, maps what
     users see to the service and its host.
5. Run the read-only checks once: `stack.ps1 all status -Target all` and `stack.ps1 doctor -Target all`
   ([Check the services each day](check-the-services-each-day.md), steps 1 and 2).

A fault one person sees on one machine, with every check green and the action working for you, is usually not a
server incident: help that person ([Viking error messages](../reference/viking-error-messages.md)) and stop here.

(run-an-incident-tell)=

## 2. Tell people

1. **Annotators and scientists:** post an unplanned-outage notice in the lab's Slack, in the shape of
   [Tell users about a change](tell-users-about-a-change.md), step 2. If saves may be failing or edits may be lost,
   say "stop editing <volume> until the all-clear".
2. **Other labs and tools** that read the volume's OData or exports: write to their owners
   ([Who calls a volume's OData](../reference/who-calls-a-volumes-odata.md)).
3. **Owners of running Nornir builds and training runs** on an affected host, before anything on that host restarts.
4. **The code owner**, once a log line points at code: with stripped lines only (step 3 of this page, then
   [Save every host's logs](save-incident-logs-strip), step 7).

Keep every later update in the same thread. A suspected security problem is never posted in the thread, a chat or a
public issue: send it privately to the site owner.

(run-an-incident-save)=

## 3. Save the logs

Follow [Save every host's logs before a restart](save-incident-logs) from its step 1. Start with what a restart
loses: container state and console logs ([its checklist](save-incident-logs-checklist)). If someone already
restarted something, write down what and when (UTC); its `before-` file may be all that is left.

Out-of-memory kills and GPU resets are read now, before any restart:
[Find and read out-of-memory kills after an incident](find-and-read-out-of-memory-kills-after-an-incident.md),
[Find why the GPU reset](find-why-the-gpu-reset-and-a-segmentation-server-lost-its-cuda-context.md).

(run-an-incident-which-host)=

## 4. Pick the host to look at first

- **One service fails:** the host of that service, from the table in step 1.
- **Several services fail at once:** look at what they share, in this order, because each one breaks everything
  after it ([Containers](../explanation/architecture/containers.md), "Who calls whom"):
  1. DNS and the certificate each public name serves
     ([Check the services each day](check-the-services-each-day.md), step 5).
  2. The proxy on the web host: every client call to the services passes through it
     ([Read the proxy's logs for one name](read-the-proxys-logs-for-one-name.md)).
  3. Identity: every client signs in there first
     ([Troubleshoot Identity sign-in failures by log line](troubleshoot-identity-sign-in-failures-by-log-line.md)).
  4. SQL Server and the NAS: every annotation service stores its data there
     ([Recover a host after a reboot or power cut](recover-a-host-after-a-reboot.md), step 2).
  5. Then the hosts of the services that still fail.
- **Works on the host, fails from outside:** the proxy and the network path
  ([Ports and remote access](../reference/ports-and-remote-access.md)).
- **A whole host is down:** [Recover a host after a reboot or power cut](recover-a-host-after-a-reboot.md); several
  hosts, [Recover the whole site](recover-the-whole-site.md).

Read the saved log for the window on that host, with the page for the service
([Find the log line](find-the-log-line-behind-a-failure.md), steps 4 and 5;
[What each server log records](server-logs-table)).

(run-an-incident-fix)=

## 5. Fix, or restart

1. If the log line names a cause with a page, follow that page: a full disk
   ([Free disk space on a host](free-disk-space-on-a-host.md)), an expired certificate
   ([Recover from an expired certificate on one host](recover-from-an-expired-certificate-on-one-host.md)), a
   locked account ([A service account is locked or expired](recover-a-locked-or-expired-service-account.md)), a bad
   new image ([Roll back an image](roll-back-an-image.md)), an unhealthy container
   ([Read health-check output](read-health-check-output-and-fix-an-unhealthy-container.md)). The general table is
   [Troubleshoot the server hosts](troubleshoot-server-hosts.md).
2. If there is no known cause and users need the service back, restart only the stack that fails, with
   `stack.ps1 <stack> restart -Target <host>`: it saves one more `before-` file first
   ([Stack commands](../reference/stack-commands.md)). On the IIS host, act only on that volume's application pool, as
   [Check the IIS host's health](check-the-iis-host.md), step 3, says.
3. Before restarting Identity or a stack that writes to a database after a crash, check a recent backup exists
   ([Back up the server data](back-up-the-server-data.md)).
4. Make one change at a time, and write each one in the incident's `notes.txt` with its UTC time. If a change makes
   nothing better, put it back before trying the next.

(run-an-incident-verify)=

## 6. Verify from inside and from outside

A check on the host proves the service runs; only a check from off campus proves annotators can reach it. Do both,
and write down where each check ran from.

1. **On the hosts:** `stack.ps1 all status -Target all` shows every container `Up` and every `health` line below 500;
   `stack.ps1 doctor -Target all` shows no `[FAIL]`
   ([Check the services each day](check-the-services-each-day.md), steps 1 and 2).
2. **From inside the campus network:** open the affected volume in Viking and repeat the action that failed.
3. **From outside the campus network** (a phone on mobile data works): the checks of
   [Check the services each day](check-the-services-each-day.md), step 4, then the same action in Viking from an
   off-campus machine.
4. **Public DNS**, when names or addresses were part of the fault: ask a public resolver, not the campus one.

   ```powershell
   Resolve-DnsName websvc.<domain> -Server 8.8.8.8
   ```

5. Ask the person who reported it to try again.

(run-an-incident-all-clear)=

## 7. Post the all-clear

In the same thread as step 2 ([Tell users about a change](tell-users-about-a-change.md), step 3):

% check: skip message text, not a command
```text
All clear: <service> works again on <volumes>, since <time> <time zone>.
Still off: <what, or "nothing">.
Lost: <"edits saved between <time> and <time> on <volume>; please trace them again", or "nothing">.
You need to: <restart Viking / sign in again / nothing>.
```

Write to the other labs and build owners you told in step 2 too.

(run-an-incident-record)=

## 8. Record what happened

Add to the incident folder's `notes.txt` ([Save every host's logs](save-incident-logs-folder), step 2), the same
day:

1. **Times in UTC:** first failure, first report, confirmed, users told, logs saved, each change, verified,
   all-clear.
2. **Scope:** users, volumes and services affected, and what was lost.
3. **Cause:** the log line that shows it, and the file it came from.
4. **Fix:** what was changed or restarted, and the image or build each changed service runs afterwards
   ([Find which build each service container runs](find-which-build-each-service-container-runs.md)).
5. **What follows:** a code fix (an issue for the code owner, with stripped log lines), a check to add to
   [Check the services each day](check-the-services-each-day.md), or a page that was wrong or missing (tell the
   Docs session).

Then write the review ([Write a post-incident review](write-a-post-incident-review.md)). When the follow-ups are
done, delete the incident folder and its stripped copy
([Save every host's logs](save-incident-logs-keep), step 8).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| Every check on the hosts is green, but annotators still fail | The checks ran on the hosts, not on the path users take | Step 6, items 3 and 4; then [Ports and remote access](../reference/ports-and-remote-access.md). |
| Works off campus, fails on campus (or the other way round) | Campus DNS or the campus network path answers differently from the public one | Compare the two DNS answers (step 6, item 4); the campus path is the network team's. |
| A container's console log is empty after a restart | It was recreated before step 3 | Look for its `before-` file ([Save every host's logs](save-incident-logs-after), step 6). |
| Annotators report **Change not saved** after the all-clear | They kept a Viking open from during the fault | [Viking error messages](../reference/viking-error-messages.md) says how to check the edit; ask them to restart Viking. |
| The fault comes back after the restart | The restart cleared the symptom, not the cause | Step 4 again, with the saved logs from both times. |

## Related

- [Plan a maintenance window](plan-a-maintenance-window.md): planned work.
- [What each server log records, and what it never records](../explanation/what-each-server-log-records-and-what-it-never-records.md).
- [Clock sync on the hosts](../explanation/clock-sync-on-the-hosts-and-what-a-skewed-clock-breaks.md): when two
  hosts' times for one event disagree.
