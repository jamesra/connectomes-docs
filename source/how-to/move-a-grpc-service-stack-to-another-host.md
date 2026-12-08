---
page-kind: how-to
sources:
  - "Viking:deploy/stacks.psd1 at f8dddf017 (viking-annotation and viking-corrections: compose files, Required keys, Ports 5011 and 41443, HealthUrl https://{VIKING_HOSTNAME_*}/)"
  - "Viking:Servers/GrpcAnnotationService/docker-compose.yml (run env as the container environment; GRPC_ANNOTATION_HTTPS_PORT; VIKING_ANNOTATION_CLIENT_SECRET required at interpolation; /certs mounted read-only; viking.tls-reload label; VIKING_ANNOTATION_IMAGE)"
  - "Viking:Servers/GrpcAnnotationService/Dockerfile (entrypoint: a self-signed localhost certificate when the shared one is not mounted)"
  - "Viking:Servers/GrpcSectionCorrectionService/docker-compose.yml (VIKING_CORRECTIONS_DIR/corrections, VIKING_CORRECTIONS_CACHE_DIR, SECTION_CORRECTION_HTTPS_PORT, 443 bound only once the certificate folder exists)"
  - "Viking:Servers/GrpcSectionCorrectionService/CorrectionRebuildHostedService.cs and CorrectionRebuildRunner.cs (RunOnStartup; a current published set is skipped unless Force)"
  - "Viking:deploy/examples/example.viking-annotation.run.env, example.viking-corrections.run.env, example.viking-proxy.run.env"
  - "Viking:Servers/proxy/docker-compose.yml (VIKING_UPSTREAM_ANNOTATION default host.docker.internal:5011, VIKING_UPSTREAM_CORRECTIONS default host.docker.internal:41443)"
  - "connectomes-deploy:stack.ps1 at 207d3c2 (Invoke-OnTargets uses the target's Stacks for all and -Images; Copy-SharedSecret and its messages, the secrets new hint only for keys viking-identity generates; Test-SharedClientSecretName; Test-StackHealth prints 'via <address>'; certs push; doctor's viking-proxy upstream probe and messages; down = compose down)"
  - "Viking:deploy/examples/example.viking-annotation.run.env at 25205e908 (VIKING_ANNOTATION_CLIENT_SECRET goes in the host secrets.env)"
  - "connectomes-deploy:lib/StackLib.ps1 (Test-StackRequired messages; Get-CertificateHostnames)"
  - "connectomes-deploy:lib/DockerHostCerts.ps1 (Send-DockerHostCertificate: certs reload on a Linux target without viking-certs)"
  - "connectomes-deploy:Initialize-DockerHost.ps1 at 207d3c2 (-Stacks appends missing stacks to NORNIR_DOCKER_HOST_STACKS, never removes, prints 'added <stack> to NORNIR_DOCKER_HOST_STACKS'; never overwrites a file)"
  - "connectomes-deploy:host/example.targets.psd1, host/example.host.env, host/example.host.secrets.env"
  - "Viking:Documentation/source/deployment/tls.rst at 25205e908"
  - "Written from the code at the commits above; no host, container, proxy or certificate was changed or rehearsed for this page."
---

# Move a gRPC service stack to another host

Move `viking-annotation` or `viking-corrections` from one `stack.ps1` host to another without changing the public
name Viking and VikingAU use, then switch the proxy over and keep a way back.

The public name (`annotation.<domain>`, `corrections.<domain>`) stays the same. Only the proxy's upstream for that
name changes, so clients need no new VikingXML or settings. The annotation databases stay on the SQL Server: the move
copies settings, secrets and, for corrections, the published correction maps, never annotations.

Commands run on the dev box in PowerShell 7 unless a step says otherwise. `<old>` and `<new>` are {term}`target` names in
`Run/_host/targets.psd1`; `<old-ssh>` and `<new-ssh>` are their `Ssh` values. `<stack>` is `viking-annotation` or
`viking-corrections`. Paths assume Ubuntu hosts (`/srv/docker`); on a Windows host the root is `D:\Docker`. Every
option: [stack.ps1 commands](../reference/stack-commands.md).

```{warning}
Switching the proxy (step 9) restarts it: every public name stops for a few seconds and open connections are cut.
Do it in an announced window ([Plan a maintenance window](plan-a-maintenance-window.md)). Steps 1 to 8 change
nothing users see.
```

