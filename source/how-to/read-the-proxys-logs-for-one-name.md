---
page-kind: how-to
sources:
  - "Viking:Servers/proxy/nginx.conf (bdb2cdb09: error_log /var/log/nginx/error.log notice; stream {} has no access_log; http {} log_format main with \"$host\" and access_log /var/log/nginx/access.log)"
  - "Viking:Servers/proxy/templates/stream.conf.template (map $ssl_preread_server_name: the Identity name to 127.0.0.1:8443, the bare domain to VIKING_UPSTREAM_LANDING, models.d/*.map, default VIKING_UPSTREAM_DEFAULT; resolver PROXY_RESOLVER valid=30s; proxy_connect_timeout 60s)"
  - "Viking:Servers/proxy/templates/identity.conf.template, landing.conf.template (TLS terminated on 127.0.0.1:8443 and 8444; ssl_certificate and key are variable paths, read at each handshake)"
  - "Viking:Servers/proxy/templates/http.conf.template (port 80; /healthz access_log off)"
  - "Viking:Servers/proxy/docker-compose.yml (image nginx:${PROXY_NGINX_TAG:-stable}; no container_name, so the container is viking-proxy-viking-proxy-1; /certs mounted read-only; no group_add)"
  - "nginx:stable image (1.30.7): /var/log/nginx/access.log links to /dev/stdout and error.log to /dev/stderr; curl and getent present"
  - "connectomes-deploy:stack.ps1 (d1bdce3: logs runs compose logs --tail <Tail> [-f], -Tail default 200, no time filter; exec; console logs saved to Logs/<stack>/ before restart, rebuild and down)"
  - "Rehearsal 2026-12-07 on the dev box, throwaway containers only (servers59-*, removed afterwards): viking-proxy from the Viking templates at bdb2cdb09 (nginx:stable 1.30.7) on a scratch Docker network with an nginx TLS stand-in, a self-signed certificate for example.org and one models.d line. curl from inside the proxy for a working passthrough name, a models.d name and a fixed name whose upstream port was closed, an upstream container that did not exist, an unknown name, no SNI, plain HTTP to 443, the Identity name with its upstream down, the bare domain, and port 80; the Identity and bare-domain names again with privkey.pem readable only by root (mode 600) and as root:<gid> mode 640, as TLS_KEY_GID publishes it. A copy of nginx.conf with an access log in stream {} was also tried, for the proposal at the end. Addresses in the examples below are replaced with documentation addresses."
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

## What the proxy writes, and what it doesn't

The proxy reads the name a client asks for (SNI, the server name sent at the start of a TLS connection) without
opening the connection, and passes the connection on. So for most names it knows little to log:

| Connection | Good connection | Failed connection |
|---|---|---|
| Port 443, every passed-through name (annotation, corrections, segmentation, models, galleries, websvc, unknown names) | **Nothing.** | One `[error]` line. It names the upstream address and port the proxy tried, **not** the name the client asked for. |
| Port 443, the Identity name and the bare domain (the proxy opens these itself) | One access line, with the name in quotes: `"identity.<domain>"` | An access line with the status (`502`), and an `[error]` line with `server: identity.<domain>` and `host: "identity.<domain>"`. |
| Port 80, any name | One access line, with the name in quotes. `/healthz` is not logged. | The same. |

Access lines go to the container's standard output, errors to standard error; `docker logs` shows both. Times are UTC.
A container that is recreated (`up` after a change, `rebuild`) starts an empty log; `stack.ps1` saves the old one to
`<root>/Logs/viking-proxy/viking-proxy-before-<action>-<time>.log` first ([Stack
commands](../reference/stack-commands.md)).

So for a passed-through name, you find its lines by the upstream it goes to.

## 1. Find where the name goes

On the web host, look the name up in the proxy's loaded map:

```powershell
stack.ps1 viking-proxy exec -- grep -rn 'segmentation.<domain>' /etc/nginx/conf.d/stream.conf /etc/nginx/models.d/
```

- A line such as `/etc/nginx/conf.d/stream.conf:<line>:    segmentation.<domain>  compute.<domain>:40443;`: the
  upstream is `compute.<domain>:40443`.
- A line in `/etc/nginx/models.d/segmentation.map`: a model server, written by `stack.ps1 viking-segmentation
  model`.
- No line: the name goes to the `default` upstream, the IIS host unless `VIKING_UPSTREAM_DEFAULT` says otherwise.
  Look up `default` the same way.

## 2. Turn the upstream's host name into the address the log shows

Error lines show the address the proxy connected to, not the host name. Resolve it as the proxy does:

```powershell
stack.ps1 viking-proxy exec -- getent hosts compute.<domain>
```

It prints the address, for example `192.0.2.20      compute.<domain>`. No output: the proxy can't resolve the name
either (see the table in step 4). The address can change; the proxy looks it up again after 30 seconds.

## 3. Read the lines for that upstream

On the web host, read a window around the reported time and keep the lines for that address and port:

% check: skip runs on the web host
```bash
docker logs --timestamps --since 2026-12-07T13:40:00Z --until 2026-12-07T14:00:00Z viking-proxy-viking-proxy-1 2>&1 | grep -F '192.0.2.20:40443'
```

- For the Identity name, the bare domain or port 80, grep for the name instead: `grep -F '"identity.<domain>"'`.
- For errors only, replace `2>&1` with `2>&1 >/dev/null`.
- From the dev box without SSH, `stack.ps1 viking-proxy logs -Target web -Tail 2000` prints the last lines; it has
  no time filter.
