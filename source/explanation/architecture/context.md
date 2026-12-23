---
page-kind: explanation
sources:
  - Viking:deploy/stacks.psd1
  - Viking:Documentation/source/deployment/index.rst
  - Viking:Documentation/source/deployment/tls.rst
  - connectomes-deploy:stacks.psd1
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
    accDescr: SerialEM and CMP microscopes send images to the NAS, the Connectomes system reads and writes volumes there, and GitHub supports it.
    nMic["SerialEM and<br/>CMP microscopes"] -->|"images"| nNAS["NAS"]
    nNAS <-->|"volumes"| nS["Connectomes<br/>system"]
    nS --- nGH["GitHub"]
```

Summary: microscopes write images to the NAS, the system reads and writes volumes there, and GitHub holds its code
(table below).

| System | Role |
|---|---|
| {term}`SerialEM` microscopes | Image each section as many overlapping TEM tiles, about 2 nm per pixel. |
| Light microscopes ({term}`CMP`) | Image sections probed for small molecules, so cells can be classified by molecular signature. |
| {term}`NAS` | Holds the raw tiles and every built volume: mosaics, section registrations (`.stos`) and tile pyramids. Nornir writes there, the tile servers read from there. |
| GitHub | Source code, container images, the Pyre installer, and the built copy of this site. |

SQL Server holds the annotation and Identity databases. It is an outside server that the system uses, shown with
the containers because every server depends on it.

## Related pages

- [Containers](containers.md): every deployable unit and how they talk.
- Component level, in each repo: [Viking servers](https://github.com/jamesra/Viking/blob/dev/Documentation/source/server/architecture.rst),
  [Nornir packages](https://github.com/jamesra/nornir/blob/dev/docs/architecture.rst).
