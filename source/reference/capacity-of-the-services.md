---
page-kind: reference
sources:
  - Sam2Trainer:SegmentationServer/docker-compose.yml
  - Sam2Trainer:SegmentationServer/rebuild-and-start.ps1
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/__main__.py
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/segmentation_service.py (DEFAULT_MODEL_CFG)
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/image_cache.py
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/tile_store.py
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/embedding_store.py (SEGMENTATION_EMBEDDING_RAM_ENTRIES)
  - Sam2Trainer:SegmentationServer/segmentation_server/segmentation_server/result_store.py (open_result_store: max bytes and age)
  - connectomes-deploy:bootstrap-ubuntu.sh (Docker log limits)
  - Viking:Servers/IdentityServer/IdentityServerStandalone/Program.cs
  - Viking:Servers/IdentityServer/Viking.Identity.Server.WebManagement/Program.cs
  - Viking:Servers/DataExport/web.config (stdoutLogEnabled)
  - "Dev box, 2026-12-06: segmentation container logs (three hiera_l models), nvidia-smi, docker stats, results-store files, Identity log folder"
  - "Public RC1 OData from the dev box, 2026-12-06: Locations and Structures $count by Created year"
---

# Capacity of the services

How much GPU memory, host memory, disk and log space each service takes and how fast it grows, so a host can be
sized before it fills. Each figure says whether it was measured (where, and from which machine) or taken from the
code and **not measured**.

To find what is full now, see [Free disk space on a host](../how-to/free-disk-space-on-a-host.md) and
[Check the services each day](../how-to/check-the-services-each-day.md), step 6. Nornir build space is on
[Disk space and run time for a volume](volume-disk-space-and-run-time.md).

## Segmentation server, per model

Every model is its own container ([Operate the segmentation server](../how-to/operate-the-segmentation-server.md)),
and every one sees the whole GPU (`gpus: all`). All models today use the SAM2.1 Hiera Large configuration
(`sam2.1_hiera_l.yaml`).

