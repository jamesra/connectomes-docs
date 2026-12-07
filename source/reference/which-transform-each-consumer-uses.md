---
page-kind: reference
sources:
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs (DefaultStosGroup read at line 653; ChooseDefaultVolumeTransform, line 850: DefaultStosGroup if loaded, else first StosGroup in file order)"
  - "Viking:Clients/VolumeModel/Volume.cs (before 73fe4a7d: DefaultStosGroup read and not used, the group of the first .stos to finish loading became DefaultVolumeTransform; ChooseDefaultVolumeTransform from 73fe4a7d; BareStosGroupName adds bare stos groups to the file order from b9a6d652)"
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs (b9a6d652 port staged, not committed, on 2026-12-06)"
  - "Viking:Clients/Jotunn/VolumeViewModel/VolumeViewModel.cs (ActiveVolumeTransform starts at DefaultVolumeTransform)"
  - "Viking:SqlGeometryAnnotationExtensions/VolumeCache.cs (Basis: the stored volume cache is written through the default transform, never the one on screen)"
  - "Viking-Net4.8:SqlGeometryAnnotationExtensions/VolumeCache.cs (same rule in the Net4.8 client)"
  - "Viking:Clients/Viking/WebAnnotation/UI/VolumePositionUpdateLauncher.cs (line 144: refresh needs the default transform loaded)"
  - "Viking:Clients/VikingAU/Program.cs (line 481) and Clients/VikingAU/MosaicRemap.cs (line 209): DefaultVolumeTransform"
  - "Viking:Servers/Identity.Models/AnnotationContext.cs (RegistrationName, shown as Registration)"
  - "Viking:Servers/GrpcSectionCorrectionService/IdentityAssignmentClient.cs (line 153: RegistrationName is the set's StosGroup)"
  - "Viking:Servers/GrpcSectionCorrectionService/CorrectionRebuildRunner.cs (GroupByCorrectionKey; line 260: blank group falls back to Rebuild:StosGroups)"
  - "Viking:Servers/SectionCorrectionBuilder/CorrectionPublisher.cs (ParseGroups, line 483: blank falls back to the volume's DefaultVolumeTransform, or None)"
  - "Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.CorrectionShim.cs (line 258: the set of ActiveVolumeTransform)"
  - "Viking:Servers/DataExport/Controllers/MorphologyController.cs (line 314: blank Corrections:StosGroup means no correction, from 5d493dad; before it, the first set by StosGroup name) and Servers/DataExport/appsettings.json (StosGroup empty)"
  - "Viking:gRPC_Protos/SectionCorrection/section_correction_v2.proto (CorrectionSetId: volume and StosGroup in every request)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (MosaicToVolume, line 2516: -InputGroup default SliceToVolume, -InputDownsample default 1; ExportTrainingData)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (lines 69-75: CreateVikingXML order, MosaicToVolume without -InputGroup, Assemble Registered_, MosaicReport -Output VolumeReport, ExportImages Registered)"
  - "Sam2Trainer:sam2_segmentation_trainer/data/projection.py (find_correction_set line 468; projector_for_volume lines 709 and 726: the correction set's group, chained groups refused)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.34 (sha256:49d1418d27a5) tutorial volume, 2026-12-06: InputTransformChecksum of 696's ChannelToVolume_Untranslated equals the Checksum of SliceToVolume1's 696 transform, not SliceToVolumeLinear1's"
---

# Which transform each consumer uses

Which {term}`StosGroup` each program reads to place a section in {term}`volume space`, so you know what follows when
you rebuild a group, reorder the VikingXML or change an annotation context.

`TEMAlign` publishes two whole-volume registrations, `SliceToVolume1` and `SliceToVolumeLinear1`
([SliceToVolume1 and SliceToVolumeLinear1](../explanation/slicetovolume1-and-slicetovolumelinear1.md)). Few
consumers name one: most take "the default", and the rule for the default differs between programs.

(which-transform-viewing)=
## Viewing

