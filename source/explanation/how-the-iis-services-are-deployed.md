---
page-kind: explanation
sources:
  - Viking:.cursor/skills/deploy-iis-services/SKILL.md
  - Viking:deploy/Deploy-VikingIis.ps1
  - Viking:Scripts/Deploy-ExportApplication.ps1 (keeps the Corrections section from 5d493dad)
  - Viking:deploy/examples/example.viking-iis.run.env
  - Viking:Documentation/source/deployment/iis_legacy_services.rst
  - Viking:Servers/ConnectomeODataV4/ConnectomeODataV4.csproj
  - Viking:Servers/ConnectomeODataV4/Web.config
  - Viking:Servers/VolumeAnnotationServices/Dockerfile
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/Program.cs
  - Viking:Servers/DataExport/DataExport.csproj
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotationService.csproj
  - Viking-Net4.8:Servers/AnnotationService/DeployProduction.cmd
---

# How the IIS services are deployed

What happens to your change between a commit and a volume's `OData`, `Export` or `Annotation` address, and why the
deploy is done the way it is. The steps themselves are the `deploy-iis-services` skill in the Viking repository
(`.cursor/skills/deploy-iis-services/SKILL.md`); first-time IIS setup is
[IIS legacy services](../reference/viking/server/deployment/iis_legacy_services.rst).

Three services still run on Windows IIS rather than in Docker:

| Service | Source | Framework |
|---|---|---|
| OData (read-only queries) | Viking `dev`, `Servers/ConnectomeODataV4` | .NET Framework 4.8 |
| Export (graphs, morphology, Motif) | Viking `dev`, `Servers/DataExport` | .NET 9 under IIS |
| WCF annotation server (what the Viking client saves to) | Viking `Net4.8`, `Servers/AnnotationService` | .NET Framework 4.8, WCF |

The {term}`WCF` annotation server lives only in the `Net4.8` branch, usually in a second checkout beside `dev`; `dev`
keeps no WCF code.

## One copy of the binaries serves every volume

```{mermaid}
flowchart TB
    accTitle: One copy of the IIS service binaries
    accDescr: Committed code is built as Debug and Release. Services\Release serves every volume's apps, such as /RC1/OData and /RC1/Export, and Services\Debug serves the test apps, such as /RC1Test.
    commit["Committed code"] --> build["Build Debug<br/>and Release"]
    build --> rel["Services\Release"]
    build --> dbg["Services\Debug"]
    rel --> live["Volume apps<br/>/RC1/OData,<br/>/RC1/Export, ..."]
    dbg --> test["Test apps<br/>/RC1Test, ..."]
```

The IIS host keeps the built services in one folder tree, `C:\Services`, outside the web site. Each volume (RC1, RC2,
...) is an IIS application folder that holds only its own `web.config`, with the volume's database connection and
settings. Its child applications (`Annotation`, `OData`, `Export`) all point at the same folders under
`C:\Services\Release`.

So a deploy is a copy into `Release`, and **it updates every volume at once**. There is no per-volume rollout and no
way to try a build on RC2 before RC1 through the Release folder.

## Debug and Release, and the test applications

