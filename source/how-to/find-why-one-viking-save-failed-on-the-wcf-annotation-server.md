---
page-kind: how-to
sources:
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/web.config (customBinding BinaryHTTPS over HTTPS; serviceActivations service.svc and Annotate.svc; aspNetCompatibilityEnabled; serviceDebug includeExceptionDetailInFaults; serviceSecurityAudit to the Application log, Failure; traceFailedRequests for status 500)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/AnnotateService.cs (operations rethrow their exceptions, which WCF returns as faults; DemandWritePermissions: Write, Annotate, Modify or Review; ArgumentException messages of CreateLocationLink and DeleteLocationLink)"
  - "Viking-Net4.8:Servers/AnnotationService/AnnotationService/Identity/RoleAuthorizationManager.cs, JwtMessageInspector.cs, IdentityLog.cs, IdentityValidator.cs (token refusals to the Application log from Net4.8 90743b67; 'Username and password are required.')"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/AnnotationOverlay.cs (the Change not saved dialog and its Details)"
  - "Viking-Net4.8:Clients/WebAnnotationModel/Store/StoreBaseWithIndexKey.cs (FaultException: 'The server rejected the update:'; other exceptions: 'An error occurred during the update:')"
  - "IIS host, read-only over its admin share, 2026-12-07: the W3C log lines for /<volume>/Annotation on 2026-12-06 (method, path, status, no User-Agent; counted, no addresses copied), the Failed Request Tracing folder (file count, dates, the module that set status 500), and the AnnotationService.dll product version. Nothing was changed. The Application event log could not be read from outside the host (RPC unavailable; the .evtx file is locked), so step 4 follows Microsoft's documentation and the code."
  - "Microsoft Learn: ASP.NET health monitoring event 1309, event code 3005 (fields of the message)"
  - "Microsoft Learn: Event Logging in WCF; WebHostFailedToProcessRequest; <serviceSecurityAudit> (source ServiceModel Audit, categories MessageAuthentication and ServiceAuthorization)"
---

(wcf-save-failed)=

# Find why one Viking save failed on the WCF annotation server

Go from an annotator's **Change not saved** report to the reason, through the WCF annotation server's line in the
IIS log and, when there is one, its entry in the IIS host's Application event log.

Each save is a traced location, link or structure that should now be in the volume's database. A save that failed
is missing tissue in a cell's reconstruction, or a synapse missing from its circuit, until someone redoes it. The
reason decides who acts: the annotator (no write permission, a link the server refuses), the operator (a broken
deploy, a stopped pool, Identity), or the database owner.

The Viking most annotators run (the WCF client, from Net4.8) saves through the volume's WCF annotation server,
`/<volume>/Annotation`, on the IIS host. Related pages:

- The annotator's side, checking which edits are missing and redoing them:
  [Find which of your edits did not save](find-which-of-your-edits-did-not-save.md).
