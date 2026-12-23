---
page-kind: explanation
sources:
  - connectomes-deploy:stacks.psd1
  - nornir:nornir-docker/compose.dashboard.yaml
  - nornir:nornir-docker/start-nornir-build.ps1
  - Sam2Trainer:SegmentationServer/docker-compose.yml
  - Viking:Servers/VolumeAnnotationServices/README.md
---

# Containers

The programs and servers of the Connectomes system and how the parts talk (C4 level 2). The people
and outside systems are on [System context](context.md).

Servers run as {term}`stacks <stack>`: one Docker Compose project or launcher script each (plus one IIS deployment),
started with `stack.ps1` from connectomes-deploy.

## Hosts

| Host | Runs |
|---|---|
| Web host | Public proxy, certificates, Identity, documentation |
| Compute host (GPU) | Segmentation servers, `nornir-build`, build dashboard |
| IIS host (Windows Server) | WCF annotation, OData, DataExport, tiles |
| Workstation (Windows) | Viking client, Pyre, VikingAU: any user's computer |
| Database and storage | SQL Server (annotation and Identity databases), {term}`NAS` (volumes) |

## Build a volume

```{mermaid}
flowchart TB
    accTitle: Build a volume
    accDescr: Microscopes send tiles to the NAS. Pyre reads and writes .stos files there, nornir-build reads and writes the volume there and reports progress to the dashboard, and the tile server reads the finished tiles from it.
    bMic["Microscopes"] -->|"tiles"| bNAS[("NAS<br/>volumes")]
    bPyre["Pyre"] <-->|".stos"| bNAS
    bNAS <--> bNB["nornir-build"]
    bNAS -->|"tiles"| bIIS["Tile<br/>server"]
    bNB -->|"progress"| bDash["Dashboard"]
```

Summary: `nornir-build` reads tiles from the NAS and writes the volume back, reporting progress to the
dashboard; Pyre edits section registrations on the NAS; the tile server serves the finished tiles.

## Public entry: one proxy, one name per service

```{mermaid}
flowchart TB
    accTitle: Public entry through a proxy
    accDescr: Clients and browsers connect over HTTPS to a proxy, which routes each connection by host name to the service.
    pU["Clients,<br/>browsers"] -->|"HTTPS"| pP["Proxy"]
    pP --> pDocs["Documentation"]
    pP --> pId["Identity"]
    pP --> pSrv["Annotation, images,<br/>segmentation"]
```

Summary: clients reach each service over HTTPS by its host name.

## Who calls whom

```{mermaid}
flowchart TB
    accTitle: Who calls whom
    accDescr: The client signs in at Identity, then calls the annotation, image and segmentation services. Annotation and Identity store their data in SQL Server.
    cV["Viking client"] -->|"sign in"| cId["Identity"]
    cV --> cAn["Annotation"]
    cV --> cImg["Images"]
    cV --> cSeg["Segmentation"]
    cAn --> cSQL["SQL Server"]
    cId --> cSQL
```

Summary: the client signs in at Identity and sends its token with calls to the services. Annotation and Identity
keep their data in SQL Server.

## Every container

| Component | Technology | Component docs |
|---|---|---|
| `nornir-build` ({term}`build appliance`) | Python, Docker | [Nornir packages](https://github.com/jamesra/nornir/blob/dev/docs/architecture.rst), [Build a volume](../../how-to/build-a-volume.md) |
| Build dashboard | Python web UI, MQTT | [Nornir packages](https://github.com/jamesra/nornir/blob/dev/docs/architecture.rst) |
| Pyre (stos editor) | Python desktop app | [Correct a registration in Pyre](../../how-to/correct-a-registration-in-pyre.md) |
| Identity | ASP.NET Core, Duende IdentityServer, OIDC | [Viking servers](https://github.com/jamesra/Viking/blob/dev/Documentation/source/server/architecture.rst) |
| Annotation, OData, DataExport and tiles | WCF, OData, ASP.NET Core, static files | [Viking servers](https://github.com/jamesra/Viking/blob/dev/Documentation/source/server/architecture.rst) |
| Segmentation server (SAM2) | Python, PyTorch, gRPC | [How automatic segmentation works](../automatic-segmentation.md) |
| SAM2 trainer and galleries | Python, PyTorch | [Train a segmentation model](../../how-to/train-a-segmentation-model.md) |
| Viking client | .NET Framework 4.8 | [Viking usage](https://github.com/jamesra/Viking/blob/Net4.8/Documentation/source/Client/useage.rst) |
| VikingAU (command line) | .NET | [VikingAU commands and options](../../reference/vikingau-commands-and-options.md) |

## Related pages

- [System context](context.md)
- [From tissue to circuit](../tissue-to-circuit.md)
