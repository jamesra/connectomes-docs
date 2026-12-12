---
page-kind: how-to
sources:
  - connectomes-deploy:stack.ps1
  - connectomes-deploy:bootstrap-ubuntu.sh
  - Viking:deploy/stacks.psd1
  - Viking:Servers/proxy/docker-compose.yml
  - Viking:Servers/proxy/nginx.conf
  - Viking:Servers/proxy/templates/stream.conf.template
  - Viking:Servers/IdentityServer.Dockerfile
  - Viking:Servers/IdentityServer/docker-compose-all.yml
  - Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Program.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebApi/Program.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Controllers/AccountController.cs
  - Viking:Servers/GrpcAnnotationService/Services/AnnotationRpc.cs
  - Viking:Servers/GrpcAnnotationService/Startup.cs
  - Viking:Servers/GrpcAnnotationService/appsettings.json
  - Viking:Servers/certbot/renew-loop.sh
  - "Dev box: Identity management log files, 2026-09-18 to 2026-12-07 (error lines only)"
---

# Find the log line behind a reported failure

Go from "Viking showed an error at about 10:40" to the server log line that explains it, before a restart throws
the log away.

[Check the services each day](check-the-services-each-day.md), step 3, lists where each stack logs and the normal
lines to expect. This page is for one failure someone reported. Commands run on the [dev box](../reference/host-layout.md#dev-box) in PowerShell 7 unless
a step says "on the host"; options are in [stack.ps1 commands](../reference/stack-commands.md).

```{important}
`stack.ps1 <stack> restart` recreates the container (`compose up --force-recreate`), and so do `rebuild`, `down`
and an `up` that picks up a new image or setting. A recreated container starts with an empty console log.
`restart`, `rebuild` and `down` first save the compose stack's console log to
`Logs/<stack>/<stack>-before-<action>-<time>.log` (newest 20 kept); an `up` does not. Save the log (step 3) before
anything else that recreates a container.
```

## 1. Get the facts from the person who saw it

Ask for:

1. The exact text of the message (Ctrl+C on a Viking dialog copies it).
2. The volume, and what they were doing (saving, opening a section, signing in, segmenting).
3. The time, with their time zone.

Look the message up in [Viking error messages](../reference/viking-error-messages.md) first: many are not server
faults.

Then turn the time into UTC. Every log on this page is in UTC: the Identity files (`+00:00`), the IIS logs, nginx's
`[time_local]` (the nginx image runs in UTC) and `docker logs --timestamps` (`Z`). The dev box's older reverse
proxy (not `viking-proxy`) is the exception: it logs in Pacific time.

```powershell
[TimeZoneInfo]::ConvertTimeToUtc([datetime]'2026-12-06 10:40')
```

That converts from this machine's zone. For another zone, use
`[TimeZoneInfo]::ConvertTimeBySystemTimeZoneId([datetime]'2026-12-06 10:40', 'Eastern Standard Time', 'UTC')`.

## 2. Pick the service

| What they saw | Service, host | Its log |
|---|---|---|
| **Change not saved**, annotations do not load, or a structure will not merge or split | WCF annotation server of that volume, IIS host | [Check the IIS host's health](check-the-iis-host.md), steps 3 and 4 |
| Images do not load | Tiles, IIS host | The same IIS log; a 503 on everything under one volume is a stopped pool |
| An export fails, or comes from the wrong volume | DataExport, IIS host | [Diagnose and repair a volume's Export application](diagnose-and-repair-a-volumes-export-application.md) |
| `Error: {text}` under the login page | Identity | Step 5 |
| `Segment failed: {reason}`, or the segmentation service list does not load | `viking-segmentation`, compute host | Step 4, then [Operate the segmentation server](operate-the-segmentation-server.md) |
| Section corrections missing or out of date | `viking-corrections`, web host | [Operate the section-correction service](operate-the-section-correction-service.md), step 4 |
| A gRPC tool (VikingAU, the gRPC client) fails with status `Unknown` | `viking-annotation`, web host | Step 4 |
| Nothing connects from outside, but every check on the host passes | `viking-proxy`, web host | Step 4 |

The Viking most annotators run talks to the IIS host for annotations and tiles
([Containers](../explanation/architecture/containers.md), "Who calls whom"), so the IIS log is the usual first stop.

## 3. Save the log before you change anything

```powershell
stack.ps1 viking-annotation logs -Target web -Tail 20000 > "viking-annotation-$(Get-Date -Format yyyyMMdd-HHmm).log"
```

Use the stack and host from step 2. Keep the file out of git and out of shared folders: logs hold user names and
client addresses.

## 4. Read the container log around the time

Read ten minutes either side of the reported time (UTC):

```powershell
stack.ps1 viking-annotation logs -Target web -Since 2026-12-06T15:30:00Z -Until 2026-12-06T15:50:00Z -Tail 100000
```

The same on the host itself, after `stack.ps1 viking-annotation ps -Target web` gives the container's name:

% check: skip runs on a server host
```bash
docker logs --timestamps --since 2026-12-06T15:30:00Z --until 2026-12-06T15:50:00Z <container> 2>&1 | less
```

Lines worth acting on, beyond those in the daily check's table:

| Stack | Line | Meaning |
|---|---|---|
| `viking-proxy` | `connect() failed (111: Connection refused) while connecting to upstream` | The service behind that name is down. The line names the upstream `host:port`: start that stack. |
| `viking-proxy` | `upstream timed out (110: Connection timed out) while connecting to upstream` | The upstream host does not answer: it is off, or a firewall drops the port ([Ports and remote access](../reference/ports-and-remote-access.md)). |
| `viking-proxy` | `<name> could not be resolved (3: Host not found)` | An upstream host name has no DNS record from inside the container. |
| `viking-annotation` | `<Operation> failed` and an exception | A server fault; the client got status `Unknown`. The exception says why (often SQL Server). |
| `viking-annotation` | `<Operation> refused: <reason>` or `<Operation> refused by the database: <reason>` | The request was refused on purpose (a bad shape, a split the database forbids). Not a server fault; the client shows the reason. |
| `viking-annotation` | `JWT authentication failed for gRPC request`, `JWT challenge on <path>. Authorization header present: False` | The client's token was rejected or missing: an expired sign-in, or a token from another Identity. |
| `viking-certs` | `Restarting <container> to load the new certificate.` | Normal after a renewal. A failure reported within a minute of this line was the restart. |

The proxy logs one `sni` line per connection on 443, with the name, the upstream and the status; see [Read the proxy's logs for one name](read-the-proxys-logs-for-one-name.md).

## 5. Read the Identity files

The Identity container also writes daily files. Only the management site (port 4001: login pages, account and
volume administration) writes them, into the `identity-server` log folder (where that is on each host: the daily
check's table):

- `IdentityServerManagement<yyyyMMdd>.json`: every request and error of the management site.
- `IdentityManagerLogs<yyyyMMdd>.json`: start-up only.

Despite the `.json` name, each line is plain text: `2026-12-06 15:41:02.118 +00:00 [ERR] <message>`. Search the
day's file for errors:

% check: skip runs where the Identity log folder is
```powershell
Select-String -Path .\IdentityServerManagement20261206.json -Pattern '\[(ERR|FTL)\]' -Context 0,3
```

The issuer (port 5001, the sign-in the Viking client uses) writes its file inside the container, so it is lost when
the container is recreated; the {term}`WebApi` writes none. For both, read the console log (step 4) of the Identity
container.

| Line | Meaning |
|---|---|
| `HTTP <method> <path> responded 500 in <ms> ms` | That request failed; the `[ERR]` lines just above it say why. |
| `An exception occurred while processing the key element '<key id="..." version="1" />'.` then `Unable to retrieve the decryption key.` | A key-ring key was wrapped with a certificate Identity no longer has; after a renewal this is expected and everyone signs in again ([What a new certificate does at start-up](../explanation/moving-identity-off-the-dev-box.md)). |
| `An exception occurred in the database while saving changes for context type 'Viking.Identity.Data.ApplicationDbContext'` | SQL Server refused a change made on the management site, for example deleting a volume that grants still name. The next lines carry SQL Server's message. |
| `Rejected non-local login ReturnUrl (not issuer authorize).` | `[WRN]`: a login link pointed somewhere other than the issuer. Harmless unless a user cannot sign in from a link. |

## 6. How long each log is kept

| Log | Kept | Lost when |
|---|---|---|
| Container console, hosts set up with `bootstrap-ubuntu.sh` | 5 files of 50 MB per container (`/etc/docker/daemon.json`) | The container is recreated (see the note at the top) |
| Container console, Docker Desktop on the dev box | About 100 MB (the `local` driver: 5 files of 20 MB); containers created before 2026-10-08 use `json-file` with no limit ([Rotate Docker console logs on the dev box](rotate-docker-console-logs-on-the-dev-box.md)) | The container is recreated |
| Identity log files | The newest 31 files per log name (Serilog's default), not 31 days ([Find and read Identity's log files](find-and-read-identitys-log-files.md)) | Not by a recreate: they are on the host |
| IIS logs | Until someone deletes them | [Check the IIS host's health](check-the-iis-host.md), step 6 |

A host set up before the log limits, or whose containers were created before Docker restarted with them, has
unlimited console logs: `bootstrap-ubuntu.sh` prints `containers are running, so the daemon was NOT restarted.` in
that case. They take effect at the next planned restart ([Plan a maintenance window](plan-a-maintenance-window.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `docker logs` prints nothing for the time | The container was recreated after it, or the line rotated out | Use the file you saved in step 3. Next time, save before restarting. |
| Identity's `identity-webapi` and `identity-standalone` folders are empty | The WebApi writes no file; an old issuer build writes inside the container instead of `identity-standalone` | Use the console log, or the issuer file in the container ([Find and read Identity's log files](find-and-read-identitys-log-files.md)). |
| Times in two logs are an hour or more apart for one event | One time was read in local time | Convert both to UTC (step 1). |
| The IIS log has no line for the minute | IIS writes its log in batches | Wait a minute and read it again. |
