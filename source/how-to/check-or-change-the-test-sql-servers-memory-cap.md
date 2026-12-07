---
page-kind: how-to
sources:
  - "Viking:Servers/GrpcAnnotationService/docker-compose.yml (service annotation-sql, profile local-sql: mem_limit 5g and MSSQL_MEMORY_LIMIT_MB \"4096\" since 411f53f2; container_name viking-annotation-sql; named volume annotation-sql-data on /var/opt/mssql; environment fixed in the file, the --env-file only fills ${...})"
  - "Viking:Servers/GrpcAnnotationService/scripts/Start-AnnotationTestStack.ps1 (compose project annotation-test-stack; up -d annotation-sql, waits for healthy, resets AnnotationTest)"
  - "Viking:Servers/AnnotationDatabase/config-template/build/env-template.txt (D:\\Docker\\Builds\\AnnotationSql\\.env: interpolation only)"
  - "Microsoft Learn: Configure SQL Server on Linux with mssql-conf (memory.memorylimitmb, default 80% of physical memory); Configure SQL Server settings with environment variables on Linux (MSSQL_MEMORY_LIMIT_MB); Performance best practices: SQL Server memory on Linux (80% of the lesser of RAM and the cgroup limit; env var wins over mssql.conf; 10 to 20% headroom below the container limit)"
  - "Checks on the dev box, 2026-12-07: the running viking-annotation-sql read only (errorlog 'Detected ... MB of RAM', docker stats; it predates 411f53f2 and was not recreated). The settings were tried only in throwaway containers docs-sqlmem-* (same image, no ports, no volumes), started and removed for this page; sys.messages 701, 802, 17803."
---

# Check or change the test SQL Server's memory cap

Check that the {term}`test stack`'s SQL Server (`viking-annotation-sql`) runs with its memory cap, apply the cap to an
older container, or raise it when tests run short of memory.

