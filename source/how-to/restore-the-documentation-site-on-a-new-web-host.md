---
page-kind: how-to
sources:
  - Viking:Servers/docs/docker-compose.yml
  - Viking:Servers/docs/sync/sync.sh
  - Viking:Servers/docs/templates/default.conf.template
  - Viking:Servers/docs/placeholder/index.html.template
  - Viking:Servers/proxy/docker-compose.yml (VIKING_UPSTREAM_LANDING, VIKING_UPSTREAM_DEFAULT)
  - Viking:Servers/proxy/templates/stream.conf.template
  - Viking:deploy/stacks.psd1 (viking-docs: Required, joins viking-proxy_default)
  - Viking:deploy/examples/example.viking-docs.run.env
  - connectomes-deploy:stack.ps1 (all follows NORNIR_DOCKER_HOST_STACKS order; Initialize-StackDirs)
  - connectomes-deploy:lib/StackLib.ps1 (Test-StackRequired messages)
  - connectomes-deploy:.cursor/skills/operate-web-host/SKILL.md (health monitors without SNI; default upstream today)
  - "Rehearsal 2026-12-07 in throwaway containers on the dev box (nginx:stable and alpine/git with the Viking docs and proxy templates at c3d3320cd, a self-signed certificate, a Docker volume as the data folder): the proxy started before viking-docs existed, the sync as uid 1000 on a root-owned folder, the owner fixed, a real fetch of the site branch, then requests with and without SNI through the proxy"
  - "Read-only checks from the dev box, 2026-12-07: curl -sI of the public site, and a request without SNI, which returned the documentation site"
---

# Restore the documentation site on a new web host

Bring https://connectomes.pitt.edu/ back on a new or rebuilt web host: start the `viking-docs` stack after the
proxy, give its data folder the right owner, let it fetch the site, and only then send the bare domain to it.

```{note}
Rehearsed on 2026-12-07 in throwaway containers built from the same images and templates (see `sources:`); the
messages below come from that rehearsal. It was not run on a real web host while writing this page.
```

