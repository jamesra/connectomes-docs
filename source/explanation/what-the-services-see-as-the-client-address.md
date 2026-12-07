---
page-kind: explanation
sources:
  - "Viking:Servers/proxy/templates/stream.conf.template (443: ssl_preread, proxy_pass to a new connection, proxy_protocol off; Identity name to 127.0.0.1:8443)"
  - "Viking:Servers/proxy/nginx.conf (stream {} access log format sni from e2f431ca0, with $remote_addr; http access log format main with $remote_addr and $http_x_forwarded_for)"
  - "Viking:Servers/proxy/templates/identity.conf.template (X-Forwarded-For $proxy_add_x_forwarded_for, X-Forwarded-Proto, X-Forwarded-Host)"
  - "Viking:Servers/proxy/templates/http.conf.template (port 80 plain-HTTP websvc passthrough sets X-Forwarded-For)"
  - "Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs (no forwarded-headers handling; the no-op UseForwardedHeaders() removed in b118a8040; RaiseErrorEvents/InformationEvents/FailureEvents/SuccessEvents = true; no IEventSink registered)"
  - "Duende.IdentityServer 7.3.2 (Event.RemoteIpAddress; DefaultEventSink writes raised events to the log)"
  - "ASP.NET Core ForwardedHeadersOptions: ForwardedHeaders defaults to None; ASPNETCORE_FORWARDEDHEADERS_ENABLED not set in any compose file or env example"
  - "Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Controllers/AccountController.cs (PasswordSignInAsync lockoutOnFailure: true; 'User logged in.' without an address)"
  - "Viking:Servers/GrpcSectionCorrectionService/CorrectionRequestLoggingInterceptor.cs ('{Method} from {Caller}': user name, else context.Peer)"
  - "Viking:Servers/GrpcSectionCorrectionService/CorrectionServiceCore.cs (RebuildVolume only from a loopback caller)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/server.py (SEGMENTATION_MAX_CONCURRENT_STREAMS, SEGMENTATION_MAX_CONCURRENT_RPCS: server-wide limits)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/demo_site.py (worker pool and pending slots for all callers; log_message logs address_string())"
  - "connectomes-deploy:stacks/viking-identity/compose.macvlan.yaml (Identity on its own address on the proxy's network)"
  - "connectomes-deploy:.cursor/skills/operate-web-host/SKILL.md (the public Identity name goes straight to viking-identity; confirmed by HypV1 2026-12-07)"
  - "Searched Viking, Sam2Trainer, connectomes-deploy: no limit_req, limit_conn, set_real_ip_from or proxy_bind in the proxy templates; no AddRateLimiter in the Identity, annotation or correction servers"
  - "Rehearsal 2026-12-07 on the dev box, throwaway containers only: viking-proxy from the Viking templates at 51e198392 (nginx:stable) in front of an nginx upstream that echoed $remote_addr and X-Forwarded-For, with and without a passthrough nginx stream 'balancer' in front; curl for a passthrough name, the Identity name (with and without a client-sent X-Forwarded-For), websvc on port 80, and an unknown name with a closed default upstream; the proxy's and the upstream's logs"
---

(what-the-services-see-as-the-client-address)=

# What the services see as the client address

Why the server logs on the web host show the proxy's address instead of the person or program that connected, and
what that changes for logs, rate limits and Identity's sign-in records.

```{note}
The table of addresses below comes from a rehearsal in throwaway containers with the `viking-proxy` templates (see
`sources:`). Whether the campus balancer passes the caller's own address on to the proxy was not checked: that
depends on the balancer's settings, which its team holds.
```

## The path a connection takes

An annotator's Viking, a script or a browser connects to a public name. On the way it passes up to three hops:

1. **The load balancer** in front of the web host, if there is one. Today it passes TLS through without decrypting
   it ([Containers](architecture/containers.md)).
