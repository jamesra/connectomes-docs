---
page-kind: explanation
sources:
  - "Viking-Net4.8:Clients/Viking.UI.WPF/LoginWindow.xaml.cs (FetchSegmentationServicesAsync; preselected last-used endpoint; launch links skip the picker)"
  - "Viking-Net4.8:Clients/Viking.UI.WPF/ViewModels/SegmentationServiceSelectionViewModel.cs (Permissions/AccessibleSegmentationServices; status messages; an unreachable listed server cannot be selected; a URL not in the list becomes the manual entry)"
  - "Viking-Net4.8:Clients/Viking.UI.WPF/Services/SegmentationServerStatusProbe.cs (GetServerStatus over TLS, 2 s deadline)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/SegmentationServiceSession.cs, Clients/Viking/Viking/Program.cs (last-used and recent URLs saved in Viking's settings)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/Commands/Segmentation/SegmentationRpcErrors.cs (which statuses get a sentence; the rest show the status as it is; from 90c399c15 Unavailable gets UnavailableMessage naming the service; f7d84ab5f: a DNS failure gets its own sentence)"
  - "Viking-Net4.8:Clients/Viking.UI.WPF/ViewModels/SegmentationServiceSelectionViewModel.cs (90c399c15: UnlistedEndpointMessage, UnlistedSavedEndpoint not preselected, SavedEndpointNeedsPicker); Viking dev c40e8b43c is the same change"
  - "Viking-Net4.8:Clients/Viking/NGVV/VikingCore.csproj (Grpc.Core 2.38.0)"
  - "Viking:Servers/proxy/templates/stream.conf.template (6e3f42e38: ssl_preread SNI map, models.d/*.map, default VIKING_UPSTREAM_DEFAULT, resolver valid=30s)"
  - "Viking:Servers/proxy/docker-compose.yml (VIKING_UPSTREAM_DEFAULT and VIKING_UPSTREAM_WEBSVC default to the IIS host; VIKING_UPSTREAM_SEGMENTATION to the compute host's 40443)"
  - "Sam2Trainer:SegmentationServer/rebuild-and-start.ps1 (5d44ec8: map line per row network: segmentation-<prefix>:443, <upstream host>:<port>, <ip>:443; a removed row's port never reused)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/identity_client.py (assigned annotation contexts from Identity)"
  - "Rehearsal 2026-12-07 on the dev box, throwaway only: a self-signed CA; two stand-in TLS gRPC servers answering GetServerStatus (one with a *.segmentation.example.org certificate, one with a websvc.example.org/*.example.org certificate as the default upstream); an nginx:stable-alpine container on a throwaway network with a stream block shaped like the proxy's template and a map with a working line, a line to a closed port and a backend container name that does not exist; a .NET client on Grpc.Core 2.38.0 (the library the released Viking uses) calling GetServerStatus for each name, plus a name with no DNS record; curl through the proxy. The containers, network and stand-ins were removed afterwards. No live host was touched."
---

(segmentation-request-path)=

# Where a segmentation request goes

From the moment an annotator picks a segmentation service in Viking to the model server that proposes the outline,
a request passes Identity, DNS, the web host's proxy and one model container. This page follows it hop by hop and
says what fails at each one, and why most of those failures look the same in Viking.

Knowing the path matters for the data: the host name alone decides which weights draw the outline an annotator
accepts, so a request that reaches the wrong container gives a plausible outline from the wrong model, while a
request that reaches no container fails visibly. How the rows of `models.json` become containers and proxy lines is
in [How models.json becomes compose.generated.yaml and the segmentation servers](how-models-json-becomes-compose-generated-yaml-and-the-segmentation-servers.md);
the full list of server messages is in [Segmentation server error messages](../reference/segmentation-server-error-messages.md).

(request-path-diagram)=

## The path

```{mermaid}
flowchart TB
    accTitle: Where a segmentation request goes
    accDescr: Viking gets the list of segmentation services from Identity, looks up the chosen service's name in DNS, and opens TLS to the web host's proxy. The proxy reads the name from the TLS hello and sends the connection to the model container its map names, or to the default upstream when the name is not in the map. The model container reads the volume from the volume services.
    viking["Viking"] -->|"service list"| id["Identity"]
    viking -->|"name lookup"| dns["DNS"]
    viking -->|"TLS with name"| proxy["viking-proxy"]
    proxy -->|"map line"| model["model<br/>container"]
    proxy -.->|"no line"| def["default<br/>upstream"]
    model -->|"tiles, OData"| vol["volume<br/>services"]
```

