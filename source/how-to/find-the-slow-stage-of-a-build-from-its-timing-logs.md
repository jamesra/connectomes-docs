---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py (_WriteStageTimings: one record per pipeline run, written also when a stage raised; stage key '<module>.<function> @ <folder or pair>'; a run with no stage writes no record)"
  - "nornir:nornir-shared/nornir_shared/tasktimer.py (TaskTimer: wall time, repeated keys add up)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/build.py (_AppendTimingOutput: one tab-separated Timing.txt line per pipeline run, also for a run that failed)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (AssembleStosOverlays runs twice)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (AlignSections runs StosBruteAll once per block)"
  - "RC2 volume folder: StageTimings.json read 2026-12-07; the example output is the runs from 2026-11-02 13:00 to 2026-11-03 17:00 UTC"
  - "Rehearsal 2026-12-07, image nornir:prod-1.7.38, CPU, a copy of the two-section Nornir tutorial volume: TEMBuild, a one-section rebuild, TEMAlign, a CreateVikingXML made to fail (exit 1, one StageTimings record and one Timing.txt line); the script and commands below run on its StageTimings.json and Timing.txt"
---

# Find the slow stage of a build from its timing logs

Read a volume's timing logs to see which {term}`stage` of a build took the time, and which sections or section pairs
were slow within it.

Every `nornir-build` run leaves two timing logs in the volume folder:

| File | Holds |
|---|---|
| `Timing.txt` | One line per {term}`pipeline` run: UTC start, local start, the pipeline and its run time. |
| `StageTimings.json` | One record per pipeline run: the pipeline, its UTC end time, and the seconds of every stage, each with the section folder or pair it ran on. |

Both keep growing across runs, and both get an entry for a run that failed: in `StageTimings.json` its last stage is
the one that failed. Neither proves a run finished ([Read a Nornir build log](read-a-nornir-build-log.md)). What a
whole volume should cost is in [Volume disk space and run time](../reference/volume-disk-space-and-run-time.md).

## Before you start

- A shell with Python 3 and read access to the volume folder, in `VOL`. The build appliance has both:

  ```bash
  VOL=/storage4/Volumes/MyVolume
  ```

- The UTC time the runs you care about started. `Timing.txt` gives it (step 1); the dashboard shows it for a
  running build ([Watch builds on the dashboard](watch-builds-on-the-dashboard.md)).

## 1. Find the slowest pipeline runs

```bash
awk -F'\t' '$3 ~ / days / {print $3 "\t" $1}' "$VOL/Timing.txt" | sort -b -k3,3n -k5,5 | tail -n 10
```

Each line is a pipeline, its run time and the UTC time it started, slowest last. A pipeline that appears twice in a
script (`RefineSectionAlignment`, `AssembleStosOverlays`, `CreateVikingXML` in `TEMAlign`) has a line for each.

## 2. Find the slowest stages and sections

Save this as `slow_stages.py`:

% check: skip needs a volume's StageTimings.json; run on the rehearsal and RC2 copies (sources)
```python
import collections, json, re, statistics, sys

path = sys.argv[1]
since = sys.argv[2] if len(sys.argv) > 2 else ""    # UTC, e.g. 2026-12-07T18:25
until = sys.argv[3] if len(sys.argv) > 3 else "9"
runs = [r for r in json.load(open(path, encoding="utf-8")) if since <= r["utc_timestamp"] < until]

per_function = collections.Counter()
per_item = collections.defaultdict(collections.Counter)
for run in runs:
    for stage in run["stages"]:
        function, _, where = stage["stage"].partition(" @ ")
        function = function.rsplit(".", 1)[-1]
        per_function[function] += stage["seconds"]
        section = re.search(r"[/\\](\d{4,})[/\\]", where)
        pair = re.match(r"\s*(\d+ <- [\d, ]+)$", where)
        item = int(section.group(1)) if section else pair.group(1) if pair else None
        if item is not None:
            per_item[function][item] += stage["seconds"]

print(f"{len(runs)} pipeline runs, {sum(per_function.values()):.0f} s in stages")
for function, seconds in per_function.most_common(8):
    items = per_item[function]
    line = f"{function:34s} {seconds:9.1f} s"
    if items:
        median = statistics.median(items.values())
        line += f"   {len(items)} sections or pairs, median {median:.1f} s"
    print(line)
    for item, t in items.most_common(3):
        if len(items) > 2 and t > 3 * median:
            print(f"    {item}: {t:.1f} s")
```

