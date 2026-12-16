---
page-kind: how-to
sources:
  - "Sam2Trainer:docker/gallery-router/gallery.conf (805ddb2: server names, ssl_reject_handshake for other names, AI-crawler 403, no port-80 server, 302 for the bare gallery name, upstreams annotation-gallery-tem/-sem:80 by variable with resolver 127.0.0.11; no access_log or log_format of its own)"
  - "Sam2Trainer:docker/compose.cursor-dev.yaml (gallery-router: container_name gallery-router, nginx:1.30-alpine, gallery-letsencrypt volume; galleries: GALLERY_IDENTITY_MODE oidc, GALLERY_REQUIRE_LOGIN 1, the client secret settings and their messages)"
  - "nginx:1.30-alpine image: nginx.conf log_format main ($remote_addr, $time_local, $request, $status, bytes, referer, user agent, X-Forwarded-For; no host name); access log to stdout, error log to stderr"
  - "Sam2Trainer:annotation-gallery/server.py (GalleryHandler.log_message: '<address> - \"<request line>\" <status> -' to stderr, no time; _require_session 401 'login required' or 302 /login; _handle_callback 400 'missing code', 401 with the error text; _review_granted 404 'not found' without a grant, 403 'review required' with read only; launch code 401/502 'launch code failed', 502 'identity unavailable'; SESSION_MAX_AGE 8 h; tokens in memory only; require_registry exit message)"
  - "Sam2Trainer:annotation-gallery/identity.py (OidcIdentity: scope 'openid profile Viking.Annotation', /Permissions/AccessibleVolumes, GALLERY_READ_PERMISSION Read, GALLERY_REVIEW_PERMISSION Annotate; 'identity grant:' and 'identity grants:' lines to stderr at sign-in; grants matched case-insensitively on the annotation database name; 'Identity request failed:' errors)"
  - "Live, read-only, dev box 2026-12-07: docker logs of gallery-router and both galleries (line layouts and status counts only; addresses, names and query strings not copied); docker inspect gallery-router (restart count)."
  - "Rehearsal 2026-12-07 on the dev box, throwaway containers only (servers60-router, removed afterwards): nginx:1.30-alpine with gallery.conf at Sam2Trainer 805ddb2, a self-signed certificate and no gallery containers; curl for each gallery name, an AI-crawler user agent, the bare name, an unknown name and port 80."
---

(read-the-gallery-routers-and-the-galleries-logs)=

# Read the gallery-router's and the galleries' logs

Find why a reviewer can't sign in to a mask gallery, or gets `not found` or `review required`, from the logs of
`gallery-router` and the two galleries on the dev box.

A request to `tem.gallery.<domain>` or `sem.gallery.<domain>` passes the {term}`reverse proxy`, then `gallery-router` (it
holds the certificate), then the gallery of that modality. Sign-in goes to the Identity server and back. Each hop has
its own log, and none of them alone tells the whole story. What runs where:
[Operate the training container and the galleries](operate-the-training-container-and-the-galleries.md). What
reviewers see: [Review masks in the segmentation gallery](review-masks-in-the-segmentation-gallery.md).

## What each log holds

| Container | Writes | Does not write |
|---|---|---|
| `gallery-router` | One line per request: address, time (UTC), request line with its query string, status, bytes, user agent. An `[error]` line when a gallery can't be reached, naming the gallery's host name (`server: tem.gallery.<domain>`). | Which gallery name a good request was for: its request lines have no host name. Nothing at all for a name it has no certificate for. |
| `sam2-trainer-annotation-gallery-tem-1`, `-sem-1` | One line per request: address, request line, status. At each sign-in, one `identity grant:` line per volume Identity returned and one `identity grants:` summary. Start-up messages. | A time (use `--timestamps`). The user's address: it logs the router's. The reason for a `401` on `/callback`: that goes to the browser. |
| Identity | Why a sign-in or a token was refused. | Anything about volumes the gallery couldn't match. |

```{important}
A good sign-in's `/callback` line in the router log carries the one-use sign-in code in its query string
(`/callback?code=...&state=...`). Cut the query string before you paste a line anywhere.
```

## 1. Read the window on the dev box

Take the time the reviewer gave and turn it into UTC ([Find the log line behind a reported
failure](find-the-log-line-behind-a-failure.md)). Then read the router and the gallery of that modality:

% check: skip runs on the dev box, against live containers
```powershell
docker logs --timestamps --since 2026-12-07T13:40:00Z --until 2026-12-07T14:00:00Z gallery-router 2>&1 | Select-String -NotMatch '"GET /static/'
docker logs --timestamps --since 2026-12-07T13:40:00Z --until 2026-12-07T14:00:00Z sam2-trainer-annotation-gallery-tem-1 2>&1 | Select-String -NotMatch '"GET /static/'
```

Use `sam2-trainer-annotation-gallery-sem-1` for an SEM reviewer. Leaving out `/static/` drops the page's own files.
Pair the router's lines with the gallery's by time and path: the router can't say which gallery a good request
went to.

The router log has much scanner noise: requests for `/wp-config`, `/.env`, `/backup`, `/actuator` and the like. The
galleries answer them `302` to `/login` (a page needs a sign-in) or `401` (`/api/...`). Ignore them.

## 2. Follow one sign-in

A good sign-in leaves, in order:

