---
page-kind: how-to
sources:
  - "Sam2Trainer:SegmentationServer/rebuild-and-start.ps1 (2e08077: after writing the proxy map it prints the nginx -t / nginx -s reload advice, not a restart)"
  - Sam2Trainer:SegmentationServer/rebuild-and-start.ps1 (proxy-models.map, cert-names.names, SEGMENTATION_PROXY_MAP_DIR, SEGMENTATION_CERT_NAMES_DIR, SEGMENTATION_UPSTREAM_HOST, row network backend/published/macvlan, a published row without SEGMENTATION_UPSTREAM_HOST or VIKING_COMPUTE_HOST refused; 5d44ec8: ports above lastPort, the -Force check only with SEGMENTATION_CERT_NAMES_DIR set)
  - Sam2Trainer:deploy/examples/example.viking-segmentation.run.env
  - Viking:Servers/proxy/docker-compose.yml (models.d mount)
  - Viking:Servers/proxy/templates/stream.conf.template (include /etc/nginx/models.d/*.map)
  - connectomes-deploy:stack.ps1 (model action, exec, doctor's viking-proxy upstream checks of models.d lines)
  - connectomes-deploy:docs/segmentation-host.md (More models)
  - "Rehearsal 2026-12-07 on the dev box: rebuild-and-start.ps1 at Sam2Trainer 32fc590 run against scratch Run/Data folders (no SEGMENTATION_UPSTREAM_HOST, with it, with VIKING_BACKEND_NETWORK); throwaway nginx:stable containers with the Viking proxy templates at c3d3320cd and a self-signed certificate for example.org; each generated map line loaded, nginx -t, curl through the proxy, the proxy's error log"
  - "Reload instead of restart for a map change: rehearsal of 2026-12-07 listed on route-a-name-through-the-web-hosts-proxy.md (Viking proxy at 6e3f42e38; no failed request across nginx -s reload, a broken line refused with the old map still serving)"
---

# Route a segmentation model from a compute host to the web host's proxy

Make a model server on the GPU compute host answer as `<prefix>.segmentation.<domain>` through `viking-proxy` on the
web host, and check the route without touching the running services.

```{note}
Rehearsed on 2026-12-07 in throwaway containers and scratch folders (see `sources:`); the messages below come from
that rehearsal. Nothing was changed on the web or compute host while writing this page.
```

`stack.ps1 viking-segmentation model` starts a model's container and writes one proxy line per model,
`<host name> <host:port>;`. When the proxy runs on the same host, setting `SEGMENTATION_PROXY_MAP_DIR` puts the
line straight into the proxy's `models.d` folder, and only a proxy reload is left
([Segmentation deployment](../reference/viking/server/deployment/segmentation.rst)). This page is for the other case:
the model on the compute host, the proxy on the web host. Adding the model itself (weights, manifest, Identity
resource): [Operate the segmentation server](operate-the-segmentation-server.md). How the proxy's name map works:
[Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md).

A wrong line does not fail anywhere you would see it: `nginx -t` accepts it, the proxy starts, and only requests for
that model fail. Viking then shows a segmentation error for that model while every other model works. The read
back in step 4 catches it.

## Before you start

1. **DNS.** The model's name must resolve to the proxy's public address. There is no wildcard record: each
   `<prefix>.segmentation.<domain>` needs its own record from Pitt IT. If the bare `segmentation.<domain>` points
   straight at the compute host, a model name does not follow it through the proxy; check which address each name
   has (from outside campus: `dig @8.8.8.8 <prefix>.segmentation.<domain>`).
2. **Certificate.** The proxy passes TLS through, so the model server presents the certificate itself. The name has
   two labels, so it needs `*.segmentation.<domain>` (or the name itself) on the certificate;
   `*.<domain>` does not cover it.
3. **Firewall.** Ask the deploy maintainers for the firewall request for this host
   ([Ports and remote access](../reference/ports-and-remote-access.md)); it covers the model's port.

## On the compute host

1. Tell the script how the web host reaches this host. In
   `/srv/docker/Run/viking-segmentation/viking-segmentation.run.env`:

   ```text
   SEGMENTATION_UPSTREAM_HOST=<compute host name as the web host resolves it>
   ```

   Leave `SEGMENTATION_PROXY_MAP_DIR` and `SEGMENTATION_CERT_NAMES_DIR` unset (the proxy's folders are on the
   other host), and leave `VIKING_BACKEND_NETWORK` out of this host's `host.env`. Without `SEGMENTATION_UPSTREAM_HOST`
   (or `VIKING_COMPUTE_HOST`, which the compute host's set-up leaves empty) the script stops on a published row.

2. Add or update the model (as in [Operate the segmentation server](operate-the-segmentation-server.md), Add a model):

   ```bash
   stack.ps1 viking-segmentation model v7 v7/v7.3.pt
   ```

   It ends with `Proxy map: .../proxy-models.map. On the proxy host, put it in viking-proxy's models.d folder as
   segmentation.map, then check and reload it there: stack.ps1 viking-proxy exec -- nginx -t, then stack.ps1
   viking-proxy exec -- nginx -s reload.` and lists every model with its network, which must be `published`.
   Step 5 on the web host does that.

3. Read the files it wrote:

   ```bash
   cat /srv/docker/Data/viking-segmentation/proxy-models.map /srv/docker/Data/viking-segmentation/cert-names.names
   ```

4. Check every line of the map. The upstream must be the compute host and the model's port:

   | The line ends in | Means | Do |
   |---|---|---|
   | `<compute host>:<port>;` | Right: a `published` row the web host can reach. | Go on. |
   | `localhost:<port>;` | A hand-written line: on the web host `localhost` is the proxy itself. | Step 1, then run step 2 again. |
   | `segmentation-<prefix>:443;` | A `backend` row: only a proxy on this host can resolve that name. | Remove `VIKING_BACKEND_NETWORK` from `host.env` (or set `"network": "published"` in the row of `models.json`), then step 2 again. |
   | `<address>:443;` | A `macvlan` row: the model has its own address on the LAN. | Right, if the web host can reach that address on 443. |

   The map holds every model on this host, not only the new one, and replaces the whole file on the web host.

## On the web host

1. Back up the current map, if there is one:

   ```bash
   cp /srv/docker/Data/viking-proxy/models.d/segmentation.map /srv/docker/Data/viking-proxy/models.d/segmentation.map.bak-$(date +%Y%m%d-%H%M%S)
   ```

   Keep the backup out of the folder's `*.map` pattern (the name above ends in the date, so it is not loaded).

2. Copy the compute host's map in as `segmentation.map`:

   % check: skip copies between two hosts
   ```bash
   scp <compute host>:/srv/docker/Data/viking-segmentation/proxy-models.map /srv/docker/Data/viking-proxy/models.d/segmentation.map
   ```

3. If this host's `viking-certs` requests the certificate (`TLS_MODE` is not `manual`), copy the names too, restart
   the renewer so it asks for the new name now instead of within 12 hours, then push the certificate to the compute
   host once it is issued:

   % check: skip copies between two hosts
   ```bash
   scp <compute host>:/srv/docker/Data/viking-segmentation/cert-names.names /srv/docker/Data/viking-certs/names.d/segmentation.names
   ```

   ```bash
   stack.ps1 viking-certs restart
   stack.ps1 certs status
   stack.ps1 certs push -From web
   ```

   With `TLS_MODE=manual` the certificate comes from you and must already cover the name.

   The compute host's script cannot warn you here: with `SEGMENTATION_CERT_NAMES_DIR` unset it never compares names.
   A name that no `*.segmentation.<domain>` in `TLS_HOSTNAMES` covers makes this restart issue a certificate with a
   new key, which may sign users out; do it in a [maintenance window](plan-a-maintenance-window.md). When the names
   folder is on the same host as the script, the script itself stops and asks for `-Force`
   ([When the certificate names change](../explanation/how-models-json-becomes-compose-generated-yaml-and-the-segmentation-servers.md#models-json-certificate)).

4. Test the configuration in the running proxy. This reads the files only; the proxy keeps serving the old map:

   ```bash
   stack.ps1 viking-proxy exec -- nginx -t
   ```

   It must end with `test is successful`.

5. Reload the proxy so it loads the map. No name stops and open connections stay
   ([Reload or restart](route-a-name-through-the-web-hosts-proxy.md#proxy-reload-or-restart)):

   ```bash
   stack.ps1 viking-proxy exec -- nginx -s reload
   ```

   An `[emerg]` line means the map was not loaded and the old one still serves: go back to step 4.

## Check the route

All read-only, on the web host. They run inside the proxy, so they work on the macvlan overlay too.

1. The line is loaded:

   ```bash
   stack.ps1 viking-proxy exec -- grep -n 'v7.segmentation' /etc/nginx/models.d/segmentation.map
   ```

2. The proxy reaches the compute host's port:

   ```bash
   stack.ps1 doctor
   ```

   Look for `[OK  ] [viking-proxy] upstream <compute host>:<port> reachable from <proxy container>` (without a
   running proxy it probes from the host and leaves out `from ...`). A `[WARN] ... did not answer within 3 s` line for
   the model's upstream is the firewall row of [Troubleshooting](#troubleshooting).

3. A request for the name reaches the model server with a valid certificate:

   ```bash
   stack.ps1 viking-proxy exec -- curl -s -o /dev/null -w '%{http_code} %{errormsg}\n' --resolve v7.segmentation.<domain>:443:127.0.0.1 https://v7.segmentation.<domain>/
   ```

   Any HTTP status means the route works; `000` with a message means it does not ([Troubleshooting](#troubleshooting)).

4. From Viking, select the model's segmentation service and segment a cell you know
   ([Operate the segmentation server](operate-the-segmentation-server.md), Add a model, steps 5 and 6). The compute
   host's `stack.ps1 viking-segmentation logs -Service segmentation-v7` shows the request.

## Retire a model

The routing part is below. Before you start, read
[Retire or rename a segmentation model row safely](retire-or-rename-a-segmentation-model-row-safely.md): removing a
row can re-issue the certificate, frees its port for the next row, and leaves saved addresses in annotators' Viking.

1. On the compute host: `stack.ps1 viking-segmentation model -Remove v7`. The map is written again without it.
2. On the web host: copy the map in again (step 2), `nginx -t`, reload the proxy (step 5). The name then falls to
   the proxy's default upstream.
3. Delete the model's Segmentation Service in Identity, and ask Pitt IT to remove the DNS record.

To undo a map change, copy the backup back over `segmentation.map`, run `nginx -t` and reload the proxy.

## Troubleshooting

Messages from `curl` in [Check the route](#check-the-route), step 3, and from the proxy's log
(`stack.ps1 viking-proxy logs -Tail 50`).

| What you see | Cause | Fix |
|---|---|---|
| `000 TLS connect error: error:0A000126:SSL routines::unexpected eof while reading`, log: `localhost could not be resolved (3: Host not found) while proxying connection` | The line names `localhost`. | Set `SEGMENTATION_UPSTREAM_HOST` on the compute host, run `model` again, copy the map again. |
| Same `curl` line, log: `segmentation-<prefix> could not be resolved (2: Server failure)` | A `backend` row from a compute host with `VIKING_BACKEND_NETWORK`. | Step 4 of [On the compute host](#on-the-compute-host). |
| Same `curl` line, log: `connect() failed (111: Connection refused) while connecting to upstream` | The model's container is not running, or its port differs from the line. | `stack.ps1 viking-segmentation status` on the compute host; compare the port in `models.json` with the line. |
| Log: `upstream timed out (110: Connection timed out) while connecting to upstream`; `doctor`: `did not answer within 3 s` | The compute host's firewall or the network drops the web host's connection. | Open the port to the web host only ([Ports and remote access](../reference/ports-and-remote-access.md)). |
| `curl`: `SSL: no alternative certificate subject name matches target hostname` | The certificate lacks `*.segmentation.<domain>`. | Step 3 of [On the web host](#on-the-web-host), or get the name added to the manual certificate. |
| The model's name shows the documentation site or the landing page | The name is not in the loaded map: the file was not copied, or the proxy was not reloaded. | [Check the route](#check-the-route), step 1; reload the proxy (step 5 on the web host). |
| `nginx -t`: `conflicting parameter "<name>"` | The name is in another `models.d` file too. | Keep one line per name ([Route a name through the web host's proxy](route-a-name-through-the-web-hosts-proxy.md), Troubleshooting). |
| `model`: `Row '<prefix>': network backend needs VIKING_BACKEND_NETWORK in host.env` | The row says `"network": "backend"` on a host without the backend network. | Set the row's network to `published`. |
