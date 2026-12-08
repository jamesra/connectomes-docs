---
page-kind: how-to
sources:
  - "Viking:Servers/proxy/nginx.conf (e2f431ca0: stream {} log_format sni '$remote_addr [$time_local] \"$ssl_preread_server_name\" $upstream_addr $status $bytes_sent $bytes_received $session_time', access_log /var/log/nginx/access.log sni; error_log /var/log/nginx/error.log notice; http {} log_format main with \"$host\")"
  - "Viking:Servers/proxy/templates/stream.conf.template (map $ssl_preread_server_name: the Identity name to 127.0.0.1:8443, the bare domain to VIKING_UPSTREAM_LANDING, models.d/*.map, default VIKING_UPSTREAM_DEFAULT; resolver PROXY_RESOLVER valid=30s; proxy_connect_timeout 60s)"
  - "Viking:Servers/proxy/templates/identity.conf.template, landing.conf.template (TLS terminated on 127.0.0.1:8443 and 8444; ssl_certificate and key are variable paths, read by the worker processes at each handshake)"
  - "Viking:Servers/proxy/templates/http.conf.template (port 80; /healthz access_log off)"
  - "Viking:Servers/proxy/entrypoint.d/15-tls-key-group.sh (e2f431ca0: with TLS_KEY_GID set, adds user nginx to the group with that gid, creating group tlskey if none has it; no-op unset)"
  - "Viking:Servers/proxy/docker-compose.yml (e2f431ca0: TLS_KEY_GID passed through; the entrypoint script mounted as one file; image nginx:${PROXY_NGINX_TAG:-stable}; container viking-proxy-viking-proxy-1)"
  - "nginx:stable image (1.30.7): /var/log/nginx/access.log links to /dev/stdout and error.log to /dev/stderr; curl and getent present"
  - "connectomes-deploy:stack.ps1 (logs runs compose logs --tail <Tail> [-f], -Tail default 200, --timestamps, -Since/-Until (dfa2e73); exec; console logs saved to Logs/<stack>/ before restart, rebuild and down)"
  - "Rehearsal 2026-12-07 on the dev box, throwaway containers only (servers60-*, removed afterwards): viking-proxy from Servers/proxy at Viking e2f431ca0 (nginx:stable 1.30.7) on a scratch Docker network with an nginx TLS stand-in, a self-signed certificate for example.org, privkey.pem root:4242 mode 640 and TLS_KEY_GID=4242 (worker groups 101 4242; TLS 1.3 handshakes on the Identity name and the bare domain), then root:101 with TLS_KEY_GID=101. curl from inside the proxy for a working passthrough name, a models.d name and a fixed name whose upstream port was closed, an upstream container that did not exist, an unknown name, no SNI and plain HTTP to 443. Addresses in the examples below are replaced with documentation addresses."
---

(read-the-proxys-logs-for-one-name)=

# Read the proxy's logs for one name

Find the lines in `viking-proxy`'s log that belong to one public name, such as `segmentation.<domain>`, and tell
a routing failure from a service that is down.

The proxy is the one door every Viking client, gallery and browser goes through on the web host. When one name fails
and the others work, its log says whether the proxy could not reach the service behind the name, or sent the
connection somewhere else. Which names go where: [Route a name through the web host's
proxy](route-a-name-through-the-web-hosts-proxy.md). How a segmentation request crosses the proxy:
[Where a segmentation request goes](../explanation/where-a-segmentation-request-goes.md).

## What the proxy writes

The proxy reads the name a client asks for ({term}`SNI`, the server name sent at the start of a TLS connection) without
opening the connection, and passes the connection on. It writes one line for every connection on port 443 when that connection closes, with the name in quotes:

| Connection | Lines |
|---|---|
| Port 443, any name | One connection line: client, time, `"<name>"`, the upstream it went to, status, bytes, seconds. |
| Port 443, a failed connection | The connection line, and before it an `[error]` line. The error line names the upstream address, **not** the name. |
| Port 443, the Identity name and the bare domain (the proxy opens these itself) | Also one request line per HTTP request, with the name in quotes and the HTTP status. |
| Port 80, any name | One request line, with the name in quotes. `/healthz` is not logged. |

Connection and request lines go to the container's standard output, errors to standard error; `docker logs` shows
both. Times are UTC. A container that is recreated (`up` after a change, `rebuild`) starts an empty log;
`stack.ps1` saves the old one to `<root>/Logs/viking-proxy/viking-proxy-before-<action>-<time>.log` first ([Stack
commands](../reference/stack-commands.md)).

