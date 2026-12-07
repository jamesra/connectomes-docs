---
page-kind: how-to
sources:
  - "connectomes-deploy:Initialize-DockerHost.ps1 at 207d3c2 (-Stacks appends to NORNIR_DOCKER_HOST_STACKS and never removes, so removal is a hand edit)"
  - "Viking:Documentation/source/deployment/tls.rst at 25205e908 (retiring a service keeps its name until TLS_HOSTNAMES is written out)"
  - "connectomes-deploy:stack.ps1 at 207d3c2 (down = compose down, logs saved to Logs/<stack>/<stack>-before-down-<time>.log first; up/restart/rebuild/config check required keys, down does not; all uses NORNIR_DOCKER_HOST_STACKS; -Target all uses the target's Stacks)"
  - "connectomes-deploy:lib/StackLib.ps1 (Get-CertificateHostnames: TLS_HOSTNAMES or every VIKING_HOSTNAME_*, defaults filled in, plus names.d/*.names)"
  - "Viking:Servers/certbot/docker-compose.yml and renew-loop.sh at f8dddf017 (every VIKING_HOSTNAME_* defaults to <label>.<domain>; names.d/*.names added; certbot certonly --expand with one -d per name; a failed run keeps the published certificate)"
  - "Viking:deploy/stacks.psd1 (DataDirs: viking-proxy models.d, viking-certs names.d)"
  - "Viking:Servers/GrpcAnnotationService/docker-compose.yml (no Data/ folder; profile local-sql keeps a named volume; VIKING_ANNOTATION_CLIENT_SECRET :? at interpolation)"
  - "Viking:Servers/GrpcSectionCorrectionService/docker-compose.yml (Data/viking-corrections/corrections and cache)"
  - "Viking:Servers/IdentityServer/docker-compose-all.yml (Data/viking-identity/DataProtectionKeys)"
  - "Viking:Servers/docs/docker-compose.yml (Data/viking-docs: the synced site)"
  - "Viking:Servers/proxy/docker-compose.yml (default upstreams on host.docker.internal)"
  - "Sam2Trainer:SegmentationServer/rebuild-and-start.ps1 (writes segmentation.names)"
  - "connectomes-docs:source/how-to/back-up-the-server-data.md (what is rebuildable)"
  - "Written from the code at the commits above; nothing was stopped, removed or rehearsed for this page."
---

# Retire a stack from a host

Take one `stack.ps1` stack off a host for good: stop it, take it out of the host's lists, decide what happens to its
public name, and remove its images and files after a keep period, with a backup of what can't be rebuilt.

Use this after [moving a stack to another host](move-a-grpc-service-stack-to-another-host.md), or when a service is
no longer offered at all. Containers someone started outside the stacks are on
[Find containers a host runs outside its stacks](find-containers-a-host-runs-outside-its-stacks.md); a segmentation
model row is on [Retire or rename a segmentation model row safely](retire-or-rename-a-segmentation-model-row-safely.md).

Commands run on the dev box in PowerShell 7 unless a step says otherwise. `<host>` is the target name in
`Run/_host/targets.psd1`, `<host-ssh>` its `Ssh` value, `<stack>` the stack key. Paths assume an Ubuntu host
(`/srv/docker`); on Windows the root is `D:\Docker`.

## Keep, back up or delete

| What | Rebuildable? | Do |
|---|---|---|
| Containers | Yes, from the image and `Run/` | Removed by `down` in step 1. |
| `Run/<stack>/` (settings, SQL logins, secrets) | Only with work | Archive to encrypted storage (step 5), then delete. |
| Image | Yes (build or pull) | Keep through the keep period: it is the quick way back. |
| `Data/<stack>/` | Depends on the stack (table below) | Back up what isn't rebuildable, then delete. |
| `Logs/<stack>/` | No, but rarely needed | Keep until any incident that involves the stack is closed. |

**Keep period: 14 days** after the stack stopped, or until its replacement has run that long without a roll-back.
Until then, delete nothing in steps 5 to 7.

| Stack | `Data/<stack>/` holds | Before deleting |
|---|---|---|
| `viking-annotation` | Nothing. With the `local-sql` profile, a named Docker volume holds a throwaway test database. | Nothing to keep. |
| `viking-corrections` | `corrections/` (published maps; `VIKING_CORRECTIONS_DIR` moves it) and `cache/` | Nothing: the service rebuilds both from the annotations. |
| `viking-identity` | `DataProtectionKeys/`: unlocks Identity's signing keys | Keep a copy with the grants database's backup ([Back up the server data](back-up-the-server-data.md)). Losing it signs everyone out. |
| `viking-docs` | The synced copy of the documentation site | Nothing: it syncs again from git. |
| `viking-proxy` | `models.d/` route files | Keep any `*.map` you wrote by hand with the `Run/` archive. |
| `viking-certs` | `names.d/`, the ACME webroot; certbot's account and lineage sit in named Docker volumes | Don't retire it on a host other stacks get their certificate from. |

## 1. Stop it (users of this host's copy notice)

Check first that nothing still sends traffic here: after a move, the proxy points elsewhere
([Move a gRPC service stack to another host](move-a-grpc-service-stack-to-another-host.md), step 10).

```powershell
stack.ps1 <stack> down -Target <host>
```

The console logs are saved to `Logs/<stack>/<stack>-before-down-<time>.log` first. `down` removes the containers
and the stack's network; the image, `Run/`, `Data/`, `Certs/` and named volumes stay, so `up` brings it back
unchanged.

## 2. Take it out of the host's lists

