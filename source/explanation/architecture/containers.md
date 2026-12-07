---
page-kind: explanation
sources:
  - connectomes-deploy:stacks.psd1
  - connectomes-deploy:release/Update-ImageLock.ps1
  - connectomes-deploy:Initialize-DockerHost.ps1
  - Viking:Servers/certbot/docker-compose.yml
  - Viking:deploy/stacks.psd1
  - Viking:Servers/proxy/docker-compose.yml
  - Viking:Servers/proxy/nginx.conf
  - Viking:Servers/proxy/templates/stream.conf.template
  - Viking:Documentation/source/deployment/tls.rst
  - Viking:Documentation/source/deployment/
  - Viking:.cursor/rules/deploy-hosts.mdc
  - nornir:nornir-docker/compose.dashboard.yaml
  - nornir:nornir-docker/start-nornir-build.ps1
  - Sam2Trainer:deploy/stacks.psd1
  - Sam2Trainer:SegmentationServer/docker-compose.yml
  - Sam2Trainer:docker/compose.cursor-dev.yaml
  - Sam2Trainer:SegmentationServer/segmentation_server/
  - Viking:Servers/GrpcSectionCorrectionService/docker-compose.yml
  - Viking:Servers/GrpcAnnotationService/docker-compose.yml
  - Viking:deploy/Deploy-VikingIis.ps1
  - Viking:Servers/DataExport/DataExport.csproj
  - Viking:Servers/DataExport/appsettings.json
  - Viking:Servers/DataExport/Controllers/MorphologyController.cs (TryLoadServiceResidualFieldAsync)
  - Viking:Servers/VolumeAnnotationServices/README.md
---

# Containers

Every program and server of the Connectomes system, where it runs and how the parts talk (C4 level 2). The people
and outside systems are on [System context](context.md).

Servers run as *stacks*: one Docker Compose project or launcher script each (plus one IIS deployment), started with `stack.ps1` from
connectomes-deploy. Port numbers behind the proxy are in
[Ports and remote access](../../reference/ports-and-remote-access.md).

## Hosts

