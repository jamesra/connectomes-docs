---
page-kind: how-to
sources:
  - "Viking:Clients/VikingAU/Program.cs (ConnectAsync, LoadAndParseVolumeXmlAsync, InitializeAnnotationStores, CreateWinHttpHandler)"
  - "Viking:Clients/VikingAU/MosaicRemap.cs (remap-to-tiles, remap-from-tiles --dry-run)"
  - "Viking:Clients/VikingAU/PasswordSource.cs (-p, else VIKING_PASSWORD, else a hidden prompt; commit df8513153)"
  - "Viking:Clients/VikingAU/VikingAU.csproj (net48 and net9.0)"
  - "Viking:Clients/VolumeModel/Volume.cs (LoadXDocumentAsync: local path or https; EndpointInformation; the Volume path attribute sets where sections and .stos files are read)"
  - "Viking:Clients/Common/GrpcHttpHandlers.cs (CreateSocketsHttpHandler: no callback means the Windows certificate store decides)"
  - "Viking:Clients/Viking/WebAnnotation/AnnotationBootstrap.cs (Viking and Jotunn accept a loopback certificate on both builds)"
  - "Viking:Servers/GrpcAnnotationService/Dockerfile (self-signed CN=localhost certificate made at container start)"
  - "Viking:Servers/GrpcAnnotationService/Startup.cs (issuer from VIKING_IDENTITY_URL)"
  - "Viking:.cursor/skills/mosaic-annotation-remap/SKILL.md (the user names the section and approves the real run)"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (Volume path attribute is absolute; VolumeToEndpoint names the WCF service; read 2026-12-06)"
  - "D:/Docker/Builds/GrpcAnnotationService/RC1.env and RC2.env on the dev box (VIKING_IDENTITY_URL only; read 2026-12-06)"
---

# Point VikingAU at a dev box gRPC annotation service safely

