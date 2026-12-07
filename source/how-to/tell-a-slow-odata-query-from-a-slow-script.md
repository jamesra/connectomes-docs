---
page-kind: how-to
sources:
  - "Viking:Servers/ConnectomeODataV4/App_Start/WebApiConfig.cs (PageSize 16384; Count, Filter, OrderBy, Expand, Select, MaxTop(null); errors hidden in the Release build)"
  - "Viking:Servers/ConnectomeODataV4/Controllers/StructuresController.cs (Structures pages of 2048; one structure, its navigation properties, Network(...) and NetworkChildStructures(...) routes with EnableQuery and no page size)"
  - "Viking:Servers/ConnectomeODataV4/App_Start/RejectSelectWithApplyFilter.cs (400 for $select with $apply, Viking 44da99fa1; RC1 still answered 500 on 2026-12-07)"
  - "Viking:Servers/ConnectomeODataV4/Controllers/LocationsController.cs, LocationLinksController.cs, StructureLinksController.cs (pages of 16384)"
  - "Viking:Servers/ConnectomeDataModel/Model/ConnectomeEntities.cs (ConfigureAsReadOnly: CommandTimeout 90 s)"
  - "Viking:Servers/SQL/DatabaseCreateUpdate/CreateUpdateDatabase.sql (DBVersion 82: Query Store, 10-minute intervals)"
  - "curl 8.23.0 --write-out variables: time_namelookup, time_connect, time_appconnect, time_starttransfer, time_total, size_download, http_code"
  - "RC1 OData from the dev box (on the university network), 2026-12-07: every timing in steps 2 to 4 (Scale(), Structures(180), Locations of cell 180 with and without $select, its $count, Structures(180) with $expand=Children, five Structures(<id>) against one ID in (...), and one page of Structures?$filter=TypeID eq 1 with its @odata.nextLink); the Python block in step 3 run twice; the troubleshooting rows for a space, double quotes and $select with $apply. About 25 small read-only requests in all."
  - "Not run: the IIS log and Query Store steps (no session on the IIS host and no SQL login for this page)."
---

(slow-odata-or-script)=

# Tell a slow OData query from a slow script

Find out whether a scientist's slow analysis is waiting on one slow OData query, or on many fast ones its script
sends, by timing a request with `curl` and counting the script's requests; then what the database's Query Store
shows for each.

The two need opposite fixes. A slow query is fixed on the server side or by asking for less in one request; a slow
script is fixed in the script (fewer, larger requests), and nothing on the server will help it. Both look the same to
the scientist: the cells, synapses and gap junctions of a circuit take ten minutes to arrive.

