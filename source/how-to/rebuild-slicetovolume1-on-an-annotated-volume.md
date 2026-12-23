---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (SliceToVolume step; CreateVikingXML -StosGroup SliceToVolume1 -StosGroup SliceToVolumeLinear1; MosaicToVolume)"
  - "Viking:Servers/GrpcSectionCorrectionService/CorrectionRebuildHostedService.cs (check interval, quiet minutes, weekly cron)"
  - "Viking:Servers/SectionCorrectionBuilder/SqlMorphologyLoader.cs (maps mosaic X, Y through the group; stored VolumeX, VolumeY not read)"
  - "Viking-Net4.8:Clients/Viking/WebAnnotation/UI/VolumePositionUpdateLauncher.cs (refresh through DefaultVolumeTransform)"
  - "Viking:SqlGeometryAnnotationExtensions/VolumeCache.cs (every save writes the volume cache through the default transform)"
  - "RC1 OData and VikingXML, 2026-12-06: positions on sections re-registered on 2026-12-03 still in the earlier frame (media/scripts/volume_frame_check.py)"
---

# Rebuild SliceToVolume1 on an annotated volume

The order of steps when a volume's {term}`slice-to-volume transform` is rebuilt after annotators have traced in it:
registration, then the correction set, then the stored volume positions, then a check.

Annotations are stored in each section's {term}`mosaic space`, so rebuilding `SliceToVolume1` does not move them on
their tissue. What goes stale is everything derived through it: the stored volume positions (`VolumeX`, `VolumeY`,
`VolumeShape`) that OData, the exports and analysis scripts read, and the {term}`correction set` Viking and the
exports apply. Until both are rebuilt, distances, angles and synapse depths measured across sections mix two frames.
Which program reads what: [Which transform each consumer uses](../reference/which-transform-each-consumer-uses.md).

## 1. Before you start

1. Lock the mosaics of every annotated section, so the run cannot rebuild a mosaic and move tissue under the
   annotations ([Keeping annotations safe while rebuilding](../explanation/keeping-annotations-safe-while-rebuilding.md)).
2. Back up the volume's registration ([Back up and roll back a whole volume](back-up-and-roll-back-a-volume.md)).
3. Tell the annotators. Locations saved between step 2 and step 4 are written in the new frame while older ones stay
   in the old one; that is expected and step 4 fixes it.
4. Note the volume's default transform. If it is `SliceToVolumeLinear1`, step 2 rewrites the VikingXML with
   `SliceToVolume1` first and you must make Linear the default again
   ([Switch a published volume's default transform safely](switch-a-volumes-default-transform.md), step 3).

## 2. Rebuild the registration

Change the input you meant to change (a pair fixed in Pyre, a StosMap edit, a damaged section), then run from the
slice-to-volume step:

```bash
TEMAlign "$VOL" -start-at SliceToVolume
```

Pairs and groups: [Re-run a build after a change](re-run-a-build-after-a-change.md) and
[Remove or re-run one transform or StosGroup](remove-or-re-run-a-transform-or-stosgroup.md). To see the result before
it replaces `SliceToVolume1`, build it as a trial first:
[Build a trial slice-to-volume and compare it in Viking](build-a-trial-slice-to-volume-and-compare-it-in-viking.md).

`TEMAlign` also rebuilds the registered images and the volume report from the new group, and rewrites the
VikingXML.

## 3. Rebuild the correction set

The correction service notices the changed `.stos` files at its next check (default every 24 h, once the volume has
had no edits for an hour) and rebuilds the set. To have it now, rebuild the volume from the menu:
[Operate the section-correction service](https://github.com/jamesra/Viking/blob/dev/guides/how-to/operate-the-section-correction-service.md), step 3. The set is built from
the mosaic positions mapped through the new group, not from the stored positions, so it does not wait for step 4.

## 4. Refresh the stored volume positions

In Viking, once the volume has loaded: [Update volume positions](update-volume-positions.md), with **Sections**
blank (all sections) or the sections whose `.stos` changed. Run it after the last registration fix of the batch,
not after each one.

## 5. Check that every position is in the new frame

[Check that an annotated volume's positions are all in one frame](check-that-an-annotated-volumes-positions-are-in-one-frame.md).
Every section should show all its locations under the default group. A section with many locations under `none`
was missed in step 4.

## What does not change

- The annotations on their tissue, in Viking.
- The registered images and figures made before the rebuild: they stay in the old frame. Make them again if you
  compare them with new exports.
