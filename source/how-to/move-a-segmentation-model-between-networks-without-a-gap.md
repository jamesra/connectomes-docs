---
page-kind: how-to
sources:
  - "Sam2Trainer:SegmentationServer/rebuild-and-start.ps1 (2e08077: after writing the proxy map it prints the nginx -t / nginx -s reload advice, not a restart)"
  - "Sam2Trainer:SegmentationServer/rebuild-and-start.ps1 (5d44ec8: row fields network, hostname, port, mac, ip, dhcpHostname; a row without network follows VIKING_BACKEND_NETWORK; map line per network; 'both use the host name'; the network checks; the certificate re-issue check and -Force; ports above lastPort; -DryRun)"
  - "connectomes-deploy:stack.ps1 (fab1e2f: Invoke-ModelAction runs up -d --remove-orphans --force-recreate for the selected rows only, and without --force-recreate after -Remove; exec)"
  - "connectomes-deploy:docs/segmentation-host.md (macvlan: the host itself can't reach the container's IP; traffic to it bypasses the host firewall; backend needs the proxy on the same host)"
  - "Viking:Servers/proxy/templates/stream.conf.template (6e3f42e38: models.d/*.map in the SNI map; proxy_timeout 24h), Servers/proxy/docker-compose.yml (models.d mount; no viking.tls-reload label since bdb2cdb09)"
  - "connectomes-deploy:stacks/viking-proxy/compose.backend.yaml (the proxy on default and backend networks as viking-proxy)"
  - "Rehearsal 2026-12-07 on the dev box, throwaway only. (1) rebuild-and-start.ps1 at Sam2Trainer 5d44ec8 on scratch folders: a published row v7; VIKING_BACKEND_NETWORK set without pinning it (a dry run listed v7 as backend); v7 pinned published and v7b added as backend; host names swapped in one edit; the reverse (duplicate name) refused; v7 removed; with and without *.segmentation.example.org in TLS_HOSTNAMES. (2) Two stand-in TLS gRPC servers (GetServerStatus only) from the local viking-segmentation-server image behind an nginx:stable-alpine SNI proxy on a throwaway network: a client held one channel open and opened a fresh one every 0.5 s while the map line was switched with nginx -t and nginx -s reload, then the old server was stopped. New connections reached the new server from the reload on; the held channel stayed on the old server until it stopped, then reached the new one with no failed call. Containers and network removed; no live host touched."
---

(move-model-network)=

# Move a segmentation model between networks without a gap

