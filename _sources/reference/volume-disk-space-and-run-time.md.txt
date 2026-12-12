---
page-kind: reference
sources:
  - "Tutorial build D:/Docker/Data/connectomes-docs/nornir-tutorial-1732 (TEMBuild + TEMAlign, nornir:prod, 2 sections x 4 tiles of 4080x4080 16-bit; du and StageTimings.json, 2026-12-06)"
  - "Test build D:/nornir-test-output/TestIDocBuild (older Raw8/Leveled path, 7 sections x 4 tiles; du and StageTimings.json, 2026-06-21)"
  - "RC2 volume folder: StageTimings.json (413 runs, 2026-07-24 to 2026-11-21) and Stage.mosaic tile counts of 1303 sections; measured 2026-12-06"
  - "RC2-mirror volume folder: StageTimings.json (AssembleTiles of 6 sections, 2026-11-21 to 2026-12-05); du of section 700 (813 tiles), Raw8 and Leveled pyramids, 2026-12-06"
  - "RC1 volume folder: Stage.mosaic tile counts of 341 sections (2026-12-06)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py (_WriteStageTimings; unreadable log kept, 95e3e1b)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/build.py (Timing.txt)"
  - "nornir:docs/performance/envelope.rst (volume size, scratch, RAM per core)"
  - "nornir:docs/guides/tem_scripts.rst (ImportMRC staging space)"
  - "nornir:docs/publication_notes.md (2026-10-30 import crush: 4.65-4.79 MB per 4080x4080 tile, 86% below raw)"
  - "nornir:nornir-buildmanager/scripts/TEMBuildQuantized.sh (AssembleTiles -Shape 512,512)"
---

# Disk space and run time for a volume

How much disk a Nornir build takes and how long each stage runs, as rules that scale with the number of tiles,
sections and section pairs, with the measurements they come from. Use it to plan a build before you start.

Every figure here was measured on a real build (listed in `sources:`); the rules say what to multiply. Hardware, the
network path to the NAS and the GPU change the times several-fold, so measure your own volume (last section) before
you trust a total.

## The rules

| Quantity | Scales with | Rule |
|---|---|---|
| Disk of a built volume | tiles | about half the size of the raw capture with today's `TEMBuild` (13 MB per 4080 x 4080 tile against 26 MB of raw `.tif`) |
| Raw capture (kept as the input) | tiles | the camera's file size per tile; 26 MB for a 4080 x 4080 16-bit `.tif` |
| Scratch disk on the build host | the largest staged input | 512 GB to 1 TB when a stage caches locally; MRC imports stage three MRCs (about 100 GB for RC1) |
| Import, prune, mosaic, Viking tiles | tiles | seconds per tile, one section at a time (table below) |
| Section-pair registration | section pairs | tens of seconds per pair |
| Assembled images, blob filter | sections | seconds per section |
| `MosaicToVolume` | sections, in one step | about a minute per section, all in one run |

Count your tiles before you plan: every section's `Stage.mosaic` starts with `number_of_images: <n>`. For scale: RC1
has 341 sections with a median of 974 tiles each; RC2 has 1303 sections, a median of 813 tiles, 1,140,100 in all.

## Disk

Measured on a test build (two RC2 sections of
four 4080 x 4080 tiles, today's `TEMBuild`), per tile:

| What | Folder | MB per tile |
|---|---|---|
| Raw capture (input, outside the volume) | the SerialEM folder | 26.3 |
| Imported tiles, noise-step codes, all {term}`pyramid level`s kept | `TEM/<section>/TEM/Quantized/TilePyramid` | 5.2 (4.6 at level 1) |
| Viking's tiles (512 x 512 px, every level) | `TEM/<section>/TEM/Quantized/Tileset` | 6.2 |
| Everything else (assembled overviews, masks, blob images, transforms, reports, metadata) | | 1.5 |
| **Built volume** | | **12.9** |

- The two tile sets are nearly all of it, and both grow with the tile count. Plan on the per-tile total times the
  number of tiles, plus the raw capture if it lives on the same share.
- Level 1 is the size that matters: each coarser level holds a quarter of the pixels of the one before.
- The noise-step import is why the build is small: Nornir's own measurement on three tiles was 4.65-4.79 MB per tile
  against 33.3 MB uncompressed, 86% smaller (Nornir publication notes, 2026-10-30). What the import does to the
  pixel values is in [Build a volume](../how-to/build-a-volume.md), step 1.

**Older layout.** Volumes built before the noise-step import (RC1, RC2) keep 8-bit `Raw8` and contrast-stretched
`Leveled` tile pyramids. RC2 section 700 (813 tiles, on the RC2 mirror): `Raw8/TilePyramid` 9.2 MB per tile and `Leveled/TilePyramid`
15.2 MB per tile, before its Viking tiles. A build that also exports full-resolution assembled images adds about one
tile's worth per tile for each export (11.3 MB per tile in Nornir's test build).

