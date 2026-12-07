---
page-kind: how-to
sources:
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs (Serilog WriteTo.Console() and WriteTo.File(..., rollingInterval: Day) with no other options; in Docker the file is /var/log/supervisor/identity-standalone/IdentityServerApiLogs.json from 492fe4340, the working folder before)"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Program.cs (IdentityManagerLogs.json at start-up and IdentityServerManagement.json while running, both in /var/log/supervisor/identity-server in Docker)"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.WebApi/Program.cs (WriteTo.Console() only; the file sink is commented out)"
  - "Viking:Servers/IdentityServer.Dockerfile (supervisord runs the three apps; each line of the console is prefixed [IS], [API] or [MGMT])"
  - "Viking:Servers/IdentityServer/docker-compose-all.yml (STACK_LOGS_DIR/identity-standalone, identity-webapi and identity-server mounted on /var/log/supervisor/...)"
  - "Viking:Servers/IdentityServer/*/appsettings*.json (no Serilog section, so Serilog's minimum level is Information)"
  - "Serilog.Sinks.File defaults: outputTemplate '{Timestamp:yyyy-MM-dd HH:mm:ss.fff zzz} [{Level:u3}] {Message:lj}{NewLine}{Exception}', retainedFileCountLimit 31, fileSizeLimitBytes 1 GB with rollOnFileSizeLimit false. Serilog.Sinks.Console default template '[{Timestamp:HH:mm:ss} {Level:u3}] {Message:lj}{NewLine}{Exception}'"
  - "Read-only checks on the dev box, 2026-12-07: docker inspect Mounts and HostConfig.LogConfig (local) of identityserver-identity-all-services-1 (created 2026-11-20); ls of /app/identity-standalone and /var/log/supervisor in the container (18 daily issuer files, about 10 MB a day, none in the mounted folder); D:/src/git/Viking/Servers/IdentityServer/logs/identity-server (31 IdentityManagerLogs files from 2026-09-18, 31 IdentityServerManagement files from 2026-11-07); level counts and message shapes of the issuer files and the console log. Nothing was changed, restarted or copied out."
---

# Find and read Identity's log files

Where each part of the Identity server writes its log, how long each log is kept, and how to read a day of it
without changing the container.

The Identity container runs three programs. Each prints to the container's console, and two of them also write
daily files. Which file you need depends on what failed: a token or sign-in problem is in the issuer's log, a
problem on the login or administration pages is in the management site's log. Going from a log line to its cause:
[Troubleshoot Identity sign-in failures by log line](troubleshoot-identity-sign-in-failures-by-log-line.md).