Change how `viking-proxy` reaches one model (its row's `network`: `published`, `backend` or `macvlan`) while its host
name keeps answering, by starting a second row on the new network and switching the name over.

```{note}
Rehearsed on scratch folders and throwaway containers on 2026-12-07 (see `sources:`). Nothing on a live host was
changed while writing this page.
```

Changing `network` in place (edit the row, run `model v7`) stops the container and starts a new one, which takes up to
10 minutes to load its weights. Until it is healthy every request for the name fails, and annotators see
`failed to connect to all addresses` in the middle of tracing. The steps below keep the old container serving until
the new one is ready, then move the name in one proxy reload. Outlines do not change: both containers run the same
weights, and finished outlines are cached by model version, so the new row reuses them.

What each network is and how it becomes a map line:
[How models.json becomes compose.generated.yaml and the segmentation servers](../explanation/how-models-json-becomes-compose-generated-yaml-and-the-segmentation-servers.md#models-json-network).
The example moves row `v7` from `published` to `backend`; other moves differ only in the fields of step 2.

(move-model-which)=

## Which moves work

| From → to | Needs |
|---|---|
| `published` → `backend` | `viking-proxy` on this host, on the backend network ([Run the proxy and segmentation on one host over the backend network](run-the-proxy-and-segmentation-on-one-host-over-the-backend-network.md), steps 2, 3 and 6). |
| `backend` → `published` | `SEGMENTATION_UPSTREAM_HOST` in the run env, and a free host port for the row. |
| `published` → `macvlan` | `viking-proxy` on **another** host (this host cannot reach its own macvlan addresses), a second DHCP reservation (MAC and IP) from your network team, and `SEGMENTATION_LAN_PARENT`, `_SUBNET` and `_GATEWAY` in the run env. Traffic to the address bypasses the host firewall. |
| `macvlan` → `published` | `SEGMENTATION_UPSTREAM_HOST` and a free host port. |
| `backend` ↔ `macvlan` | Not on one host: `backend` needs the proxy here, `macvlan` needs it elsewhere. Move the proxy first, then use the rows above. |

(move-model-before)=

## Before you start

1. **The wildcard.** `TLS_HOSTNAMES` lists `*.segmentation.<domain>` on the host whose `viking-certs` issues the
   certificate. The move adds and removes host names; under the wildcard that changes nothing on the certificate.
   Without it, use [Without the wildcard](#move-model-no-wildcard) instead.
2. **Room for two copies.** Both containers run for a while: about 1 GiB of GPU memory each plus their embedding
   caches ([Capacity of the services](../reference/capacity-of-the-services.md)). Check with
   `stack.ps1 viking-segmentation exec -Service segmentation-v7 -- nvidia-smi`.
3. **Pin every row.** A row without `"network"` follows `VIKING_BACKEND_NETWORK`. If you set that for the first time
   for this move, every unpinned row turns into `backend` at the next `model` run, and its map line changes while its
   container stays published. Add `"network": "published"` to each row that should stay.
4. **No proxy restart in the next hour.** A restart loads the map from step 4 early. A renewal no longer restarts
   `viking-proxy` (it reads the new certificate at the next connection), but a proxy created before Viking
   `bdb2cdb09` still carries `viking.tls-reload`, and `viking-certs` restarts it at a renewal until
   `stack.ps1 viking-proxy up` recreates it. If `docker inspect viking-proxy` still shows that label, look at the last
   renewal line: `stack.ps1 viking-certs logs -Tail 500`.

(move-model-steps)=

## Move the row

1. Back up the table:

   ```bash
   cp /srv/docker/Run/viking-segmentation/models.json /srv/docker/Run/viking-segmentation/models.json.bak-$(date +%Y%m%d-%H%M%S)
   ```

2. Edit `/srv/docker/Run/viking-segmentation/models.json` in one go: give the old row a parking name, and add a row
   with a new prefix on the new network that takes over the public name. Copy `identitySegmentationService` and
   `cacheMaxMemoryBytes` from the old row if it has them:

   ```json
   {
     "models": [
       { "prefix": "v7", "model": "v7/v7.3.pt", "port": 40445, "network": "published",
         "hostname": "v7-old.segmentation.<domain>" },
       { "prefix": "v7b", "model": "v7/v7.3.pt", "network": "backend",
         "hostname": "v7.segmentation.<domain>" }
     ],
     "lastPort": 40445
   }
   ```

   For a `published` target give the new row `"port"` one above `lastPort`. For `macvlan` give it `"mac"`, `"ip"` and
   `"dhcpHostname"` from the new reservation. The parking name needs no DNS record.

3. Check what will be written:

   ```bash
   stack.ps1 viking-segmentation model v7b -DryRun
   ```

   The list must show `v7-old.segmentation.<domain>` with the old network and `v7.segmentation.<domain>` with the new
   one, and every other row with the network it has now.

4. Start the new row. Only `segmentation-v7b` is created; `segmentation-v7` keeps running and keeps serving, because
   the proxy still has the old map loaded:

   ```bash
   stack.ps1 viking-segmentation model v7b
   ```

   With `SEGMENTATION_PROXY_MAP_DIR` set it ends with `Wrote the proxy map to ... Load it with a reload, not a restart
   (a bad line in a restart takes every name down): stack.ps1 viking-proxy exec -- nginx -t, then stack.ps1
   viking-proxy exec -- nginx -s reload.` Don't load it yet: step 7 does.

5. Wait until the new server is healthy and has loaded the right model. `status` must show
   `segmentation-v7b ... Up ... (healthy)`, and the log `Serving model v7 (v7.3); ...`:

   ```bash
   stack.ps1 viking-segmentation status
   stack.ps1 viking-segmentation logs -Service segmentation-v7b -Tail 2000
   ```

   Then ask it directly, bypassing the proxy
   ([Check which model answered an outline](check-which-model-answered-an-outline.md#which-model-now)):

   ```bash
   stack.ps1 viking-segmentation exec -Service segmentation-v7b -- python3 -c 'import sys,grpc; from segmentation_grpc import SegmentationServiceStub as S, ServerStatusRequest as R; n=sys.argv[1]; t=sys.argv[2] if len(sys.argv)>2 else n+":443"; c=grpc.secure_channel(t, grpc.ssl_channel_credentials(), options=[("grpc.ssl_target_name_override", n)]); s=S(c).GetServerStatus(R(), timeout=5); m=s.model; print(n, "via", t, "| model", m.model_id, m.model_version, "|", m.display_name, "| up", int(s.uptime_seconds), "s")' v7.segmentation.<domain> localhost:443
   ```

6. Read the new map. It has `v7.segmentation.<domain>` pointing at the new row and the parking name at the old one:

   ```bash
   cat /srv/docker/Data/viking-segmentation/proxy-models.map
   ```

   % check: skip sample map from the rehearsal
   ```text
   v7-old.segmentation.<domain>                                 192.0.2.20:40445;
   v7.segmentation.<domain>                                     segmentation-v7b:443;
   ```

   If the proxy runs on another host (the `macvlan` target), copy the map there as in
   [Route a segmentation model from a compute host to the web host's proxy](route-a-segmentation-model-from-a-compute-host-to-the-web-hosts-proxy.md),
   On the web host, steps 1 and 2.

7. Switch the name: test the configuration, then reload, on the host that runs `viking-proxy`:

   ```bash
   stack.ps1 viking-proxy exec -- nginx -t
   stack.ps1 viking-proxy exec -- nginx -s reload
   ```

   `nginx -t` must end with `test is successful`. A reload, unlike `restart`, drops no connection: new connections
   follow the new map at once, while connections already open stay with the old container.

8. Check the name through the proxy: run the command from step 5 with `viking-proxy:443` instead of `localhost:443`
   (from a `published` or `macvlan` row, the proxy's address such as `192.0.2.10:443`). `up` must match the new
   container's, not the old one's.

9. Retire the old row once its log shows no new requests for a few minutes:

   ```bash
   stack.ps1 viking-segmentation logs -Service segmentation-v7 -Tail 50
   stack.ps1 viking-segmentation model -Remove v7
   ```

   Connections Viking still holds to the old container close, and Viking's next request reconnects through the proxy
   to the new one. In the rehearsal no request failed; a request running at that moment can fail once, and trying
   again works. The parking name leaves the map; with the wildcard nothing changes on the certificate
   (`The changed names are under a wildcard in TLS_HOSTNAMES, so the certificate stays as it is.`). Reload the proxy
   again (step 7) to drop the parking name.

10. Clean up after the old row as in
    [Retire or rename a segmentation model row safely](retire-or-rename-a-segmentation-model-row-safely.md#retire-model-steps),
    steps 6 and 7: its cache folders, its host port in the firewall (`published`), or its reservation (`macvlan`).
    Skip that page's Identity and DNS steps: the public name and its Segmentation Service did not change, and no
    annotator has to do anything.

From now on the model's row is `v7b`: weights are swapped with `model v7b <file>`, its container is
`segmentation-v7b`, and a model without a manifest shows `v7b` as its name in Viking's picker. When you are sure, delete
the backup from step 1.

(move-model-roll-back)=

## Roll back

Before step 9 the old container still runs, so the switch can be undone without a gap: edit `models.json` to give
`v7` its name back (`"hostname": "v7.segmentation.<domain>"`) and `v7b` a parking name, run
`stack.ps1 viking-segmentation model v7b`, wait for it to be healthy, and reload the proxy (step 7). Then
`stack.ps1 viking-segmentation model -Remove v7b`. After step 9, move again in the other direction.

(move-model-no-wildcard)=

## Without the wildcard

Every added or removed name then issues a new certificate with a new key, which can sign users out, and `model` stops
before writing (`Changing the certificate names (...) restarts viking-certs, ... Run again with -Force to go ahead, ...`).
The move above would do that three times. Instead, in a [maintenance window](plan-a-maintenance-window.md), change the
row in place, which keeps its name:

1. Back up and edit `models.json`: change only `"network"` of row `v7` (and `port`, or `mac` and `ip`).
2. `stack.ps1 viking-segmentation model v7`. The names are unchanged, so it does not stop.
3. Wait for `(healthy)` (up to 10 minutes; the name fails meanwhile), load the map (step 7 above), and check (step 8).

(move-model-check)=

## Check

1. `stack.ps1 viking-segmentation status` lists `segmentation-v7b` as `(healthy)` and no `segmentation-v7`.
2. The proxy has one line for the name:
   `stack.ps1 viking-proxy exec -- grep -n 'v7.segmentation' /etc/nginx/models.d/segmentation.map`.
3. In Viking, select the service and segment a cell you know; `segmentation-v7b`'s log shows the request.

(move-model-troubleshooting)=

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `Rows 'v7' and 'v7b' both use the host name v7.segmentation.<domain>.` | The new row took the name before the old row got its parking name. Nothing was written. | Change both `hostname` fields in the same edit (step 2). |
| The dry run lists other rows as `backend` | `VIKING_BACKEND_NETWORK` is newly set and those rows have no `"network"`. | Pin them ([Before you start](#move-model-before), step 3). |
| `Row 'v7b': network backend needs VIKING_BACKEND_NETWORK in host.env (the Docker network viking-proxy shares).` | The host has no backend network yet. | [Run the proxy and segmentation on one host over the backend network](run-the-proxy-and-segmentation-on-one-host-over-the-backend-network.md), step 2. |
| `Row 'v7b' is published but has no port. Give it a free host port in models.json (each row its own).` | A `published` target without `port`. | A port above `lastPort`. |
| `Row 'v7b': network macvlan needs 'mac' (the DHCP reservation).` | A `macvlan` target without its reservation. | Add `mac` and `ip`. |
| `Changing the certificate names (v7-old.segmentation.<domain>) restarts viking-certs, ...` | No `*.segmentation.<domain>` in `TLS_HOSTNAMES`. Nothing was written. | [Without the wildcard](#move-model-no-wildcard). |
| After step 7 the proxy log shows `segmentation-v7b could not be resolved` | The proxy is not on the backend network. | Undo with [Roll back](#move-model-roll-back), then put the proxy on the network. |
| After step 7 requests for a `macvlan` row fail | The proxy runs on the same host as the row (not rehearsed; see `sources:`). | Roll back; a `macvlan` row needs the proxy on another host. |
| Step 8 shows the old container's `up` | The reload did not happen, or the map was not copied to the proxy's host. | Read the map inside the proxy (Check, step 2), then reload again. |
