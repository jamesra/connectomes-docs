---
page-kind: how-to
sources:
  - "Viking:Servers/GrpcAnnotationService/Services/AnnotationRpc.cs (Failure: RpcException logged at Debug '<Operation> refused: <Status>'; ArgumentException at Warning '<Operation> refused: <Reason>' -> InvalidArgument; SQL error 50000 at Warning '<Operation> refused by the database: <Reason>' -> FailedPrecondition; cancellation at Debug -> Cancelled with the operation as detail; anything else at Error '<Operation> failed' -> Unknown with the operation as detail)"
  - "Viking:Servers/GrpcAnnotationService/Services/LocationService.cs, StructureService.cs, StructureTypeService.cs, PermittedStructureLinksService.cs, MetaDataService.cs (every RPC's catch calls AnnotationRpc.Failure with nameof(<RPC>), except GetLocationByID, GetStructureTypeByID and the two change-log RPCs; BeginTransactionAsync in CreateLocation, location Update, CreateStructure and structure Update; NotFound, AlreadyExists, FailedPrecondition, Unimplemented details)"
  - "Viking:Servers/GrpcAnnotationService/Startup.cs (scope policy: every service requires the claim scope=Viking.Annotation; JwtBearer OnAuthenticationFailed 'JWT authentication failed for gRPC request', OnChallenge 'JWT challenge on {Path}. Authorization header present: {HasBearer}'; reference tokens forwarded to the introspection scheme; EnableDetailedErrors only in DEBUG builds)"
  - "Viking:Servers/GrpcAnnotationService/appsettings.json (LogLevel Default Information, Microsoft Warning); appsettings.Development.json (Default Debug)"
  - "Viking:Servers/GrpcAnnotationService/docker-compose.yml (ASPNETCORE_ENVIRONMENT defaults to Production; Development turns on EF sensitive-data logging)"
  - "Viking:Clients/WebAnnotationModel.gRPC/ServerLoadErrors.cs (the gRPC Viking client's one-line messages per status)"
  - "Viking:Clients/VikingAU/Program.cs, Viking:Clients/Viking.Tokens/BearerTokenUtils.cs (VikingAU checks volume permissions with Identity before any gRPC call: 'Authentication failed: ...', 'User does not have permissions in volume', 'Review rights are required on the volume.')"
  - "gRPC_Protos:Annotation/Location.proto, Structure.proto, StructureType.proto, PermittedStructureLinks.proto, AnnotationMetaData.proto (package Viking.AnnotationServiceTypes.gRPC.V1, service and RPC names)"
  - "Dev box 2026-12-07, read-only: docker logs of viking-annotation-rc1-grpc-annotation-service-1, viking-annotation-rc2-grpc-annotation-service-1 and the test stack's viking-annotation-grpc-annotation-service-1 (image .NET 10.0.15). Example lines are from the test stack (AnnotationTest database) and the RC1 container's JWT lines with the issuer names replaced."
---

(read-grpc-annotation-log)=

# Read the gRPC annotation service's log for one user report

Find the lines in a {term}`gRPC` annotation service's log that belong to one failed call, and tell a refused edit from a
rejected token and from a server fault.

The gRPC annotation service writes traced locations, links and structures to a volume's annotation database for
VikingAU (remaps after a mosaic is replaced, headless position refreshes) and for the gRPC Viking client. When one of
them reports a failure, the log says whether the database refused the change on purpose (the annotations are
unchanged and correct), the caller's token was not accepted (nothing was written), or the server failed partway.
That decides whether a remap or refresh can simply be run again or whether someone must check the cells it touched.

Where this fits: [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md) picks the
service; this page reads the gRPC annotation service's lines in depth. The released Viking talks to the WCF
annotation server on the IIS host instead: for a failed save in Viking, use [Check the IIS host's
health](check-the-iis-host.md).

Every step reads only. Nothing here restarts or changes a container.

(read-grpc-annotation-log-facts)=

## 1. Get the facts from the person who saw it

- **The exact message.** VikingAU prints the gRPC status and detail, for example
  `Status(StatusCode="FailedPrecondition", Detail="...")`. The gRPC Viking client shows one line, for example
  `Section 181: annotations did not load. Server error: Location ID 4 not found.`
