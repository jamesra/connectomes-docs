---
page-kind: explanation
sources:
  - "D:/Docker/Builds/ReverseProxy/docker-compose.yml on the dev box (not in git: Nginx Proxy Manager, ports 80, 81, 444, and host 443 mapped to 444; data under D:/Docker/mounted-configs/ReverseProxy)"
  - "D:/Docker/mounted-configs/ReverseProxy/data/nginx/stream/stream.conf (not in git: SNI map, upstreams, listen 444)"
  - "D:/Docker/mounted-configs/ReverseProxy/data/nginx/proxy_host/*.conf and custom/http.conf (not in git: HTTP proxy hosts on port 80; the gallery names closed on port 80)"
  - "D:/Docker/Builds/SegmentationServer/rebuild-and-start.ps1 and models.json (not in git: writes the segmentation-models block of stream.conf, nginx -t, nginx -s reload; -SkipProxy)"
  - "D:/Docker/Builds/IdentityServer/docker-compose.legacy.yml, D:/Docker/Builds/SectionCorrectionService/docker-compose.legacy.yml (not in git)"
  - "Sam2Trainer:docker/compose.cursor-dev.yaml and docker/gallery-router/gallery.conf"
  - "nornir:nornir-docker/compose.dashboard.yaml"
  - "agent-hub:review-kit/compose.yaml"
  - "Viking:Documentation/source/deployment/proxy.rst (the stack proxy was ported from this stream.conf)"
  - "Read-only checks on the dev box, 2026-12-06: docker ps -a, docker inspect (com.docker.compose.project.config_files), Get-NetTCPConnection -State Listen, public DNS at 8.8.8.8, openssl s_client per name"
---

# Which public names the dev box serves, and through which deploy

The [dev box](../reference/host-layout.md#dev-box) still answers for a set of public names on the lab domain (written `<domain>` here; the same
domain as `identity.codepharm.net`). This page explains how a connection to one of them reaches a container, which
deploy owns that container, and where its certificate comes from, so you know what a change on the dev box
takes down.

The Pitt hosts route their names differently, through `viking-proxy`:
[Containers](architecture/containers.md), "Public entry". Ports on the Pitt hosts:
[Ports and remote access](../reference/ports-and-remote-access.md).

```{note}
Read from the dev box's proxy configuration and containers on 2026-12-06. The router's port forwarding and the
Cloudflare settings are not visible from the dev box, so the two "how it arrives" paths below are inferred from
public DNS and from which certificate each name returns. Check from off the campus network before relying on them.
```

## One proxy, two ways in

The dev box's front door is one container, `reverseproxy-app-1` (Nginx Proxy Manager, deployed from
`D:\Docker\Builds\ReverseProxy\docker-compose.yml`). It takes connections in two ways:

```{mermaid}
flowchart TB
    accTitle: Two ways into the dev box proxy
    accDescr: Viking and browsers connect on HTTPS 443 to the router, which forwards port 444 to the proxy's TLS stream that routes by name to Identity, segmentation, corrections, galleries and the IIS host. They also connect over HTTPS through Cloudflare, which forwards HTTP port 80 to the proxy's HTTP hosts: the dashboard, review site and TensorBoard.
    c["Viking,<br/>browsers"] -->|"HTTPS 443"| r["Router"]
    c -->|"HTTPS"| cf["Cloudflare"]
    r -->|"port 444"| s["Proxy:<br/>TLS stream,<br/>by name"]
    cf -->|"HTTP 80"| h["Proxy:<br/>HTTP hosts"]
    s --> svc["Identity,<br/>segmentation,<br/>corrections,<br/>galleries,<br/>IIS host (websvc)"]
    h --> web["Dashboard,<br/>review,<br/>TensorBoard"]
```

- **TLS stream (port 444).** Most names resolve to the dev box's public address. Their HTTPS connections
  reach the proxy's stream listener (from the router's 443 for outside clients, and from the dev box's own host
  port 443, so clients on the local network whose DNS points these names at the dev box work too), which reads the name the client asks for (SNI) and passes the encrypted
  connection on unchanged. Each service presents its own certificate. The map is in
  `D:\Docker\mounted-configs\ReverseProxy\data\nginx\stream\stream.conf`; a name not in the map goes to the proxy's
  own HTTPS listener, which serves none of these names.
- **HTTP proxy hosts (port 80).** A few names are served as plain HTTP proxy hosts, configured in the proxy's admin
  UI. Some of them sit behind Cloudflare, which holds the public certificate and talks to the proxy itself.

## The names