## Run time

### Tutorial build, per tile

One workstation, `nornir:prod` (CPU only), the volume on a local disk, eight tiles. Small volumes overstate fixed
costs, so read these as an upper bound per tile for import and mosaic, not as a forecast.

| Stage | Seconds per tile |
|---|---|
| `ImportIDoc` | 2.5 |
| `Prune` (prune scores) | 1.2 |
| `Mosaic` (translate and grid refinement) | 1.4 |
| `AssembleTiles` (Viking's tiles) | 2.3 |
| Everything else in `TEMBuild` and `TEMAlign` | 3.2 |
| **All** | **10.7** |

### RC2, per tile, pair and section

RC2 was built on the lab's build host with the volume on the NAS. First full runs:

| Stage | Unit | Measured |
|---|---|---|
| `AssembleTiles` (Viking's tiles) | per tile | 2.3 s (median of 6 sections; 35 min for an 813-tile section) |
| `AlignSections` (brute-force pair search) | per pair | 40 s (13.9 h for 1262 pairs) |
| `RefineSectionAlignment` (grid refinement of each pair) | per pair | 60 s (20.5 h for 1231 pairs); later runs 2-10 h |
| `Assemble` (overview images) | per section | 8 s (3.1 h for 1305 sections) |
| `CreateBlobFilter` | per section | 19-28 s (7.0-10.2 h for 1305 sections) |
| `MosaicToVolume` | per section, one run | 57-64 s (20.7-23.1 h for 1303 sections) |

- A section is registered to one or two neighbours, so pairs are about the number of sections.
- Re-runs are cheaper: a stage whose inputs did not change is skipped. Only the sections or pairs you changed cost
  time again, except the volume-wide steps (`MosaicToVolume`, `SliceToVolume`).
- Brute-force registration and grid refinement use the GPU on `nornir:cupy` hosts; worker count and GPU memory set
  how many pairs run at once (`-GpuWorkers` in Nornir's
  [TEM scripts guide](https://nornir.github.io/guides/tem_scripts.html)).

## Measure your own volume

Build two or three sections first, then read what each stage cost. Every pipeline run appends a record to
`StageTimings.json` in the volume folder: the pipeline name, a UTC time, and the seconds per stage, with the section
or pair it ran on. `Timing.txt` beside it has an entry per pipeline run, crashed runs included: one tab-separated
line each.

If `StageTimings.json` cannot be read (a busy network share), that run's record is dropped and the file is left as
it is (`Could not read StageTimings.json at <path> (<error>); this run's timings are not recorded`). A file that
does not parse is renamed `StageTimings.json.unreadable-<UTC time>` and a fresh log is started.

% check: skip needs a built volume folder
```python
import json, collections
runs = json.load(open("StageTimings.json", encoding="utf-8"))
total = collections.Counter()
for run in runs:
    total[run["pipeline"]] += run["total_seconds"]
for pipeline, seconds in total.most_common():
    print(f"{pipeline:30s} {seconds:10.1f} s")
```

Divide each per-tile stage by the tiles you built, multiply by the volume's tile count, and add the pair and volume
stages from the table above. Watch a running build on the [dashboard](../how-to/watch-builds-on-the-dashboard.md).