- [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md) turns a user's local time into
  UTC.

No line in the window, and the user's time is right: the connection either worked, or went to another upstream
because the name was not in the map. Step 5 tells the two apart.

## 4. Read the line

Lines from the rehearsal (addresses replaced):

```text
2026/12/07 13:51:23 [error] 49#49: *10 connect() failed (111: Connection refused) while connecting to upstream, client: 192.0.2.7, server: 0.0.0.0:443, upstream: "192.0.2.20:40443", bytes from/to client:1583/0, bytes from/to upstream:0/0
2026/12/07 13:51:23 [error] 48#48: *8 segmentation-v7 could not be resolved (2: Server failure) while proxying connection, client: 192.0.2.7, server: 0.0.0.0:443, bytes from/to client:1584/0, bytes from/to upstream:0/0
2026/12/07 13:51:58 [error] 47#47: *30 connect() failed (111: Connection refused) while connecting to upstream, client: 127.0.0.1, server: identity.<domain>, request: "GET /manage/ HTTP/2.0", upstream: "https://192.0.2.5:4001/manage/", host: "identity.<domain>"
127.0.0.1 - - [07/Dec/2026:13:51:58 +0000] "identity.<domain>" "GET /manage/ HTTP/2.0" 502 150 "-" "curl/8.14.1" "-"
```

- `client:` is who connected: for a passed-through name the caller (or the load balancer;
  [What the services see as the client address](../explanation/what-the-services-see-as-the-client-address.md)),
  for the Identity name always `127.0.0.1`, because the proxy hands that connection to itself.
- `server: 0.0.0.0:443` means a passed-through name; `server: <name>` an Identity or bare-domain request.
- `bytes from/to client:1583/0`: the client sent its TLS greeting and got nothing back. `0/0`: the client sent nothing
  the proxy could read (see the table).

| Line | What happened | Fix |
|---|---|---|
| `connect() failed (111: Connection refused) while connecting to upstream ... upstream: "<address>:<port>"` | The host answered, but nothing listens on that port: the service is stopped, or the map names the wrong port. | Start the stack behind the name; compare the port with the service's own ([Ports and remote access](../reference/ports-and-remote-access.md)). |
| `<host> could not be resolved (2: Server failure) while proxying connection` | The upstream is a container name, and no running container on the proxy's network has it. | Start that container, or put the proxy on its network ([Run the proxy and segmentation on one host over the backend network](run-the-proxy-and-segmentation-on-one-host-over-the-backend-network.md)). |
| `<host> could not be resolved (3: Host not found)` | The upstream host name has no DNS record. | Fix the name in the map or in DNS. |
| `upstream timed out (110: Connection timed out) while connecting to upstream` (after 60 s) | The upstream host does not answer: off, or a firewall drops the port. Not rehearsed; from [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md). | Check the host and the firewall. |
| `upstream: "<address>:<port>"` is the **default** upstream's address, not the one you expected | The name is not in the loaded map, so the connection went to the default. | [Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md); after a `models.d` change, reload the proxy. |
| A default-upstream line with `bytes from/to client:0/0` | The client sent no TLS greeting: plain HTTP to port 443, or a port scanner. The client sees `Connection reset by peer`. | Nothing on the proxy; the client should use `https://`. |
| `cannot load certificate key "/certs/<name>/privkey.pem": BIO_new_file() failed (... Permission denied ...) while SSL handshaking, client: 127.0.0.1, server: 127.0.0.1:8443` (`:8444` for the bare domain) | The proxy reads the key at each handshake as its worker user, `nginx`, and that user can't read the file. The client sees `tlsv1 alert internal error`. | See the note below. |
| `[emerg]` at start, then the container restarts | The rendered configuration is broken, and every name is down. | [Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md), Troubleshooting. |

```{note}
The key error appeared in the rehearsal whenever `privkey.pem` was not readable by everyone: owned by root with mode
600, and as `root:<gid>` with mode 640, which is how `viking-certs` publishes it when `TLS_KEY_GID` is set. The proxy's
Compose file gives it no extra group, so on a web host with `TLS_KEY_GID` set, the Identity name and the bare domain
would fail every handshake. The live site answered normally on 2026-12-07. The gap was reported to the proxy's owners;
until it is fixed, leave `TLS_KEY_GID` unset on the web host.
```

## 5. When there is no line at all

A passed-through name that works leaves no trace, and neither does one that went to the wrong service and got an
answer there. Ask the name yourself from inside the proxy and look at what answers:

```powershell
stack.ps1 viking-proxy exec -- curl -sk -o /dev/null -w '%{http_code} %{ssl_verify_result} %{errormsg}\n' --resolve 'segmentation.<domain>:443:127.0.0.1' https://segmentation.<domain>/
```

A refused or unreachable upstream prints `000` and `unexpected eof while reading`, and a new error line appears in the
log. A connection that reached the wrong service answers, often with a certificate for other names (drop `-k` to see
`no alternative certificate subject name matches`). The full set of `curl` checks:
[Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md).

Clients that send no name at all, such as a load balancer's health check or `curl https://<address>/`, go to the
default upstream like an unknown name.

## Related

- [Read a container's logs and find why it restarted](read-a-containers-logs-and-find-why-it-restarted.md): when the
  proxy itself restarts.
- [Check the services each day](check-the-services-each-day.md): the daily read of every log.