If the log has no connection lines at all, the proxy runs an old build and a good passed-through connection leaves
no trace. Update the web host's Viking checkout and run `stack.ps1 viking-proxy up`.

## 1. Grep the name

On the web host, read a window around the reported time and keep the lines for the name:

% check: skip runs on the web host
```bash
docker logs --timestamps --since 2026-12-07T13:40:00Z --until 2026-12-07T14:00:00Z viking-proxy-viking-proxy-1 2>&1 | grep -F '"segmentation.<domain>"'
```

- Keep the quotes in the pattern: `"segmentation.<domain>"` does not also match `v7.segmentation.<domain>`.
- For the error lines too, add the upstream from the connection line: `grep -E '"segmentation.<domain>"|192.0.2.20:40443'`. (Port 40443 is `SEGMENTATION_HTTPS_PORT`; see [Ports and remote access](../reference/ports-and-remote-access.md).)
- From the dev box without SSH, the same window:
  `stack.ps1 viking-proxy logs -Target web -Since 2026-12-07T13:40:00Z -Until 2026-12-07T14:00:00Z -Tail 100000`,
  then search the output for the name.
- [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md) turns a user's local time into
  UTC.
- A connection line is written when the connection closes, with that time. A long-lived connection (a Viking client's
  gRPC stream) can appear minutes after it started; the last field says how long it was open.

No line in the window, and the user's time is right: the client never reached this proxy (DNS, the load balancer, or
the client's own network). Step 4 checks from inside the proxy.

## 2. Read the connection line

Lines from the rehearsal (addresses replaced):

```text
192.0.2.7 [07/Dec/2026:14:17:35 +0000] "annotation.<domain>" 192.0.2.30:8450 200 3319 1794 0.008
192.0.2.7 [07/Dec/2026:14:17:35 +0000] "identity.<domain>" 127.0.0.1:8443 200 3449 1900 0.009
2026/12/07 14:17:35 [error] 66#66: *13 connect() failed (111: Connection refused) while connecting to upstream, client: 192.0.2.7, server: 0.0.0.0:443, upstream: "192.0.2.20:40443", bytes from/to client:1587/0, bytes from/to upstream:0/0
192.0.2.7 [07/Dec/2026:14:17:35 +0000] "v7.segmentation.<domain>" 192.0.2.20:40443 502 0 1587 0.003
2026/12/07 14:17:39 [error] 69#69: *16 segmentation-v7 could not be resolved (2: Server failure) while proxying connection, client: 192.0.2.7, server: 0.0.0.0:443, bytes from/to client:1584/0, bytes from/to upstream:0/0
192.0.2.7 [07/Dec/2026:14:17:39 +0000] "segmentation.<domain>" - 500 0 1584 4.003
```

The fields, in order:

| Field | Example | Meaning |
|---|---|---|
| Client | `192.0.2.7` | Who connected: the caller, or the load balancer ([What the services see as the client address](../explanation/what-the-services-see-as-the-client-address.md)). |
| Time | `[07/Dec/2026:14:17:35 +0000]` | When the connection closed. |
| Name | `"segmentation.<domain>"` | The name the client asked for. `""`: the client sent no name. `"-"`: the client sent no TLS greeting at all. |
| Upstream | `192.0.2.20:40443` | The address and port the proxy passed the connection to. `127.0.0.1:8443` is the proxy's own Identity listener, `127.0.0.1:8444` its bare-domain page. `-`: it never got an address. |
| Status | `200` | `200` the connection ran and closed normally; `502` the upstream could not be reached; `500` the upstream's name could not be resolved. |
| Bytes sent, received | `3319 1794` | To and from the client. `0` sent: the client got nothing back. |
| Seconds | `0.008` | How long the connection was open. |

A `200` on this line means only that the connection was passed through and closed. The service behind it can still
have answered with an error; that is in the service's own log.

## 3. Match the line to a cause

