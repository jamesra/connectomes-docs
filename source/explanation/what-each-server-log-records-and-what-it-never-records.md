---
page-kind: explanation
sources:
  - "Viking:Servers/proxy/nginx.conf (stream log_format sni with $ssl_preread_server_name and $upstream_addr; http log_format main)"
  - "Viking:Servers/proxy/templates/http.conf.template (access_log off for /healthz)"
  - "Viking:Servers/GrpcAnnotationService/appsettings.json (Default Information, Microsoft.* Warning)"
  - "Viking:Servers/certbot/renew-loop.sh ([viking-certs] lines once per check; manual mode silent when unchanged)"
  - "Viking:Servers/ConnectomeODataV4/Global.asax.cs (logger: AddConsole only, no file or event log provider)"
  - "Viking:Servers/DataExport/web.config, appsettings.json, Program.cs (stdout file per process start; Warning and above to the Application event log)"
  - "Viking:AnnotationVizLibODataClient/ODataMorphologyFactory.cs (retry lines through Console.WriteLine)"
  - "Viking:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql (DBVersion 82: Query Store, 10-minute intervals, 30 days, 1000 MB)"
  - "Viking:Servers/IdentityServer (Serilog file sink defaults: 31 files, 1 GB a day; WebApi console only)"
  - "Sam2Trainer:SegmentationServer (log line format, UTC)"
  - "connectomes-deploy:bootstrap-ubuntu.sh (json-file 50 MB x 5) and connectomes-deploy:stack.ps1 (log saved before restart, rebuild, down)"
  - "The how-to pages linked in the table, which hold each log's details and checks"
---

(server-logs-what-they-record)=

# What each server log records, and what it never records

Which service writes a line for each request, in which time zone, for how long, and what no log on the servers holds.
Read it before promising a user an answer from the logs.

The servers keep logs to tell a fault from a refusal from a user's own mistake. They are not an audit trail: most
record failures, not every request, and none follows one request from service to service. Knowing the gaps first
saves an hour of searching for a line that was never written.

(server-logs-table)=

## The logs

Every time below is UTC unless the row says otherwise. "Console" means the container's `docker logs`: 5 files of
50 MB on Linux hosts, about 100 MB on the dev box, and gone when the container is recreated, except that
`stack.ps1` saves it first on `restart`, `rebuild` and `down`
([Find the log line behind a reported failure](../how-to/find-the-log-line-behind-a-failure.md), step 6).

| Log | Per request | Time | Kept | Never records | How-to |
|---|---|---|---|---|---|
| Proxy (`viking-proxy`) | One line per port 443 connection: client, requested name, upstream, status, bytes, seconds. HTTP lines for the names it answers itself and port 80. | UTC | Console | The URL or path of a passed-through connection (it never decrypts it). `/healthz`. A connection line from a proxy built before Viking e2f431ca0. | [Read the proxy's logs for one name](../how-to/read-the-proxys-logs-for-one-name.md) |
| Gallery router and galleries | Router: one line per request. Galleries: one line per request, and the grants at each sign-in. | Router UTC; galleries none (`--timestamps`) | Console | Which gallery name a router line was for; the user's address in a gallery line; why `/callback` answered `401`. | [Read the gallery-router's and the galleries' logs](../how-to/read-the-gallery-routers-and-the-galleries-logs.md) |
| Segmentation servers | Several lines per request, the last with its duration. | UTC | Console | Who asked: Viking's clicks arrive as `req=0`, matched only by volume, section and position. | [Read the segmentation server's request log](../how-to/read-the-segmentation-servers-request-log-for-one-user-report.md) |
| `viking-certs` | None: one block per 12-hour check, and certbot's own file per run. | Console none (`--timestamps`); certbot file UTC | Console; certbot file rotated as `.1`, `.2` | Anything in `manual` mode when nothing changed. | [Read viking-certs' renew log](../how-to/read-viking-certs-renew-log.md) |
| gRPC annotation service | Only calls that ended with a status other than OK, server faults, rejected tokens. | UTC | Console | **Successful calls leave no line.** The RPC name of a refused call. Calls VikingAU refused before sending, and tokens refused by introspection. | [Read the gRPC annotation service's log](../how-to/read-the-grpc-annotation-services-log-for-one-user-report.md) |
| IIS W3C log (OData, Export, WCF, tiles) | One line per request: path, query, status, time taken. | UTC inside; the file rolls over at **local** (Pacific) midnight | Until someone deletes it | A POST body (Export's IDs, the WCF operation and its cell). The user (`cs-username` is `-`). The caller's own address (usually the web host's). Lines of the last minute (written in batches). | [Read the IIS W3C log for one request](../how-to/read-the-iis-w3c-log-for-one-odata-or-export-request.md) |
| OData's own log | None kept: its logger writes to a console that IIS does not keep. | | | Anything beyond its IIS line; unhandled faults go to the event log. | [Check the IIS host's health](../how-to/check-the-iis-host.md), step 4 |
| Export stdout file | None for a good export. Failures, refused requests, warnings, and Morphology's OData retry lines. | No time on any line; the file name holds the process start in UTC | One file per process start, until someone deletes them | A time on each line. The URL and cell IDs (only the IIS line has them). | [Read the Export service's log](../how-to/read-the-export-services-log-for-one-failed-export.md); [a slow export](../how-to/correlate-one-slow-export-across-export-odata-and-the-database.md) |
| Application event log (WCF, OData, Export) | Unhandled faults (event 1309), Export's `warn` and above, broken messages, refused tokens from Net4.8 90743b67. | Stored UTC; Event Viewer shows local time | Up to the log's size limit, oldest overwritten | **A refused WCF save has no server line**: the reason is only in Viking's Details text. Expired tokens. The volume, for Export events. | [Find why one Viking save failed](../how-to/find-why-one-viking-save-failed-on-the-wcf-annotation-server.md) |
| Identity | Management site: every request with status and milliseconds, and its SQL text. Issuer: its daily file. | UTC (`+00:00`) | Newest 31 files per name, at most 1 GB a day; console | A WebApi file (console only). The issuer's file of a build before Viking 492fe4340 after a recreate (it was inside the container). Parameter values in SQL. | [Find and read Identity's log files](../how-to/find-and-read-identitys-log-files.md) |
| SQL Server Query Store (each annotation database) | None: counts and durations per query per 10-minute interval. | UTC offset in the value | Queries unused for 30 days dropped; at most 1000 MB | Which request, caller or parameters ran a query. | [A slow export](../how-to/correlate-one-slow-export-across-export-odata-and-the-database.md), step 6 |

(server-logs-gaps)=

## What no log holds

- **One request across services.** No ID is passed from Export to OData to SQL Server, or from the proxy to a
  service. The only key is the UTC time, so a skewed clock breaks every match
  ([Clock sync on the hosts](clock-sync-on-the-hosts-and-what-a-skewed-clock-breaks.md)).
- **The person.** Most server lines carry an address, and behind the proxy that is rarely the user's own
  ([What the services see as the client address](what-the-services-see-as-the-client-address.md)). Ask the user for
  the time, the volume and the exact message.
- **What happened on the annotator's computer.** Viking's own session and diagnostic logs are on their machine, in
  their local time.
- **Anything after a recreate**, for console logs not saved first.

Logs that do name users or cells (IIS queries, Identity) stay on the host; paste only the status, time and path into a
ticket or chat.
