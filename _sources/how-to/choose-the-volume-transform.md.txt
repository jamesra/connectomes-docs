---
page-kind: how-to
sources:
  - "viking-net48:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs at 42aea291e"
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.cs (menuVolume_DropDownOpening, OnVolumeTransformClicked, OnVolumeTransformChanged, CancelCommandOnTransformChange)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs (Volume menu, Transform item)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.Designer.cs (menuStrip: Edit, Volume, Section, Commands, merged into the main menu bar)
  - Viking-Net4.8:Clients/Viking/NGVV/ViewModels/VolumeViewModel.cs (ActiveVolumeTransform starts at DefaultVolumeTransform; identity for a section the transform lacks)
  - Viking-Net4.8:Clients/VolumeModel/Volume.cs (StosGroup names, DefaultVolumeTransform)
  - Viking-Net4.8:Clients/Viking/MeasurementExtension/MeasureCommand.cs (mosaic distance only with a transform)
  - Viking-Net4.8:Clients/Viking/NGVV/UI/Controls/SectionViewerControl.CorrectionShim.cs (corrections follow the active transform)
  - nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (LinearizeVolume)
  - nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (LinearBlendStosGroup)
  - nornir:docs/guides/tem_scripts.rst (SliceToVolume, ScaleVolumeTransforms, LinearizeVolume, CreateVikingXML)
  - "RC1 VikingXML:https://storage2.connectomes.pitt.edu/RC1_Crush/SliceToVolume.VikingXML (StosGroup SliceToVolume1, SliceToVolumeLinear1; 2026-12-06)"
---

# Choose the volume transform

How to switch the transform Viking uses to place each section in the volume, and which one to use for what.

A volume's sections are registered by Nornir into one or more {term}`StosGroups <StosGroup>`. Viking lists them under
**Volume → Transform**. The choice changes only how sections are placed on your screen. Annotations are stored in
each section's {term}`mosaic space` ([How Viking is used](../explanation/viking.md), "Annotations follow the mosaic"),
so they move with the tissue whatever you choose.

## What RC1 offers

| Menu item | What it is | What you see |
|---|---|---|
| **SliceToVolume1** | Each section's {term}`slice-to-volume transform`, chained from the grid registrations to the {term}`center section` and scaled to full resolution. | The registered volume: neighbouring sections line up locally, membrane on membrane. |
| **SliceToVolumeLinear1** | The same transforms, each blended a little toward its best fit of shift, rotation and scale only (Nornir `LinearizeVolume`). | Almost the same picture. Long-range bending of the volume is reduced, so a process that runs through many sections drifts less sideways; local alignment between neighbours can be slightly worse. |
| **None** | No registration. | Each section in its own mosaic space. Neighbouring sections are shifted and turned against each other, so a cell jumps when you step with **+** and **-**. |

Other volumes may list other names, such as `Grid32`, one per StosGroup their operator published. Ask the operator
which one the annotation context was set up for.

## Switch the transform

1. In the menu bar of Viking's main window, choose **Volume → Transform**. **None** is always first; the active transform is ticked, and **None** is ticked when no transform is active.
2. Choose another name. The view redraws with the new placement.

Switching ends a command you are in the middle of, as **Esc** would, because its points were placed under the old
registration. Finish or cancel a polygon before you switch.

Viking starts with the volume's default transform each time it opens a volume; your choice is not saved. The default is
usually the first transform listed; the volume can name another ([Which transform each consumer uses](../reference/which-transform-each-consumer-uses.md#which-transform-viewing)).

## Which one to use

| Task | Transform |
|---|---|
| Tracing, linking, marking synapses and gap junctions | The default (on RC1, **SliceToVolume1**). The {term}`correction set` and the stored volume positions are built for it. |
| Following one process over many sections, or looking at the volume zoomed out | Try **SliceToVolumeLinear1** if the process seems to drift sideways through the volume. Switch back to trace. |
| Deciding whether a fault is in a section's mosaic or in its registration | **None**: if the seam, gap or doubled membrane is still there, it is in the mosaic; if it goes away, it comes from registration. Then [report it](report-a-bad-section.md) and name the transform. |
| Measuring a distance on one section | Any transform other than **None**: the measuring tool then shows the distance on the section's own mosaic as well as in the volume ([Bookmarks and measuring](bookmarks-and-measuring.md), "Mosaic or Volume length"). |

Section corrections follow the transform: a correction set exists only for the transform the annotation context was
set up with, and with **None** nothing is corrected
([Section corrections for annotators](../explanation/section-corrections-for-annotators.md)).

To see how far a transform moved a section, draw its mesh:
[Check a registration with the mesh views](check-a-registration-with-the-mesh-views.md).

## Troubleshooting

| What you see | Cause | What to do |
|---|---|---|
| **Volume → Transform** lists only **None** | The volume has no registration, or its transforms failed to load | Report it to the volume's operator if the volume should be registered |
| One section sits far off its neighbours under a transform, but not the others | That transform has no entry for the section, so Viking shows the section in its own mosaic space | Switch to another transform and [report the section](report-a-bad-section.md) |
| **Corrections: On** but the offset stays `0.0x, 0.0y nm` after switching | The correction service has no set for this transform | Switch back to the default transform to trace with corrections |
| A polygon you were drawing disappeared | Switching the transform cancelled the command | Draw it again under the new transform |
