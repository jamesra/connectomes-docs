---
page-kind: reference
sources:
  - Viking:Servers/GrpcSectionCorrectionService/Program.cs (start-up and certificate lines)
  - Viking:Servers/GrpcSectionCorrectionService/Startup.cs (Identity client or UnconfiguredIdentityVolumeSource)
  - Viking:Servers/GrpcSectionCorrectionService/CorrectionRebuildHostedService.cs (Serving, Next, startup and scheduled failures)
  - Viking:Servers/GrpcSectionCorrectionService/CorrectionRebuildRunner.cs (Rebuilding, Skipping, group failures)
  - Viking:Servers/GrpcSectionCorrectionService/CorrectionServiceCore.cs (RpcException statuses and details)
  - Viking:Servers/GrpcSectionCorrectionService/SectionCorrectionsServiceV2.cs (unknown correction mode)
  - Viking:Servers/GrpcSectionCorrectionService/CorrectionRequestLoggingInterceptor.cs (request lines)
  - Viking:Servers/GrpcSectionCorrectionService/IdentityAssignmentClient.cs (8 attempts, 2 s doubling to 60 s; 4xx not retried)
  - Viking:Servers/GrpcSectionCorrectionService/CorrectionMenu.cs
  - Viking:Servers/GrpcSectionCorrectionService/appsettings.json (log format, Rebuild defaults)
  - Viking:Servers/SectionCorrectionBuilder/CorrectionPublisher.cs (progress lines, RebuildReason, SwapIntoPlace)
  - Viking:Servers/SectionCorrectionBuilder/DamagedSectionList.cs
  - Viking:Servers/SectionCorrectionBuilder/SqlMorphologyLoader.cs (LogMappingGaps)
  - Viking:AnnotationVizLib/Graph/Morphology/JointRegistrationField.cs (joint registration lines)
  - Viking:Servers/SectionCorrection/VolumeCorrectionCatalog.cs (.staging and .old folders)
  - Viking:Clients/Viking.SectionCorrectionClient/GrpcPublishedCorrectionLoader.cs
  - Viking:Servers/DataExport/Controllers/MorphologyController.cs (residual field loading for exports)
  - Viking-Net4.8:Clients/Viking.SectionCorrectionClient/SectionShimService.cs (30 s back-off, 10 min version check, log lines)
  - Viking-Net4.8:Clients/Viking.SectionCorrectionClient/GrpcSectionShimSource.cs (NotFound read as no correction)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.CorrectionShim.cs
  - Viking-Net4.8:Clients/Viking/NGVV/UI/ServiceErrorTracker.cs
  - "viking-section-correction-service-1 log, 2026-11-19 to 2026-12-06 (message wording and frequency; read only)"
---

# Section-correction service messages

Every line the section-correction service (`viking-corrections`) logs, every error it returns to a caller, and what
Viking and the Export service show when they cannot use it, with what each means and the fix.

The service builds a {term}`correction set` per volume and {term}`StosGroup` from the traced annotations, and
Viking shifts each section's view by it so cells line up across sections. A failed or stale set does not stop
anyone working: Viking shows the section without the newest shift, and exports come out uncorrected. The messages
below are how you find out. The rebuild failures and their fixes are in
[Operate the section-correction service](../how-to/operate-the-section-correction-service.md), step 4; this page has
every other message.

## Where the message appears

| Where | What it holds |
|---|---|
| Service log: `stack.ps1 viking-corrections logs -Target web` | `<UTC time> info: <component>[0]`, then the message indented on the next line. `warn:` and `fail:` lines carry the exception and stack trace on the lines after. |
| The same log, lines with no time | The map builder's own notes while it loads annotations (`<StosGroup>: no stos for section(s) ...`). They belong to the `Rebuilding corrections for ...` block above them. |
| `correction-menu` in the container | `last error` under **Status**; `Cannot reach the correction service: ...`; `Service call failed: <code>: <detail>` ([Operate the section-correction service](../how-to/operate-the-section-correction-service.md)). |
| Viking's status bar | **Corrections: Error** in red. Tooltip: `The correction service is not working: <reason>` and `Viking tries again with the next request.` Clicking opens **Correction service error** with the reason, the service URL and the database, and a **Copy** button. |
| Viking's session log, `%LOCALAPPDATA%\Viking\Logs\<date>.log` ([Viking's local files](vikings-local-files.md)) | Lines starting `CorrectionShim:` |
| The Export application's `stdout` log on the IIS host ([Diagnose and repair a volume's Export application](../how-to/diagnose-and-repair-a-volumes-export-application.md)) | `Correction service ...` and `Residual field ...` lines, written when a Morphology export first needs the correction |