- **The time**, with their time zone. The service logs in UTC
  ([Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md), step 1, converts it).
- **Which service**: the volume, and the port or address in the VikingXML they ran against (5011 or 5013 on the dev
  box, or the web host's `viking-annotation` stack).
- **What they were doing** (remap, position refresh, a merge, a split, a link) and any location or structure IDs
  the tool printed.

The log does not name the caller, so you match a call by time, the RPC and the IDs in its detail.

```{note}
Some failures never reach the service. VikingAU checks the user's rights on the volume with Identity before its
first call, and stops with `Authentication failed: User does not have permissions in volume` or
`Authentication failed: Review rights are required on the volume. User has: ...`. Those leave no line here; grant
the right in [Manage users and permissions](manage-users-and-permissions.md). A `could not be reached` or
`Unavailable` message also leaves none: the service is down or unreachable
([Operate the dev box's gRPC annotation services](operate-the-dev-boxs-grpc-annotation-services.md), "Check that
they answer").
```

(read-grpc-annotation-log-save)=

## 2. Save the log window

A recreated container starts with an empty log, so save twenty minutes around the reported time first.

On the [dev box](../reference/host-layout.md#dev-box) (PowerShell 7), for RC1:

% check: skip runs on the dev box
```powershell
docker logs --timestamps --since 2026-12-06T15:30:00Z --until 2026-12-06T15:50:00Z viking-annotation-rc1-grpc-annotation-service-1 *> grpc-report.log
```

The containers there are `viking-annotation-rc1-grpc-annotation-service-1` (port 5011) and
`viking-annotation-rc2-grpc-annotation-service-1` (port 5013); the test stack's container serves only the test
database ([Operate the dev box's gRPC annotation services](operate-the-dev-boxs-grpc-annotation-services.md)).

On the web host, find the container with `stack.ps1 viking-annotation ps -Target web`, then on the host:

% check: skip runs on the web host
```bash
docker logs --timestamps --since 2026-12-06T15:30:00Z --until 2026-12-06T15:50:00Z <container> > grpc-report.log 2>&1
```

Keep the file out of git and shared folders: exception text can hold database and host names.

(read-grpc-annotation-log-what-is-logged)=

## 3. Know what the log holds

Each entry is a header line and one or more indented lines:

% check: skip lines from the service's log, not a command
```text
2026-12-06T06:43:28.603280195Z info: Grpc.AspNetCore.Server.ServerCallHandler[7]
2026-12-06T06:43:28.603305190Z       Error status code 'NotFound' with detail 'Location ID 4 not found' raised.
```

The header is `<UTC time> <level>: <logger>[<event id>]`. The service's own loggers are `gRPCAnnotationService.<Service>`
(`LocationService`, `StructureService`, `StructureTypeService`, `PermittedStructureLinksService`,
`MetaDataService`) and `gRPCAnnotationService.Startup` (sign-in checks).

The service logs at `Information` and the framework (`Microsoft.*`) only at `Warning`. So:

| Logged | Not logged |
|---|---|
| Every call that ended with a status other than OK: the `ServerCallHandler[7]` line above, with the status and detail the client got. It does **not** name the RPC. | Calls that succeeded. There is no access log. |
| Server faults, at `fail:` with the exception. | Refusals the service raises itself (`NotFound`, most `InvalidArgument`): only the `[7]` line, because the service's own line for them is at `Debug`. |
| Rejected JWTs and calls without a token, at `warn:` (step 5). | Tokens refused by introspection, and tokens without the `Viking.Annotation` scope: the framework logs those at `Information`, which is hidden. |
| `warn: Microsoft.EntityFrameworkCore.Database.Transaction[30004]` `Savepoints are disabled because Multiple Active Result Sets (MARS) is enabled.` | |

The last line is not a fault. It is written at least once for every write that runs in a transaction
(`CreateLocation`, a location `Update`, `CreateStructure`, a structure `Update`), so it shows that a write reached the
database at that second. Filter it out when reading for errors (step 4).

`ASPNETCORE_ENVIRONMENT=Development` would turn on `Debug` lines, but it also logs SQL parameter values (traced
coordinates, user names) and needs the container recreated: that is a change for the service's owner, not part of
reading a report.

(read-grpc-annotation-log-find)=

## 4. Find the call

List every error and warning in the window with the line after it, without the transaction notices:

% check: skip runs where the saved log is
```powershell
Select-String -Path grpc-report.log -Pattern ' (fail|crit): | warn: gRPCAnnotationService|ServerCallHandler\[[67]\]' -Context 0,2
```

On the web host: `grep -nE -A2 ' (fail|crit): | warn: gRPCAnnotationService|ServerCallHandler\[[67]\]' grpc-report.log`.

Then match the report:

1. **By status and detail.** The `[7]` line carries the exact `StatusCode` and `Detail` the client printed.
2. **By time.** A VikingAU run makes many calls a second; take the `[7]` line within a second of the client's
   message. Its time is when the service answered.
3. **By the line before it.** For a fault or a refusal with a reason, the service's own line (`fail:` or `warn:`
   from `gRPCAnnotationService.<Service>`) comes just before the `[7]` line and names the RPC.

Lines of concurrent calls interleave, so match the pair by the RPC name in the service's line and the same detail in
the `[7]` line.

(read-grpc-annotation-log-read)=

## 5. Read the lines by the status the client got

| Client status (detail) | Lines in the log | What happened | Next |
|---|---|---|---|
| `Unknown` (detail: the RPC name, e.g. `Update`) | `fail: gRPCAnnotationService.<Service>[0]` `<RPC> failed` and an exception, then `[7]` `Error status code 'Unknown' with detail '<RPC>' raised.` | A server fault. The batch writes (`CreateLocation`, `CreateStructure`, both `Update`s) run in one transaction, so a fault before the commit leaves nothing written; a fault while the answer is read back afterwards leaves the write in place. | Read the exception's first line (below). |
| `Unknown` (detail: `Exception was thrown by handler.`) | `fail: Grpc.AspNetCore.Server.ServerCallHandler[6]` `Error when executing service method '<RPC>'.` and an exception | A fault in `GetLocationByID` or `GetStructureTypeByID`, the two reads without the service's own error handling. | As above. |
| `InvalidArgument` (a reason) | `warn: ...` `<RPC> refused: <reason>`, then `[7]` | The request's shape was refused, for example a circle sent without its volume circle. Nothing was written. | A client or data problem: report the reason and the IDs to the tool's owner. |
| `InvalidArgument` (a reason) | `[7]` only | A check in the service refused it, for example `A location is required`. | As above. |
| `FailedPrecondition` (a reason) | `warn: ...` `<RPC> refused by the database: <reason>`, then `[7]` | The database refused on purpose (a merge, split or reciprocal link its rules forbid). Nothing was written. | Not a fault. The reason says which rule. |
| `FailedPrecondition` (`Structure link <a> -> <b> is not permitted: ...`) | `[7]` only | The two structure types may not be linked ([Structure types and links](../reference/structure-types-and-links.md)). | Not a fault. |
| `NotFound` (`Location ID <n> not found`, `Structure ID <n> not found`, `No link between locations <a> and <b>`, `Structure not found: <n>`) | `[7]` only | The ID does not exist now: someone deleted or merged it, or the tool works from an old copy. | Read the cell's history: [Read a cell's history](read-a-cells-history-who-changed-what-and-when.md). |
| `AlreadyExists` | `[7]` only | A permitted-link rule with that pair exists already; the stored row is unchanged. | Not a fault. |
| `Unimplemented` (`GetLocationChangeLog requires ...`, `GetStructureChangeLog needs ...`) | `[7]` only | The change-log calls are not implemented in the gRPC service. | Use the database's history instead ([Read a cell's history](read-a-cells-history-who-changed-what-and-when.md)). |
| `Cancelled` (the RPC name) | `[7]` only | The client stopped waiting: its deadline passed or it was stopped. | Not a server fault. Many in a row: look for slow SQL Server (`fail:` lines just before). |
| `Unauthenticated` | `warn: gRPCAnnotationService.Startup[0]` `JWT authentication failed for gRPC request` and an `IDX...` exception, then `JWT challenge on /<package>.<Service>/<RPC>. Authorization header present: True` | The token is a JWT the service rejected: expired, from another Identity, or signed with a key Identity no longer publishes. | The `IDX` number decides: [Troubleshoot Identity sign-in failures by log line](troubleshoot-identity-sign-in-failures-by-log-line.md#tokens-refused-by-a-service). |
| `Unauthenticated` | `JWT challenge on <path>. Authorization header present: False` only | No token was sent. | The tool is not signed in. |
| `Unauthenticated` | Nothing | A reference token that introspection refused: wrong introspection pair, or Identity answered `active: false`. | Identity's log at the same minute; [Register or replace the gRPC annotation introspection client](register-or-replace-the-grpc-annotation-introspection-client.md). |
| `PermissionDenied` | Nothing | The token is valid but does not carry the `Viking.Annotation` scope. | The program asks Identity for the wrong scope: report to its owner. |

A rejected JWT on the dev box's RC1 service looked like this (issuer names replaced):

% check: skip lines from the service's log, not a command
```text
2026-11-19T07:14:11.542402265Z warn: gRPCAnnotationService.Startup[0]
2026-11-19T07:14:11.542443022Z       JWT authentication failed for gRPC request
2026-11-19T07:14:11.542447591Z       Microsoft.IdentityModel.Tokens.SecurityTokenInvalidIssuerException: IDX10205: Issuer validation failed. Issuer: 'https://host.docker.internal:5020'. Did not match: ... 'https://identity.<domain>:5001/'.
2026-11-19T07:14:11.546432885Z warn: gRPCAnnotationService.Startup[0]
2026-11-19T07:14:11.546467200Z       JWT challenge on /Viking.AnnotationServiceTypes.gRPC.V1.AnnotateStructureTypes/GetStructureTypes. Authorization header present: True
```

A token from the local test Identity was sent to the RC1 service: point the tool at the Identity named in the
service's `VIKING_IDENTITY_URL` ([Point VikingAU at a dev box gRPC annotation service
safely](point-vikingau-at-a-dev-box-grpc-annotation-service.md)).

