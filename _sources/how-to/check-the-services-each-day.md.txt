---
page-kind: how-to
sources:
  - connectomes-deploy:stack.ps1
  - connectomes-deploy:lib/DockerHostCerts.ps1
  - connectomes-deploy:stacks.psd1
  - Viking:deploy/stacks.psd1
  - Viking:Servers/proxy/docker-compose.yml
  - Viking:Servers/proxy/templates/http.conf.template
  - Viking:Servers/IdentityServer/docker-compose-all.yml
  - Viking:.cursor/skills/deploy-identity-server/SKILL.md
  - Viking:Servers/IdentityServer/scripts/wait-for-sql.sh
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Program.cs
  - Viking:Servers/GrpcAnnotationService/Startup.cs
  - "Viking:Servers/GrpcAnnotationService/docker-compose.yml (annotation-sql, profile local-sql, healthcheck sqlcmd SELECT 1, 5s/5s/30, start 20s)"
  - "connectomes-deploy:stacks.psd1 (nornir-dashboard HealthUrl http://{NORNIR_DASHBOARD_BIND_HOST}:{NORNIR_DASHBOARD_HOST_PORT}/)"
  - "nornir:nornir-builddashboard/Dockerfile and nornir_dashboard/main.py (HEALTHCHECK GET /api/health, 30s/5s/3; returns ok and clients)"
  - "Read-only checks on the dev box, 2026-12-06: docker inspect .Config.Healthcheck and .State.Health of nornir-dashboard-nornir-dashboard-1 and viking-annotation-sql (both healthy); GET /api/health answered 200 {\"ok\":true,\"clients\":0}"
  - Viking:Servers/GrpcSectionCorrectionService/Startup.cs
  - Viking:Servers/GrpcSectionCorrectionService/CorrectionRebuildHostedService.cs
  - Viking:Servers/GrpcSectionCorrectionService/CorrectionRebuildRunner.cs
  - Viking:Servers/certbot/docker-compose.yml
  - Viking:Servers/certbot/renew-loop.sh
  - Sam2Trainer:deploy/stacks.psd1
  - Sam2Trainer:SegmentationServer/docker-compose.yml
  - Sam2Trainer:SegmentationServer/Dockerfile
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/server.py
  - Sam2Trainer:README.md (Gallery hostnames, certificate and access)
  - Sam2Trainer:docker/compose.cursor-dev.yaml
  - Viking:deploy/Install-IisCertificate.ps1
  - "Step 7, tested on the dev box 2026-12-07 (Docker Engine 29.9.3, cgroup v2): both container checks printed the clean line, then listed two throwaway containers (python:3.14-slim-trixie, --memory 64m; one killed in a child process, one in its main process) and were run again after removing them; wsl -- journalctl -k --since yesterday listed the earlier throwaway kills. No running service was changed."
---

# Check the services each day

