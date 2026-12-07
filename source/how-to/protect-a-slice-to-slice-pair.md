---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (SetMosaicLock, SetTransformLock, SetFilterLock walk Block/Section/Channel only)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/stosgroupnode.py (ManualInputDirectory, PathToManualTransform, misnamed Manual warning)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosgroup_workers.py (decide_stos_grid_refine_need: Manual always wins; locked output skipped)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (brute_stos_needs_replacement, Copy manual override stos file to output, Manual override ... was NOT used)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/vikingvolume.py (adopted pairs created Locked)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (StosBrute64, Grid32, Grid16, SliceToVolume from Grid16)"
  - "image:nornir:prod-1.7.32 behaviour (a local pre-release build) and nornir-buildmanager 1.7.34, run on copies of the Nornir tutorial volume"
---

# Protect a slice-to-slice pair

Keep one section pair's registration through later `TEMAlign` runs by putting a copy of its `.stos` file in the
group's `Manual` folder. The lock pipelines do not reach pairs.

A {term}`slice-to-slice transform` (a pair) lines one section up with its neighbour. Tracers follow neurites across
it, so a pair that was right, by hand or by Nornir, should stay right. `TEMAlign` registers a pair again whenever its
inputs change: new section images, a changed brute-force result, or a changed earlier refine. That can replace a good
pair with a worse one.

## What protects a pair, and what does not

| Protection | Reaches pairs? |
|---|---|
| `SetMosaicLock`, `SetTransformLock`, `SetFilterLock` | No. They walk `Block/Section/Channel` only and never touch a {term}`StosGroup`. On the tutorial volume, `SetTransformLock -Sections 695,696` left every StosGroup's `VolumeData.xml` without a lock. |
| A file in the group's `Manual` folder | Yes. It is the pair's result in that group on every run: copied over the group's file, never registered again. |
| `Locked="1"` on the pair in the group's `VolumeData.xml` | Yes, but no pipeline sets or clears it. Only [`AdoptVikingVolume`](adopt-an-old-viking-volume.md) creates locked pairs. |

Use the `Manual` folder. It is the same mechanism a hand fix from Pyre uses
([Correct a registration in Pyre](correct-a-registration-in-pyre.md)).

## Choose the group

`TEMAlign` builds the pairs in three groups, each from the one before, and builds the volume from the last:

1. `StosBrute64`: the rough pose, on {term}`blob filter` images at {term}`downsample` 64.
2. `Grid32`: the first grid refine, at downsample 32.
3. `Grid16`: the second grid refine, at downsample 16. `SliceToVolume` uses these.

| You want | Put the file in |
|---|---|
| The pair exactly as it is now, in the volume | `Grid16/Manual` |
| A hand fix at downsample 32, still improved by the second refine | `Grid32/Manual` (what Pyre does) |
| Only the rough pose fixed | `StosBrute64/Manual` |

## Before you start

- A shell in the build appliance with the volume folder in `VOL` ([Build a volume](build-a-volume.md)).
- The pair is right now. Check it first ([Find bad section pairs](find-bad-section-pairs.md),
  [Score a hand fix against the automatic pair](score-a-hand-fix-against-the-automatic-pair.md)).
- No pipeline running on the volume.

## 1. Find the pair's file

Pairs are named `<mapped>-<control>_ctrl-<channel>_<filter>_map-<channel>_<filter>.stos`:

```bash
ls "$VOL/TEM/Grid16" | grep '^696-695_'
```

```text
696-695_ctrl-TEM_Leveled_map-TEM_Leveled.stos
```

## 2. Copy it into Manual

```bash
PAIR=696-695_ctrl-TEM_Leveled_map-TEM_Leveled.stos
md5sum "$VOL/TEM/Grid16/$PAIR" > "$VOL/../pair-before.md5"
mkdir -p "$VOL/TEM/Grid16/Manual"
cp -p "$VOL/TEM/Grid16/$PAIR" "$VOL/TEM/Grid16/Manual/"
```

