---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ListBlockStosMaps, ListStosMap, AddToStosMap, RemoveFromStosMap, SelectBestRegistrationChain, AlignSections -OutputStosMap, StosBrutePair, SliceToVolume -InputMap -OutputMap)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosmap.py (ListStosMap, AddMapping, RemoveMapping, _require_stos_map)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (CreateOrUpdateSectionToSectionMapping, UpdateStosMapWithRegistrationTree, SelectBestRegistrationChain, _pick_best_mean_transform)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh (PotentialRegistrationChain, FinalStosMap, SliceToVolume maps)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.34 (sha256:49d1418d27a5), run on copies of the Nornir tutorial volume"
  - "nornir:nornir-buildmanager release 1.7.37 (26a685f contrasted masked NCC choice; 9044f44 losing rows removed, locked ones kept); tested on prod-1.7.37 with -NumAdjacentSections 2 on a nine-section copy of the tutorial capture, 2026-12-07"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.35 (sha256:d1072b325358), a copy of the Nornir tutorial volume, 2026-12-06: AddToStosMap refuses section 999 and a 695 <- 696 <- 695 cycle (e00fe34)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosmap.py (94fe263: a control in NonStosSectionNumbers is added with a warning; 543efc8, release 1.7.41: the warning calls it a leaf section)"
  - "image:ghcr.io/jamesra/nornir:prod-1.7.40, 2026-12-07, CPU, MQTT off, a two-section MRC test volume after TEMAlign: MarkSectionsDamaged 1, AddToStosMap -ControlSection 1 -MappedSection 2 (exit 0, the warning above)"
---

# Edit a StosMap

Add or remove a pair of sections in a {term}`StosMap` by hand, and know which later {term}`TEMAlign` runs keep the edit.

Every section is placed in the volume through the chain of pairs between it and the {term}`center section`. The
StosMap is that chain: each row names a control section and the sections registered to it. Changing a row changes
which neighbour a section's tissue is matched to, and so where every section beyond it lands. A tracer following a
neurite across a pair that matches the wrong neighbour lands in another cell.

