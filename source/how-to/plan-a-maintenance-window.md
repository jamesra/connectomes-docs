---
page-kind: how-to
sources:
  - connectomes-deploy:stack.ps1
  - connectomes-deploy:bootstrap-ubuntu.sh
  - Viking:deploy/stacks.psd1
  - Viking:Servers/proxy/docker-compose.yml
  - Viking:Servers/proxy/templates/stream.conf.template
  - Viking:Servers/certbot/renew-loop.sh
  - Viking:Servers/IdentityServer/scripts/wait-for-sql.sh
  - Viking:Servers/IdentityServer/docker-compose-all.yml
  - Viking:Servers/GrpcAnnotationService/docker-compose.yml
  - Viking:Servers/GrpcSectionCorrectionService/docker-compose.yml
  - Sam2Trainer:deploy/stacks.psd1
  - Sam2Trainer:SegmentationServer/docker-compose.yml
---

# Plan a maintenance window

Take a host, SQL Server or the whole site out of service on purpose: what annotators lose, when to do it, the order
to stop and start, and what to tell people before and after.

The work itself has its own page: [Patch the OS, Docker or NVIDIA driver](patch-a-host.md),
[Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md),
[Update the Identity server safely](update-the-identity-server-safely.md),
[Deploy and update stacks](deploy-and-update-stacks.md). This page is the plan around it. Commands run on the dev
box in PowerShell 7; options are in [stack.ps1 commands](../reference/stack-commands.md).

The risk a window manages is lost tracing: an edit sent while the annotation server or SQL Server is down is not
saved, and the annotator may not notice. Every step below exists to make sure nobody is tracing when that happens.

## 1. Find out what the work stops

| Out of service | Annotators see | Also stops |
|---|---|---|
| SQL Server | Annotations do not load; every save shows **Change not saved**. New sign-ins fail (Identity keeps its accounts there). | Correction rebuilds fail and wait for the next run. An Identity started during the outage waits 15 minutes for SQL Server, then exits (`ERROR: Timed out after 900s ...`). |
| IIS host | No tiles and no annotations, for every volume. | OData and exports, for scientists and other labs' tools; segmentation and corrections for volumes they read through OData. |
| One volume's IIS pool | Only that volume, as above. Other volumes may share the pool: [Check the IIS host's health](check-the-iis-host.md), step 1, lists them. | That volume's OData and export. |
| Web host | Every name the proxy routes, including the IIS services behind `websvc` ([Containers](../explanation/architecture/containers.md), "Public entry"). | Identity, gRPC annotation and corrections when they run there. |
| The workstation that runs the working Identity | Sign-in fails (`Error: {text}` under the login page). | The services it still serves ([Containers](../explanation/architecture/containers.md), "Hosts"). |
| Compute host | Segmentation fails (`Segment failed: {reason}`, or the service list does not load). Tracing by hand works. | Running Nornir builds stop ([Patch a host](patch-a-host.md), step 2). |
| A certificate change on Identity | Everyone must sign in again ([What a new certificate does at start-up](../explanation/moving-identity-off-the-workstation.md)). | Nothing else. |

Not maintenance: after each certificate renewal, `viking-certs` restarts every container labelled
`viking.tls-reload` (the proxy and the TLS services) by itself. That gap is seconds long and needs no notice.

## 2. Choose the time

Pick the hours with the least saving. The IIS log shows when annotators save; on the IIS host, as administrator,
this counts the last 14 days' annotation requests by local hour, weekdays and weekends apart (it prints no names
or addresses):

% check: skip runs on the IIS host
```powershell
Import-Module WebAdministration
$s = Get-Website 'Default Web Site'
$logDir = Join-Path ([Environment]::ExpandEnvironmentVariables($s.logFile.directory)) "W3SVC$($s.id)"
$since = (Get-Date).ToUniversalTime().AddDays(-14)
$weekday = [int[]]::new(24); $weekend = [int[]]::new(24)
foreach ($file in Get-ChildItem $logDir -Filter 'u_ex*.log' | Where-Object LastWriteTime -gt $since) {
  $fields = $null
  # IIS keeps today's file open: share it for reading.
  $reader = [IO.StreamReader]::new([IO.FileStream]::new($file.FullName, 'Open', 'Read', 'ReadWrite'))
  while ($null -ne ($line = $reader.ReadLine())) {
    if ($line.StartsWith('#Fields: ')) { $fields = $line.Substring(9).Split(' '); $stemAt = [array]::IndexOf($fields, 'cs-uri-stem'); continue }
    if ($line.StartsWith('#') -or -not $fields) { continue }
    $v = $line.Split(' ')
    if ($v[$stemAt] -notlike '/*/Annotation*') { continue }
    $utc = [datetime]::SpecifyKind([datetime]::Parse("$($v[0]) $($v[1])"), 'Utc')
    if ($utc -lt $since) { continue }
    $when = $utc.ToLocalTime()
    if ([int]$when.DayOfWeek % 6 -eq 0) { $weekend[$when.Hour]++ } else { $weekday[$when.Hour]++ }
  }
  $reader.Dispose()
}
0..23 | ForEach-Object { [pscustomobject]@{ Hour = '{0:00}:00' -f $_; Weekdays = $weekday[$_]; Weekend = $weekend[$_] } } |
  Format-Table -AutoSize
```