1. On the host, remove `<stack>` from `NORNIR_DOCKER_HOST_STACKS` in `/srv/docker/Run/_host/host.env` in an editor,
   so `all`, `status` and `doctor` stop expecting it. `Initialize-DockerHost.ps1` only adds stacks to this list,
   never removes them.
2. On the dev box, remove `<stack>` from that target's `Stacks` in `Run/_host/targets.psd1`.
3. Check:

   ```powershell
   stack.ps1 list -Target <host>
   ```

   `ThisHost` no longer says `yes` for the stack.

## 3. Decide what happens to its public name

Skip this step after a move: the name now routes to the new host.

If the service is gone everywhere:

1. **Proxy.** Removing a `VIKING_UPSTREAM_*` key does not remove the name: it falls back to the default upstream,
   the web host's own port. Point the name at a closed port instead, so clients get a refusal rather than whatever
   later listens there. On the web host, in `Run/viking-proxy/viking-proxy.run.env`:

   ```text
   VIKING_UPSTREAM_ANNOTATION=127.0.0.1:9
   ```

   Then restart the proxy at a quiet time (every name stops for a few seconds) and check, as in
   [Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md), section A. For a name
   in a `models.d` file of your own, delete its line, `nginx -t`, and reload (section B of that page).
2. **Certificate names.** The certificate keeps covering the name: `viking-certs` lists every
   `VIKING_HOSTNAME_*`, with defaults for the standard ones, plus every name in `Data/viking-certs/names.d/*.names`.
   - A `.names` file you added for this stack: delete it. Never edit `segmentation.names`; the segmentation model
     script writes it.
   - A standard name (annotation, corrections, ...) leaves the certificate only when `TLS_HOSTNAMES` in the web
     host's `host.env` lists the names to keep without it. The next renewal check then issues a new certificate,
     which signs everyone out ([Tell users before an Identity certificate renewal](tell-users-before-an-identity-certificate-renewal.md)).
     Leaving the name on the certificate costs nothing. See also
     [TLS](../reference/viking/server/deployment/tls.rst), "Names on the certificate".
3. **DNS.** In `letsencrypt` mode, every name on the certificate must still point at the proxy at each renewal, or
   the renewal fails for all names. Ask IT to delete the record only after step 2 took the name off and a renewal
   succeeded ([Read viking-certs' renew log](read-viking-certs-renew-log.md)).
4. **Identity.** Remove the stack's {term}`shared client secret` (`VIKING_<CLIENT>_CLIENT_SECRET`) from this host's
   `Run/_host/secrets/secrets.env` in an editor. The client or API resource in Identity stays until whoever runs
   Identity removes it there.

## 4. Wait the keep period

Nothing to do. If the stack is needed back: on the host,
`pwsh /srv/connectomes-deploy/Initialize-DockerHost.ps1 -Stacks <stack> -SkipDoctor` puts it back in
`NORNIR_DOCKER_HOST_STACKS`; add it to the target's `Stacks` in `targets.psd1`; push the current certificate to the
host if it isn't the web host (`stack.ps1 certs push -From web -Target <host>`), then
`stack.ps1 <stack> up -Target <host>`.

## 5. Archive and delete its settings

On the host:

```bash
sudo tar -czf ~/retired-<stack>-$(date +%F).tgz -C /srv/docker Run/<stack>
```

Move the archive off the host to encrypted storage, where the other host backups are kept
([Back up the server data](back-up-the-server-data.md)); it holds SQL logins and secrets. Then delete the folder by
its exact path:

```bash
rm -r /srv/docker/Run/<stack>
```

## 6. Delete its data

Back up first what the table above says to keep. Then, on the host:

```bash
sudo rm -r /srv/docker/Data/<stack>
```

`sudo` because the containers wrote some files as root. For `viking-annotation` with the `local-sql` profile, list
and remove its named volume (the test database):

```bash
docker volume ls --filter name=viking-annotation
docker volume rm viking-annotation_annotation-sql-data
```

## 7. Remove its images

1. List the stack's images and check no container still uses one (another project can share the tag; on the dev
   box, `Deploy-AnnotationGrpc.ps1` projects run `viking-annotation:latest` too):

   ```bash
   docker image ls --filter 'reference=*<stack>*'
   docker image ls --filter 'reference=ghcr.io/jamesra/<stack>*'
   docker ps -a --filter ancestor=<image> --format '{{.Names}}'
   ```

2. Remove each image no container uses, by name:

   ```bash
   docker image rm <image>
   ```

Never `docker image prune -a`: it also removes the images of other stopped stacks
([Free disk space on a host](free-disk-space-on-a-host.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `down` fails with `required variable VIKING_ANNOTATION_CLIENT_SECRET is missing a value: ...` (or another `required variable`) | The settings or secrets were removed before the containers. Compose still fills in the compose file on `down`. | Remove by project name, which needs no compose file: `docker compose -p <stack> down` on the host. |
| `Stack '<stack>' runs from the VIKING_REPO_ROOT_HOST checkout; set VIKING_REPO_ROOT_HOST in host.env.` | The host's Viking checkout is gone or unset. | As the row above. |
| `stack.ps1 doctor` on the web host: `[viking-proxy] upstream <host>:<port> did not answer within 3 s ...` | The proxy still has an upstream for the retired stack's old host. | Step 3.1, or after a move check the proxy points at the new host. |
| `Error response from daemon: conflict: unable to remove repository reference "<image>" (must force) - container <id> is using its referenced image <id>` | A container, perhaps a stopped one, still uses the image. | `docker ps -a --filter ancestor=<image>` names it; find its owner before removing anything. |
| A renewal fails after the DNS record was deleted | The name is still on the certificate. | Ask IT to restore the record, or take the name off (step 3.2) first. The published certificate stays until it expires. |