Every deploy builds and copies both configurations, each to its own folder: `C:\Services\Release\<service>` and
`C:\Services\Debug\<service>`. A volume can have a test set: a sibling application named with `Test` appended (`/RC1Test`), with its own
`OData`, `Annotation` and `Export` children that point at the Debug folders
([Add or remove a volume's test IIS applications](../how-to/add-or-remove-a-volumes-test-iis-applications.md)). They run the same code with Debug symbols and
checks against the same volume, so a fault can be reproduced with a stack trace without touching what annotators
use.

Two things follow:

- Test applications exist only where someone created them for a volume; a request to one that does not exist
  answers 404.
- Debug and Release are deployed together, so the Debug folder is a debugging copy of the current release, not a
  staging area for the next one.

## What the deploy never overwrites

Each service folder holds files that belong to the server, not to the build: connection strings, application
settings, the certificate serial number of the WCF service, `SqlServerTypes`, Export's `logs` and `Output`. The copy
adds and replaces files and never deletes (no mirror), and it skips those files:

| Service | Kept on the server |
|---|---|
| OData | `Web.config`, `Global.asax`, `bin\SqlServerTypes\` |
| WCF annotation server | `web.config`, `webText.config`, `SqlServerTypes\`, `GraphClasses\`, `Service\`, `*.svc` |
| Export | `web.config`, `appsettings*.json`, `logs\`, `Output\`, `Resources\` |

This is why a setting changed in the repository's `Web.config` does not reach the server by deploying: someone
edits the server's copy.

The binary copy keeps Export's `web.config`, `appsettings*.json` and `Resources`, but `Deploy-VikingIis.ps1 -Action
Export` rebuilds a volume's Export folder and keeps only `logs` and `Output`, plus the
`Corrections` section of `appsettings.json`
([What `-Action Export` deletes](../how-to/deploy-the-iis-services-and-roll-back.md#what-action-export-deletes)).

## Binding redirects

OData and the WCF server are .NET Framework 4.8 web applications. When a NuGet package version changes, the
assembly versions in `bin` change, and the `<runtime>` section of `Web.config` must redirect older references to
the new version. OData's project generates those redirects into the repository's `Web.config`; the WCF project does
not generate them (`AutoGenerateBindingRedirects` is false) and keeps them by hand.

Because the server's `Web.config` is kept, its redirects do not follow the build. Before each copy the deploy
compares the `dependentAssembly` names and `newVersion` values of the repository's `Web.config` with the server's,
and, where they differ, edits only the server's `<runtime>` section. A missing redirect shows up as an HTTP 500 on
the first request that loads the assembly, with `Could not load file or assembly` in the error.

Export is .NET 9 and has no binding redirects.

## Why only committed code is deployed

The build runs from the main checkout (`dev` for OData and Export, `Net4.8` for the WCF server). A fix that sits
uncommitted, or on a side branch, is overwritten by the next person's deploy, and the bug comes back on every
volume. Commit first, then deploy.

## Backups and rollback

Before copying, the deploy copies each target folder whole to `C:\Services\_<service>-<config>-backup-<yyyyMMdd-HHmmss>`.
To roll back, copy that folder back over the target ([Deploy the IIS services and roll back](../how-to/deploy-the-iis-services-and-roll-back.md)). That restores the binaries and the server-owned files as they
were at that moment.

Copying into `bin` restarts the application, so the first requests after a deploy or a rollback can fail while it
starts. The deploy then checks one address per service, for example
`https://websvc.codepharm.net/RC1/OData/Scale()`, and runs a real client query: a hand-typed request can pass where
the client's query fails.

## Why OData and the WCF annotation server don't run on a developer's machine

Neither has a way to run outside IIS:

- Both projects build a class library for IIS (`OutputType` `Library`, .NET Framework 4.8). IIS Express is switched
  off for OData (`UseIISExpress` `False`), and neither project has a site configuration to start one.
- Their `Web.config` connects to a lab SQL Server with Windows sign-in, which a developer's machine can't reach. The
  local test stack's SQL Server (`AnnotationTest`) uses a password sign-in and has no `Web.config` pointing at it.
- The Windows-container image in `Servers/VolumeAnnotationServices` (OData and Export under IIS) was generated and
  never tested. Its connection-string environment variable isn't read by a .NET Framework `Web.config`, so it can't
  reach a database either.
- The WCF server's `Program.cs` has a self-hosting `Main`, but the project builds a library, so nothing runs it.
  IIS Express can host its build with a hand-made local `web.config`
  ([Run the WCF annotation server against a local SQL Server](../how-to/run-the-wcf-annotation-server-locally.md)),
  but Viking can't be pointed at it.

So OData is debugged against the live read-only service and its in-memory unit tests, and the WCF server through
the test applications ([Debug the IIS services](../how-to/debug-the-iis-services.md)).

## What it means for you

- Reproduce and test locally first ([debug the IIS services](../how-to/debug-the-iis-services.md)): there is no
  staging volume.
- A schema change reaches the IIS services only after its `DBVersion` step is in the database
  ([add a structure type or an annotation field](../how-to/add-a-structure-type-or-annotation-field.md)).
- A change to the WCF annotation server is made in `Net4.8`; a fix that the WCF Viking client also needs goes there
  too ([make a change that spans repositories](../how-to/make-a-cross-repo-change.md)).