- Many failures at once, or a whole volume down: [Check the IIS host's health](check-the-iis-host.md).
- The gRPC annotation service (VikingAU, the gRPC client), which logs differently:
  [Read the gRPC annotation service's log for one user report](read-the-grpc-annotation-services-log-for-one-user-report.md).

```{important}
Every step reads only. The commands run on the IIS host in PowerShell 7 as administrator; nothing changes IIS. The
IIS log facts below were read from the host's own log on 2026-12-07 without changing anything. The Application event
log could not be read from outside the host, so step 4 was **not** run: it follows Microsoft's documentation and the
server's code. Report what differs to the Docs session.
```

(wcf-save-failed-where)=

## Where the server records a failed save

| Record | Holds | Doesn't hold |
|---|---|---|
| The **Details** text in Viking's **Change not saved** dialog, and the same text in the annotator's session log | The server's own reason for a refused save (the WCF server sends its exception message back to Viking), or the network error | Nothing on the server |
| The IIS W3C log | One line per call: time, status, time taken | Which operation, which cell, which user |
| The Application event log | Failures outside the service's own code: it could not start, its configuration or an assembly is broken (event 1309), a message could not be authenticated, and (from Net4.8 90743b67) refused sign-in tokens | The reason for an ordinary refused save: the server writes no log of its own for those |

So the annotator's **Details** text comes first, and the server's logs say whether the fault was theirs, the
server's, or in between.

(wcf-save-failed-facts)=

## 1. Get the Details text and the time

Ask the annotator for:

1. The **Details** text: **Ctrl+C** on the dialog copies it. If the dialog is gone, the lines after
   `The server rejected the update:` or `An error occurred during the update:` in their session log
   ([Find which of your edits did not save](find-which-of-your-edits-did-not-save.md), step 4).
2. The volume, and what they did (placed a location, linked two cells, merged, changed a type).
3. The time, with their time zone (the session log's times are their computer's). Turn it into UTC
   ([Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md), step 1).

The **Details** text can hold structure IDs and server paths; keep it out of public channels.

(wcf-save-failed-details)=

## 2. Read the first line of the Details

| First line of the Details (exception type: message) | What happened | Next |
|---|---|---|
| `System.ServiceModel.Security.SecurityAccessDeniedException: Access is denied.` | The server refused the call: the account has no write role (Write, Annotate, Modify or Review) for this volume, or its sign-in token was not accepted, so it had no roles. | Their roles: [Manage users and permissions](manage-users-and-permissions.md). If the roles are right, step 4 (token refusals). |
| ``System.ServiceModel.FaultException`1[System.ServiceModel.ExceptionDetail]: <message>`` | The server ran the save and its code or the database refused it. The `<message>` is the server's exception. | The table under this one. IIS line: `500.0` (step 3). |
| `System.ServiceModel.FaultException: Username and password are required.` | The client sent no sign-in. | The annotator signs out and in again. |
| `System.TimeoutException: ...` | Viking stopped waiting for the answer. The save may still have finished on the server. | Step 3: a long `time-taken` on the line. The annotator reloads the section and checks before redoing it. |
| `System.ServiceModel.ServerTooBusyException: ...` | The server answered 503: the volume's pool is stopped. | [Check the IIS host's health](check-the-iis-host.md), step 1. |
| `System.ServiceModel.EndpointNotFoundException: ...`, `System.ServiceModel.CommunicationException: ...` | The call did not reach the server, or the connection dropped. | Step 3: no line means it never arrived ([Read the proxy's logs for one name](read-the-proxys-logs-for-one-name.md)). |

Messages that can follow ``FaultException`1[...ExceptionDetail]``:

| Message | Meaning |
|---|---|
| `CreateLocationLink: The specified source or target does not exist` | One of the two locations was deleted (by someone else, or an earlier failed save) before the link was saved. The annotator reloads the section and links again. |
| `Location links can only be created between locations belonging to the same structure` | The two locations belong to different structures. Not a server fault. |
| `DeleteLocationLink: The specified source or target does not exist` | The link or a location is already gone. |
| Text from SQL Server (`SqlException`, `DbUpdateException`, a constraint or deadlock message) | The database refused or failed the change. A one-off deadlock: retry. Repeats, or a constraint: the database owner. |
| `Could not load file or assembly ...` | A broken deploy; every call fails. [Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md), Troubleshooting. |

(wcf-save-failed-iis)=

## 3. Find the call in the IIS log

Use step 3 of [Read the IIS W3C log for one OData or Export request](read-the-iis-w3c-log-for-one-odata-or-export-request.md)
with `$path = '/<volume>/Annotation'` and `$minutes = 2`. Viking's calls look like this in it:

- `cs-method` `POST`, `cs-uri-stem` `/<volume>/Annotation/Service.svc`, no query.
- `cs(User-Agent)` `-`: the WCF client sends none.
- One line per call. Loading a section is many calls, a save is one, and the log does not say which operation a
  line was. On the IIS host on 2026-12-06 RC1 had about 22,000 such lines, 10 of them `500`.

Pick the line at the reported time with a status other than `200.0`, or with a `time-taken` far above the others.

```{note}
On the IIS host the W3C log files roll over at local (Pacific) midnight, not UTC midnight: `u_ex261206.log` holds
UTC times from 2026-12-06 08:00 to 2026-12-07 07:59. The times inside are UTC. Near a day's end, read both files.
```

| IIS line | Meaning for a save | Next |
|---|---|---|
| `500.0` | The server answered with a fault. Every refused save, permission error and server exception looks like this (WCF sends faults with status 500). | The Details text (step 2) says which; step 4 for faults outside the service's code. |
| `503.0` | The pool is stopped. | [Check the IIS host's health](check-the-iis-host.md), step 1. |
| `200.0` with `sc-win32-status` `64` | The server answered, but Viking had gone (its time-out, or Viking was closed). | Treat as `TimeoutException` above: the change may be saved. |
| `200.0` | The server did the save. | The failure was in Viking or between; the annotator reloads and checks. |
| No line | The call never reached IIS. | [Read the proxy's logs for one name](read-the-proxys-logs-for-one-name.md). |

The IIS host also keeps a Failed Request Tracing file for each recent `500` (`C:\inetpub\logs\FailedReqLogFiles\W3SVC<site id>\fr*.xml`,
only the newest few dozen, so about a day). Its `MODULE_SET_RESPONSE_ERROR_STATUS` event says which part set the
500; `ManagedPipelineHandler` means the WCF service itself answered with a fault. The fault's text is binary-encoded
there and not readable. The files hold the whole request: never copy one off the host.

(wcf-save-failed-events)=

## 4. Read the Application event log at the same minute

Set `$when` to the IIS line's UTC time. This lists, two minutes either side, the events of the four sources the
WCF annotation server writes to:

% check: skip runs on the IIS host
```powershell
$when = [datetime]'2026-12-06 12:20:52'   # UTC, from the IIS line
$from = $when.ToLocalTime().AddMinutes(-2); $to = $when.ToLocalTime().AddMinutes(2)
Get-WinEvent -FilterHashtable @{ LogName = 'Application'; StartTime = $from; EndTime = $to } -ErrorAction SilentlyContinue |
  Where-Object { $_.ProviderName -match '^ASP\.NET 4|^System\.ServiceModel|^ServiceModel Audit' -or
                 ($_.ProviderName -eq 'Application' -and $_.Message -like 'AnnotationService *') } |
  Select-Object @{ n = 'Utc'; e = { $_.TimeCreated.ToUniversalTime() } }, ProviderName, Id, LevelDisplayName,
    @{ n = 'First'; e = { ($_.Message -split "`n")[0].Trim() } } | Format-Table -AutoSize -Wrap
```

No output means the fault came from the service's own code, and the Details text (step 2) is the only record of
its reason.

(wcf-save-failed-1309)=

### Event 1309 (ASP.NET 4.0.30319.0)

`Event code: 3005 Event message: An unhandled exception has occurred.` The request failed outside WCF's own fault
handling. Print the fields that matter from the events in the window, without the user, address and machine
fields:

% check: skip runs on the IIS host
```powershell
Get-WinEvent -FilterHashtable @{ LogName = 'Application'; ProviderName = 'ASP.NET 4.0.30319.0'; Id = 1309; StartTime = $from; EndTime = $to } -ErrorAction SilentlyContinue |
  ForEach-Object {
    $m = $_.Message
    $field = { param($name) if ($m -match "(?m)^\s*${name}:\s*(.*)$") { $Matches[1].Trim() } }
    [pscustomobject]@{
      Utc       = & $field 'Event time \(UTC\)'
      AppPath   = & $field 'Application Virtual Path'
      Request   = & $field 'Request path'
      Exception = & $field 'Exception type'
      Message   = & $field 'Exception message'
    }
  } | Format-List
```

| Field | Read it as |
|---|---|
| `Utc` | When it happened; match it to the IIS line. |
| `AppPath` | The application: `/<volume>/Annotation` is the WCF server, `/<volume>/OData` is OData. |
| `Request` | The `.svc` path called. |
| `Exception`, `Message` | The cause. Open the event in Event Viewer for the stack trace when the message is not enough. |

| `Exception` | Meaning | Next |
|---|---|---|
| `ServiceActivationException` | The service could not start: every call to this volume's annotation server fails, not just one save. The message names the inner cause. | Usually a deploy or `web.config` change: [Deploy the IIS services and roll back](deploy-the-iis-services-and-roll-back.md), step 7. |
| `FileNotFoundException`, `FileLoadException` (`Could not load file or assembly ...`) | A missing DLL or a binding redirect that no longer matches after a deploy. | The same page, Troubleshooting. |
| `ConfigurationErrorsException` | The application's `web.config` cannot be read. | [Back up and restore the IIS host's per-volume configuration](back-up-and-restore-the-iis-volume-configuration.md). |
| Anything else | A fault in the server's pipeline. | Report it to the Viking-Net4.8 owner with the message and the stack's first `Annotation` line. |

(wcf-save-failed-other-events)=

### The other sources

| Source, first line | Meaning | Next |
|---|---|---|
| `System.ServiceModel 4.0.0.0`: `WebHost failed to process a request.` | The same kind of start-up failure as a 1309 `ServiceActivationException`, written by WCF. | As `ServiceActivationException` above. |
| `ServiceModel Audit <version>`, category `MessageAuthentication`, failure | A call's message could not be authenticated (the server's audit setting logs failures). | Several from one annotator: they sign out and in again. Many from everyone: Identity (next row). |
| `Application`: `AnnotationService [<volume>] identity: token refused, ...` or `... signing key '<id>' was not cached ...` | From Net4.8 90743b67 (2026-12-07): the server refused the annotator's sign-in token; the line says why (audience, issuer, signing key). At most one of each kind per minute per volume, with the number held back. The build on the IIS host on 2026-12-07 is older and writes none. | [Check Identity's token-signing keys and what IDX10503 means](check-identitys-token-signing-keys-and-what-idx10503-means.md). |
| `Application`: `AnnotationService [<volume>] identity: JWT inspection error: ...` | The token could not be read at all. | As above. |

An expired token is not logged (the code treats it as routine). A save made with one is refused with
`Access is denied.`; signing in again fixes it.

(wcf-save-failed-build)=

## 5. Note which build answered

The messages above depend on the build. The application's folder names it:

% check: skip runs on the IIS host
```powershell
Import-Module WebAdministration
$dir = [Environment]::ExpandEnvironmentVariables((Get-WebApplication -Site 'Default Web Site' -Name 'RC1/Annotation').PhysicalPath)
(Get-Item "$dir\bin\AnnotationService.dll").VersionInfo.ProductVersion
```

It prints `1.0.0.0+<commit>`: the commit it was built from (the deployed build on 2026-12-07 predates the move of
the source to Net4.8, so its commit is in the Viking history, not Net4.8's). Put it in the report with the Details
text, the IIS line's time and status, and the event's `Exception` and `Message`.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| Many `500.0` lines for every annotator, with a 1309 or `WebHost failed` event each | The service cannot start | Step 4, `ServiceActivationException`. |
| `500.0` lines for one annotator only, no events | Their saves are refused on purpose: permissions, or the Details' message | Step 2. |
| `Get-WinEvent : The RPC server is unavailable.` | Run with `-ComputerName` from another machine | Run it on the IIS host. |
| `Get-WinEvent` prints `No events were found that match the specified selection criteria.` | Nothing in that window, or a local time passed where UTC was meant | Normal if step 3's line was `200`; otherwise check `$when` is UTC. |
| The Failed Request Tracing folder has no file for the time | It keeps only the newest few dozen | Expected after about a day. |

## Related

- [Find the log line behind a reported failure](find-the-log-line-behind-a-failure.md): which service and log to
  start with.
- [Viking error messages](../reference/viking-error-messages.md): the **Change not saved** dialog and its relatives.
- [Run the WCF annotation server against a local SQL Server](run-the-wcf-annotation-server-locally.md): reproduce a
  refused save on your own machine.