A `<reason>` that came back from the service reads `Status(StatusCode="<code>", Detail="<detail>")`. Look the
detail up in [Errors the service returns](#errors-the-service-returns).

## Start-up

| Message | Meaning | Fix |
|---|---|---|
| `GrpcSectionCorrectionService starting, service_version=<version>` | The process started. The version is the one the menu prints. | Nothing. |
| `HTTPS uses CN=<name> (expires <date>) with <n> intermediate certificate(s).` | The certificate loaded; the service listens on 443. | Nothing, unless the expiry date is close: check `viking-certs` ([Troubleshoot the server hosts](../how-to/troubleshoot-server-hosts.md)). |
| `SSL certificate files not found; not serving until certbot enrolls (loopback port 80 only).` | No certificate yet. Only the menu inside the container can reach the service; Viking shows **Corrections: Error** with a connection error. | Check that `viking-certs` has issued the certificate for the service's name, then `stack.ps1 viking-corrections restart -Target web`. |
| `Serving <n> cached correction sets. Update checks run in the background.` | The published sets on disk were loaded and are being served. Rebuilds start after this. | Nothing. `0` on a host that had sets: check that the stack's data folder is mounted at `/corrections` (`stack.ps1 viking-corrections exec -Service section-correction-service -Target web -- ls /corrections`). |
| `Next section-correction update check at <time>` / `... full rebuild at <time>` | When the next scheduled pass runs (UTC). | Nothing. |
| `Rebuild cron <cron> has no next occurrence and no CheckInterval is set.` | `Rebuild__Cron` never fires and `Rebuild__CheckInterval` is `0`: nothing is ever rebuilt on its own. | Fix the two settings in the run env ([Section correction](viking/server/deployment/corrections.rst)), then restart. |

## Identity

The service asks Identity which annotation contexts are assigned to it, at every rebuild and for `ListVolumes`.

| Message | Meaning | Fix |
|---|---|---|
| `warn:` `Identity assignments unavailable (attempt <a>/8); retrying in <delay>.` | Identity did not answer, or answered with a 5xx or a timeout. The service tries 8 times, waiting 2 s and doubling up to 60 s. Seen after a restart of Identity or the proxy (`The SSL connection could not be established`). | Nothing if a later attempt works. Repeated: [Update the Identity server safely](../how-to/update-the-identity-server-safely.md), **Troubleshooting**. |
| `fail:` `Startup section-correction rebuild failed; waiting for the next cron.` or `Scheduled section-correction rebuild failed.` | The pass could not start, usually because Identity failed 8 times. The exception below says why. Served sets stay as they were. | Fix Identity, then rebuild from the menu rather than wait for the cron. |
| An exception with `Response status code does not indicate success: 401 (Unauthorized)` or `400 (Bad Request)` | Identity refused the service's client secret. Not retried. | Check `VIKING_CORRECTIONS_CLIENT_SECRET` against the `correction` client in Identity ([Rotate a secret](../how-to/rotate-a-secret.md)). |
| `Identity returned no access_token.` | Identity answered the token request without a token. | As above. |
| `The correction service is not connected to Identity. Set the environment variables ...` | Identity settings missing. The service still serves the sets it has. | [Operate the section-correction service](../how-to/operate-the-section-correction-service.md), step 4. |

## Rebuild progress

A pass logs one block per volume and StosGroup. These lines are normal; the ones worth acting on are marked.

| Message | Meaning | Act? |
|---|---|---|
| `Rebuilding corrections for <database> / <StosGroup> (<n> context(s)) into /corrections/<database>` | One set starts. `(default)` is the VikingXML's default transform. | No |
| `Scale XY=<x> nm  Z=<z> nm` | The volume's scale, from the VikingXML. | Check it once for a new volume: a wrong scale gives shifts in the wrong units. |
| `Loading volume <VikingXML URL>` | Reading the volume and its `.stos` files. | No |
| `Damaged sections: <n> (<z list>).` or `Damaged sections: none listed under <folder>.` | The {term}`leaf sections <leaf section>` (`NonStosSectionNumbers`) from the volume's `VolumeData.xml`; the message calls them damaged. They get no shift of their own. | No |
| `Damaged sections: no VolumeData.xml in <folder>; building without them.` (also `could not read ...` and `... is not valid XML`) | The service cannot read the volume's `VolumeData.xml`, so leaf sections are fitted like the others. A torn or warped section can then pull its neighbours' maps. | Yes: make the file readable at that address ([Repair a volume's VolumeData XML](../how-to/repair-a-volumes-volumedata-xml.md)). |
| `<volume>: mosaic-only; publishing section corrections through the identity transform.` | The volume has no slice-to-volume transform; the set is built in section coordinates. | No |
| `<StosGroup>: <n> sections with annotations, newest edit <time>` | What the set would be built from. | No |
| `<StosGroup>: <n> sections changed but the newest edit (<time>) is within the 60 minute quiet period; waiting.` | Someone traced within the last `Rebuild__QuietMinutes`; the next check builds it. | No. To build now, use the menu. |
| `<StosGroup>: unchanged since the last publish (<time>); previews present. Use --force to rebuild.` (or `skipping.` or `wrote <n> missing previews.`) | Nothing changed; the set is kept. | Only if the `.stos` files were replaced by older ones: [Empty the transform cache](../how-to/empty-the-section-correction-services-transform-cache.md). |
| `<StosGroup>: rebuilding (<reason>)` | Building. The reasons: `forced`, `nothing published yet`, `<n> sections changed (<z list>)`, `builder version <a> -> <b>`, `damaged sections changed`, `min locations <a> -> <b>`, `lattice parameters changed`, `existing set predates the joint registration fit`, `published set has no section fingerprints` or `... no provenance`, `could not read existing manifest (<error>)`. | Only `could not read existing manifest`: the set folder was damaged; the rebuild replaces it. |
| `<StosGroup>: mapping mosaic → volume and solving the joint registration field` | Loading the annotations and fitting. | No |
| `<StosGroup>: <n> locations skipped (stos could not map them).` | Annotations that fall outside their section's transform. They are left out of the fit. | If it is a large share of the volume's locations, check the transform ([Check a registration with the mesh views](../how-to/check-a-registration-with-the-mesh-views.md)). |
| `<StosGroup>: no stos for section(s) <z list>; their annotations map through identity.` | Those sections have no transform in the group, so their annotations enter the fit unregistered. | Expected for sections left out of the registration. Otherwise the StosGroup is missing sections: [Remove or re-run a transform or StosGroup](../how-to/remove-or-re-run-a-transform-or-stosgroup.md). |
| `<StosGroup>: joint registration: <n> triples (<fit> fit, <held> held out), pin section <z>, pitch <p> nm` | The fit uses runs of three consecutive locations along each traced process; some are held out to score it. | No |
| `... spatial <s> ridge <r> pass <k>: ...` and `... held-out second difference median <a> nm (uncorrected <b> nm)` | Each candidate weighting and how straight it makes the held-out processes. Lower is straighter. | No |
| `joint registration: no process triples; publishing the identity` | No traced process spans three sections. The set holds no shift. | No, for a new volume. Trace first. |
| `joint registration: no candidate improves the held-out structures; publishing the identity` | No correction made held-out cells straighter, so none is applied. | No. It protects the data. If it persists on a well-traced volume, report it to the Viking owner. |
| `joint registration: <n> held-out triples is too few to choose the weights; using spatial <s> ridge <r>` | Few traced processes; default weights used. | No |
| `joint registration: <n> damaged sections, ...` and `the damaged-section shifts do not help; damaged sections get no shift` | How the leaf sections were handled. | No |
| `<StosGroup>: <n> structures, <t> process triples, spatial <s> ridge <r>, held-out second difference <a> -> <b> nm` (and `(identity published)`) | The summary: how much straighter held-out processes became. | Compare with earlier passes: a sudden worse `<b>` after a registration change is worth a look. |
| `<StosGroup>: writing quiver previews` | Drawing one preview image per section. | No |
| `<StosGroup>: left previous publish at <folder>.old` | The old set could not be deleted after the swap. The new set is served. | Delete the `.old` folder from inside the container when no rebuild runs. |
| `<StosGroup>: published <n> sections to /corrections/<database>/<StosGroup>` | The new set is live. Viking picks it up within 10 minutes. | No |
| `Manual rebuild of <target> (force=<True/False>) started.` or `refused: one is already running.` | A menu request. | No |

## Errors the service returns

Viking and the Export service see these as `Status(StatusCode="<code>", Detail="<detail>")`. Each request is logged
first as `<method> volume <volume> from <caller>`.

| Status: detail | Service log | Cause | Fix |
|---|---|---|---|
| `NotFound`: `no correction set '<volume>' '<StosGroup>'` | — | No published set for that volume and group. Viking reads it as "no correction". | A new volume: rebuild it. A group no context uses: [Remove a correction set no context uses](../how-to/remove-a-correction-set-no-context-uses.md). |
| `NotFound`: `no correction for section <z> in '<volume>' '<StosGroup>'` | — | The set has no map for that section (no traced cells there). | Nothing. |
| `Unavailable`: `Identity volume list unavailable: <error>` or `Identity volume list temporarily unavailable for '<volume>': <error>` | `Identity volume list failed.` | Identity did not answer. | [Identity](#identity). |
| `Unavailable`: `volume mapping temporarily unavailable for '<volume>': <error>` | `Volume load failed for '<volume>'.` with, for example, `Connection refused (<host>:443)` | The service could not read the volume's VikingXML or `.stos` files. | Open the VikingXML URL from the web host; check the tile and file server behind it. |
| `Unavailable`: `annotation database timed out for '<volume>'; retry shortly` | `Annotation SQL timeout loading structures for '<volume>'.` | The annotation database was slow or blocked. | Usually passes. Repeated: check the database server's load. |
| `FailedPrecondition`: `no annotation SQL mapping for '<volume>'` | — | `AnnotationConnections__<database>` is not set for this volume. | [Add a volume to the services](../how-to/add-a-volume-to-the-services.md), step 6. |
| `NotFound`: `no VikingXML endpoint for '<volume>'` | — | The volume's context in Identity has no VikingXML URL. | Give the context its VikingXML. |
| `PermissionDenied`: `RebuildVolume is only available from inside the service host.` | — | A rebuild was asked for from outside the container. | Use the menu inside the container. |
| `Unimplemented`: `This host has no rebuild runner.` | — | The process was built without the rebuild runner. | Use the published image. |
| `InvalidArgument`: `sections is empty`, `section <z> has no points`, `duplicate z <z>`, `structure_ids is empty`, `unknown correction mode <n>` | — | A client bug or an out-of-date client. | Note the client and its version and report it. |

## Viking

Viking asks the service which set is current every 10 minutes and downloads each section's map as it is shown. After
a failure it waits 30 seconds before asking again; **Corrections: Error** clears on the next success.

| Session-log line (`CorrectionShim: ...`) | Meaning | Fix |
|---|---|---|
| `Corrections available: service URL '<url>', database '<db>', IsAvailable=True.` | The context has a correction service and Viking will use it. | Nothing. |
| `Corrections unavailable: source set, service URL '(none)', database '(none)'.` | Identity gave this context no correction service (status bar **Corrections: None**). | Assign the context to the service: [Add a volume to the services](../how-to/add-a-volume-to-the-services.md), **Section corrections**. |
| `Section correction version check failed: <reason>` | The set list or rebuild status could not be read. **Corrections: Error**. | Look the `<reason>` up above. A connection error: `stack.ps1 viking-corrections status -Target web`. |
| `Section correction lattice download for z=<z> failed: <reason>` | One section's map could not be downloaded. | The same. |
| `Correction set for '<StosGroup>' changed ('<old>' to '<new>'); dropping cached lattices.` | A rebuild or a new service version was picked up. | Nothing. |
| `Lattice for z=<z>: <n> nodes in <ms> ms` or `none` | A section's map arrived; `none` means the set has no map there. | Nothing. |

## Exports

The Export service loads the volume's correction once per application start, for Morphology exports
([Corrected positions in exports](../explanation/corrected-positions-in-exports.md)). When it cannot, it falls back
to `Corrections:RootDirectory`, and then exports positions uncorrected. Uncorrected positions keep the registration
jogs in exported skeletons, which changes measured lengths and branch angles.

| Export log line | Cause | Fix |
|---|---|---|
| `Downloading residual field from <url> volume=<volume> stos=<StosGroup>` then `Loaded service residual field <volume>/<StosGroup> (<n> sections, pitch=<p>nm) from <url>` | Normal. | Nothing. |
| `Correction service cannot be used (<url>). Falling back to Corrections:RootDirectory.` | The exception after it says why: a `Status(...)` from the table above, or one of the next two rows. | Fix the cause, then recycle the Export pool so it loads again. |
| `No correction volume on <url> matches <hint>. Pass --correction-volume with the annotation database name from ListVolumes.` | The export could not tell which of the service's volumes it is. | Set `Corrections:VolumeName` to the annotation database name. |
| `No published correction set for volume '<volume>' StosGroup '<StosGroup>' on the correction service.` | The export's `Corrections:StosGroup` names a group with no set. | [Remove a correction set no context uses](../how-to/remove-a-correction-set-no-context-uses.md), **Troubleshooting**. |
| `Correction service cannot be used: no section lattices for '<volume>' '<StosGroup>' at <url>. ...` | The set exists but holds no section maps. | Rebuild the volume with `y` (force). |
| `Correction service cannot be used: invalid Corrections:ServiceUrl '<url>'.` | The setting is not an absolute URL. | Fix it and recycle the pool. |
| `Correction service omitted (Corrections:ServiceUrl empty). ...` and `Residual field: no published directory ...; leaving morphology uncorrected.` | Neither source is configured: exports are uncorrected. | Set `Corrections:ServiceUrl` if this volume should be corrected. |
| `No published correction set '<StosGroup>' under <dir>.` | The fallback folder has no set for that group. | As the row above. |
| `Morphology positions are exported uncorrected: Corrections:StosGroup is not set. ...` | No group configured. | [Remove a correction set no context uses](../how-to/remove-a-correction-set-no-context-uses.md), **Troubleshooting**. |