Replace `Default Web Site` if the `viking-iis` run env sets another `VIKING_IIS_SITE_NAME`. The script was checked on
a sample log, not on the IIS host.

Also:

- Ask build owners whether a Nornir build is running before any compute-host work; a build can run for days.
- Leave a margin: plan the window twice as long as the work, so the all-clear is not late.
- Avoid the days before a deadline you know of (a paper revision, a course using the volumes).

## 3. Tell people

Annotators and build owners read the lab's Slack; post there. Post when the window is set, so people can plan
their tracing around it, and again an hour before it starts.

A notice that answers the questions people ask:

% check: skip message text, not a command
```text
Maintenance: <what>, <weekday date>, <start>-<end> <time zone>.
Stops: <from the table in step 1, in users' words: "Viking cannot load or save annotations for any volume">.
Still works: <for example "tracing by hand; only segmentation is off">.
Before it starts: finish your edits and close Viking. Anything saved during the window may be lost.
Builds: <running Nornir builds stop / are not affected>.
I will post here when it is over.
```

Name other labs or tools that read the volumes' OData or exports if the IIS or web host is affected.

## 4. Before the work

1. Ask the database owner to confirm a recent backup of the annotation and Identity databases when the work touches
   SQL Server, the IIS host or Identity.
2. Save the logs of the stacks you will restart: a restart recreates the container and empties its log
   ([Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md), step 3).
3. Run `stack.ps1 doctor -Target all` and note anything already failing, so you do not chase it afterwards.
4. At the start time, check nobody is still saving: run step 2's count for the last hour, or step 3 of
   [Check the IIS host's health](check-the-iis-host.md). Remind anyone still at work.

## 5. Stop in this order

Stop the callers before the services they call, so no service spends the window retrying and no correction
rebuild stops half-way:

```{mermaid}
flowchart TB
    A["1. Compute host:<br/>segmentation, builds"] --> B["2. Web host:<br/>corrections, annotation"]
    B --> C["3. IIS host<br/>services"]
    C --> D["4. Identity"]
    D --> E["5. SQL Server<br/>(database owner)"]
```

Stop only the part your work needs. For one host, its page does it ([Patch a host](patch-a-host.md),
[Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md)). A stack is stopped with:

```powershell
stack.ps1 viking-corrections down -Target web
```

For SQL Server work alone, stop nothing: the services reconnect when it returns. The one exception is a restart of
Identity during the outage (step 6).

## 6. Start in the reverse order and check

Start in the order of [Recover the whole site](recover-the-whole-site.md), "The order": SQL Server, then Identity,
then the web host, the IIS host and the compute host. Each needs the one before.

1. `stack.ps1 <stack> up -Target <host>` for each stack you stopped.
2. If SQL Server was down more than 15 minutes and Identity started meanwhile, it has exited: `stack.ps1
   viking-identity up -Target web` (or start the working Identity on its workstation).
3. Run `stack.ps1 doctor -Target all` and the checks of [Check the services each day](check-the-services-each-day.md),
   steps 1, 2 and 4.
4. If SQL Server or the IIS host was down, rebuild the correction maps that failed
   ([Operate the section-correction service](operate-the-section-correction-service.md), step 3).
5. Open one volume in Viking and load a section with annotations ([Connect to a volume](connect-to-a-volume.md)).
6. Post the all-clear in the same Slack thread: what works again, and anything still off.

Docker log limits written by `bootstrap-ubuntu.sh` but not yet active (it printed `containers are running, so the
daemon was NOT restarted.`) can be applied in a window: `sudo systemctl restart docker` on the host, then each
stack's `restart`. That restarts every container on the host, so it needs the notice above.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| An annotator reports **Change not saved** from during the window | They kept tracing through it | Reload the section, check whether the change is there, and make it again if not ([Viking error messages](../reference/viking-error-messages.md)). |
| `ERROR: Timed out after 900s waiting for SQL Server at <host>:<port>` in the Identity log | Identity started while SQL Server was still down | Step 6.2. |
| Everyone has to sign in again | Identity restarted with a different certificate | Expected; say so in the all-clear. |
| `Scheduled section-correction rebuild failed.` in the corrections log during the window | SQL Server or OData was down | Step 6.4. |
| A build owner's build stopped | The compute host restarted | They start it again ([Run the TEM scripts](run-the-tem-scripts.md)). |
