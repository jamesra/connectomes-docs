---
page-kind: how-to
sources:
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/server.py (5d44ec8: GetServerStatus fields and message; _model_id_ok: MODEL_MISMATCH texts, the once-only warning for a request without model_id; _model_id_required reads SEGMENTATION_REQUIRE_MODEL_ID 1/0, else the manifest; the check runs in SegmentTilesStream's start only; SegmentTiles/SegmentLocation log lines)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/model_manifest.py (ModelInfo fields; describe(): the 'Serving model ...' start-up line; without a manifest model_id stays 'unknown', version is the file stem, display name SEGMENTATION_MODEL_NAME)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/location_source.py (location requests write the server's own model_id, so they always pass the check)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/result_store.py (<volume>.sqlite per volume; segmentation table keyed by location_key, location_lm, model_version, server_version; created_ticks in .NET ticks, UTC; manual_trace rows)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/healthcheck.py (GetServerStatus over TLS with ssl_target_name_override and the system roots)"
  - "Sam2Trainer:SegmentationServer/docker-compose.yml, SegmentationServer/rebuild-and-start.ps1 (5d44ec8: SEGMENTATION_MODEL_NAME is the row's prefix or 'default'; SEGMENTATION_REQUIRE_MODEL_ID is not passed into any container)"
  - "Sam2Trainer:gRPC_Protos/Segmentation/SAM2/segmentation.proto via segmentation_pb2.py (ModelInfo; SegmentTilesRequest.model_id; LocationStart has no model_id)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationViewportSession.cs (ModelIdToAdopt ignores 'unknown'; ResetServerModel after FailedPrecondition; the GetServerStatus diagnostic line)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationViewportSession.Location.cs, SegmentationViewportSession.Tiles.cs (location path when the server reads the context; model_id sent on the tile path; diagnostic lines)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationRpcErrors.cs (the model-mismatch sentence)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationDiag.cs (%TEMP%\\viking-seg-diag.log)"
  - "Viking-Net4.8:Clients/Viking.UI.WPF/Models/SegmentationServiceInfo.cs, Clients/Viking.UI.WPF/Controls/SegmentationServiceSelectionControl.xaml (the picker's Model column and tooltip). The same files on Viking dev at f193933af match."
  - "Rehearsal 2026-12-07 on the dev box, throwaway only: two stand-in TLS gRPC servers answering GetServerStatus with a ModelInfo, run from the local viking-segmentation-server image without a GPU, behind an nginx:stable-alpine SNI proxy on a throwaway network, with a throwaway CA; the status command on this page run through the proxy and against localhost; a name with no map line. The result-store query run read-only against a store created by result_store.py inside the image. Containers and network removed afterwards; no live host touched."
---

(check-which-model)=

# Check which model answered an outline

Find out which segmentation model a host name reaches now, which model a server has loaded, and which model proposed
the outline for one annotation.

The outline an annotator accepts in Pen Mode becomes an annotation, and the annotation does not record the model
that drew it. Two servers can answer the same request and both give plausible outlines, so a routing mistake or a
silent weights swap shows up only as outlines of a different quality. When you compare models, review a batch of
annotations, or chase a complaint that "the outlines got worse", first establish which model answered. How a request
reaches a model: [Where a segmentation request goes](../explanation/where-a-segmentation-request-goes.md).

Every command runs on the host that runs `viking-segmentation`; add `-Target compute` from the dev box. Commands are
read-only.

(which-model-identity)=

## What names a model

Each server reports its model in `GetServerStatus`, from the `<stem>.model.json` manifest beside the weights
([Train a segmentation model](train-a-segmentation-model.md), step 7):

| Field | Example | Without a manifest |
|---|---|---|
| `model_id` | `v7` | `unknown` |
| `model_version` | `v7.3` (model 7 after trainer epoch 3) | the weights file's stem |
| `display_name` | from the manifest | the row's prefix (`SEGMENTATION_MODEL_NAME`), or `default` for the bare `segmentation.<domain>` |
| `prompt_encoding` | `edge-confidence-v7` | `legacy-flat-v1` |
| `training_data_set` | `v3` | `unknown` |

Two rows serving the same weights report the same model. To tell their containers apart, compare `up` (seconds since
the server started) or read the containers' logs.

