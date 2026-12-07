---
page-kind: explanation
sources:
  - "Sam2Trainer:SegmentationServer/rebuild-and-start.ps1 (9c65f60: the row fields, validation messages, port from 40445, network default backend/published, the four files it writes, the certificate check, STACK_ACTION_RESULT services/removed/restartStacks, -DryRun)"
  - "Sam2Trainer:SegmentationServer/docker-compose.yml (segmentation-init, segmentation-server published on 40443 and 127.0.0.1:40444, the segmentation-model template with profiles [template])"
  - "Sam2Trainer:deploy/stacks.psd1 (viking-segmentation: ComposeFiles, ModelScript, ModelsExample, Profiles @())"
  - "Sam2Trainer:deploy/examples/example.viking-segmentation.run.env (SEGMENTATION_UPSTREAM_HOST, SEGMENTATION_PROXY_MAP_DIR, SEGMENTATION_CERT_NAMES_DIR)"
  - "connectomes-deploy:stack.ps1 (424cc9e: Invoke-ModelAction, Confirm-BackendNetwork, Write-StaleServiceWarning, Invoke-PwshScript)"
  - "connectomes-deploy:lib/StackLib.ps1 (Get-StackComposeBaseArgs: compose.generated.yaml merged after the overlays; Get-StackEnvironment: STACK_RUN_DIR, STACK_DATA_DIR)"
  - "Viking:Servers/proxy/docker-compose.yml, Servers/proxy/templates/stream.conf.template (6e3f42e38: models.d/*.map included in the SNI map; VIKING_UPSTREAM_SEGMENTATION default)"
  - "Rehearsal 2026-12-07 on the dev box, read-only for every live stack: a scratch layout (-Root) naming the real Viking and Sam2Trainer registries and a throwaway network. `stack.ps1 viking-segmentation model v7 v7/v7.3.pt -DryRun -Root` (it still created the network); rebuild-and-start.ps1 run with STACK_RUN_DIR and STACK_DATA_DIR on the scratch folders (models.json, compose.generated.yaml, the map and names files read back); a hand-added published row without a port; `config` and the merged `docker compose config` of viking-segmentation and viking-proxy. No container was started from the real stacks; the throwaway network was removed."
---

# How models.json becomes compose.generated.yaml and the segmentation servers

What `stack.ps1 viking-segmentation model` reads, what it writes, and how one row of `models.json` turns into a
running model server that the proxy can reach.

