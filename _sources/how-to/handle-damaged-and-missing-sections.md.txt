---
page-kind: how-to
sources:
  - "nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml (ListDamagedSections, MarkSectionsDamaged, MarkSectionsUndamaged, ListBlockStosMaps, ListStosMap, StosBrutePair, AlignSections)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/setters.py"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/blocknode.py (NonStosSectionNumbers)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/stosmap.py (543efc8: AddToStosMap warning calls a NonStosSectionNumbers control a leaf section)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/volumemanager/stosmapnode.py (ClearBannedControlMappings, IsValid)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/operations/block.py (CreateOrUpdateSectionToSectionMapping, StosBruteAll, SelectBestRegistrationChain, SliceToVolume)"
  - "nornir:nornir-buildmanager/nornir_buildmanager/importers/idoc.py (UndecodableTiles.json, tiles not on disk)"
  - "nornir:nornir-buildmanager/scripts/TEMAlign.sh"
  - "nornir:.cursor/skills/rescue-damaged-section/SKILL.md"
  - "nornir:.cursor/skills/repair-section-registration/SKILL.md"
  - "Viking-Net4.8:Documentation/source/Client/useage.rst (Update Volume Positions)"
---

# Handle damaged and missing sections

Keep a torn, folded or missing {term}`section` from bending the rest of the {term}`volume`: decide what is wrong
with it, make it a {term}`leaf section` if no other section should be registered to it, and rebuild the registration
chain.

Every section is placed in the volume through the chain of pairs between it and the {term}`center section`
({ref}`which section registers to which <nornir-registration-chain>`). One bad link moves every section beyond it, so
a tracer following a neurite across that link would land on the wrong cell. Damage comes in degrees: most damaged
sections stay in the chain. A leaf section stays in the volume and is still registered to a neighbour, but no other
section is registered *to* it: the chain steps over it. Damage, a large hole or warp are the usual reasons.

## Before you start

- A shell in the {term}`build appliance` with the volume's share mounted, and the folder in `VOL`, as in
  [Build a volume](build-a-volume.md):

  ```bash
  VOL=/storage4/Volumes/MyVolume
  ```

- No other pipeline running on the volume: two pipelines writing one volume collide.

## 1. Decide what is wrong

| What you see | What it is | What to do |
|---|---|---|
| A section number is missing from the capture | Never captured or lost on the grid. | Nothing. Nornir registers its two neighbours to each other across the gap. |
| `<n> of <m> tiles named by the idoc are not on disk` in the import log | Tiles missing from the capture folder. | Find the files if they exist; otherwise the section is built without them. |
| `NoTilesToImportError: None of the <n> tiles named by <idoc> are readable images in <folder> ...`, and the import exits 1 naming the idocs | None of that section's tiles is a readable image. The other sections are imported. | Check the file names and extensions against the `.idoc`, copy the tiles in, import again ([Nornir build log messages](../reference/nornir-build-messages.md)). |
| `<n> tiles in <folder> have pixel data that does not decode ...; importing the section again without them` | Corrupt tile files (the header reads, the image data does not). | Nothing to run: the import drops them and lists them in `UndecodableTiles.json` in the import cache. Replace the files from a backup and import again if you have good copies. |
| Tile blocks of one section joined in the wrong place (`NeedsReview="1"`) | A mosaic misjoin. | A manual offset: [Build a volume](build-a-volume.md), step 3. |
| A tear, fold or loose pieces inside one section's mosaic | A damaged mosaic. Correlation cannot join tiles that share no tissue. | Make it a leaf section now (step 2). A repaired mosaic needs a person to place the pieces; installing one is [Replace a section's mosaic](replace-a-section-mosaic.md). |
| A whole section rotated or shifted against its neighbours | A wrong section-pair registration, not a mosaic problem. | [Correct a registration in Pyre](correct-a-registration-in-pyre.md). |
| A fold, stain or missing piece that makes the section a poor reference for the next one | The section is usable to trace on, but not to register others to. | Make it a leaf section (step 2). |
| Damage over a small part of the section; the rest matches its neighbours | Usable both to trace on and to register others to. | Nothing. |

<!-- media wanted: one assembled section with a tear and fold (from an allowed example volume), arrows on the tear strip and the fold, beside an undamaged neighbour. -->

## 2. Make the section a leaf section

Nornir's commands for this are named after damage (`MarkSectionsDamaged`, `ListDamagedSections`,
`MarkSectionsUndamaged`), but the list they edit holds the volume's leaf sections, whatever the reason for each.

1. List the leaf sections already chosen (one comma-separated line; empty when there are none):

   ```bash
   nornir-build ListDamagedSections "$VOL"
   ```

2. Add the section to the list (a list and ranges work: `-Sections 512,640-642`):

   ```bash
   nornir-build MarkSectionsDamaged "$VOL" -Sections 512
   ```

   The list is stored in the block's {term}`VolumeData.xml` (`NonStosSectionNumbers`). Nothing is re-registered
   yet.

To take a section off the list: `nornir-build MarkSectionsUndamaged "$VOL" -Sections 512`.