(read-grpc-annotation-log-faults)=

### Reading a fault's exception

After `<RPC> failed`, the first indented line names the exception. The usual ones:

| First line of the exception | Meaning |
|---|---|
| `Microsoft.Data.SqlClient.SqlException` with `A network-related or instance-specific error occurred while establishing a connection to SQL Server` | The service cannot reach the annotation SQL Server. Every call fails until it is back. |
| `Microsoft.Data.SqlClient.SqlException` with `Execution Timeout Expired` | A query ran longer than its limit: a large region, or locks held by another writer. |
| `Microsoft.Data.SqlClient.SqlException` with `was deadlocked on lock resources with another process` | Two writers collided; SQL Server cancelled this one. Running the step again is safe. |
| `Microsoft.EntityFrameworkCore.DbUpdateException` | A save failed; the inner `SqlException` lines below it say why. |

For a remap or a position refresh, find out from the tool's output which section failed, fix the cause, and run
that section again; then check its cells as the tool's page says
([Replace a section's mosaic](replace-a-section-mosaic.md), [Refresh volume positions headless with
VikingAU](refresh-volume-positions-headless-with-vikingau.md)).

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| No `[7]` line at the reported time, and the client printed a status | Wrong container (another volume or the test stack), or the time was read in local time | Check the VikingXML's endpoint port against step 2; convert the time to UTC. |
| The window is empty | The container was recreated after the report | Use a log saved before the restart, if any ([Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md), the note at the top). |
| Hundreds of `Savepoints are disabled ...` lines | Normal: one or more per write | Use the filter in step 4. |
| `Storing keys in a directory '/root/.aspnet/DataProtection-Keys' that may not be persisted` and `No XML encryptor configured` at start | Normal at every start; the service keeps no cookies or protected data | None. |
| `SSL_CERT_PATH/SSL_KEY_PATH not found; HTTPS uses the image's development certificate.` | Normal on the dev box | None ([Operate the dev box's gRPC annotation services](operate-the-dev-boxs-grpc-annotation-services.md)). |

## Related

- [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md): every service's log, and how
  long each is kept.
- [Read a container's logs and find why it restarted](read-a-containers-logs-and-find-why-it-restarted.md): when the
  container itself stopped.
