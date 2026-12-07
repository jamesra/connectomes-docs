---
page-kind: how-to
sources:
  - "how-to/run-an-incident-from-first-report-to-all-clear.md (step 8: times in UTC, scope, cause, fix, what follows; incident folder notes.txt)"
  - "how-to/save-every-hosts-logs-before-a-restart-for-an-incident.md (incident folder and its id, stripped copy, step 8: deleted when the incident is closed)"
  - "how-to/tell-users-about-a-change.md (outage notice and all-clear in one thread)"
  - "Not run as a whole: this page is a template; it adds no commands."
---

(post-incident-review)=

# Write a post-incident review

What to write after an incident's all-clear, in what shape, and where to keep it, so the same fault is found faster
or does not come back.

The incident's working notes (`notes.txt` in the incident folder) hold raw log lines and are deleted when the
incident closes ([Save every host's logs](save-incident-logs-keep), step 8). The review is the short, lasting
record: what happened to users and their data, why, and who changes what. Write it within a few days of the
all-clear, while the notes still exist; [Run an incident](run-an-incident), step 8, lists what the notes must hold
first.

## 1. Write it

Copy the template into a new file named after the incident id from the incident folder, e.g.
`review-incident-20261206-1540.md`. Fill every heading; write "none" rather than deleting one.

% check: skip template text, not a command
```text
# Review: <one-line summary of what users saw>

Incident id: incident-<yyyymmdd>-<hhmm UTC>    Lead: <role>    Written: <date>

## Timeline (UTC)
<hh:mm>  first failure (from the logs)
<hh:mm>  first report, by <role, e.g. annotator>, via <channel>
<hh:mm>  confirmed; scope: <who, which volumes, which service>
<hh:mm>  users told
<hh:mm>  logs saved
<hh:mm>  <each change, one line each, and whether it helped>
<hh:mm>  verified on the hosts and from off campus
<hh:mm>  all-clear posted

## Impact
Who:            <one person / one lab / everyone>
Volumes:        <names>
Services:       <names>
Duration:       <first failure to all-clear>
Data lost:      <"edits saved between <time> and <time> on <volume>", or "none">
Work redone:    <what annotators or build owners had to repeat, or "none">

## Cause
<What failed and why, in two to five sentences.>
Evidence: <the log line, stripped, and the file it came from>.
Why it was not caught earlier: <the check that would have seen it, or "no check covers this">.

## Fix
<What was changed or restarted, and the image or build each changed service runs now.>
Temporary or lasting: <which>.

## Follow-ups
| What | Owner (role) | Where it is tracked | Due |
|---|---|---|---|
| <code fix> | <code owner> | <issue> | <date> |
| <new daily check> | <host owner> | <issue> | <date> |
| <docs change> | <docs owner> | <issue or page> | <date> |

## Docs to change
<Each page that was wrong, missing or hard to follow during the incident, and what it should say.>

## What went well
<One to three lines: what to keep doing.>
```

Write for a reader who was not there: whole sentences, no private shorthand. Name roles (incident lead, code owner,
host owner, docs owner), not people. Every time is UTC; convert reports given in local time as
[Run an incident](run-an-incident-confirm), step 1, says.

## 2. Check it

1. **Blameless:** it describes what the system and the process allowed, not who made a mistake. "The restart ran
   before the logs were saved" points at the checklist; "X restarted too early" points at a person and teaches
   nothing.
2. **The cause has evidence:** a log line or a measurement, not a guess. If the cause is unknown, say so and make
   "find the cause" the first follow-up.
3. **Every follow-up has an owner role, a place where it is tracked and a date.** A follow-up nobody owns does not
   happen.
4. **Data loss is exact:** the volume and the time window, matching what the all-clear told annotators
   ([Run an incident](run-an-incident-all-clear), step 7).
5. **Nothing sensitive:** no passwords, tokens, keys, private addresses or host names in clear, and no description
   of how a weakness could be used. A security cause gets one line ("security issue, reported privately to the site
   owner") and its details go only to the site owner.

## 3. Keep it and act on it

| Part | Where it goes | Why |
|---|---|---|
| The review file | The operators' private shared notes (a private repository or shared folder the operators all read), in an `incident-reviews` folder | It names hosts, services and users' lost work; it outlives the incident folder |
| Code follow-ups | An issue in the code repo, with stripped log lines only ([Save every host's logs](save-incident-logs-strip), step 7) | The code owner works from issues |
| New checks | An issue for the host owner; when done, a line in [Check the services each day](check-the-services-each-day.md) | The next occurrence is seen before users report it |
| Docs changes | The page itself, or a request to the docs owner | The docs say what to do next time |
| A short summary for users | The incident's thread, after the all-clear, if users asked what happened | One or two sentences: what failed, what was lost, what changes |

Never put the review on this public site or in a public issue. When every follow-up is done, mark the review
closed at its top; then delete the incident folder and its stripped copy as
[Save every host's logs](save-incident-logs-keep), step 8, says. The review stays.

Read the last few reviews when planning a maintenance window: a cause that appears twice is a missing check or a
missing page.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| The timeline has gaps or local times | `notes.txt` was not kept during the incident | Rebuild from the saved logs and the incident thread; next time follow [Run an incident](run-an-incident-fix), step 5, item 4. |
| The incident folder is already deleted | It was closed before the review | Write what the thread and the issues show, and mark the cause "not confirmed". |
| The same follow-up appears in two reviews | It was never tracked or never done | Give it an owner and a date in an issue; mention it at the next maintenance planning. |
| The review turns into a discussion of who did what | The template's Cause section is being used for blame | Rewrite as what the process allowed (section 2, item 1). |

## Related

- [Run an incident from first report to all-clear](run-an-incident): the incident itself.
- [Save every host's logs before a restart, for an incident](save-incident-logs): the incident folder and the stripped
  copy.
- [Tell users about a change](tell-users-about-a-change.md): the notice and the all-clear.
- [Plan a maintenance window](plan-a-maintenance-window.md): where follow-ups that need downtime go.
