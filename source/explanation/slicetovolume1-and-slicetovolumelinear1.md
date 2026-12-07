---
page-kind: explanation
sources:
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (SliceToVolume -NoLinearBlend, ScaleVolumeTransforms, LinearizeVolume -min_blend 0.005 -max_blend 0.05 -travel_limit 512 -reblend_iterations 8 -reblend_tolerance 0.5, CreateVikingXML -StosGroup SliceToVolume1 -StosGroup SliceToVolumeLinear1, MosaicToVolume -InputTransform Grid)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (MosaicToVolume -InputGroup default SliceToVolume, -InputDownsample default 1)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (LinearizeVolume arguments and help)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (LinearBlendStosGroup)"
  - "nornir:nornir-imageregistration/nornir_imageregistration/transforms/utils.py (BlendWithLinear, _travel_blend_weights, BlendTransformsIterativelyWithParams, orientation guard)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py (CreateVikingXML writes StosGroups in -StosGroup order; writes no DefaultStosGroup; keeps a hand-added one (9ea9384) and lists that group first (160ff83), both from release 1.7.35)"
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs (DefaultStosGroup attribute, ChooseDefaultVolumeTransform)"
  - "Viking-Net4.8:Clients/Viking/NGVV/ViewModels/VolumeViewModel.cs (GetDefaultSectionToVolumeTransform: volume-position basis)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.34 (sha256:49d1418d27a5), run on a copy of the Nornir tutorial volume, 2026-12-06 (point comparison, CreateVikingXML order, hand-added DefaultStosGroup dropped)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), a copy of the Nornir tutorial volume, 2026-12-06: TEMAlign's CreateVikingXML kept DefaultStosGroup=SliceToVolumeLinear1 and listed it first; a default naming a missing group was dropped with an error line"
---

# SliceToVolume1 and SliceToVolumeLinear1

Why `TEMAlign` publishes two whole-volume registrations, how they differ, and which one Viking shows.

## Two versions of one registration

`TEMAlign` ends by placing every section in one volume. It chains each section's grid registration
(`Grid16`) through its neighbours to the {term}`center section`, giving each section one
{term}`slice-to-volume transform`. Then it makes two versions of that result:

```{mermaid}
flowchart TB
    accTitle: From Grid16 to the two whole-volume registrations
    accDescr: Grid16 neighbour-pair registrations are chained to the center section as SliceToVolume16, then scaled to full resolution as SliceToVolume1. LinearizeVolume pulls SliceToVolume1 toward a rigid fit to make SliceToVolumeLinear1. Both groups are listed in SliceToVolume.VikingXML.
    G["Grid16<br/>neighbour pairs"] --> S16["SliceToVolume16<br/>chained to the center section"]
    S16 --> S1["SliceToVolume1<br/>same, at full resolution"]
    S1 --> L1["SliceToVolumeLinear1<br/>pulled toward a rigid fit"]
    S1 --> X["SliceToVolume.VikingXML"]
    L1 --> X
```

| Group | Made by | What it is |
|---|---|---|
| `SliceToVolume1` | `SliceToVolume`, then `ScaleVolumeTransforms` | The chained registration, scaled to full resolution. Every bend the grid refine found between neighbours is kept. |
| `SliceToVolumeLinear1` | `LinearizeVolume` | The same transforms, each pulled part of the way toward its best rigid fit: shift, rotation and one scale, no bending. |

The center section has no transform in either group; it defines the volume's frame.

## Why bend less

Each grid registration bends a section a little to match its neighbour: to follow a fold, a stretch from the knife,
or the real curve of a dendrite running obliquely through the sections. Chaining adds those bends up. Over hundreds of
sections the sum can be a slow, false drift: a process that runs straight through the tissue appears to curve
sideways, and the far end of the volume is distorted against the center. Neighbouring sections still match, so a
tracer does not see the fault, but lengths, angles and the shape of a cell measured across many sections do.

`LinearizeVolume` trades a little local fit for less of that long-range bending. For tracing a synapse between two
sections the difference is small; for a morphology measurement over the depth of the volume it can matter.

## What LinearizeVolume does to each section

For each section's transform:

1. It fits the rigid transform (shift, rotation, one scale) that best matches the transform's control points.
2. For each control point it measures how far the transform puts it from where the rigid fit would, and moves it a
   fraction of that distance toward the rigid fit. The fraction starts at `-min_blend` for a point that is already close,
   grows smoothly with the distance (`-travel_limit` sets how fast), and is capped at `-max_blend`.
3. It repeats step 2 up to `-reblend_iterations` times, and stops early once no point moves more than
   `-reblend_tolerance` pixels.
4. If the result would flip the section's orientation, it keeps the original transform.

`TEMAlign` runs it with `-min_blend 0.005 -max_blend 0.05 -travel_limit 512 -reblend_iterations 8
-reblend_tolerance 0.5`. So each point moves at most 5% of its remaining distance per pass, and points that already lie
near the rigid fit barely move. `-reblend_tolerance` is in the group's own pixels, so at downsample 16 these settings
usually stop after one pass. Measured effects of each option: [What LinearizeVolume's settings do](linearizevolume-settings.md).

On the tutorial volume (two sections), the two groups place the points of section 696 a median 18 and at most 42
full-resolution pixels apart (at most about 90 nm at 2.176 nm per pixel), and some points not at all: a local
change, not a whole-section shift. On a deep volume the
difference grows with the distance from the center section.

## Which one Viking shows

Both groups are in `SliceToVolume.VikingXML`, and both appear under **Volume → Transform** in Viking
([Choose the volume transform](../how-to/choose-the-volume-transform.md)). A volume built by Nornir opens in
**SliceToVolume1**, because `TEMAlign` lists it first and names no other default; the full rule, per Viking version,
is in [Which transform each consumer uses](../reference/which-transform-each-consumer-uses.md#which-transform-viewing).

The default matters beyond the first picture. The volume positions stored with each annotation
([Update volume positions](../how-to/update-volume-positions.md)) are written through the default transform, and the
section correction service builds a {term}`correction set` per group
([Section corrections for annotators](section-corrections-for-annotators.md)). The registered images in
`$VOL/Registered` and the volume report always use `SliceToVolume1`: `MosaicToVolume` maps each section's mosaic
through it (its `-InputGroup` default).

## Making the linear version the default

Changing the default moves every stored volume position and the correction set to the new group, so on an annotated
volume follow [Switch a published volume's default transform safely](../how-to/switch-a-volumes-default-transform.md).
From Nornir 1.7.35, `CreateVikingXML` (and so `TEMAlign`) keeps a hand-added `DefaultStosGroup` and lists that group
first, so Viking versions that ignore the attribute open it too. If the new file no longer has that group, it drops
the attribute and logs why, from Nornir 1.7.36 as a warning that names the StosGroups it did export. Nornir 1.7.34
and earlier drop the attribute on every rewrite.
