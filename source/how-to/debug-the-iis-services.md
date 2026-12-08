---
page-kind: how-to
sources:
  - Viking:Servers/DataExport/Program.cs
  - Viking:Servers/DataExport/Properties/launchSettings.json
  - Viking:Servers/DataExport/appsettings.json
  - Viking:Servers/DataExport/appsettings.Development.json
  - Viking:Servers/DataExport/Controllers/NetworkController.cs
  - Viking:Servers/DataExport/Controllers/MorphologyController.cs
  - Viking:Servers/DataExport/QUICK_START.md
  - Viking:Servers/DataExport.Tests/appsettings.json
  - Viking:Servers/DataExport.Tests/NetworkControllerTest.cs
  - Viking:Servers/ConnectomeODataV4/ConnectomeODataV4.csproj
  - Viking:Servers/ConnectomeODataV4/Web.config
  - Viking:Servers/ConnectomeODataV4/Web.config.docker
  - Viking:Servers/ConnectomeODataV4.Tests/ConnectomeODataV4.Tests.csproj
  - Viking:Servers/VolumeAnnotationServices/Dockerfile
  - Viking:Servers/VolumeAnnotationServices/README.md
  - Viking:.cursor/skills/deploy-iis-services/SKILL.md
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotationService.csproj
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/Program.cs
  - Viking-Net4.8:Servers/AnnotationService/AnnotationService/web.config
  - Viking-Net4.8:Servers/AnnotationService/ServiceTest/app.config
---

# Debug the IIS services (Export, OData, WCF)

Run and debug the services that IIS hosts for each volume: the export service on your own machine, and OData and the
WCF annotation server through their tests and the test applications.

| Service | Project | Runs on your machine? |
|---|---|---|
| Export | Viking `dev`: `Servers/DataExport` (.NET 9, ASP.NET Core) | Yes: `dotnet run`, reading a volume's {term}`OData` |
| OData | Viking `dev`: `Servers/ConnectomeODataV4` (.NET Framework 4.8, Web API) | No. Unit tests only |
| WCF annotation server | Viking `Net4.8`: `Servers/AnnotationService` (.NET Framework 4.8, WCF) | Partly: under IIS Express with a local config ([Run the WCF annotation server against a local SQL Server](run-the-wcf-annotation-server-locally.md)); Viking can't call it yet |

## Debug the export service

Export reads everything it exports from a volume's OData service, so it can run on your machine against RC1's public,
read-only OData. It writes nothing back.

1. Build it:

   ```powershell
   dotnet build Viking/Servers/DataExport/DataExport.csproj
   ```

2. The {term}`launch profile` runs in the `Development` environment, whose `appsettings.Development.json` points at RC1.
   To use another volume, set `AppSettings__ODataURL`, `AppSettings__VolumeURL` and
   `AppSettings__AnnotationURL` in the shell.

3. Start it:

   % check: skip needs a Windows shell with the .NET SDK

   ```powershell
   dotnet run --no-build --project Viking/Servers/DataExport/DataExport.csproj --launch-profile DataExport
   ```

   It listens on `http://localhost:62418` (`Properties/launchSettings.json`) and opens the export portal page.

4. Ask it for a small export, for example the network one hop out from cell 180:

   % check: skip needs the export service running on this machine

   ```powershell
   curl.exe -o nw-180.json "http://localhost:62418/Network/json?ids=180&hops=1"
   ```

   The routes and parameters are the ones on [Export annotations](export-annotations.md), with
   `http://localhost:62418` in place of `https://websvc.codepharm.net/RC1/Export`.

To step through the code, open `DataExport.csproj` in Visual Studio or Rider, set the same three environment
variables in your run configuration (not in the committed `launchSettings.json`), and start the `DataExport`
profile under the debugger.

Keep whole-volume requests (for example a `Motif` export) for the real service: from your machine they read all of
RC1 over the network.

### Run its tests

% check: skip needs a Windows shell with the .NET SDK

```powershell
dotnet test Viking/Servers/DataExport.Tests/DataExport.Tests.csproj
```

The `NetworkControllerTest`, `MorphologyControllerTest` and `MotifControllerTest` classes read the live RC1 services
named in the test project's `appsettings.json`, so they need network access to RC1. The other tests use fake OData
servers and need no network.

## OData and the WCF annotation server: why they don't run locally

Neither has a way to run outside IIS today:

- Both projects build a class library for IIS (`OutputType` `Library`, .NET Framework 4.8). IIS Express is switched
  off for OData (`UseIISExpress` `False`), and neither project has a site configuration to start one.
- Their `Web.config` connects to a lab SQL Server with Windows sign-in, which your machine can't reach. The local
  test stack's SQL Server (`AnnotationTest`) uses a password sign-in and has no `Web.config` pointing at it.
- The Windows-container image in `Servers/VolumeAnnotationServices` (OData and Export under IIS) was generated and
  never tested. Its connection-string environment variable isn't read by a .NET Framework `Web.config`, so it can't
  reach a database either.
- The WCF server's `Program.cs` has a self-hosting `Main`, but the project builds a library, so nothing runs it.
  IIS Express can host its build with a hand-made local `web.config`
  ([Run the WCF annotation server against a local SQL Server](run-the-wcf-annotation-server-locally.md)), but Viking
  can't be pointed at it yet.

What to do instead:

1. **Reproduce against the live service.** OData is read-only and public for RC1: run the failing query against
   `https://websvc.codepharm.net/RC1/OData` ([Query annotations with OData](query-annotations-with-odata.md)). For a
   client error, print the inner `DataServiceClientException`: the outer exception says only "An error occurred while
   processing this request."
2. **Write a unit test.** `Servers/ConnectomeODataV4.Tests` tests the OData controllers against in-memory tables
   (`InMemoryDbSet`) and needs no database:

   % check: skip needs a Windows shell with the .NET SDK

   ```powershell
   dotnet test Viking/Servers/ConnectomeODataV4.Tests/ConnectomeODataV4.Tests.csproj
   ```

   The WCF server's `ServiceTest` project connects to the lab database, so it doesn't run on your machine either.
   Keep WCF server changes small, and test them with the Viking client after the test deploy below.
3. **Deploy Debug and Release together.** The Debug build goes to the Debug folder, which serves a volume's test
   set where it has one (`/RC1Test`; see [Add or remove a volume's test IIS applications](add-or-remove-a-volumes-test-iis-applications.md)), deployed with the `deploy-iis-services` skill in the Viking repository
   (`.cursor/skills/deploy-iis-services/SKILL.md`). Commit your change first: only committed code is deployed. Then
   check the endpoint that skill names for the service.
4. **Model changes** (a new column or property) go through
   [Add a structure type or an annotation field](add-a-structure-type-or-annotation-field.md): OData picks the
   property up from the EF6 model with no code of its own.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| Export requests hang, then fail | The `Development` settings name RC1, and RC1 does not answer from where you run | Check that RC1 answers from this machine, or set the three variables in step 2 to a volume that does |
| `AppSettings:ODataURL not configured` | The variable is empty or misspelled (two underscores between the parts) | `$env:AppSettings__ODataURL = 'https://websvc.codepharm.net/RC1/OData'` |
| `DataServiceQueryException: An error occurred while processing this request.` in `DataExport.Tests` | A controller test could not reach RC1 | Check that `https://websvc.codepharm.net/RC1/OData` answers from your machine, or leave the controller tests out: `--filter "FullyQualifiedName!~ControllerTest"` |
| `Failed to bind to address http://127.0.0.1:62418: address already in use` | Another copy of the export service is still running | Stop it (`Get-Process DataExport \| Stop-Process`), then start again |
