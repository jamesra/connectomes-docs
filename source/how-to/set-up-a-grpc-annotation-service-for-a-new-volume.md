---
page-kind: how-to
sources:
  - "Viking:Servers/GrpcAnnotationService/scripts/Deploy-AnnotationGrpc.ps1 (dev 7a4b2bd1: port choice, env file from the template, placeholder check, production refusal, -WhatIf)"
  - Viking:Servers/GrpcAnnotationService/config-template/build/docker-env-template.txt
  - Viking:Servers/GrpcAnnotationService/docker-compose.yml
  - "Viking:Servers/GrpcAnnotationService/Startup.cs (issuer from VIKING_IDENTITY_URL; introspection with IdentityServer__ClientId and VIKING_ANNOTATION_CLIENT_SECRET)"
  - "Viking:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql (DBVersion table)"
  - "Read-only checks on the dev box, 2026-12-06: Deploy-AnnotationGrpc.ps1 -Database RPC1 -SqlServer <placeholder> -Environment Production -ConfirmProduction -WhatIf (no env file written); file names in D:/Docker/Builds/GrpcAnnotationService; key names of D:/Docker/Run/_host/host.env"
---

# Set up a gRPC annotation service for a new or WCF-only volume

Give a volume that only the WCF annotation service serves today its own gRPC annotation service on the
[dev box](../reference/host-layout.md#dev-box), so {term}`VikingAU` can remap or refresh its annotations: env file,
port, the Identity pair, a VikingXML copy, and the checks, end to end.

```{warning}
The new service reads and writes the volume's **production** annotation database: the traced cells, synapses and
links scientists rely on. The database owner says yes before the first real deploy and before any VikingAU write.
Only the `-WhatIf` preview below was run while this page was written; the deploy steps follow
`Deploy-AnnotationGrpc.ps1` at Viking `dev` 7a4b2bd1.
```

The service does not replace WCF. Annotators keep using the released Viking through the IIS host; both reach the
same database. Running the two existing services (RC1, RC2) is on
[Operate the dev box's gRPC annotation services](operate-the-dev-boxs-grpc-annotation-services.md); every option
of the script is in [Annotation service (gRPC)](../reference/viking/server/deployment/annotation_grpc.rst), "One
deployment per annotation database".

## Before you start

- **The volume is published and in Identity**: it opens in Viking, and you have **Review** rights on it (VikingAU
  asks for them on every verb). [Add a volume to the services](add-a-volume-to-the-services.md),
  [Manage users and permissions](manage-users-and-permissions.md).
- **The database's schema is current.** The service is built against the latest annotation schema; an older
  database answers real calls with `Invalid column name '<name>'`. Check it as in [Check a volume's annotation schema
  version before publishing it](check-a-volumes-annotation-schema-version-before-publishing-it.md); the database
  owner deploys missing steps, you don't.
- **A SQL login for the database**, from the database owner. You type it into the env file in an editor; it never
  goes on a command line or into chat.
- **Work in PowerShell 7 on the dev box**, in the Viking checkout on `dev`:
  `cd D:\src\git\Viking; git pull`.

Below, `<VOL>` is the annotation database's name, for example `RPC1`, and `<sql-host>` the SQL Server as a
connection string writes it (`host,1433`).

## 1. Preview

Nothing is written; the script prints the plan and the keys you will fill in:

```powershell
.\Servers\GrpcAnnotationService\scripts\Deploy-AnnotationGrpc.ps1 -Database <VOL> -SqlServer "<sql-host>,1433" -Environment Production -ConfirmProduction -WhatIf
```

```text
Database     : RPC1
Environment  : Production
Project      : viking-annotation-rpc1
Host port    : 5012 (HTTPS only, Viking endpoint https://localhost:5012)
Env file     : D:\Docker\Builds\GrpcAnnotationService\RPC1.env
What if: Performing the operation "Create env file from docker-env-template.txt" on target "D:\Docker\Builds\GrpcAnnotationService\RPC1.env".
Fill in these keys in the env file, then re-run:
  ConnectionStrings__AnnotationConnection
  VIKING_ANNOTATION_CLIENT_SECRET
```

A checkout older than Viking `dev` 40f6e6bb has `REPLACE_WITH_INTROSPECTION_CLIENT_ID` in the template; update the
checkout first.

Check:

- **Project** is `viking-annotation-<vol>` in lower case and no such project exists yet (`-Status`).
- **Host port** is new. A new project takes the first free port from 5011 up, skipping 5019 and 5020 (the
  {term}`test stack`); it is decided by what listens at that moment. Once the project runs it keeps that port.
  Write it down: the VikingXML copy (step 5) names it.
- **`-Environment Production`** makes the env file's Identity block the working Identity
  (`https://identity.codepharm.net:5001/`). Without it the file gets the test stack's throwaway Identity, and every
  real token is refused.

## 2. Create the env file

The same command without `-WhatIf`. It only writes
`D:\Docker\Builds\GrpcAnnotationService\<VOL>.env` from the template, with the database name and server filled in,
then stops and lists the keys still to fill. It starts nothing and does not connect to the database.

```powershell
.\Servers\GrpcAnnotationService\scripts\Deploy-AnnotationGrpc.ps1 -Database <VOL> -SqlServer "<sql-host>,1433" -Environment Production -ConfirmProduction
```

An existing env file is never rewritten; to start again, rename it first.

## 3. Fill in the SQL login

Open the env file in an editor (not `Get-Content`: it holds secrets). On the
`ConnectionStrings__AnnotationConnection=` line, replace the template's `User ID=sa` and the `REPLACE_WITH_...`
password with the login the database owner gave you. Keep `Database=<VOL>`, `MultipleActiveResultSets=true` and
`TrustServerCertificate=True`. SQL authentication is needed: the container runs Linux and cannot use Windows logins.

## 4. Write the Identity pair

The service checks each token with Identity's introspection endpoint as the API resource `Viking.Annotation`, using
Identity's own API secret. Copy it without showing it:
[Register or replace the introspection client](register-or-replace-the-grpc-annotation-introspection-client.md),
step 2, items 1 and 2, with `$v = '<VOL>'`. That writes both `IdentityServer__ClientId=Viking.Annotation` and
`VIKING_ANNOTATION_CLIENT_SECRET`, whatever the template put there. Don't generate a new value: Identity would not
know it.

Then check the pair: run step 1 of that page with `'<VOL>'` in its `foreach` list. The line must say
`ClientId Viking.Annotation; secret same`.

## 5. Preview again

```powershell
.\Servers\GrpcAnnotationService\scripts\Deploy-AnnotationGrpc.ps1 -Database <VOL> -Environment Production -ConfirmProduction -WhatIf
```

It must now get past the env file and end with `Compose configuration for viking-annotation-<vol> is valid.` and
`What if: Performing the operation "docker compose up -d --build grpc-annotation-service" ...`. Errors at this
point are in the troubleshooting table.

## 6. Deploy, with the database owner's yes

Send the database owner the step 5 output and the volume name, and wait for their yes. Then run the step 5 command
without `-WhatIf`. It builds `viking-annotation:latest` from the checkout, starts the project, waits up to 120 s and
ends with `viking-annotation-<vol> is running. Viking endpoint: https://localhost:<port>/`.

The image tag is shared: the build also becomes what RC1 and RC2 run at their next recreate
([Operate the dev box's gRPC annotation services](operate-the-dev-boxs-grpc-annotation-services.md), "Redeploy").

Check it, as on that page, "Check that they answer": `-Status` shows `Health: ready` for the new project, and its log
has no error lines.

## 7. Point VikingAU at it

Follow [Point VikingAU at a dev box gRPC annotation service](point-vikingau-at-a-dev-box-grpc-annotation-service.md)
with this volume's published VikingXML (the address Viking opens) and `https://localhost:<port>/` from step 1 as the
endpoint. Its step 5, a read-only run, is the end-to-end check: certificate, sign-in, Review rights and the database.
Nothing writes before the database owner's yes on that page.

## Remove it again

When the volume no longer needs VikingAU, stop the project (its env file stays; delete that by hand if nobody needs
it):

```powershell
.\Servers\GrpcAnnotationService\scripts\Deploy-AnnotationGrpc.ps1 -Database <VOL> -Remove -Environment Production -ConfirmProduction -WhatIf
```

Then the same without `-WhatIf`.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Refusing a Production deployment without -ConfirmProduction. Re-run with -Environment Production -ConfirmProduction.` | `-Environment Production` alone. | Add `-ConfirmProduction`. |
| `Refusing: <env file> reaches production (SQL server <host>, Identity issuer <host>). Re-run with -ConfirmProduction if that is intended.` | The env file names a real SQL server or Identity, and the switch is missing. | Add `-Environment Production -ConfirmProduction` once the database owner agreed. |
| `The env file still has placeholders for:` then key names, then `Fill in <file>, then re-run.` | A key still holds `REPLACE_WITH_...`. | Step 3 for the connection string, step 4 for the Identity keys. |
| `Compose is missing:` `Introspection client secret: ...` | No `VIKING_ANNOTATION_CLIENT_SECRET` line. | Step 4. |
| `Port <n> is already in use on this host.` | `-Port` names a port something else listens on. | Leave `-Port` out. |
| `EnvFile must be outside the repo (<repo>): it holds credentials.` | `-EnvFile` points into the Viking checkout. | Leave `-EnvFile` out, or name a file under `D:\Docker\Builds\GrpcAnnotationService\`. |
| `viking-annotation-<vol> did not answer on https://localhost:<port>/ within 120 s. ...` | The service failed at start, often a wrong connection string. | `docker compose --project-name viking-annotation-<vol> logs grpc-annotation-service`, then step 3. |
| `The "<name>" variable is not set. Defaulting to a blank string.` when the container starts, then a SQL login failure in its log | The SQL password in the connection string contains `$`; compose reads the env file's `$name` as a variable and drops it. | Put the whole value in single quotes: `ConnectionStrings__AnnotationConnection='...;Password=ab$cd;...'`. |
| `Invalid column name '<name>'` in the service log on the first VikingAU run | The database's schema is behind the service. | Stop; the database owner deploys the missing DBVersion steps. |
| VikingAU fails with status `Unauthenticated` | The Identity pair is wrong, or the env file has the test Identity. | Step 4; if `VIKING_IDENTITY_URL` names `host.docker.internal`, the file was made without `-Environment Production`: rename it and start at step 2. |