Run it on the runs since a UTC time, and optionally before another:

```bash
python3 slow_stages.py "$VOL/StageTimings.json" 2026-11-02T13:00 2026-11-03T17:00
```

It prints the eight stages that took the most time in all, slowest first. For a stage that runs per section or per
pair it adds how many there were and their median, and lists up to three that took more than three times the median.
On RC2, for the `TEMAlign` runs of a day of registration work:

```text
22 pipeline runs, 50406 s in stages
StosGridRefine                       22585.6 s   1238 sections or pairs, median 11.1 s
    785 <- 786, 787: 329.1 s
    1453 <- 1454: 290.1 s
    767 <- 768, 769: 258.9 s
AssembleStosOverlays                 21582.4 s
CreateVikingXML                       2622.4 s
StosBruteAll                          1634.0 s
LinearBlendStosGroup                  1159.5 s
...
```

A pair is written `control <- mapped`; `785 <- 786, 787` is one control section with two sections registered to it.
This day included a re-align that replaced every pair's transform, so `AssembleStosOverlays` re-rendered every
pair once; on a re-run with unchanged pairs it renders nothing.

## 3. Act on it

| Slow stage | What it does | What to try |
|---|---|---|
| `StosGridRefine` | Refines a section pair on a grid (`RefineSectionAlignment`). | Build on a host with a GPU, in the `nornir:cupy` image ([Run the build appliance](run-the-build-appliance.md)). Memory and workers: [Size a build host's memory and concurrency](size-a-build-hosts-memory-and-concurrency.md). |
| One pair many times the median | That pair took far longer than the others. | Look at its overlay before trusting it: [Find bad section pairs](find-bad-section-pairs.md). |
| `StosBruteAll` | The brute-force search of the block's pairs (`AlignSections`); one record for the whole block, not per pair. | [Run brute-force registration on GPU workers](run-brute-force-registration-on-gpu-workers.md); [Narrow the brute-force search with -AngleRange and -NoFlipCheck](narrow-the-brute-force-search-with-anglerange-and-noflipcheck.md). |
| `AssembleStosOverlays` | The overlay and difference images of every changed pair, for checking; pairs that didn't change are skipped. | Nothing to tune: it is large only after many transforms changed, mostly writing previews to the share. |
| `AssembleTilesetNumpy`, `BuildTilesetPyramid`, `AssembleTransform` | The Viking tiles and assembled images of a section. | One section slow: rebuild only it ([Re-run one stage for one section](re-run-one-stage-for-one-section.md)). All sections slow: check the share's speed and the worker count. |
| A stage at almost 0 s per section | It found its output current and reused it. | Nothing. |

The stage times are wall time, so other work on the same host makes them longer. The seconds in `Timing.txt` are
more than the sum of the pipeline's stages: the rest is time outside the stages (loading the volume's
`VolumeData.xml` files, choosing what to run, saving).

To see where the time goes inside one stage (which function, which line), profile it:
[Debug and profile Nornir Python](https://github.com/jamesra/nornir/blob/dev/guides/how-to/debug-and-profile-nornir-python.md).

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `StageTimings.json at <path> is unusable (<reason>); kept as <path>.unreadable-<time>, starting a fresh timing log` in a build log | A run was killed while writing the file. | Nothing. The old file is kept beside the new one under that name; `Timing.txt` still has its lines. |
| `Could not read StageTimings.json at <path> (<error>); this run's timings are not recorded` in a build log | The file exists but the share would not let the run read it. | Nothing is overwritten. Check the share, then run again; this run's record is not added. |
| The script prints `0 pipeline runs` | No record in the time window: the times are UTC, and a run with no stage writes no record. | Check the window against `Timing.txt`'s first column. |
| The stage you look for is missing | It was skipped by `-start-at` or `-stop-after`, or matched no section. | Check the run's log ([Read a Nornir build log](read-a-nornir-build-log.md)). |
