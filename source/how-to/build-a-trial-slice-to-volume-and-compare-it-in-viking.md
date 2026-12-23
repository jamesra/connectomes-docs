---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (SliceToVolume -InputGroup -Downsample -OutputGroup -InputMap -OutputMap -NoLinearBlend; ScaleVolumeTransforms; CreateVikingXML -StosGroup -StosMap -Host; RemoveStosGroup; MosaicToVolume -InputGroup default SliceToVolume)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (BuildSliceToVolumeTransforms: output group <name><downsample>, OutputMap defaults to the output group name and is rebuilt; up-to-date check by input transform, not settings)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py (ParseStos: one StosMap for every -StosGroup)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (SliceToVolume -Downsample 16 -InputGroup Grid -NoLinearBlend, ScaleVolumeTransforms, CreateVikingXML)"
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs (StosGroup names, DefaultVolumeTransform)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.34 (sha256:49d1418d27a5), run on copies of the Nornir tutorial volume"
---

# Build a trial slice-to-volume and compare it in Viking

Turn a trial set of section pairs into a second volume registration, and switch between it and the volume's own
in Viking before you adopt anything.

A trial StosGroup ([Try registration settings side by side](try-registration-settings-side-by-side.md)) is scored
one pair at a time. Tracers follow neurites through the whole stack, though, and every
{term}`slice-to-volume transform` is the chain of pairs from a section to the {term}`center section`, so a small
change in one pair moves every section beyond it. A trial slice-to-volume shows that effect on the tissue: you step
through the sections in Viking under each registration and see where membranes continue and where a process jumps.

Nothing here touches the volume's own `SliceToVolume1`, the registered images or the VikingXML annotators open.

## Before you start

- A shell in the build appliance with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md).
- A trial StosGroup with a pair for every section, e.g. `GridTrial32` from
  [Try registration settings side by side](try-registration-settings-side-by-side.md). A pair it lacks stops step 2
  before anything is written.
- No other pipeline running on the volume.
- Viking on a computer that can reach the build appliance ([Run the build appliance](run-the-build-appliance.md)).

## 1. Refine the trial group to downsample 16

`TEMAlign` builds the volume from `Grid16`, refined from `Grid32`. Do the same for the trial, so the only difference
from the volume's registration is the one you are trying:

```bash
nornir-build RefineSectionAlignment "$VOL" -InputGroup GridTrial -InputDownsample 32 -OutputGroup GridTrial -OutputDownsample 16 -Filters Leveled
```

This writes `$VOL/TEM/GridTrial16`. To try `SliceToVolume` settings on the volume's own pairs instead, skip this
step and use `-InputGroup Grid` in step 2.

## 2. Build the trial slice-to-volume

```bash
nornir-build SliceToVolume "$VOL" -InputGroup GridTrial -Downsample 16 -OutputGroup TrialS2V -NoLinearBlend
```

- `-InputGroup` is the group name without its {term}`downsample`; `-Downsample` adds it (`GridTrial` and `16` read
  `GridTrial16`).
- The result is the group `TrialS2V16` and a new {term}`StosMap` named `TrialS2V`.
- `-NoLinearBlend` is what `TEMAlign` uses. Leave it out, or give `-min_blend`, `-travel_limit` and the rest
  (`nornir-build help SliceToVolume`), to try other chaining settings.
- `-InputMap` (default `FinalStosMap`) picks the chain; a map you edited
  ([Edit a StosMap](edit-a-stosmap.md)) gives a trial chain.
- Leave `-OutputMap` out. With `-OutputMap SliceToVolume` it would rebuild the volume's own map.

## 3. Scale it to full resolution

```bash
nornir-build ScaleVolumeTransforms "$VOL" -InputGroup TrialS2V -InputDownsample 16 -OutputDownsample 1
```

This writes `TrialS2V1`, the group Viking reads, in the same units as `SliceToVolume1`.

## 4. Write a VikingXML that offers both

```bash
nornir-build CreateVikingXML "$VOL" -OutputFile Compare -StosGroup SliceToVolume1 -StosGroup TrialS2V1 -StosMap SliceToVolume -Host http://localhost:8000
```

It prints `Volume URL for Viking: http://localhost:8000/Compare.VikingXML`. `Compare.VikingXML` lists both groups;
Viking starts with the first one, the volume's own. Use another file name than `SliceToVolume`, or annotators would
see the trial. `-Host` is the address you serve the folder at in step 6.

If you built the trial from another map with `-InputMap`, its sections may differ from the volume's: write the
trial alone instead, with `-StosGroup TrialS2V1 -StosMap TrialS2V -OutputFile TrialS2V`, and open the two files
one after the other.

## 5. Measure how far the trial moves each section

Before you look, measure: for each section, the distance between where the two registrations put the same point.
For one section (here 696):

