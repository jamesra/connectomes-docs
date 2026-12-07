---
page-kind: how-to
sources:
  - Viking:Servers/GrpcAnnotationService/scripts/Deploy-AnnotationGrpc.ps1
  - Viking:Servers/GrpcAnnotationService/docker-compose.yml
  - Viking:Servers/GrpcAnnotationService/Program.cs
  - Viking:Servers/GrpcAnnotationService/Startup.cs
  - Viking:Servers/GrpcAnnotationService/config-template/build/docker-env-template.txt
  - Viking:Servers/GrpcAnnotationService/scripts/Start-AnnotationTestStack.ps1
  - Viking:.claude/rules/deploy-hosts.md
  - "D:/Docker/Builds/GrpcAnnotationService/RC1.env, RC2.env and rc1.https-only.override.yml on the dev box (not in git; key names only were read)"
  - "Read-only checks on the dev box, 2026-12-06: docker compose ls, docker ps, docker inspect, docker logs, Deploy-AnnotationGrpc.ps1 -Status and -WhatIf, curl.exe of https://localhost:5013/"
---

# Operate the dev box's gRPC annotation services for RC1 and RC2

Check, restart and redeploy the two gRPC annotation containers on the [dev box](../reference/host-layout.md#dev-box)
that serve the RC1 and RC2 annotation databases.

```{note}
The health checks below were run on the dev box on 2026-12-06. The restart and redeploy steps were **not** run
while writing this page; they follow `Deploy-AnnotationGrpc.ps1` and its compose file.
```

## What runs, and who uses it

Each volume has its own compose project, deployed from the Viking `dev` checkout by
`Servers\GrpcAnnotationService\scripts\Deploy-AnnotationGrpc.ps1`. Each one's settings are an env file in
`D:\Docker\Builds\GrpcAnnotationService\`, named after the volume.

| Volume (production database) | Compose project | Port | Env file |
|---|---|---|---|
| RC1 | `viking-annotation-rc1` | 5011 | `RC1.env` |
| RC2 | `viking-annotation-rc2` | 5013 | `RC2.env` |

The container is the project name followed by `-grpc-annotation-service-1`, for example
`viking-annotation-rc1-grpc-annotation-service-1`.

- **They write to the production databases.** RC1 and RC2 live on the lab's annotation SQL Server; the env file's
  connection string names it. A wrong write here changes traced cells that annotators and scientists rely on.
- **Annotators don't use them.** The released Viking talks to the WCF annotation service on the IIS host, so a
  restart here does not interrupt tracing.
- **VikingAU does.** VikingAU cannot use WCF, so remaps after a mosaic is replaced
  ([Replace a section's mosaic](replace-a-section-mosaic.md)) and headless position refreshes
  ([Refresh volume positions headless with VikingAU](refresh-volume-positions-headless-with-vikingau.md)) point
  their VikingXML endpoint at one of these ports.
- **No public name.** The dev box's proxy has no route to 5011 or 5013
  ([Which public names the dev box serves](../explanation/which-public-names-the-dev-box-serves.md)); they are
  reached on the dev box itself.
- **Tokens come from the working Identity.** The env file's `VIKING_IDENTITY_URL` is the issuer, and
  `IdentityServer__ClientId` with `VIKING_ANNOTATION_CLIENT_SECRET` is the introspection client registered there.
  Checking, registering and replacing that pair:
  [Register or replace the gRPC annotation introspection client](register-or-replace-the-grpc-annotation-introspection-client.md).
  Running VikingAU against these ports:
  [Point VikingAU at a dev box gRPC annotation service](point-vikingau-at-a-dev-box-grpc-annotation-service.md).

Two other annotation containers run on the dev box and are **not** RC1 or RC2. They belong to the {term}`test stack`
(compose project `annotation-test-stack`, started by `Start-AnnotationTestStack.ps1`):

- `annotation-test-stack-grpc-annotation-service-1` on `https://localhost:5019`, against `AnnotationTest` only.
  Until 2026-12-07 the test stack ran as project `viking-annotation`; a dev box keeps the old name,
  `viking-annotation-grpc-annotation-service-1`, until the script runs again and moves it.
- `viking-annotation-sql` on port 1433: a throwaway SQL Server with the test databases. It never holds RC1 or RC2.
  Tests and experiments go there, never to 5011 or 5013: [Run the servers locally](run-the-servers-locally.md).

The web host runs the `viking-annotation` stack with `stack.ps1` instead; that is a different deploy
([Deploy and update stacks](deploy-and-update-stacks.md)). Moving these two onto it is not a one-for-one move yet:
[Move a dev box service to its stack](move-a-dev-box-service-to-its-stack.md).

## Check that they answer

Every step in this section only reads.

1. List both projects with their health:

   ```powershell
   cd D:\src\git\Viking
   .\Servers\GrpcAnnotationService\scripts\Deploy-AnnotationGrpc.ps1 -Status
   ```

   ```text
   viking-annotation-rc1  [running(1)]
   viking-annotation-rc1-grpc-annotation-service-1  Up 14 hours  0.0.0.0:5011->443/tcp, [::]:5011->443/tcp
     Endpoint: https://localhost:5011/  Health: ready
   viking-annotation-rc2  [running(1)]
   viking-annotation-rc2-grpc-annotation-service-1  Up 14 hours  0.0.0.0:5013->443/tcp, [::]:5013->443/tcp
     Endpoint: https://localhost:5013/  Health: ready
   ```

   `ready` means an HTTPS `GET /` answered with the service's own text within 2 s. `not answering` means the
   container runs but the service does not (still starting, or failing: read the log, step 3). `stopped` means the
   container is not running. `-Status` lists every project named `viking-annotation-*`. Until the test stack moves to
   `annotation-test-stack` (Viking b39912e1, on the next `Start-AnnotationTestStack.ps1` run) its old project
   `viking-annotation` is listed too; that one is not a volume.

2. Ask one service yourself:

   ```powershell
   curl.exe -sk https://localhost:5013/
   ```

   ```text
   Communication with gRPC endpoints must be made through a gRPC client. To learn how to create a client, visit: https://go.microsoft.com/fwlink/?linkid=2086909
   ```

   `-k` is needed: both containers present the image's self-signed certificate (step 3). This answer needs no
   token, so it proves the service is up, not that it reaches SQL Server or Identity. Those faults show only on a
   real call, as lines in the log.

3. Read the log:

   ```powershell
   docker logs --since 1h viking-annotation-rc1-grpc-annotation-service-1
   ```

   At start, `SSL_CERT_PATH/SSL_KEY_PATH not found; HTTPS uses the image's development certificate.` is expected on
   the dev box. What the error lines mean (`<Operation> failed`, `<Operation> refused: <reason>`,
   `JWT authentication failed for gRPC request`): [Find the log line behind a reported
   failure](find-the-log-line-behind-a-failure.md).

4. See which build each one runs:

   ```powershell
   docker inspect viking-annotation-rc1-grpc-annotation-service-1 --format '{{.Created}} {{.Image}}'
   docker image ls viking-annotation
   ```

   The first line gives when the container was created and its image id. When that id is not the one
   `viking-annotation:latest` shows, the container runs an older build than the last one made on the dev box.

After Docker Desktop or Windows restarts, both come back by themselves (`unless-stopped`):
[Recover the dev box after a Docker Desktop or WSL restart](recover-the-dev-box-after-a-docker-desktop-or-wsl-restart.md).

## Restart one

A restart keeps the same container: same image, same mounts, same settings. It does not read a changed env file;
that takes a redeploy (next section).

1. Ask whoever runs VikingAU against that port whether a run is in progress. A restart cuts off a remap or
   position refresh halfway; wait for it to finish.
2. Restart:

   ```powershell
   docker restart viking-annotation-rc1-grpc-annotation-service-1
   ```

3. Repeat step 1 of the checks until it shows `ready`.

## Redeploy with a new build or changed settings

A redeploy builds `viking-annotation:latest` from the Viking checkout as it is now and recreates the container
from today's compose file and the env file (`docker compose up -d --build grpc-annotation-service`). It never
changes the database schema and never connects to the database itself.

Before you start:

- **Get the database owner's go-ahead.** The new build reads and writes the production database.
- **Read what changed** since the running container was built (its date from check 4):
  `git -C D:\src\git\Viking log --oneline --since <date> -- Servers/GrpcAnnotationService`.
- **Compare mounts.** A recreate uses today's compose file, so a mount that the running container has and the file
  no longer names is dropped. Compare `docker inspect <container> --format '{{json .Mounts}}'` with the `volumes:`
  of `Servers\GrpcAnnotationService\docker-compose.yml`.
- **One image tag for both.** Both projects run `viking-annotation:latest`. Rebuilding for RC2 doesn't change the
  running RC1, but RC1 gets the new build at its next recreate.
- **Always pass `-Environment Production -ConfirmProduction`** for RC1 and RC2. From Viking `dev` 7a4b2bd1 the
  script also refuses, whatever `-Environment` says, when the env file names a SQL server or Identity issuer other
  than the local test hosts. Older checkouts deploy against whatever database the env file names without asking.

Steps:

1. Preview. This prints the plan and checks the compose configuration (`docker compose config --quiet`), and
   starts nothing:

   ```powershell
   cd D:\src\git\Viking
   .\Servers\GrpcAnnotationService\scripts\Deploy-AnnotationGrpc.ps1 -Database RC2 -Environment Production -ConfirmProduction -WhatIf
   ```

   ```text
   Database     : RC2
   Environment  : Production
   Project      : viking-annotation-rc2
   Host port    : 5013 (HTTPS only, Viking endpoint https://localhost:5013)
   Env file     : D:\Docker\Builds\GrpcAnnotationService\RC2.env
   Compose variables:
     GRPC_ANNOTATION_HTTPS_PORT=5013
     GRPC_ANNOTATION_ENV_FILE=D:/Docker/Builds/GrpcAnnotationService/RC2.env
   From host settings (D:\Docker\Run\_host\host.env or the env file): ..., VIKING_IDENTITY_URL, VIKING_ANNOTATION_CLIENT_SECRET
   Compose configuration for viking-annotation-rc2 is valid.
   What if: Performing the operation "docker compose up -d --build grpc-annotation-service" on target "viking-annotation-rc2".
   ```

   Check that the port is the one the volume already has (a running project keeps its port) and that the env file
   is the volume's own.

2. If you change settings, back up the env file first
   (`Copy-Item RC2.env "RC2.env.bak-$(Get-Date -Format yyyyMMdd-HHmmss)"` in that folder), then edit it. Values are
   never printed by the script; don't paste them anywhere else.
3. Deploy: the same command without `-WhatIf`. It waits up to 120 s for the service to answer and ends with
   `viking-annotation-rc2 is running. Viking endpoint: https://localhost:5013/`.
4. Run the checks above, then ask the VikingAU user to repeat a read (a dry run) before any write.

RC1's project was first started with an extra file, `D:\Docker\Builds\GrpcAnnotationService\rc1.https-only.override.yml`,
which publishes only port 5011. The script does not pass it; today's compose file publishes only 5011 anyway, so
leaving it out changes nothing.

To add a volume, see [Set up a gRPC annotation service for a new or WCF-only volume](set-up-a-grpc-annotation-service-for-a-new-volume.md).
Every option of the script (`-Port`, `-SqlServer`, `-EnvFile`, `-Remove`):
[Annotation service (gRPC)](../reference/viking/server/deployment/annotation_grpc.rst), "One deployment per
annotation database".

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Refusing a Production deployment without -ConfirmProduction. Re-run with -Environment Production -ConfirmProduction.` | `-Environment Production` without the switch | Add `-ConfirmProduction` once you have the go-ahead. |
| `Refusing: <env file> reaches production (<host>). Re-run with -ConfirmProduction if that is intended.` | The env file names a production SQL server or Identity issuer (Viking `dev` 7a4b2bd1 and later) | Add `-Environment Production -ConfirmProduction` once you have the go-ahead. |
| `The env file still has placeholders for:` followed by key names, then `Fill in <file>, then re-run.` | A key still holds `REPLACE_WITH_...` | Fill in the named keys; the script never prints their values. |
| `Compose is missing:` `Identity issuer: ...` or `Introspection client secret: ...` | Neither `host.env`, the process nor the env file sets the issuer or the secret | Set `VIKING_IDENTITY_URL` and `VIKING_ANNOTATION_CLIENT_SECRET` in the env file. |
| `Port <n> is already in use on this host.` | `-Port` names a port another program listens on | Leave `-Port` out: a running project keeps its own port. |
| `viking-annotation-<db> did not answer on https://localhost:<port>/ within 120 s. Check: docker compose --project-name viking-annotation-<db> logs grpc-annotation-service` | The service started but does not serve `GET /` | Read that log. The container is left running for it. |
| `-Status` shows `Health: not answering` | Still starting, or failing at start (often a bad connection string or issuer) | `docker logs` of the container. |
| VikingAU fails with status `Unknown` | A server fault; the exception is in the log | [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md), step 4. |
| `JWT authentication failed for gRPC request` in the log | The caller's token is from another issuer or expired | Sign in again against the issuer in the env file's `VIKING_IDENTITY_URL`. |
