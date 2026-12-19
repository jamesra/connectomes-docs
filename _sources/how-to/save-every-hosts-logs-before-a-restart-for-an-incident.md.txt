---
page-kind: how-to
sources:
  - "connectomes-deploy:stack.ps1 (logs = compose logs --tail <Tail> --timestamps [--since] [--until], dfa2e73; Save-StackConsoleLog: docker compose logs --no-color --timestamps to Logs/<stack>/<stack>-before-<action>-<time>.log before restart, rebuild and down, newest 20 kept, nothing when the stack has no containers)"
  - "connectomes-deploy:bootstrap-ubuntu.sh (json-file console logs, 5 files of 50 MB)"
  - "Viking:Servers/DataExport/web.config (stdoutLogFile=.\\logs\\stdout, one file per process start)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/web.config (traceFailedRequests for status 500)"
  - "The how-to pages linked in the checklist, which hold each log's location and how to read it"
  - "Microsoft Learn: wevtutil export-log (epl) with /q XPath query; Get-WinEvent -FilterHashtable StartTime and EndTime"
  - "systemd.time(7): journalctl --since accepts a UTC suffix"
  - "Dev box, 2026-12-07, read-only: the step 4 container loop over about 40 containers with a 15-minute window (about 2 minutes, 327 KB); wevtutil epl and the Get-WinEvent CSV export on the dev box's own Application log; the step 7 script on a copy of the dev box Identity's management log folder (119 MB: every address, state and code_challenge value replaced; nothing left by the patterns it looks for). The copies were deleted afterwards."
  - "Not run: the web host, compute host and IIS host steps (no session on those hosts for this page)."
---

(save-incident-logs)=

# Save every host's logs before a restart, for an incident

One checklist that copies, read-only, every log and container state the servers hold about an incident, from the web
host, the compute host, the IIS host and the dev box, before anyone restarts anything; then strips what must not be
shared.

A restart is often the quickest way to give annotators their service back, and it is also the moment the evidence
goes: a recreated container starts with an empty console log, and Docker resets a container's exit code, restart
count and out-of-memory flag whenever it starts again. Without those, nobody can say later whether a failed save, a
missing synapse or a slow export was a server fault, and the same fault comes back. The copy takes about ten minutes.

This page only collects. Where each log is, what it records and what it never records:
[What each server log records](server-logs-table). How to read each one: the "Read the ..." pages linked in the
checklist.

```{important}
Every step reads only: it copies logs and prints state, and changes no container, IIS setting, database or Identity
record. The dev box steps (4, 7) were run there on 2026-12-07. The web host, compute host and IIS host steps were
**not** run for this page. Report what differs to the Docs session.
```

(save-incident-logs-checklist)=

## The checklist

Work down it in order. The first column is what a restart loses; save those first.

| Lost by a restart | Host | What to save | Step |
|---|---|---|---|
| Yes | Web host, compute host, dev box | Each container's state: exit code, restart count, `OOMKilled`, start and finish times, image | 3, 4 |
| Yes, on a recreate | Web host (`viking-proxy`, `viking-docs`, `viking-identity`, `viking-annotation`, `viking-corrections`, `viking-certs`), compute host (`viking-segmentation`, `viking-certs` where it runs, `nornir-build`), dev box (working Identity, galleries, `gallery-router`, trainer, gRPC annotation services, review site) | Each container's console log for the window | 3, 4 |
| No, but it rotates | Linux hosts, dev box | The kernel log for the window (out-of-memory kills, GPU resets) | 3, 4 |
| No, but the newest 20 are kept | Every `stack.ps1` host | `Logs/<stack>/<stack>-before-<action>-<time>.log` from earlier restarts | 3, 4 |
| No, but rotated by count | Web host, dev box | Identity's daily files; `viking-certs`' `letsencrypt.log` | 3, 4 |
| No, but deleted by disk clean-ups | IIS host | W3C request logs, Export `stdout` files, Failed Request Tracing files | 5 |
| No, but overwritten at the size limit | IIS host | Application and System event log for the window | 5 |

