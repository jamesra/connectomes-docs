---
page-kind: explanation
sources:
  - Viking:deploy/stacks.psd1
  - Viking:Documentation/source/deployment/index.rst
  - Viking:Documentation/source/deployment/tls.rst
  - connectomes-deploy:stacks.psd1
  - connectomes-deploy:release/Update-ImageLock.ps1
  - connectomes-deploy:.cursor/skills/operate-web-host/SKILL.md
  - Sam2Trainer:deploy/stacks.psd1
  - nornir:nornir-docker
---

# System context

Who uses the Connectomes system and which outside systems it depends on (C4 level 1). The parts inside the system
are on [Containers](containers.md).

The system is Nornir (builds volumes from microscope images; {term}`Pyre` is its program for correcting registrations),
Viking (traces cells and their connections in those volumes) and the {term}`SAM2` segmentation servers that propose
cell outlines. See
[From tissue to circuit](../tissue-to-circuit.md) for what each step does to the data.

## People

```{mermaid}
flowchart TB
    accTitle: People who use the system
    accDescr: Annotators, volume builders and operators, scientists, and developers all use the Connectomes system (Nornir, Viking, SAM2) to trace, export, build and deploy.
    subgraph ppl["People"]
        direction TB
        pAnn["Annotators"] ~~~ pBld["Volume<br/>builders,<br/>operators"]
        pSci["Scientists"] ~~~ pDev["Developers"]
    end
    ppl -->|"trace, export,<br/>build, deploy"| pS["Connectomes<br/>system: Nornir,<br/>Viking, SAM2"]
```

Summary: four groups of people use the system: annotators, scientists, volume builders and operators, and developers.

| People | What they do with the system |
|---|---|
| Annotators | Trace cell outlines, synapses and gap junctions in the Viking client; accept or correct SAM2 proposals. |
| Scientists | Find cells and connections, and export morphology and circuit data (OData queries, export files) for analysis. |
| Volume builders and operators | Turn microscope tiles into a registered volume with Nornir, correct registrations in Pyre, and run the servers. |
| Developers | Change the code, publish images and installers, and deploy them to the hosts. |

## Neighbouring systems

```{mermaid}
flowchart TB
    accTitle: Neighbouring systems
    accDescr: SerialEM and CMP microscopes send images to the lab NAS, and the Connectomes system reads and writes volumes there. Users reach the system on HTTPS port 443 through Pitt DNS and the load balancer, and supporting services (GitHub and GHCR, Slack, a certificate authority) sit beside it.
    nMic["SerialEM and<br/>CMP microscopes"] -->|"images"| nNAS["Lab NAS"]
    nNAS <-->|"volumes"| nS["Connectomes<br/>system"]
    nNet["Pitt DNS,<br/>load balancer"] -->|"HTTPS 443"| nS
    nS --- sup
    subgraph sup["Supporting services"]
        direction TB
        nGH["GitHub, GHCR"] ~~~ nSlack["Slack"]
        nCA["Certificate<br/>authority"]
    end
```

Summary: microscopes write images to the lab NAS, the system reads and writes volumes there, and users reach it
through Pitt's DNS and load balancer; GitHub, a certificate authority and Slack support it (table below).

| System | Role |
|---|---|
| {term}`SerialEM` microscopes | Image each section as many overlapping TEM tiles, about 2 nm per pixel. |
| Light microscopes ({term}`CMP`) | Image sections probed for small molecules, so cells can be classified by molecular signature. |
| Lab {term}`NAS` | Holds the raw tiles and every built volume: mosaics, section registrations (`.stos`) and tile pyramids. Nornir writes there, the tile servers read from there. |
| Pitt DNS and load balancer | Publish the public names and pass port 443 (and 80) through to the web host's proxy; `identity` and `segmentation` have their own addresses that skip the proxy. |
| Certificate authority | Let's Encrypt or InCommon ({term}`ACME` with an account key) issues the one certificate every service presents. |
| GitHub and GHCR | Source code, container images (`ghcr.io/jamesra/...`), the Pyre installer, and the built copy of this site. |
| Slack | Where people ask the project's agents for test releases and server actions, and where test releases are announced. |

SQL Server holds the annotation and Identity databases. It is an outside server that the system uses, shown with
the containers because every server depends on it.

## Related pages

- [Containers](containers.md): every deployable unit and how they talk.
- Component level, in each repo: [Viking servers](https://github.com/jamesra/Viking/blob/dev/Documentation/source/server/architecture.rst),
  [Nornir packages](https://github.com/jamesra/nornir/blob/dev/docs/architecture.rst).