```bash
cd "$VOL/TEM"
PAIR=696-695_ctrl-TEM_Leveled_map-TEM_Leveled.stos
python3 - "SliceToVolume1/$PAIR" "TrialS2V1/$PAIR" <<'EOF'
import sys
import numpy as np
import nornir_imageregistration as nir
a, b = (nir.transforms.LoadTransform(nir.files.StosFile.Load(p).Transform, pixelSpacing=1) for p in sys.argv[1:3])
box = a.MappedBoundingBox
y, x = np.mgrid[box.MinY:box.MaxY:64, box.MinX:box.MaxX:64]
pts = np.column_stack([y.ravel(), x.ravel()])
d = np.linalg.norm(a.Transform(pts) - b.Transform(pts), axis=1)
print(f"median {np.median(d):.1f} px, 95th percentile {np.percentile(d, 95):.1f} px, max {d.max():.1f} px")
EOF
```

On the tutorial volume, with the trial refined at `-Spacing 128 -CellArea 192`:

```text
median 14.5 px, 95th percentile 32.5 px, max 41.6 px
```

Pixels are full-resolution pixels; at 2.176 nm per pixel the largest move is about 90 nm, the width of a thin
process. Run it for the sections you care about and for the last section of the chain, where moves add up. Look in
Viking where the moves are largest.

## 6. Open both in Viking

1. Serve the volume folder read-only (the container keeps running in the background):

   ```powershell
   docker run --rm -d --name nornir-compare-web -p 127.0.0.1:8000:8000 -v "D:\Volumes\MyVolume:/data/volume:ro" -w /data/volume ghcr.io/jamesra/nornir:prod python3 -m http.server 8000
   ```

   Use your volume's folder for `D:\Volumes\MyVolume`. The address answers only on this computer. To view from
   another computer, run this step and Viking on that computer against a copy of the volume.

2. Start Viking, click **Anonymous**, and on **Select Volume** type `http://localhost:8000/Compare.VikingXML` in
   **Volume URL:** under **Advanced: Enter Volume URL Manually**. On **Select Segmentation Service**, click **None**.
3. Go to a place you know, e.g. a cell body or a process that crosses many sections.
4. Choose **Volume → Transform → TrialS2V1**, then **SliceToVolume1**, and back. The view redraws in place
   ([Choose the volume transform](choose-the-volume-transform.md)).
5. Under each transform, step through the sections with **=** and **-**. Under the better one, membranes continue
   from section to section and a process stays put; under the worse one it jumps sideways or doubles.

Without an annotated volume, Viking shows only the images, so nobody's annotations are at stake. When done:

```powershell
docker stop nornir-compare-web
```

## 7. Adopt or discard

**Adopt:** put the trial's pairs into the volume's own group (the `Manual` folder, or a re-refine of the whole
group) as in [Try registration settings side by side](try-registration-settings-side-by-side.md), step 4, and let
`TEMAlign` build `SliceToVolume1` from them. Never rename or copy `TrialS2V1` over `SliceToVolume1`: the volume's
metadata would no longer match the files. On an annotated volume, refresh the annotations once
afterwards ([Update volume positions](update-volume-positions.md)).

**Discard**, or clean up after adopting:

```bash
nornir-build RemoveStosGroup "$VOL" -StosGroup TrialS2V -Downsample 1
nornir-build RemoveStosGroup "$VOL" -StosGroup TrialS2V -Downsample 16
mkdir -p "$VOL/../set-aside"
mv "$VOL/TEM/TrialS2V1" "$VOL/TEM/TrialS2V16" "$VOL/TEM/TrialS2V1.zip" "$VOL/Compare.VikingXML" "$VOL/../set-aside/"
```

Each `RemoveStosGroup` prints `Removed Stos group TrialS2V1 with transforms downsampled by 1` and leaves the folder
on disk, hence the `mv`. The `TrialS2V` map stays in the block: no pipeline removes a StosMap, and nothing reads it
unless you name it. Remove the trial refine group as on the side-by-side page, step 5.

A later `TEMAlign` leaves the trial groups and `Compare.VikingXML` as they are; on the tutorial volume it did not
touch them.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `SliceToVolume` exits 0 at once, no `Mapping 696 -> 695` lines, no new group | `-InputGroup` was given with its downsample (`GridTrial16`), so it named a group that does not exist. | `-InputGroup GridTrial -Downsample 16`. |
| `Select matched nothing; skipping the rest of this step. ... StosGroup[@Name='TrialS2V32']` | `-InputDownsample` of `ScaleVolumeTransforms` is not the one the trial was built at. | Use the `-Downsample` from step 2. |
| `SliceToVolume` stops with a list of pairs that have no transform | The trial group lacks a pair the map names (e.g. a refine with `-MappedSections`). | Refine those pairs into the trial too. |
| Re-running step 2 with other settings changes nothing | Nornir redoes a slice-to-volume only when its input pairs change; the settings are not compared. | Use a new `-OutputGroup` name for each setting you try. |
| `has no volume path: pass -Host <volume URL> ...` | `-Host` left out in step 4. | Add `-Host` as in step 4. |
| The two transforms look the same on a two-section volume with different blend settings | With one pair there is no chain to blend: on the tutorial volume `SliceToVolume` with and without `-NoLinearBlend` wrote the same file. | Try chaining settings on a volume with more sections. |