| Name | Way in | Container (host port) | Deployed by | Certificate |
|---|---|---|---|---|
| `identity.codepharm.net` | Directly on 5001 (sign-in), 4001 (management) and 6001 (WebApi); 443 through the stream to 5001 | `identityserver-identity-all-services-1` | `D:\Docker\Builds\IdentityServer\docker-compose.legacy.yml` ([Update the Identity server safely](../how-to/update-the-identity-server-safely.md)) | `viking-certs-viking-certs-1` (certificate `codepharm.net`, shared with `corrections.<domain>`) |
| `websvc.<domain>` | Stream | Not on the dev box: the IIS host's 443 (WCF annotation, OData, export, tiles) | [Deploy the IIS services](../how-to/deploy-the-iis-services-and-roll-back.md) | On the IIS host ([Install and renew the IIS certificate](../how-to/install-and-renew-the-iis-certificate.md)) |
| `<prefix>.segmentation.<domain>`, one per model | Stream; the lines between `# BEGIN segmentation-models` and `# END segmentation-models` | `viking-segmentation-<prefix>-1`, the `port` of its `models.json` row | `D:\Docker\Builds\SegmentationServer\rebuild-and-start.ps1` ([Operate the segmentation server](../how-to/operate-the-segmentation-server.md)) | `segmentation-certbot-renewer` (one certificate for the segmentation names) |
| `segmentation.<domain>`, `segmentationdemo.<domain>` | Stream | Nothing listens on their ports today: `models.json` has no `default` row | | |
| `corrections.<domain>` | Stream | `viking-section-correction-service-1` (41443) | `D:\Docker\Builds\SectionCorrectionService\docker-compose.legacy.yml` ([Operate the section-correction service](../how-to/operate-the-section-correction-service.md)) | `section-correction-certbot-renewer` |
| `gallery.`, `tem.gallery.`, `sem.gallery.<domain>` | Stream; HTTPS only (port 80 answers nothing for these names) | `gallery-router` (8442), then the TEM and SEM galleries | Sam2Trainer `docker\compose.cursor-dev.yaml` ([Operate the training container and the galleries](../how-to/operate-the-training-container-and-the-galleries.md)) | `annotation-gallery-certbot-renewer` |
| `builds.<domain>` | HTTP proxy host, plain HTTP | `nornir-dashboard-nornir-dashboard-1` (8087, its `NORNIR_DASHBOARD_HOST_PORT`; see [Build dashboard port](../reference/ports-and-remote-access.md#dashboard-port)) | Nornir `nornir-docker\compose.dashboard.yaml` ([Watch builds on the dashboard](../how-to/watch-builds-on-the-dashboard.md)) | None |
| `review.<domain>` | Cloudflare, then an HTTP proxy host | `review-kit-review-kit-1` (8097) | `agent-hub\review-kit\compose.yaml` | Cloudflare's |
| `tensor.<domain>` | Cloudflare, then an HTTP proxy host | TensorBoard in `sam2-trainer-cursor-dev-1` (8060); `502` while the trainer is stopped | Sam2Trainer `docker\compose.cursor-dev.yaml` ([Watch a training run's health](../how-to/watch-a-training-runs-health.md)) | Cloudflare's |

The proxy also routes a few names for other machines that are not part of these services. Leave them alone.

The "Deployed by" column comes from each container's `com.docker.compose.project.config_files` label, so you can
check any row yourself (read-only):

% check: skip runs on the dev box
```powershell
docker inspect <container> --format '{{index .Config.Labels "com.docker.compose.project.config_files"}}'
```

## What follows from this

- **The dev box is a single front door.** While `reverseproxy-app-1` or Docker Desktop is down, every stream
  name fails, including `websvc.<domain>`, although the IIS host itself is up. That is why a Docker Desktop update
  needs a window: [Update Docker Desktop on the dev box safely](../how-to/update-docker-desktop-on-the-dev-box-safely.md).
- **Two deploys write the same proxy file.** `rebuild-and-start.ps1` rewrites the segmentation block of
  `stream.conf` from `models.json`, tests it with `nginx -t` and reloads the proxy; `-SkipProxy` leaves it alone.
  Every other line was edited by hand, with dated `.bak-*` copies beside it. A hand edit inside the
  `BEGIN`/`END` block is lost at the next segmentation deploy.
- **Four renewers, four certificates.** Each TLS service on the dev box holds its own certificate, so each can
  expire on its own. [Check the services each day](../how-to/check-the-services-each-day.md), step 5, asks every
  name for the certificate it serves; [Move a dev box service to viking-certs](../how-to/move-a-dev-box-service-to-viking-certs.md)
  replaces the four with one.
- **The HTTP hosts have no TLS of their own.** `builds.<domain>` is plain HTTP through the proxy, and the
  Cloudflare names are encrypted only as far as Cloudflare.
- **Moving a service off the dev box** means a new route on the Pitt proxy and a DNS change, not a change here:
  [Move a dev box service to its stack](../how-to/move-a-dev-box-service-to-its-stack.md). Until the DNS
  record moves, this proxy keeps receiving the name.
