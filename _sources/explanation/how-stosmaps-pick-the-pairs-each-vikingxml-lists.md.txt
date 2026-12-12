---
page-kind: explanation
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/vikingxml.py at release 1.7.35 (ParseStos, _parse_stos_for_group: SectionMappings by MappedSectionNumber, then Transform by ControlSectionNumber; 'No Section Mapping found', 'No Section Mapping Transform found'; CreateVikingXML raises after writing when pairs are missing)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py at release 1.7.35 (BuildSliceToVolumeTransforms: RemoveStosMap then __RegistrationTreeToSliceToVolumeMap; __StosMapToRegistrationTree; 'SliceToVolume stopped before writing')"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh at release 1.7.35 (CreateVikingXML -StosGroup Grid32 -StosMap FinalStosMap; SliceToVolume -OutputGroup SliceToVolume; CreateVikingXML -StosGroup SliceToVolume1 -StosGroup SliceToVolumeLinear1 -StosMap SliceToVolume)"
  - "Viking-Net4.8:Clients/VolumeModel/Volume.cs (OnStosTransformLoadComplete: one transform per mapped section and group, the first kept; CreateVolumeTransforms: RegistrationTree, composes each transform with its control's; RecordStosChainFailures)"
  - "Viking-Net4.8:Clients/VolumeModel/RegistrationTree.cs (Build, AddPair)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), 2026-12-06: TEMAlign on a copy of the Nornir tutorial volume; ListStosMap FinalStosMap and SliceToVolume; CreateVikingXML with SliceToVolume1 and FinalStosMap, and with StosBrute64 and FinalStosMap; RemoveFromStosMap on FinalStosMap then both CreateVikingXML commands; the release's own __StosMapToRegistrationTree and __RegistrationTreeToSliceToVolumeMap run on a chain of sections 690 to 697 (center 693, 692 missing), whole and with 694 -> 693 removed"
---

# How StosMaps pick the pairs each VikingXML lists

Why `Grid32.VikingXML` lists each section with its neighbour while `SliceToVolume.VikingXML` lists each section
with the center section, and what goes wrong when a {term}`StosGroup` is published with the wrong {term}`StosMap`.
A StosGroup is a folder of `.stos` files, one per registered pair. A StosMap is a list of pairs: for each control
section, the sections registered onto it. `CreateVikingXML` takes both. For every pair the map names, it looks in
the group for the transform of that mapped section onto that control section, and lists it in the
{term}`VikingXML` and the group's zip. So the map decides which pairs are published, and the group decides which
registration of each pair. A transform in the group that the map does not name is left out.

How the maps are made and edited is on [Edit a StosMap](../how-to/edit-a-stosmap.md), "The maps in a block". This page
is about the two that `CreateVikingXML` reads.

## Two shapes: a chain and a star

