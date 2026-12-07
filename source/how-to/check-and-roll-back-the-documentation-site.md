---
page-kind: how-to
sources:
  - Viking:Servers/docs/docker-compose.yml
  - Viking:Servers/docs/sync/sync.sh
  - Viking:Servers/docs/templates/default.conf.template
  - Viking:Servers/docs/placeholder/index.html.template
  - Viking:deploy/stacks.psd1
  - Viking:deploy/examples/example.viking-docs.run.env
  - connectomes-docs:.github/workflows/site.yml
  - connectomes-deploy:.cursor/skills/operate-web-host/SKILL.md
  - "Read-only checks from the dev box, 2026-12-07: curl -I of the public site, gh run list and gh api of the site branch, sha256 of searchindex.js live and on the site branch"
---

# Check that the documentation site serves the latest build, and roll it back

Find out which build https://connectomes.pitt.edu/ is serving, why a change has not appeared, and how to put an
earlier build back.

```{note}
The checks in steps 1 to 3 were run on 2026-12-07 from the dev box. The steps on the web host and the rollback were
**not** run while writing this page; they follow the `viking-docs` compose file and its sync script.
```

## How a page reaches the site

1. A push to this site's `main` branch (or the three-hourly scheduled run) starts the `site` workflow on GitHub. It
   builds the site with `-W`, runs the example and accessibility checks, and only if all pass, pushes the HTML as one
   new commit to the `site` branch. The commit message is `site: <main commit>`.
2. On the web host, the `viking-docs-sync` container fetches the `site` branch every `DOCS_INTERVAL` seconds (300 by
   default). A new commit is checked out into `<root>/Data/viking-docs/releases/<site commit>/`, and the link
   `<root>/Data/viking-docs/current` is switched to it.
3. The `viking-docs` container (nginx) serves whatever `current` points at. `viking-proxy` passes the bare domain's
   TLS through to it ([Architecture: containers](../explanation/architecture/containers.md)).

A failed build or a failed fetch never takes the site down: the last good build stays on line. The other side of
that is a site that silently stays old.

## 1. Compare the live site with the site branch

From any machine with `curl` and the GitHub CLI:

```bash
curl -s https://connectomes.pitt.edu/searchindex.js | sha256sum
gh api "repos/jamesra/connectomes-docs/contents/searchindex.js?ref=site" -H "Accept: application/vnd.github.raw" | sha256sum
gh api repos/jamesra/connectomes-docs/commits/site --jq '.commit.message, .commit.committer.date'
```

- **Same hash:** the site serves the newest published build. The commit message names the `main` commit it was
  built from. If your change is newer than that commit, go to step 2.
- **Different hash:** the build is published but the web host has not picked it up. Wait one `DOCS_INTERVAL` and
  check again; then go to step 3.

`curl -sI https://connectomes.pitt.edu/ | grep -i last-modified` gives the time the web host checked the build out,
which is a quick way to see whether it moved at all.

## 2. Find out why the build was not published

```bash
gh run list -R jamesra/connectomes-docs --workflow site --limit 10
```

| What the list shows | Cause | What to do |
|---|---|---|
| The newest runs are `cancelled` | The workflow lets the running build finish and keeps one waiting run; a newer push replaces the waiting one, which shows as `cancelled`. A run takes about ten minutes (2026-12-07). | Nothing to do: the newest push publishes after the running build. |
| `failure` | A page broke the build: a Sphinx warning, a failing example, or an accessibility error on an umbrella page. | `gh run view <id> --log-failed` names the page. The site keeps the last good build until it is fixed. |
| `success`, but the site branch is older than your commit | Your commit has not been pushed to `main`, or its run is still going. | `git log origin/main` in the docs checkout. |

## 3. Check the sync on the web host

On the web host (read-only):

```bash
stack.ps1 viking-docs status
stack.ps1 viking-docs logs -Service viking-docs-sync -Tail 20
readlink /srv/docker/Data/viking-docs/current
ls -lt /srv/docker/Data/viking-docs/releases/
```

`readlink` prints `releases/<site commit>`; compare it with the `site` branch's commit
(`gh api repos/jamesra/connectomes-docs/commits/site --jq .sha`). The sync log has one line per change:

