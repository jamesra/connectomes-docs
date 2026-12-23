---
page-kind: reference
sources:
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/viking_volume.py (tileset_for: default tileset, else first by name with full-resolution tiles, 82f23c6)
  - viking-net48:Clients/Viking/WebAnnotation/SegmentationServiceHealth.cs at 1a5191e21
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/server.py (context.abort calls, RequestLimits, tile_answer_timeout_seconds)
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/location_source.py (LocationError)
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/mask_utils.py (NoMatchingMask)
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/image_cache.py (CacheFullError)
  - "Sam2Trainer:SegmentationServer/docker-compose.yml (x-segmentation-env passes the SEGMENTATION_MAX_*, SEGMENTATION_TILE_ANSWER_TIMEOUT_SECONDS and SEGMENTATION_ODATA_TEMPLATE variables through from the run env at d5c6a2c; SEGMENTATION_RESULTS_DIR is fixed)"
  - Viking-Net4.8:Clients/Viking/WebAnnotation/SegmentationServiceHealth.cs (IsServiceFailure)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationRpcErrors.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationUserFeedback.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationViewportSession.cs (RecordSegmentFailure)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationViewportSession.Tiles.cs (SegmentStreamIdleSeconds)
  - Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationDiag.cs
  - Viking-Net4.8:Clients/Viking/WebAnnotation/SegmentationServiceHealth.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/ServiceErrorTracker.cs
---

# Segmentation server error messages

Every error the segmentation server returns to a request, what Viking shows for it, and what the operator does. Start-up
errors (certificate, GPU, model manifest) are in [Operate the segmentation server](https://github.com/jamesra/Sam2SegmentationTrainer/blob/master/guides/how-to/operate-the-segmentation-server.md), **Troubleshooting**;
messages Viking shows before it reaches a server are in [Viking error messages](viking-error-messages.md), **Segmentation**.

## Where the message appears

| Where | What it holds |
|---|---|
| Viking's status line | `Segment failed: <reason>`. For a timeout, a limit or a model mismatch, `<reason>` is a sentence followed by the server's detail in brackets; for another `FailedPrecondition` it is a sentence followed by `: <detail>`; for `Unavailable` it names the service and drops the detail (table below); for any other status it is `Status(StatusCode="<code>", Detail="<detail>")`. |
| Viking's **Seg** status-bar chip | `Seg Error`, red, when the server failed (not for `FailedPrecondition`, `NotFound` or a cancelled call). The status text shows `Segmentation service error: <reason>. Click Seg in the status bar to change or clear the service.` once for each new reason. Its tooltip: `The segmentation service is not working: <reason>` and `Viking tries again with the next request.` |
| `%TEMP%\viking-seg-diag.log` on the annotator's computer | `<method> req=<id> <code>: <detail>` for each failure in the table below, `<method> req=<id> NO_MATCHING_MASK ...` for an empty prompt, and `<method> error: RpcException: ...` for any other status ([Viking's local files](vikings-local-files.md)). |
| Server log (`stack.ps1 viking-segmentation logs -Target compute`) | Lines starting `SegmentTiles req=<id>`, `Request refused: ...`, `NO_MATCHING_MASK: ...`, `SegmentLocation context=<id> refused: ...`. The `req=<id>` matches the client log. |

To find the server line behind a user's report, ask the person who runs your server; save the log
before any restart.

## Viking's wrapping, by status

