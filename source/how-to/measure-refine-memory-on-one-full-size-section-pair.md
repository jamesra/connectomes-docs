---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (RefineInvoker: pairs are refined one at a time, max_in_flight=1, with the next pair's inputs prefetched; one pair's refine is parallel inside)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/local_distortion_correction.py (RefineStosFile, RefineTransform; _prewarp_all_tiles_for_grid_refine warps every part of the section on the global pool each pass and caches the warped parts)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (RefineSectionAlignment: -Spacing default 192, -CellArea default 256, in pixels of the refine level)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (RefineSectionAlignment#1 to Grid32 at downsample 32, AssembleStosOverlays#2, RefineSectionAlignment#2 to Grid16 at downsample 16)"
  - "nornir:nornir-pools/nornir_pools/__init__.py (MAX_PYTHON_THREADS caps every nornir_pools pool, refine's included)"
  - "testdata:nornir-testdata PlatformRaw/IDOC/RC2_Micro sections 18_mini and 19_mini (RC2, 45 tiles of 4080 x 4080 each, 21.76 Å per pixel; Leveled section images 1614 x 1613 and 1614 x 1614 px at downsample 16)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), 2026-12-07, CPU, Docker Desktop (WSL2 VM, 32 cores, 94 GiB), volume on a Docker named volume: the pair imported and taken to SelectBestRegistrationChain, then on a fresh copy per worker count (MAX_PYTHON_THREADS 1, 4, unset = 32) RefineSectionAlignment#1 and #2 each in its own throwaway container, peak anon + shmem of the container's cgroup sampled every 0.2 s (measure-peak.sh from the sizing page); the Grid16 .stos had the same md5 at all three counts"
---

(measure-refine-memory)=
# Measure refine memory on one full-size section pair

Measure how much memory the two refine steps of {term}`TEMAlign` take on one pair of your own full-size sections, and work
out from it whether a {term}`build host` has the memory for your volume.

Refine (`RefineSectionAlignment`) warps one section onto its neighbour in many small cells to follow the tissue's
local stretch and fold. It holds the whole pair, warped, in memory at the refine level (downsample 32, then 16), so
its memory grows with the area of the section, not with the worker count. The test sections that
[Size a build host's memory and concurrency](size-a-build-hosts-memory-and-concurrency.md) uses are too small to show
this. A refine that runs out of memory stops the run (or the kernel kills it), and the pair gets no refined
registration until it is run again on a host with more memory.

## Before you start

% check: skip-inline measure-peak.sh is a script the reader saves from the sizing page
- The build host, with Docker and the image you build with, here the published Nornir image `ghcr.io/jamesra/nornir:prod`.
- `measure-peak.sh` from [Size a build host's memory and concurrency](size-a-build-hosts-memory-and-concurrency.md),
  step 1, saved in the scratch folder below.
- Two neighbouring sections of your own capture, each with the full tile count of the volume. Pick a pair from the
  middle of the volume, where sections are largest.
- Free disk for the imported pair and three copies of it: about four times the size of the two section folders of the
  capture ([Disk space and run time for a volume](../reference/volume-disk-space-and-run-time.md)).
- Nothing else running in the container you measure: the measurement is the container's own memory count.

## 1. Make a test volume of the pair

With the capture in `/srv/capture` and a scratch folder `/srv/scratch/refine` (here sections 18 and 19):

% check: skip writes into a scratch folder of the reader's host
```bash
mkdir -p /srv/scratch/refine/cap
cp -a /srv/capture/18 /srv/capture/19 /srv/scratch/refine/cap/
docker run --rm --shm-size 16g -v /srv/scratch/refine:/w ghcr.io/jamesra/nornir:prod bash -c \
  'TEMImport /w/base /w/cap && TEMBuild /w/base && TEMAlign /w/base -stop-after SelectBestRegistrationChain'
```

Copy also `ContrastOverrides.txt` from the top of the capture if it has one. The import reads the capture only; the
copy keeps your real capture out of the test.

## 2. Measure the two refine steps at 1, 4 and all workers

Each worker count needs a fresh copy of `base`, because a step whose output exists skips its work. Refine to `Grid32`
is measured first; the overlays step after it is run but not measured, then refine to `Grid16`:

% check: skip uses measure-peak.sh from the sizing page
```bash
IMG=ghcr.io/jamesra/nornir:prod
for W in 1 4 all; do
  E=""; [ "$W" != all ] && E="-e MAX_PYTHON_THREADS=$W"
  docker run --rm -v /srv/scratch/refine:/w $IMG cp -a /w/base /w/t$W
  docker run --rm --shm-size 16g $E -v /srv/scratch/refine:/w $IMG bash /w/measure-peak.sh /w/refine1-$W.log \
    TEMAlign /w/t$W -start-at 'RefineSectionAlignment#1' -stop-after 'RefineSectionAlignment#1'
  docker run --rm --shm-size 16g -v /srv/scratch/refine:/w $IMG \
    TEMAlign /w/t$W -start-at 'AssembleStosOverlays#2' -stop-after 'AssembleStosOverlays#2'
  docker run --rm --shm-size 16g $E -v /srv/scratch/refine:/w $IMG bash /w/measure-peak.sh /w/refine2-$W.log \
    TEMAlign /w/t$W -start-at 'RefineSectionAlignment#2' -stop-after 'RefineSectionAlignment#2'
done
```

Each measured run prints one line, for example `exit 0, 7 s, peak 1716 MiB`. Write each one down with its step and
worker count, and keep the loop in a `restart.txt` next to the logs.

## 3. Check that each run did the work

A run that skipped its work or failed used less memory than a whole one:

```bash
grep -lE 'Traceback|Failed!|Cannot allocate memory' /srv/scratch/refine/refine*.log
md5sum /srv/scratch/refine/t*/TEM/Grid16/*.stos
```

The `grep` prints nothing. Each copy has one `Grid16` `.stos` file, and all three have the same md5: the worker count
does not change the registration. In the test they were the same file, byte for byte.

## 4. Read the result

Measured on a 32-core Docker Desktop VM, CPU image, with one RC2 pair from the Nornir test data (sections 18 and 19
of `RC2_Micro`, 45 tiles each, about 25,800 pixels across: 1,614 pixels at downsample 16):

| Step | Section at the refine level | Workers (`MAX_PYTHON_THREADS`) | Peak memory | Time |
|---|---|---|---|---|
| `RefineSectionAlignment#1` (Grid32) | 807 x 806 px (0.65 Mpx) | 1 | 577 MiB | 6 s |
| | | 4 | 613 MiB | 7 s |
| | | 32 (unset) | 672 MiB | 10 s |
| `RefineSectionAlignment#2` (Grid16) | 1,614 x 1,613 px (2.6 Mpx) | 1 | 1,716 MiB | 7 s |
| | | 4 | 1,784 MiB | 7 s |
| | | 32 (unset) | 1,755 MiB | 9 s |

What the numbers say:

- **Refine to Grid16 is the step that needs the memory**: about three times Grid32's, because the section at
  downsample 16 has four times the pixels.
- **The worker count hardly matters.** From 1 worker to 32, Grid16 changed by at most 4% and Grid32 by 16%.
- **The number of sections does not matter.** Nornir refines one pair at a time (it reads the next pair's inputs in
  the background), so the largest pair of the volume sets the peak.

## 5. Work out the memory for your volume

From the two steps above, refine needs about **0.2 GiB plus 0.6 GiB per megapixel** of the section at the refine
level: (1,716 - 577) MiB / (2.60 - 0.65) Mpx = 583 MiB per megapixel, plus about 200 MiB. On the four-tile test
sections of the sizing page (0.26 Mpx at downsample 16) the rule gives 350 MiB where 280 MiB was measured, so it errs
on the safe side.

Find the largest section's size at downsample 16 from its assembled image (any section of the volume, after
{term}`TEMBuild`):

% check: skip needs a built volume
```bash
PNG="$VOL/TEM/0018/TEM/Leveled/Images/016/0018_TEM_Leveled.png"
python3 -c "import sys; from PIL import Image; w, h = Image.open(sys.argv[1]).size; print(w * h / 1e6, 'Mpx')" "$PNG"
```

Then, for example, an RC2 section of 813 tiles is about 105,000 pixels across, 6,600 at downsample 16: about 44 Mpx,
so refine to Grid16 needs about 0.2 + 0.6 x 44 = 27 GiB. That is an estimate 17 times beyond the area measured here;
step 2 on your own pair gives the real figure.

A build host needs the larger of this and the `AssembleTiles` peak from
[Size a build host's memory and concurrency](size-a-build-hosts-memory-and-concurrency.md) (step 4), plus the other
containers on the host and a few GiB for the system. Lowering `MAX_PYTHON_THREADS` does not make refine fit; a host
that is too small for the largest pair needs more memory.

## 6. Clean up

Delete the scratch folder (`/srv/scratch/refine`) when you have the numbers: it holds the test copies and nothing
the volume needs.

## Troubleshooting

| What you see | Cause | Fix |
|---|---|---|
| A measured run prints `exit 0` in a second or two and a peak near 150 MiB | The step skipped its work: the copy already had the output, or `-start-at` named another step. | Make a fresh copy from `base`; check the step name ([TEMImport, TEMBuild and TEMAlign step names](../reference/tem-script-step-names.md)). |
| `Refining <input>.stos to <output>.stos Failed!`, then `Wrote <kind> refine recovery for Pyre at <path>` | Refine failed on the pair; the log line after it says why. | Read the error; for `Cannot allocate memory` the pair needs more memory than the container had. |
| The container ends with exit 137, or `dmesg` shows `Out of memory: Killed process` | The kernel killed refine. | [Find and read out-of-memory kills after an incident](find-and-read-out-of-memory-kills-after-an-incident.md); measure on a host with more memory. |
| `Bus error`, or `No space left on device` under `/dev/shm` | Too little shared memory for the pools. | Start the container with a larger `--shm-size`. |
| The three `Grid16` files differ | A run failed or was cut short, or the copies came from different `base` folders. | Check the logs (step 3); make every copy from the same `base`. |