Nothing in the site's data folder needs a backup: every build is fetched again from the `site` branch of the
public [connectomes-docs](https://github.com/jamesra/connectomes-docs) repository. Only the run-env settings
matter, and they hold no secrets. How a build reaches the site, and how to roll one back:
[Check that the documentation site serves the latest build, and roll it back](check-and-roll-back-the-documentation-site.md).

## Before you start

- The host is set up and `viking-proxy` runs on it
  ([Set up the server hosts](set-up-server-hosts.md), steps 2 to 6; after a disaster, follow
  [Recover the whole site after losing several hosts](recover-the-whole-site.md) to that point).
- The shared certificate is in `/srv/docker/Certs/<TLS_CERT_NAME>/`, and `host.env` sets `VIKING_DOMAIN` and
  `TLS_CERT_NAME` (`stack.ps1 certs status`).
- The host can reach github.com over HTTPS.

Until step 8, the proxy keeps serving its built-in landing page on the bare domain, so nothing breaks while you
work.

## Steps

On the web host, as the deploy user (the user that owns `/srv/docker`):

1. Make sure the proxy's Docker network exists. `viking-docs` joins it, so it must be there first:

   ```bash
   docker network ls --filter name=viking-proxy_default
   ```

   If the list is empty, start the proxy: `stack.ps1 viking-proxy up`. For `stack.ps1 all up`, list
   `viking-proxy` before `viking-docs` in `NORNIR_DOCKER_HOST_STACKS` in `host.env`; stacks start in that order.
2. Create the run env from the example. `stack.ps1` does not copy it for you:

   ```bash
   mkdir -p /srv/docker/Run/viking-docs
   cp <Viking checkout>/deploy/examples/example.viking-docs.run.env /srv/docker/Run/viking-docs/viking-docs.run.env
   ```

3. In `/srv/docker/Run/viking-docs/viking-docs.run.env`, set the repository and the owner of the data folder:

   ```text
   DOCS_REPO=https://github.com/jamesra/connectomes-docs.git
   DOCS_SYNC_UID=<output of id -u>
   ```

   Leave `DOCS_BRANCH=site`. With `DOCS_REPO` empty the stack serves only a placeholder page.
4. Start the stack. `stack.ps1` creates `/srv/docker/Data/viking-docs` owned by you:

   ```bash
   stack.ps1 viking-docs up
   ```

5. Check that the data folder's owner matches `DOCS_SYNC_UID`. The sync container runs as that user and group, and
   cannot write a folder owned by anyone else:

   ```bash
   stat -c '%u:%g %n' /srv/docker/Data/viking-docs
   ```

   If it differs (for example `0:0` after a restore that ran as root), change the owner with a throwaway root
   container, not `sudo`, then restart the sync:

   ```bash
   docker run --rm -v /srv/docker/Data/viking-docs:/d alpine chown <uid>:<uid> /d
   stack.ps1 viking-docs restart -Service viking-docs-sync
   ```

6. Wait for the first fetch (seconds), and read the sync log:

   ```bash
   stack.ps1 viking-docs logs -Service viking-docs-sync -Tail 20
   readlink /srv/docker/Data/viking-docs/current
   ```

   The log ends with `published <site commit> from https://github.com/jamesra/connectomes-docs.git site`, and
   `current` points at `releases/<site commit>`.
7. Check that `viking-docs` serves the site. The status shows `(healthy)` once its health check has passed (up to
   30 s):

   ```bash
   stack.ps1 viking-docs status
   ```

8. Send the bare domain to `viking-docs`, and, on a host behind the campus load balancer, connections without a
   name too. Only now: if they point at `viking-docs` before it is healthy, the balancer's health monitors fail and
   it takes the site's public address down. In `/srv/docker/Run/viking-proxy/viking-proxy.run.env`:

   ```text
   VIKING_UPSTREAM_LANDING=viking-docs:8450
   VIKING_UPSTREAM_DEFAULT=viking-docs:8450
   ```

   Then restart the proxy. Why the default matters:
   [Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md), section C.

   ```bash
   stack.ps1 viking-proxy config
   stack.ps1 viking-proxy restart
   ```

9. Check through the proxy, with and without a name. Both print `200`:

   ```bash
   stack.ps1 viking-proxy exec -- curl -s -o /dev/null -w '%{http_code}\n' --resolve <domain>:443:127.0.0.1 https://<domain>/
   stack.ps1 viking-proxy exec -- curl -sk -o /dev/null -w '%{http_code}\n' https://127.0.0.1/
   ```

10. When the public address points at this host, compare the live site with the `site` branch from any machine
    ([Check and roll back the documentation site](check-and-roll-back-the-documentation-site.md), step 1).

To go back to the proxy's landing page, remove the two keys from step 8 and restart the proxy. Then stop
`viking-docs` if you want; it is not used.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `network viking-proxy_default declared as external, but could not be found` | `viking-docs` was started before `viking-proxy`. | Step 1, then `stack.ps1 viking-docs up` again. |
| `[viking-docs] missing /srv/docker/Run/viking-docs/viking-docs.run.env (copy from ...)` | No run env. | Step 2. |
| `[viking-docs] TLS_CERT_NAME is empty or a placeholder (...)` | `host.env` lacks `TLS_CERT_NAME` (or `VIKING_DOMAIN`). | Set it in `Run/_host/host.env` as on the other stacks. |
| Sync log: `mkdir: can't create directory '/data/releases': Permission denied` and `ln: /data/current: Permission denied` | The data folder is not owned by `DOCS_SYNC_UID`. From Viking `dev` 51e198392 the sync then stops with `FAILED: <step>` and the container restarts; older builds log `seeded releases/placeholder` and `current -> releases/placeholder` even though nothing was written. | Step 5. |
| `viking-docs` shows `(unhealthy)`, and the site answers 404 | `current` does not exist yet: the sync failed (row above) or has not fetched. | Steps 5 and 6. |
| Sync log: `fetch of https://github.com/jamesra/connectomes-docs.git site failed; still serving releases/placeholder` | No outbound HTTPS to GitHub, or a typo in `DOCS_REPO`. | Check from the host: `git ls-remote https://github.com/jamesra/connectomes-docs.git site`. The sync retries every `DOCS_INTERVAL`. |
| The bare domain shows "Connectomics services for the Viking client." | Either the proxy still serves its own landing page (step 8 not done), or `DOCS_REPO` is empty and `viking-docs` serves its placeholder. | Step 8, or step 3 and `stack.ps1 viking-docs restart`. |
| Proxy log: `viking-docs could not be resolved`; requests without a name print `000` | The proxy points at `viking-docs`, but the container is not running on `viking-proxy_default`. | Start `viking-docs` (step 4), or set the two keys back (step 8) until it runs. |
