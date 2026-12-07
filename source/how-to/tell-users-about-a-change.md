---
page-kind: how-to
sources:
  - "Viking-Net4.8:.claude/skills/deploy-viking-test/SKILL.md (#betatest announcement)"
  - Viking-Net4.8:Clients/Viking/Viking/Services/UpdateService.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/ChangelogStartup.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Forms/VikingMain.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Views/ApplicationUsers/Details.cshtml
  - Viking:Servers/IdentityServer/Viking.Identity.Server.Extensions/Services/IEmailSender.cs
---

# Tell users about a change

One message shape and the right channel for each change annotators and scientists notice: a new Viking, a forced
sign-out, an outage, a retired volume, a restored database.

The pages that make the change say *when* to tell people and what is specific to it. This page says *where* and
*how*, so every notice reads the same and answers the same questions.

## 1. Pick the channel

| Change | Who needs to know | Channel | When |
|---|---|---|---|
| Viking Test build | Test users | `#betatest` in the lab's Slack, a new top-level post ([Release a Viking client build](release-a-viking-client-build.md), step 6) | After the feed serves it |
| Viking production release | Every annotator | Viking itself: the **Update Available** dialog at start, then the change log on the first start of the new version ([Install Viking](install-viking.md)). Slack only when people must act (for example, a server change that needs the new version) | After the feed serves it |
| Sign-out (an Identity certificate renewal or move, a restored key ring) | Every annotator | The lab's Slack | Before, if planned; when done, in the same thread |
| Planned outage | Annotators, build owners, other labs that read OData or exports | The lab's Slack; email for other labs | When the window is set, and an hour before ([Plan a maintenance window](plan-a-maintenance-window.md)) |
| Unplanned outage | The same | The lab's Slack | As soon as you know; the all-clear in the same thread |
| Edits lost (a restored database, a moved section or transform) | That volume's annotators | The lab's Slack, naming the volume | Before the work (stop editing), and after (what was lost) |
| Retired volume | That volume's annotators and the scientists who use its data | The lab's Slack and email; the volume owner sends it | Before step 1 of [Retire a volume](retire-a-volume.md) |

Notes on the channels:

- **Who used a volume.** In Identity, **Resources > Annotation Contexts >** `<volume>` **> Manage Permissions**
  lists who holds Access (read only; change nothing). **Users & Access > Users >** a user shows their email.
- **Other labs and tools** that read a volume's OData or exports do not watch the lab's Slack.
  [Who calls a volume's OData](../reference/who-calls-a-volumes-odata.md) finds them; write to their owner.
- **Identity sends only account email** (confirmation, registration, password reset). It has no "message all users";
  use your own mail client.
- **A volume this site uses in examples** ([Example volumes](../reference/example-volumes.md)): tell the Docs
  session too, so the pages change with it.

## 2. Write the notice

Use the same shape for every change. Leave out a line that does not apply.

% check: skip message text, not a command
```text
<Kind of change>: <what>, <weekday date>, <start>-<end> <time zone>.
Affects: <volumes, or "every volume">.
Stops: <what users cannot do, in their words: "Viking cannot load or save annotations">.
Still works: <for example "tracing by hand; only segmentation is off">.
You need to: <finish your edits and close Viking / sign in again / install version X / nothing>.
Lost: <"edits saved after <time> on <volume>; please trace them again", or leave out>.
Builds: <running Nornir builds stop / are not affected>.
I will post here when it is over.
```

Write it for annotators, not for operators:

1. Name what they see (the Viking message, the menu, the volume), not the service or the host.
2. Give times with the time zone, and the date with the weekday.
3. Say what they must do, or say "nothing".
4. Leave out host names, addresses, accounts and error stacks.

## 3. Close it

Post the result in the same thread: what works again, anything still off, and what was lost. For a restored
database, say per volume the time edits were restored to.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| An annotator reports **Change not saved** from during the window | The notice did not reach them, or they kept tracing | Answer them in the thread; [Viking error messages](../reference/viking-error-messages.md) says how to check the edit. |
| Another lab's tool fails during an outage | They do not read the lab's Slack | Write to the tool's owner before the next window ([Who calls a volume's OData](../reference/who-calls-a-volumes-odata.md)). |
| People do not know a new Viking is out | They have not restarted Viking since the release | Nothing; Viking asks at its next start. Post in Slack only if they must update now. |