| Status | Viking shows `Segment failed: ...` | Counts as a server failure (**Seg Error**)? |
|---|---|---|
| `DeadlineExceeded` | `the segmentation request timed out; try again (<detail>)` | Yes |
| `ResourceExhausted` | `the segmentation server is busy or the request was over a limit; try again in a moment (<detail>)` | Yes |
| `FailedPrecondition`, detail starts `NO_MATCHING_MASK` | `NO_MATCHING_MASK <detail>` | No |
| `FailedPrecondition`, detail starts `MODEL_MISMATCH` | `the segmentation server is serving a different model than this request was built for; try again (<detail>)`; Viking also forgets the server's model and asks again | No |
| `FailedPrecondition`, any other detail | `the segmentation server cannot do this request: <detail>`; Viking also forgets the server's model and asks again | No |
| `Unavailable`, detail says the name does not resolve (`DNS resolution failed`, `No such host is known`, `Name or service not known`) | `the name <host> doesn't resolve; ask the operator to check its DNS record` | Yes |
| `Unavailable`, any other detail | `the segmentation service <name> didn't answer; ask the operator to check the proxy route for <name>` (the server's detail is only in the client log) | Yes |
| Anything else | `Status(StatusCode="<code>", Detail="<detail>")` | Yes, except `NotFound` and `Cancelled` |

## The prompt found nothing

| Detail | Cause | Fix |
|---|---|---|
| `NO_MATCHING_MASK SAM2 returned no candidate masks.` | The model gave no mask for the prompt. | Nothing on the server. The annotator clicks inside the cell body, or draws with the pen. |
| `NO_MATCHING_MASK None of the <n> candidate mask(s) covers any of the <m> foreground point(s).` | Every proposed mask missed the click. | The same. Repeated on clear cells across a volume: check that the right model serves it (`Serving ...` start-up line). |
| `NO_MATCHING_MASK None of the <n> candidate mask(s) has a pixel inside the starting rectangle (...).` | No mask touches the starting box. | The same. |

## Timeouts (`DeadlineExceeded`)

| Detail | Cause | Fix |
|---|---|---|
| `No upload or TilesAnswer within <s>s of TilesNeeded.` | The server asked Viking for tiles and got none within `SEGMENTATION_TILE_ANSWER_TIMEOUT_SECONDS` (default 60). Usually a slow or broken tile download on the annotator's side. | Check that the annotator's tiles load. Many users at once: check the tile server. To allow more time, set `SEGMENTATION_TILE_ANSWER_TIMEOUT_SECONDS` in the run env ([Settings in the run env](https://github.com/jamesra/Sam2SegmentationTrainer/blob/master/guides/how-to/operate-the-segmentation-server.md#settings-in-the-run-env)). |
| `Only <k> of <n> announced mask tiles arrived within <s>s.` | An edited mask was sent too slowly. | The same. |
| `no tile request, tile or result for 5 minutes` or `no progress or result for 5 minutes` | Viking's own idle limit: the server went quiet. | Check the server's health and GPU ([Operate the segmentation server](https://github.com/jamesra/Sam2SegmentationTrainer/blob/master/guides/how-to/operate-the-segmentation-server.md), **Check the servers**). |

## Over a limit (`ResourceExhausted`)

The message names the environment variable the server reads the limit from. Each can be raised in the run env of the segmentation stack
([Settings in the run env](https://github.com/jamesra/Sam2SegmentationTrainer/blob/master/guides/how-to/operate-the-segmentation-server.md#settings-in-the-run-env)); the defaults below apply while a key is empty. A refusal is also logged as `Request refused: <what>=<n> is over the limit of <limit>`.

| Detail | Default | What to do |
|---|---|---|
| `Request has <n> concurrent tile streams; the server accepts at most <m> (SEGMENTATION_MAX_CONCURRENT_STREAMS).` | 32 | Many annotators at once. Wait and retry; requests run one at a time per model. |
| `Request has <n> tiles; the server accepts at most <m> (SEGMENTATION_MAX_TILES).` | 64 | The prompt covers too much image. Zoom in or prompt a smaller area. |
| `Request has <n> tiles under the foreground prompt; the server accepts at most <m> (SEGMENTATION_MAX_MASK_TILES).` and `Request has <n> mask tiles; ...` | 256 | A very large cell or mask. Viking warns before sending (`The edited mask spans {n} tiles...`). Split the cell into parts. |
| `Request has <n> foreground points` / `background points` / `... shapes; ... (SEGMENTATION_MAX_POINTS)` or `(SEGMENTATION_MAX_SHAPES)` | 512 each | A prompt with unusually many clicks or neighbouring outlines. |
| `A MaskTiles message lists <n> tiles; the server accepts at most <m> (SEGMENTATION_MAX_ANSWER_TILES).` | 4096 | A client bug; report it. |
| `Image cache is full: Cannot cache <n> bytes: ...` | 8 GiB host cap (`--cache-max-memory-bytes`) | Every cached tile is in use by running requests. Passes when they finish; repeated: raise `cacheMaxMemoryBytes` for that model if the host has the memory ([Capacity of the services](capacity-of-the-services.md)). |
| A prompt the provider called too large (`SegmentLocation`) | — | The location has too many neighbours in reach. Report the location id. |

## Server cannot answer for this volume (`FailedPrecondition`, `NotFound`, `Unavailable`)

These come from `SegmentLocation` (the gallery and location-based requests), which reads annotations itself.

| Status: detail | Cause | Fix |
|---|---|---|
| `NotFound`: `Annotation context <id> is not assigned to this server.` | The volume's annotated volume is not assigned to this Segmentation Service in Identity. The server refreshes the list every 10 minutes, or within a minute when a request names a new context. | Identity management site: the service's **Edit**, **Assigned annotated volumes** ([Operate the segmentation server](https://github.com/jamesra/Sam2SegmentationTrainer/blob/master/guides/how-to/operate-the-segmentation-server.md), **Add a model**, step 5). |
| `FailedPrecondition`: `The VikingXML of <volume> cannot be read.` | The server cannot fetch the volume's VikingXML. | Open the VikingXML URL from the compute host; check the IIS host and the proxy. |
| `FailedPrecondition`: `No OData root for <volume>: set SEGMENTATION_ODATA_TEMPLATE.` | The volume's VikingXML names no annotation service to derive the OData address from, and the server has no `SEGMENTATION_ODATA_TEMPLATE`. | Fix the VikingXML's `VolumeToEndpoint`. Or set `SEGMENTATION_ODATA_TEMPLATE` in the run env ([Settings in the run env](https://github.com/jamesra/Sam2SegmentationTrainer/blob/master/guides/how-to/operate-the-segmentation-server.md#settings-in-the-run-env)). |
| `NotFound`: `<volume> has no location <ids>.` | The location was deleted or the id is wrong. | Nothing on the server. |
| `FailedPrecondition`: `Section <z> of <volume> has no tileset.` or `... has no tileset '<name>'; it has [...]` | The section has no tiles in the VikingXML, or the client named a tileset the section lacks. | Check the section in the VikingXML ([Repair a volume's VolumeData XML](../how-to/repair-a-volumes-volumedata-xml.md)). |
| `FailedPrecondition`: `Section <z> of <volume> is not readable here and the client does not provide images.` | The server cannot read full-resolution tiles for that section. For a location request it reads the volume's default tileset; a volume with none uses the section's first tileset (by name) that has full-resolution tiles, so a coarse overlay tileset (for example one on a CMP section) is not chosen. | Check the tile path from the compute host. |
| `NotFound`: `<method>: annotated volume <id> has no volume this server reads.` | As the first row, for stored traces. | As the first row. |
| `FailedPrecondition`: `<method>: this server has no result cache (SEGMENTATION_RESULTS_DIR is unset).` | Results store not configured. | The stack's compose file always sets `SEGMENTATION_RESULTS_DIR`, so this comes only from a server started outside `stack.ps1`; set the variable there. |
| `Unimplemented`: `This server has no prompt provider for SegmentLocation.` | The model serves tile requests only. | Point the gallery at a server with a prompt provider. |

## Model mismatch (`FailedPrecondition`)

Viking recognizes these by the `MODEL_MISMATCH` prefix of the detail.

| Detail | Cause | Fix |
|---|---|---|
| `MODEL_MISMATCH This server serves model '<id>' (<version>); the request was built for '<other>'.` | The prefix now serves different weights than the client last saw, often right after a swap. Viking forgets the old model and the next request works. | Nothing if it stops after one retry. If it repeats, the Segmentation Service in Identity points at the wrong prefix. |
| `MODEL_MISMATCH This server serves model '<id>' and requires model_id on every request.` | An old client that does not send the model id. The model's manifest (`client_contract.requires_model_id`) makes it required. | Update the client. |

## Server faults

| Status: detail | Server log | Fix |
|---|---|---|
| `Unavailable`: `CUDA context lost after a GPU reset or host sleep; segmentation server is restarting.` | `CUDA context lost (...); exiting so Docker can restart the process` | Docker restarts it. Repeated: [Operate the segmentation server](https://github.com/jamesra/Sam2SegmentationTrainer/blob/master/guides/how-to/operate-the-segmentation-server.md), **Troubleshooting**. |
| `Unavailable` with a connection error in the detail (Viking: `didn't answer`) | — | The server or proxy is down: `stack.ps1 viking-segmentation status -Target compute`, then [Troubleshoot the server hosts](https://github.com/jamesra/connectomes-deploy/blob/main/guides/how-to/troubleshoot-server-hosts.md), **Proxied names**. |
| `Internal`: `Error processing segmentation request.` | `Tile segmentation failed` with a traceback | Save the log and report the traceback to the Sam2Trainer owner. |
| `Internal`: `Error uploading tile.` | `Error uploading tile` with a traceback | The same. |
| `Internal`: `Could not store the manual traces.`, `Could not forget the locations.`, `Could not create the job.` | A traceback from the results store | Check disk space under `Data/viking-segmentation/cache/segmentation-results` ([Free disk space on a host](https://github.com/jamesra/connectomes-deploy/blob/main/guides/how-to/free-disk-space-on-a-host.md)). |
| Viking: `Segment failed: The segmentation stream ended without a result.` | Often `SegmentTiles req=<id> abandoned: ...` | The stream closed early, for example on a restart. Retry. |

## Requests a current Viking never sends

`InvalidArgument` details such as `<method> requires non-empty image_data.`, `Could not decode image_data as an
image.`, `<method> requires a 1024x1024 image, got <w>x<h>.`, `<method> requires a grid in a MOSAIC or VOLUME space.`,
`SegmentTiles requires a foreground click, a foreground shape or a FOREGROUND mask tile.` and `A prompt is a seed or
an outline to correct, not both: ...` mean a client bug or an out-of-date client. Note the annotator's Viking version (in the
Viking window title) and report it.