**Most of the time, don't edit a map.** To keep a bad section from being a control, make it a {term}`leaf section`
([Handle damaged and missing sections](handle-damaged-and-missing-sections.md)): Nornir then builds the map without
it on every run. A hand edit is for a one-off change, and the next full `TEMAlign` run can undo it (see
[Which runs keep an edit](#which-runs-keep-an-edit)).

## Before you start

- A shell in the {term}`build appliance` with the volume folder in `VOL`, as in [Build a volume](build-a-volume.md).
- No other pipeline running on the volume.
- A copy of the block's `VolumeData.xml` (`$VOL/TEM/VolumeData.xml`) outside the volume folder. It holds the maps;
  putting it back undoes an edit.

## The maps in a block

`TEMAlign` keeps three maps in the block's {term}`VolumeData.xml`:

| Map | Written by | Read by |
|---|---|---|
| `PotentialRegistrationChain` | `AlignSections`, from the section list, on every run | `AssembleStosOverlays` and `SelectBestRegistrationChain` for the brute-force pairs |
| {term}`FinalStosMap` | `SelectBestRegistrationChain`: for each section, the candidate pair with the best contrasted, masked correlation | the refines (`RefineSectionAlignment`), `SliceToVolume`, `ScoreStosGroupQuality`, the `Grid32` VikingXML |
| `SliceToVolume` | `SliceToVolume`, from `FinalStosMap` | `CreateVikingXML` for the volume |

Edit `PotentialRegistrationChain` to offer a new candidate, `FinalStosMap` to change the chain the volume is built
from. Leave `SliceToVolume` alone: rebuild it with `TEMAlign "$VOL" -start-at SliceToVolume`.

## 1. List the maps and the chain

```bash
nornir-build ListBlockStosMaps "$VOL" -Block TEM
nornir-build ListStosMap "$VOL" -Block TEM -Name FinalStosMap
```

On the tutorial volume:

```text
Stosmap Name:   FinalStosMap
Center Section: 695
Control # Mapped #'s
695       696
```

Each row is a control section, then the sections registered to it: section 696 is registered to 695.

## 2. Add or remove a pair

```bash
nornir-build AddToStosMap "$VOL" -Block TEM -Name FinalStosMap -ControlSection 511 -MappedSection 513
nornir-build RemoveFromStosMap "$VOL" -Block TEM -Name FinalStosMap -ControlSection 512 -MappedSection 513
```

Each prints the control section's row after the edit. Removing a pair that is not in the map changes nothing and
exits 0; removing the last section of a row removes the row.

`AddToStosMap` checks both numbers and refuses a loop, with exit 1 and nothing added:

- A section the block does not have: `Mapped section 999 does not exist in block TEM; not added to stos map
  FinalStosMap` (or `Control section ...`).
- A mapping that would close a loop: `Mapping 695 -> 696 would make a cycle in stos map FinalStosMap (695 <- 696 <-
  695, each section registered onto the one before it); not added. Remove the opposite mapping with
  RemoveFromStosMap first.` A section in a loop has no path to the {term}`center section`.
  `SelectBestRegistrationChain` also stops, naming the loop, if its input map has one.

A control that is a leaf section (listed in `NonStosSectionNumbers`) is added, with exit 0, but the log warns that it
will not last: `Control section 512 is in block TEM's NonStosSectionNumbers (a leaf section that cannot be a
control). The mapping 513 -> 512 is added to stos map FinalStosMap, but the next TEMAlign will remove it.` Choose
another control, or take the section off the list first (`MarkSectionsUndamaged`)
([Handle damaged and missing sections](handle-damaged-and-missing-sections.md)).

Give a section one control only.

## 3. Register a section to a different neighbour

For example, register 513 to 511 instead of to 512, when 512 is a poor match for 513 but fine for the rest of the
chain (otherwise make 512 a leaf section instead).

1. Offer the new pair as a candidate, and take the old one out:

   ```bash
   nornir-build AddToStosMap "$VOL" -Name PotentialRegistrationChain -ControlSection 511 -MappedSection 513
   nornir-build RemoveFromStosMap "$VOL" -Name PotentialRegistrationChain -ControlSection 512 -MappedSection 513
   ```

   Leave the old pair in to let Nornir choose: `SelectBestRegistrationChain` keeps the candidate with the highest
   contrasted, masked correlation and logs every score (`513: contrasted NCC by control ...; chose 511`).

2. Register the new pair by brute force, with the settings `AlignSections` uses:

   ```bash
   nornir-build StosBrutePair "$VOL" -Control 511 -Mapped 513 -Downsample 64 -Filters Blob
   ```

   Note: StosBrutePair takes `-Control` and `-Mapped`; the StosMap commands (`AddToStosMap`, `RemoveFromStosMap`) take `-ControlSection` and `-MappedSection`. Both name the same two section numbers.

3. Make its overlay and choose:

   ```bash
   nornir-build AssembleStosOverlays "$VOL" -StosGroup StosBrute -Downsample 64 -StosMap PotentialRegistrationChain
   nornir-build SelectBestRegistrationChain "$VOL" -StosGroup StosBrute -Downsample 64 -InputStosMap PotentialRegistrationChain -OutputStosMap FinalStosMap
   nornir-build ListStosMap "$VOL" -Name FinalStosMap
   ```

   `SelectBestRegistrationChain` removes from `FinalStosMap` the pairs that are no longer candidates and adds the
   chosen one. It also removes a candidate that lost (`Removed 1 FinalStosMap row(s) that lost to ...`), unless that
   pair's transform is locked.

4. Refine and build the volume, starting after `AlignSections` so the edit is kept:

   ```bash
   TEMAlign "$VOL" -start-at RefineSectionAlignment#1
   ```

5. Check the new pairs ([Find bad section pairs](find-bad-section-pairs.md)) and, on an annotated volume, refresh
   the annotations once ([Update volume positions](update-volume-positions.md)).

(which-runs-keep-an-edit)=

## Which runs keep an edit

A run that starts at `RefineSectionAlignment#1` or later keeps every edit. A full `TEMAlign` run (or one starting at
`AlignSections` or `SelectBestRegistrationChain`) rewrites the maps:

| Edit | What the next full run does |
|---|---|
| Pair added to `PotentialRegistrationChain` | `AlignSections` removes it: `Removed mapping for missing mapped section <control> <- <mapped>`. |
| Pair removed from `PotentialRegistrationChain` | `AlignSections` adds it back. |
| Pair removed from `FinalStosMap` | `SelectBestRegistrationChain` adds the candidate back (tested on the tutorial volume). |
| Pair added to `FinalStosMap` for a section that `PotentialRegistrationChain` also maps | `SelectBestRegistrationChain` removes it: `Removing <mapped> -> <control>: No longer considered a valid control section.` |
| Pair added to `FinalStosMap` for a section that `PotentialRegistrationChain` does not map | Kept (tested). |

So a lasting change to the chain comes from the section list: add leaf sections or take them off
(`MarkSectionsDamaged`, `MarkSectionsUndamaged`), or change the
center with `AlignSections -Center`. Write down a hand edit next to the volume, so whoever runs the next full
`TEMAlign` knows to make it again.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `No stos map named Nope in block TEM (maps: FinalStosMap, PotentialRegistrationChain, SliceToVolume)`, exit 1 | `-Name` is not a map in the block. Names are case-sensitive. | Use a name from the list. The pipelines do not create a map. |
| `No transform found for mapping 513 -> 511` in the refine | The pair is in `FinalStosMap` but has no brute-force registration. | Step 3.2 (`StosBrutePair`), then refine again. |
| `Manual override <file> for 513 -> 511 was NOT used: input group StosBrute64 has no 513 -> 511 transform ...` | A hand fix for a pair with no brute-force result. | Register it (`StosBrutePair`) and refine again. |
| `... does not exist in block TEM; not added to stos map ...`, exit 1 | `-ControlSection` or `-MappedSection` is not a section of the block. | Check the number: `ls "$VOL/TEM"`. |
| `... would make a cycle in stos map ...`, exit 1, or `SelectBestRegistrationChain` stops naming a cycle | The new mapping, or one already in the map, makes sections register onto each other in a loop. | Remove one mapping of the loop with `RemoveFromStosMap`. |
| `WARNING ... Control section <c> is in block TEM's NonStosSectionNumbers (a leaf section that cannot be a control). The mapping <m> -> <c> is added to stos map <map>, but the next TEMAlign will remove it.` | `-ControlSection` is a leaf section. | Choose another control, or `MarkSectionsUndamaged` first. |
| The edit is gone after a `TEMAlign` run | The run started at `AlignSections` or earlier. | Make the edit again; see [Which runs keep an edit](#which-runs-keep-an-edit). |