1. **Identity lists the services.** At sign-in Viking asks Identity's WebApi
   (`Permissions/AccessibleSegmentationServices`) for the Segmentation Services the user may use, each with an
   endpoint such as `https://v7.segmentation.<domain>/`.
2. **Viking probes them.** It calls `GetServerStatus` on each listed endpoint with a 2-second deadline and greys out
   those that don't answer; a greyed service cannot be selected. The chosen address is saved in Viking's settings as
   the last-used service.
3. **DNS** turns the endpoint's name into the proxy's public address.
4. **The proxy routes by name.** `viking-proxy` does not decrypt the connection ({term}`TLS passthrough`). It reads
   the name the client put in the TLS hello (SNI) and looks it up in its map: the fixed service names, then every
   line of `models.d/*.map`, then `default`. A model name with no line goes to the default upstream, which is the IIS
   host unless `VIKING_UPSTREAM_DEFAULT` says otherwise.
5. **The proxy connects to the upstream** the line names: `segmentation-<prefix>:443` on the backend network,
   `<compute host>:<port>` for a published row, or the row's own address for a `macvlan` row. It looks names up
   when a connection arrives and keeps the answer for 30 seconds.
6. **The model server finishes TLS** with its own certificate, which must cover the name, and answers the gRPC call.
   For a location-based request it also asks Identity which annotation contexts it serves and reads the volume's
   VikingXML, OData and tiles itself.

The bare `segmentation.<domain>` follows the same path, with a fixed map entry to the default model on the compute
host's port 40443 instead of a `models.d` line.

(request-path-failures)=

## What fails at each hop

From the rehearsal (see `sources:`). The Viking column is the status a Viking built on Grpc.Core 2.38 (every
released Viking) receives; for these statuses Viking adds no sentence of its own, so the status line reads
`Segment failed: ` followed by it, and the **Seg** chip turns red
([Segmentation server error messages](../reference/segmentation-server-error-messages.md)).

| Hop | What went wrong | Viking receives | Where the difference shows |
|---|---|---|---|
| 1 Identity | The user has no grant, or the list cannot be read | No request is sent. The picker says `No segmentation services available. Use manual entry or recent services.` or `Cannot load segmentation services from server. Use manual entry or recent services.` | The picker. Grants: [Manage users and permissions](../how-to/manage-users-and-permissions.md). |
| 2 Probe | The server did not answer `GetServerStatus` within 2 s | The service is greyed out and cannot be selected | Any later hop; the probe does not say which. |
| 3 DNS | The name has no record | `Status(StatusCode="Unavailable", Detail="DNS resolution failed for service: <name>:443")` | Only here does the detail name the hop. `dig @8.8.8.8 <name>` from outside your network. |
| 4 Proxy map | The name has no line in the loaded map | `Status(StatusCode="Unavailable", Detail="failed to connect to all addresses")` | The proxy log says nothing: the connection went to the default upstream, whose certificate names other hosts. `curl` from inside the proxy (below) says `SSL: no alternative certificate subject name matches target hostname '<name>'`. |
| 5 Upstream | The line names a container that is not on the backend network or not running | The same `failed to connect to all addresses` | Proxy log: `segmentation-<prefix> could not be resolved (2: Server failure) while proxying connection`. |
| 5 Upstream | The line names a host port nothing listens on | The same | Proxy log: `connect() failed (111: Connection refused) while proxying connection`. |
| 6 Model TLS | The model's certificate does not cover the name | The same | `curl` from inside the proxy: `SSL: no alternative certificate subject name matches target hostname '<name>'`. |
| 6 Model | The server answers but cannot do the request | A status with the server's own detail, such as `NotFound` `Annotation context <id> is not assigned to this server.` | [Segmentation server error messages](../reference/segmentation-server-error-messages.md). |

The status may be followed by a long `DebugException` text; its `description` fields repeat the same words.