Run {term}`VikingAU` against RC1 or RC2 through the [dev box](../reference/host-layout.md#dev-box)'s gRPC annotation
service: a local copy of the volume's {term}`VikingXML` with only the annotation endpoint swapped, a read-only run
first, and a writing run only after the database owner says yes.

```{warning}
The two services write to the **production** RC1 and RC2 annotation databases
([Operate the dev box's gRPC annotation services](operate-the-dev-boxs-grpc-annotation-services.md)). A wrong
VikingAU write moves or deletes traced cells, synapses and links that annotators and scientists rely on, and VikingAU
has no undo. The steps below were read from the code; none of the writing steps was run while this page was written.
```

## Why a local copy

VikingAU on `dev` talks only to a gRPC annotation server, and takes that server from the `Endpoint` attribute of the
VikingXML's `VolumeToEndpoint` element. RC1's and RC2's published VikingXML name the WCF service on the IIS host,
which the released Viking uses. VikingAU has no option to override the endpoint, so you give it a copy of the file
in which only `Endpoint` names the dev box service. Everything else stays as published:

- **Tiles, sections and `.stos` files** are read from the address in the `<Volume path="...">` attribute, which is
  absolute in RC1's file. VikingAU therefore uses the same registration as everyone else.
- **Sign-in** still goes to the Identity server and the permissions address (`IdentityApi`) the file names. The dev
  box services accept tokens from the same issuer (`VIKING_IDENTITY_URL` in their env files), so no
  `--identity-server-url` is needed.
- **The volume name** stays the same, so the Review-rights check and VikingAU's cache folder are the volume's own.

Nothing is changed on the published file or on the IIS host. Annotators keep working through WCF; both paths reach
the same database.

## Who decides what

| Step | Changes | Who says yes |
|---|---|---|
| Make the local copy, build VikingAU | Nothing on any server | Nobody; you |
| Read-only run (step 5) and `--dry-run` (step 6) | A file on your disk | Nobody; you |
| Any run that writes (step 7) | The production annotation database | The database owner, for this volume and these sections, after seeing the read-only output |

Ask the database owner before step 7 every time, not once per volume. Write down their yes (who, when, which
sections) in the dated folder you keep the outputs in.

## Before you start

- **Work on the dev box.** Ports 5011 and 5013 have no public name; they answer only on the dev box itself.
- **The service answers.** `Deploy-AnnotationGrpc.ps1 -Status` shows `Health: ready` for the volume
  ([Operate the dev box's gRPC annotation services](operate-the-dev-boxs-grpc-annotation-services.md), "Check that they answer").
- **An account with Review rights** on the volume. Every VikingAU verb asks for them, also the read-only ones.
- **The task page you are following**, which says which verb to run and what to look for:
  [Replace a section's mosaic](replace-a-section-mosaic.md) or
  [Refresh volume positions headless with VikingAU](refresh-volume-positions-headless-with-vikingau.md).
- **A dated working folder**, for example `D:\work\RC1-remap-2026-12-06`. Every command below runs from it.

| Volume | Service endpoint on the dev box |
|---|---|
| RC1 | `https://localhost:5011/` |
| RC2 | `https://localhost:5013/` |

## 1. Build VikingAU for .NET Framework

From the Viking checkout on `dev`:

```powershell
dotnet build Clients/VikingAU -f net48 -c Release
```

Use the `net48` build here. Both dev box services present a self-signed certificate made when the container starts
(`CN=localhost`). The `net48` build accepts a certificate that fails validation when the host is `localhost`,
`127.0.0.1` or `::1`. The `net9.0` build has no such exception: it checks the certificate against the Windows
store and the call fails before any annotation is read. The options of the two builds are the same
([VikingAU commands and options](../reference/vikingau-commands-and-options.md), "Which build").

Keep the program's full path; later steps use `$au`:

```powershell
$au = (Resolve-Path Clients\VikingAU\bin\Release\net48\VikingAU.exe).Path
& $au --version
```

## 2. Download the published VikingXML

```powershell
cd D:\work\RC1-remap-2026-12-06
Invoke-WebRequest https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML -OutFile RC1.published.VikingXML
```

For RC2, use the address Viking opens for RC2.

## 3. Make the copy with the endpoint swapped

Change only the `Endpoint` attribute; keep every other byte:

```powershell
$text = Get-Content -Raw RC1.published.VikingXML
$hits = [regex]::Matches($text, '\bEndpoint="[^"]*"').Count
if ($hits -ne 1) { throw "Expected one Endpoint attribute, found $hits" }
$text -replace '\bEndpoint="[^"]*"', 'Endpoint="https://localhost:5011/"' | Set-Content -NoNewline -Encoding utf8 RC1.devbox.VikingXML
```

Check the result: only the endpoint differs, and the `path` attribute is still the published absolute address.

```powershell
Compare-Object (Get-Content RC1.published.VikingXML) (Get-Content RC1.devbox.VikingXML)
Select-String -Path RC1.devbox.VikingXML -Pattern '<Volume |<VolumeToEndpoint '
```

`Compare-Object` must list exactly two lines, the old and the new `VolumeToEndpoint`. If `<Volume ...>` has no
`path="https://..."` attribute, stop: VikingAU would look for the sections next to your local copy.

Keep `$xml` for later steps. `-v` must be an absolute path; a bare file name is not a valid address:

```powershell
$xml = (Resolve-Path RC1.devbox.VikingXML).Path
```

## 4. Check where it will connect

Every verb prints the endpoint before it reads any annotation. The first time, run a read-only verb (step 5) and
look for:

```text
Endpoint: https://localhost:5011/
```

If the line names `websvc.codepharm.net` or a `.svc` address, VikingAU read the published file, not your copy: stop
(press Ctrl+C) and check `$xml`.

## 5. Run a read-only command first

Export one section's annotations as tile positions. This reads the server and writes only `tiles-<section>.json`
on your disk. It proves the whole path: the certificate, the sign-in, the Review-rights check, and the service
reading the database.

First put your password in `VIKING_PASSWORD` for this PowerShell session; `Read-Host` keeps it out of the shell
history, which `-p <password>` would not. With the output piped to `Tee-Object`, VikingAU's own password prompt may
not show ({ref}`where the password comes from <vikingau-password>`).

```powershell
$env:VIKING_PASSWORD = Read-Host 'Password' -MaskInput
& $au remap-to-tiles -v $xml -u <user> -s 120 --mosaic <old .mosaic> -o tiles-120.json *>&1 | Tee-Object read-only-120.log
```

It ends with `Section 120: <n> locations, <k> expressed in tiles, <j> skipped.` and `Wrote tiles-120.json`. The
counts tell you the service sees the section's annotations. Use a section the task concerns; for a position
refresh, any annotated section will do.

This is the only safe first run for `update-positions`: that verb has **no dry-run option** and writes as soon as a
section finishes. Never start with it, and never run VikingAU without a verb: `update-positions` is the default verb
and writes every section of the volume
([VikingAU commands and options](../reference/vikingau-commands-and-options.md)).

## 6. Dry run the writing step, if it has one

`remap-from-tiles` has `--dry-run`: it maps everything and writes the report, but saves and deletes nothing.

```powershell
& $au remap-from-tiles -v $xml -u <user> -s 120 --mosaic <new .mosaic> -i tiles-120.json --dry-run
```

The report starts `VikingAU remap-from-tiles (DRY RUN: nothing saved)`. How to read it:
[Replace a section's mosaic](replace-a-section-mosaic.md), step 3.

For `update-positions` there is nothing to dry run. Instead, run the
[frame check](check-that-an-annotated-volumes-positions-are-in-one-frame.md) and keep its output as the "before"
record; it reads OData only.

## 7. Get the yes, then write

1. Send the database owner the step 5 log, the step 6 report (or the frame check), the volume, the sections and the
   exact command you will run.
2. Wait for their yes. Tell the annotators to stop editing those sections
   ([Tell users about a change](tell-users-about-a-change.md)).
3. Check `-Status` again: a restarted or redeployed service between the dry run and the write is fine, but one that
   is `not answering` is not.
4. Run the command from the task page, with `-v $xml`, on **one section** first. Read its log
   ({ref}`Read the log <vikingau-read-the-log>`, {ref}`exit codes <vikingau-exit-codes>`) and check that section in
   Viking before you run the rest.

Run it in the same PowerShell session, so `VIKING_PASSWORD` is still set; don't add `-p`.

## 8. Clean up

Remove the password from the session: `Remove-Item Env:VIKING_PASSWORD`.

Delete `RC1.devbox.VikingXML` when the task is done, or keep it only in the dated folder with the outputs. Never
publish it, and never point Viking at it: annotators would write through a service that has no public name.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Endpoint: https://websvc.codepharm.net/<volume>/Annotation.AnnotateService.svc` | `-v` names the published file, or the swap in step 3 did not happen. | Ctrl+C. Repeat step 3; pass `-v $xml`. |
| `Invalid URI: The format of the URI could not be determined.` | `-v` is a relative path. | Pass the full path (step 3, `$xml`). |
| A TLS or certificate error before any `Begin preload all structures` | The `net9.0` build, which checks the certificate against the Windows store. | Use the `net48` build (step 1). |
| A connection error to `localhost:5011` or `5013` | The service is stopped, or you are not on the dev box. | `Deploy-AnnotationGrpc.ps1 -Status` on the dev box. |
| `No password for <user>: set VIKING_PASSWORD, or run VikingAU in a console to be asked for it.` and exit code 1 (builds before `dev` commit 3fd7c3de1: the same text after `ArgumentException:`, with a stack trace) | `VIKING_PASSWORD` is not set in this PowerShell session and VikingAU has no console to ask on. | Set it (step 5) in the same session. |
| `Authentication failed` right after sign-in, with a VikingAU built before `dev` commit df8513153 | Older builds read the password only from `-p` and ignore `VIKING_PASSWORD`. | Rebuild from the current `dev` (step 1). |
| `Authentication failed: Review rights are required on the volume. User has: ...` | The account lacks Review rights. | [Manage users and permissions](manage-users-and-permissions.md). |
| `JWT authentication failed for gRPC request` in the service log, or VikingAU fails with status `Unauthenticated` | The token is from another issuer, or the service cannot check the token with Identity. | Check `VIKING_IDENTITY_URL` and the introspection client: [Register or replace the gRPC annotation introspection client](register-or-replace-the-grpc-annotation-introspection-client.md). |
| Many `NoTile` skips in step 5 | The `--mosaic` given is not the one the annotations were drawn on. | [Replace a section's mosaic](replace-a-section-mosaic.md), "Before you start". |
| VikingAU fails with status `Unknown` | A server fault; the exception is in the service log. | [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md), step 4. |