## What moves

| | `viking-annotation` | `viking-corrections` |
|---|---|---|
| Run env (`Run/<stack>/<stack>.run.env`) | `ConnectionStrings__AnnotationConnection`, `IdentityServer__ClientId`, `IdentityServer__AnnotationServerName`, `GRPC_ANNOTATION_HTTPS_PORT`, `VIKING_ANNOTATION_IMAGE` (if set) | `CorrectionService__Name`, `IdentityServer__ClientId`, `AnnotationConnections__<VOL>`, `AnnotationConnectionTemplate`, `Rebuild__*`, `SECTION_CORRECTION_HTTPS_PORT`, `VIKING_CORRECTIONS_CACHE_DIR`, `VIKING_CORRECTIONS_IMAGE` (those set) |
| Shared secret | `VIKING_ANNOTATION_CLIENT_SECRET` (Identity's API secret) | `VIKING_CORRECTIONS_CLIENT_SECRET` |
| Host-wide keys that must match | `VIKING_DOMAIN`, `TLS_CERT_NAME`, `VIKING_HOSTNAME_ANNOTATION`, `VIKING_IDENTITY_URL` | `VIKING_DOMAIN`, `TLS_CERT_NAME`, `VIKING_HOSTNAME_CORRECTIONS`, `VIKING_IDENTITY_URL`, `VIKING_IDENTITY_API_URL`, `VIKING_CORRECTIONS_DIR` |
| `Data/` | Nothing | `Data/viking-corrections/corrections` (published maps) and `cache` |
| Host port | 5011 | 41443 |
| Proxy key | `VIKING_UPSTREAM_ANNOTATION` | `VIKING_UPSTREAM_CORRECTIONS` |

The run env holds the SQL login. Copy files; never print them, paste them into chat or put values on a command line.

## Before you start

1. **The new host is set up** ([Set up the server hosts](set-up-server-hosts.md)): the layout root, Docker, a Viking
   checkout on `dev` named by `VIKING_REPO_ROOT_HOST` in its `host.env`, and an entry in the dev box's
   `targets.psd1`. `stack.ps1 doctor -Target <new>` shows no `[FAIL]`.
2. **The network allows it.** Ask whoever runs the firewalls for:
   - the stack's port (5011 or 41443) on the new host, open to the web host only
     ([Ports and remote access](../reference/ports-and-remote-access.md));
   - the SQL Server's port 1433 from the new host. The SQL Server accepts only listed hosts, and both services read
     the annotation databases (corrections falls back to OData without SQL, more slowly);
   - HTTPS from the new host to Identity and, for corrections, to the volume servers its VikingXML endpoints name.
3. **The port is free on the new host.** On the dev box, `Deploy-AnnotationGrpc.ps1` projects take ports from 5011
   up. Check:

   ```bash
   ssh <new-ssh> "docker ps --filter publish=5011 --format '{{.Names}}'"
   ```

   No output means free. Otherwise pick another port; step 3 sets it.

## 1. Note the current state (read-only)

1. Which host runs the stack now, and its health:

   ```powershell
   stack.ps1 <stack> status -Target <old>
   ```

2. The keys the old host's run env sets, names only:

   ```bash
   ssh <old-ssh> "grep -oE '^[A-Za-z_][A-Za-z0-9_]*=' /srv/docker/Run/<stack>/<stack>.run.env"
   ```

3. Where the shared secret lives on the old host (prints file names, not values). It belongs in the host secrets
   file, `Run/_host/secrets/secrets.env`, not the stack's own `secrets/secrets.env` or run env:

   ```bash
   ssh <old-ssh> "grep -l '^VIKING_ANNOTATION_CLIENT_SECRET=' /srv/docker/Run/_host/secrets/secrets.env /srv/docker/Run/viking-annotation/secrets/secrets.env /srv/docker/Run/viking-annotation/viking-annotation.run.env"
   ```

   For corrections, the key is `VIKING_CORRECTIONS_CLIENT_SECRET` and the folder `viking-corrections`.

4. The proxy's current upstream key for the name, on the web host:

   ```bash
   grep -E '^VIKING_UPSTREAM_(ANNOTATION|CORRECTIONS)=' /srv/docker/Run/viking-proxy/viking-proxy.run.env
   ```

   No line means the default: the web host itself (`host.docker.internal:5011` or `:41443`). Write the line, or its
   absence, down: the roll-back puts it back.

## 2. Add the stack to the new host

1. On the dev box, add `<stack>` to the new target's `Stacks` list in `Run/_host/targets.psd1`. `stack.ps1 all
   -Target <new>` and `-Images` read this list.
2. On the new host, add the stack to `NORNIR_DOCKER_HOST_STACKS` in `host.env` and make its folders and template
   run env (existing files are never overwritten; stacks already in the list stay):

   ```bash
   pwsh /srv/connectomes-deploy/Initialize-DockerHost.ps1 -Stacks <stack> -SkipDoctor
   ```

   It prints `added    <stack> to NORNIR_DOCKER_HOST_STACKS`.

## 3. Copy the settings and secrets

1. Copy the stack's `Run/` folder from the old host to the new one, through the dev box (`scp -3`), with modes
   kept. It replaces the template from step 2:

   ```bash
   scp -3 -rp <old-ssh>:/srv/docker/Run/<stack> <new-ssh>:/srv/docker/Run/
   ssh <new-ssh> "chmod 700 /srv/docker/Run/<stack>/secrets; find /srv/docker/Run/<stack> -type f -exec chmod 600 {} +"
   ```

   Add the target's `SshOptions` (for example `-P 2222` for scp) when it has any.
2. Copy the shared secret into the new host's `Run/_host/secrets/secrets.env`, without printing it:

   ```powershell
   stack.ps1 secrets copy VIKING_ANNOTATION_CLIENT_SECRET -From <old> -To <new>
   ```

   For corrections: `stack.ps1 secrets copy VIKING_CORRECTIONS_CLIENT_SECRET -From <old> -To <new>`. Never run
   `secrets new` for these keys on the new host: a generated value is one Identity does not know, and every token is
   refused. If step 1.3 found the key only in the stack's own files, step 3.1 already copied it there; move it to
   the host secrets file on both hosts in an editor.
3. If step 3 of "Before you start" found port 5011 or 41443 taken, open the new host's run env in an editor and set
   `GRPC_ANNOTATION_HTTPS_PORT` (or `SECTION_CORRECTION_HTTPS_PORT`) to the free port. Use that port wherever this
   page says 5011 or 41443.
4. If the run env sets `VIKING_CORRECTIONS_CACHE_DIR`, check the path exists on the new host, or delete the line to
   use `Data/viking-corrections/cache`.

## 4. Match the host-wide keys

These keys come from `host.env`, not the run env, and must name the same domain, certificate and Identity on both
hosts. They hold names, not secrets, so print them on each host and compare:

```bash
ssh <old-ssh> "grep -E '^(VIKING_DOMAIN|TLS_CERT_NAME|VIKING_HOSTNAME_[A-Z_]+|VIKING_IDENTITY_URL|VIKING_IDENTITY_API_URL|VIKING_CORRECTIONS_DIR|TLS_KEY_GID)=' /srv/docker/Run/_host/host.env"
ssh <new-ssh> "grep -E '^(VIKING_DOMAIN|TLS_CERT_NAME|VIKING_HOSTNAME_[A-Z_]+|VIKING_IDENTITY_URL|VIKING_IDENTITY_API_URL|VIKING_CORRECTIONS_DIR|TLS_KEY_GID)=' /srv/docker/Run/_host/host.env"
```

Copy any line the new host lacks or has differently, except `VIKING_CORRECTIONS_DIR`: that one is a path on the
host, so set it only if the new host keeps the maps somewhere other than `Data/viking-corrections`. Then check the
stack's settings resolve:

```powershell
stack.ps1 <stack> config -Target <new>
```

It ends without an error when the settings are complete. `is empty or a placeholder` lines name a key still missing (see Troubleshooting).

## 5. Copy the correction maps (viking-corrections only)

At start the service checks every assigned volume and skips those whose published maps are current, so copying the
maps lets it serve at once instead of rebuilding every volume first:

```bash
ssh <new-ssh> "mkdir -p /srv/docker/Data/viking-corrections"
scp -3 -rp <old-ssh>:/srv/docker/Data/viking-corrections/corrections <new-ssh>:/srv/docker/Data/viking-corrections/
```

If `VIKING_CORRECTIONS_DIR` is set on either host, use `<that dir>/corrections` instead. Leave `cache` behind: the
service fills it again. Without this step the move still works; Viking shows uncorrected positions for a volume
until its rebuild finishes ([Operate the section-correction service](operate-the-section-correction-service.md)).

## 6. Put the certificate on the new host

The service presents the shared certificate itself; the proxy only passes the connection through. Without it,
`viking-annotation` starts with a self-signed `localhost` certificate and `viking-corrections` does not open its
port at all.

1. If the new host is not yet a push target, set `CertPush = $true` on its entry in `targets.psd1`. From now on
   every renewal must reach it: [Check and push the shared certificate after each renewal](check-and-push-the-shared-certificate-after-each-renewal.md).
2. Push the web host's certificate to it:

   ```powershell
   stack.ps1 certs push -From web -Target <new>
   ```

3. Check it arrived:

   ```powershell
   stack.ps1 certs status -Target <new>
   ```

   The `cert <name> issued by '...', expires <date> (<n> days)` line must show `[OK  ]`.

## 7. Start the stack on the new host

1. Fast-forward the new host's checkouts and build the image there (nothing starts yet):

   ```powershell
   stack.ps1 <stack> build -Target <new> -Sync
   ```

   The annotation and corrections images are not published on GHCR, so each host builds them from its checkout.
2. Start it:

   ```powershell
   stack.ps1 <stack> up -Target <new>
   ```

3. Read its log for errors at start:

   ```powershell
   stack.ps1 <stack> logs -Target <new> -Tail 50
   ```

The `[OK  ] health https://<name>/ via <address> -> <code>` line that `up` prints follows DNS: `<address>` is the proxy's,
so until step 9 it describes the old copy. Step 8 checks the new one.

Both copies now run against the same databases. That is safe for a short overlap: the gRPC annotation service
keeps no state of its own, and a second correction service only repeats rebuilds into its own folder.

## 8. Check the new copy through the proxy, before switching (read-only)

Ask the running proxy to open the public name at the new host's port. This proves the route, the port, the firewall
and the certificate together, without changing the proxy. On the web host:

```bash
stack.ps1 viking-proxy exec -- curl -s -o /dev/null -w '%{http_code} %{errormsg}\n' --connect-to <name>:443:<new host>:5011 https://<name>/
```

`<name>` is the public name (`annotation.<domain>`), `<new host>` the name or address the proxy will use for the new
host, and 41443 replaces 5011 for corrections. Any HTTP status (a three-digit number other than `000`) means it works. `000` with a message
means it does not; the Troubleshooting table names the cause.

## 9. Switch the proxy (users notice)

At the announced time, on the web host:

1. Back up the proxy's run env:

   ```bash
   cp /srv/docker/Run/viking-proxy/viking-proxy.run.env /srv/docker/Run/viking-proxy/viking-proxy.run.env.bak-$(date +%Y%m%d-%H%M%S)
   ```

2. In `/srv/docker/Run/viking-proxy/viking-proxy.run.env`, set the upstream to the new host:

   ```text
   VIKING_UPSTREAM_ANNOTATION=<new host>:5011
   ```

   or `VIKING_UPSTREAM_CORRECTIONS=<new host>:41443`. A value is `host:port`, never a URL.
3. Restart the proxy. The upstreams are filled in only when the container starts, so a reload is not enough
   ([Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md), "Reload or restart"):

   ```bash
   stack.ps1 viking-proxy restart
   ```

## 10. Check the switch

1. The name answers through the proxy:

   ```bash
   stack.ps1 viking-proxy exec -- curl -s -o /dev/null -w '%{http_code} %{errormsg}\n' --resolve <name>:443:127.0.0.1 https://<name>/
   ```

2. The proxy reaches the new upstream. On the dev box:

   ```powershell
   stack.ps1 doctor -Target web
   ```

   Look for `[viking-proxy] upstream <new host>:5011 reachable`.
3. Real traffic arrives at the new host. After a user or a VikingAU run has used the service:

   ```powershell
   stack.ps1 <stack> logs -Target <new> -Tail 50
   ```

   Request lines appear there and stop in `stack.ps1 <stack> logs -Target <old>`. How to read them:
   [Read the gRPC annotation service's log for one user report](read-the-grpc-annotation-services-log-for-one-user-report.md);
   for corrections, the Status item of the console menu in
   [Operate the section-correction service](operate-the-section-correction-service.md), run with `-Target <new>`.

## 11. Stop the old copy

When step 10 passes, take the old copy down and out of the old host's lists, keeping its files for the roll-back:
[Retire a stack from a host](retire-a-stack-from-a-host.md). Its first step is the `down`; leave the clean-up steps
for after the keep period that page gives.

Then update [Ports and remote access](../reference/ports-and-remote-access.md) if your site keeps a copy of which
host publishes which port.

## Roll back

| Where you are | Do |
|---|---|
| Before step 9 | `stack.ps1 <stack> down -Target <new>`. Nothing users see changed. |
| After step 9, old copy still running | Copy the backup from step 9.1 over `viking-proxy.run.env`, `stack.ps1 viking-proxy restart` on the web host, check as in step 10 with the old host. Then `down` on the new host. |
| After step 11 | On the old host, `pwsh /srv/connectomes-deploy/Initialize-DockerHost.ps1 -Stacks <stack> -SkipDoctor` puts `<stack>` back in `NORNIR_DOCKER_HOST_STACKS`; add it to its `Stacks` in `targets.psd1`, then `stack.ps1 <stack> up -Target <old>` (its `Run/` folder and image are still there). Push the current certificate to it first if a renewal happened since (step 6). Then put the proxy back as in the row above. |

Correction maps the new copy built are not needed on the old one: its next check rebuilds any volume whose
annotations changed.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `[<stack>] ConnectionStrings__AnnotationConnection is empty or a placeholder (...)`, then `Stack <stack> is not configured.` | The run env on the new host is still the template. | Step 3.1. |
| `[<stack>] VIKING_ANNOTATION_CLIENT_SECRET is empty or a placeholder (...)` | The shared secret is in the old host's `host` secrets file and was not copied. | Step 3.2. |
| `<KEY> is not set on <old> (set it by hand in <old>'s Run/_host/secrets/secrets.env; viking-identity does not generate it).` | `secrets copy` reads only the host secrets file, and the old host keeps the key in the stack's own files (step 1.3). | Move the line to `Run/_host/secrets/secrets.env` on the old host in an editor, then run step 3.2 again. Never generate a new value: Identity holds the old one. |
| `[<stack>] VIKING_REPO_ROOT_HOST is not set in host.env (this stack runs from that checkout)` | The new host has no Viking checkout in `host.env`. | Clone Viking on `dev` and set the key ([Set up the server hosts](set-up-server-hosts.md)). |
| `up` fails with `Bind for 0.0.0.0:5011 failed: port is already allocated` | Another container on the new host publishes the port. | Step 3.3, and use the new port in steps 8 and 9. |
| Step 8 prints `000 SSL certificate problem: self-signed certificate` | `viking-annotation` found no certificate in `Certs/<name>/` and made its own. | Step 6, then `stack.ps1 <stack> restart -Target <new>`. |
| Step 8 prints `000 Failed to connect to <new host> port <port> ...` | The port is closed between the web host and the new host, the service is not up, or (corrections) it has no certificate and did not open the port. | Check the firewall request, `stack.ps1 <stack> status -Target <new>`, and step 6. |
| Step 8 prints `000 SSL: no alternative certificate subject name matches target hostname '<name>'` | The new host has a certificate that does not name the host (another `TLS_CERT_NAME` folder). | Step 4 (`TLS_CERT_NAME`), then step 6. |
| `stack.ps1 doctor`: `[viking-proxy] upstream <host>:<port> did not answer within 3 s (route or ACL from this host, or the service is down)`, or `... did not answer (<reason>): route or ACL from this host, or the service is down` (the port refused, or the name does not resolve) | The proxy cannot reach the new host. | As the row above. Until fixed, roll back the proxy. |
| The log on the new host shows SQL login or network errors at start | The new host cannot reach the SQL Server, or the login is wrong. | Ask for port 1433 from the new host (Before you start, item 2). The login moved unchanged in step 3.1. |
| Requests reach the new host but every call is refused as `Unauthenticated` | The Identity pair does not match, or `VIKING_IDENTITY_URL` differs from the old host's. | Steps 3.2 and 4. For the annotation pair: [Register or replace the gRPC annotation introspection client](register-or-replace-the-grpc-annotation-introspection-client.md). |
| A renewal later breaks the name with an expired certificate | The new host is not in the certificate push. | Step 6.1. |