```{note}
Fixed in the next Viking build (Net4.8 90c399c15 and f7d84ab5f; not yet released or checked in a running Viking):
a name that doesn't resolve reads `the name v7.segmentation.<domain> doesn't resolve; ask the operator to check its DNS
record`, and every other `Unavailable` status reads
`Segment failed: the segmentation service v7.segmentation.<domain> didn't answer; ask the operator to check the proxy route for v7.segmentation.<domain>`
(the port is added when it is not 443). The raw status stays in Viking's segmentation log.
```

The lesson of the table: apart from DNS, every failure between Viking and the model server reaches the annotator as
the same `failed to connect to all addresses`. Ask which name they use (Viking shows it in **Annotation > Select
Segmentation Service…**), then look at the hop from the server side. The checks, in path order, all read-only:

1. `dig @8.8.8.8 <name>` from outside your network: the proxy's address.
2. `stack.ps1 viking-proxy exec -- grep -n '<name>' /etc/nginx/models.d/segmentation.map`: one line.
3. `stack.ps1 viking-proxy logs -Tail 50`: a `could not be resolved` or `Connection refused` line for the attempt.
4. `stack.ps1 viking-proxy exec -- curl -s -o /dev/null -w '%{http_code} %{errormsg}\n' --resolve <name>:443:127.0.0.1 https://<name>/`:
   a certificate error means the default upstream or the wrong certificate answered.
5. `stack.ps1 viking-segmentation status` on the model's host: the container is `Up ... (healthy)`.

The commands and fixes are in
[Route a segmentation model from a compute host to the web host's proxy](../how-to/route-a-segmentation-model-from-a-compute-host-to-the-web-hosts-proxy.md)
and [Run the proxy and segmentation on one host over the backend network](../how-to/run-the-proxy-and-segmentation-on-one-host-over-the-backend-network.md).

(request-path-saved-address)=

## Why a retired name keeps getting requests

Viking chooses the address once, at sign-in, and saves it. Deleting a Segmentation Service in Identity does not
reach a running Viking, and at the next sign-in the saved address is still used:

- In the picker, an address Identity no longer lists is put in the manual-entry box, so **Select** connects to it.
- Opening Viking from a link or a launch code skips the picker and uses the saved address directly.

Until the annotator picks another service, every segment request goes to the retired name: to the default upstream
while the DNS record exists, and to a DNS failure once it is gone. Retiring a model therefore includes telling its
users: [Retire or rename a segmentation model row safely](../how-to/retire-or-rename-a-segmentation-model-row-safely.md).

```{note}
Fixed in the next Viking build (Net4.8 90c399c15, dev c40e8b43c; not yet released or checked in a running Viking):
when Identity lists segmentation services but not the saved address, the picker says
`Your last service, <address>, is not listed by Identity (retired?). Pick another, or type it under "Advanced" to use it anyway.`
and does not preselect it, and a link or launch code opens the picker instead of using it. When there is no list to
compare with (not signed in, or the list failed to load), the saved address is still used as today.
```

(request-path-wrong-model)=

## When the request reaches the wrong model

A request that reaches a model server always gets an answer, so routing mistakes that land on a working server do
not fail. Two ways this happens:

- **A map line copied from another host's table**, pointing a name at another row's port.
- **A setting that names the wrong row's port or address**, such as the gallery converter's
  `GALLERY_SEGMENTATION_TARGET`. Since Sam2Trainer 5d44ec8 a removed row's port is never given to a new row, so a
  stale setting fails instead of reaching newer weights; a port typed wrong still reaches whichever row has it.

The server tells you which model answered: `GetServerStatus` returns the model's name and version, which Viking shows
in the service picker, and the server's start-up line `Serving <model>` names it too
([Operate the segmentation server](../how-to/operate-the-segmentation-server.md), Check the servers). When Viking
uploads the tiles itself it also sends the model id it expects, and a server serving another model refuses with
`This server serves model '<id>' (<version>); the request was built for '<other>'.`; a request by location (the
server reads the volume itself) and a tool that sends no model id get no such check. How to find out which model
answered: [Check which model answered an outline](../how-to/check-which-model-answered-an-outline.md).
