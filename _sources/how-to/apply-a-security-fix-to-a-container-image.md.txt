---
page-kind: how-to
sources:
  - connectomes-deploy:.cursor/skills/operate-web-host/SKILL.md
  - connectomes-deploy:stack.ps1
  - "connectomes-deploy:release/Update-ImageLock.ps1 (rewrites images.psd1 next to itself; the file is not in the repo)"
  - Viking:Servers/proxy/docker-compose.yml
  - Viking:Servers/docs/docker-compose.yml
  - Viking:Servers/certbot/Dockerfile
  - Viking:Servers/IdentityServer.Dockerfile
  - Viking:deploy/examples/example.viking-proxy.run.env
  - Viking:deploy/examples/example.viking-docs.run.env
  - Viking:.cursor/skills/deploy-identity-server/SKILL.md
---

# Apply a security fix to a container image

When a security advisory names software in one of the server containers (nginx, OpenSSL, .NET, Alpine), find out
whether the running container is affected, move it to a fixed image, and prove that the version inside really
changed.

A container keeps running the image it was created from. Pulling a newer image under the same tag, or restarting the
container, does not by itself change what runs, and a new image ID can still hold the same packages. So this task
starts and ends with the version inside the container.

Commands run on the [dev box](../reference/host-layout.md#dev-box) in PowerShell 7 unless a step says "on the host". `<c>` is the container name that
`stack.ps1 <stack> ps -Target <host>` prints, for example `viking-proxy-viking-proxy-1`.

## 1. Read the advisory

Note the affected software, the vulnerable versions and the fixed ("not vulnerable") versions. For nginx they are in
the "Not vulnerable" column of [the nginx security advisories page](https://nginx.org/en/security_advisories.html).

## 2. Check what the container runs now

On the host:

```bash
docker inspect <c> --format '{{.Image}}' | tee ~/before-fix-<c>.txt
docker exec <c> nginx -v
docker exec <c> sh -c 'dpkg-query -W openssl 2>/dev/null || apk info -v 2>/dev/null | grep openssl'
```

The first line is the image ID, kept to compare in step 5. `nginx -v` applies to `viking-proxy` and `viking-docs`; for
other software, ask its package manager (`dpkg-query -W <package>` on Debian-based images, `apk info -v` on Alpine).

The running version is already "not vulnerable": stop here and note it.

## 3. Get a fixed image

Which way depends on how the stack gets its image:

| Image | Stacks | Get the fixed image |
|---|---|---|
| Upstream image on a floating tag (`nginx:stable`) | `viking-proxy`, `viking-docs` | `stack.ps1 viking-proxy pull -Target web` (and `viking-docs`) |
| Built on the host from a Dockerfile | `viking-identity`, `viking-annotation`, `viking-corrections` and `viking-certs` (built on each host; `-Images ghcr` pulls nothing for them), and any Viking stack on a host using the default `-Images build` | `stack.ps1 <stack> rebuild -Target <host>`: it builds with `--pull`, so the base image is fetched again, and recreates the container (skip step 4) |
| Published on {term}`GHCR` | `viking-segmentation` and the Nornir images, on hosts started with `-Images ghcr` or with a run env naming `ghcr.io/...` | A maintainer builds and publishes a new image ([Publish and pin a release image set](publish-and-pin-a-release-image-set.md)), then the host pulls it in step 4 |
| The working Identity on the dev box | `identityserver-identity-all-services-1` | Deploy as in [Update the Identity server safely](update-the-identity-server-safely.md): its build runs with `--pull`, so the base image is fetched again (check the new image's `org.opencontainers.image.revision` label to see which Viking commit it holds) |

Before switching, check that the new image holds the fix. On the host, for a pulled tag:

```bash
docker run --rm --entrypoint sh nginx:stable -c 'nginx -v; dpkg-query -W nginx openssl'
```

Still vulnerable: the upstream image has not been rebuilt yet. Wait for it, or set a fixed tag in the stack's run env
(`PROXY_NGINX_TAG` for `viking-proxy`, `DOCS_NGINX_TAG` for `viking-docs`).

## 4. Recreate the container

```powershell
stack.ps1 viking-proxy up -Target web
```

Pull first (step 3): `up` never pulls, but recreates a container whose tag now names a different image. `restart`
(`compose up -d --force-recreate`) recreates even when nothing changed, and saves the console log first. On a host
that runs published images, `stack.ps1 <stack> up -Target <host> -Images ghcr` pulls first. Don't call `docker compose` yourself: `stack.ps1` sets variables the compose files need
([stack.ps1 commands](../reference/stack-commands.md)).

## 5. Confirm the version changed

On the host:

```bash
docker inspect <c> --format '{{.Image}}'
cat ~/before-fix-<c>.txt
docker exec <c> nginx -v
```

The image ID differs from the one saved in step 2, and the version is now a fixed one. Then check the stack still
answers: `stack.ps1 <stack> status -Target <host>`.

Report three things: the version before, the version after, and whether the recreate changed it. A new image ID with
the same version means the fix is not in yet (step 3).

## 6. Clean up

On the host:

```bash
rm ~/before-fix-<c>.txt
docker image prune -f
```

`docker image prune` removes the untagged image the container left behind. Remove any image you pulled only to compare
with `docker rmi <image>`: `docker run` pulls a tag you do not have.

For an upstream image recorded in the {term}`operator machine`'s `release\images.psd1` (the file `Update-ImageLock.ps1`
writes; not in the repository), refresh its pin with `pwsh release/Update-ImageLock.ps1 -Name <entry>`
([Publish and pin a release image set](publish-and-pin-a-release-image-set.md), step 4), and note the advisory with
your change notes.

If the fixed image breaks the service, go back as in [Roll back an image](roll-back-an-image.md), and record that the
vulnerability is open again.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| Same image ID after `restart` | The new image was not pulled or built on that host. | Step 3 on the same host (`-Target`), then step 4. |
| New image ID, same version | The upstream tag was rebuilt without the fix (for example only other packages changed). | Wait for the fixed upstream image, or set a fixed tag (step 3). |
| `denied` from `docker pull ghcr.io/...` | The host is not logged in to GHCR, or its token expired. | [Accounts and tokens](accounts-and-tokens.md), step 2. |
| `<name> must be set (stack.ps1 exports it)` | `docker compose` was run directly. | Use `stack.ps1 <stack> restart`. |
| HTTPS fails on the proxy after the restart | `privkey.pem` is not readable by nginx (uid 101). | Keep `TLS_KEY_GID=101` in `host.env` ([TLS](../reference/viking/server/deployment/tls.rst)). |