2. **`viking-proxy`** on port 443. It reads only the name the client asks for (SNI), then opens a new connection of
   its own to that name's service and copies the bytes both ways
   ([Route a name through the web host's proxy](../how-to/route-a-name-through-the-web-hosts-proxy.md)). It does not
   decrypt, so it cannot add a header, and it does not send the PROXY protocol (`proxy_protocol off`), the other way
   a proxy can tell the next hop who connected.
3. **The service**: annotation, section correction, segmentation, the galleries, the IIS host, the documentation
   site. Identity is not behind the proxy on the web host: its public name has an address of its own and goes
   straight to `viking-identity` (checked 2026-12-07). Where a host does route the Identity name through the proxy
   instead, the proxy decrypts the request on an internal listener and forwards it to Identity over a second TLS
   connection, with `X-Forwarded-For` headers.

Each hop that opens its own connection replaces the source address with its own. So a service sees the hop just
before it, never further back, unless a header carries the address on and the service reads it.

## What each place sees

| Place | Address it sees | Where it is written |
|---|---|---|
| The balancer | The caller's | The balancer's own logs, kept by its team. |
| `viking-proxy`, port 443 | The address the balancer delivers: the caller's, if the balancer forwards packets without changing their source; the balancer's own, if it opens its own connection (a full proxy, or source NAT). | Only in the error log, as `client: <address>`, when a connection fails (for example `connect() failed (111: Connection refused) while connecting to upstream, client: ...`). The proxy keeps no log of good connections on 443. |
| A service behind a passthrough name | The proxy's address, for every caller | That service's own log. No header: the proxy never opened the request. |
| `viking-proxy`'s access log for the Identity name (only where the proxy carries it) | `127.0.0.1`: the internal listener receives the connection from the proxy's own port 443 | `stack.ps1 viking-proxy logs`, lines with the Identity name. |
| Identity behind the proxy (only where the proxy carries it) | The proxy's address. The request carries `X-Forwarded-For: 127.0.0.1` (after anything the client itself sent), and Identity does not read the header. | Identity's issuer log ([Find and read Identity's log files](../how-to/find-and-read-identitys-log-files.md)). |
| Identity on an address of its own (the web host today) | The address the balancer delivers, as for the proxy | Identity's issuer log. |
| The IIS host, `websvc` on 443 | The web host's address | IIS logs, `c-ip` ([Who calls a volume's OData](../reference/who-calls-a-volumes-odata.md)). |
| The IIS host, `websvc` over plain HTTP on port 80 (only with `VIKING_HTTP_UPSTREAM_WEBSVC`) | The proxy's address, with the address the proxy saw in `X-Forwarded-For` | IIS does not log that header by default. |

Identity does not read forwarded headers (it never did in effect, and the no-op call was removed in Viking
`dev` b118a8040), so the `X-Forwarded-For` header the proxy adds changes nothing. It would only show `127.0.0.1` anyway: the address was
already lost at the proxy's own internal hop.

## What it means for logs

- **One address for everyone.** In the annotation, correction, segmentation and Identity logs, every outside caller
  has the same address. Tell callers apart by what the service logs besides the address: the user name (the
  correction service logs `{Method} from {Caller}` with the signed-in user's name when there is one, and the address
  only otherwise), the program's `User-Agent` in IIS logs, the volume, and the time.
- **Times line up the logs.** To find one person's failed request, match the time in the service log with the time
  they report, and with the balancer's log when you need their address. That only works when the hosts' clocks agree
  ([Clock sync on the hosts](clock-sync-on-the-hosts-and-what-a-skewed-clock-breaks.md)).
- **Failures show more than successes.** A connection the proxy could not pass on appears in its error log with the
  address the proxy saw. A connection that worked leaves no line in the proxy.
- **The real address is with the balancer's team.** Ask them for their log at the time, when you need to know which
  computer connected (a script hammering a volume, a probe).

[Find the log line behind a reported failure](../how-to/find-the-log-line-behind-a-failure.md) uses these rules.

## What it means for rate limits

None of the services limits requests by client address today. The proxy has no `limit_req` or `limit_conn`, and
Identity, the annotation and the correction servers register no rate limiter. The segmentation server's limits
(`SEGMENTATION_MAX_CONCURRENT_STREAMS`, `SEGMENTATION_MAX_CONCURRENT_RPCS`, the demo site's worker pool) count every
caller together.

That is also why a per-address limit would not work as expected behind the proxy: every caller shares the proxy's
address, so one busy script would use up the allowance and every annotator would be refused with it. A limit by
signed-in user, or one set at the balancer, which still sees callers apart, avoids that.

Repeated wrong passwords are limited per account instead: the management site's login locks the account after
several failures (ASP.NET Identity's lockout, at its default settings), whichever address they come from.

## What it means for Identity's sign-in records

Identity writes every success, failure, error and information event (sign-ins, token requests, refused clients) to
its issuer log, and each event carries a `RemoteIpAddress`. Behind the proxy that field holds the proxy's address for
everyone. The record still says who signed in, with which client, and when; it does not say from where. The
management site's own line, `User logged in.`, carries no address at all.

So when an account may be misused, the issuer log tells you which account and when, and the balancer's log for the
same minutes tells you which computer.

## What it means for checks by address

Two consequences that are easy to miss:

- **Loopback-only commands stay local.** The correction service accepts its manual `RebuildVolume` only from a
  caller inside its own container (loopback). A caller through the proxy arrives from the proxy's address, never
  loopback, so this check holds behind the proxy too.
- **`X-Forwarded-For` can be forged.** The proxy appends to what the client sent; in the rehearsal a client that sent
  `X-Forwarded-For: 192.0.2.7` reached Identity with `192.0.2.7, 127.0.0.1`. A program that one day reads the header
  must trust only the entries added by hops it knows, never the first one.

## Why the proxy doesn't pass the address on

Passing the address on through 443 would need the PROXY protocol: a short header the proxy sends before the TLS
bytes. Every service behind it would then have to expect that header; one that does not reads it as a broken TLS
handshake and fails. The services' listeners are not set up for it, so turning it on in the proxy alone would cut
off every passthrough name. Each service would have to change first, with its proxy line, in the same window.

<!-- media wanted: top-to-bottom diagram: caller, balancer (sees caller), viking-proxy :443 (sees balancer or
caller), services (see proxy); a side branch for the Identity name through the proxy's internal listener
(127.0.0.1) with X-Forwarded-For. -->

## Related pages

- [Run the web host's proxy behind a TLS-terminating load balancer](../how-to/run-the-web-hosts-proxy-behind-a-tls-terminating-load-balancer.md)
- [Troubleshoot Identity sign-in failures by log line](../how-to/troubleshoot-identity-sign-in-failures-by-log-line.md)
- [Read a container's logs and find why it restarted](../how-to/read-a-containers-logs-and-find-why-it-restarted.md)