The galleries and the trainer run on the dev box today, not on the compute host
([Containers](../explanation/architecture/containers.md)).

(save-incident-logs-window)=

## 1. Write down the window in UTC

Take the time the failure was first seen and the last time things were known to work, and turn them into UTC
([Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md), step 1). Add 15 minutes before
and after. Every command below uses this window.

Note who reported it, the volume, the exact message, and what anyone has already restarted. A restart that already
happened decides what is left: its `before-` file (step 3) may be all there is.

(save-incident-logs-folder)=

## 2. Make the incident folder on the dev box

Keep everything in one folder under the layout's `Logs` folder on the dev box. It is not in git and not shared.

% check: skip runs on the dev box
```powershell
$id  = 'incident-20261206-1540'                 # date and UTC time of the first report
$dir = "D:\Docker\Logs\incidents\$id"
New-Item -ItemType Directory -Force $dir | Out-Null
Set-Content "$dir\notes.txt" @'
Reported: 2026-12-06 07:40 Pacific = 15:40 UTC, by <who>, volume RC1
Message: <exact text>
Window (UTC): 2026-12-06T15:15:00Z to 2026-12-06T16:00:00Z
Restarted so far: nothing
'@
```

Logs hold user names, client addresses and cell labels: never put this folder in git, a shared drive, a chat or a
ticket. Step 7 makes the copy that can be shared.

(save-incident-logs-linux)=

## 3. Web host and compute host

Run this in a shell on the host (`ssh deploy@<host>`, [Ports and remote access](../reference/ports-and-remote-access.md)).
Set `LABEL` to `web` or `compute`, and the window from step 1. It writes one folder in your home directory:

```bash
LABEL=web
SINCE=2026-12-06T15:15:00Z
UNTIL=2026-12-06T16:00:00Z
OUT=~/incident-20261206-1540-$LABEL
mkdir -p "$OUT"
docker ps -a --format '{{.Names}}\t{{.Image}}\t{{.Status}}' > "$OUT/ps.txt"
for c in $(docker ps -a --format '{{.Names}}'); do
  docker inspect "$c" --format '{{.Name}} image={{.Image}} created={{.Created}} restarts={{.RestartCount}} status={{.State.Status}} exit={{.State.ExitCode}} oom={{.State.OOMKilled}} started={{.State.StartedAt}} finished={{.State.FinishedAt}} error={{.State.Error}}' >> "$OUT/state.txt"
  docker logs --timestamps --since "$SINCE" --until "$UNTIL" "$c" > "$OUT/$c.log" 2>&1
done
sudo journalctl -k --utc --no-pager --since "${SINCE%Z} UTC" --until "${UNTIL%Z} UTC" > "$OUT/kernel.txt"
```

- The `--format` on `docker inspect` is on purpose: a plain `docker inspect` prints the container's environment,
  which holds connection strings and secrets. Never save it whole.