Other pages: what a query can say, [Query annotations with OData](query-annotations-with-odata.md); one request's IIS
line, [Read the IIS W3C log for one OData or Export request](read-the-iis-w3c-log-for-one-odata-or-export-request.md);
which program sent it, [Who calls a volume's OData](../reference/who-calls-a-volumes-odata.md); a slow **Export**,
[Correlate one slow export](correlate-one-slow-export-across-export-odata-and-the-database.md).

```{important}
Steps 1 to 4 read the public RC1 OData and change nothing; send only a few small requests. Step 5 and the Query
Store step need the IIS host's log and a Query Store read permission; they were **not** run for this page. The
timings below were measured from the dev box on the university network on 2026-12-07; from elsewhere every request
adds its network time.
```

(slow-odata-or-script-url)=

## 1. Get one URL the script sends

Ask the scientist for one request their script makes, as a URL (most libraries can print it: in Python `requests`,
`reply.url`). If they can't, find their requests in the IIS log by their program's `cs(User-Agent)` and the time
([Read the IIS W3C log for one request](read-iis-log-one-request-find)), and take the `cs-uri-stem` and
`cs-uri-query` of one line.

(slow-odata-or-script-curl)=

## 2. Time that one request with curl

`curl -w` prints how long each part of one request took. Put the URL in single quotes, so the shell leaves `$filter`
alone, and run it twice (the same line works in bash and PowerShell 7; in Windows PowerShell 5 type `curl.exe`):

```bash
curl -sS -o /dev/null -w 'dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} first_byte=%{time_starttransfer} total=%{time_total} bytes=%{size_download} status=%{http_code}\n' 'https://websvc.codepharm.net/RC1/OData/Locations?$filter=ParentID%20eq%20180&$select=ID,Z,X,Y'
```

On 2026-12-07 this printed:

% check: skip output, not a command
```text
dns=0.044849 tcp=0.046051 tls=0.054135 first_byte=0.080325 total=0.080808 bytes=88182 status=200
```

Each value is seconds since the start, so read the gaps:

| Gap | Is |
|---|---|
| `tls` | Finding the server and opening the connection. A script that reuses one connection pays it once. |
| `first_byte` − `tls` | **The server's time**: OData parsing the query, SQL Server running it, the first bytes of the answer. Here 0.026 s. |
| `total` − `first_byte` | Sending the answer. Grows with `bytes` and with a slow network. |

A `first_byte` − `tls` of many seconds, the same on the second try, is a **slow query**: step 4. A fraction of a
second is a fast query: the script's time is elsewhere (step 3).

A query that runs longer than 90 seconds in the database is stopped and answers `500` with no details: OData gives
each database command 90 seconds. Its IIS line shows `500` and a `time-taken` just over 90000
([the IIS page's step 5](read-the-iis-w3c-log-for-one-odata-or-export-request.md)).

(slow-odata-or-script-count)=

## 3. Count the script's requests

A script is slow when it sends many requests, each fast. Time every request it makes and compare the sum with the
script's own time. This Python, using only the standard library, wraps each request; the scientist can put the
`get_all` function into their script in place of their own fetching code:

% check: run
```python
import json
import time
import urllib.parse
import urllib.request

BASE = "https://websvc.codepharm.net/RC1/OData/"
waits = []  # seconds spent waiting on OData, one entry per request


def get_all(path, **options):
    """Every row of one OData query, following @odata.nextLink; times each request."""
    url = BASE + path + "?" + urllib.parse.urlencode(options, quote_via=urllib.parse.quote, safe="$(),'")
    rows = []
    while url:
        start = time.perf_counter()
        with urllib.request.urlopen(url, timeout=120) as reply:
            body = json.load(reply)
        waits.append(time.perf_counter() - start)
        rows += body["value"]
        url = body.get("@odata.nextLink")
    return rows


script_start = time.perf_counter()
cells = get_all("Structures", **{"$filter": "ID in (180,410)", "$select": "ID,Label"})
for cell in cells:
    get_all("Locations", **{"$filter": f"ParentID eq {cell['ID']}", "$select": "ID,Z"})
total = time.perf_counter() - script_start
print(f"{len(waits)} requests, {sum(waits):.2f} s waiting on OData, "
      f"slowest {max(waits):.2f} s, script {total:.2f} s")
```

On 2026-12-07 it printed `3 requests, 0.37 s waiting on OData, slowest 0.14 s, script 0.37 s`. Read the line:

| You see | It is | Next |
|---|---|---|
| `slowest` near the whole wait | One slow query | Step 4 with that query. |
| Many requests, each short, the wait close to the script's time | A slow **script**: one request per cell, per synapse or per section | Step 4's table: one request with `$filter`, `ID in (...)` or `$expand` in place of the loop. |
| The wait much shorter than the script's time | The script's own work (building a graph, plotting, writing files) | Nothing on the server; profile the script. |

Without changing the script, the IIS log counts its requests: [Who calls a volume's OData](../reference/who-calls-a-volumes-odata.md)
sums them by program; step 5 below reads them for one run.

(slow-odata-or-script-shape)=

## 4. Make the request smaller, and time it again

Each change below was timed as in step 2 against RC1 on 2026-12-07. Times vary from minute to minute; the sizes do
not.

| Change | Before | After |
|---|---|---|
| **`$select`** only the columns used. Without it every column comes, including each location's shape. | Locations of cell 180, all columns: 1354322 bytes, `first_byte` 0.51 s | `$select=ID,Z,X,Y`: 88182 bytes, `first_byte` 0.08 s |
| **One request for many IDs** with `$filter=ID in (...)`, not one request per ID. | Five `Structures(<id>)` requests: about 0.06 s each, plus the script's own time between them | One `Structures?$filter=ID in (115,138,142,143,144)`: 0.05 s |
| **`$expand`** a structure's children into its own answer, not one request per child. | `Structures(180)` then one request per child | `Structures(180)?$select=ID,Label&$expand=Children($select=ID,TypeID)`: one request, 15052 bytes |
| **`$count=true&$top=0`** to size a query before downloading it. | | `Locations?$filter=ParentID eq 180&$count=true&$top=0`: 110 bytes |

The size check, as a link: [`Locations?$filter=ParentID eq 180&$count=true&$top=0`](https://websvc.codepharm.net/RC1/OData/Locations?$filter=ParentID%20eq%20180&$count=true&$top=0).

### Paging

A long answer comes in pages, each a new request that runs the query again:

| Entity set | Rows per page |
|---|---|
| `Structures` | 2048 |
| `Locations`, `LocationLinks`, `StructureLinks` | 16384 |
| One structure and its `Children`, `Locations`, `SourceOfLinks`, `TargetOfLinks`; `Network(...)`, `NetworkChildStructures(...)`, `NetworkLinks(...)` | Not paged: one answer, however long |

The last row of a page is followed by `@odata.nextLink`, the same query with `$skip`. On 2026-12-07,
`Structures?$select=ID&$filter=TypeID eq 1&$count=true` gave 2048 of 18061 cells and a `nextLink` ending in
`$skip=2048`: reading every cell is nine requests. The `nextLink` keeps `$count=true`, so the server counts again on
every page; leave `$count` out of a query you page through. A script that stops after the first page has
**fewer rows than `@odata.count`** ([Query annotations with OData](query-annotations-with-odata.md),
Troubleshooting); that is a script fault, not a slow one.

`$expand` on a paged entity set puts every expanded child in the page too: `Structures` with
`$expand=Locations` can make one page of 2048 cells very large. Expand from one structure, or filter first.

(slow-odata-or-script-iis)=

## 5. Read the script's run in the IIS log (untested)

On the IIS host, or on a copy of the log
([Save every host's logs before a restart](save-incident-logs-iis)), list the script's requests in its run with
steps 1 to 3 of [Read the IIS W3C log for one request](read-the-iis-w3c-log-for-one-odata-or-export-request.md), with
`$path = '/<volume>/OData'` and `$minutes` covering the run. Then sum them by entity set:

% check: skip runs on the IIS host
```powershell
$mine = $hits | Where-Object 'cs(User-Agent)' -like 'python-requests*'   # the scientist's program
$mine | Group-Object 'cs-uri-stem' | ForEach-Object {
  $ms = $_.Group | ForEach-Object { [int]$_.'time-taken' }
  [pscustomobject]@{ Path = $_.Name; Requests = $_.Count; TotalSec = [math]::Round(($ms | Measure-Object -Sum).Sum / 1000, 1)
    SlowestSec = [math]::Round(($ms | Measure-Object -Maximum).Maximum / 1000, 1) }
} | Sort-Object TotalSec -Descending | Format-Table -AutoSize
```

Thousands of rows on one path with a small `SlowestSec` is a slow script; a few rows with a large `SlowestSec` is a
slow query. `time-taken` includes sending the answer, so on a slow network it is longer than the server's own time.

(slow-odata-or-script-querystore)=

## 6. What Query Store shows, before and after (untested)

The volume's annotation database keeps per-query counts and durations in 10-minute intervals. The query, who may run
it, and how to read its columns are in
[Correlate one slow export, step 6](correlate-slow-export-db); send it to the database owner with the UTC window of
the script's run. Run it once for the slow run, and once for a run after the change from step 4:

| | Slow query | Slow script |
|---|---|---|
| Before | Few `runs` of one `(ad hoc)` query on the table, with a large `max_ms` | Very many `runs` of one query, each with a small `max_ms`; `total_ms` large only because of `runs` |
| After step 4 | The same query gone, or its `max_ms` much lower (fewer columns, a narrower filter) | Far fewer `runs`, each a little longer; `total_ms` much lower |
| Neither changes | | Other callers in the same interval: [Who calls a volume's OData](../reference/who-calls-a-volumes-odata.md) |

A run shorter than 10 minutes shares its interval with every other caller, so compare intervals with and without the
script running.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| `curl: (3) URL rejected: Bad query` | A space in the URL | Spaces as `%20`, quotes as `%27`. |
| `status=200`, but the answer ignores the filter | The URL was in double quotes, so the shell replaced `$filter` with nothing and the server got `?=...` | Single quotes around the URL. |
| `status=500` after about 90 s | The database command passed OData's 90-second limit | Narrow the query (step 4), or count it first; the error details are hidden on the public volumes. |
| `status=400`, or `500` at once | `$select` together with `$apply`: `400` from Viking 44da99fa1, `500` on a server not yet updated (RC1 on 2026-12-07) | [Query annotations with OData](query-annotations-with-odata.md), Troubleshooting. |
| `first_byte` long on the first try only | The first request after a quiet spell warms the server and the database's cache | Time it again; compare the second try. |
| The Python block stops with `HTTP Error 400: Bad Request` | An option not encoded the way the server expects | Print the URL it built and open it in a browser. |
| Fewer rows than `@odata.count` | The script read only the first page | Follow `@odata.nextLink` (`get_all` in step 3). |

## Related

- [Query annotations with OData](query-annotations-with-odata.md): ready-made queries.
- [Export annotations](export-annotations.md): a whole cell or network in one request.
- [What each server log records](../explanation/what-each-server-log-records-and-what-it-never-records.md): no
  log ties one script's requests to one database query; only time does.