| Consumer | Transform | How it is chosen |
|---|---|---|
| Viking 1.2.157 and later ([not yet released](../how-to/install-viking.md#viking-versions)) | The default transform. On a volume built by Nornir: `SliceToVolume1`. | `DefaultStosGroup` on `<Volume>` in the VikingXML if that group loads; otherwise the first `<StosGroup>` in the file. A volume whose `.stos` are listed as bare `<stos>` elements (no `<StosGroup>`, as on RPC3) still takes whichever group's first `.stos` loads first; the fix for that (Viking `dev` `b9a6d652`) is not yet in Viking-Net4.8. An annotator can switch under **Volume → Transform**; the choice lasts until Viking closes ([Choose the volume transform](../how-to/choose-the-volume-transform.md)). |
| Viking before 1.2.157; the gRPC Viking client, Jotunn and the correction builder (Viking `dev` before `73fe4a7d`) | Usually the first group listed. | The group whose first `.stos` finished loading first. `DefaultStosGroup` is read but not used. Builds from Viking `dev` `73fe4a7d` on follow the 1.2.157 rule above; from `b9a6d652` bare `<stos>` elements count too, each group placed by its first `<StosGroup>` or bare `<stos>` in the file (its `GroupName`, else `<type> <pixelSpacing>`), so RPC3 always defaults to `SliceToVolumeLinear1`, its first group. |
| Viking's correction shift | The {term}`correction set` of the transform ticked under **Volume → Transform**. | No set for that group, or **None**: no shift ([Section corrections for annotators](../explanation/section-corrections-for-annotators.md)). |

The **Registration** field of an {term}`annotation context` in Identity does not choose Viking's transform. Viking
uses it only to match the context to the volume; the correction service reads it (below).

## Stored positions and corrections

| Consumer | Transform | How it is chosen |
|---|---|---|
| Stored volume positions (`VolumeShape`, `VolumeX`, `VolumeY`) | The default transform of the Viking that last saved the location or refreshed it. Never the transform on screen. | Written at every save; rewritten by **Annotation > Update Volume Positions…** ([Update volume positions](../how-to/update-volume-positions.md)) and by VikingAU's remap commands. If the default transform has not loaded, the save is refused. |
| Section-correction service: which sets it builds | One set per annotation database and StosGroup: the **Registration** of each context assigned to the service. | **Registration** empty: the service setting `Rebuild__StosGroups`; that empty too: the volume's default, by the Viking `dev` rule above. A volume with no transforms, or `None`: one set named `None` ([Operate the section-correction service](../how-to/operate-the-section-correction-service.md)). |
| `CorrectStructures` and the other correction calls | The StosGroup named in the request. | Every request carries the set (volume and StosGroup). |

## Nornir outputs

| Consumer | Transform | How it is chosen |
|---|---|---|
| Registered images (`Registered_*` channels, `$VOL/Registered`) | `SliceToVolume1` | `MosaicToVolume` passes each section's `Grid` mosaic through `-InputGroup` (default `SliceToVolume`) at `-InputDownsample` (default `1`); `TEMAlign` passes neither. `VikingXML` order and `DefaultStosGroup` play no part. |
| Volume report (`VolumeReport.html`) | `SliceToVolume1` | It shows the `Registered_*` images above. |
| `Grid32.VikingXML` | `Grid32` | `TEMAlign` writes it after the first grid refine, for checking pairs; it lists no slice-to-volume group. |
| `ExportTrainingData` | None | Crops are cut from each section's mosaic ({term}`mosaic space`). |

## Exports and analysis

| Consumer | Transform | How it is chosen |
|---|---|---|
| OData `Locations` (`VolumeX`, `VolumeY`) and the CSV and SWC scripts that read it | The stored volume positions. | See above. |
| Morphology export (`/Export/Morphology/tlp` or `json`) | Positions: the stored ones. Correction (once the export is redeployed): one correction set. | `Corrections:StosGroup` in the export's settings. Empty (the default): from Viking `5d493dad` (after the next Export redeploy) no correction, with a warning in the log; earlier builds pick the volume's first set by name ([Corrected positions in exports](../explanation/corrected-positions-in-exports.md)). |
| Network exports (TLP, JSON, GraphML) | None | No positions. |
| Sam2Trainer neighbour outlines (`adjacent_poly_seed` training prompts) | The StosGroup of the volume's correction set, or the one configured. | Used only when the volume has exactly one set or a group is configured, and only if every section maps straight to one reference section; a chained group is refused and outlines keep the centroid placement. |

## What follows from the table

- **Rebuilding `SliceToVolume1`** changes the registered images and the volume report at once, the correction sets
  at the service's next rebuild, and the stored volume positions only after
  [Update volume positions](../how-to/update-volume-positions.md).
- **Making `SliceToVolumeLinear1` the default**
  ([Switch a published volume's default transform safely](../how-to/switch-a-volumes-default-transform.md)) moves Viking and every position saved from then on to it. The registered images and
  the volume report stay on `SliceToVolume1`. Positions saved before stay in the old frame until you refresh them,
  so OData mixes two frames in between.
- **Pin the correction set** by entering the StosGroup in the context's **Registration** in Identity. Left empty,
  the service follows the Viking `dev` rule. `dev` reads `DefaultStosGroup` from `73fe4a7d`, but the deployed correction
  service (1.8.0) was built before it and still uses the old rule.
- **The Morphology export's correction** should name the volume's default in `Corrections:StosGroup`. From Viking
  `5d493dad` (after the next Export redeploy) an empty setting exports uncorrected positions; before it, on a volume
  with sets for `grid16` and `SliceToVolume1`, it picked `grid16`, another group's correction.

## Check it on a volume

`MosaicToVolume` records which slice-to-volume transform it used: the `InputTransformChecksum` of a section's
`ChannelToVolume_Untranslated` transform is the `Checksum` of that section's `.stos` in the group. For section 696:

```bash
grep -o 'InputTransformChecksum="[^"]*" InputTransformType="Grid"' "$VOL/TEM/0696/TEM/VolumeData.xml"
grep -o ' Checksum="[^"]*"' "$VOL/TEM/SliceToVolume1/VolumeData.xml" "$VOL/TEM/SliceToVolumeLinear1/VolumeData.xml"
```

On the tutorial volume the first line printed `a993cebde8f98b02a1b7cfb454cc7f2d`, the checksum in
`SliceToVolume1`; `SliceToVolumeLinear1` has another.