| Log line (`viking-docs-sync`) | Meaning | Fix |
|---|---|---|
| `published <sha> from <repo> site` | A new build went live. | Nothing. |
| `fetch of <repo> site failed; still serving releases/<sha>` | The host could not fetch from GitHub, or `DOCS_REPO` in `Run/viking-docs/viking-docs.run.env` is wrong. | Check outbound HTTPS from the host and the URL; the sync retries every `DOCS_INTERVAL`. |
| `checkout of <sha> failed; still serving <sha>` | The checkout could not be written: disk full, or the data folder is not owned by `DOCS_SYNC_UID` (1000 by default). | [Free disk space on a host](free-disk-space-on-a-host.md); check the owner of `Data/viking-docs`. |
| `seeded releases/placeholder`, and the site shows only "Connectomics services for the Viking client." | `DOCS_REPO` is empty, so only the placeholder page is served. | Set `DOCS_REPO` to the docs repository's URL and run `stack.ps1 viking-docs restart`. |
| No line after a new site commit | The next fetch has not happened yet. | Wait one `DOCS_INTERVAL`. |

Other symptoms:

| Symptom | Cause | Fix |
|---|---|---|
| Your browser shows the old page, `curl` the new one | Pages are sent with `Cache-Control: public, max-age=300`. | Reload after five minutes. Stylesheets and scripts under `_static/` are cached for a day, but Sphinx links them with a version in the URL, so a new build loads new ones. |
| The bare domain shows the proxy's own landing page | `viking-proxy`'s run env does not route the bare domain here (`VIKING_UPSTREAM_LANDING=viking-docs:8450`). | Set it in `Run/viking-proxy/viking-proxy.run.env`, then `stack.ps1 viking-proxy restart`. |
| `viking-docs` shows `(unhealthy)` | nginx cannot serve TLS on 8450: no certificate in `/certs`, or no site files. | [Read health-check output and fix an unhealthy container](read-health-check-output-and-fix-an-unhealthy-container.md). |

## Roll back to an earlier build

### The normal way: revert on `main`

Revert the bad commit in the docs repository and push. The next successful run publishes a build without it, and
the web host picks it up within one `DOCS_INTERVAL`. Allow about a quarter of an hour, longer if other pushes cancel
the run (step 2).

If the bad build published a secret, rolling back the site is not enough: the `site` branch on GitHub and every
earlier fetch hold it. Rotate it first ([Rotate a secret](rotate-a-secret.md)).

### In a hurry: point `current` at a kept build

The web host keeps the build it serves and the five before it (`KEEP=6` in `sync.sh`; a host started before
Viking `dev` c3d3320cd keeps two until its stack is restarted). Pointing `current` at an older one takes effect at
once, but the sync puts the newest build back on its next pass, so stop the sync first.

```{warning}
Stop only `viking-docs-sync`, never the `viking-docs` container or the whole stack. The campus load balancer's health
checks connect without a server name and land on the proxy's default upstream, which is `viking-docs:8450`. With
nginx down, the balancer marks the site's public address down, and every name behind the proxy goes with it.
```

On the web host, as the user that owns `/srv/docker/Data/viking-docs` (`DOCS_SYNC_UID`):

1. Stop the sync. It stays stopped across Docker restarts until the stack is started again.

   ```bash
   docker stop viking-docs-viking-docs-sync-1
   ```

2. List the kept builds, newest first, and pick the one before the bad build:

   ```bash
   ls -lt /srv/docker/Data/viking-docs/releases/
   ```

3. Point `current` at it:

   ```bash
   ln -sfn releases/<site commit> /srv/docker/Data/viking-docs/current
   ```

4. Check step 1 of this page: `Last-Modified` changes at once.
5. Fix or revert the bad commit on `main`. When the fixed build is on the `site` branch, start the sync again; it
   publishes the newest build on its first pass:

   ```bash
   stack.ps1 viking-docs up
   ```

Every successful run publishes a new build, the three-hourly scheduled one included, so the kept builds may be
only hours old. To go back further, revert on `main`.