- `state.txt` is what a restart resets; [Read a container's logs and find why it restarted](read-a-containers-logs-and-find-why-it-restarted.md),
  step 2, reads it. `kernel.txt` is read by [Find and read out-of-memory kills after an incident](find-and-read-out-of-memory-kills-after-an-incident.md)
  and, on the compute host, [Find why the GPU reset](find-why-the-gpu-reset-and-a-segmentation-server-lost-its-cuda-context.md).
- `docker logs --since` still reads each container's log from its start, so a host with large logs takes a few
  minutes.

Then the files under the layout's `Logs` folder written since the window began: Identity's daily files
(`Logs/viking-identity/`), `viking-certs`' `letsencrypt.log`, and earlier `before-` files. List them with sizes first,
then copy them with their folders:

```bash
sudo find /srv/docker/Logs -type f -newermt "${SINCE%Z} UTC" -printf '%s\t%p\n' | sort -n | tail -n 20
sudo find /srv/docker/Logs -type f -newermt "${SINCE%Z} UTC" -exec cp --parents -p {} "$OUT" \;
sudo chown -R "$USER" "$OUT"
```

Leave out a large build log you don't need by adding `-not -path '*/nornir-build/*'` to the second `find`.

On the dev box, copy the folder over and delete it from the host:

% check: skip runs on the dev box
```powershell
scp -r deploy@<web host>:incident-20261206-1540-web $dir
ssh deploy@<web host> rm -r -- incident-20261206-1540-web
```

With no shell on a host, `stack.ps1 <stack> logs` from the dev box saves one stack's console for the same window,
with a UTC time stamp on each line, for example:

```powershell
stack.ps1 viking-proxy logs -Target web -Since 2026-12-06T15:15:00Z -Until 2026-12-06T16:00:00Z -Tail 100000 > "$dir\viking-proxy.log"
```

`-Tail` still applies inside the window, so keep it large. It saves no state or kernel log, so use it only as a
fallback.

(save-incident-logs-devbox)=

## 4. The dev box

In PowerShell 7 on the dev box, with the window from step 1:

% check: skip runs on the dev box
```powershell
$since = '2026-12-06T15:15:00Z'; $until = '2026-12-06T16:00:00Z'
$out = "$dir\devbox"; New-Item -ItemType Directory -Force $out | Out-Null
docker ps -a --format '{{.Names}}\t{{.Image}}\t{{.Status}}' > "$out\ps.txt"
foreach ($c in docker ps -a --format '{{.Names}}') {
  docker inspect $c --format '{{.Name}} image={{.Image}} created={{.Created}} restarts={{.RestartCount}} status={{.State.Status}} exit={{.State.ExitCode}} oom={{.State.OOMKilled}} started={{.State.StartedAt}} finished={{.State.FinishedAt}} error={{.State.Error}}' >> "$out\state.txt"
  docker logs --timestamps --since $since --until $until $c *> "$out\$c.log"
}
wsl -- journalctl -k --utc --no-pager --since "$($since.TrimEnd('Z')) UTC" --until "$($until.TrimEnd('Z')) UTC" > "$out\kernel.txt"
```

On 2026-12-07 this took about 2 minutes for about 40 containers and wrote 327 KB for a 15-minute window.

Then copy the files that are not in a container's console:

- **Identity's daily files** for the days in the window, from the folder in
  [Find and read Identity's log files](find-and-read-identitys-log-files.md) ("Which program writes what"):
  `Copy-Item <that folder>\identity-server\*20261206* "$out\identity\"` after `New-Item -ItemType Directory "$out\identity"`.
- **`before-` files** from earlier restarts of a dev box stack: `Get-ChildItem D:\Docker\Logs -Recurse -Filter '*-before-*.log' | Where-Object LastWriteTime -gt (Get-Date).AddDays(-1)`, then copy those.
- **The training run's own log**, if a run was affected: [Watch a training run's health](watch-a-training-runs-health.md)
  says where it is.
- The dev box's older {term}`reverse proxy` logs in **Pacific** time, not UTC; note that next to its file.

(save-incident-logs-iis)=

## 5. The IIS host

Restarting a pool or IIS does not delete its files, but the disk clean-up in
[Check the IIS host's health](check-the-iis-host.md), step 6, does, and the event logs overwrite their oldest entries.
Copy them now.

**From the dev box, over the IIS host's administrative share** (read-only copies; an account in the host's
Administrators group):

% check: skip runs against the IIS host's admin share
```powershell
$iis = '\\<iis-host>\c$'
$out = "$dir\iis"; New-Item -ItemType Directory -Force "$out\w3c", "$out\export", "$out\frt" | Out-Null
# W3C request logs: the files roll over at Pacific midnight, so take the day before and the day after too.
'261205', '261206', '261207' | ForEach-Object {
  Copy-Item "$iis\inetpub\logs\LogFiles\W3SVC<site id>\u_ex$_.log" "$out\w3c\" -ErrorAction SilentlyContinue
}
# Export's stdout files of the volume, started since the day before the window.
Get-ChildItem "$iis\inetpub\wwwroot\<volume>\Export\logs" -Filter 'stdout_*.log' |
  Where-Object LastWriteTime -gt ([datetime]'2026-12-05') | Copy-Item -Destination "$out\export\"
# Failed Request Tracing: only the newest few dozen are kept.
Copy-Item "$iis\inetpub\logs\FailedReqLogFiles\W3SVC<site id>\fr*.xml" "$out\frt\" -ErrorAction SilentlyContinue
```

`<site id>` is the number in the site's log folder name
([Read the IIS W3C log for one request](read-iis-log-one-request-file)). Which file holds which UTC hours:
the same section.

**The event logs cannot be read from outside the host**
([Find why one Viking save failed](find-why-one-viking-save-failed-on-the-wcf-annotation-server.md), sources). Ask
the person who has a session on the IIS host to run this there, in PowerShell 7 as administrator, and to send you the
two files from `C:\Temp\<incident>` by a non-shared route:

% check: skip runs on the IIS host
```powershell
$from = ([datetimeoffset]'2026-12-06T15:15:00Z').LocalDateTime
$to   = ([datetimeoffset]'2026-12-06T16:00:00Z').LocalDateTime
$out  = 'C:\Temp\incident-20261206-1540'; New-Item -ItemType Directory -Force $out | Out-Null
foreach ($log in 'Application', 'System') {
  Get-WinEvent -FilterHashtable @{ LogName = $log; StartTime = $from; EndTime = $to } -ErrorAction SilentlyContinue |
    Select-Object @{ n = 'TimeUtc'; e = { $_.TimeCreated.ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ss.fffZ') } },
      Id, ProviderName, LevelDisplayName, Message |
    Export-Csv "$out\$log-events.csv"
}
```

`Get-WinEvent` takes local times, so the two `[datetimeoffset]` lines turn the UTC window into the host's local time;
the CSV gives each event in UTC. For a copy Event Viewer can open,
`wevtutil epl Application $out\Application.evtx "/q:*[System[TimeCreated[@SystemTime>='2026-12-06T15:15:00.000Z' and @SystemTime<='2026-12-06T16:00:00.000Z']]]"`
exports the same window (times in UTC there). How to read them: [Check the IIS host's health](check-the-iis-host.md),
step 4.

(save-incident-logs-after)=

## 6. Restart, then add the `before-` file

Now restart what needs it, through its own page. `stack.ps1 <stack> restart`, `rebuild` and `down` save one more
`Logs/<stack>/<stack>-before-<action>-<time>.log` on that host ([Stack commands](../reference/stack-commands.md)):
copy it into the incident folder too. A `docker restart`, an `up` with a new image, a reboot or a Docker Desktop
restart saves nothing, which is why steps 3 and 4 come first. Add what you restarted, and when (UTC), to `notes.txt`.

(save-incident-logs-strip)=

## 7. Make a copy that can be shared

Never send the incident folder. To send log lines to a code owner or paste them in an issue, make a stripped copy:
sign-in codes, tokens, e-mail addresses and IP addresses replaced, each address by the same `<addr-n>` everywhere, so
you can still tell callers apart. Put the user names and private host names you saw in `$names`:

% check: skip runs on the dev box
```powershell
$names = @('<user name>', '<private host name>')   # replaced by <name>
$addr  = @{}
$rules = @(
  @('eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]*', '<jwt>'),
  @('(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+', 'Bearer <token>'),
  @('(?i)\b(code|state|nonce|session_state|code_challenge|code_verifier|id_token_hint|id_token|access_token|refresh_token|client_secret|password)=[^&\s"'']+', '$1=<removed>'),
  @('[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', '<email>')
)
$ip = '(?<![\w.:])(?:(?:[0-9A-Fa-f]{0,4}:){2,6}(?:\d{1,3}\.){3}\d{1,3}|(?:[0-9A-Fa-f]{1,4}:){7}[0-9A-Fa-f]{1,4}|(?:[0-9A-Fa-f]{1,4}:)*(?:[0-9A-Fa-f]{1,4})?::(?:[0-9A-Fa-f]{1,4}:)*[0-9A-Fa-f]{1,4}|(?:\d{1,3}\.){3}\d{1,3})(?![\w.])'
$shared = "$dir-shared"
Get-ChildItem $dir -Recurse -File | Where-Object Extension -ne '.evtx' | ForEach-Object {
  $text = Get-Content -Raw -LiteralPath $_.FullName
  foreach ($r in $rules) { $text = $text -replace $r[0], $r[1] }
  $text = [regex]::Replace($text, $ip, [Text.RegularExpressions.MatchEvaluator]{
    param($m) if (-not $addr.ContainsKey($m.Value)) { $addr[$m.Value] = "<addr-$($addr.Count + 1)>" }; $addr[$m.Value] })
  foreach ($n in $names) { $text = $text -replace "\b$([regex]::Escape($n))\b", '<name>' }
  $dest = Join-Path $shared ([IO.Path]::GetRelativePath($dir, $_.FullName))
  New-Item -ItemType Directory -Force (Split-Path $dest) | Out-Null
  Set-Content -LiteralPath $dest -Value $text -NoNewline
}
"$($addr.Count) addresses replaced; shareable copy in $shared"
```

What it does not catch, so check by hand before sending:

- **User names and display names** not in `$names`, and **cell labels and notes** in OData queries. Search the copy
  for each name you know: `Select-String -Path "$shared\*" -Pattern '<name>' -SimpleMatch -List`.
- **`.evtx` files**: they are skipped. Send the CSV from step 5 instead.
- **Version numbers that look like addresses** (`4.0.30319.0` is left alone, but a four-part version with parts of
  three digits or fewer, `1.2.3.4`, becomes `<addr-n>`).

Even stripped, send only the lines that matter, not the whole copy.

(save-incident-logs-keep)=

## 8. Keep and delete

Keep the incident folder until the fix is released and the incident is closed, then delete it and its `-shared`
copy by their exact paths. Check that no host still holds an `incident-*` folder in the home directory (step 3).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| A container's `.log` file is empty | Nothing in the window, or the container was recreated after it | Widen the window; then look for a `before-` file (step 6) from that recreate. |
| `Error response from daemon: No such container: <c>` | It was removed between the list and the loop | Normal for a one-off container; the rest are saved. |
| `-- No entries --` in `kernel.txt` | Nothing from the kernel in the window, or the host rebooted since | Add `-b -1` for the boot before ([Find and read out-of-memory kills](find-and-read-out-of-memory-kills-after-an-incident.md), step 2). |
| `cp: cannot stat` or `Permission denied` in step 3's `find` | A file rotated away while copying, or `sudo` was left out | Run the `find` again with `sudo`. |
| `Permission denied (publickey)` from `scp` | No key for that host on this machine | [Ports and remote access](../reference/ports-and-remote-access.md), SSH access. |
| `Copy-Item : Access to the path ... is denied` on `\\<iis-host>\c$` | The account is not an administrator on the IIS host | Ask the IIS host's administrator to copy the files. |
| `Failed to export log Application. The file exists.` | `wevtutil epl` does not overwrite | Use a new file name, or add `/ow:true`. |
| The step 5 CSV is empty | No events in the window, or the window was passed as local time | Check the two `[datetimeoffset]` lines end in `Z`. |
| Step 7 is slow | It reads every file whole | About 30 s for 119 MB on the dev box; leave large unneeded files out of the incident folder. |

## Related

- [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md): from the user's message to
  the line.
- [Plan a maintenance window](plan-a-maintenance-window.md): planned restarts.
- [Clock sync on the hosts](../explanation/clock-sync-on-the-hosts-and-what-a-skewed-clock-breaks.md): when two
  hosts' times for one event disagree.
