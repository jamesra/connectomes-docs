---
page-kind: how-to
sources:
  - "nornir:docs/host_requirements.rst"
  - "nornir:docs/packages/pyre_install.rst"
  - "nornir:nornir-docker/prod/Dockerfile"
---

# Get started with Nornir

Get the Nornir tools you need in place, by what you are doing: checking registrations, building volumes, or
developing Nornir.

New to Nornir? Read [Nornir](../explanation/nornir.md) first: what it is and what it produces.

## Check or correct registrations (Windows)

For lab members who look at section pairs and fix them by hand. No Python or Git is needed.

1. Check that the PC can run Pyre: [Host requirements](https://nornir.github.io/host_requirements.html) (Nornir
   site).
2. Install Pyre with the Windows installer:
   [Installing Pyre on Windows](https://nornir.github.io/packages/pyre_install.html) (Nornir site).
3. Fix a pair: [Correct a registration in Pyre](correct-a-registration-in-pyre.md). Pairs that a build session asks
   you about arrive on the review site: [Answer volume review questions](answer-review-questions.md).

## Build a volume

For operators who turn SerialEM captures into a volume.

1. Set up the hosts once: [Set up the server hosts](set-up-server-hosts.md).
2. Start the build appliance and open a shell in it:
   [Run the build appliance](run-the-build-appliance.md). `TEMImport`, `TEMBuild` and `TEMAlign` are on its `PATH`.
3. Build: [Build a volume](build-a-volume.md), with the script options in
   [Run the TEM scripts](run-the-tem-scripts.md). The scripts are templates: for a capture platform other than
   SerialEM TEM, adapt a copy ({ref}`tem-scripts-adapt`).
4. Watch progress: [Watch builds on the dashboard](watch-builds-on-the-dashboard.md).

## Develop Nornir

1. Open a Linux shell with your checkout, the test data and a GPU:
   [Start the Nornir programmer shell](nornir-programmer-shell.md).
2. Read the monorepo guide for contributors and agents: [Agents](https://nornir.github.io/agents.html) and
   [Development](https://nornir.github.io/development/index.html) (Nornir site).
3. Production hardware, pools and GPU use: [Performance](https://nornir.github.io/performance/index.html)
   (Nornir site).

## Reference

On the Nornir site, next to the code: [Pipelines](https://nornir.github.io/pipelines.html) (every `nornir-build`
stage), [TEM build scripts](https://nornir.github.io/guides/tem_scripts.html),
[Packages](https://nornir.github.io/packages/index.html) and [API](https://nornir.github.io/api/index.html).
Terms: [Glossary](../reference/glossary.md).
