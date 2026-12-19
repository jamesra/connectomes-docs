---
page-kind: how-to
sources:
  - "Viking:Servers/GrpcAnnotationService/Startup.cs (reference tokens are introspected at the issuer; JWTs checked with its signing keys; introspection cache on by default)"
  - "Viking:Servers/GrpcSectionCorrectionService/IdentityAssignmentClient.cs (Identity assignments unavailable ... retrying; only network and 5xx failures retry)"
  - "Viking:Servers/GrpcSectionCorrectionService/CorrectionServiceCore.cs (Identity volume list unavailable)"
  - "Viking:Servers/GrpcSectionCorrectionService/CorrectionRebuildRunner.cs (Rebuild could not start)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Identity/AuthenticationManager.cs (the WCF service introspects each call's token at Identity)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/web.config (serviceAuthenticationManager on every AnnotateService endpoint)"
  - "Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/identity_client.py (a failed refresh keeps the known contexts; refresh every 600 s)"
  - "Sam2Trainer:annotation-gallery/server.py (identity unavailable)"
  - "Dev box:D:/Docker/Builds/IdentityServer/docker-compose.legacy.yml (ports 5001, 6001, 4001)"
  - "Read-only checks on the dev box, 2026-12-06: docker ps; for each running container the names of its Identity settings and the host they point at (values not read)"
---

# Plan a window for recreating the dev box's Identity

