---
page-kind: how-to
sources:
  - "media/scripts/volume_frame_check.py (this page's script)"
  - "Viking:Geometry/Transforms/GridTransform.cs (TrianglesForGrid: two triangles per grid cell, the split the script uses)"
  - "Viking:Geometry/GridTransformFactory.cs (grid .stos: regular lattice over the mapped section, control points in the volume)"
  - "Viking:SqlGeometryAnnotationExtensions/VolumeCache.cs (VolumeShape, VolumeX, VolumeY written through the default transform at every save)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/VolumePositionUpdateLauncher.cs (refresh through DefaultVolumeTransform)"
  - "RC1 OData Locations: X, Y are 0 for lines (TypeCode 5); a closed curve's first MosaicShape vertex maps exactly onto its first VolumeShape vertex; a closed curve's X, Y is 5 to 55 px from the mapped centre even on current sections (checked 2026-12-06)"
  - "Rehearsal 2026-12-12, RC1 OData after the volume-position update: volume_frame_check.py --volume RC1 --sections 1-3"
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (SliceToVolume1 and SliceToVolumeLinear1, grid .stos, readable without an account)"
---

# Check that an annotated volume's positions are all in one frame

Find the locations whose stored volume position (`VolumeX`, `VolumeY` in OData) was written through another
registration than the volume's current default, after a rebuild, a default-transform switch or an
**Update Volume Positions** run. Read-only.

Viking stores each annotation in its section's {term}`mosaic space` and keeps a copy in {term}`volume space`, mapped
through the volume's default {term}`StosGroup` when the location is saved
([Mosaic space and volume space](../explanation/annotation-data-model.md#mosaic-space-and-volume-space)). Viking
draws from the mosaic copy, so it always looks right. OData, the CSV and SWC exports and every analysis script read
the volume copy. If some sections or some locations hold an older copy, a cell jogs where they meet, and its lengths,
angles and synapse depths come out wrong.

The script maps every location again, from its mosaic position through each StosGroup in the volume's VikingXML,
and compares the result with the stored copy. A location that matches the default group within 2 pixels is in the
current frame. One that matches another group is in that frame. One that matches none was written through a
registration the VikingXML no longer lists, most often the one before the last rebuild.

## Before you start

- Python 3.10 or later.
- The volume's VikingXML address (the one Viking opens). The script defaults to the RC1 address. It reads the
  `.stos` files next to the VikingXML, as Viking does; it needs no account.

## 1. Install and download

1. Make a folder and open a terminal in it. Install the packages:

   % check: run
   ```console
   python -m pip install requests numpy
   ```

2. Download {download}`volume_frame_check.py <../../media/scripts/volume_frame_check.py>` into the folder.

## 2. Check a few sections

% check: run
```console
python volume_frame_check.py --volume RC1 --sections 1-3
```

It prints the groups it found and the group it expects (`DefaultStosGroup` in the VikingXML, else the first group),
then one row per section:

```text
VikingXML groups: SliceToVolume1, SliceToVolumeLinear1; expected frame: SliceToVolume1
    Z locations       SliceToVolume1 SliceToVolumeLinear1   none  median px to SliceToVolume1
    1      1142                 1142                    0      0  0.0
    2      1140                 1140                    0      0  0.0
    3      1130                 1130                    0      0  0.0
Totals: SliceToVolume1 3412, SliceToVolumeLinear1 0, none 0, no transform 0
Locations not in SliceToVolume1: 0
```

These are RC1's first three sections, whose stored positions are all in the expected frame.

| Column | Means |
|---|---|
| `locations` | Locations checked on the section. |
| One column per group | Locations whose stored position matches that group within `--tolerance` (default 2 px). |
| `none` | Locations that match no group in the VikingXML. |
| `median px to <group>` | Median distance between the stored position and the expected group's mapping. `0.0` when the section is current. |

A healthy section has every location under the expected group and a median of `0.0`.

## 3. Check the whole volume

% check: skip reads every section of RC1; takes minutes
```console
python volume_frame_check.py --volume RC1 --out rc1_frames.csv
```

It reads every section, so it takes minutes on a large volume. Another volume: `--volume <name> --vikingxml <its VikingXML address>`. Check against
a group other than the default (before a switch, for example): `--expect SliceToVolumeLinear1`.

`rc1_frames.csv` lists every location not in the expected frame: `ID`, `Z`, `TypeCode`, the mosaic and stored
positions compared, `LastModified`, the `Frame` it matched (or `none`), and its distance to each group.

## 4. Read the result

| What you see | Cause | What to do |
|---|---|---|
| Whole sections under `none` with a median of tens to hundreds of pixels; their locations' `LastModified` is older than the section's `.stos` | The section was re-registered and positions were not refreshed | [Update volume positions](update-volume-positions.md) for those sections |
| Whole sections under another group | Those positions were refreshed while that group was the default | Refresh them under the current default ([Switch a published volume's default transform safely](switch-a-volumes-default-transform.md), step 6) |
| A few locations under another group or `none` on an otherwise current section, recently modified | Saved from a Viking whose default was another group (an older Viking, or saved before the VikingXML changed) | Update volume positions for that section |
| A handful of locations on a stale section counted under another group, a few pixels from it | Coincidence: the old frame happens to lie near that group there | None; read the section's median |
| `no group has a transform for this section` | The section is not in any group of the VikingXML (a damaged or missing section) | None; Viking cannot place it either ([Handle damaged and missing sections](handle-damaged-and-missing-sections.md)) |

## What the result means for the tissue, and what it cannot show

A location outside the expected frame is a measurement problem, not a tissue finding: the cell is where the
annotator drew it, on the mosaic, and Viking shows it correctly. What is wrong is the copy that analyses read, so
lengths across sections, angles, distances between contacts on different sections and depths in a layer come out
too large or too small for the affected sections. The check cannot say whether a registration itself is good (a
volume can be perfectly in one frame and still be misaligned; see [Alignment theory](../explanation/alignment-theory.md)),
nor how far a stale position is from the true tissue, only how far from the current registration. Within one
section, distances are unaffected.

Lines and outlines are compared by the first vertex of their shape (`MosaicShape`, `VolumeShape`), points and
circles by `X`, `Y`; both are exact when the copy is current. Only grid `.stos` files are read, the kind Nornir
writes for slice-to-volume groups.

Re-run the check after the fix: every section should show its locations under the expected group.