| Host | Runs |
|---|---|
| Web host (Ubuntu) | viking-proxy, viking-certs, Identity, gRPC annotation, corrections, viking-docs |
| Compute host (Ubuntu, GPU) | Segmentation servers, `nornir-build`, build dashboard and MQTT broker, viking-certs (manual mode: receives the web host's certificate) |
| IIS host (Windows Server) | Legacy services: WCF annotation, OData, DataExport, tiles |
| [Dev box](../../reference/host-layout.md#dev-box) (Windows) | Deploys every stack. Runs the SAM2 trainer, the galleries, and the build dashboard and MQTT broker. Until the Pitt hosts take over, it also serves the production Identity, gRPC annotation (RC1 and RC2), section correction and segmentation servers from legacy deploys, behind its own proxy. |
| Workstation (Windows) | Viking client, Pyre, VikingAU: any user's computer |
| External | SQL Server (annotation and Identity databases), lab NAS (volumes) |

## Build a volume

```{mermaid}
flowchart TB
    accTitle: Build a volume
    accDescr: Microscopes send tiles to the lab NAS. Pyre reads and writes .stos files there, nornir-build reads and writes the volume there over SMB and reports progress over MQTT to the broker and dashboard, and the IIS tile server reads the finished tiles from it.
    bMic["Microscopes"] -->|"tiles"| bNAS[("Lab NAS<br/>volumes")]
    bPyre["Pyre"] <-->|".stos"| bNAS
    bNAS <-->|"SMB"| bNB["nornir-build"]
    bNAS -->|"tiles"| bIIS["IIS tile<br/>server"]
    bNB -->|"MQTT"| bDash["Broker and<br/>dashboard"]
```

Summary: `nornir-build` reads tiles from the NAS and writes the volume back, reporting progress over MQTT to the
dashboard; Pyre edits section registrations on the NAS; IIS serves the finished tiles.

## Public entry: one proxy, one name per service

```{mermaid}
flowchart TB
    accTitle: Public entry through one proxy
    accDescr: Clients and browsers connect on HTTPS port 443 to Pitt DNS and the load balancer, which pass them to viking-proxy. The proxy routes each connection by name to the web host, the compute host or the IIS host.
    pU["Clients,<br/>browsers"] -->|"HTTPS 443"| pLB["Pitt DNS,<br/>load balancer"]
    pLB --> pP["viking-proxy<br/>routes by name"]
    pP --> pWeb["Web<br/>host"]
    pP --> pComp["Compute<br/>host"]
    pP --> pIis["IIS<br/>host"]
```

Summary: every client connects on port 443 to viking-proxy, which passes each connection to the service named in its
TLS host name: Identity, annotation, corrections and these docs on the web host, segmentation on the compute host,
and WCF, OData, export and tiles on the IIS host.

The proxy passes TLS through unchanged (SNI routing), so each service presents the shared certificate itself. Two
names are the exception: the proxy terminates TLS for Identity (to route `/manage/` and `/webapi/` by path) and for
its built-in landing page. Port 80 serves only certificate challenges and redirects to HTTPS. The galleries' names
are routed too (see the table). The proxy logs one line per 443 connection (client, requested name, upstream,
status), so a passed-through connection still leaves a trace.

Today (checked 2026-12-06): Pitt's load balancer passes TLS through to the proxy, and one wildcard certificate covers
every `*.connectomes.pitt.edu` name, so TLS and routing are ready for any name. Each new public name still needs a
DNS record from Pitt IT. Public DNS has records only for `connectomes.pitt.edu` (the proxy), `identity` and
`segmentation` (the compute host directly). `identity` has its own address, not through the proxy, and is a
placeholder for Pitt's security scan with an empty database; the working Identity is `identity.codepharm.net`.
`annotation` and `corrections` have no DNS record and no service yet; they are planned. Unknown names reach these
docs. Test these names through public DNS only: a `--resolve` to the proxy gives errors that real users never see.

## Who calls whom

```{mermaid}
flowchart TB
    accTitle: Who calls whom
    accDescr: The Viking client calls the IIS services for WCF and tiles and the segmentation and corrections services over gRPC. Galleries and the segmentation and corrections services read from the IIS services over OData, the gRPC client and VikingAU call the gRPC annotation service, and the IIS services, corrections and gRPC annotation all store their data in SQL Server.
    cVW["Viking client<br/>(WCF)"] -->|"WCF,<br/>tiles"| cIis["IIS<br/>services"]
    cVW -->|"gRPC"| cSC["Segmentation,<br/>corrections"]
    cGal["Galleries"] -->|"OData"| cIis
    cSC -->|"OData,<br/>files"| cIis
    cSC ~~~ cVG["gRPC<br/>client,<br/>VikingAU"]
    cVG -->|"gRPC"| cAn["gRPC<br/>annotation"]
    cIis --> cSQL["SQL Server"]
    cSC -->|"corrections"| cSQL
    cAn --> cSQL
```

Summary: clients call the annotation, tile, segmentation and correction services through the proxy;
segmentation and corrections read annotations and volume files from the IIS services, and the annotation services
read and write SQL Server.

Every client signs in at Identity and sends its token with each call. The gRPC annotation and corrections
servers check tokens; corrections and segmentation also ask Identity which volumes (annotation contexts) they
serve. Identity keeps its own databases in SQL Server. Those arrows, and the gRPC client's calls to segmentation and corrections (table below), are left out above for
clarity.
Corrections writes its maps to a folder that gRPC annotation reads. DataExport, on the IIS host, reads annotations through OData, not SQL Server, and asks the corrections server for correction fields. Calls to the services pass through
a proxy (viking-proxy on the Pitt hosts, the dev box's own proxy for its legacy deploys); calls to SQL Server do not.

## Every container

Protocols: gRPC and HTTPS are both TLS on the service's own port, reached on 443 through the proxy.

| Container | Runs on | Technology | Talks to | Component docs |
|---|---|---|---|---|
| `nornir-build` (build appliance) | Compute host | Python, Docker (`nornir:cupy` GPU or `nornir:prod`) | NAS (SMB/CIFS), MQTT broker | [Nornir packages](https://github.com/jamesra/nornir/blob/dev/docs/architecture.rst), [Build a volume](../../how-to/build-a-volume.md) |
| Build dashboard and MQTT broker (`nornir-dashboard`) | Compute host and dev box, loopback only | Python web UI, Mosquitto (MQTT, 1883) | Receives progress from `nornir-build` and the SAM2 trainer | [Nornir packages](https://github.com/jamesra/nornir/blob/dev/docs/architecture.rst) |
| Pyre (stos editor) | Workstation | Python desktop app, Windows installer | `.stos` and mosaic files on the NAS | [Correct a registration in Pyre](../../how-to/correct-a-registration-in-pyre.md) |
| viking-proxy | Web host, ports 80 and 443 | nginx, SNI passthrough | Every server below | [Proxy](https://github.com/jamesra/Viking/blob/dev/Documentation/source/deployment/proxy.rst) |
| viking-certs | Web host; compute host in manual mode | certbot (Let's Encrypt or ACME with an account key; manual mode watches copied files) | Certificate authority; restarts the TLS services after renewal. The compute host's copy receives the web host's certificate; the IIS host gets `cert.pfx` by hand | [TLS](https://github.com/jamesra/Viking/blob/dev/Documentation/source/deployment/tls.rst) |
| Identity (issuer, management site, WebApi) | Web host | ASP.NET Core, Duende IdentityServer, OIDC | SQL Server | [Identity](https://github.com/jamesra/Viking/blob/dev/Documentation/source/deployment/identity.rst) |
| gRPC annotation server | Web host | ASP.NET Core, gRPC | SQL Server, Identity, correction maps | [Annotation (gRPC)](https://github.com/jamesra/Viking/blob/dev/Documentation/source/deployment/annotation_grpc.rst) |
| Corrections server | Web host | ASP.NET Core, gRPC | SQL Server (or OData), Identity | [Section correction](https://github.com/jamesra/Viking/blob/dev/Documentation/source/deployment/corrections.rst) |
| Segmentation server (SAM2) | Compute host (GPU), one container per model; legacy deploys on the dev box | Python, PyTorch, gRPC | Identity; OData and tiles (IIS) for the volumes Identity assigns it; otherwise clients send the tiles | [SegmentationServer](https://github.com/jamesra/Sam2SegmentationTrainer/blob/master/SegmentationServer/README.md) |
| SAM2 trainer (`sam2-trainer:dev`, TensorBoard) | Dev box (GPU) | Python, PyTorch, Docker | Training sets on local disk, checkpoints on the NAS (SMB/CIFS), MQTT broker (progress) | [Train a segmentation model](../../how-to/train-a-segmentation-model.md) |
| Galleries (TEM, SEM, router) | Dev box. The web host's proxy has gallery routes, but no gallery runs there yet (planned) | Python web app behind nginx | OData, Identity (sign-in), segmentation, annotation crops on disk | [Annotation gallery](https://github.com/jamesra/Sam2SegmentationTrainer/blob/master/annotation-gallery/README.md) |
| Legacy IIS services (WCF annotation, OData, DataExport, tiles) | IIS host | .NET Framework 4.8 (WCF, built from Viking `Net4.8`; OData v4), ASP.NET Core (DataExport), static files | WCF and OData: SQL Server. DataExport: OData for annotations, the corrections server for correction fields. Tiles from volume folders | [Viking servers](https://github.com/jamesra/Viking/blob/dev/Documentation/source/server/architecture.rst), [IIS services](https://github.com/jamesra/Viking/blob/dev/Documentation/source/deployment/iis_legacy_services.rst) |
| SQL Server | External server | Microsoft SQL Server | (none) | [SQL](https://github.com/jamesra/Viking/blob/dev/Documentation/source/deployment/sql.rst) |
| Viking client (WCF, Net4.8): the one users run | Workstation | .NET Framework 4.8, WinForms, XNA | IIS (WCF, tiles), Identity, segmentation, corrections | [Viking usage](https://github.com/jamesra/Viking/blob/Net4.8/Documentation/source/Client/useage.rst) |
| Viking gRPC client (in development) | Workstation | .NET, gRPC | gRPC annotation, IIS (tiles), Identity, segmentation, corrections | (none yet) |
| VikingAU (command line) | Workstation | .NET, gRPC | gRPC annotation, Identity | (none yet) |
| viking-docs (this site) | Web host, reached only through the proxy | nginx plus a git sync of the built site | GitHub (`site` branch) | [Proxy: documentation site](https://github.com/jamesra/Viking/blob/dev/Documentation/source/deployment/proxy.rst) |

## Related pages

- [System context](context.md)
- [From tissue to circuit](../tissue-to-circuit.md)
- Bring-up order for the servers: [Production bring-up checklist](https://github.com/jamesra/Viking/blob/dev/Documentation/source/deployment/index.rst)