A five-minute check, from the [dev box](../reference/host-layout.md#dev-box), that every server host and the working Identity are up, every service
answers, no certificate is about to expire and no log is filling with errors.

Annotators notice a dead service only when Viking fails in front of them. This check finds it first. The `stack.ps1` commands
run in PowerShell 7 on the machine you deploy from (the {term}`dev box` or an {term}`operator machine`); every other
command says where it runs. Each option is in [stack.ps1 commands](../reference/stack-commands.md).

## 1. Run the doctor on every host

```powershell
stack.ps1 doctor -Target all
```

Each line starts with `[OK  ]`, `[WARN]`, `[FAIL]` or `[INFO]`. Normal is no `[FAIL]` and the last line
`All checks passed.` for each host. Read these lines first:

| Line | Normal | Act when |
|---|---|---|
| `cert <name> issued by '...', expires <date> (<n> days)` | `[OK  ]`, 30 days or more | `[WARN]` under 30 days: the renewer should have renewed it, read its log (step 3). `[FAIL] ... - renew now` under 14 days, or `- EXPIRED`. |
| `certificate covers all <n> hostnames` | `[OK  ]` | `[FAIL] certificate does not cover: ...` |
| `GPU: <name>, <driver>` (compute host) | `[OK  ]` | `[WARN] nvidia-smi not on PATH` or `nvidia-smi present but failed`: the driver is gone, often after a kernel update. |
| `[viking-proxy] upstream <host>:<port> reachable` (web host) | `[OK  ]` for every upstream | `[WARN] ... did not answer ...`: that service or its host is down. |
| `DNS <name> -> ...` (web host only; other hosts print one `[INFO]` line) | `[OK  ]`; `[WARN] DNS <name> does not resolve yet` for a name no service uses yet, such as the gallery names while the galleries run on the dev box | `[WARN] DNS <name> does not resolve yet` for a name people use: ask IT for the record |

A `[WARN] privkey.pem is not readable by this user` line is normal for a deploy user outside the key's group.
Fixes for every other line: [Read stack.ps1 doctor output line by line](read-stack-doctor-output-line-by-line.md).

## 2. Check that every stack is up and answers

```powershell
stack.ps1 all status -Target all
```

For each stack this prints the containers (`docker compose ps`) and, for stacks with a health URL, one line
`[OK  ] health <url> -> <code>`. Normal:

- every container's `STATUS` is `Up ...`, with `(healthy)` where the container has a {term}`health check`;
- every `health` line starts with `[OK  ]` and ends in an HTTP code below 500.

`(health: starting)` is normal for a few minutes after a start (Identity waits up to 15 minutes for SQL Server; a
segmentation server up to 10 minutes for its model). `(unhealthy)`, `Restarting` or `Exited` is not: read that
stack's log (step 3).

What each health check asks:

| Stack | Health URL (checked by `status`) | Normal answer | Container health check |
|---|---|---|---|
| `viking-proxy` | `http://127.0.0.1/healthz` on the web host | `200`, body `ok` | Same URL |
| `viking-identity` | `https://<identity host>/.well-known/openid-configuration` | `200`, JSON | A script in the image. This stack is a placeholder for network tests; the working Identity is checked below. |
| `viking-annotation` | `https://<annotation host>/` | `200`, `Communication with gRPC endpoints must be made through a gRPC client. ...` | none on the annotation server. With profile `local-sql`, its `annotation-sql` container (`viking-annotation-sql`): `sqlcmd ... -Q "SELECT 1"` every 5 s |
| `viking-corrections` | `https://<corrections host>/` | `200`, the same sentence | none |
| `viking-iis` | `https://websvc.<domain>/` | below 500 | IIS |
| `viking-segmentation` | none (gRPC only) | | `GetServerStatus` over TLS, every 30 s |
| `nornir-dashboard` | `http://<bind host>:<host port>/` (`127.0.0.1:80` by default) | below 500, the dashboard page | `GET /api/health` inside the container, answer `{"ok":true,"clients":<n>}` |
| `viking-certs`, `viking-docs` | none | | `viking-docs`: its own page in the container |

A bind host of `0.0.0.0` or `[::]` is checked on `127.0.0.1`. When a variable in the health URL is not set in the
stack's run env, `status` prints a `[WARN] health check skipped: <VARIABLE>, ... unset (set in <run env path>)` line and
counts the stack as passing. Set the variable in that file to get the check back.

`status` runs on the host itself, so a passing line (code below 500) does not prove the service is reachable from outside.
Step 4 checks that.

### The working Identity

The working Identity is not a `stack.ps1` stack
([Which Identity](update-the-identity-server-safely.md#which-identity)). On the dev box:

% check: skip runs on the dev box
```powershell
docker ps --filter name=identity --format '{{.Names}} {{.Status}}'
Invoke-WebRequest https://identity.codepharm.net:5001/.well-known/openid-configuration -UseBasicParsing | Select-Object StatusCode
docker exec identity-certbot-renewer certbot certificates
```

Normal: `identityserver-identity-all-services-1` is `Up ... (healthy)` and `identity-certbot-renewer` is `Up`; the
discovery document answers `200`; the certificate line reads `VALID: <n> days` with 30 days or more. The renewer
renews it by itself; under 30 days, read the renewer's log (step 3).

## 3. Read the logs for errors

`stack.ps1 <stack> logs` shows a container's console output (`-Tail 200` by default, `-Follow` to watch). Scan
the last day of each stack on its host:

```powershell
stack.ps1 viking-corrections logs -Target web -Tail 500
```

Where each service writes:

| Stack | Console (`stack.ps1 <stack> logs`) | Files on the host (`<root>` is `/srv/docker` on Ubuntu) |
|---|---|---|
| `viking-proxy` | nginx access and error lines | none |
| `viking-certs` | `[viking-certs] ...` lines: each renewal cycle | `<root>/Logs/viking-certs/letsencrypt.log` (certbot's own log) |
| Working Identity (dev box) | `docker logs --tail 500 identityserver-identity-all-services-1` | `D:\src\git\Viking\Servers\IdentityServer\logs\identity-server\`: the management site's `IdentityManagerLogs<date>.json` and `IdentityServerManagement<date>.json`, plain text despite the name. Until Identity is redeployed from Viking `492fe434`, the token issuer's file stays inside the container and is lost when it is recreated; from then on it is in `identity-standalone\`. |
| Its certificate renewer | `docker logs --tail 50 identity-certbot-renewer` | inside the container: `/var/log/letsencrypt/letsencrypt.log` |
| `viking-identity` (placeholder) | `wait-for-sql.sh`, then the three processes | `<root>/Logs/viking-identity/identity-server/`: the same two management-site files per day |
| `viking-annotation` | ASP.NET Core log | none |
| `viking-corrections` | ASP.NET Core log, including each rebuild | none |
| `viking-segmentation` | Python log, one line per request | none; `-Service segmentation-<prefix>` for a model row |
| `viking-iis` | not a container | IIS logs on the IIS host (IIS Manager, **Logging**) |

Normal lines to expect, and the ones that need action:

| Stack | Normal | Needs action |
|---|---|---|
| `viking-certs` | `Certificate unchanged.`; after a renewal `Published <name> to ...` and `Restarting <container> to load the new certificate.` | `certbot failed; details in /var/log/letsencrypt/letsencrypt.log (STACK_LOGS_DIR on the host).` then `Cycle failed; retrying in <n> minutes.` |
| Identity (both) | `SQL Server is ready at <host>:<port>; settling ...` once per start | `ERROR: Timed out after <n>s waiting for SQL Server at <host>:<port>`: SQL Server down or unreachable. `Deleting IdentityServer signing key <kid> ...`: see [Update the Identity server safely](update-the-identity-server-safely.md), Troubleshooting. |
| `viking-corrections` | `Rebuilding corrections for <database> / <StosGroup> ...` after annotation edits | `Section-correction rebuild failed for ...`, `Scheduled section-correction rebuild failed.`, `Skipping <database>: no annotation SQL mapping and no OData endpoint.`, `Identity assignments unavailable (attempt ...)` |
| `viking-segmentation` | `Using device: cuda`, `Server started, TLS gRPC on ...`, `Switched to compiled image encoder` | `Using device: cpu` (no GPU in the container), `CUDA context lost (...); exiting so Docker can restart the process` more than once a day, `Cannot start: ...`, `Background image-encoder compile failed; staying on eager` |

Segmentation problems in detail: [Operate the segmentation server](operate-the-segmentation-server.md).

## 4. Check from outside the campus network

The checks above run on the hosts. Annotators connect from anywhere, so once a day open, from a machine off the
campus network (a phone on mobile data works):

1. `https://identity.codepharm.net:5001/.well-known/openid-configuration`: JSON.
2. `https://identity.codepharm.net:4001/`: the management site.
3. `https://websvc.<domain>/<volume>/OData/`: the OData service document of one volume.

Then open one volume in Viking and move a few sections ([Connect to a volume](connect-to-a-volume.md)): this is
the only check that exercises the annotation, tile and segmentation paths together.

## 5. Check the certificate each name serves

The doctor in step 1 reads the certificate **files** on each Linux host. It does not see three copies that can
expire on their own:

- the IIS host's copy in its certificate store, which nothing renews by itself
  ([Install and renew the IIS certificate](install-and-renew-the-iis-certificate.md));
- the galleries' certificate, which their own renewer on the dev box keeps;
- a renewed file that a running container never loaded.

When one of them expires, Viking can't save or load annotations (IIS), segmentation stops, or reviewers can't sign
in to the gallery. This check asks each public name for the certificate it actually presents and changes nothing.
Run it from the dev box, or better from off the campus network. Add one line per extra segmentation model
(`<prefix>.segmentation.<domain>:443`):

% check: skip needs the live service names
```powershell
$names = 'websvc.<domain>:443', 'identity.codepharm.net:5001', 'identity.codepharm.net:4001',
         'segmentation.<domain>:443', 'gallery.<domain>:443', 'tem.gallery.<domain>:443', 'sem.gallery.<domain>:443'
foreach ($n in $names) {
  $hostName, $port = $n -split ':'
  try {
    $tcp = [Net.Sockets.TcpClient]::new($hostName, [int]$port)
    $ssl = [Net.Security.SslStream]::new($tcp.GetStream(), $false, { $true })
    $ssl.AuthenticateAsClient($hostName)
    $cert = [Security.Cryptography.X509Certificates.X509Certificate2]::new($ssl.RemoteCertificate)
    '{0,-40} expires {1:yyyy-MM-dd} ({2} days)' -f $n, $cert.NotAfter, [int]($cert.NotAfter - (Get-Date)).TotalDays
    $ssl.Dispose(); $tcp.Dispose()
  } catch { '{0,-40} no TLS answer: {1}' -f $n, $_.Exception.Message }
}
```

Normal: every line 30 days or more. The check is **untested** on the segmentation names (gRPC); if they print
`no TLS answer` while Viking segments normally, check them instead with
`openssl s_client -connect segmentation.<domain>:443 -servername segmentation.<domain> -alpn h2 </dev/null | openssl x509 -noout -enddate`.

| Name under 30 days | Where it renews | First check |
|---|---|---|
| `websvc.<domain>` | Web host's `viking-certs`, pushed to IIS by hand | Step 1's `cert` line: if the file is newer, push it ([Install and renew the IIS certificate](install-and-renew-the-iis-certificate.md)). |
| `identity...` | `identity-certbot-renewer` on the dev box | Its `certbot certificates` line ("The working Identity", step 2). |
| `segmentation...` | Web host's `viking-certs`, pushed to the compute host | `stack.ps1 doctor -Target compute`: if the file is newer, the container did not reload it ([Operate the segmentation server](operate-the-segmentation-server.md)). |
| `gallery...` | `annotation-gallery-certbot-renewer` on the dev box | Below. |

On the dev box (read-only):

% check: skip runs on the dev box
```powershell
docker exec annotation-gallery-certbot-renewer certbot certificates
docker logs --tail 50 annotation-gallery-certbot-renewer
```

Normal: the `gallery...` lineage reads `VALID: <n> days` with 30 days or more. The renewer restarts `gallery-router`
after a renewal; a newer file here than the served date above means the router did not reload.

## 6. Check disk space

The caches and logs grow. On each Linux host:

```bash
df -h /srv/docker
```

Act at about 85 % full. The segmentation caches are the largest; see
[Operate the segmentation server](operate-the-segmentation-server.md) for what can go. `stack.ps1 prune -Target
compute` lists old build workspaces, and `-Force` removes them.

## 7. Check for out-of-memory kills

No service container has a memory limit, so when a host runs out of memory the kernel kills the largest process: a
segmentation model, a training run or a Nornir worker. A segmentation server comes back by itself and looks healthy
in step 2, so nothing else on this page shows the kill. Each check below only reads.

**The kernel log since yesterday.** This is the only record that survives a container restart. On the dev box, in
PowerShell:

% check: skip runs on the dev box
```powershell
wsl -- journalctl -k --no-pager --since yesterday | Select-String -Pattern 'Killed process'
```

On each Linux host:

```bash
sudo journalctl -k --no-pager --since yesterday | grep 'Killed process'
```

Normal: nothing printed.

**Each container's flag and counter.** Docker's `OOMKilled` flag and the container's `oom_kill` counter show a kill
since the container last started, including one inside a container that kept running (a trainer data-loader worker,
a Nornir worker). On the dev box, in PowerShell:

% check: skip runs on the dev box
```powershell
$hits = docker ps -a --format '{{.Names}}' | Sort-Object | ForEach-Object {
  $status, $oom = (docker inspect $_ --format '{{.State.Status}} {{.State.OOMKilled}}') -split ' '
  $kills = 0
  if ($status -eq 'running') {
    $line = docker exec $_ cat /sys/fs/cgroup/memory.events 2>$null | Select-String '^oom_kill (\d+)'
    if ($line) { $kills = [int]$line.Matches[0].Groups[1].Value }
  }
  if ($oom -eq 'true' -or $kills -gt 0) { '{0,-45} status={1} OOMKilled={2} oom_kill={3}' -f $_, $status, $oom, $kills }
}
if ($hits) { $hits } else { 'No container has an out-of-memory kill since it started.' }
```

On each Linux host:

```bash
found=0
for c in $(docker ps -a --format '{{.Names}}' | sort); do
  s=$(docker inspect "$c" --format '{{.State.Status}} {{.State.OOMKilled}}'); status=${s% *}; oom=${s#* }
  kills=0
  [ "$status" = running ] && kills=$(docker exec "$c" cat /sys/fs/cgroup/memory.events 2>/dev/null | awk '$1=="oom_kill"{print $2}')
  if [ "$oom" = true ] || [ "${kills:-0}" -gt 0 ]; then
    printf '%-45s status=%s OOMKilled=%s oom_kill=%s\n' "$c" "$status" "$oom" "${kills:-0}"; found=1
  fi
done
[ "$found" = 0 ] && echo 'No container has an out-of-memory kill since it started.'
```

Normal: `No container has an out-of-memory kill since it started.` Any other line names a container (on the dev box
on 2026-12-07, with two throwaway containers killed on purpose):

```text
docs-oomtest40-child                          status=running OOMKilled=true oom_kill=1
docs-oomtest40-main                           status=exited OOMKilled=true oom_kill=0
```

`status=running` with `oom_kill` above 0: a process inside was killed and the container kept running.
`status=exited`: the main process was killed and the container stopped. The check takes about 15 seconds on the dev
box. A container without `cat`, or a host on cgroup v1, counts only by its flag; the kernel log still shows its kills.

Any kill in either check: before restarting anything, follow
[Find and read out-of-memory kills after an incident](find-and-read-out-of-memory-kills-after-an-incident.md). It
names the container and the process, says what was lost, and links the fix for the host.

## 8. Once a week: the annotation databases' capture job

Each volume's database keeps the history of every edit with change data capture. If its SQL Server Agent job stops,
the transaction log grows until annotators can no longer save. The database owner runs the read-only checks in
[Watch the change-data-capture job and transaction log](watch-the-change-data-capture-job-and-transaction-log.md).

## 9. Once a week: the IIS host

Step 2's `viking-iis` line asks only `https://websvc.<domain>/`, which answers below 500 even when one volume's
application pool is stopped and that volume can't save. Once a week, on the IIS host, run the read-only steps 1 to 5
of [Check the IIS host's health](check-the-iis-host.md): pools, each volume's answer, recent 500s, the event log and
the disk.

## When something is down

| What you see | First command |
|---|---|
| A container `Exited` or `Restarting` | `stack.ps1 <stack> logs -Target <host> -Tail 500`, then `stack.ps1 <stack> up -Target <host>` |
| A `[FAIL] health` line, such as a code of 500 or more | The same stack's log |
| Every `health` line on one host fails | `stack.ps1 doctor -Target <host>`: Docker or the certificate |
| `[FAIL]` on the certificate | [TLS](../reference/viking/server/deployment/tls.rst), then `stack.ps1 certs push -From web` for the other hosts |
| A `Killed process` line or an out-of-memory kill in step 7 | [Find and read out-of-memory kills after an incident](find-and-read-out-of-memory-kills-after-an-incident.md), before any restart |
| Works on the host, fails from outside | The proxy's upstream lines in step 1, then [Ports and remote access](../reference/ports-and-remote-access.md) |
| `No targets file at <root>/Run/_host/targets.psd1` from `-Target all` | Copy `host/example.targets.psd1` from connectomes-deploy to `Run/_host/targets.psd1` and fill in the real hosts, or run `Initialize-DockerHost.ps1 -WithTargets`. |

Before restarting Identity or a database-backed stack after a crash, make sure a recent backup exists
([Back up the server data](back-up-the-server-data.md)).