| Log | Line | Meaning |
|---|---|---|
| gallery | `"GET / HTTP/1.1" 302` | No gallery session: sent to `/login`. |
| gallery | `"GET /login HTTP/1.1" 302` | Sent on to Identity's sign-in page. |
| (Identity) | | The reviewer signs in, or is signed in already. |
| router | `"GET /callback?code=...&state=...&iss=... HTTP/1.1" 302 ... "https://identity.<domain>:4001/"` | Back from Identity with a code. |
| gallery | `identity grant: names=['RC1'] permissions=['Read', 'Annotate'] -> review` | One line per volume Identity says the reviewer may open. `-> review` with **Annotate**, `-> read` with **Read** only, `-> None` with neither (the volume is skipped). |
| gallery | `identity grants: 2 named by Identity, registry ['RC1', 'RPC1'], aliases {...} -> {'RC1': 'review'}` | The gallery's volume folders, and the grants it kept. A volume missing from the last `{...}` is not listed for this reviewer. |
| gallery | `"GET /callback?... HTTP/1.1" 302` | Session cookie set, back to `/`. |

The grants are read **once, at sign-in**, and kept in the session for up to 8 hours. A permission added in Identity
reaches the gallery only when the reviewer signs out (**Sign out**, or `/logout`) and in again.

## 3. Match the line

| What the reviewer sees | Line | Cause | Fix |
|---|---|---|---|
| The sign-in page keeps coming back, or Identity shows an error page | No `/callback` line after `/login` | Identity did not send the browser back: wrong password, or Identity refused the gallery's client or its return address. | Identity's log: [Troubleshoot Identity sign-in failures by log line](troubleshoot-identity-sign-in-failures-by-log-line.md#browser-sign-in-cookies-and-redirects). |
| `{"error": "missing code"}` | `"GET /callback HTTP/1.1" 400` | Identity came back with an error instead of a code, or something requested `/callback` by itself (crawlers do). | Ask the reviewer to start again from the gallery's address; for an Identity error, Identity's log. |
| `{"error": "Identity request failed: HTTP Error 400: ..."}` (or 401) on `/callback` | `"GET /callback?... HTTP/1.1" 401` | Identity refused the gallery's code exchange: usually the client secret in the gallery's settings doesn't match Identity's. | [Troubleshoot Identity sign-in failures by log line](troubleshoot-identity-sign-in-failures-by-log-line.md#client-id-and-secret). |
| `{"error": "Identity request failed: <urlopen error ...>"}` on `/callback` | `"GET /callback?... HTTP/1.1" 401` | The gallery could not reach Identity. | Check Identity is up ([Check the services each day](check-the-services-each-day.md)). |
| Signed in, but a volume is missing, or `{"error": "not found"}` | `identity grant: ... -> None` for it, or no `identity grant:` line naming it | The reviewer has neither **Read** nor **Annotate** on that volume. | Grant it in Identity, then the reviewer signs out and in. |
| The same, but the `identity grant:` line shows `-> read` or `-> review` | `identity grants: ... -> {...}` leaves it out | Identity names the volume by a name that matches no gallery folder (matched without regard to case, through the folder's annotation database name). | Report the two names to the gallery's owners. |
| `{"error": "review required"}` on approve, reject or refresh | `"POST /api/... HTTP/1.1" 403` | **Read** only on that volume. | Grant **Annotate**, then the reviewer signs out and in. |
| `{"error": "login required"}` | `"GET /api/... HTTP/1.1" 401` | The gallery session ended (8 hours), or the cookie was dropped. | Reload the page; it signs in again. |
| `launch code failed` on **Open in Viking** | `"POST /api/volumes/<volume>/viking-link HTTP/1.1" 401` | The gallery no longer holds the reviewer's Identity token: it keeps tokens in memory only, so a gallery restart drops them; or the token expired. | Sign out and in again. |
| `identity unavailable` | `"POST /api/volumes/<volume>/viking-link HTTP/1.1" 502` | The gallery could not reach Identity. | Check Identity is up. |
| `502 Bad Gateway` from the router | Router: `annotation-gallery-tem could not be resolved (3: Host not found), client: ..., server: tem.gallery.<domain>` and `"GET ... HTTP/1.1" 502` | That gallery's container is not running. | [Operate the training container and the galleries](operate-the-training-container-and-the-galleries.md), Troubleshooting. |
| Every gallery name fails; the browser can't connect | Router: `[emerg] ... cannot load certificate "<path>"`, repeated, and `docker inspect gallery-router` shows a rising `RestartCount` | The router's certificate file is missing at the path in `gallery.conf`, so it exits at every start. | Check the certificate volume and `gallery.conf` together ([Operate the training container and the galleries](operate-the-training-container-and-the-galleries.md)). |
| `403` with an empty page | Router: `"GET / HTTP/1.1" 403 ... "GPTBot"` | The user agent names an AI crawler; the router refuses those. | Nothing, unless a real browser's user agent matched. |
| `tlsv1 unrecognized name` | No line at all | The name is not one of the three gallery names. | Use the gallery's own address. |

## Related

- [Find and read Identity's log files](find-and-read-identitys-log-files.md): the Identity side of a sign-in.
- [Read a container's logs and find why it restarted](read-a-containers-logs-and-find-why-it-restarted.md): when a
  gallery or the router keeps restarting.
- [Read the proxy's logs for one name](read-the-proxys-logs-for-one-name.md): the hop before the router when
  the gallery names go through the web host's proxy.