| Connection line | Error line before it | What happened | Fix |
|---|---|---|---|
| `"<name>" <address>:<port> 502 0 ...` | `connect() failed (111: Connection refused) while connecting to upstream` | The host answered, but nothing listens on that port: the service is stopped, or the map names the wrong port. | Start the stack behind the name; compare the port with the service's own ([Ports and remote access](../reference/ports-and-remote-access.md)). |
| `"<name>" <address>:<port> 502 0 ...`, about 60 s | `upstream timed out (110: Connection timed out) while connecting to upstream` | The upstream host does not answer: off, or a firewall drops the port. Not rehearsed; from [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md). | Check the host and the firewall. |
| `"<name>" - 500 0 ...` | `<host> could not be resolved (2: Server failure) while proxying connection` | The upstream is a container name, and no running container on the proxy's network has it. | Start that container, or put the proxy on its network ([Run the proxy and segmentation on one host over the backend network](run-the-proxy-and-segmentation-on-one-host-over-the-backend-network.md)). |
| `"<name>" - 500 0 ...` | `<host> could not be resolved (3: Host not found)` | The upstream host name has no DNS record. | Fix the name in the map or in DNS. |
| The upstream is the **default** upstream's address, not the one you expected | (none if the default answers) | The name is not in the loaded map, so the connection went to the default. | Step 4, then [Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md); after a `models.d` change, reload the proxy. |
| `"" <default upstream> ...` | | The client sent no name: a load balancer's health check, or `curl https://<address>/`. Normal for the health checks. | Nothing, as long as the default upstream answers. |
| `"-" <default upstream> 502 0 0 0.000` | `bytes from/to client:0/0` | The client sent no TLS greeting: plain HTTP to port 443, or a port scanner. The client sees `Connection reset by peer`. | Nothing on the proxy; the client should use `https://`. |
| `"identity.<domain>" 127.0.0.1:8443 ...` (or `"<domain>" 127.0.0.1:8444 ...`) | `cannot load certificate key "/certs/<name>/privkey.pem": BIO_new_file() failed (... Permission denied ...) while SSL handshaking` | The proxy's `nginx` user can't read the key. The client sees `tlsv1 alert internal error`. | See the note below. |
| (no lines; the container restarts) | `[emerg]` at start | The rendered configuration is broken, and every name is down. | [Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md), Troubleshooting. |

For the Identity name and the bare domain, the request line under the connection line gives the HTTP status, for
example `"identity.<domain>" "GET /manage/ HTTP/2.0" 502`. There a `502` is an Identity service that is down, with its
own `[error]` line that has `server: identity.<domain>` and `upstream: "https://<address>:<port>/..."`.

```{note}
The proxy reads `privkey.pem` at every handshake as its worker user, `nginx`. When `viking-certs` publishes the key as
`root:<gid>` mode 640 (`TLS_KEY_GID` set in `host.env`), the proxy adds `nginx` to that group at start; its log then
shows `15-tls-key-group.sh: user nginx joined group <group> (<gid>) to read the TLS key`. A proxy
whose log lacks that line reads the key only when the group is `nginx`'s own (101). The key error therefore means such
a proxy with another gid (recreate it: `stack.ps1 viking-proxy up`), or a key whose owner or mode was changed by hand.
```

## 4. Check where the name goes

When the upstream on the connection line is not the one you expected, look the name up in the proxy's loaded map:

```powershell
stack.ps1 viking-proxy exec -- grep -rn 'segmentation.<domain>' /etc/nginx/conf.d/stream.conf /etc/nginx/models.d/
```

- A line such as `/etc/nginx/conf.d/stream.conf:<line>:    segmentation.<domain>  compute.<domain>:40443;`: the
  upstream is `compute.<domain>:40443`. `getent hosts compute.<domain>` in the same way gives the address the log
  shows; the proxy looks it up again after 30 seconds.
- A line in `/etc/nginx/models.d/segmentation.map`: a model server, written by `stack.ps1 viking-segmentation
  model`.
- No line: the name goes to the `default` upstream, the IIS host unless `VIKING_UPSTREAM_DEFAULT` says otherwise.

To see what answers, ask the name yourself from inside the proxy:

```powershell
stack.ps1 viking-proxy exec -- curl -sk -o /dev/null -w '%{http_code} %{ssl_verify_result} %{errormsg}\n' `
    --resolve 'segmentation.<domain>:443:127.0.0.1' https://segmentation.<domain>/
```

A refused or unreachable upstream prints `000` and `unexpected eof while reading`, and a new connection line and
error line appear in the log. A connection that reached the wrong service answers, often with a certificate for other
names (drop `-k` to see `no alternative certificate subject name matches`). The full set of `curl` checks:
[Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md).

## Related

- [Read a container's logs and find why it restarted](read-a-containers-logs-and-find-why-it-restarted.md): when the
  proxy itself restarts.
- [Check the services each day](check-the-services-each-day.md): the daily read of every log.