Keep the name exactly. A file in `Manual` is used only when its name is the same as the pair's file in the group
folder. On the next run Nornir rewrites the image lines at the top of the `Manual` copy so they point to the images
from the `Manual` folder (`../../0695/...`); the transform itself is not changed.

## 3. Run TEMAlign as usual

```bash
TEMAlign "$VOL" -stop-after RefineSectionAlignment#2
```

When the group's file differs from the `Manual` one, the log says
`Copy manual override stos file to output: <pair file>`; otherwise the pair is left as it is. Either way it is not
registered again. On the tutorial volume, `Grid16` was thrown away and built again
([RemoveStosGroup](remove-or-re-run-a-transform-or-stosgroup.md)): with the pair in `Grid16/Manual` it came back byte
for byte the same; without it, the pair was refined again and came back different (before Nornir 1.7.35). From 1.7.35 a
refine is reproducible, so an automatic pair refined again comes back the same, but a hand fix is still replaced by
the automatic result.

Check it against the checksum from step 2:

```bash
md5sum -c "$VOL/../pair-before.md5"
```

`OK` means the pair is unchanged.

Then build the volume and, on an annotated volume, refresh the volume positions, as after any registration work
([Update volume positions](update-volume-positions.md)).

(protect-pair-images-change)=

## When a section's images change

A file in `Manual` wins even when the images it was made on are rebuilt. Nornir checks only that the group's file
matches the `Manual` file, not that the images still match. So when a section's {term}`mosaic` is replaced or
rebuilt (a new prune cutoff, a manual offset, a rescued section), every protected pair that uses that section may now
be wrong:

1. List the protected pairs of the section, as mapped or as control:

   ```bash
   ls "$VOL"/TEM/*/Manual/ | grep -E '(^696-|-696_)'
   ```

2. Look at each in Pyre. If membranes no longer continue, take the file out (below) and register the pair again, or
   fix it by hand ([Correct a registration in Pyre](correct-a-registration-in-pyre.md)).

The same applies when a section is marked damaged: a hand fix for a pair the chain no longer uses is dropped, with
an error (see Troubleshooting).

## Take the protection off

Move the file out of `Manual` (keep it outside the volume folder) and re-run the refines:

```bash
mkdir -p "$VOL/../set-aside"
mv "$VOL/TEM/Grid16/Manual/$PAIR" "$VOL/../set-aside/"
TEMAlign "$VOL" -start-at RefineSectionAlignment#2 -stop-after RefineSectionAlignment#2
```

The log says `Cleaning <path to the pair>` and the pair is refined again from `Grid32`. On the tutorial volume
(before Nornir 1.7.35) the new file differed from the one that was protected. A protected hand fix is always replaced by
the automatic result, so look at the pair again afterwards.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `Manual override <path> is ignored: StosGroup <group> uses Manual/<file name> for section pair <pair>` | The file in `Manual` is for this pair but has another name, so it is not used. | Rename it to the name in the message. |
| `Manual override <file> for <mapped> -> <control> was NOT used: input group <group> has no <mapped> -> <control> transform ...` | The pair is no longer in the chain (a section marked damaged, or a pair missing in the group before). | If the pair is still wanted, register it again ([Handle damaged and missing sections](handle-damaged-and-missing-sections.md)); otherwise move the file aside. |
| No `Copy manual override` line, and the pair changed | The file is in another group's `Manual` folder, or its name differs. | Step 1 and step 2 on the group you chose. |
| A protected pair looks wrong after a rebuild | One of its sections' images changed. | {ref}`protect-pair-images-change`. |
| A file appears in `Manual` that you did not put there | A hand fix from Pyre or the review site. | It is a protection like yours; keep it unless you mean to remove it. |

Removing or re-running a whole group, or a single unprotected pair, is in
[Remove or re-run one transform or StosGroup](remove-or-re-run-a-transform-or-stosgroup.md). Backups include the
`Manual` folders ([Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md)).
