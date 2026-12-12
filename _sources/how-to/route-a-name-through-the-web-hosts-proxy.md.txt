---
page-kind: how-to
sources:
  - Viking:Servers/proxy/docker-compose.yml
  - Viking:Servers/proxy/nginx.conf
  - Viking:Servers/proxy/templates/stream.conf.template
  - Viking:Servers/proxy/templates/http.conf.template
  - Viking:Servers/proxy/templates/landing.conf.template
  - Viking:deploy/stacks.psd1 (viking-proxy DataDirs models.d)
  - Viking:deploy/examples/example.viking-proxy.run.env
  - Viking:deploy/examples/example.viking-docs.run.env
  - connectomes-deploy:stack.ps1 (exec, config, restart; doctor's viking-proxy upstream checks and loop warning)
  - connectomes-deploy:stacks/viking-proxy/compose.macvlan.yaml
  - connectomes-deploy:.cursor/skills/operate-web-host/SKILL.md (load balancer health monitors without SNI)
  - Sam2Trainer:SegmentationServer/rebuild-and-start.ps1 (writes segmentation.map; SEGMENTATION_PROXY_MAP_DIR)
  - "Rehearsal 2026-12-07 in throwaway containers on the dev box (nginx:stable, the Viking proxy templates at c3d3320cd, a self-signed certificate for example.org): nginx -t with a good, an unterminated and a duplicate models.d line; curl with and without SNI against the default, the bare domain, an unknown name, a models.d name and a name with no upstream; the proxy's error log for each"
  - "Read-only checks from the dev box, 2026-12-07: curl to the public site with and without SNI, and curl --connect-to for an unknown name"
  - "Reload or restart, rehearsed 2026-12-07 on the dev box, throwaway only: Viking Servers/proxy at 6e3f42e38 under docker compose on high ports (nginx:stable) with two TLS stand-ins. A models.d line switched, and a new *.map file added, then nginx -t and nginx -s reload: no failed request in a curl loop every 0.1 s; up -d --force-recreate (what stack.ps1 restart runs) failed requests. A line without ';': nginx -t and nginx -s reload both refuse with [emerg], the old map keeps serving; a restart then loops (Restarting (1)) with every name down. A template edit: not seen after a reload, seen after a restart (20-envsubst-on-templates.sh runs at start). A new certificate in /certs/<name>/: served on the next handshake for the bare domain and Identity with no reload; a stand-in with a fixed ssl_certificate path needed nginx -s reload."
---

# Route a name through the web host's proxy

Send a public name to a service through `viking-proxy`, change where a name goes, or take one away, and check the
route without touching the running proxy.

```{note}
Rehearsed on 2026-12-07 in throwaway containers built from the same image and templates (see `sources:`); the
error messages below come from that rehearsal. Nothing was changed on the web host while writing this page.
```

`viking-proxy` is nginx on the [web host](../reference/host-layout.md). On port 443 it reads the name the client
asks for ({term}`SNI`, see the [glossary](../reference/glossary.md)) and passes the still-encrypted connection to that
name's upstream, a `host:port` where the service presents the shared certificate itself. Only the Identity name and
the built-in landing page are decrypted in the proxy. The full routing, and each name's default upstream:
[Viking proxy reference](../reference/viking/server/deployment/proxy.rst) and
[Ports and remote access](../reference/ports-and-remote-access.md). The dev box has a different proxy:
[Add, change or remove a name on the dev box's reverse proxy](add-change-or-remove-a-name-on-the-dev-boxs-reverse-proxy.md).

(proxy-reload-or-restart)=

## Reload or restart

A **reload** (`stack.ps1 viking-proxy exec -- nginx -s reload`) makes nginx read its files again in the running
container. New connections follow the new configuration at once; open connections (gRPC streams, long exports) stay
where they are. If the files fail the test, nginx refuses the reload with the `[emerg]` line and keeps serving the
configuration it has.

A **restart** (`stack.ps1 viking-proxy restart`) recreates the container. Every name stops for a few seconds and open
connections are cut. If the files fail the test, the container restarts again and again, and every name stays down
until the files are fixed.

| What changed | Do |
|---|---|
| A file in `Data/viking-proxy/models.d/` (`segmentation.map` or your own `*.map`): added, edited or deleted | `nginx -t`, then reload |
| The shared certificate in the certificates folder | Nothing for the proxy: the Identity name and the landing page read it at each new connection. Every other name is passed through, so the service behind it presents the certificate. |
| A key in `viking-proxy.run.env` or `host.env` (`VIKING_UPSTREAM_*`, `VIKING_HOSTNAME_*`, `PROXY_*`) | Restart, at a quiet time: the templates are filled in from these keys only when the container starts |
| The proxy's `nginx.conf` or a template (a Viking update), or its image | Restart, at a quiet time |

A reload never fills the templates in again: after a run-env change it keeps the old values without a warning.

## Choose where the route goes

| The name | Where you set it |
|---|---|
| A standard service name: Identity, annotation, corrections, segmentation and its demo, the galleries, websvc, the bare domain | One `VIKING_UPSTREAM_<SERVICE>` key in `Run/viking-proxy/viking-proxy.run.env` ([section A](#a-change-a-standard-name-s-upstream)) |
| A segmentation model server (`<prefix>.segmentation.<domain>`) | `stack.ps1 viking-segmentation model` writes `segmentation.map` for you ([Operate the segmentation server](operate-the-segmentation-server.md)); don't edit that file |
| Any other name, e.g. a volume server | Your own file in `Data/viking-proxy/models.d/` ([section B](#b-add-another-name-with-a-models-d-file)) |
| Connections that name nothing (the campus load balancer's health monitors) and names not in the map | `VIKING_UPSTREAM_DEFAULT` ([section C](#c-the-default-upstream)) |

## Before you start

1. **DNS.** A public name needs a DNS record pointing at the proxy's public address. Pitt IT makes it; there is no
   wildcard record. Until it exists, test with `--connect-to` (see [Check a route](#check-a-route)).
2. **Certificate.** The proxy does not decrypt, so the service's own certificate must name the new host. The shared
   `*.<domain>` certificate covers one label (`name.<domain>`), not two (`a.b.<domain>`):
   [Get and renew a certificate for an nginx volume server](get-and-renew-a-certificate-for-an-nginx-volume-server.md).
3. **Upstream.** Note the service's TLS `host:port` as the proxy will see it:

   | Service runs | Upstream to write |
   |---|---|
   | On the web host, on a published port | `host.docker.internal:<port>` |
   | In a container on the proxy's Docker network (`viking-proxy_default`) | `<container or service name>:<port>`, e.g. `viking-docs:8450` |
   | On another host | `<host name or address>:<port>`; open that port to the web host only |

   A value is always `host:port`, never a URL.

## A. Change a standard name's upstream

On the web host:

1. Back up the run env:

   ```bash
   cp /srv/docker/Run/viking-proxy/viking-proxy.run.env /srv/docker/Run/viking-proxy/viking-proxy.run.env.bak-$(date +%Y%m%d-%H%M%S)
   ```

2. Set the key in `/srv/docker/Run/viking-proxy/viking-proxy.run.env`, e.g.
   `VIKING_UPSTREAM_CORRECTIONS=<host>:<port>`. The commented keys in
   `deploy/examples/example.viking-proxy.run.env` (Viking checkout) list every name.
3. Check the settings resolve (read-only):

   ```bash
   stack.ps1 viking-proxy config
   ```

4. Restart the proxy at a quiet time. The templates are rendered when the container starts, so a run-env change
   needs a restart, not a reload ([Reload or restart](#proxy-reload-or-restart)):

   ```bash
   stack.ps1 viking-proxy restart
   ```

5. [Check the route](#check-a-route).

To go back, copy the backup over the run env and restart again. Removing a key does not remove the name: it falls
back to that service's default upstream. To refuse a name while its service still runs, point it at a closed port such as `127.0.0.1:9`;
retiring a service needs no proxy change ([Retire a stack from a host](retire-a-stack-from-a-host.md)).

## B. Add another name with a models.d file

The proxy includes every `*.map` file in `Data/viking-proxy/models.d/` in its name map. The folder is mounted into
the running container, so you can test a new file before the proxy loads it, and load it with a reload: no name
stops.

1. Write one line per name, `<name> <host:port>;`, in a file of your own (not `segmentation.map`):

   ```bash
   echo 'volumes.<domain> host.docker.internal:8460;' > /srv/docker/Data/viking-proxy/models.d/volumes.map
   ```

2. Test the configuration in the running proxy. This reads the files only; the proxy keeps serving the old map:

   ```bash
   stack.ps1 viking-proxy exec -- nginx -t
   ```

   It must end with `test is successful`. If not, fix or delete the file ([Troubleshooting](#troubleshooting)).
3. Reload the proxy so it loads the map. Open connections are not cut
   ([Reload or restart](#proxy-reload-or-restart)):

   ```bash
   stack.ps1 viking-proxy exec -- nginx -s reload
   ```

   It prints only a `signal process started` notice. An `[emerg]` line means nothing was loaded; fix the file.

4. [Check the route](#check-a-route).

To remove the name, delete its line (or the file), run `nginx -t` again and reload.

## C. The default upstream

A connection goes to `VIKING_UPSTREAM_DEFAULT` when it names a host the map doesn't list, or names nothing at all.
The campus load balancer's health monitors name nothing, so on a host behind it the default decides whether the
balancer keeps the site's public address up.

| Host | Set the default to |
|---|---|
| Behind the campus load balancer | A TLS listener that is always up: the documentation site (`viking-docs:8450`) or the proxy's built-in landing page (`127.0.0.1:8444`). Never a closed port: the balancer then marks the address down, and every name behind the proxy goes with it. |
| Not behind a load balancer, with an IIS host | Nothing; the default is the IIS host (`VIKING_IIS_HOST`), as before. |
| Not behind a load balancer, no IIS host | Set it explicitly (`127.0.0.1:9` refuses). Unset, it falls back to the proxy itself and loops; `stack.ps1 doctor` warns. |

Change it as in [section A](#a-change-a-standard-name-s-upstream). Before pointing it at a container, check that the
container answers ([Restore the documentation site on a new web host](restore-the-documentation-site-on-a-new-web-host.md),
step 7, for `viking-docs`).

## Check a route

All of these are read-only. Run them on the web host. They run inside the proxy container, so they also work where
the proxy has its own address on the {term}`VLAN` (the macvlan overlay), which the host itself cannot reach.

1. The configuration the running proxy has loaded passes the test:

   ```bash
   stack.ps1 viking-proxy exec -- nginx -t
   ```

2. The name is in the rendered map (and in the `models.d` files):

   ```bash
   stack.ps1 viking-proxy exec -- grep -rn '<name>' /etc/nginx/conf.d/stream.conf /etc/nginx/models.d/
   ```

3. A request for the name reaches a service with a valid certificate. `--resolve` sends it to the proxy inside the
   container, whatever DNS says:

   ```bash
   stack.ps1 viking-proxy exec -- curl -s -o /dev/null -w '%{http_code} %{errormsg}\n' --resolve <name>:443:127.0.0.1 https://<name>/
   ```

   Any HTTP status (200, 404, 401) means the route works: the connection reached a TLS server whose certificate
   names the host. `000` with a message means it did not.
4. A connection that names nothing gets the default upstream (what the load balancer's monitors see). Curl sends no
   name to an address:

   ```bash
   stack.ps1 viking-proxy exec -- curl -sk -o /dev/null -w '%{http_code}\n' https://127.0.0.1/
   ```

   Behind the load balancer this must print a status, not `000`.
5. Every upstream on another host answers from the proxy's side:

   ```bash
   stack.ps1 doctor
   ```

   Look for `[viking-proxy] upstream <host>:<port> reachable`.
6. From another machine, before or after DNS exists, through the public address of the proxy:

   ```bash
   curl -s -o /dev/null -w '%{http_code}\n' --connect-to ::<domain>:443 https://<name>.<domain>/
   ```

   Say where you ran it from: a check from inside campus does not prove access from outside.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `nginx -t`: `conflicting parameter "<name>" in /etc/nginx/models.d/<file>.map:<line>` | The name is already in the map: a standard name, `segmentation.map`, or another file. | Keep one route per name: remove the duplicate line, or change the standard key instead. |
| `nginx -t`: `unexpected end of file, expecting ";" or "}" in /etc/nginx/models.d/<file>.map:<line>` | A line in the file lacks its closing `;`. | End every line with `;`. |
| `curl` prints `000 TLS connect error: error:0A000126:SSL routines::unexpected eof while reading` | The proxy took the connection but could not reach the upstream, and closed it. | Read the proxy's log (`stack.ps1 viking-proxy logs -Tail 50`); the line names the upstream. [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md) explains `connect() failed`, `upstream timed out` and `could not be resolved`. |
| `curl` prints `000 SSL: no alternative certificate subject name matches target hostname '<name>'` | The route works, but the service's certificate does not name the host. | Get a certificate that covers the name ([Before you start](#before-you-start), step 2). |
| The name shows the documentation site, the landing page or the IIS site instead of its service | The map does not list the name, so it took the default: a typo, or the proxy was not reloaded after a `models.d` change (restarted after a run-env change). | Step 2 of [Check a route](#check-a-route); then reload, or restart for a run-env key ([Reload or restart](#proxy-reload-or-restart)). |
| `nginx -s reload` prints `[emerg] ... in /etc/nginx/models.d/<file>.map:<line>` | A `models.d` file fails the test. The proxy refused the reload and still serves the old map. | Fix the line (rows above), `nginx -t`, reload again. |
| After a restart the proxy restarts again and again, and every name is down | The rendered configuration fails; `stack.ps1 viking-proxy logs -Tail 20` shows an `[emerg]` line. | Put the run-env backup back (or delete the new map file) and restart. A `models.d` change loaded with a reload instead never takes the proxy down. |
| `stack.ps1 doctor`: `[viking-proxy] neither VIKING_IIS_HOST nor VIKING_UPSTREAM_DEFAULT is set: default falls back to the proxy itself and loops` | No IIS host and no default upstream. | [Section C](#c-the-default-upstream). |