Recreate the working Identity on the [dev box](../reference/host-layout.md#dev-box) (`identity.codepharm.net`)
without losing anyone's edits: who loses what while it is down, what to do before, and the order to check the
services that depend on it afterwards.

The general plan around any window (choosing the hour, the notice, stop and start order for whole hosts) is
[Plan a maintenance window](plan-a-maintenance-window.md). The recreate itself, with its backup and rollback, is
[Update the Identity server safely](update-the-identity-server-safely.md). This page adds only what is particular to
Identity. Every command below runs on the dev box in PowerShell 7 and only reads.

```{note}
The table of who depends on Identity was read from the code and from the running containers' settings on
2026-12-06. Identity was not recreated to write this page, so the effects below are what the code does, not what
was observed.
```

## Why it matters

Every service that checks who a user is asks Identity, and the annotation services ask on each call. While Identity
is down, a save can be refused even though the annotation server and SQL Server are fine, and an annotator who keeps
tracing may lose the edits. A VikingAU run that writes can stop halfway through a section. The window exists so
nobody is tracing or running VikingAU when that happens.

## 1. Who loses what

A recreate (`docker-compose ... up -d`) replaces only `identityserver-identity-all-services-1`. For about 30 seconds
HTTPS on its three ports fails; if SQL Server is down it waits up to 15 minutes before it serves
([Update the Identity server safely](update-the-identity-server-safely.md), step 4).

| Who | What they lose while Identity is down | Afterwards |
|---|---|---|
| Annotators in Viking | New sign-ins fail (`Error: {text}` under the login page). Opening a volume needs Identity's permissions API (port 6001). The WCF annotation service on the IIS host sends each call's token to Identity, so from the code loads and saves can fail too (**Change not saved**). | Signed-in users stay signed in: their tokens are kept in the grants database. Not if the certificate changed: then everyone signs in again ([Moving the working Identity off the dev box](../explanation/moving-identity-off-the-dev-box.md)). |
| VikingAU runs against the [dev box gRPC services](operate-the-dev-boxs-grpc-annotation-services.md) (RC1, RC2) | Every call with a reference token is refused (`Unauthenticated`): the service cannot introspect it. A token checked in the last few minutes may still pass from the service's cache. A writing run stops between sections. | Works again once Identity answers. If Identity's API secret changed, every call stays refused until the services get the new value ([Register or replace the introspection client](register-or-replace-the-grpc-annotation-introspection-client.md#replace-the-introspection-secret)). |
| People who manage accounts | The management site (port 4001): invitations, password resets, grants and volume settings. | Nothing to redo. |
| Reviewers in the TEM and SEM galleries | New sign-ins answer `identity unavailable`. Reviewers already signed in carry on. | Nothing to redo. |
| The section-correction service on the dev box | Calls that need Identity's volume list fail with `Identity volume list unavailable: ...`. A rebuild that starts then fails with `Rebuild could not start: ...` after its retries. | A failed rebuild waits for the next run; rebuild by hand (step 5). |
| The segmentation servers on the dev box | Nothing at once: a failed refresh keeps the volumes they already knew (`Identity refresh of local contexts for <name> failed (...); keeping <n> known`). | The next refresh (every 10 minutes) picks the list up again. |

Not affected: the placeholder Identity on the web host (`viking-identity` stack), tiles, OData and exports.

## 2. Choose the kind of recreate

What else changes decides how wide the notice is:

| The recreate | Extra effect | Extra step |
|---|---|---|
| New build, same settings, same certificate | Only the gap above. | None. |
| A changed `IDENTITY_SERVER_API_SECRET` | The RC1 and RC2 gRPC services refuse every reference token until they are redeployed with the new value. | [Replace the secret](register-or-replace-the-grpc-annotation-introspection-client.md#replace-the-introspection-secret), with the database owner's go-ahead for the redeploys. |
| A new migration | Some migrations delete rows; a rollback needs the database backup. | [Update the Identity server safely](update-the-identity-server-safely.md), step 1. |
| A different certificate | Everyone signs in again. | Say so in the notice. |

## 3. Choose the time and tell people

Follow [Plan a maintenance window](plan-a-maintenance-window.md), steps 2 and 3, and also:

- **Avoid the correction rebuilds:** the full rebuild runs on Sunday at 02:00 UTC by default
  ([Operate the section-correction service](operate-the-section-correction-service.md), "When maps are rebuilt").
- **Ask whoever runs VikingAU on the dev box** whether a run is in progress or planned. None may run during the
  window.
- **The notice:** on the **Stops** line write "sign-in, the Identity management site, and loading and saving
  annotations for about a minute"; on **You need to** write "save your work and close Viking before the start". Add
  "everyone signs in again" when the certificate changes.

## 4. Before the recreate

1. Take the backups of [Update the Identity server safely](update-the-identity-server-safely.md), step 2.
2. Check that SQL Server answers. If it does not, Identity waits for it after the recreate and sign-in stays down
   for up to 15 minutes. Ask the database owner whether SQL Server work is planned for that time. The last start's
   wait line shows how long Identity waited then:

   ```powershell
   docker logs identityserver-identity-all-services-1 2>&1 | Select-String 'SQL Server is ready|Timed out' | Select-Object -Last 1
   ```

3. Save Identity's container log: the recreate starts a new container with an empty log. The apps' own log files
   in `D:\src\git\Viking\Servers\IdentityServer\logs\` stay.

   ```powershell
   docker logs identityserver-identity-all-services-1 *> "$env:TEMP\identity-before-$(Get-Date -Format yyyyMMdd-HHmm).log"
   ```

4. Run the checks of step 5 once now and note anything that already fails, so you don't chase it afterwards.
5. At the start time, check that nobody is still saving ([Plan a maintenance window](plan-a-maintenance-window.md),
   step 4).

Then recreate Identity as in [Update the Identity server safely](update-the-identity-server-safely.md), step 4.

## 5. Check the dependent services, in this order

Identity first, because every other service asks it. Then the services in the order of how many people use them:
annotators, VikingAU, then the background services. None of them needs a restart after a plain recreate; restart a
service only when it still fails five minutes after Identity answers.

1. **Identity.** Wait for `healthy`, then check the sign-in discovery document and the management site:

   ```powershell
   docker ps --filter name=identity-all-services --format '{{.Names}} {{.Status}}'
   Invoke-WebRequest https://identity.codepharm.net:5001/.well-known/openid-configuration -UseBasicParsing | Select-Object StatusCode
   Invoke-WebRequest https://identity.codepharm.net:4001/ -UseBasicParsing | Select-Object StatusCode
   ```

   Both must be `200`. Read the log as in [Update the Identity server safely](update-the-identity-server-safely.md),
   step 5: no `Deleting IdentityServer signing key`.
2. **Annotators.** Sign in to Viking, open one volume and load a section with annotations
   ([Connect to a volume](connect-to-a-volume.md)). This also proves the IIS annotation service can check tokens
   again.
3. **The dev box gRPC annotation services.** `Deploy-AnnotationGrpc.ps1 -Status` shows only that they run. Look for
   refused tokens since the recreate:

   ```powershell
   foreach ($c in 'viking-annotation-rc1-grpc-annotation-service-1', 'viking-annotation-rc2-grpc-annotation-service-1') {
       $c; docker logs --since 30m $c 2>&1 | Select-String 'authentication failed|Introspection' | Select-Object -Last 5
   }
   ```

   Lines from the gap itself are expected. If the API secret changed, run the pair check
   ([Register or replace the introspection client](register-or-replace-the-grpc-annotation-introspection-client.md),
   step 1): both must say `same`. Before the next VikingAU run, do its read-only run first
   ([Point VikingAU at a dev box gRPC annotation service](point-vikingau-at-a-dev-box-grpc-annotation-service.md),
   step 5).
4. **The section-correction service:**

   ```powershell
   docker logs --since 30m viking-section-correction-service-1 2>&1 | Select-String 'Identity|Rebuild could not start' | Select-Object -Last 10
   ```

   If a rebuild could not start in the window, rebuild that volume by hand
   ([Operate the section-correction service](operate-the-section-correction-service.md), step 3).
5. **The segmentation servers.** Within 10 minutes each logs `Segmentation service <name> is local to <n> annotation
   context(s)` again:

   ```powershell
   docker logs --since 30m viking-segmentation-latest-1 2>&1 | Select-String 'Identity refresh|is local to' | Select-Object -Last 3
   ```

   Repeat for each `viking-segmentation-*` container `docker ps` lists.
6. **The galleries.** Sign in to one gallery
   ([Operate the training container and the galleries](operate-the-training-container-and-the-galleries.md), "Check
   them").
7. Post the all-clear in the notice's thread ([Tell users about a change](tell-users-about-a-change.md), step 3).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| An annotator reports **Change not saved** from the window | A save went to the WCF service while Identity could not check the token. | Reload the section, check whether the change is there, make it again if not ([Viking error messages](../reference/viking-error-messages.md)). |
| Everyone must sign in again | Identity started with another certificate than the one its keys were wrapped with. | Expected after a certificate change; otherwise [Update the Identity server safely](update-the-identity-server-safely.md), troubleshooting. |
| VikingAU fails with status `Unauthenticated` after the window; Viking works | The gRPC service's introspection pair no longer matches Identity. | [Register or replace the introspection client](register-or-replace-the-grpc-annotation-introspection-client.md), step 1. |
| `Identity assignments unavailable (attempt <n>/<max>); retrying in <delay>.` in the correction log after Identity is back | It is still retrying. | Wait for the last attempt; then step 5.4. |
| `Identity refresh of local contexts for <name> failed (...); keeping <n> known` keeps coming after Identity is back | The segmentation server cannot reach Identity's port 6001. | `Test-NetConnection identity.codepharm.net -Port 6001` must show `TcpTestSucceeded : True`; then [Operate the segmentation server](operate-the-segmentation-server.md). |
| `ERROR: Timed out after 900s waiting for SQL Server at <host>:<port>` in the Identity log | SQL Server was down during the recreate. | Fix SQL Server, then `docker restart identityserver-identity-all-services-1`. |
