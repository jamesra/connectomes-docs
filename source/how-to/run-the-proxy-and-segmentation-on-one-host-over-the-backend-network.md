---
page-kind: how-to
sources:
  - "Sam2Trainer:SegmentationServer/rebuild-and-start.ps1 (2e08077: after writing the proxy map it prints the nginx -t / nginx -s reload advice, not a restart)"
  - "connectomes-deploy:stacks/viking-proxy/compose.backend.yaml (424cc9e: viking-proxy on networks default and backend; backend external, name ${VIKING_BACKEND_NETWORK:?...})"
  - "connectomes-deploy:stack.ps1 (Confirm-BackendNetwork on up, restart, rebuild and model; Invoke-ModelAction; Invoke-Doctor: proxy upstreams probed from this host unless the macvlan overlay is on)"
  - "connectomes-deploy:host/example.host.env (VIKING_BACKEND_NETWORK=viking-backend)"
  - "Sam2Trainer:SegmentationServer/rebuild-and-start.ps1 (9c65f60: network default backend with VIKING_BACKEND_NETWORK; map line segmentation-<prefix>:443; SEGMENTATION_PROXY_MAP_DIR, SEGMENTATION_CERT_NAMES_DIR; the 'Wrote the proxy map ...' message, which since 2e08077 advises nginx -t then nginx -s reload instead of a restart)"
  - "Sam2Trainer:deploy/examples/example.viking-segmentation.run.env"
  - "Viking:Servers/proxy/docker-compose.yml (6e3f42e38: models.d mount, extra_hosts host.docker.internal:host-gateway, VIKING_UPSTREAM_SEGMENTATION default, PROXY_RESOLVER 127.0.0.11)"
  - "Viking:Servers/proxy/templates/stream.conf.template (resolver valid=30s; include /etc/nginx/models.d/*.map)"
  - "Viking:deploy/examples/example.viking-host.env (VIKING_BACKEND_NETWORK)"
  - "Rehearsal 2026-12-07 on the dev box, Docker Desktop: a scratch layout (-Root) with the real Viking and Sam2Trainer registries and VIKING_BACKEND_NETWORK set to a throwaway network; model -DryRun, the model script run on scratch folders, `config` and `doctor -Root` for viking-proxy and viking-segmentation, the merged compose config (the proxy on default and backend, segmentation-v7 on backend only, no published port), the backend and macvlan overlays in either order. Then throwaway nginx:stable-alpine containers on the throwaway network loading the generated map: the routed connection, the model stopped, the proxy taken off the network, with the proxy's log lines. No live stack, proxy, certificate or host was changed; the throwaway containers and network were removed."
---

# Run the proxy and segmentation on one host over the backend network

When `viking-proxy` and `viking-segmentation` run on the same host, put both on one Docker network so the proxy
reaches each model server by its container name and no model publishes a host port.