(which-model-now)=

## Ask a name which model it serves now

Run the status call inside any segmentation container; it has the gRPC client. The first argument is the host name,
the second where to connect:

- `viking-proxy:443` from a `backend` row: the path Viking takes, through the proxy.
- `192.0.2.10:443` (the proxy's address) from a `published` or `macvlan` row: the same path.
- `localhost:443`: this container itself, bypassing the proxy.
- Left out: the name as DNS resolves it inside the container.

```bash
stack.ps1 viking-segmentation exec -Service segmentation-v7 -- python3 -c 'import sys,grpc; from segmentation_grpc import SegmentationServiceStub as S, ServerStatusRequest as R; n=sys.argv[1]; t=sys.argv[2] if len(sys.argv)>2 else n+":443"; c=grpc.secure_channel(t, grpc.ssl_channel_credentials(), options=[("grpc.ssl_target_name_override", n)]); s=S(c).GetServerStatus(R(), timeout=5); m=s.model; print(n, "via", t, "| model", m.model_id, m.model_version, "|", m.display_name, "| encoding", m.prompt_encoding, "| data", m.training_data_set, "| server", s.version, "| up", int(s.uptime_seconds), "s")' v7.segmentation.<domain> viking-proxy:443
```

The rehearsal printed (a stand-in server whose display name was `v7b`):

% check: skip sample output from a rehearsal with stand-in servers
```text
v7.segmentation.example.org via servers56-proxy:443 | model v7 v7.3 | v7b | encoding edge-confidence-v7 | data v3 | server standin | up 0 s
v7.segmentation.example.org via localhost:443 | model v7 v7.3 | v7b | encoding edge-confidence-v7 | data v3 | server standin | up 1 s
```

Run it once through the proxy and once against `localhost` in the container you expect. The same model with a
similar `up` means the proxy routes the name there. A different model or `up` means the name goes elsewhere: read the
map line ([Where a segmentation request goes](../explanation/where-a-segmentation-request-goes.md#request-path-failures)).
`server` is the server's package version, which can differ between rows
([How the segmentation model containers share one image tag but run different builds](../explanation/how-the-segmentation-model-containers-share-one-image-tag-but-run-different-builds.md)).

(which-model-loaded)=

## Read the model a server loaded

Each server logs one line when it loads its weights:

```bash
stack.ps1 viking-segmentation logs -Service segmentation-v7 -Tail 2000
```

Look for `Serving model v7 (v7.3); encoding edge-confidence-v7; training data v3 [<fingerprint>]; manifest from <file>`.
`model unknown (...)` and `manifest from none` mean the weights have no manifest, which also turns off the model check
below. Weights load only at start, so a file replaced in place keeps the old model until `model <prefix>` recreates
the container ([Operate the segmentation server](operate-the-segmentation-server.md), Swap or retire a model).

(which-model-viking)=

## See what Viking was told

- **The picker.** Under **Annotation > Select Segmentation Service…** the Model column shows the version and training
  set each listed server reports, such as `v7.3 · set v3`; its tooltip reads `Model v7.3 (id v7)`, the training set
  and the manifest's description. `unknown model` means the server reports nothing.
- **The annotator's diagnostic log**, `%TEMP%\viking-seg-diag.log` on their computer. Viking writes one line each time
  it asks a server for its status, and one per outline:

  % check: skip lines from Viking's diagnostic log, not a command
  ```text
  GetServerStatus: model=v7 version=v7.3 encoding=edge-confidence-v7 data=v3 contract={...}
  SegmentLocation location=<id> req=<n> cache=hit traced=no islands=1->1 rpc=212ms resample=3ms
  ```

  The `GetServerStatus` line before an outline's line names the model that answered it. Ask the annotator for the file
  and the time; it holds no passwords.

(which-model-one-outline)=

## Find the model behind one annotation

The annotation stores no model, so work back from its location id (shown in Viking, or from OData) and the time it
was drawn:

1. **The annotator's diagnostic log**, as above: search for `location=<id>`.
2. **The servers' logs.** Each model container logs the locations it segments, for example
   `SegmentLocation locations=<id> section=<n> tileset=<name> readable=True provides_images=False cache=...`. The
   container whose log has the id at that time answered. Logs are kept only as long as Docker keeps them
   ([Read a container's logs and find why it restarted](read-a-containers-logs-and-find-why-it-restarted.md)).
3. **The result store.** Every finished outline is kept per volume, keyed by location and model version. In any
   model container (they share the store), with the volume's name and the location id:

   ```bash
   stack.ps1 viking-segmentation exec -Service segmentation-v7 -- python3 -c 'import sqlite3,sys; c=sqlite3.connect("file:"+sys.argv[1]+"?mode=ro", uri=True); [print(*r) for r in c.execute("SELECT model_version, server_version, location_lm, created_ticks, manual_trace FROM segmentation WHERE location_key=? ORDER BY created_ticks", (sys.argv[2],))]' /var/cache/segmentation-results/RC1.sqlite 6735
   ```

   Each line is one model's outline for that location: the model version, the results version, the location's
   LastModified it was drawn for, and when it was made (both in .NET ticks, UTC). `manual_trace` `1` is a trace
   someone drew in the gallery, not a model. Rows are evicted under the store's caps, so an old outline may be gone.
   Open the file read-only as above; never delete or edit it
   ([Operate the segmentation server](operate-the-segmentation-server.md), Caches).

A store row says a model proposed an outline for the location, not that the annotator accepted it. Together with
the diagnostic log or the server log at the time of the edit, it is good evidence; on its own it is a hint.

(which-model-require)=

## Make a server refuse requests built for another model

A server whose manifest names a `model_id` compares it with the `model_id` a tile request carries:

- A request built for another model is refused with `FAILED_PRECONDITION`
  `MODEL_MISMATCH This server serves model 'v7' (v7.3); the request was built for 'v6'.` Viking shows
  `the segmentation server is serving a different model than this request was built for; try again (...)`, asks the
  server for its status again, and the next try uses the new id.
- A request with no `model_id` is accepted, and the server logs once
  `A request did not name its model_id; this server serves v7. Accepted, since it is not required.`
- With `"requires_model_id": true` in the manifest's `client_contract`, a request with no `model_id` is refused:
  `MODEL_MISMATCH This server serves model 'v7' and requires model_id on every request.`

What the check covers and what it doesn't:

- It protects against a prompt built for the wrong encoding while weights are swapped. It does **not** catch a name
  routed to the wrong row: Viking learns the id from the same server it then asks.
- It runs on tile requests only. When the server reads the volume itself (its Segmentation Service in Identity has the
  annotation context assigned), Viking sends location requests, which carry no model id.
- A server without a manifest (`model_id` `unknown`) accepts every request.

The server also reads `SEGMENTATION_REQUIRE_MODEL_ID` (`1` or `0`, overriding the manifest), but at Sam2Trainer
5d44ec8 neither `docker-compose.yml` nor the generated rows pass it into the containers, so setting it in the run env
changes nothing. Use the manifest field.

(which-model-troubleshooting)=

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| The status call ends in `CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate` | The certificate is not from a public authority (a self-signed test certificate). | Use the server's health check instead ([Operate the segmentation server](operate-the-segmentation-server.md), Check the servers). |
| The status call ends in `Handshake read failed (Socket closed)` or `Connection reset by peer` through the proxy | The name has no line in the proxy's map; the proxy sent it to its default upstream. | Read the map line ([Where a segmentation request goes](../explanation/where-a-segmentation-request-goes.md#request-path-failures)). |
| `model unknown` in the status or `manifest from none` in the log | No `<stem>.model.json` beside the weights. | Copy the manifest next to the weights and run `stack.ps1 viking-segmentation model v7`. |
| Through the proxy and on `localhost` the model is the same but `up` differs | Two rows serve the same weights and the proxy routes the name to the other one. | Read the map line for the name; see [Move a segmentation model between networks without a gap](move-a-segmentation-model-between-networks-without-a-gap.md) if a move is half done. |
| The result-store query prints `unable to open database file` | Wrong volume file name. | `stack.ps1 viking-segmentation exec -Service segmentation-v7 -- ls /var/cache/segmentation-results`. |
| Viking shows `the segmentation server is serving a different model than this request was built for; try again` once | The row's weights changed while Viking was connected. | Try again; Viking has already asked the server for its new model. |