**`FinalStosMap` is a chain.** Each section is registered to its neighbour on the side of the
{term}`center section`, skipping missing sections and {term}`leaf sections <leaf section>`
([Which section registers to which](nornir-tem-pipeline.md#nornir-registration-chain)). The grid refine registers
exactly these pairs, so the `Grid32` and `Grid16` groups hold one transform per neighbour pair: a section's tissue
matched to the tissue of the section next to it.

**`SliceToVolume` is a star.** The `SliceToVolume` step reads `FinalStosMap`, walks each chain to the center, and
composes the transforms along the way into one {term}`slice-to-volume transform` per section. It then deletes the
`SliceToVolume` map and writes it again from that walk: every section is listed with the center as its control. The
groups {term}`SliceToVolume1` and {term}`SliceToVolumeLinear1` hold those transforms, so they have one transform per section
onto the center and nothing else.

Nornir's own code, given the chain of a test build (sections 690 to 697, center 693, section 692 never captured),
writes:

| Map | Control section | Mapped sections |
|---|---|---|
| `FinalStosMap` | 693 | 691, 694 |
| | 694 | 695 |
| | 695 | 696 |
| | 696 | 697 |
| | 691 | 690 |
| `SliceToVolume` | 693 | 690, 691, 694, 695, 696, 697 |

`FinalStosMap`, a chain: each arrow points from a section to the section it is registered onto.

```{mermaid}
flowchart TB
    accTitle: FinalStosMap chain onto center section 693
    accDescr: Section 690 registers onto 691, which registers onto the center section 693. On the other side, 697 registers onto 696, then 695, then 694, which registers onto 693.
    f690["690"] --> f691["691"] --> f693(["693 center"])
    f697["697"] --> f696["696"] --> f695["695"] --> f694["694"] --> f693
```

In `SliceToVolume` every one of those arrows points straight at 693.

The center section is in neither list as a mapped section. It has no `.stos` file: its mosaic is volume space, and
Viking draws it as it is.

## Which map goes with which group

{term}`TEMAlign` publishes each group with the map of the same shape:

| VikingXML | Groups | StosMap | Each listed pair |
|---|---|---|---|
| `Mosaic.VikingXML` ({term}`TEMBuild`) | none | none | none: every section unregistered |
| `Grid32.VikingXML` | `Grid32` | `FinalStosMap` | a section and its neighbour |
| `SliceToVolume.VikingXML` | `SliceToVolume1`, `SliceToVolumeLinear1` | `SliceToVolume` | a section and the center |

Any group of neighbour pairs (`StosBrute64`, `Grid16`, a trial group from
[Try registration settings side by side](../how-to/try-registration-settings-side-by-side.md)) goes with
`FinalStosMap`; any slice-to-volume group goes with `SliceToVolume` or the map its own `SliceToVolume` run wrote
([Build a trial slice-to-volume](../how-to/build-a-trial-slice-to-volume-and-compare-it-in-viking.md)).

## What Viking does with each shape

Viking builds a registration tree from the pairs of a group, as Nornir does, and walks it from the root:

- **A star** (`SliceToVolume1`): every section's transform already maps onto the center, so each is used as it is.
- **A chain** (`Grid32`): Viking composes each section's transform with its control section's, out to the center,
  when the volume opens, and caches the result. The first open of a chained group is slower. If one `.stos` of the
  chain fails to load, every section registered through it is flagged too, and Viking will not save annotations on
  them.

Either way the result places each section in volume space. They differ in where the composition happens and in what
it was built from: `SliceToVolume1` is composed once by Nornir from `Grid16`, while Viking composes `Grid32`
itself, from the coarser refine. A cell traced in one frame is not in register in the other. Use `Grid32` to check
pairs; trace in the group the {term}`annotation context` uses
([Which transform each consumer uses](../reference/which-transform-each-consumer-uses.md)).

Viking keeps one transform per mapped section in each group. A map that names two controls for one section publishes
both pairs, and Viking keeps whichever loads first and drops the other. That is why a section must have one control only.

## When the map and the group do not match

`CreateVikingXML` does not check that the shapes match. It finds the pairs the map names and logs each one the
group lacks:

```text
No Section Mapping Transform found in SliceToVolume1 for 690 -> 691
```

It then writes the file anyway and stops with
`CreateVikingXML wrote <file> without <n> slice-to-volume transform(s) named by StosMap '<map>'; Viking shows those
sections unregistered`. With `SliceToVolume1` and `FinalStosMap`, only the sections next to the center are
listed (their neighbour is the center); with `Grid32` and `SliceToVolume`, the same. Every other section opens
unregistered in Viking, at its mosaic position.

On a volume of two sections the two maps hold the same pair, so a wrong pairing passes unnoticed: on the tutorial
volume `-StosGroup SliceToVolume1 -StosMap FinalStosMap` wrote a valid file with exit code 0. Test a publishing
command on a volume of at least three sections on each side of the center.

A map or group name the volume does not have is a different failure: `CreateVikingXML` stops before writing
anything, with `CreateVikingXML: StosMap '<map>' is not in the volume; existing StosMaps: ...` (or the same for a
StosGroup) ([Re-publish one StosGroup](../how-to/re-publish-one-stosgroup-after-hand-edits.md), troubleshooting).

## When the two maps drift apart

Only the `SliceToVolume` step writes the `SliceToVolume` map. An edit to `FinalStosMap` reaches `Grid32.VikingXML`
at the next `CreateVikingXML`, but `SliceToVolume.VikingXML` keeps the old pairs until `SliceToVolume` runs again
(`TEMAlign "$VOL" -start-at SliceToVolume`). On the tutorial volume, after `RemoveFromStosMap` took pair 696 -> 695
out of `FinalStosMap`, `Grid32.VikingXML` listed no pairs and `SliceToVolume.VikingXML` still listed 696 -> 695 in
both groups. Viking then shows 696 unregistered under one transform and registered under the other.

A chain with a gap is the other drift. If a pair in the middle of `FinalStosMap` is removed, the chain splits in
two, and `SliceToVolume` maps each part to its own root. With 694 -> 693 removed from the chain above, Nornir wrote
`SliceToVolume` as 693 <- 690, 691 and 694 <- 695, 696, 697. Section 694 then gets no transform, and 695 to 697 are
placed relative to 694, not to the center: the far half of the volume is out of register with the near half,
although every section looks registered to its neighbours. Check the map after any edit:

```bash
nornir-build ListStosMap "$VOL" -Block TEM -Name SliceToVolume
```

The map should have one row, with the center section as its control. A second row means the chain has a gap.