The proxy then routes `<prefix>.segmentation.<domain>` straight to `segmentation-<prefix>:443` on that network. What
`models.json` turns into, and how each row's `network` chooses its route:
[How models.json becomes compose.generated.yaml and the segmentation servers](../explanation/how-models-json-becomes-compose-generated-yaml-and-the-segmentation-servers.md).
When the proxy runs on another host, use
[Route a segmentation model from a compute host to the web host's proxy](route-a-segmentation-model-from-a-compute-host-to-the-web-hosts-proxy.md)
instead.

Only the model rows of `models.json` use the backend network. The default server (`segmentation.<domain>`) keeps its
published port 40443 (`SEGMENTATION_HTTPS_PORT`, see [Ports and remote access](../reference/ports-and-remote-access.md)), which the proxy reaches as `host.docker.internal:40443` when `VIKING_COMPUTE_HOST` is not
set ([Ports and remote access](../reference/ports-and-remote-access.md)).

The commands run on the host itself, layout root `/srv/docker`.

(backend-before)=

## Before you start

1. **Both stacks on this host.** `NORNIR_DOCKER_HOST_STACKS` in `Run/_host/host.env` names `viking-proxy` and
   `viking-segmentation`.
2. **DNS and certificate.** Each model name resolves to this host's public address and is covered by the
   certificate (`*.segmentation.<domain>` or the name itself); see
   [Route a segmentation model from a compute host to the web host's proxy](route-a-segmentation-model-from-a-compute-host-to-the-web-hosts-proxy.md),
   Before you start.
3. **A quiet time.** The proxy is recreated (every name it routes stops for a few seconds) and every model
   container restarts once ([Plan a maintenance window](plan-a-maintenance-window.md)).
4. **What runs now**, to compare afterwards:

   ```bash
   stack.ps1 viking-segmentation ps
   cat /srv/docker/Run/viking-segmentation/models.json
   ```

   A row with `"network": "published"` stays published after the switch. Delete that field from the row (or set it
   to `backend`) if the row should move too.

(backend-rehearse)=

## 1. Rehearse the settings

Copy `Run/_host`, `Run/viking-proxy` and `Run/viking-segmentation` into a scratch layout, make steps 2 to 4 there,
and run `config` for both stacks with `-Root`:
[Rehearse a stack change on a scratch layout](rehearse-a-stack-change-on-a-scratch-layout.md#rehearse-config).

(backend-settings)=

## 2. Name the network for the host

In `/srv/docker/Run/_host/host.env`:

```text
VIKING_BACKEND_NETWORK=viking-backend
```

It goes in `host.env` because both stacks read it: the proxy's overlay names the network, and the model script makes
rows `backend` by default when it is set. `stack.ps1` creates the network the first time `up`, `restart`, `rebuild`
or `model` runs on either stack.

## 3. Put the proxy on the network

In `/srv/docker/Run/viking-proxy/viking-proxy.run.env`:

```text
STACK_COMPOSE_OVERLAYS=stacks/viking-proxy/compose.backend.yaml
```

If the line already names an overlay (for example `stacks/viking-proxy/compose.macvlan.yaml`), add this one after a
comma; the two work in either order. The overlay is a {term}`compose overlay`: it adds the network to the proxy and
changes nothing else.

## 4. Let the model script write the proxy's files

In `/srv/docker/Run/viking-segmentation/viking-segmentation.run.env`:

```text
SEGMENTATION_PROXY_MAP_DIR=/srv/docker/Data/viking-proxy/models.d
SEGMENTATION_CERT_NAMES_DIR=/srv/docker/Data/viking-certs/names.d
```

Set `SEGMENTATION_CERT_NAMES_DIR` only when `viking-certs` runs on this host. With both set you never copy
`proxy-models.map` or `cert-names.names` by hand.

## 5. Check the merged settings

```bash
stack.ps1 viking-proxy config
stack.ps1 viking-segmentation config
```

The proxy's grey command line now ends in `-f .../stacks/viking-proxy/compose.backend.yaml config --quiet`. Both
exit 0 with no message. A refusal is in [Troubleshooting](#backend-troubleshooting).

## 6. Recreate the proxy on the network

```bash
stack.ps1 viking-proxy up
```

The first run prints `docker network create viking-backend`, then `Recreate` for `viking-proxy`.

## 7. Move the model rows to the network

```bash
stack.ps1 viking-segmentation model
```

With no prefix it regenerates every row and recreates every model container. The list it prints must say `backend`
for each row you meant to move, and it ends with
`Wrote the proxy map to /srv/docker/Data/viking-proxy/models.d. Load it with a reload, not a restart ...`; step 8
loads it.

## 8. Load the new map

```bash
stack.ps1 viking-proxy exec -- nginx -t
stack.ps1 viking-proxy exec -- nginx -s reload
```

`nginx -t` must end with `test is successful` before you reload. The proxy already joined the network in step 6, so
a reload is enough and no name stops
([Reload or restart](route-a-name-through-the-web-hosts-proxy.md#proxy-reload-or-restart)).

(backend-check)=

## Check

1. Every map line points at a container name:

   ```bash
   cat /srv/docker/Data/viking-proxy/models.d/segmentation.map
   ```

   Each line ends in `segmentation-<prefix>:443;`.
2. The proxy and every model container are on the network:

   ```bash
   docker network inspect viking-backend --format '{{range .Containers}}{{.Name}} {{end}}'
   ```

3. No model row publishes a port any more: `stack.ps1 viking-segmentation ps` shows ports only for
   `segmentation-server` (40443, and 40444 on 127.0.0.1).
4. The proxy reaches a model by name, from inside the proxy:

   ```bash
   stack.ps1 viking-proxy exec -- bash -c 'exec 3<>/dev/tcp/segmentation-<prefix>/443 && echo open'
   ```

5. A request for the name reaches the model with a valid certificate:

   ```bash
   stack.ps1 viking-proxy exec -- curl -s -o /dev/null -w '%{http_code} %{errormsg}\n' --resolve <prefix>.segmentation.<domain>:443:127.0.0.1 https://<prefix>.segmentation.<domain>/
   ```

   Any HTTP status means the route works; `000` with a message means it doesn't.
6. In Viking, pick the model's segmentation service and segment a cell you know
   ([Operate the segmentation server](operate-the-segmentation-server.md), Add a model).

`stack.ps1 doctor` checks each upstream from inside the running `viking-proxy`, so it
reaches the model rows by container name. A `[WARN] [viking-proxy] upstream segmentation-<prefix>:443 did not answer within 3 s from <container> ...` line
means the proxy itself can't reach that model: check that both stacks are on `VIKING_BACKEND_NETWORK` (step 4).
With no proxy running it prints `upstream segmentation-<prefix>:443 is a container name; start viking-proxy to probe it`.

The model rows use no host ports from 40445 up; close them in the host firewall if you opened them
([Ports and remote access](../reference/ports-and-remote-access.md)).

(backend-roll-back)=

## Roll back to published ports

1. In the segmentation run env, set where the proxy reaches the host's ports. The proxy on this host reaches the
   host as `host.docker.internal`:

   ```text
   SEGMENTATION_UPSTREAM_HOST=host.docker.internal
   ```

2. Remove `VIKING_BACKEND_NETWORK` from `host.env`, and `compose.backend.yaml` from the proxy's
   `STACK_COMPOSE_OVERLAYS` (comment the line out if it named only that overlay). Remove both together: either one
   alone fails `config`.
3. Run `stack.ps1 viking-proxy config` and `stack.ps1 viking-segmentation config`.
4. `stack.ps1 viking-segmentation model`: every row without `network` is `published` again, and the map lines end in
   `host.docker.internal:<port>;`.
5. `stack.ps1 viking-proxy exec -- nginx -t`, then `stack.ps1 viking-proxy up`. The proxy is recreated off the
   network and loads the new map.
6. Once `docker network inspect viking-backend` lists no container: `docker network rm viking-backend`.

(backend-troubleshooting)=

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `error while interpolating networks.backend.name: required variable VIKING_BACKEND_NETWORK is missing a value: VIKING_BACKEND_NETWORK (the shared Docker network) must be set for this overlay` | The overlay is on, but the key is not in `host.env` (or only in the segmentation run env). | Step 2. |
| `Row '<prefix>': network backend needs VIKING_BACKEND_NETWORK in host.env (the Docker network viking-proxy shares).` | A row says `"network": "backend"` and the host has no network. | Step 2, or remove the field from the row. |
| `Row '<prefix>' is published, but neither SEGMENTATION_UPSTREAM_HOST nor VIKING_COMPUTE_HOST says where viking-proxy reaches this host. ...` | `VIKING_BACKEND_NETWORK` was removed (or never set) and the rows fell back to `published`. | Step 2, or roll back fully (step 1 of the roll back). |
| Proxy log: `segmentation-<prefix> could not be resolved (2: Server failure) while proxying connection` | The model's container is not running, or the proxy is not on the network (overlay missing, or the proxy not recreated). | `stack.ps1 viking-segmentation status`; `docker network inspect viking-backend` (Check, step 2); then step 6. |
| Proxy log: `connect() failed (111: Connection refused) while proxying connection` | The model container was just stopped or is still starting (the proxy keeps a name's address for 30 s). | Wait for `(healthy)` in `stack.ps1 viking-segmentation status`. |
| Map lines still end in `<host>:<port>;` after step 7 | The row has `"network": "published"`, or `VIKING_BACKEND_NETWORK` was not in the merged settings when `model` ran. | Edit the row, check `host.env`, run step 7 again. |
| A new model's name goes to the IIS host (or the default upstream), not the model | The map was written but the proxy still has the old one. | Step 8. |
| `[WARN] [viking-proxy] upstream segmentation-<prefix>:443 did not answer within 3 s from <container> ...` from `stack.ps1 doctor` | The proxy can't reach that model container: not on the backend network, not running, or a wrong name in the row. | Check, step 4; `stack.ps1 viking-segmentation ps`. |