The cap keeps a throwaway test database from growing into the memory the segmentation servers, training and Nornir
need on the same machine. Without one, SQL Server on Linux allows itself 80 % of the memory it sees, which in a
container with no limit is the whole host, or on the [dev box](../reference/host-layout.md#dev-box) the whole WSL VM,
and it keeps what it caches. When the host runs out, the kernel kills the largest process
([Memory on the GPU host](../explanation/memory-on-the-gpu-host.md)). With the cap, SQL Server stays inside it and
fails a query with a memory error instead.

The cap is two settings on the `annotation-sql` service in Viking's `Servers/GrpcAnnotationService/docker-compose.yml`:

| Setting | Value | Does |
|---|---|---|
| `MSSQL_MEMORY_LIMIT_MB` | `"4096"` | SQL Server's own ceiling (`memory.memorylimitmb`). It shrinks its caches to stay below it. |
| `mem_limit` | `5g` | The container's limit, enforced by the kernel. The extra GB is for SQL Server's other processes. |

Only the test stack uses this container; production annotation databases run on their own SQL Server.

## 1. Check the cap is applied

Read-only, in PowerShell on the machine that runs the test stack:

% check: skip runs on a machine with the test stack
```powershell
docker exec viking-annotation-sql sh -c 'grep -a "Detected .* MB of RAM" /var/opt/mssql/log/errorlog | tail -n 1'
docker stats --no-stream --format '{{.Name}} {{.MemUsage}}' viking-annotation-sql
```

| You see | Means |
|---|---|
| `Detected 4096 MB of RAM, ...` and a limit of `5GiB` | The cap is applied. Nothing to do. |
| `Detected 77244 MB of RAM, ...` (or about 80 % of your machine) and the VM's or host's total as the limit | The container was made before Viking 411f53f2 and has not been recreated. Step 2. |

The dev box's container read the second on 2026-12-07:

```text
2026-12-06 13:17:41.04 Server      Detected 77244 MB of RAM, 76773 MB of available memory, 76773 MB of available page file. This is an informational message; no user action is required.
viking-annotation-sql 2.389GiB / 94.29GiB
```

## 2. Apply it

Settings take effect only when the container is recreated. Update your Viking checkout to 411f53f2 or later, then run
the stack's start script as usual ([Run the servers locally](run-the-servers-locally.md)):

% check: skip needs Docker and the test stack
```powershell
git -C Viking pull
Viking/Servers/GrpcAnnotationService/scripts/Start-AnnotationTestStack.ps1
```

Compose sees the changed service and recreates `viking-annotation-sql`; the script then resets `AnnotationTest` as on
every run. For the minute it takes, anything using the container fails: the gRPC test server, a local WCF annotation
server ([Run the WCF annotation server locally](run-the-wcf-annotation-server-locally.md)) and local Identity
debugging ([Debug the Identity server locally](debug-the-identity-server-locally.md)). Stop those first.

Then check again (step 1) and run the integration tests once.

## 3. Raise it when tests run short

Signs: a test fails with one of these SQL Server errors.

| Error | Means |
|---|---|
| `There is insufficient system memory in resource pool 'default' to run this query.` (701) | A query needed more than the cap. |
| `There is insufficient memory available in the buffer pool.` (802) | The same, for cached pages. |
| `There was a memory allocation failure during connection establishment. ... The connection has been closed.` (17803) | The cap is too low for the connections the tests open. |

1. Raise both values in `Servers/GrpcAnnotationService/docker-compose.yml` by the same step, keeping `mem_limit` 10 to
   20 % above `MSSQL_MEMORY_LIMIT_MB`, for example `"6144"` and `7g`. Equal values leave no room for SQL Server's
   other processes and end in a kill.
2. Commit the change in Viking; it is shared by everyone's test stack.
3. Apply it (step 2) and check it (step 1).

Both go in the compose file. `D:\Docker\Builds\AnnotationSql\.env` only fills `${...}` in that file and is not passed
to the container, so `MSSQL_MEMORY_LIMIT_MB` written there does nothing.

### Try new values in a throwaway container

To see what SQL Server makes of a value before changing the shared file. This starts a separate SQL Server with no
published port and no volume, and does not touch `viking-annotation-sql`:

% check: skip needs Docker and the SQL Server image
```powershell
$pw = 'Docs' + [guid]::NewGuid().ToString('N').Substring(0,12) + '!x'
docker run -d --name docs-sqlmem-try --memory 7g -e ACCEPT_EULA=Y -e MSSQL_PID=Developer -e "MSSQL_SA_PASSWORD=$pw" -e MSSQL_MEMORY_LIMIT_MB=6144 mcr.microsoft.com/mssql/server:2022-latest
docker logs -f docs-sqlmem-try
```

Press Ctrl+C when the log shows `Recovery is complete`, then:

% check: skip needs Docker and the SQL Server image
```powershell
docker exec docs-sqlmem-try sh -c 'grep -a "Detected .* MB of RAM" /var/opt/mssql/log/errorlog'
docker stats --no-stream --format '{{.Name}} {{.MemUsage}}' docs-sqlmem-try
docker container rm -f docs-sqlmem-try
```

What each setting did in throwaway containers on 2026-12-07 (a 2048 MB cap, a 3 GB limit):

| Settings | Errorlog | `docker stats` after start |
|---|---|---|
| Neither | `Detected 77244 MB of RAM` | `1.433GiB / 94.29GiB` |
| `MSSQL_MEMORY_LIMIT_MB=2048` only | `Detected 2048 MB of RAM` | `915.8MiB / 94.29GiB` |
| `--memory 3g` only | `Detected 2458 MB of RAM` (80 % of 3 GB) | `1.003GiB / 3GiB` |
| Both | `Detected 2048 MB of RAM` | `803.6MiB / 3GiB` |

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| Still `Detected 77244 MB of RAM` after the start script | The checkout is older than 411f53f2, or the setting went into the `.env` file. | `git -C Viking log -1 --oneline -- Servers/GrpcAnnotationService/docker-compose.yml`; run the start script again. |
| `Detected 4096 MB` but `docker stats` shows the VM's total | `mem_limit` is missing from your compose file. | Restore it from Viking. |
| Container `Restarting`, `docker inspect` shows `oom=true` or exit 137 | `MSSQL_MEMORY_LIMIT_MB` at or above `mem_limit`. | Keep `mem_limit` 10 to 20 % higher. [Find and read out-of-memory kills after an incident](find-and-read-out-of-memory-kills-after-an-incident.md) |
| A cap set earlier with `mssql-conf` (`/var/opt/mssql/mssql.conf`, `[memory] memorylimitmb`) seems ignored | `MSSQL_MEMORY_LIMIT_MB` wins over `mssql.conf`. The file lives in the data volume and survives a recreate. | Use the compose setting only. |
