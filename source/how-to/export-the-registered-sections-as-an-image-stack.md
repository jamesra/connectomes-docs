---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (MosaicToVolume -OutputTransform ChannelToVolume; Assemble -Filters '^(Leveled|Quantized)$' -Downsample 32 -Transform ChannelToVolume -ChannelPrefix Registered_; AdjustAssembledContrast -Downsample 32; ExportImages -Downsample 32 -Output $VOLUME_DIR/Registered)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (Assemble, AdjustAssembledContrast, ExportImages arguments)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py (RequireAssembleTiles; AssembleTransformScipy: 'Cropping assembled image to volume boundary')"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/reporting.py (CopyImage: relative -Output from the folder above the volume, RemoveOutdatedFile, 'Unable to find or generate image to be copied')"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.36 (sha256:50bc0b94f54a), 2026-12-07, CPU, a nine-section volume made from the Nornir tutorial capture (crushed sections): the three commands at downsample 16 (54 s), ExportImages at a level not assembled, a relative -Output, and a plain TEMAlign afterwards with an md5 of the downsample-32 Registered images before and after"
  - "nornir:nornir-buildmanager 4e671ec, release 1.7.38 (reporting.py CopyImage and _assembled_image_levels: a filter assembled at other levels fails with NornirUserException; a filter never assembled is skipped with the warning)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.38 (sha256:e443ae1301f5), 2026-12-07, CPU, a four-section crushed volume from the Nornir tutorial capture: ExportImages -Filters Leveled -Downsample 16 before step 1 (exit 1, the message quoted), after step 1 only (exit 1, assembled downsamples 32, 64), after steps 1 and 2 (exit 0, four PNGs); -Downsample 64 exported from the level-32 image (exit 0)"
---

# Export the registered sections as an image stack

Write one aligned image per section at a finer resolution than the `Registered` folder `TEMAlign` makes, to open as a
stack in Fiji or another image tool.

`TEMAlign` already exports every section, placed in the volume, to `$VOL/Registered` at {term}`downsample` 32: a
quick stack for checking the alignment, where a cell body is a few pixels across. To follow a neurite, measure a
soma or show tissue in a figure outside Viking, you need a finer stack. The images are made the same way as
`TEMAlign`'s: each section's mosaic is passed through its {term}`slice-to-volume transform` (`SliceToVolume1`), so
they show the same alignment the volume report shows ([which transform each consumer
uses](../reference/which-transform-each-consumer-uses.md)). Nothing in the volume's registration changes.

## Before you start

- `TEMAlign` has run to the end, and the alignment is good
  ([Read the volume report for registration faults](read-the-volume-report-for-registration-faults.md)).
- A shell in the build appliance with the volume folder in `VOL`
  ([Run the build appliance](run-the-build-appliance.md)), and no other pipeline running on the volume.
- Room on the share. Each halving of the downsample makes every image four times larger; see
  [Disk space and run time for a volume](../reference/volume-disk-space-and-run-time.md). The whole of each section is
  assembled in memory, so start at 16 or 8 and go finer only on a small volume.

## 1. Assemble the sections in the volume

```bash
DS=16
nornir-build Assemble "$VOL" -Channels '(?!Registered)' -Filters '^(Leveled|Quantized)$' -Downsample $DS -NoInterlace -Transform ChannelToVolume -ChannelPrefix Registered_
```

This adds level 16 to each section's `Registered_TEM` channel, next to `TEMAlign`'s level 32. Every image is cropped
to the volume's bounds (the log says `Cropping assembled image to volume boundary` once per section), so all images
have the same size and line up pixel for pixel.

## 2. Make the 8-bit images

```bash
nornir-build AdjustAssembledContrast "$VOL" -Channels Registered -InputFilter Quantized -OutputFilter Leveled -Downsample $DS
```

A crushed section's assembled image holds stored codes; this maps them through the section's display range into the
`Leveled` filter, as `TEMAlign` does at 32. On a volume imported without crushing (its `Leveled` filter has tiles),
step 1 already wrote the `Leveled` images: skip this step.

## 3. Copy them out

```bash
nornir-build ExportImages "$VOL" -Channels Registered -Filters Leveled -Downsample $DS -Output "$VOL/../$(basename "$VOL")-Registered$DS"
```

The folder gets one PNG per section, named as in `$VOL/Registered` (`0695_Registered_TEM_Leveled.png`, ...). On the
test volume, the downsample-16 images were 640 x 631 pixels against 320 x 316 at 32, and the three steps took 54 s
for nine sections.

Write to a folder of its own, not to `$VOL/Registered`: the names are the same at every downsample, and `ExportImages`
replaces a file that is older than its source, so an export there would replace the downsample-32 files. A relative `-Output` is taken from the folder above the volume, not from
the current folder.

## 4. Open the stack

In Fiji: **File → Import → Image Sequence**, and pick the folder. Sections sort by number.

For measurements, set the scale (**Image → Properties**):

- **Pixel width and height:** the section's pixel spacing times the downsample. The pixel spacing is under the
  defocus plot in the [mosaic report](read-the-mosaic-report.md), in Å per pixel: 21.76 Å on the tutorial volume,
  so 2.176 nm × 16 = 34.8 nm at downsample 16.
- **Voxel depth:** the section thickness, from the capture records (70 nm on RC1;
  [Example volumes](../reference/example-volumes.md)).

The images are in volume space; Viking shows the same frame when it opens the volume with `SliceToVolume1`.

A later plain `TEMAlign` leaves the extra level alone and rewrites nothing at 32 (tested). After a registration
change, run steps 1 to 3 again: the stack shows the registration it was made with.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `NornirUserException: ExportImages: section <n>, channel Registered_TEM, filter Leveled has no downsample <DS> image and it cannot be made from a finer one (assembled downsamples: 32). Assemble that level first or export an assembled one. <path>`, exit 1 | Steps 1 and 2 have not run at that downsample (Nornir 1.7.38 and later). After step 1 alone, the list has no `<DS>` either: step 2 makes the `Leveled` image. | Run steps 1 and 2 with the same `DS`. |
| `WARNING ... CopyImage - Unable to find or generate image to be copied: <path>`, and the command ends without an error | Nornir 1.7.37 or earlier: the same cause as the line above, which those versions only warn about and export nothing. From 1.7.38 this warning is only for a filter that was never assembled at any level (such as `Raw8`); those are skipped. | Run steps 1 and 2 with the same `DS`. |
| `Assemble: section <n> channel TEM: filter(s) Leveled have no tiles to assemble; this channel's tiles are in Quantized. ...` | `-Filters` names only `Leveled` on a crushed section. | Use `-Filters '^(Leveled|Quantized)$'` as in step 1. |
| The export folder is empty or missing, and no warning | `-Output` was relative, so it went to the folder above the volume. | Look there, or give a full path. |
| Images in `$VOL/Registered` are larger than before | The export went to `$VOL/Registered`. | Delete the PNG files in `$VOL/Registered`, then `TEMAlign "$VOL" -start-at ExportImages` copies the downsample-32 images back. |