Commands run on the [dev box](../reference/host-layout.md#dev-box) in PowerShell 7, against the working Identity
([Which Identity](update-the-identity-server-safely.md#which-identity)). Every step only reads.

```{important}
The logs hold user names, e-mail addresses, client names and the addresses people opened (a `ReturnUrl` can name a
volume and cell). Keep any copy in your own scratch folder, never in git or a shared folder, and take names out
before you paste a line into Slack or an issue.
```

## Which program writes what

| Program, port | Console prefix | Daily file | Where the file is |
|---|---|---|---|
| Issuer (sign-in, tokens, introspection), 5001 | `[IS]` | `IdentityServerApiLogs<yyyyMMdd>.json` | Inside the container, `/app/identity-standalone/`, for builds before Viking `492fe4340`. From that build on: the host's `identity-standalone` log folder. |
| WebApi (permissions, volume lists), 6001 | `[API]` | none | Console only. |
| Management site (login page, accounts, volumes), 4001 | `[MGMT]` | `IdentityServerManagement<yyyyMMdd>.json`, and `IdentityManagerLogs<yyyyMMdd>.json` for start-up only | The host's `identity-server` log folder. |

The host's log folder is:

| Identity | Host folder |
|---|---|
| Working Identity on the dev box | `D:\src\git\Viking\Servers\IdentityServer\logs\` (`identity-server`, `identity-standalone`, `identity-webapi`) |
| `viking-identity` stack (placeholder) | `<root>/Logs/viking-identity/` with the same three folders |

The working Identity running on 2026-12-07 was built before `492fe4340`, so its issuer files are inside the
container and its `identity-standalone` folder on the host is empty. They move to the host folder at the next
deploy ([Update the Identity server safely](update-the-identity-server-safely.md)).

## 1. List the files

The management site's files, on the host:

% check: skip runs on the dev box
```powershell
Get-ChildItem D:\src\git\Viking\Servers\IdentityServer\logs\* -Include *.json -Recurse | Sort-Object Name | Select-Object -Last 6 Directory, Name, Length, LastWriteTime
```

The issuer's files, wherever this build writes them:

% check: skip runs on the dev box
```powershell
$c = 'identityserver-identity-all-services-1'
docker exec $c sh -c 'ls -l /var/log/supervisor/identity-standalone/ /app/identity-standalone/IdentityServerApiLogs*.json'
```

Files in `/var/log/supervisor/identity-standalone/` are the host folder seen from inside. If only
`/app/identity-standalone/` lists files, the build writes inside the container.

## 2. Read one day

Each file holds one UTC day. Pick the day from the time the person reported, turned into UTC
([Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md), step 1).

Errors and warnings from a host file, with the three lines after each (the details often follow on the next lines):

% check: skip runs on the dev box
```powershell
Select-String -Path D:\src\git\Viking\Servers\IdentityServer\logs\identity-server\IdentityServerManagement20261206.json -Pattern '\[(WRN|ERR|FTL)\]' -Context 0,3
```

The same for an issuer file inside the container. `grep` runs in the container and reads only:

% check: skip runs on the dev box
```powershell
docker exec identityserver-identity-all-services-1 grep -h -A3 -E '\[(WRN|ERR|FTL)\]' /app/identity-standalone/IdentityServerApiLogs20261206.json
```

To read a window around the reported time, match the hour, for example 15:40 to 15:49 UTC:

% check: skip runs on the dev box
```powershell
docker exec identityserver-identity-all-services-1 grep -h -A3 '^2026-12-06 15:4' /app/identity-standalone/IdentityServerApiLogs20261206.json
```

For a longer read, copy the file out to your scratch folder. `docker cp` from a container leaves the container
unchanged:

% check: skip runs on the dev box
```powershell
docker cp identityserver-identity-all-services-1:/app/identity-standalone/IdentityServerApiLogs20261206.json $env:TEMP\
```

Delete the copy when you are done.

## 3. Read the console log

The console log has all three programs, the WebApi included, and the lines from start-up scripts (`wait-for-sql.sh`,
the `.env` file loading). Keep one program's lines with its prefix:

% check: skip runs on the dev box
```powershell
docker logs --timestamps --since 2026-12-06T15:30:00Z --until 2026-12-06T15:50:00Z identityserver-identity-all-services-1 2>&1 | Select-String '\[API\]'
```

Use `--timestamps`: the programs stamp console lines with the time of day only (`[15:41:02 INF]`), and
`--timestamps` adds Docker's full UTC time in front. Each prefix carries colour codes; Select-String matches through
them.

## How a line is laid out

A file line:

```text
2026-12-06 15:41:02.118 +00:00 [ERR] <message>
```

A console line:

```text
[IS] [15:41:02 ERR] <message>
```

- **Times are UTC**: the file shows `+00:00`, and the container runs in UTC.
- **Levels**: `INF`, `WRN`, `ERR`, `FTL`. No program configures a Serilog level, so nothing below `INF` is written.
- **One event can span several lines.** An exception's stack trace, a SQL statement and Duende's request details
  (a JSON block after the message) follow on their own lines without a time. Read a few lines after each match
  (`-Context 0,3`, `grep -A3`).
- **The `.json` name is misleading.** The files are plain text, one event per line plus its continuation lines.
- **Most lines are routine.** Each request writes `Request starting`, `Request finished` and
  `HTTP <method> <path> responded <status> in <ms> ms`, and each database query writes `Executed DbCommand` with
  the SQL text (parameter values are shown as `?`). Start from `WRN` and above, then widen.

## How long each log is kept

| Log | Kept | Lost when |
|---|---|---|
| Daily files (both programs, any folder) | The newest 31 files of each name (Serilog's default; the code sets no limit). Older files are deleted when a new day's file starts. | Inside the container (issuer, builds before `492fe4340`): when the container is recreated. On the host: not by a recreate. |
| One day's file | Up to 1 GB. Past that, Serilog stops writing for the rest of that day. On the dev box an issuer day is about 10 MB, so this is far away. | |
| Console log | The dev box's Docker uses the `local` driver: about 100 MB of text per container, which for Identity is about three days ([Rotate Docker console logs on the dev box](rotate-docker-console-logs-on-the-dev-box.md)). Linux hosts: 5 files of 50 MB. | When the container is recreated: `docker-compose up` after a settings change, a deploy, `stack.ps1 viking-identity restart`. |

The limit counts files, not days. `IdentityManagerLogs` is only written on a day Identity starts, so its 31 files
reach back months (on the dev box, to September 2026). `IdentityServerManagement` is written every day and covers
about a month.

Before anything recreates the container, save what you need: the console log
([Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md), step 3) and, for a build
that writes inside the container, the issuer files you need (step 2's `docker cp`).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `D:\...\logs\identity-standalone` and `identity-webapi` are empty | The WebApi writes no file; the issuer writes inside the container until a build from Viking `492fe4340` is deployed. | Read the issuer file in the container (step 2) or the console (step 3). |
| `grep: /app/identity-standalone/appsettings.Production.json: Is a directory` | A `grep` over `/app/identity-standalone/*.json` also matches a mounted settings path that Docker made into a folder (its source file is missing on the host). | Harmless for reading; name the log files (`IdentityServerApiLogs*.json`). |
| `docker logs` starts only a few days back | The console log rotated, or the container was recreated. | Use the daily files; they reach further back. |
| No file for the day of the failure | Older than the last 31 files, or the container was recreated since (issuer files inside it). | Nothing to recover; say so in the incident notes. |
| `Error response from daemon: No such container` | The working Identity's container was renamed or recreated under another compose project. | `docker ps --filter name=identity` and use the name it shows. |

<!-- media wanted: a top-to-bottom diagram of the Identity container: three boxes (issuer 5001 [IS], WebApi 6001 [API], management 4001 [MGMT]) each with an arrow to "console (docker logs)", and arrows from issuer and management to their daily files, the management one into the host log folder and the issuer one inside the container (dashed, "until 492fe4340"); short labels, readable at 768 px. -->