| Item | Size | Measured? | Setting |
|---|---|---|---|
| GPU memory after loading, per model | 570 MiB allocated, 1026 MiB reserved by PyTorch | Measured: each model's start-up log line `Released the replaced eager encoder's GPU memory: reserved 1892 -> 1026 MiB (allocated 570 MiB)`, three models on the [dev box](host-layout.md#dev-box), 2026-12-06 | None |
| GPU memory while loading, per model | 1892 MiB reserved, briefly | Measured, same line | None |
| Cached tile embeddings on the GPU, per model | Up to 512 MiB (about 10 MiB per 1024 px window) | From code; the log shows the cap reached (`GPU 510/512 MiB`) | `--gpu-cache-max-bytes` |
| GPU working memory per request | Not measured | Not measured | `--inference-workers` (default 1; more contend for GPU memory) |
| Host memory, per model | 2.3 to 3.9 GiB in use | Measured: `docker stats`, dev box, 2026-12-06 | — |
| Host memory caps, per model | 8 GiB for cached tiles and embeddings moved off the GPU, plus 2 GiB of uploaded tiles | From code | `--cache-max-memory-bytes`; `SEGMENTATION_TILE_RAM_BYTES` |
| Recent offset-window embeddings in host memory, per model | 4 embeddings by default, 10 MiB each for a 1024 px window (about 40 MiB) | Measured 2026-12-08 (hiera_l) | `SEGMENTATION_EMBEDDING_RAM_ENTRIES` (`0` turns it off) |
| Results store (finished segmentations), per volume, shared by the host's models | RC1: 1.26 GiB in 26 days (2026-11-10 to 2026-12-06); RC2: 17 MiB | Measured: file sizes, dev box | `SEGMENTATION_RESULTS_MAX_BYTES` (default 16 GiB per volume, `0` for no cap; rows kept for jobs do not count toward it); `SEGMENTATION_RESULTS_KEPT_MAX_BYTES` (default 8 GiB per volume for those kept rows, `0` for no cap; past it a request fails with `RESOURCE_EXHAUSTED`); `SEGMENTATION_RESULTS_MAX_AGE_DAYS` (default: no age limit) |
| Tile copies on disk, per model | Up to 8 GiB | From code | `SEGMENTATION_TILE_CACHE_MAX_BYTES` |
| Embedding copies on disk, per model | Off unless a cap is set; about 5.8 MiB per window | From code | `SEGMENTATION_EMBEDDING_CACHE_MAX_BYTES` |
| Compiled-kernel cache, per model | 159 to 268 MiB | Measured: `du`, dev box | None |

Rule of thumb from these figures: about 1.5 GiB of GPU memory per model at rest (1 GiB reserved plus the 512 MiB
embedding cap), plus each request's working memory, which was not measured. The whole GPU on the dev box showed
13.3 GiB in use with three models, two segmentation-gallery containers and the desktop; `nvidia-smi` on Windows
does not split that per process. On a Linux compute host,
`stack.ps1 viking-segmentation exec -Service segmentation-server -Target compute -- nvidia-smi` lists each process.

```{note}
`cacheMaxMemoryBytes` in a `models.json` row sets `--cache-max-memory-bytes`, the **host** memory cap (default
8 GiB). It does not limit GPU memory; there is no `models.json` key for `--gpu-cache-max-bytes`.
```

Loading a checkpoint needs free host memory too: with several models starting at once on the dev box, two
failed with `OSError: [Errno 12] Cannot allocate memory` and started on Docker's retry.

## Annotation databases (SQL Server)

| Item | Figure | Measured? |
|---|---|---|
| Rows in RC1 | 1,368,460 locations, 137,664 structures, 1,228,416 location links, 33,359 structure links | Measured: public OData `$count`, from the dev box, 2026-12-06 |
| New RC1 locations per year | 2023: 13,846; 2024: 15,261; 2025: 4,078; 2026 to 6 December: 26,363 | Measured, same way (`Created` per year) |
| New RC1 structures per year | 2023: 1,841; 2024: 1,656; 2025: 815; 2026 to 6 December: 2,312 | Measured, same way |
| Database size on disk, per volume | Not measured | The database owner runs the query below |
| Growth of the change-data-capture tables and transaction log | Not measured | [Watch the change-data-capture job and transaction log](../how-to/watch-the-change-data-capture-job-and-transaction-log.md) |

Growth follows tracing, not time: a year of active tracing on RC1 adds tens of thousands of locations, so the
database grows far slower than the image volume. Every edit also writes change-data-capture rows and log records,
which the log backups and the capture job's clean-up keep in check.

The size per database, read-only, for the database owner:

% check: skip runs on the SQL Server
```sql
SELECT d.name,
       SUM(CASE WHEN f.type = 0 THEN f.size END) * 8 / 1024 AS data_mb,
       SUM(CASE WHEN f.type = 1 THEN f.size END) * 8 / 1024 AS log_mb
  FROM sys.master_files f JOIN sys.databases d ON d.database_id = f.database_id
 WHERE d.database_id > 4
 GROUP BY d.name ORDER BY data_mb DESC;
```

Run it a month apart to get the growth per volume.

## Logs

| Log | Growth | Limit | Measured? |
|---|---|---|---|
| Container console logs, Linux hosts | Per container | 5 files of 50 MB (250 MB) once `bootstrap-ubuntu.sh`'s Docker limits are active and the container was recreated since | From `bootstrap-ubuntu.sh`; not measured |
| Container console logs, Docker Desktop | Per container | Docker's own default for its driver | Not measured |
| Identity management site (`IdentityServerManagement<date>.json`) | About 4 MB a day | One file a day, the last 31 kept (Serilog's default) | Measured: the dev box's Identity log folder, 2026-12-01 to 2026-12-06; about 120 MB in all |
| IIS request logs (`u_ex<yymmdd>.log`) | Not measured | One file a day, never deleted by IIS | [Check the IIS host's health](../how-to/check-the-iis-host.md), steps 5 and 6, measure and prune them |
| Export `stdout` logs (on in DataExport's `web.config`) | Not measured | None | The same step |

A recreated container starts with an empty console log; save it first
([Find the log line behind a reported failure](../how-to/find-the-log-line-behind-a-failure.md), step 3).