Each model server proposes outlines for Viking's Pen Mode and the galleries with its own weights
([Automatic segmentation](automatic-segmentation.md)). Which server answers a request depends only on its host name,
so the chain below decides which weights draw an annotator's outline. The commands are in
[Operate the segmentation server](../how-to/operate-the-segmentation-server.md); how the generated file fits into every
compose command is in
[How stack.ps1 builds a stack's compose command](how-stack-ps1-builds-a-stacks-compose-command.md#compose-cmd-files).

(models-json-overview)=

## From one table to containers and routes

```{mermaid}
flowchart TB
    accTitle: From models.json to running model servers
    accDescr: The model command runs the model script, rebuild-and-start.ps1, which reads models.json and writes three files. stack.ps1 merges the generated compose file, compose.generated.yaml, and starts the model server containers. The proxy map goes to viking-proxy and the names file to viking-certs.
    table["models.json"] --> script["model<br/>script"]
    script --> gen["generated<br/>compose"]
    script --> map["proxy<br/>map"]
    script --> names["cert<br/>names"]
    gen --> up["stack.ps1<br/>up"]
    up --> ctr["model<br/>servers"]
    map --> proxy["viking-<br/>proxy"]
    names --> certs["viking-<br/>certs"]
```

1. `stack.ps1 viking-segmentation model <prefix> <file>` checks that the stack is configured, creates the backend
   network when `VIKING_BACKEND_NETWORK` names one that is missing, and runs the stack's `ModelScript`,
   `SegmentationServer/rebuild-and-start.ps1` in the Sam2Trainer checkout, with the stack's merged settings.
2. The script updates the table and writes three files from **all** of its rows (below).
3. `stack.ps1` builds the compose command again, now with the generated file, and starts the rows the script
   selected.
4. The proxy and the certificate renewer read the other two files, on this host or after you copy them to the host
   that runs them.

(models-json-files)=

## The files

| File | Written by | What it holds | Edit it? |
|---|---|---|---|
| `Run/viking-segmentation/models.json` | `model`, from the arguments | One row per model server. | You may; the change takes effect at the next `model`. |
| `Run/viking-segmentation/compose.generated.yaml` | `model`, from the table | One compose service per row. | Never: the next `model` overwrites it. |
| `Data/viking-segmentation/proxy-models.map` | `model`, from the table | One line per row: `<host name> <upstream>;`. | No. Copy it to `Data/viking-proxy/models.d/segmentation.map` on the proxy's host, or set `SEGMENTATION_PROXY_MAP_DIR` and the script writes it there. |
| `Data/viking-segmentation/cert-names.names` | `model`, from the table | The rows' host names. | No. It goes to `Data/viking-certs/names.d/segmentation.names` the same way, through `SEGMENTATION_CERT_NAMES_DIR`. |
| `SegmentationServer/docker-compose.yml` (Sam2Trainer) | the repository | The default server, `segmentation-server`, and the template every row copies, `segmentation-model`. | No: a change goes through Sam2Trainer. |

The default server is not a row. It serves the bare `segmentation.<domain>` with the weights in `SAM2_CHECKPOINT`
(the run env), publishes host port 40443, and the proxy reaches it through `VIKING_UPSTREAM_SEGMENTATION`. Nothing
in `models.json` changes it.

(models-json-row)=

## What one row becomes

A row as `model v7 v7/v7.3.pt` writes it:

% check: skip sample file content from a rehearsal, not a command
```json
{ "prefix": "v7", "model": "v7/v7.3.pt", "port": 40445 }
```

Optional fields are `hostname`, `network`, `mac`, `ip`, `dhcpHostname`, `identitySegmentationService` and
`cacheMaxMemoryBytes`; every field is listed in
[Segmentation deployment](../reference/viking/server/deployment/segmentation.rst). The generated service for that row
on a host with a backend network, from the rehearsal:

% check: skip sample output from a rehearsal, not a command
```yaml
  segmentation-v7:
    extends:
      file: <Sam2Trainer checkout>/SegmentationServer/docker-compose.yml
      service: segmentation-model
    profiles: !reset []
    depends_on:
      segmentation-init:
        condition: service_completed_successfully
    environment:
      SAM2_CHECKPOINT: /models/v7/v7.3.pt
      SEGMENTATION_MODEL_NAME: "v7"
    volumes:
      - ${SEGMENTATION_CACHE_DIR:-${STACK_DATA_DIR}/cache}/segmentation-v7-inductor:/home/user/.cache/torch_inductor
      - ${SEGMENTATION_CACHE_DIR:-${STACK_DATA_DIR}/cache}/segmentation-v7-embeddings:/var/cache/segmentation-embeddings
    networks:
      - backend
```

Line by line:

- **`extends: segmentation-model`.** The image, GPU, certificate folder, models folder and shared results store come
  from the one template, so every row runs the same image tag
  ([How the segmentation model containers share one image tag but run different builds](how-the-segmentation-model-containers-share-one-image-tag-but-run-different-builds.md)).
- **`profiles: !reset []`.** The template is in the `template` {term}`compose profile`, which is never turned on, so
  it never starts by itself. The reset takes that profile off the row, so the row starts with the stack.
- **`SAM2_CHECKPOINT`.** The row's weights, a path below the models folder (mounted read-only at `/models`).
  `<stem>.model.json` beside it tells the server the model's name and prompt encoding; without it the script warns
  `<file> has no <stem>.model.json beside it; the server will serve it as an unnamed model with the legacy encoding.`
- **`SEGMENTATION_MODEL_NAME`.** The prefix. Finished outlines are cached per model, so two rows never share
  cached outlines.
- **Two cache folders of its own.** A server deletes other checkpoints' folders it finds in its cache, so each row
  needs its own. `segmentation-init`, rewritten in the same file, creates them for every row before the servers
  start.
- **The network part** depends on the row's `network` (next section).

(models-json-network)=

## How the proxy reaches each row

The row's `network` decides two things at once: what the generated service gets, and the upstream in the proxy map.

| `network` | Generated service gets | Proxy map line | Used when |
|---|---|---|---|
| `backend` | `networks: [backend]`, the external Docker network `VIKING_BACKEND_NETWORK`; no ports | `<host name> segmentation-<prefix>:443;` | The default when `VIKING_BACKEND_NETWORK` is set: the proxy runs on this host ([Run the proxy and segmentation on one host over the backend network](../how-to/run-the-proxy-and-segmentation-on-one-host-over-the-backend-network.md)). |
| `published` | `ports: "<port>:443"` and `"127.0.0.1:<port + 100>:80"` (the demo page) | `<host name> <SEGMENTATION_UPSTREAM_HOST>:<port>;` | The default without `VIKING_BACKEND_NETWORK`: the proxy runs on another host ([Route a segmentation model from a compute host to the web host's proxy](../how-to/route-a-segmentation-model-from-a-compute-host-to-the-web-hosts-proxy.md)). |
| `macvlan` | `network_mode: service:segmentation-net-<prefix>`, plus that helper container on the LAN with the row's `mac` and `ip` | `<host name> <ip>:443;` | The row has its own address on the LAN ({term}`macvlan`). |

Two things follow:

- **A row without `network` follows `host.env`.** Adding or removing `VIKING_BACKEND_NETWORK` changes every such row
  from `backend` to `published` or back at the next `model`, and with it every line of the map. The containers and
  the map change together only when you run `model` for every row and then restart the proxy.
- **`port` is kept for every row.** `model` gives a new row the next free port from 40445 even when it is a
  `backend` row; it is used only when the row is `published`. A row you add to `models.json` by hand gets no port:
  as `published` it is written as `"0:443"` and `<host>:0;` (a random host port and a map line that never answers).
  Add rows with `model`, or give a hand-written row a `port`.

(models-json-run)=

## What the model command starts

The script returns the services to start; `stack.ps1` then runs `docker compose ... up -d --remove-orphans` with them.

| Command | Rows the script selects | What compose does |
|---|---|---|
| `model <prefix> <file>` | That row (added or changed) | Creates or recreates its container (`--force-recreate`), even when only the weights file changed in place. |
| `model <prefix>` | That row | Recreates it with the stored weights. |
| `model` | Every row | Recreates every model container: each model stops for its restart. |
| `model -Remove <prefix>` | None | Runs `up` for the whole stack without `--force-recreate`; `--remove-orphans` removes the deleted row's container, and the others say `Running`. |
| `model ... -DryRun` | None | Prints the generated file; writes and starts nothing. It still creates the backend network if it is missing. |

The default server and `segmentation-init` come along with every `up`; compose leaves them `Running` when nothing
in them changed. Other actions (`up`, `restart`, `config`, `logs`) read the generated file as it is: a row you add
to `models.json` by hand runs only after `model`.

After `up`, `stack.ps1` warns when other model containers still run an older build of the image
(`<stack>: <services> still run an older build of their image. ...`). When the script changed the certificate names
in a `names.d` folder on this host and `TLS_MODE` is not `manual`, it also restarts `viking-certs`, so the new name
is requested at once; with `TLS_MODE=manual` the certificate must already cover the name.

(models-json-checks)=

## What the script refuses

The script checks every row, not only the one you name, before it writes anything. Its messages:

| Message | Cause |
|---|---|
| `Prefix '<prefix>' must be a DNS label (letters, digits, '-').` | The prefix becomes the first label of the host name. |
| `'<prefix>' is not in <path>/models.json. Give a weights file: model <prefix> <file.pt>` | A new prefix without weights. |
| `Model '<file>' for '<prefix>' must be a file name or a path relative to <models folder> (for example v5/serve_epoch4.pt).` | An absolute path, `..`, or a drive letter. |
| `Model file not found: <path>` | The weights are not in the models folder (checked for the selected rows only). |
| `Rows '<a>' and '<b>' both use the host name <name>.` / `... both use port <n>.` | Two rows would collide. |
| `Row '<prefix>': network backend needs VIKING_BACKEND_NETWORK in host.env (the Docker network viking-proxy shares).` | A row says `backend` on a host without the network. |
| `Row '<prefix>' is published, but neither SEGMENTATION_UPSTREAM_HOST nor VIKING_COMPUTE_HOST says where viking-proxy reaches this host. ...` | A `published` row with nowhere to point the proxy. Before Sam2Trainer 9c65f60 the line said `localhost` instead. |
| `Row '<prefix>': network macvlan needs 'mac' (the DHCP reservation).` (also `'ip'`, or `SEGMENTATION_LAN_PARENT` and the others in the run env) | A `macvlan` row without its address. |

A certificate that doesn't cover a selected row's name is only a warning
(`The certificate in <folder> does not cover <name>. ...`): the server waits for valid files and Viking's requests to
that name fail until the certificate covers it.