Don't choose a leaf section as the center: if you do, `AlignSections` logs
`Requested center section 512 was invalid.  Using 511` and uses the nearest section not on the list.

## 3. Register the new pairs

```bash
TEMAlign "$VOL" -stop-after RefineSectionAlignment#2
```

`AlignSections` rebuilds the list of pairs ({term}`StosMap`) without the leaf section as a target: the section
after it is now registered across it (with 512 a leaf section, 513 registers to 511). Only the new pairs are computed;
pairs that did not change are reused. The refines then run as in [Build a volume](build-a-volume.md), step 4.

Check the chain that was chosen:

```bash
nornir-build ListStosMap "$VOL" -Block TEM -Name FinalStosMap
```

Each row is a control section and the sections registered to it. The leaf section appears only on the right
(registered to a neighbour), never on the left. `ListBlockStosMaps "$VOL" -Block TEM` lists the maps in the block.

## 4. Check the new pairs, then rebuild the volume

1. Look at the new pairs as in [Build a volume](build-a-volume.md), step 5. A pair across a missing or leaf
   section spans two section thicknesses, so its cells change more between the two images than in other pairs.
   Fix a wrong one in [Pyre](correct-a-registration-in-pyre.md).
2. Build the volume:

   ```bash
   TEMAlign "$VOL" -start-at SliceToVolume
   ```

3. If the volume already has annotations, their stored volume positions follow the old {term}`slice-to-volume
   transform`s. A reviewer refreshes them in Viking with **Annotation → Update Volume Positions…** once the volume
   is published ([Viking usage](../reference/viking/client/useage.rst)). Do it once, after the last registration
   fix, not after each one.

(re-register-after-mosaic)=

## Re-register a section after its mosaic was replaced

A new {term}`mosaic` for a section changes its images, so every pair that uses the section is stale: as the mapped
section, and as the control if the section is not a leaf section. Every section placed through it moves too, so the
volume must be rebuilt.

1. Look in the pair's `Manual` folders first (`StosBrute64/Manual`, `Grid32/Manual` in the block folder). A hand fix
   there always wins, and it was drawn on the old mosaic. If the new mosaic moved the tissue, the old hand fix is
   now wrong: move it aside and redo the pair in [Pyre](correct-a-registration-in-pyre.md).
2. Re-register the section's pairs and rebuild the volume: steps 3 and 4 above.
3. A single pair missing from `StosBrute64` can be registered on its
   own, with the same settings `AlignSections` uses:

   ```bash
   nornir-build StosBrutePair "$VOL" -Control 511 -Mapped 512 -Downsample 64 -Filters Blob
   ```

   Note: StosBrutePair takes `-Control` and `-Mapped`; the StosMap commands (`AddToStosMap`, `RemoveFromStosMap`) take `-ControlSection` and `-MappedSection`. Both name the same two section numbers.

   A current `.stos` for the pair is kept. It is recomputed by itself when either section's images change; don't
   delete it by hand ([re-run a build after a change](re-run-a-build-after-a-change.md)).

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `StosBrute <pair>: ambiguous pose (weight 2.42 < 3.0); it may differ between runs or platforms, check it before trusting it` | The brute-force search found no clearly best rotation and shift, common across a damaged or missing section. | Look at that pair's overlay; fix it in [Pyre](correct-a-registration-in-pyre.md) if it is wrong. |
| `Sections dropped from registration: no channel matching ... with a filter matching ...: <sections>` | Those sections have no `Leveled` (or `Blob`) images, so they are left out of the chain. | Run `TEMBuild "$VOL"` so they get assembled images, then step 3 again. |
| `Mappings for control section 512 removed due to existence in NonStosSectionNumbers element` | Expected after step 2: pairs that used the leaf section as target were dropped. | Nothing. |
| `Manual override <file> for 513 -> 512 was NOT used: input group StosBrute64 has no 513 -> 512 transform ...` | A hand fix for a pair that the chain no longer uses, or whose brute-force result is missing. | If the pair is still wanted, register it (`StosBrutePair`) and refine again; otherwise move the file aside. |
| `<n> -> <m> mapping does not have a .stos transform at ...` in `SliceToVolume` | A pair in the chain has no registration. | Run step 3 again; check that step's log for a failed pair. |
| A leaf section's annotations sit off the tissue after a rebuild | Volume positions are stale. | **Update Volume Positions…** (step 4). |

## Less common

- **Edit a map by hand:** `AddToStosMap` and `RemoveFromStosMap` (`-Block`, `-Name`, `-ControlSection`,
  `-MappedSection`) add or remove one pair. `AlignSections` rewrites `PotentialRegistrationChain` from the section
  list, so prefer making sections leaf sections. `AddToStosMap` with a leaf section as control adds the pair but warns
  `Control section <c> is in block TEM's NonStosSectionNumbers (a leaf section that cannot be a control). ...`:
  the next {term}`TEMAlign` removes it ([Edit a StosMap](edit-a-stosmap.md)).
- **How the repairs are done:** mosaic repair and pair repair have their own procedures in the Nornir repository
  (`.cursor/skills/rescue-damaged-section` and `.cursor/skills/repair-section-registration`), used by the build
  sessions and the [review site](answer-review-questions.md).
