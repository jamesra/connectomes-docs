---
page-kind: explanation
sources:
  - Viking:gRPC_Protos/SectionCorrection/section_correction_v2.proto (CorrectionMode, CorrectStructuresRequest, CorrectedLocation, AnswerStamp)
  - Viking:Servers/GrpcSectionCorrectionService/CorrectionServiceCore.cs (CorrectStructuresAsync: field, then the fit on damaged sections)
  - Viking:Servers/GrpcSectionCorrectionService/SectionCorrectionsServiceV2.cs (ToFitMode)
  - Viking:AnnotationVizLib/Graph/Morphology/CorrectionMode.cs
  - Viking:AnnotationVizLib/Graph/Morphology/NeighborCorrectionField.cs (ApplyResidualField, ApplyNeighborCorrectionToCell: rigid translation per location)
  - Viking:Servers/DataExport/Controllers/MorphologyController.cs (GetGraphAsync, ApplyPublishedResidualFieldAsync, Corrections:ServiceUrl, Corrections:RootDirectory; blank Corrections:StosGroup applies no correction from 5d493dad)
  - Viking:Servers/DataExport/appsettings.json (Corrections)
  - Viking:Documentation/source/developerdocs/grpc/annotate-section-corrections.rst (Damaged sections, Caching)
  - Viking:docs/publication_notes.md (2026-10-27 CurveFit dropped; 2026-10-22 joint fit; damaged-section fit, service 1.7.0)
  - connectomes-docs:media/scripts/cell_skeleton.py (VolumeX, VolumeY from OData)
  - "RC1 Export and OData:https://websvc.codepharm.net/RC1/Export/Morphology/tlp?ids=180 viewLayout against Structures(180)/Locations VolumeX, VolumeY and Scale() (2026-12-06: equal to within 0.01 nm, so no correction applied)"
---

# Corrected positions in exports, 3D and skeletons

Which position each export gives you for a traced cell, registered or corrected by the section-correction map, and
which one to use for your question.

## Two positions for the same annotation

Every {term}`location` an annotator draws is stored on its section's mosaic and mapped into {term}`volume space`
through the volume's registration (the {term}`StosGroup`). That mapped position is the **registered position**:
`VolumeX` and `VolumeY` in OData, and what Viking stores and shows. How it is stored is in
[Annotation data model](annotation-data-model.md#mosaic-space-and-volume-space).

Registration from the images alone leaves a small error on some sections: a process that runs straight through the
tissue can jog to one side on one section and back on the next ([Alignment theory](alignment-theory.md)). The
section-correction service measures that error from the traced cells themselves and publishes a
{term}`correction set`: an offset in nanometres for each place on each section
([Section corrections for annotators](section-corrections-for-annotators.md) explains how it is built). The
registered position plus that offset is the **corrected position**.

A correction:

- moves each location as a whole, in x and y. The outline keeps its shape and size; nothing is rotated or stretched.
- never changes z (the section), the links, the structure IDs or anything stored. A cell's partners, its synapse
  count and the area of an outline on one section are the same either way.
- is zero where no cells are traced, because the map is built from traced cells. There the corrected position is the
  registered one.
- belongs to one StosGroup. Positions from another registration have no correction.

On 11 cells across five volumes, linked outlines on neighbouring sections overlapped more with the correction than
without it (mean overlap 0.792 against 0.761; Viking `docs/publication_notes.md`, 2026-10-27). The gain is small per
section and adds up along a process.

## What each export gives you

| Where the positions come from | Registered or corrected |
|---|---|
| OData `Locations` (`VolumeX`, `VolumeY`), [Query annotations with OData](../how-to/query-annotations-with-odata.md) | Registered |
| The CSV script in [Export annotations](../how-to/export-annotations.md) | Registered (it reads OData) |
| The SWC script in [Get a cell's skeleton](../how-to/get-a-cell-skeleton.md) | Registered (it reads OData) |
| Network exports (TLP, JSON, GraphML) | No positions to correct: cells and their connections only |
| Morphology export (`/Export/Morphology/tlp` or `json`, a 3D skeleton) | Registered today. The deployed export writes the stored positions even when a correction service is set up; Viking `bf104e6b` makes `viewLayout` and the JSON `Shape` corrected (by the map alone) once the export service is redeployed, using the set named in the volume's
`Corrections:StosGroup`; from Viking `5d493dad`, with that setting empty they stay registered. **RC1: registered** (checked on cell 180, 2026-12-06). |
| `CorrectStructures` with `CORRECTION_MODE_NEIGHBOR` (the default) | Corrected: the map, then a fit on damaged sections (below) |
| `CorrectStructures` with `CORRECTION_MODE_NONE` | Registered, mapped by the correction service itself |
| What you see in Viking | Viking shifts the picture by the map and leaves the annotations where they are stored; see [Section corrections for annotators](section-corrections-for-annotators.md) |

`CorrectStructures` is a call to the section-correction service for programs (gRPC; the MATLAB toolbox SBFSEM-tools
uses it). You send a set (volume and StosGroup), structure IDs, whether to include child structures, and the mode;
you get one row per location with its ID, structure ID, section, corrected position and the offset from the
registered position, all in volume nanometres. The calls, fields and error codes are in
[AnnotateSectionCorrections](../reference/viking/server/developerdocs/grpc/annotate-section-corrections.rst). Ask the
volume's administrator for the service address.

## Damaged sections

The map is smooth, so it cannot follow a tear or a fold. In the default mode `CorrectStructures` therefore does one
more step: each location on a {term}`damaged section` is moved to a fit along its process through the locations on
the good sections either side, up to seven of them each way, so a run of damaged sections is bridged. Locations on
good sections get the map alone. On 48 cells this raised the mean overlap of links that touch a damaged section from
0.649 to 0.728 (Viking `docs/publication_notes.md`, service 1.7.0).

Only `CorrectStructures` does this step. Viking, and the Morphology export once redeployed, apply the map alone, so near a damaged
section their corrected positions differ from `CorrectStructures`' answer.

## Which to use

| Your question | Use | Why |
|---|---|---|
| Counts, partners, connectivity, which cells touch | Either; registered is simplest | Corrections move no link and change no count |
| Size of a synapse or a profile on one section | Either | A translation does not change an area |
| Depth of a cell or a synapse (stratification) | Either | Corrections are small and do not change z |
| Length, path or branch angles of a process across sections | Corrected (`NEIGHBOR`) | The section-to-section jog adds length and bends that are not in the tissue |
| A 3D rendering or a surface mesh | Corrected (`NEIGHBOR`) | The jog shows as steps along every process |
| Judging the registration itself | Registered (`NONE`, or OData) | The correction hides part of the error you want to see |
| Matching numbers to Viking, a screenshot, or an earlier OData result | Registered | Those use the stored positions |

For a whole-cell analysis that mixes these, take both: one `CorrectStructures` call with `NONE` and one with
`NEIGHBOR` gives each location's registered and corrected position side by side, and the `offset` field says how far
it moved.

## Reproducing a result

Registered positions change only when the volume is re-registered. Corrected positions also change when the map is
rebuilt, which the service does after annotations change (once editing pauses) and weekly in full
([Operate the section-correction service](../how-to/operate-the-section-correction-service.md)). A cell traced
elsewhere in the volume today can move your cell's corrected positions slightly tomorrow.

To make a corrected result reproducible, record the `AnswerStamp` that comes with every `CorrectStructures` answer:
the service version, when the map was built (`field_built_utc`) and a fingerprint of the structures' annotations.
Two answers with the same stamp are identical. What else to record when you publish is in
[Cite the data and tools](../reference/cite-the-data-and-tools.md).
