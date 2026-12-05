---
page-kind: reference
---

# What lives where

The source of truth for where each documentation topic lives. One row per topic; a topic lives in one place.

Rules (James Anderson, 2026-12-05):

- New pages from any agent go on this site (**umbrella**).
- When a topic moves here, the same change removes it from the old site and leaves a link to the new page.
- Reference pages that document one repo's code (API, settings, CLI options) stay in that repo, next to the code, and
  are updated in the same commit as the code.
- Decision records stay in each repo: Viking and Viking-Net4.8 `Documentation/source/decisions/`, nornir and
  Sam2Trainer `docs/decisions/`. Component-level architecture pages stay in each repo; context and container pages
  are on this site.

Sites: **umbrella** = this site; **nornir** = <https://nornir.github.io/> (source `nornir/docs`, branch `dev`);
**Viking** = `Viking/Documentation/source` on branch `dev` (its published copy, the `gh-pages` branch, dates from 2016).

## Overview and concepts

| Topic | Site | Path |
|---|---|---|
| nornir overview | nornir | `overview.rst` |
| Alignment theory | nornir | `overview_alignment_theory.rst` |
| nornir concepts | nornir | `concepts.rst` |
| Viking overview and install | Viking | `index.rst` |
| Viking server architecture | Viking | `server/architecture.rst` |
| Viking client architecture | Viking-Net4.8 | `Documentation/source/Client/architecture.rst` |

## Tutorials and how-to

| Topic | Site | Path |
|---|---|---|
| Getting started with nornir | nornir | `start.rst` |
| Build a volume | nornir | `guides/build_volume.rst` |
| Use Pyre (stos editor) | nornir | `guides/pyre_use.rst` |
| TEM scripts | nornir | `guides/tem_scripts.rst` |
| Viking usage | Viking | `Client/useage.rst` |
| Viking installation errors | Viking | `Client/installationerror.rst` |
| Viking video tutorials (2-hour recordings) | Viking | `Client/movies.rst` |

## Export

| Topic | Site | Path |
|---|---|---|
| Export through OData | Viking | `export/odata.rst` |
| Export files | Viking | `export/files.rst` |
| VikingView | Viking | `export/vikingview.rst` |

## Deployment and operations

Both sites document accounts, tokens, ports and remote access separately; these are the first topics to merge here.

| Topic | Site | Path |
|---|---|---|
| Accounts and tokens | nornir, Viking | `deployment/accounts_and_tokens.rst` (both) |
| Ports and remote access | nornir, Viking | `deployment/ports_and_remote_access.rst` (both) |
| nornir host requirements | nornir | `host_requirements.rst` |
| nornir deployment | nornir | `deployment/` |
| nornir performance | nornir | `performance/` |
| Viking server deployment (proxy, TLS, Identity, SQL, segmentation, IIS) | Viking | `deployment/` |
| Viking server operation | Viking | `server/` |
| Host stacks (`stack.ps1`) | connectomes-deploy | `docs/` |

## Reference (stays in the repo with the code)

| Topic | Site | Path |
|---|---|---|
| nornir packages and API | nornir | `packages/`, `api/` |
| nornir pipelines | nornir | `pipelines.rst` |
| nornir Docker images | nornir | `docker/` |
| nornir development and releases | nornir | `development/` |
| Viking developer docs (gRPC, mesh) | Viking | `developerdocs/` |
| Viking client version history | Viking | `Client/versionhistory.rst` |
| VikingVolume XML | Viking | `server/viking_volume_xml.rst` |
| Decision records | each repo | `decisions/` (see rules above) |

## Moved to this site

| Topic | Page | Moved from |
|---|---|---|
| Volumes allowed in examples | [Example volumes](example-volumes.md) | new |
| From tissue to circuit (end-to-end overview) | [From tissue to circuit](../explanation/tissue-to-circuit.md) | new |
